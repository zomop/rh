"""Unit tests for table, Markdown, CSV, JSON, and stats output formatters."""

from __future__ import annotations

import json
import unittest
from datetime import datetime, timezone

from src.formatters import (
    format_csv,
    format_json,
    format_markdown,
    format_stats,
    format_table,
)
from src.models import WorkEntry
from src.stats import compute_stats


class TestFormatters(unittest.TestCase):
    def setUp(self) -> None:
        self.entry = WorkEntry.create(
            "Implemented CSV and Markdown formatters",
            "coding",
            tags=["export"],
            duration_minutes=25,
            timestamp=datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc),
        )

    def test_table_and_markdown_renderers(self) -> None:
        self.assertIn("Implemented CSV and Markdown formatters", format_table([self.entry]))
        md = format_markdown([self.entry])
        self.assertIn("| Timestamp (UTC) |", md)
        self.assertIn("`export`", md)

    def test_csv_and_json_renderers(self) -> None:
        csv_out = format_csv([self.entry])
        self.assertIn("timestamp_utc,category", csv_out)
        parsed = json.loads(format_json([self.entry]))
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["duration_minutes"], 25)

    def test_format_stats(self) -> None:
        rendered = format_stats(compute_stats([self.entry]))
        self.assertIn("Total entries       : 1", rendered)


if __name__ == "__main__":
    unittest.main()
