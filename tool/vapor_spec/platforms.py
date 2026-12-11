# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Render support and its evidence from the canonical platform inventory."""

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from .problems import Fatal, Problem


LEVELS = {
    "vendor": "Vendor documentation",
    "source": "In source",
    "compile": "Build checked",
    "simulator": "Simulator run",
    "emulator": "Emulator run",
    "runtime": "Hosted run",
    "device": "Device run",
    "testflight": "Internal TestFlight",
    "release": "Published",
    "deployment": "Deployed",
}
JOB_TYPES = {"testflight", "compile", "simulator", "emulator", "runtime", "device", "deployment"}
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
REPO = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SHA = re.compile(r"[0-9a-f]{40}")

# GitHub standard hosted runner OS and CPU, for the images used by these receipts.
# A new architecture must qualify its own runner before a feature may claim it.
HOSTED_TARGETS = {
    "macos-26": {"mac"}, "macos-15": {"mac"}, "macos-latest": {"mac"},
    "ubuntu-latest": {"linux-gnu", "linux-musl"}, "ubuntu-24.04": {"linux-gnu", "linux-musl"},
    "ubuntu-22.04": {"linux-gnu", "linux-musl"}, "ubuntu-24.04-arm": {"linux-arm"},
    "windows-2025": {"windows-x64"}, "windows-11-arm": {"windows-arm"},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def strings(items, allowed):
    return (isinstance(items, list) and all(isinstance(i, str) and i in allowed for i in items)
            and len(set(items)) == len(items))


def job_fields(proof, name, ident):
    require(all(type(proof.get(k)) is int and proof[k] > 0 for k in ("job", "run"))
            and all(isinstance(proof.get(k), str) and proof[k].strip() for k in (name, "runner"))
            and isinstance(proof.get("sha"), str) and SHA.fullmatch(proof["sha"]),
            "expected a pinned hosted job and runner in " + ident)
    steps = proof.get("steps")
    require(isinstance(steps, list) and steps and all(isinstance(s, str) and s.strip() for s in steps),
            "name each successful qualification step in " + ident)


def validate_archive(proof, ident):
    archive = proof.get("archive")
    require(isinstance(archive, dict) and archive.get("name") in proof["assets"]
            and isinstance(archive.get("sha256"), str)
            and re.fullmatch(r"[a-f0-9]{64}", archive["sha256"])
            and isinstance(archive.get("info"), str) and archive["info"].endswith(".xcframework/Info.plist"),
            "published Apple SDK evidence needs the exact archive and digest in " + ident)
    slices = archive.get("slices")
    require(isinstance(slices, dict), "missing SDK slices in " + ident)
    expected = {"mac": ("macos", {"arm64"}), "mac-intel": ("macos", {"x86_64"}),
                "ios": ("ios", {"arm64"}), "ios-sim": ("ios-simulator", {"arm64", "x86_64"})}
    for target in proof["platforms"]:
        require(target in expected, "no Apple SDK slice covers " + target)
        platform, required = expected[target]
        archs = slices.get(platform, [])
        require(strings(archs, {"arm64", "x86_64"}) and required <= set(archs),
                "missing SDK architecture for " + target)
    job_fields(archive, "name_of_job", ident)


def validate(data):
    require(isinstance(data, dict) and data.get("format") == 1, "unknown platform matrix format")
    platforms, features = data.get("platforms"), data.get("features")
    for name, values in (("platforms", platforms), ("features", features)):
        require(isinstance(values, dict) and values and all(ID.fullmatch(k) for k in values),
                "invalid " + name)
    for title in platforms.values():
        require(isinstance(title, str) and title.strip(), "missing platform name")
    for fid, feature in features.items():
        require(isinstance(feature, dict) and isinstance(feature.get("name"), str)
                and feature["name"].strip() and strings(feature.get("requested"), platforms),
                "invalid feature " + fid)
    seen = set()
    require(isinstance(data.get("evidence"), list), "missing evidence list")
    for proof in data["evidence"]:
        require(isinstance(proof, dict), "invalid evidence")
        ident, kind = proof.get("id"), proof.get("kind")
        require(isinstance(ident, str) and ID.fullmatch(ident) and ident not in seen,
                "invalid or duplicate evidence id: %s" % ident)
        seen.add(ident)
        require(isinstance(kind, str) and kind in LEVELS, "unknown evidence kind in " + ident)
        require(proof.get("features") and strings(proof["features"], features)
                and proof.get("platforms") and strings(proof["platforms"], platforms),
                "unknown or duplicate feature/platform in " + ident)
        require(isinstance(proof.get("detail"), str) and proof["detail"].strip(),
                "missing qualification scope in " + ident)
        if kind == "vendor":
            url = urlsplit(proof.get("url", ""))
            require(url.scheme == "https" and url.hostname and not url.username,
                    "vendor evidence needs an HTTPS documentation URL in " + ident)
            continue
        require(isinstance(proof.get("repo"), str) and REPO.fullmatch(proof["repo"]),
                "invalid Vapor repository in " + ident)
        if kind == "release":
            require(isinstance(proof.get("tag"), str) and re.fullmatch(r"v[0-9][0-9A-Za-z.-]*", proof["tag"])
                    and isinstance(proof.get("assets"), list) and proof["assets"]
                    and all(isinstance(a, str) and re.fullmatch(r"[A-Za-z0-9_{}.-]+", a) for a in proof["assets"]),
                    "released availability needs a tag and named assets in " + ident)
            if "sdk" in proof["features"] and any(t in {"mac", "mac-intel", "ios", "ios-sim"} for t in proof["platforms"]):
                validate_archive(proof, ident)
            continue
        require(isinstance(proof.get("sha"), str) and SHA.fullmatch(proof["sha"]),
                "missing exact commit in " + ident)
        if kind == "source":
            require(isinstance(proof.get("path"), str) and not proof["path"].startswith("/")
                    and ".." not in proof["path"].split("/") and proof["path"],
                    "missing source path in " + ident)
            require(isinstance(proof.get("symbol"), str) and proof["symbol"].strip(),
                    "missing source symbol in " + ident)
            continue
        job_fields(proof, "name", ident)
        if kind == "testflight":
            product, observed = proof.get("product"), proof.get("observed")
            require(isinstance(product, dict) and isinstance(product.get("tag"), str)
                    and re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", product["tag"])
                    and isinstance(product.get("sha"), str) and SHA.fullmatch(product["sha"])
                    and type(product.get("build")) is int and product["build"] > 0,
                    "internal TestFlight delivery requires the checked-out product tag, SHA and build in " + ident)
            bundle_ids = ["town.vapor.ios", "town.vapor.ios.share"] if "share" in proof["features"] else ["town.vapor.ios"]
            version_build = f"{product['tag'][1:]} ({product['build']})"
            require(isinstance(observed, dict) and isinstance(observed.get("signer_serial"), str)
                    and re.fullmatch(r"[0-9A-F]{2,40}", observed["signer_serial"])
                    and observed.get("signed_bundles") == bundle_ids and observed.get("processing") == "VALID"
                    and observed.get("team_assignment") in {"all-builds", "added"}
                    and observed.get("team_build_row") == [version_build, "Testing"],
                    "missing observed signed targets or processed internal Team build row in " + ident)
            require(proof["platforms"] == ["ios"] and proof["repo"] == "vapor-mac"
                    and type(proof.get("upload_job")) is int and proof["upload_job"] > 0
                    and proof["upload_job"] != proof["job"]
                    and "Wait, then add the build to the internal group" in proof["steps"],
                    "internal TestFlight delivery requires upload and group processing receipts in " + ident)
        for target in proof["platforms"]:
            if kind == "runtime":
                require(target in HOSTED_TARGETS.get(proof["runner"], set()),
                        "hosted runner architecture and platform disagree in " + ident)
            if kind == "device":
                require(target in {"ios", "android"} and "self-hosted" == proof["runner"],
                        "a hosted job or simulator cannot establish physical-device evidence in " + ident)
            if kind == "simulator":
                require(target == "ios-sim", "simulator evidence cannot cover " + target)
            if kind == "emulator":
                require(target == "android-emu", "emulator evidence cannot cover " + target)
            if target in {"ios", "android"}:
                require(kind in {"device", "testflight"}, "a build or hosted run cannot establish device execution in " + ident)
    return data


def read(root):
    try:
        return validate(json.loads((Path(root) / "platforms.json").read_text(encoding="utf-8")))
    except (ValueError, OSError, TypeError) as err:
        raise Fatal(Problem("platforms.json", 1, str(err), "correct the capability or its evidence", malformed=True))


def url(proof):
    if proof["kind"] == "vendor":
        return proof["url"]
    base = "https://github.com/vaportown/" + proof["repo"]
    if proof["kind"] == "release":
        return base + "/releases/tag/" + proof["tag"]
    if proof["kind"] == "source":
        return base + "/blob/" + proof["sha"] + "/" + proof["path"]
    return "%s/actions/runs/%s/job/%s" % (base, proof["run"], proof["job"])


def tier(proofs):
    kinds = {proof["kind"] for proof in proofs}
    if kinds & {"release", "deployment"}:
        return "Released"
    if kinds & {"runtime", "simulator", "emulator", "device"}:
        return "Built and tested"
    if "testflight" in kinds:
        return "Beta delivered"
    if "compile" in kinds:
        return "Seam kept"
    return "Unqualified"


def table(data, feature=None, platform=None):
    targets = [platform] if platform else list(data["platforms"])
    first = ["Feature"] + [data["platforms"][t] for t in targets]
    rows = [first, ["---"] * len(first)]
    used = []
    for fid, spec in data["features"].items():
        if feature and feature != fid:
            continue
        row = [spec["name"]]
        for t in targets:
            cell = [p for p in data["evidence"] if fid in p["features"] and t in p["platforms"]]
            if cell:
                used.extend(p for p in cell if p not in used)
                row.append(tier(cell) + " (" + ", ".join("[%s](%s)" % (LEVELS[p["kind"]], url(p)) for p in cell) + ")")
            else:
                row.append("Requested" if t in spec["requested"] else "Unverified")
        rows.append(row)
    result = "".join("| " + " | ".join(row) + " |\n" for row in rows)
    if used:
        result += "\nEvidence scope\n\n"
        for proof in used:
            result += "- [%s](%s) %s\n" % (proof["id"], url(proof), proof["detail"])
    return result
