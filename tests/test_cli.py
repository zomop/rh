"""End-to-end CLI tests for RH Activity Tracker subcommands."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.activity_tracker import main
from src.models import WorkEntry
from src.storage import append_entry


class TestCLI(unittest.TestCase):
    def test_cli_read_and_dry_run_commands(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "worklog.jsonl"
            append_entry(
                WorkEntry.create("Implemented CLI integration tests", "testing", tags=["cli"], duration_minutes=35),
                log_file,
            )

            out_export = Path(tmp) / "report.md"
            for cmd in (
                ["--log-file", str(log_file), "log", "--description", "Dry run validation task", "--dry-run"],
                ["--log-file", str(log_file), "list", "--category", "testing"],
                ["--log-file", str(log_file), "search", "integration"],
                ["--log-file", str(log_file), "stats"],
                ["--log-file", str(log_file), "summary", "--period", "daily"],
                ["--log-file", str(log_file), "export", "--format", "md", "--output", str(out_export)],
                ["--log-file", str(log_file), "verify"],
            ):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = main(cmd)
                self.assertEqual(rc, 0, msg=f"Command failed: {cmd}")
            self.assertTrue(out_export.exists())


if __name__ == "__main__":
    unittest.main()
