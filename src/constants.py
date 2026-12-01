"""Shared constants and configuration defaults for RH Activity Tracker."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOG_DIR = ROOT / "activity"
DEFAULT_LOG_FILE = DEFAULT_LOG_DIR / "worklog.jsonl"
DEFAULT_CONFIG_FILE = ROOT / ".rh-tracker.json"

VALID_CATEGORIES: tuple[str, ...] = (
    "coding",
    "documentation",
    "testing",
    "research",
    "design",
    "maintenance",
)

MIN_DESCRIPTION_LENGTH = 12
MAX_DESCRIPTION_LENGTH = 500
MIN_WATCH_INTERVAL_SECONDS = 5
MAX_TAG_LENGTH = 32
MAX_TAGS_PER_ENTRY = 10
