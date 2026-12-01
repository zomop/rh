"""Human-readable duration parsing and formatting utilities."""

from __future__ import annotations

import re

DURATION_PATTERN = re.compile(r"^\s*(?:(\d+)\s*h)?\s*(?:(\d+)\s*m)?\s*$", re.IGNORECASE)


def parse_duration(raw: str | int | None) -> int | None:
    """Parse durations like '45m', '1h30m', '2h', or integer minutes into minutes."""
    if raw is None:
        return None
    if isinstance(raw, bool):
        raise ValueError("Duration cannot be a boolean value.")
    if isinstance(raw, int):
        if raw <= 0 or raw > 1440:
            raise ValueError("Duration must be between 1 and 1440 minutes.")
        return raw

    cleaned = raw.strip()
    if not cleaned:
        return None
    if cleaned.isdigit():
        minutes = int(cleaned)
    else:
        match = DURATION_PATTERN.match(cleaned)
        if not match or (match.group(1) is None and match.group(2) is None):
            raise ValueError(f"Invalid duration '{raw}'. Examples: '30m', '1h15m', '90'.")
        hours = int(match.group(1) or 0)
        mins = int(match.group(2) or 0)
        minutes = hours * 60 + mins

    if minutes <= 0 or minutes > 1440:
        raise ValueError("Duration must be between 1 and 1440 minutes.")
    return minutes


def format_duration(minutes: int | None) -> str:
    """Format integer minutes into concise 'Xh Ym' notation."""
    if minutes is None:
        return "-"
    if minutes < 0:
        raise ValueError("Duration minutes cannot be negative.")
    hours, rem = divmod(minutes, 60)
    if hours and rem:
        return f"{hours}h {rem}m"
    if hours:
        return f"{hours}h"
    return f"{rem}m"
