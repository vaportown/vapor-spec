"""Offline reference reader for portable workflow v1 examples. Python 3.11+."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tomllib

NAME = r"[a-z][a-z0-9-]{0,47}"
MEMBER = r"[a-z][a-z0-9-]{0,47}\.(?:json|toml|js|txt)"
HASH = r"[0-9a-f]{64}"
LIMIT = 32768
COMMANDS = {"mission.checkpoint", "forum.ask", "decision.ask@1", "session.start@1", "notify@1"}
PRIMITIVES = {
    "mailbox.entry": {"event"},
    "mission.pass": {None},
    "mission.checkpoint": {"event", "forum_answer"},
    "mission.decision": {"decision"},
    "program.task": {"program_entry"},
    "dynamic": {None},
}


class Diagnostic(ValueError):
    def __init__(self, code, location):
        self.code = code
        self.location = location
        super().__init__(f"{code} at {location}")


def check(test, location, code="invalid"):
    if not test:
        raise Diagnostic(code, location)


def matches(pattern, value):
    return isinstance(value, str) and re.fullmatch(pattern, value, re.ASCII) is not None


def fields(obj, names, loc):
    check(type(obj) is dict and obj.keys() == set(names.split()), loc)


def items(obj, loc, cap=32):
    check(type(obj) is dict and len(obj) <= cap, loc)
    for key, value in obj.items():
        check(matches(NAME, key), loc)
        yield key, value


def vector(obj, cap, loc):
    check(type(obj) is list and len(obj) <= cap, loc)
    return obj


def names(obj, cap, loc):
    values = vector(obj, cap, loc)
    check(all(matches(NAME, value) for value in values) and len(set(values)) == len(values), loc)
    return values


def text(value, loc, limit=160):
    check(type(value) is str and value.isprintable() and 0 < len(value.encode("utf8")) <= limit, loc)


def read_document(raw, path):
    check(len(raw) <= LIMIT, path, "size")

    def unique(pairs):
        obj = {}
        for key, value in pairs:
            check(key not in obj, path, "duplicate")
            obj[key] = value
        return obj

    try:
        content = raw.decode("utf8")
        if path.endswith(".toml"):
            return tomllib.loads(content)
        def reject_number(_):
            raise Diagnostic("unsupported_number", path)

        def integer(token):
            check(len(token.lstrip("-")) <= 16, path, "unsupported_number")
            number = int(token)
            check(abs(number) <= 2**53 - 1, path, "unsupported_number")
            return number

        return json.loads(content, object_pairs_hook=unique, parse_int=integer,
                          parse_float=reject_number, parse_constant=reject_number)
    except (UnicodeError, json.JSONDecodeError, tomllib.TOMLDecodeError, RecursionError) as error:
        raise Diagnostic("syntax", path) from error


def regular(directory, path, *, publishing=False):
    # A caller selects this directory. Only validated flat names can reach openat.
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(fd, "rb") as member:
            info = os.fstat(member.fileno())
            check(not publishing or info.st_nlink == 1, path, "member_unavailable")
            check(stat.S_ISREG(info.st_mode) and info.st_size <= LIMIT, path, "size")
            raw = member.read(LIMIT + 1)
            check(len(raw) <= LIMIT, path, "size")
            return raw
    except OSError as error:
        raise Diagnostic("member_unavailable", path) from error


def load(directory, pin):
    return _read(directory, pin, publishing=False)[0]


def contents(directory, pin):
    """Review the bytes admitted by the manifest without walking local data directories."""
    graph, members = _read(directory, pin, publishing=True)
    return {"package": graph["package"], "revision": pin,
            "files": [{"path": name, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
                      for name, raw in sorted(members.items())]}


def _read(directory, pin, *, publishing):
    check(matches(HASH, pin), "manifest.json", "pin")
    root = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        raw = regular(root, "manifest.json", publishing=publishing)
        check(hashlib.sha256(raw).hexdigest() == pin, "manifest.json", "digest")
        manifest = read_document(raw, "manifest.json")
        fields(manifest, "format id adoption definition dependencies examples", "manifest.json")
        check(manifest["format"] == "vapor-workflow/1", "manifest.json#/format", "unsupported")
        check(matches(NAME + "/" + NAME, manifest["id"]), "manifest.json#/id")
        check(manifest["adoption"] in ("case", "seed", "standing"), "manifest.json#/adoption")
        deps = vector(manifest["dependencies"], 4, "manifest.json#/dependencies")
        total = len(raw)
        members = {"manifest.json": raw}
        for index, entry in enumerate([manifest["definition"], manifest["examples"], *deps]):
            loc = ("manifest.json#/definition", "manifest.json#/examples")[index] if index < 2 else f"manifest.json#/dependencies/{index - 2}"
            fields(entry, "path sha256 origin" if index >= 2 else "path sha256", loc)
            name = entry["path"]
            check(matches(MEMBER, name) and name not in members and matches(HASH, entry["sha256"]), loc)
            if index >= 2:
                origin = entry["origin"]
                fields(origin, "repository revision path", loc + "/origin")
                text(origin["repository"], loc, 512)
                text(origin["path"], loc, 512)
                check(matches(r"[0-9a-f]{40}|[0-9a-f]{64}", origin["revision"]), loc + "/origin/revision")
            elif index == 1:
                check(name.endswith(".json"), loc + "/path", "unsupported")
            else:
                check(name.endswith((".json", ".toml")), loc + "/path", "unsupported")
            content = regular(root, name, publishing=publishing)
            total += len(content)
            check(total <= 98304, loc, "size")
            check(hashlib.sha256(content).hexdigest() == entry["sha256"], loc, "digest")
            members[name] = content
            if not index:
                definition = (content, name)
        result = project(manifest["id"], pin, manifest["adoption"], *definition)
        result["mission"] = mission_templates(result, deps, definition[1])
        return result, members
    finally:
        os.close(root)


def project(package, revision, adoption, raw, path):
    doc = read_document(raw, path)
    fields(doc, "roles sources grants steps", path)
    loc = path + "#/"
    roles = dict(items(doc["roles"], loc + "roles", 16))
    check(all(value in ("host", "person", "agent") for value in roles.values()), loc + "roles")
    types = {}

    def ports(record, prefix, where):
        for field, kind in items(record, where, 16):
            check(kind in ("text", "boolean", "integer"), where)
            types[prefix + "." + field] = kind

    for key, record in items(doc["sources"], loc + "sources", 16):
        ports(record, "source." + key, loc + "sources/" + key)
    grants = dict(items(doc["grants"], loc + "grants", 64))
    for key, grant in grants.items():
        where = loc + "grants/" + key
        fields(grant, "kind subject recipient", where)
        check(matches(NAME, grant["recipient"]) and grant["recipient"] in roles, where)
        check(grant["kind"] in ("read", "disclose", "effect") and type(grant["subject"]) is str, where)
    steps = vector(doc["steps"], 64, loc + "steps")
    check(steps, loc + "steps")
    nodes = {}
    ancestors = {}
    edges = []
    for index, step in enumerate(steps):
        here = loc + f"steps/{index}"
        fields(step, "id label role primitive inputs outputs after on_failure wait grants effects", here)
        key = step["id"]
        role = step["role"]
        primitive = step["primitive"]
        check(matches(NAME, key) and key not in nodes, here + "/id")
        text(step["label"], here + "/label")
        check(matches(NAME, role) and role in roles, here + "/role")
        check(type(primitive) is str and primitive in PRIMITIVES, here + "/primitive", "unsupported")
        check(step["on_failure"] in ("skip", "pause"), here + "/on_failure")
        wait = step["wait"]
        if wait == {}:
            check(None in PRIMITIVES[primitive], here + "/wait")
        else:
            fields(wait, "kind key", here + "/wait")
            check(type(wait["kind"]) is str and wait["kind"] in PRIMITIVES[primitive], here + "/wait/kind")
            check(matches(r"[a-z][a-z0-9.-]{0,63}", wait["key"]), here + "/wait/key")
        direct = set()
        upstream = set()
        for offset, edge in enumerate(vector(step["after"], 16, here + "/after")):
            where = here + f"/after/{offset}"
            fields(edge, "step guard", where)
            parent = edge["step"]
            check(matches(NAME, parent) and parent in nodes and parent not in direct, where + "/step")
            check(nodes[parent]["primitive"] != "dynamic", where + "/step", "opaque_successor")
            direct.add(parent)
            upstream.update(ancestors[parent], [parent])
            guard = edge["guard"]
            if guard != {"status": "ok"}:
                fields(guard, "field equals", where + "/guard")
                check(matches(NAME, guard["field"]), where + "/guard/field")
                kind = types.get("step." + parent + "." + guard["field"])
                value = guard["equals"]
                if kind == "text":
                    text(value, where + "/guard/equals")
                elif kind == "boolean":
                    check(type(value) is bool, where + "/guard/equals")
                else:
                    check(kind == "integer" and type(value) is int and abs(value) <= 2**53-1, where + "/guard/equals")
            edges.append({"from": parent, "to": key, "guard": guard})
        ancestors[key] = upstream
        required = names(step["grants"], 16, here + "/grants")
        check(all(g in grants and grants[g]["recipient"] == role for g in required), here + "/grants")
        inputs = vector(step["inputs"], 16, here + "/inputs")
        for index, ref in enumerate(inputs):
            where = here + f"/inputs/{index}"
            check(type(ref) is str and ref in types and ref not in inputs[:index], where)
            scope, owner, _ = ref.split(".")
            check(scope == "source" or owner in upstream, where)
            required_kind = "disclose" if roles[role] == "agent" else "read"
            check(any(grants[g]["kind"] == required_kind and grants[g]["subject"] == ref for g in required), where)
        effects = []
        for effect, op in sorted(items(step["effects"], here + "/effects", 8)):
            check(type(op) is str and op in COMMANDS, here + "/effects/" + effect, "unsupported")
            check(any(grants[g]["kind"] == "effect" and grants[g]["subject"] == op for g in required), here + "/effects/" + effect)
            effects.append({"operation": op, "reference": [package, revision, key, effect]})
        if primitive == "dynamic":
            check(not (inputs or step["outputs"] or required or effects), here, "opaque_effect")
        ports(step["outputs"], "step." + key, here + "/outputs")
        nodes[key] = {"id": key, "label": step["label"], "role": role, "primitive": primitive,
                      "inputs": inputs, "outputs": step["outputs"], "join": "all", "on_failure": step["on_failure"],
                      "wait": wait, "grants": required, "effects": effects}
    for key, grant in grants.items():
        allowed = COMMANDS if grant["kind"] == "effect" else types
        check(grant["subject"] in allowed, loc + "grants/" + key + "/subject")
    return {"package": package, "revision": revision, "adoption": adoption, "roles": roles, "sources": doc["sources"],
            "grants": grants, "steps": list(nodes.values()), "edges": edges}


def mission_templates(graph, dependencies, path):
    # Bind only the scheduler adapter whose exact source and plan grammar are known.
    scheduler = "5eae506887137aa127ca0b7782d86da5f83d2d9d48e795f881310355d29036ac"
    known_scheduler = any(member["sha256"] == scheduler for member in dependencies)
    result = {"bindings": {}, "task_plan": None, "program": None}
    tasks = {}
    for index, node in enumerate(graph["steps"]):
        where = path + f"#/steps/{index}"
        key = node["id"]
        primitive = node["primitive"]
        wait = node["wait"]
        projected = [effect["operation"] for effect in node["effects"]]
        operations = {
            "mailbox.entry": [], "mission.pass": [], "dynamic": [],
            "mission.decision": ["decision.ask@1"], "program.task": ["session.start@1"],
            "mission.checkpoint": (["forum.ask", "mission.checkpoint"] if wait.get("kind") == "forum_answer"
                                   else ["mission.checkpoint"]),
        }
        check(sorted(projected) == operations[primitive], where + "/effects", "unsupported_effects")
        if primitive == "program.task":
            parents = [edge for edge in graph["edges"] if edge["to"] == key]
            check(known_scheduler and all(edge["from"] in tasks and edge["guard"] == {"status": "ok"} for edge in parents)
                  and node["on_failure"] == "skip" and wait["key"] == "task.done", where, "unsupported_program")
            tasks[key] = [edge["from"] for edge in parents]
            binding = {"entry": "task.done", "body_name": key}
        elif primitive == "mission.checkpoint" and wait["kind"] == "forum_answer":
            questions = [effect["reference"] for effect in node["effects"] if effect["operation"] == "forum.ask"]
            check(len(questions) == 1, where + "/effects", "missing_question")
            binding = {"next_wake": {"kind": "question", "question_id_from": questions[0]}}
        elif primitive == "mission.checkpoint":
            binding = {"next_wake": {"kind": "event", "key": wait["key"]}}
        elif primitive == "mailbox.entry":
            binding = {"entry": wait["key"]}
        elif primitive == "mission.decision":
            check(any(effect["operation"] == "decision.ask@1" for effect in node["effects"]), where + "/effects")
            binding = {"command": "decision.ask@1", "answer_entry": "decision.answered", "role": node["role"]}
        elif primitive == "mission.pass":
            binding = {"requires": "mission_pass_admission"}
        else:
            binding = {"unknown": "discovered_during_run"}
        result["bindings"][key] = binding
    if tasks:
        result["task_plan"] = {"kind": "plan", "body": {"tasks": tasks}}
        result["program"] = {"sha256": scheduler, "concurrency": 2,
                             "possible_effects": {"ready_task": "session.start@1", "all_tasks_terminal": "notify@1",
                                                  "cyclic_input": "decision.ask@1"}}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Read a pinned workflow as a passive Mission outline.")
    parser.add_argument("directory")
    parser.add_argument("sha256")
    parser.add_argument("--contents", action="store_true", help="Show the exact file list and digests without executing or publishing")
    args = parser.parse_args()
    try:
        show = contents if args.contents else load
        print(json.dumps(show(args.directory, args.sha256), ensure_ascii=False, separators=(",", ":")))
    except (Diagnostic, OSError, UnicodeError) as problem:
        print(str(problem) if isinstance(problem, Diagnostic) else "unavailable at package", file=sys.stderr)
        sys.exit(2)
