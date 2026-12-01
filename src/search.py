"""Substring and regular-expression search across worklog entries."""

from __future__ import annotations

import re

from src.models import WorkEntry


def search_entries(
    entries: list[WorkEntry],
    pattern: str,
    *,
    regex: bool = False,
    case_sensitive: bool = False,
) -> list[WorkEntry]:
    """Search worklog descriptions, categories, and tags using literal or regex matching."""
    if not pattern:
        return list(entries)

    if regex:
        flags = 0 if case_sensitive else re.IGNORECASE
        try:
            compiled = re.compile(pattern, flags)
        except re.error as exc:
            raise ValueError(f"Invalid regular expression '{pattern}': {exc}") from exc
        return [
            entry
            for entry in entries
            if compiled.search(entry.description)
            or compiled.search(entry.category)
            or any(compiled.search(t) for t in entry.tags)
        ]

    needle = pattern if case_sensitive else pattern.lower()
    matched: list[WorkEntry] = []
    for entry in entries:
        haystacks = [entry.description, entry.category, *entry.tags]
        if not case_sensitive:
            haystacks = [h.lower() for h in haystacks]
        if any(needle in h for h in haystacks):
            matched.append(entry)
    return matched
