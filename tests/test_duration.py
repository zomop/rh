"""Unit tests for duration parsing and formatting."""

from __future__ import annotations

import unittest

from src.duration import format_duration, parse_duration


class TestDuration(unittest.TestCase):
    def test_parse_duration_formats(self) -> None:
        self.assertIsNone(parse_duration(None))
        self.assertIsNone(parse_duration("   "))
        self.assertEqual(parse_duration("45m"), 45)
        self.assertEqual(parse_duration("1h30m"), 90)
        self.assertEqual(parse_duration("2h"), 120)
        self.assertEqual(parse_duration("75"), 75)
        self.assertEqual(parse_duration(60), 60)

    def test_parse_duration_rejects_invalid(self) -> None:
        for invalid in ("0m", "2000m", "-5m", "abc", True):
            with self.assertRaises(ValueError):
                parse_duration(invalid)  # type: ignore[arg-type]

    def test_format_duration(self) -> None:
        self.assertEqual(format_duration(None), "-")
        self.assertEqual(format_duration(30), "30m")
        self.assertEqual(format_duration(60), "1h")
        self.assertEqual(format_duration(95), "1h 35m")


if __name__ == "__main__":
    unittest.main()
