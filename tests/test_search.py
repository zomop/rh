"""Unit tests for literal and regular-expression worklog search."""

from __future__ import annotations

import unittest

from src.models import WorkEntry
from src.search import search_entries


class TestSearch(unittest.TestCase):
    def setUp(self) -> None:
        self.entries = [
            WorkEntry.create("Implemented OAuth2 token refresh", "coding", tags=["auth"]),
            WorkEntry.create("Added regression test for parser_v2", "testing", tags=["parser"]),
        ]

    def test_literal_case_sensitivity(self) -> None:
        self.assertEqual(len(search_entries(self.entries, "oauth2")), 1)
        self.assertEqual(len(search_entries(self.entries, "oauth2", case_sensitive=True)), 0)
        self.assertEqual(len(search_entries(self.entries, "auth")), 1)

    def test_regex_matching_and_invalid_pattern(self) -> None:
        self.assertEqual(len(search_entries(self.entries, r"parser_v\d+", regex=True)), 1)
        with self.assertRaises(ValueError):
            search_entries(self.entries, "[unclosed", regex=True)


if __name__ == "__main__":
    unittest.main()
