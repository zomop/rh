"""Unit tests for file export helpers."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.exporter import export_entries, render_export
from src.models import WorkEntry


class TestExporter(unittest.TestCase):
    def test_export_entries_writes_supported_formats(self) -> None:
        entry = WorkEntry.create("Built worklog file exporter", "coding", tags=["export"])
        with tempfile.TemporaryDirectory() as tmp:
            for fmt in ("md", "csv", "json"):
                target = Path(tmp) / f"report.{fmt}"
                result = export_entries([entry], target, fmt)
                self.assertTrue(result.exists())
                self.assertIn("Built worklog file exporter", result.read_text(encoding="utf-8"))

    def test_unsupported_format_raises(self) -> None:
        with self.assertRaises(ValueError):
            render_export([], "xml")


if __name__ == "__main__":
    unittest.main()
