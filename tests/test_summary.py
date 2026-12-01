"""Unit tests for daily and weekly summary digests."""

from __future__ import annotations

import unittest
from datetime import datetime, timezone

from src.models import WorkEntry
from src.summary import build_summary


class TestSummary(unittest.TestCase):
    def test_daily_and_weekly_digests(self) -> None:
        entries = [
            WorkEntry.create(
                "Implemented CLI summary command",
                "coding",
                duration_minutes=60,
                timestamp=datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc),
            ),
            WorkEntry.create(
                "Added summary unit tests",
                "testing",
                duration_minutes=30,
                timestamp=datetime(2026, 12, 1, 15, 0, tzinfo=timezone.utc),
            ),
        ]
        daily = build_summary(entries, period="daily")
        self.assertIn("[2026-12-01] — 2 item(s) (1h 30m)", daily)

        weekly = build_summary(entries, period="weekly")
        self.assertIn("2026-W49", weekly)

    def test_invalid_period_raises(self) -> None:
        with self.assertRaises(ValueError):
            build_summary([], period="monthly")


if __name__ == "__main__":
    unittest.main()
