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
import time
import zipfile
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tool"))
from vapor_spec.platforms import JOB_TYPES, read  # noqa: E402

LOCK_FORMAT = 1
BACKOFF_SECONDS = (1.0, 2.0)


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
        command = ["gh", "release", "download", "--repo", "vaportown/" + repo,
                   "--pattern", archive["name"], "--output", str(downloaded), "--", tag]
        for attempt in range(len(BACKOFF_SECONDS) + 1):
            try:
                subprocess.run(command, check=True, capture_output=True, text=True)
                break
            except subprocess.CalledProcessError as exc:
                if attempt == len(BACKOFF_SECONDS) or not gateway_error(exc):
                    raise
                sleep_backoff(attempt)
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
                repo + "/actions/runs/" + str(proof["run"]),
                repo + "/git/ref/tags/" + proof["product"]["tag"],
                repo + "/contents/ios/project.yml?ref=" + proof["product"]["sha"]]
    if proof["kind"] in JOB_TYPES:
        return [repo + "/actions/jobs/" + str(proof["job"])]
    if proof["kind"] == "release":
        return [repo + "/releases/tags/" + quote(proof["tag"], safe=""), repo + "/releases/latest"]
    if proof["kind"] == "source":
        path = repo + "/contents/" + quote(proof["path"], safe="/")
        return [path + "?ref=" + proof["sha"], path]
    return []


def live_endpoints(proof, locked=False):
    if not locked:
        return endpoint(proof)
    repo = "repos/vaportown/" + proof.get("repo", "")
    if proof["kind"] == "release":
        return [repo + "/releases/latest"]
    if proof["kind"] == "source":
        return [repo + "/contents/" + quote(proof["path"], safe="/")]
    return []


def fingerprint(proof):
    canonical = json.dumps(proof, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def verify_lock(lock_path, proofs):
    refresh = f"python3 scripts/check-platform-evidence.py --write-lock {lock_path}"
    if not lock_path.is_file():
        raise ValueError(f"{lock_path}: lock file is missing; run {refresh}")
    try:
        data = json.loads(lock_path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ValueError(f"{lock_path}: invalid JSON ({exc}); run {refresh}") from exc
    if not isinstance(data, dict) or data.get("format") != LOCK_FORMAT or not isinstance(data.get("evidence"), dict):
        raise ValueError(f"{lock_path}: unsupported lock format; run {refresh}")
    recorded = data["evidence"]
    by_id = {p["id"]: p for p in proofs}
    for ident, proof in by_id.items():
        entry = recorded.get(ident)
        if not isinstance(entry, dict) or entry.get("kind") != proof["kind"] or entry.get("sha256") != fingerprint(proof):
            raise ValueError(f"{ident}: missing or out-of-date lock entry in {lock_path}; run {refresh}")
    stale = sorted(set(recorded) - set(by_id))
    if stale:
        raise ValueError(f"{stale[0]}: stale lock entry in {lock_path}; run {refresh}")


def write_lock(lock_path, proofs):
    payload = {
        "format": LOCK_FORMAT,
        "evidence": {
            proof["id"]: {"kind": proof["kind"], "sha256": fingerprint(proof)}
            for proof in sorted(proofs, key=lambda p: p["id"])
        },
    }
    lock_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def check_testflight(processing, upload, run, ref, manifest, proof):
    if (run.get("head_sha") != proof["sha"] or run.get("id") != proof["run"]
            or run.get("path") != ".github/workflows/ios-testflight.yml"
            or run.get("event") != "workflow_dispatch" or run.get("head_branch") != "main"
            or run.get("status") != "completed" or run.get("conclusion") != "success"):
        raise ValueError(proof["id"] + ": the product TestFlight workflow must succeed on the pinned source")
    product = proof["product"]
    if (ref.get("ref") != "refs/tags/" + product["tag"] or ref.get("object", {}).get("type") != "commit"
            or ref["object"].get("sha") != product["sha"]):
        raise ValueError(proof["id"] + ": the checked-out product tag must point at the recorded release source")
    if manifest.get("path") != "ios/project.yml" or manifest.get("encoding") != "base64":
        raise ValueError(proof["id"] + ": missing pinned iOS project manifest")
    lines = base64.b64decode(manifest["content"]).decode("utf-8").splitlines()
    settings = [f'    MARKETING_VERSION: "{product["tag"][1:]}"', f'    CURRENT_PROJECT_VERSION: "{product["build"]}"']
    targets = ["        PRODUCT_BUNDLE_IDENTIFIER: " + bundle for bundle in proof["observed"]["signed_bundles"]]
    if any(line not in lines for line in settings + targets):
        raise ValueError(proof["id"] + ": pinned release manifest differs from observed build or signed targets")
    check_job(processing, proof)
    check_job(upload, dict(proof, job=proof["upload_job"], name="Archive and upload", runner="macos-26",
                           steps=["Check out the release tag", "Version", "Verify the signed IPA", "Upload the verified IPA to TestFlight"]))


def recheck_testflight_logs(proof):
    """Recheck only the public receipt fields while GitHub retains the two job logs."""
    product, observed = proof["product"], proof["observed"]
    upload = ["TAG: " + product["tag"], "Uploading Vapor for iOS " + observed["team_build_row"][0], "UPLOAD SUCCEEDED"]
    upload += [f"Verified {bundle} distribution profile, signed entitlements and signer serial {observed['signer_serial']}"
               for bundle in observed["signed_bundles"]]
    assignment = "Team: receives every build." if observed["team_assignment"] == "all-builds" else "Team: build added."
    processing = [f"build {product['build']}: VALID", assignment]
    for job, required in ((proof["upload_job"], upload), (proof["job"], processing)):
        path = f"repos/vaportown/{proof['repo']}/actions/jobs/{job}/logs"
        with subprocess.Popen(["gh", "api", path], stdout=subprocess.PIPE) as stream:
            pending = {excerpt.encode() for excerpt in required}
            for line in stream.stdout:
                # The uploader wraps its success marker in a banner. All identifying
                # values must end their line to distinguish a full tag or certificate.
                line = line.rstrip()
                if b"UPLOAD SUCCEEDED" in line:
                    pending.discard(b"UPLOAD SUCCEEDED")
                pending = {excerpt for excerpt in pending if not line.endswith(excerpt)}
        if stream.returncode != 0 or pending:
            raise ValueError(proof["id"] + ": the retained log must contain every recorded public receipt field")


def fetch(path):
    process = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True)
    return path, json.loads(process.stdout)


def gateway_error(exc):
    return re.search(r"\(HTTP (502|503|504)\)\s*\Z", exc.stderr or "")


def sleep_backoff(attempt):
    time.sleep(BACKOFF_SECONDS[attempt])


def fetch_with_retry(path):
    for attempt in range(len(BACKOFF_SECONDS) + 1):
        try:
            return fetch(path)
        except subprocess.CalledProcessError as exc:
            if attempt == len(BACKOFF_SECONDS) or not gateway_error(exc):
                raise
            sleep_backoff(attempt)


def jobs_page(path):
    # A gateway can also time out on a page of the run listing.
    for attempt in range(len(BACKOFF_SECONDS) + 1):
        try:
            return fetch(path)[1]
        except subprocess.CalledProcessError as exc:
            if attempt == len(BACKOFF_SECONDS) or not gateway_error(exc):
                raise
            sleep_backoff(attempt)


def listed_job(path, job_id):
    """Read every page so a second occurrence of the pinned job cannot go unnoticed."""
    jobs = {}
    page = 1
    total = None
    while total is None or len(jobs) < total:
        body = jobs_page(path if page == 1 else f"{path}&page={page}")
        if total is None:
            total = body["total_count"]
        if (type(total) is not int or body["total_count"] != total
                or not isinstance(body["jobs"], list) or not body["jobs"]):
            raise ValueError(path + ": incomplete or inconsistent job listing")
        for job in body["jobs"]:
            ident = job["id"]
            if type(ident) is not int or ident in jobs:
                raise ValueError(path + ": invalid or duplicate job ID")
            jobs[ident] = job
        page += 1
    if len(jobs) != total or job_id not in jobs:
        raise ValueError(f"{path}: expected exactly one job {job_id} in the complete run")
    return jobs[job_id]


def fetch_evidence(request):
    path, run = request
    if run is None:
        return fetch_with_retry(path)
    try:
        return fetch(path)
    except subprocess.CalledProcessError as exc:
        if not gateway_error(exc):
            raise
    # Only the transport changes. The caller checks the same job, runner, and steps.
    actions, job = path.rsplit("/jobs/", 1)
    return path, listed_job(f"{actions}/runs/{run}/jobs?filter=all&per_page=10", int(job))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sdk-archive", type=Path, help="also verify the bytes of the published SDK locally")
    parser.add_argument("--recheck-testflight-logs", action="store_true",
                        help="also match the saved observations against GitHub's time-limited logs")
    lock_group = parser.add_mutually_exclusive_group()
    lock_group.add_argument("--lock", type=Path,
                            help="verify immutable evidence fingerprints against a committed lock and run live HEAD and latest-release checks")
    lock_group.add_argument("--write-lock", type=Path,
                            help="verify every evidence record live against GitHub and write the deterministic lock file")
    args = parser.parse_args()
    matrix = read(ROOT)
    proofs = matrix["evidence"]
    locked = args.lock is not None
    if locked:
        verify_lock(args.lock, proofs)
    archives = [p for p in proofs if "archive" in p]
    if args.sdk_archive and len(archives) != 1:
        parser.error("--sdk-archive needs exactly one declared SDK")
    archive_jobs = []
    for proof in archives:
        archive = proof["archive"]
        if not locked:
            archive_jobs.append(dict(archive, id=proof["id"], repo=proof["repo"],
                                     name=archive["name_of_job"], kind="compile"))
        if args.sdk_archive:
            check_archive(args.sdk_archive, archive)
        elif not locked:
            download_and_check_archive(proof["repo"], proof["tag"], archive)
    active_proofs = proofs if locked else proofs + archive_jobs
    paths = {}
    for proof in active_proofs:
        for path in live_endpoints(proof, locked=locked):
            run = proof["run"] if proof["kind"] in JOB_TYPES and "/actions/jobs/" in path else None
            if paths.setdefault(path, run) != run:
                raise ValueError(path + ": conflicting pinned runs")
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results = dict(pool.map(fetch_evidence, sorted(paths.items())))
    for proof in active_proofs:
        if proof["kind"] == "testflight":
            if not locked:
                check_testflight(*(results[path] for path in endpoint(proof)), proof)
            if args.recheck_testflight_logs:
                recheck_testflight_logs(proof)
            continue
        for path in live_endpoints(proof, locked=locked):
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
    if args.write_lock:
        write_lock(args.write_lock, proofs)
    print("Verified %d unique API responses against %d evidence records." % (len(paths), len(proofs)))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
