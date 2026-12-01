"""Unit tests for Git helper utilities in isolated temporary repositories."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.git_utils import (
    current_branch,
    ensure_repo,
    has_staged_changes,
    head_short_sha,
    run_git,
)


class TestGitUtils(unittest.TestCase):
    def test_non_repo_raises_runtime_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(RuntimeError):
                ensure_repo(Path(tmp))

    def test_repo_helpers_detect_staged_changes_and_sha(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            run_git("init", "-b", "main", cwd=repo)
            run_git("config", "user.name", "Tester", cwd=repo)
            run_git("config", "user.email", "tester@example.com", cwd=repo)

            ensure_repo(repo)
            self.assertIsNone(head_short_sha(repo))
            self.assertFalse(has_staged_changes(repo))

            sample = repo / "sample.txt"
            sample.write_text("hello\n", encoding="utf-8")
            run_git("add", "sample.txt", cwd=repo)
            self.assertTrue(has_staged_changes(repo))

            run_git("commit", "-m", "initial", cwd=repo)
            self.assertEqual(current_branch(repo), "main")
            self.assertIsNotNone(head_short_sha(repo))


if __name__ == "__main__":
    unittest.main()
