"""Unit tests for package version consistency."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

from src import __version__

ROOT = Path(__file__).resolve().parent.parent


class TestVersion(unittest.TestCase):
    def test_cli_version_matches_package_version(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "src", "--version"],
            cwd=ROOT,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
        )
        self.assertEqual(proc.stdout.strip(), f"rh-tracker {__version__}")


if __name__ == "__main__":
    unittest.main()
