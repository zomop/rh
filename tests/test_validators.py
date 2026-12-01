"""Unit tests for input validation helpers."""

from __future__ import annotations

import unittest

from src.validators import (
    validate_category,
    validate_description,
    validate_tags,
    validate_watch_interval,
)


class TestValidators(unittest.TestCase):
    def test_validate_description_bounds(self) -> None:
        self.assertEqual(
            validate_description("  Implemented JSONL parser  "),
            "Implemented JSONL parser",
        )
        with self.assertRaises(ValueError):
            validate_description("short")
        with self.assertRaises(ValueError):
            validate_description("x" * 501)

    def test_validate_category(self) -> None:
        self.assertEqual(validate_category("Coding"), "coding")
        with self.assertRaises(ValueError):
            validate_category("gaming")

    def test_validate_watch_interval(self) -> None:
        self.assertEqual(validate_watch_interval(5), 5)
        with self.assertRaises(ValueError):
            validate_watch_interval(4)
        with self.assertRaises(ValueError):
            validate_watch_interval(True)

    def test_validate_tags(self) -> None:
        self.assertEqual(validate_tags(["CLI", "unit_test", "cli"]), ("cli", "unit_test"))
        with self.assertRaises(ValueError):
            validate_tags(["bad tag!"])


if __name__ == "__main__":
    unittest.main()
