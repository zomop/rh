"""Integration tests for tools/auto_commit.py."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.git_utils import head_short_sha, run_git
from tools.auto_commit import main as auto_commit_main


class TestAutoCommit(unittest.TestCase):
    def test_dry_run_and_once_commit_in_temp_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            run_git("init", "-b", "main", cwd=repo)
            run_git("config", "user.name", "Tester", cwd=repo)
            run_git("config", "user.email", "tester@example.com", cwd=repo)

            (repo / "notes.txt").write_text("draft\n", encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = auto_commit_main(["--once", "--dry-run", "--cwd", str(repo)])
            self.assertEqual(rc, 0)
            self.assertIsNone(head_short_sha(repo))

            with redirect_stdout(io.StringIO()):
                rc = auto_commit_main(["--once", "--cwd", str(repo), "--message", "docs: add notes"])
            self.assertEqual(rc, 0)
            self.assertIsNotNone(head_short_sha(repo))


if __name__ == "__main__":
    unittest.main()
