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
                patch.object(audit, "sleep_backoff", lambda _attempt: None), \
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

    def test_current_inventory_excludes_retired_plugin_and_sdk_evidence(self):
        # A new implementation can qualify again with new evidence.
        self.assertNotIn(self.apple_sdk(), self.matrix["evidence"])
        for proof in self.matrix["evidence"]:
            if proof.get("repo") == "vapor" and "sandbox" in proof["features"]:
                self.assertNotEqual(proof.get("job"), 149375475438)
                self.assertNotEqual(proof.get("sha"), "b54c833a11ee9a04bdde1a8ccc0a33eb0ac5cb6b")

    def apple_sdk(self):
        # Exercise archive validation against the published v0.7.12 library, even
        # though the v0.8.14 release omits the standalone XCFramework.
        return json.loads((Path(__file__).parent / "apple-sdk-0.7.12.json").read_text())

    def test_sdk_claim_requires_the_correct_abi_job_and_actual_slices(self):
        historical = dict(self.matrix, evidence=[self.apple_sdk()])
        platforms.validate(historical)
        self.assertIn("Library only.", platforms.table(historical, "sdk", "ios"))
        for change in ("archive", "intel", "job"):
            matrix = copy.deepcopy(historical)
            proof = matrix["evidence"][0]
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

    def test_non_job_endpoints_retry_transient_gateway_errors_with_backoff(self):
        source_proof = next(p for p in self.matrix["evidence"] if p["kind"] == "source")
        pinned_path, head_path = audit.endpoint(source_proof)
        encoded = base64.b64encode(source_proof["symbol"].encode("utf-8")).decode("ascii")
        blob = {"type": "file", "content": encoded}
        sleeps = []
        responses = {pinned_path: [502, 503, blob], head_path: [504, blob]}

        def gh(command, **kwargs):
            self.assertEqual(command[:2], ["gh", "api"])
            response = responses[command[2]]
            if isinstance(response, list):
                response = response.pop(0)
            if isinstance(response, int):
                raise subprocess.CalledProcessError(1, command, stderr=f"gh: Server Error (HTTP {response})\n")
            return subprocess.CompletedProcess(command, 0, stdout=json.dumps(response))

        with patch.object(audit, "read", return_value={"evidence": [source_proof]}), \
                patch.object(audit.sys, "argv", [script.name]), \
                patch.object(audit.time, "sleep", side_effect=sleeps.append), \
                patch.object(audit.subprocess, "run", side_effect=gh), \
                contextlib.redirect_stdout(io.StringIO()):
            audit.main()
        self.assertEqual(sorted(sleeps), [1.0, 1.0, 2.0])

        release_proof = next(p for p in self.matrix["evidence"] if p["kind"] == "release" and "archive" not in p)
        tag_path, latest_path = audit.endpoint(release_proof)
        tag = release_proof["tag"]
        release_body = {
            "immutable": True,
            "tag_name": tag,
            "draft": False,
            "prerelease": False,
            "assets": [
                {"name": a.format(tag=tag, version=tag.lstrip("v")), "size": 64, "state": "uploaded"}
                for a in release_proof["assets"]
            ],
        }
        self.verify_responses(release_proof, {tag_path: [502, release_body], latest_path: [503, 504, release_body]})
        with self.assertRaises(subprocess.CalledProcessError):
            self.verify_responses(release_proof, {tag_path: 404, latest_path: release_body})

    def test_write_lock_and_lock_skip_historical_calls_while_running_live_checks(self):
        job_proof = copy.deepcopy(next(p for p in self.matrix["evidence"] if p["id"] == "local-file-import"))
        source_proof = copy.deepcopy(next(p for p in self.matrix["evidence"] if p["kind"] == "source"))
        sdk_proof = self.apple_sdk()
        proofs = [job_proof, source_proof, sdk_proof]

        job_path, = audit.endpoint(job_proof)
        archive = sdk_proof["archive"]
        archive_job_proof = dict(archive, id=sdk_proof["id"], repo=sdk_proof["repo"],
                                 name=archive["name_of_job"], kind="compile")
        archive_job_path, = audit.endpoint(archive_job_proof)
        pinned_src, head_src = audit.endpoint(source_proof)
        tag_rel, latest_rel = audit.endpoint(sdk_proof)

        def make_job(p):
            return {
                "id": p["job"], "run_id": p["run"], "head_sha": p["sha"], "name": p["name"],
                "status": "completed", "conclusion": "success", "labels": [p["runner"]],
                "steps": [{"name": s, "conclusion": "success"} for s in p["steps"]],
            }

        src_blob = {"type": "file", "content": base64.b64encode(source_proof["symbol"].encode()).decode()}
        tag = sdk_proof["tag"]
        sdk_release = {
            "immutable": True,
            "tag_name": tag,
            "draft": False,
            "prerelease": False,
            "assets": [
                {
                    "name": a.format(tag=tag, version=tag.lstrip("v")),
                    "size": 128,
                    "state": "uploaded",
                    "digest": "sha256:" + archive["sha256"],
                }
                for a in sdk_proof["assets"]
            ],
        }

        with tempfile.TemporaryDirectory() as temp:
            lock_path = Path(temp) / "platforms.lock.json"
            full_responses = {
                job_path: make_job(job_proof),
                archive_job_path: make_job(archive_job_proof),
                pinned_src: src_blob,
                head_src: src_blob,
                tag_rel: sdk_release,
                latest_rel: sdk_release,
            }
            called_write = []
            downloads_write = []

            def gh_write(command, **kwargs):
                called_write.append(command[2])
                return subprocess.CompletedProcess(command, 0, stdout=json.dumps(full_responses[command[2]]))

            with patch.object(audit, "read", return_value={"evidence": proofs}), \
                    patch.object(audit.sys, "argv", [script.name, "--write-lock", str(lock_path)]), \
                    patch.object(audit, "download_and_check_archive", side_effect=lambda *a: downloads_write.append(a)), \
                    patch.object(audit.subprocess, "run", side_effect=gh_write), \
                    contextlib.redirect_stdout(io.StringIO()):
                audit.main()

            self.assertEqual(len(downloads_write), 1)
            self.assertEqual(set(called_write), set(full_responses))
            saved = json.loads(lock_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["format"], 1)
            self.assertEqual(sorted(saved["evidence"]), sorted(p["id"] for p in proofs))

            # Under --lock, only mutable default-branch source and /releases/latest run, and no pinned SDK zip downloads.
            called_locked = []
            downloads_locked = []
            live_only = {head_src: src_blob, latest_rel: sdk_release}

            def gh_locked(command, **kwargs):
                path = command[2]
                if path not in live_only:
                    raise AssertionError(f"unexpected historical API call under --lock: {path}")
                called_locked.append(path)
                return subprocess.CompletedProcess(command, 0, stdout=json.dumps(live_only[path]))

            with patch.object(audit, "read", return_value={"evidence": proofs}), \
                    patch.object(audit.sys, "argv", [script.name, "--lock", str(lock_path)]), \
                    patch.object(audit, "download_and_check_archive", side_effect=lambda *a: downloads_locked.append(a)), \
                    patch.object(audit.subprocess, "run", side_effect=gh_locked), \
                    contextlib.redirect_stdout(io.StringIO()):
                audit.main()

            self.assertEqual(downloads_locked, [])
            self.assertEqual(set(called_locked), {head_src, latest_rel})

            # Live checks still catch regressions on main HEAD or latest release even when --lock is active.
            broken_head = {"type": "file", "content": base64.b64encode(b"removed").decode()}
            with self.assertRaisesRegex(ValueError, "symbol"), \
                    patch.object(audit, "read", return_value={"evidence": proofs}), \
                    patch.object(audit.sys, "argv", [script.name, "--lock", str(lock_path)]), \
                    patch.object(audit.subprocess, "run", side_effect=lambda cmd, **kw: subprocess.CompletedProcess(
                        cmd, 0, stdout=json.dumps({head_src: broken_head, latest_rel: sdk_release}[cmd[2]]))), \
                    contextlib.redirect_stdout(io.StringIO()):
                audit.main()

            missing_sdk = dict(sdk_release, tag_name="v0.8.14", assets=[])
            with self.assertRaisesRegex(ValueError, "latest SDK"), \
                    patch.object(audit, "read", return_value={"evidence": proofs}), \
                    patch.object(audit.sys, "argv", [script.name, "--lock", str(lock_path)]), \
                    patch.object(audit.subprocess, "run", side_effect=lambda cmd, **kw: subprocess.CompletedProcess(
                        cmd, 0, stdout=json.dumps({head_src: src_blob, latest_rel: missing_sdk}[cmd[2]]))):
                audit.main()

            # Mutating or adding a proof in platforms.json without refreshing platforms.lock.json fails closed.
            mutated = copy.deepcopy(proofs)
            mutated[0]["steps"].append("Extra step")
            with self.assertRaisesRegex(ValueError, "--write-lock"), \
                    patch.object(audit, "read", return_value={"evidence": mutated}), \
                    patch.object(audit.sys, "argv", [script.name, "--lock", str(lock_path)]):
                audit.main()

            added = copy.deepcopy(proofs) + [dict(job_proof, id="added-proof")]
            with self.assertRaisesRegex(ValueError, "--write-lock"), \
                    patch.object(audit, "read", return_value={"evidence": added}), \
                    patch.object(audit.sys, "argv", [script.name, "--lock", str(lock_path)]):
                audit.main()
