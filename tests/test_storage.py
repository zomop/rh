"""Unit tests for JSONL storage reader and writer."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.models import WorkEntry
from src.storage import WorklogStorageError, append_entry, read_entries


class TestStorage(unittest.TestCase):
    def test_append_and_read_entries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "activity" / "worklog.jsonl"
            e1 = WorkEntry.create("Implemented storage module", "coding", tags=["io"])
            e2 = WorkEntry.create("Added storage unit tests", "testing", duration_minutes=20)
            append_entry(e1, log_path)
            append_entry(e2, log_path)

            loaded = read_entries(log_path)
            self.assertEqual(loaded, [e1, e2])

    def test_corrupt_line_raises_in_strict_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / "worklog.jsonl"
            log_path.write_text('{"bad_json":\n', encoding="utf-8")
            with self.assertRaises(WorklogStorageError):
                read_entries(log_path, strict=True)
            self.assertEqual(read_entries(log_path, strict=False), [])


if __name__ == "__main__":
    unittest.main()
