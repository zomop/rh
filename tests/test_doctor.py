"""Unit tests for repository health diagnostics."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.doctor import run_doctor
from src.git_utils import run_git
from src.models import WorkEntry
from src.storage import append_entry


class TestDoctor(unittest.TestCase):
    def test_doctor_reports_healthy_configured_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            run_git("init", "-b", "main", cwd=repo)
            run_git("config", "user.name", "Tester", cwd=repo)
            run_git("config", "user.email", "tester@example.com", cwd=repo)
            run_git("remote", "add", "origin", "https://github.com/example/demo.git", cwd=repo)

            log_file = repo / "activity" / "worklog.jsonl"
            append_entry(WorkEntry.create("Configured health check test", "testing"), log_file)

            results = run_doctor(cwd=repo, log_file=log_file)
            self.assertTrue(all(r.passed for r in results))


if __name__ == "__main__":
    unittest.main()
