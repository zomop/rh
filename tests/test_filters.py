"""Unit tests for worklog entry filtering."""

from __future__ import annotations

import unittest
from datetime import datetime, timezone

from src.filters import filter_entries
from src.models import WorkEntry


class TestFilters(unittest.TestCase):
    def setUp(self) -> None:
        self.entries = [
            WorkEntry.create(
                "Implemented configuration parser",
                "coding",
                tags=["config"],
                timestamp=datetime(2026, 11, 10, 10, 0, tzinfo=timezone.utc),
            ),
            WorkEntry.create(
                "Added configuration parser tests",
                "testing",
                tags=["config", "unit"],
                timestamp=datetime(2026, 11, 15, 14, 0, tzinfo=timezone.utc),
            ),
            WorkEntry.create(
                "Documented CLI subcommands in README",
                "documentation",
                tags=["docs"],
                timestamp=datetime(2026, 11, 20, 18, 0, tzinfo=timezone.utc),
            ),
        ]

    def test_filter_by_category_and_tag(self) -> None:
        self.assertEqual(len(filter_entries(self.entries, category="testing")), 1)
        self.assertEqual(len(filter_entries(self.entries, tag="config")), 2)

    def test_filter_by_date_range_and_limit(self) -> None:
        window = filter_entries(self.entries, since="2026-11-12", until="2026-11-18")
        self.assertEqual(len(window), 1)
        self.assertEqual(window[0].category, "testing")
        self.assertEqual(len(filter_entries(self.entries, limit=2)), 2)


if __name__ == "__main__":
    unittest.main()
