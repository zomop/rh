"""Unit tests for WorkEntry data model."""

from __future__ import annotations

import unittest
from datetime import datetime, timezone

from src.models import WorkEntry


class TestWorkEntry(unittest.TestCase):
    def test_create_normalizes_whitespace_and_tags(self) -> None:
        ts = datetime(2026, 12, 1, 9, 30, 0, tzinfo=timezone.utc)
        entry = WorkEntry.create(
            description="  Added   unit tests for   parser  ",
            category="Testing",
            tags=["CLI", "tests", "cli"],
            duration_minutes=45,
            timestamp=ts,
        )
        self.assertEqual(entry.description, "Added unit tests for parser")
        self.assertEqual(entry.category, "testing")
        self.assertEqual(entry.tags, ("cli", "tests"))
        self.assertEqual(entry.duration_minutes, 45)
        self.assertEqual(entry.timestamp_utc, "2026-12-01T09:30:00+00:00")

    def test_roundtrip_serialization(self) -> None:
        original = WorkEntry.create(
            description="Refactored storage module error handling",
            category="coding",
            tags=["storage"],
            duration_minutes=30,
        )
        restored = WorkEntry.from_dict(original.to_dict())
        self.assertEqual(restored, original)

    def test_invalid_payload_raises(self) -> None:
        with self.assertRaises(ValueError):
            WorkEntry.from_dict({"category": "coding", "description": "Missing timestamp"})
        with self.assertRaises(ValueError):
            WorkEntry.from_dict(
                {
                    "timestamp_utc": "not-a-timestamp",
                    "category": "coding",
                    "description": "Invalid timestamp",
                }
            )


if __name__ == "__main__":
    unittest.main()
