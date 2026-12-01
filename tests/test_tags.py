"""Unit tests for tag parsing and frequency statistics."""

from __future__ import annotations

import unittest

from src.models import WorkEntry
from src.tags import parse_tag_string, top_tags


class TestTags(unittest.TestCase):
    def test_parse_tag_string(self) -> None:
        self.assertEqual(parse_tag_string(None), ())
        self.assertEqual(parse_tag_string("  "), ())
        self.assertEqual(parse_tag_string("#CLI, tests, cli, git_ops"), ("cli", "tests", "git_ops"))

    def test_top_tags_orders_by_count_then_name(self) -> None:
        entries = [
            WorkEntry.create("Implemented parser module", "coding", tags=["cli", "parser"]),
            WorkEntry.create("Added parser unit tests", "testing", tags=["parser", "tests"]),
            WorkEntry.create("Updated CLI help message", "documentation", tags=["cli"]),
        ]
        self.assertEqual(top_tags(entries), [("cli", 2), ("parser", 2), ("tests", 1)])
        self.assertEqual(top_tags(entries, limit=1), [("cli", 2)])


if __name__ == "__main__":
    unittest.main()
