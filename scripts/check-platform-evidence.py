#!/usr/bin/env python3
# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Read public API metadata for the evidence already declared in platforms.json."""

import argparse
import base64
import concurrent.futures
import hashlib
import json
import plistlib
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tool"))
from vapor_spec.platforms import JOB_TYPES, read  # noqa: E402


def check_release(body, repo, asset_names, archive=None):
    if body.get("draft") or not body.get("immutable") or body.get("prerelease"):
        raise ValueError(repo + ": release is not published, stable and immutable")
    tag = body["tag_name"]
    expected = {a.format(tag=tag, version=tag.lstrip("v")) for a in asset_names}
    uploaded = {a["name"] for a in body["assets"] if a["state"] == "uploaded" and a["size"] > 0}
    if archive:
        target = next((a for a in body["assets"] if a["name"] == archive["name"]), {})
        if target.get("digest") != "sha256:" + archive["sha256"]:
            raise ValueError(repo + ": verify the architecture manifest in the new SDK bytes")
    if expected - uploaded:
        raise ValueError("%s %s missing %s" % (repo, tag, ", ".join(sorted(expected - uploaded))))


def check_archive(path, archive):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    if digest.hexdigest() != archive["sha256"]:
        raise ValueError("local SDK digest differs from the recorded release")
    with zipfile.ZipFile(path) as package:
        manifest = plistlib.loads(package.read(archive["info"]))
        slices = {}
        for item in manifest["AvailableLibraries"]:
            platform = item["SupportedPlatform"]
            if "SupportedPlatformVariant" in item:
                platform += "-" + item["SupportedPlatformVariant"]
            library = "/".join([archive["info"].rsplit("/", 1)[0], item["LibraryIdentifier"], item["LibraryPath"]])
            if platform in slices or package.getinfo(library).file_size == 0:
                raise ValueError("SDK archive has a duplicate or empty library")
            slices[platform] = sorted(item["SupportedArchitectures"])
    if slices != archive["slices"]:
        raise ValueError("SDK architecture manifest differs from the recorded slices")


def download_and_check_archive(repo, tag, archive):
    with tempfile.TemporaryDirectory() as temp:
        downloaded = Path(temp) / "sdk.zip"
        subprocess.run(["gh", "release", "download", "--repo", "vaportown/" + repo,
                        "--pattern", archive["name"], "--output", str(downloaded), "--", tag], check=True)
        check_archive(downloaded, archive)


def check_job(body, proof):
    expected = {"id": proof["job"], "run_id": proof["run"], "head_sha": proof["sha"],
                "name": proof["name"], "status": "completed", "conclusion": "success"}
    if any(body.get(k) != v for k, v in expected.items()) or proof["runner"] not in body["labels"]:
        raise ValueError(proof["id"] + ": the exact successful job and runner are required")
    passed = {s["name"] for s in body["steps"] if s["conclusion"] == "success"}
    if set(proof["steps"]) - passed:
        raise ValueError(proof["id"] + ": a required qualification step did not run successfully")


def endpoint(proof):
    repo = "repos/vaportown/" + proof.get("repo", "")
    if proof["kind"] == "testflight":
        return [repo + "/actions/jobs/" + str(proof["job"]), repo + "/actions/jobs/" + str(proof["upload_job"]),
                repo + "/actions/runs/" + str(proof["run"])]
    if proof["kind"] in JOB_TYPES:
        return [repo + "/actions/jobs/" + str(proof["job"])]
    if proof["kind"] == "release":
        return [repo + "/releases/tags/" + quote(proof["tag"], safe=""), repo + "/releases/latest"]
    if proof["kind"] == "source":
        path = repo + "/contents/" + quote(proof["path"], safe="/")
        return [path + "?ref=" + proof["sha"], path]
    return []


def check_testflight(processing, upload, run, proof):
    if (run.get("head_sha") != proof["sha"] or run.get("id") != proof["run"]
            or run.get("path") != ".github/workflows/ios-testflight.yml"
            or run.get("status") != "completed" or run.get("conclusion") != "success"):
        raise ValueError(proof["id"] + ": the product TestFlight workflow must succeed on the pinned source")
    check_job(processing, proof)
    check_job(upload, dict(proof, job=proof["upload_job"], name="Archive and upload", runner="macos-26",
                           steps=["Verify the signed IPA", "Upload the verified IPA to TestFlight"]))


def fetch(path):
    process = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True)
    return path, json.loads(process.stdout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sdk-archive", type=Path, help="also verify the bytes of the published SDK locally")
    args = parser.parse_args()
    matrix = read(ROOT)
    proofs = matrix["evidence"]
    archives = [p for p in proofs if "archive" in p]
    if args.sdk_archive and len(archives) != 1:
        parser.error("--sdk-archive needs exactly one declared SDK")
    archive_jobs = []
    for proof in archives:
        archive = proof["archive"]
        archive_jobs.append(dict(archive, id=proof["id"], repo=proof["repo"],
                                 name=archive["name_of_job"], kind="compile"))
        if args.sdk_archive:
            check_archive(args.sdk_archive, archive)
        else:
            download_and_check_archive(proof["repo"], proof["tag"], archive)
    paths = sorted({path for proof in proofs + archive_jobs for path in endpoint(proof)})
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results = dict(pool.map(fetch, paths))
    for proof in proofs + archive_jobs:
        if proof["kind"] == "testflight":
            processing, upload, run = (results[path] for path in endpoint(proof))
            check_testflight(processing, upload, run, proof)
            continue
        for path in endpoint(proof):
            body = results[path]
            if proof["kind"] == "release":
                if "/releases/tags/" in path and body["tag_name"] != proof["tag"]:
                    raise ValueError(proof["id"] + ": wrong release")
                archive = proof.get("archive")
                if archive and path.endswith("/latest") and body["tag_name"] != proof["tag"]:
                    asset = next((a for a in body["assets"] if a["name"] == archive["name"]), {})
                    digest = asset.get("digest", "")
                    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
                        raise ValueError(proof["id"] + ": the latest SDK has no SHA-256")
                    if digest != "sha256:" + archive["sha256"]:
                        archive = dict(archive, sha256=digest.split(":")[1])
                        download_and_check_archive(proof["repo"], body["tag_name"], archive)
                check_release(body, proof["repo"], proof["assets"], archive)
            elif proof["kind"] == "source":
                needle = proof["symbol"].encode()
                if body.get("type") != "file" or needle not in base64.b64decode(body["content"]):
                    raise ValueError(proof["id"] + ": source no longer contains the declared symbol")
            else:
                check_job(body, proof)
    print("Verified %d unique API responses against %d evidence records." % (len(paths), len(proofs)))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
