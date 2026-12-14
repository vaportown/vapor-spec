# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

import base64
import contextlib
import copy
import importlib.util
import io
import json
import hashlib
import plistlib
import subprocess
import tempfile
import zipfile
import unittest
from pathlib import Path
from unittest.mock import patch

from helpers import ROOT, run
from vapor_spec import platforms

script = importlib.util.spec_from_file_location("evidence", Path(ROOT) / "scripts/check-platform-evidence.py")
audit = importlib.util.module_from_spec(script)
script.loader.exec_module(audit)


class PlatformTests(unittest.TestCase):
    def setUp(self):
        self.matrix = json.loads((Path(ROOT) / "platforms.json").read_text())

    def verify_responses(self, proof, responses):
        def gh(command, **kwargs):
            self.assertEqual(command[:2], ["gh", "api"])
            response = responses[command[2]]
            if isinstance(response, list):
                response = response.pop(0)
            if isinstance(response, int):
                raise subprocess.CalledProcessError(1, command, stderr=f"gh: Server Error (HTTP {response})\n")
            return subprocess.CompletedProcess(command, 0, stdout=json.dumps(response))

        with patch.object(audit, "read", return_value={"evidence": [proof]}), \
                patch.object(audit.sys, "argv", [script.name]), \
                patch.object(audit.subprocess, "run", side_effect=gh), \
                contextlib.redirect_stdout(io.StringIO()):
            audit.main()

    def test_run_listing_can_supply_only_the_exact_pinned_job(self):
        proof = next(p for p in self.matrix["evidence"] if p["id"] == "local-file-import")
        path, = audit.endpoint(proof)
        listing = f"repos/vaportown/{proof['repo']}/actions/runs/{proof['run']}/jobs?filter=all&per_page=10"
        job = dict(id=proof["job"], run_id=proof["run"], head_sha=proof["sha"], name=proof["name"],
                   status="completed", conclusion="success", labels=[proof["runner"]],
                   steps=[dict(name=s, conclusion="success") for s in proof["steps"]])
        other = dict(job, id=job["id"] + 1)
        self.verify_responses(proof, {path: job})
        for status in (502, 503, 504):
            with self.subTest(status=status):
                self.verify_responses(proof, {path: status, listing: [status, {"total_count": 2, "jobs": [other]}],
                                              listing + "&page=2": {"total_count": 2, "jobs": [job]}})
        for jobs in ([], [other], [job, job], [dict(job, run_id=1)], [dict(job, head_sha="0" * 40)],
                     [dict(job, labels=[])], [dict(job, steps=[])], [dict(job, conclusion="failure")]):
            with self.subTest(jobs=jobs), self.assertRaises(ValueError):
                self.verify_responses(proof, {path: 502, listing: {"total_count": len(jobs), "jobs": jobs}})
        with self.assertRaises(ValueError):
            self.verify_responses(proof, {path: 502, listing: {"total_count": 2, "jobs": [job]},
                                          listing + "&page=2": {"total_count": 2, "jobs": []}})
        for status in (401, 403, 404, 429, 500):
            with self.subTest(status=status), self.assertRaises(subprocess.CalledProcessError):
                self.verify_responses(proof, {path: status})
        for errors in ([502, 503, 504], [403]):
            with self.assertRaises(subprocess.CalledProcessError):
                self.verify_responses(proof, {path: 502, listing: errors})
            self.assertEqual(errors, [])
        with self.assertRaises(ValueError):
            self.verify_responses(proof, {path: dict(job, conclusion="failure")})

    def test_supplier_engine_and_source_do_not_mark_a_surface_shipped(self):
        code, table = run(["platforms", "--feature", "browser", "--platform", "windows-x64"], ROOT)
        self.assertEqual(code, 0)
        self.assertIn("Requested", table)
        self.assertNotIn("Released", table)
        self.assertEqual(platforms.tier([{"kind": "vendor"}, {"kind": "source"}]), "Unqualified")
        self.assertIn("[Published]", platforms.table(self.matrix, "host", "linux-musl"))

    def test_malformed_scope_and_simulator_substitution_are_refused(self):
        for transform in [
            lambda p: p.update(platforms=["ios"]),
            lambda p: p.update(platforms=["android-emu"]),
            lambda p: p.update(features=["unknown"]),
            lambda p: p.update(steps=[]),
            lambda p: p.update(sha="main"),
        ]:
            matrix = copy.deepcopy(self.matrix)
            proof = next(p for p in matrix["evidence"] if p["id"] == "mac-surface")
            transform(proof)
            with self.assertRaises(ValueError):
                platforms.validate(matrix)

    def test_runtime_cannot_move_between_cpu_architectures(self):
        for ident, target in (("mac-surface", "mac-intel"), ("webview2-host", "windows-arm"),
                              ("webkitgtk-sandboxed", "linux-arm")):
            matrix = copy.deepcopy(self.matrix)
            proof = next(p for p in matrix["evidence"] if p["id"] == ident)
            proof["platforms"] = [target]
            with self.assertRaisesRegex(ValueError, "architecture"):
                platforms.validate(matrix)

    def test_apps_distinguish_distribution_from_preview_and_terminal_tests(self):
        # spec[verify platform.tier.one-table]
        # Keep newer releases from hiding a misplaced preview or hosted test.
        coverage = copy.deepcopy(self.matrix)
        coverage["evidence"] = [p for p in coverage["evidence"] if p["id"] in {
            "apps-mac", "apps-terminal", "apps-windows", "apps-android-build",
            "apps-android-emulator", "apps-ios-simulator",
        }]
        for target, label, receipt in (
            ("mac", "Released", "apps-mac"),
            ("mac-intel", "Released", "apps-mac"),
            ("linux-gnu", "Released", "apps-terminal"),
            ("linux-musl", "Released", "apps-terminal"),
            ("linux-arm", "Released", "apps-terminal"),
            ("windows-x64", "Built and tested", "apps-windows"),
            ("android-arm64", "Build checked", "apps-android-build"),
            ("android-emu", "Emulator run", "apps-android-emulator"),
            ("ios-sim", "Simulator run", "apps-ios-simulator"),
        ):
            with self.subTest(target=target):
                table = platforms.table(coverage, "apps", target)
                self.assertIn(label, table)
                self.assertIn(f"[{receipt}]", table)
        for target in ("windows-arm", "android", "ios", "web"):
            with self.subTest(target=target):
                self.assertNotIn("Evidence scope", platforms.table(coverage, "apps", target))

    def test_android_kotlin_compiles_for_arm64_without_certifying_phone_execution(self):
        self.assertIn("Build checked", platforms.table(self.matrix, "sdk", "android-arm64"))
        self.assertIn("Requested", platforms.table(self.matrix, "sdk", "android"))
        for kind, target in (("compile", "android"), ("runtime", "android-arm64"),
                             ("emulator", "android-arm64"), ("device", "android-arm64")):
            matrix = copy.deepcopy(self.matrix)
            proof = next(p for p in matrix["evidence"] if p["id"] == "android-arm64-kotlin")
            proof.update(kind=kind, platforms=[target])
            with self.assertRaises(ValueError):
                platforms.validate(matrix)

    def test_sdk_claim_requires_the_correct_abi_job_and_actual_slices(self):
        self.assertIn("Library only.", platforms.table(self.matrix, "sdk", "ios"))
        for change in ("archive", "intel", "job"):
            matrix = copy.deepcopy(self.matrix)
            proof = next(p for p in matrix["evidence"] if p["id"] == "apple-sdk")
            if change == "archive":
                del proof["archive"]
            elif change == "intel":
                proof["archive"]["slices"]["macos"] = ["arm64"]
            else:
                del proof["archive"]["sha"]
            with self.assertRaises(ValueError):
                platforms.validate(matrix)
        with tempfile.TemporaryDirectory() as temp:
            zip_path = Path(temp, "sdk.zip")
            info = "Example.xcframework/Info.plist"
            item = {"SupportedPlatform": "macos", "SupportedArchitectures": ["arm64"],
                    "LibraryIdentifier": "macos-arm64", "LibraryPath": "libexample.a"}
            with zipfile.ZipFile(zip_path, "w") as package:
                package.writestr(info, plistlib.dumps({"AvailableLibraries": [item]}))
                package.writestr("Example.xcframework/macos-arm64/libexample.a", b"example")
            archive = {"info": info, "sha256": hashlib.sha256(zip_path.read_bytes()).hexdigest(),
                       "slices": {"macos": ["arm64"]}}
            audit.check_archive(zip_path, archive)
            archive["slices"]["macos"].append("x86_64")
            with self.assertRaisesRegex(ValueError, "architecture"):
                audit.check_archive(zip_path, archive)

    def test_internal_beta_requires_the_same_successful_upload_and_group_run(self):
        proof = next(p for p in self.matrix["evidence"] if p["id"] == "ios-share-internal-beta")
        self.assertEqual(platforms.tier([proof]), "Beta delivered")
        self.assertIn("Internal TestFlight", platforms.table(self.matrix, "share", "ios"))
        self.assertNotIn("Device run", platforms.table(self.matrix, "share", "ios"))
        processing = {"id": proof["job"], "run_id": proof["run"], "head_sha": proof["sha"],
                      "name": proof["name"], "status": "completed", "conclusion": "success",
                      "labels": [proof["runner"]],
                      "steps": [{"name": n, "conclusion": "success"} for n in proof["steps"]]}
        upload = dict(processing, id=proof["upload_job"], name="Archive and upload", labels=["macos-26"],
                      steps=[{"name": n, "conclusion": "success"} for n in
                             ["Check out the release tag", "Version", "Verify the signed IPA", "Upload the verified IPA to TestFlight"]])
        run = {"id": proof["run"], "head_sha": proof["sha"], "path": ".github/workflows/ios-testflight.yml",
               "status": "completed", "conclusion": "success", "event": "workflow_dispatch", "head_branch": "main"}
        product = proof["product"]
        ref = {"ref": "refs/tags/" + product["tag"], "object": {"type": "commit", "sha": product["sha"]}}
        project = ('    MARKETING_VERSION: "0.14.17"\n    CURRENT_PROJECT_VERSION: "60"\n'
                   '        PRODUCT_BUNDLE_IDENTIFIER: town.vapor.ios\n'
                   '        PRODUCT_BUNDLE_IDENTIFIER: town.vapor.ios.share\n')
        def manifest(source):
            return {"path": "ios/project.yml", "encoding": "base64", "content": base64.b64encode(source.encode())}
        audit.check_testflight(processing, upload, run, ref, manifest(project), proof)
        job_path, upload_path, run_path, ref_path, manifest_path = audit.endpoint(proof)
        listing = run_path + "/jobs?filter=all&per_page=10"
        response = {job_path: processing, upload_path: 503, run_path: run, ref_path: ref,
                    manifest_path: dict(manifest(project), content=manifest(project)["content"].decode()),
                    listing: {"total_count": 2, "jobs": [processing, upload]}}
        self.verify_responses(proof, response)
        with self.assertRaises(ValueError):
            self.verify_responses(proof, {**response, listing: {
                "total_count": 2, "jobs": [processing, dict(upload, steps=[])]}})
        with self.assertRaises(subprocess.CalledProcessError):
            self.verify_responses(proof, {**response, upload_path: upload, run_path: 502})
        # A later workflow commit may legitimately dispatch this exact older product.
        later = "b" * 40
        audit.check_testflight(dict(processing, head_sha=later), dict(upload, head_sha=later), dict(run, head_sha=later),
                               ref, manifest(project), dict(proof, sha=later))
        for source, product_ref in [(project, dict(ref, object={"type": "commit", "sha": later})),
                                    (project.replace('"60"', '"59"'), ref),
                                    (project.replace("town.vapor.ios.share", "town.vapor.historical"), ref)]:
            with self.assertRaises(ValueError):
                audit.check_testflight(processing, upload, run, product_ref, manifest(source), proof)
        for values in [(dict(processing, steps=[]), upload, run),
                       (processing, dict(upload, run_id=1), run), (processing, dict(upload, steps=[]), run),
                       (processing, upload, dict(run, path=".github/workflows/build.yml")),
                       (processing, upload, dict(run, conclusion="cancelled"))]:
            with self.assertRaises(ValueError):
                audit.check_testflight(*values, ref, manifest(project), proof)
        for change in (lambda p: p.update(platforms=["ios-sim"]),
                       lambda p: p["observed"].update(signed_bundles=["town.vapor.ios"]),
                       lambda p: p["observed"].update(team_build_row=["0.14.16 (59)", "Testing"]),
                       lambda p: p["observed"].update(team_assignment="unknown"),
                       lambda p: p["product"].update(sha="main")):
            changed = copy.deepcopy(self.matrix)
            change(next(p for p in changed["evidence"] if p["id"] == proof["id"]))
            with self.assertRaises(ValueError):
                platforms.validate(changed)

    def test_latest_release_must_retain_checked_assets_and_immutability(self):
        release = {"immutable": True, "tag_name": "v8.1", "draft": False, "prerelease": False,
                   "assets": [{"name": "app-8.1.zip", "size": 150, "state": "uploaded"}]}
        audit.check_release(release, "example", ["app-{version}.zip"])
        for changes in [{"immutable": False}, {"assets": []}, {"draft": True}, {"prerelease": True}]:
            with self.assertRaises(ValueError):
                audit.check_release(dict(release, **changes), "example", ["app-{version}.zip"])

    def test_skipped_step_wrong_host_or_wrong_commit_cannot_verify_runtime(self):
        proof = next(p for p in self.matrix["evidence"] if p["id"] == "mac-surface")
        job = {"id": proof["job"], "run_id": proof["run"], "name": proof["name"],
               "head_sha": proof["sha"], "status": "completed", "conclusion": "success",
               "labels": [proof["runner"]], "steps": [{"name": s, "conclusion": "success"} for s in proof["steps"]]}
        audit.check_job(job, proof)
        for changes in [{"head_sha": "0" * 40}, {"labels": ["windows-2025"]},
                        {"steps": [{"name": s, "conclusion": "skipped"} for s in proof["steps"]]}]:
            with self.assertRaises(ValueError):
                audit.check_job(dict(job, **changes), proof)
