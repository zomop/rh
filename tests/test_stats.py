"""Unit tests for worklog analytics and streak calculation."""

from __future__ import annotations

import unittest
from datetime import date, datetime, timezone

from src.models import WorkEntry
from src.stats import compute_stats


class TestStats(unittest.TestCase):
    def test_compute_stats_streaks_and_totals(self) -> None:
        entries = [
            WorkEntry.create(
                "Day 1 coding task",
                "coding",
                tags=["core"],
                duration_minutes=30,
                timestamp=datetime(2026, 11, 1, 9, 0, tzinfo=timezone.utc),
            ),
            WorkEntry.create(
                "Day 2 testing task",
                "testing",
                tags=["core", "qa"],
                duration_minutes=45,
                timestamp=datetime(2026, 11, 2, 9, 0, tzinfo=timezone.utc),
            ),
            WorkEntry.create(
                "Day 3 documentation task",
                "documentation",
                duration_minutes=15,
                timestamp=datetime(2026, 11, 3, 9, 0, tzinfo=timezone.utc),
            ),
        ]
        stats = compute_stats(entries, today=date(2026, 11, 3))
        self.assertEqual(stats.total_entries, 3)
        self.assertEqual(stats.active_days, 3)
        self.assertEqual(stats.longest_streak_days, 3)
        self.assertEqual(stats.current_streak_days, 3)
        self.assertEqual(stats.total_duration_minutes, 90)
        self.assertEqual(stats.by_category["coding"], 1)
        self.assertEqual(stats.by_tag["core"], 2)


if __name__ == "__main__":
    unittest.main()
