"""Tag parsing and aggregation helpers for RH Activity Tracker."""

from __future__ import annotations

from collections import Counter

from src.models import WorkEntry
from src.validators import validate_tags


def parse_tag_string(raw: str | None) -> tuple[str, ...]:
    """Parse a comma-separated tag argument such as 'cli, tests, git'."""
    if not raw or not raw.strip():
        return ()
    parts = [part.strip().lstrip("#") for part in raw.split(",")]
    return validate_tags([p for p in parts if p])


def top_tags(entries: list[WorkEntry], limit: int = 10) -> list[tuple[str, int]]:
    """Return the most frequently used tags sorted by descending count then name."""
    counts: Counter[str] = Counter()
    for entry in entries:
        for tag in entry.tags:
            counts[tag] += 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ranked[: max(0, limit)]
