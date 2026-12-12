"""Run from this directory with python3 -m unittest -v test_preview."""

import copy
import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import preview

ROOT = Path(__file__).resolve().parent
PINS = json.loads((ROOT / "pins.json").read_text())


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class WorkflowFixtures(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)

    def copied(self, name="release-guide"):
        folder = self.temp / name
        shutil.copytree(ROOT / name, folder)
        return folder

    def repin(self, folder, raw, name="definition.json"):
        (folder / name).write_bytes(raw)
        file = folder / "manifest.json"
        manifest = json.loads(file.read_bytes())
        manifest["definition"] = {"path": name, "sha256": digest(raw)}
        file.write_text(json.dumps(manifest))
        return digest(file.read_bytes())

    def check_reason(self, fn, code, where):
        with self.assertRaises(preview.Diagnostic) as result:
            fn()
        self.assertEqual((result.exception.code, result.exception.location), (code, where))

    def test_independent_readers_agree_on_both_source_formats(self):
        for name, pin in PINS.items():
            with self.subTest(name=name):
                folder = ROOT / name
                actual = preview.load(folder, pin)
                second = subprocess.check_output(["bun", str(ROOT / "read-diagram.mjs"), str(folder), pin])
                self.assertEqual(actual, json.loads(second))
                self.assertEqual(actual["revision"], pin)
                for node in actual["steps"]:
                    for effect in node["effects"]:
                        self.assertEqual(effect["reference"][:3], [actual["package"], pin, node["id"]])

    def test_release_guide_matches_existing_diagram_and_wake(self):
        graph = preview.load(ROOT / "release-guide", PINS["release-guide"])
        published = json.loads((ROOT / "release-guide/diagram.json").read_bytes())
        self.assertEqual([n["id"] for n in graph["steps"]], [card["id"] for col in published["columns"] for card in col["cards"]])
        self.assertEqual([(e["from"], e["to"]) for e in graph["edges"]], [(e["from"], e["to"]) for e in published["arrows"]])
        bindings = graph["mission"]["bindings"]
        self.assertEqual(bindings["wait"]["next_wake"], {"kind": "event", "key": "release.published"})
        question = bindings["ask"]["next_wake"]
        self.assertEqual(question["question_id_from"][-2:], ["ask", "question"])
        self.assertEqual([edge["guard"]["equals"] for edge in graph["edges"][1:]], [False, True])
        self.assertEqual(graph["adoption"], "standing")

    def test_software_lowers_to_the_existing_scheduler_input(self):
        graph = preview.load(ROOT / "software-handoff", PINS["software-handoff"])
        plan = {"build": [], "tests": ["build"], "review": ["build"], "summarize": ["tests", "review"]}
        self.assertEqual(graph["mission"]["task_plan"], {"kind": "plan", "body": {"tasks": plan}})
        program = graph["mission"]["program"]
        self.assertEqual(program["possible_effects"], {"ready_task":"session.start@1", "all_tasks_terminal":"notify@1", "cyclic_input":"decision.ask@1"})
        self.assertEqual(program["concurrency"], 2)
        self.assertTrue(all(step["on_failure"] == "skip" and step["join"] == "all" for step in graph["steps"]))

    def test_six_pinned_traces_cover_success_and_recovery(self):
        for name, pin in PINS.items():
            folder = ROOT / name
            layout = preview.load(folder, pin)
            cases = json.loads((folder / "examples.json").read_bytes())
            for case in cases:
                with self.subTest(name=name, case=case["name"]):
                    states = {}
                    outputs = {}
                    observations = {event["step"]: event for event in case["observations"]}
                    self.assertEqual(len(observations), len(case["observations"]))
                    for step in layout["steps"]:
                        key = step["id"]
                        inputs = [e for e in layout["edges"] if e["to"] == key]
                        state = "ready"
                        for edge in inputs:
                            parent = edge["from"]
                            if states[parent] in {"failed", "skipped", "paused"}:
                                state = "skipped" if step["on_failure"] == "skip" else "paused"
                                break
                            if states[parent] != "ok":
                                state = "waiting"
                            elif "field" in edge["guard"] and outputs[parent][edge["guard"]["field"]] != edge["guard"]["equals"]:
                                state = "excluded"
                                break
                        if key in observations:
                            self.assertEqual(state, "ready")
                            event = observations[key]
                            state = event["status"]
                            outputs[key] = event["outputs"]
                            self.assertIn(state, {"ok", "failed"})
                            if state == "ok":
                                self.assertEqual(outputs[key].keys(), step["outputs"].keys())
                        states[key] = state
                    self.assertEqual({k: states[k] for k in case["outcomes"]}, case["outcomes"])

    def test_editorial_fork_renames_only_the_title(self):
        original = preview.load(ROOT / "editorial-pitch", PINS["editorial-pitch"])
        folder = self.copied("editorial-pitch")
        before = (folder / "definition.toml").read_bytes()
        after = before.replace(b'Ask the editor', 'Preguntar a la editora'.encode())
        self.assertEqual(after.replace(b'Preguntar a la editora', b'Ask the editor'), before)
        pin = self.repin(folder, after, "definition.toml")
        fork = preview.load(folder, pin)
        self.assertNotEqual(pin, PINS["editorial-pitch"])
        self.assertEqual(original["edges"], fork["edges"])
        self.assertEqual(fork["steps"][-1]["label"], "Preguntar a la editora")
        self.assertEqual(fork["steps"][-1]["wait"], {"kind": "decision", "key": "editor-choice"})
        fork_refs = fork["steps"][-1]["effects"][0]["reference"]
        self.assertEqual(fork_refs, [original["package"], pin, "decide", "ask"])
        self.assertEqual(original["steps"][-1]["effects"][0]["reference"][1], PINS["editorial-pitch"])
        self.assertEqual(fork, json.loads(subprocess.check_output(["bun", str(ROOT / "read-diagram.mjs"), str(folder), pin])))

    def test_mismatch_size_syntax_duplicates_and_opaque_path_are_located(self):
        dest = self.copied()
        pin = PINS["release-guide"]
        raw = (dest / "definition.json").read_bytes()
        self.check_reason(lambda: preview.load(dest, "0" * 64), "digest", "manifest.json")
        (dest / "diagram.json").write_bytes(b"different")
        self.check_reason(lambda: preview.load(dest, pin), "digest", "manifest.json#/dependencies/0")
        shutil.copyfile(ROOT / "release-guide/diagram.json", dest / "diagram.json")
        for raw_case, why in [(b"{", "syntax"), (b'{"roles":1,"ro\\u006ces":2}', "duplicate"), (b" " * 32769, "size"), (b"9" * 4500, "unsupported_number"), (b"1e9999", "unsupported_number")]:
            with self.subTest(why=why):
                new = self.repin(dest, raw_case)
                self.check_reason(lambda: preview.load(dest, new), why, "definition.json")
        doc = json.loads(raw)
        unknown = copy.deepcopy(doc)
        unknown["steps"][1]["primitive"] = "publisher.code"
        fresh = self.repin(dest, json.dumps(unknown).encode())
        self.check_reason(lambda: preview.load(dest, fresh), "unsupported", "definition.json#/steps/1/primitive")
        opaque = dict(doc["steps"][0], id="investigate", primitive="dynamic", label="Discover the follow-up",
                      wait={}, inputs=[], grants=[], effects={}, outputs={}, after=[{"step":"check","guard":{"status":"ok"}}])
        doc["steps"].append(opaque)
        graph = preview.load(dest, self.repin(dest, json.dumps(doc).encode()))
        self.assertEqual(graph["mission"]["bindings"]["investigate"], {"unknown": "discovered_during_run"})
        doc["steps"].append(dict(opaque, id="invented", after=[{"step":"investigate","guard":{"status":"ok"}}]))
        fresh = self.repin(dest, json.dumps(doc).encode())
        self.check_reason(lambda: preview.load(dest, fresh), "opaque_successor", "definition.json#/steps/5/after/0/step")

    def test_refuses_wrong_scope_guard_type_cycles_and_oversized_graph(self):
        folder = self.copied()
        original = json.loads((folder / "definition.json").read_bytes())
        cases = [
            (lambda d: d["steps"][1].update(label=chr(0xD800)), "steps/1/label"),
            (lambda d: d["steps"][1]["grants"].remove("guide-text"), "steps/1/inputs/1"),
            (lambda d: d["grants"]["guide-text"].update(kind="read"), "steps/1/inputs/1"),
            (lambda d: d["steps"][2]["after"][0]["guard"].update(equals=0), "steps/2/after/0/guard/equals"),
            (lambda d: d["steps"][0]["after"].append({"step":"ask","guard":{"status":"ok"}}), "steps/0/after/0/step"),
            (lambda d: d["steps"].extend([d["steps"][0]] * 61), "steps"),
            (lambda d: d["steps"][2]["effects"].clear(), "steps/2/effects"),
            (lambda d: d["steps"][2]["effects"].update(send="send.arbitrary"), "steps/2/effects/send"),
        ]
        for mutate, suffix in cases:
            doc = copy.deepcopy(original)
            mutate(doc)
            pin = self.repin(folder, json.dumps(doc, separators=(",",":")).encode())
            with self.subTest(suffix=suffix), self.assertRaises(preview.Diagnostic) as result:
                preview.load(folder, pin)
            self.assertEqual(result.exception.location, "definition.json#/" + suffix)

    def test_publication_uses_only_reviewed_authored_members(self):
        for name, pin in PINS.items():
            folder = self.copied(name)
            original = preview.contents(folder, pin)
            self.assertEqual(original["revision"], pin)
            self.assertEqual([f["path"] for f in original["files"]], sorted(p.name for p in folder.iterdir()))
            (folder / "private.json").write_text('{"grant":true,"record":"private fixture"}')
            (folder / "work").mkdir()
            (folder / "work" / "reply.txt").write_text("a reply")
            self.assertEqual(preview.contents(folder, pin), original)
            for entry in original["files"]:
                raw = (folder / entry["path"]).read_bytes()
                self.assertEqual((entry["sha256"], entry["bytes"]), (digest(raw), len(raw)))
            (folder / "examples.json").write_text("changed")
            self.check_reason(lambda: preview.contents(folder, pin), "digest", "manifest.json#/examples")

    def test_publication_rejects_a_member_linked_to_local_storage(self):
        import os
        folder = self.copied()
        os.link(folder / "diagram.json", self.temp / "local-record")
        self.check_reason(lambda: preview.contents(folder, PINS["release-guide"]), "member_unavailable", "diagram.json")

    def test_local_members_are_flat_regular_files(self):
        folder = self.copied()
        member = folder / "diagram.json"
        member.unlink()
        member.symlink_to(ROOT / "release-guide/diagram.json")
        self.check_reason(lambda: preview.load(folder, PINS["release-guide"]), "member_unavailable", "diagram.json")
        command = ["bun", str(ROOT / "read-diagram.mjs"), str(folder), PINS["release-guide"]]
        self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
        member.unlink()
        member.write_bytes(b"x" * 32769)
        self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
        root_link = self.temp / "root-link"
        root_link.symlink_to(ROOT / "release-guide", target_is_directory=True)
        self.assertNotEqual(subprocess.run([*command[:2], str(root_link), command[-1]], capture_output=True).returncode, 0)
        meta = folder / "manifest.json"
        manifest = json.loads(meta.read_bytes())
        manifest["dependencies"][0]["path"] = "../release-guide/diagram.json"
        meta.write_text(json.dumps(manifest))
        self.check_reason(lambda: preview.load(folder, digest(meta.read_bytes())), "invalid", "manifest.json#/dependencies/0")


if __name__ == "__main__":
    unittest.main()
