"""Discover the portable package fixtures in the standard repository test command."""

import sys
import unittest
from pathlib import Path


if sys.version_info < (3, 11):
    raise unittest.SkipTest("Workflow TOML conformance uses the standard library in Python 3.11 or later.")


def load_tests(loader, tests, pattern):
    fixtures = Path(__file__).resolve().parents[1] / "fixtures" / "workflows"
    return unittest.TestLoader().discover(str(fixtures), pattern="test_preview.py")
