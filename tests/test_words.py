# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""The word splitter and plural matching."""

import unittest

import helpers  # noqa: F401
from vapor_spec.words import blank_quotes, matches, suggest, word_list


def count(text, name):
    return sum(1 for w in word_list(text) if matches(w, name))


class Splitting(unittest.TestCase):
    TABLE = [
        ("AccountRecord", ["account", "record"]),
        ("account_id", ["account", "id"]),
        ("ACCOUNT_ID", ["account", "id"]),
        ("accounts", ["accounts"]),
        ("account-id", ["account", "id"]),
        ("/v1/accounts", ["v", "1", "accounts"]),
        ("VAPOR_ACCOUNT_ID", ["vapor", "account", "id"]),
        ("vapor.account.id", ["vapor", "account", "id"]),
        ("HTTPServer", ["http", "server"]),
        ("parseHTTPResponse", ["parse", "http", "response"]),
        ("IDs", ["ids"]),
        ("ACCOUNTs", ["accounts"]),
        ("account2", ["account", "2"]),
        ("v2Accounts", ["v", "2", "accounts"]),
        ("MultiTask", ["multi", "task"]),
        ("multitask", ["multitask"]),
        ("subtasks", ["subtasks"]),
        ("sub_tasks", ["sub", "tasks"]),
        ("account's", ["account", "s"]),
        ("", []),
    ]

    def test_table(self):
        for text, want in self.TABLE:
            self.assertEqual(word_list(text), want, text)


class Counting(unittest.TestCase):
    def test_each_form_counts_once(self):
        for text in ("AccountRecord", "account_id", "ACCOUNT_ID", "accounts", "account-id", "/v1/accounts",
                     "VAPOR_ACCOUNT_ID", "Accounts", "ACCOUNTS", "accountes"):
            self.assertEqual(count(text, "account"), 1, text)

    def test_longer_words_never_count(self):
        for text in ("accountant", "accounting", "accountable", "subaccount", "multitask", "subtasks", "taskbar",
                     "tasking", "accountancy"):
            self.assertEqual(count(text, "account") + count(text, "task"), 0, text)

    def test_camel_case_compounds_count(self):
        self.assertEqual(count("MultiTask", "task"), 1)
        self.assertEqual(count("subTasks", "task"), 1)
        self.assertEqual(count("sub-tasks", "task"), 1)

    def test_occurrences_not_lines(self):
        self.assertEqual(count("account AccountRecord accounts_by_account", "account"), 4)

    def test_plural_es(self):
        self.assertEqual(count("buses bus", "bus"), 2)


class Matching(unittest.TestCase):
    def test_matches(self):
        self.assertTrue(matches("task", "task"))
        self.assertTrue(matches("tasks", "task"))
        self.assertTrue(matches("taskes", "task"))
        self.assertFalse(matches("tasked", "task"))
        self.assertFalse(matches("tas", "task"))
        self.assertFalse(matches("multitask", "task"))


class Quotes(unittest.TestCase):
    def test_blank_quotes_keeps_offsets(self):
        text = 'the "account" and “accounts” stay, account goes'
        blanked = blank_quotes(text)
        self.assertEqual(len(blanked), len(text))
        self.assertEqual(count(blanked, "account"), 1)

    def test_unbalanced_quote_is_not_stripped(self):
        self.assertEqual(count(blank_quotes('an "account here'), "account"), 1)

    def test_quotes_across_lines(self):
        blanked = blank_quotes('a "multi\nline account" b')
        self.assertEqual(blanked.count("\n"), 1)
        self.assertEqual(count(blanked, "account"), 0)


class Suggestions(unittest.TestCase):
    def test_keeps_case_and_plural(self):
        cases = [
            ("AccountRecord", "HarnessRecord"),
            ("account_id", "harness_id"),
            ("ACCOUNT_ID", "HARNESS_ID"),
            ("accounts", "harnesses"),
            ("Accounts", "Harnesses"),
            ("accountsByAccount", "harnessesByHarness"),
        ]
        for old, new in cases:
            self.assertEqual(suggest(old, "account", "harness"), new, old)

    def test_plural_of_plain_word(self):
        self.assertEqual(suggest("tasks", "task", "session"), "sessions")

    def test_no_suggestion_for_multi_word_term(self):
        self.assertEqual(suggest("waitState", "wait", "needs you"), "")


if __name__ == "__main__":
    unittest.main()
