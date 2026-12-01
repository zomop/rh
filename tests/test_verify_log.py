"""Unit tests for worklog schema verifier."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.models import WorkEntry
from src.storage import append_entry
from src.verify_log import verify_worklog


class TestVerifyLog(unittest.TestCase):
    def test_valid_worklog_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "worklog.jsonl"
            append_entry(WorkEntry.create("Verified schema integrity check", "testing"), log_file)
            report = verify_worklog(log_file)
            self.assertTrue(report.ok)
            self.assertEqual(report.valid_count, 1)

    def test_invalid_category_and_short_description_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "worklog.jsonl"
            log_file.write_text(
                '{"timestamp_utc": "2026-12-01T00:00:00+00:00", "category": "invalid", "description": "short"}\n',
                encoding="utf-8",
            )
            report = verify_worklog(log_file)
            self.assertFalse(report.ok)
            self.assertEqual(len(report.errors), 1)
            self.assertIn("Line 1:", report.errors[0])


if __name__ == "__main__":
    unittest.main()
