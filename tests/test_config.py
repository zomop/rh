"""Unit tests for .rh-tracker.json configuration loader."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.config import load_config


class TestConfig(unittest.TestCase):
    def test_missing_config_returns_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = load_config(root / ".rh-tracker.json", root=root)
            self.assertEqual(cfg.default_category, "coding")
            self.assertEqual(cfg.watch_interval, 10)
            self.assertFalse(cfg.auto_push)

    def test_valid_custom_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg_path = root / ".rh-tracker.json"
            cfg_path.write_text(
                json.dumps(
                    {
                        "default_category": "testing",
                        "watch_interval": 15,
                        "auto_push": True,
                        "log_file": "logs/custom.jsonl",
                    }
                ),
                encoding="utf-8",
            )
            cfg = load_config(cfg_path, root=root)
            self.assertEqual(cfg.default_category, "testing")
            self.assertEqual(cfg.watch_interval, 15)
            self.assertTrue(cfg.auto_push)
            self.assertEqual(cfg.log_file, root / "logs" / "custom.jsonl")


if __name__ == "__main__":
    unittest.main()
