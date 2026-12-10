# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Shared fixtures: a small spec repository and a product repository in temporary directories."""

import io
import json
import os
import shutil
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, "tool")
if TOOL not in sys.path:
    sys.path.insert(0, TOOL)

from vapor_spec.cli import main  # noqa: E402

COMMIT = "a" * 40

COMPONENTS = {
    "components": {
        "core": {"repositories": ["example/app"], "is": "The daemon"},
        "tui": {"repositories": ["example/app"], "is": "The terminal UI"},
        "web": {"repositories": ["example/www"], "is": "The site"},
    },
    "areas": ["naming", "routing"],
}

GLOSSARY = textwrap.dedent("""\
    # Glossary

    Commentary before any entry is ignored.

    term[harness]
    One AI subscription profile set up on a machine.
    - status: ruled
    - since: 2026-12-07
    - source: owner 2026-12-07
    - was: account
    - kept: "Account" stays correct for the login at the provider.
    - never: profile, seat, agent CLI
    - ignore: (?i)\\bprovider accounts?\\b

    term[session]
    One conversation with a harness.
    - status: ruled
    - since: 2026-12-07
    - source: owner 2026-12-07
    - was: task
    - ignore: \\btokio::task\\b

    term[needs you]
    The state of a session that cannot continue until a person acts.
    - status: proposed
    - since: 2026-12-07
    - source: owner 2026-12-07
    """)

BEHAVIOUR = textwrap.dedent("""\
    # Sessions

    spec[session.rotation.no-stale-stop]
    When a replacement is staged, the original session MUST NOT be stopped.
    - status: accepted
    - source: owner 2026-12-07
    - applies: core
    - evidence: test, budget
    - critical: yes

    spec[session.fuel.stop+2]
    While a session runs in a mission, the session MUST stop when a turn crosses the budget.
    - status: accepted
    - source: owner 2026-12-07
    - applies: core, tui
    - evidence: test
    - was: session.budget.stop

    spec[routing.plan.store]
    The router MUST store its plan note in the trail.
    - status: proposed
    - source: owner 2026-12-07
    - applies: core
    - evidence: none

    spec[routing.old.rule]
    The router MUST pick the first harness.
    - status: retired
    - source: owner 2026-12-07
    - applies: core
    - evidence: none
    - replaced-by: routing.plan.store

    spec[naming.site.only]
    The site MUST use glossary terms.
    - status: accepted
    - source: owner 2026-12-07
    - applies: web
    - evidence: test
    """)


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def run(argv, cwd):
    """Run the CLI in-process. Returns (exit code, output)."""
    out = io.StringIO()
    code = main(argv, cwd=cwd, out=out)
    return code, out.getvalue()


class TempDirTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="vapor-spec-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def make_spec(self, glossary=GLOSSARY, behaviour=BEHAVIOUR, components=None, extra=None):
        root = os.path.join(self.tmp, "spec")
        os.makedirs(root, exist_ok=True)
        write(root, "components.json", json.dumps(components or COMPONENTS, indent=2))
        write(root, "glossary.md", glossary)
        if behaviour is not None:
            write(root, "behaviour/main.md", behaviour)
        for rel, text in (extra or {}).items():
            write(root, rel, text)
        return root

    def built_spec(self, **kw):
        root = self.make_spec(**kw)
        code, out = run(["build"], root)
        self.assertEqual(code, 0, out)
        return root

    def make_product(self, spec_root, repo=None, files=None, ledger=True):
        root = os.path.join(self.tmp, "product")
        os.makedirs(root, exist_ok=True)
        for rel, text in (files or {}).items():
            write(root, rel, text)
        code, out = run(["sync", os.path.join(spec_root, "index.json"), "--commit", COMMIT], root)
        self.assertEqual(code, 0, out)
        write(root, ".spec/repo.json", json.dumps(repo if repo is not None else {"components": ["core", "tui"]}, indent=2))
        if ledger:
            code, out = run(["ledger", "--init"], root)
            self.assertEqual(code, 0, out)
        return root

    def check_json(self, root, *extra):
        code, out = run(["check", "--json"] + list(extra), root)
        return code, json.loads(out)
