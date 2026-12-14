# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""rollup: suite-wide statement coverage, critical verification gate, and pin drift."""

import json
import os
import subprocess
import tempfile
import textwrap
import unittest

from helpers import BEHAVIOUR, COMMIT, COMPONENTS, GLOSSARY, run, write


def git_init_and_commit(root: str, message: str = "init") -> str:
    git = ["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    if not os.path.isdir(os.path.join(root, ".git")):
        subprocess.run(git + ["init", "-q"], check=True)
    subprocess.run(git + ["add", "-A"], check=True)
    subprocess.run(git + ["commit", "-q", "--allow-empty", "-m", message], check=True)
    proc = subprocess.run(git + ["rev-parse", "HEAD"], stdout=subprocess.PIPE, check=True)
    return proc.stdout.decode("utf-8").strip()


class RollupTests(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory(prefix="vapor-spec-rollup-")
        self.tmp = self._temp.name
        self.addCleanup(self._temp.cleanup)

    def build_spec_repo(self, extra_behaviour: str = "") -> tuple:
        spec_root = os.path.join(self.tmp, "spec")
        comps = json.loads(json.dumps(COMPONENTS))
        comps["components"]["spec"] = {"repositories": ["example/vapor-spec"], "is": "The spec"}
        comps["components"]["guides"] = {"repositories": ["example/org-guides"], "is": "The guides"}
        comps["areas"].append("spec")
        meta_stmt = textwrap.dedent("""\

            spec[spec.meta.only]
            The spec repository MUST keep its own format valid.
            - status: accepted
            - source: owner 2026-12-07
            - applies: spec, guides
            - evidence: test
            """)
        write(spec_root, "components.json", json.dumps(comps, indent=2))
        write(spec_root, "glossary.md", GLOSSARY)
        write(spec_root, "behaviour/main.md", BEHAVIOUR + meta_stmt + extra_behaviour)
        code, out = run(["build"], spec_root)
        self.assertEqual(code, 0, out)
        sha = git_init_and_commit(spec_root, "spec base")
        return spec_root, sha

    def make_repo(self, name: str, spec_root: str, commit_sha: str, components: list, files: dict,
                  evidence: dict = None) -> str:
        repo_root = os.path.join(self.tmp, name)
        os.makedirs(repo_root, exist_ok=True)
        for rel, content in files.items():
            write(repo_root, rel, content)
        code, out = run(["sync", os.path.join(spec_root, "index.json"), "--commit", commit_sha], repo_root)
        self.assertEqual(code, 0, out)
        repo_cfg = {"components": components}
        if evidence:
            repo_cfg["evidence"] = evidence
        write(repo_root, ".spec/repo.json", json.dumps(repo_cfg, indent=2))
        git_init_and_commit(repo_root, "initial files")
        code, out = run(["ledger", "--init"], repo_root)
        self.assertEqual(code, 0, out)
        git_init_and_commit(repo_root, "ledger")
        return repo_root

    def test_multi_repo_aggregation_filters_and_gate(self):
        spec_root, sha = self.build_spec_repo()
        # BEHAVIOUR has:
        # - session.rotation.no-stale-stop: accepted, applies: core, critical: yes, evidence: test, budget
        # - session.fuel.stop+2: accepted, applies: core, tui, critical: no
        # - routing.plan.store: proposed, applies: core, critical: no
        # - routing.old.rule: retired
        # - naming.site.only: accepted, applies: web, critical: no
        # - spec.meta.only: accepted, applies: spec, guides
        core_repo = self.make_repo(
            "core-app",
            spec_root,
            sha,
            ["core"],
            {
                "src/lib.rs": (
                    "// spec[verify session.rotation.no-stale-stop]\n"
                    "// spec[verify session.fuel.stop+2]\n"
                    "// spec[impl routing.plan.store]\n"
                ),
                "budgets.json": '{"rotation_ms": 5}\n',
            },
            evidence={
                "session.rotation.no-stale-stop": [
                    {"kind": "budget", "file": "budgets.json", "key": "rotation_ms"}
                ]
            },
        )
        tui_repo = self.make_repo(
            "tui-app",
            spec_root,
            sha,
            ["tui"],
            {"src/ui.rs": "// spec[impl session.fuel.stop+2]\n"},
        )

        # Run from inside spec_root: web is unpinned, spec/guides excluded by default, retired excluded.
        code, out = run(["rollup", "--json", core_repo, tui_repo], spec_root)
        self.assertEqual(code, 0, out)
        data = json.loads(out)
        self.assertTrue(data["pin_alignment"]["aligned"])
        self.assertEqual(data["totals"], {
            "declared_unverified": 2,
            "implemented": 2,
            "missing": 1,
            "total": 4,
            "unverified_critical": 0,
            "verified": 1,
        })
        self.assertEqual(data["unverified_critical"], [])
        by_id = {s["id"]: s for s in data["statements"]}
        self.assertNotIn("routing.old.rule", by_id)
        self.assertNotIn("spec.meta.only", by_id)
        self.assertEqual(by_id["session.rotation.no-stale-stop"]["state"], "verified")
        self.assertEqual(by_id["session.rotation.no-stale-stop"]["verify"], ["core-app:src/lib.rs:1"])
        self.assertEqual(by_id["session.fuel.stop"]["components"], {"core": "verified", "tui": "implemented"})
        self.assertEqual(by_id["session.fuel.stop"]["state"], "implemented")
        self.assertEqual(by_id["naming.site.only"]["components"], {"web": "unpinned"})
        self.assertEqual(by_id["naming.site.only"]["state"], "missing")

        # --critical --require-verified passes (exit 0) because the sole critical rule is verified in core.
        code, text_out = run(["rollup", "--critical", "--require-verified", core_repo, tui_repo], spec_root)
        self.assertEqual(code, 0, text_out)
        self.assertIn("pins: aligned", text_out)
        self.assertIn("passed", text_out)

        # --accepted --require-verified fails (exit 1) because session.fuel.stop+2 is only implemented in tui.
        code, fail_out = run(["rollup", "--accepted", "--require-verified", core_repo, tui_repo], spec_root)
        self.assertEqual(code, 1, fail_out)
        self.assertIn("failed: 1 statement is unverified in declared components", fail_out)

        # Once tui verifies session.fuel.stop+2, --accepted --require-verified passes even though web is unpinned.
        write(tui_repo, "src/ui.rs", "// spec[verify session.fuel.stop+2]\n")
        git_init_and_commit(tui_repo, "verify tui")
        code, pass_out = run(["rollup", "--accepted", "--require-verified", core_repo, tui_repo], spec_root)
        self.assertEqual(code, 0, pass_out)

        # --component spec explicitly includes meta-component statements.
        code, meta_json = run(["rollup", "--component", "spec", "--json", core_repo], spec_root)
        self.assertEqual(code, 0, meta_json)
        meta_data = json.loads(meta_json)
        self.assertEqual([s["id"] for s in meta_data["statements"]], ["spec.meta.only"])
        self.assertEqual(meta_data["statements"][0]["components"], {"spec": "unpinned"})

    def test_best_state_across_multiple_repos_for_same_component_and_outside_spec(self):
        spec_root, sha = self.build_spec_repo()
        repo_a = self.make_repo(
            "core-one",
            spec_root,
            sha,
            ["core"],
            {"src/a.rs": "// spec[impl session.rotation.no-stale-stop]\n"},
        )
        repo_b = self.make_repo(
            "core-two",
            spec_root,
            sha,
            ["core"],
            {"src/b.rs": "// spec[verify session.rotation.no-stale-stop]\n"},
        )
        outside = os.path.join(self.tmp, "outside")
        os.makedirs(outside, exist_ok=True)

        # Run from outside any spec/product directory without --spec-root (uses first repo's .spec/index.json).
        code, out = run(["rollup", "--critical", "--require-verified", "--json", repo_a, repo_b], outside)
        self.assertEqual(code, 0, out)
        data = json.loads(out)
        self.assertTrue(data["ok"])
        self.assertEqual(data["statements"][0]["components"], {"core": "verified"})
        self.assertEqual(data["statements"][0]["verify"], ["core-two:src/b.rs:1"])

    def test_pin_drift_and_version_bump_detection(self):
        extra = textwrap.dedent("""\

            spec[routing.caller.guard]
            The router MUST verify the caller.
            - status: accepted
            - source: owner 2026-12-07
            - applies: core
            - evidence: test
            - critical: yes
            """)
        spec_root, sha_v1 = self.build_spec_repo(extra_behaviour=extra)
        stale_repo = self.make_repo(
            "stale-core",
            spec_root,
            sha_v1,
            ["core"],
            {
                "src/lib.rs": (
                    "// spec[verify session.rotation.no-stale-stop]\n"
                    "// spec[verify routing.caller.guard]\n"
                )
            },
        )

        # Bump routing.caller.guard to +2 in spec_root and commit a second repo pinned to sha_v2.
        beh_path = os.path.join(spec_root, "behaviour/main.md")
        with open(beh_path, encoding="utf-8") as f:
            updated = f.read().replace(
                "spec[routing.caller.guard]\nThe router MUST verify the caller.",
                "spec[routing.caller.guard+2]\nThe router MUST verify the caller token and peer process.",
            )
        write(spec_root, "behaviour/main.md", updated)
        self.assertEqual(run(["build"], spec_root)[0], 0)
        sha_v2 = git_init_and_commit(spec_root, "bump guard to v2")

        fresh_web = self.make_repo(
            "fresh-web",
            spec_root,
            sha_v2,
            ["web"],
            {"src/site.ts": "// spec[verify naming.site.only]\n"},
        )

        # stale_repo only verified v1 of routing.caller.guard, so against v2 it is missing and fails --require-verified.
        code, text_out = run(["rollup", "--critical", "--require-verified", stale_repo, fresh_web], spec_root)
        self.assertEqual(code, 1, text_out)
        self.assertIn("pins: drift across 2 repositories", text_out)
        self.assertIn("stale-core: pins commit", text_out)
        self.assertIn("routing.caller.guard+2  core: missing", text_out)

    def test_malformed_inputs_exit_2(self):
        spec_root, sha = self.build_spec_repo()
        good = self.make_repo("good", spec_root, sha, ["core"], {"src/a.rs": "\n"})

        # Missing .spec directory -> exit 2
        empty_dir = os.path.join(self.tmp, "plain")
        os.makedirs(empty_dir)
        code, out = run(["rollup", empty_dir], spec_root)
        self.assertEqual(code, 2, out)
        self.assertIn("has no .spec directory", out)

        # Unknown --component -> exit 2
        code, out = run(["rollup", "--component", "nonexistent", good], spec_root)
        self.assertEqual(code, 2, out)
        self.assertIn("unknown component", out)

        # Duplicate repository argument -> exit 2
        code, out = run(["rollup", good, good], spec_root)
        self.assertEqual(code, 2, out)
        self.assertIn("listed more than once", out)

        # Invalid --spec-root -> exit 2
        code, out = run(["rollup", "--spec-root", empty_dir, good], spec_root)
        self.assertEqual(code, 2, out)
        self.assertIn("is not a vapor-spec repository", out)

        # Corrupted lock digest in product repo -> exit 2 (with --json error envelope)
        bad_lock = self.make_repo("bad-lock", spec_root, COMMIT, ["web"], {"src/w.ts": "\n"})
        with open(os.path.join(bad_lock, ".spec/index.json"), "a", encoding="utf-8") as f:
            f.write(" ")
        code, err_json = run(["rollup", "--json", bad_lock], spec_root)
        self.assertEqual(code, 2, err_json)
        parsed = json.loads(err_json)
        self.assertFalse(parsed["ok"])
        self.assertEqual(parsed["exit"], 2)


if __name__ == "__main__":
    unittest.main()
