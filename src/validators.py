"""Input validation helpers for RH Activity Tracker."""

from __future__ import annotations

import re

from src.constants import (
    MAX_DESCRIPTION_LENGTH,
    MAX_TAG_LENGTH,
    MAX_TAGS_PER_ENTRY,
    MIN_DESCRIPTION_LENGTH,
    MIN_WATCH_INTERVAL_SECONDS,
    VALID_CATEGORIES,
)

TAG_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


def validate_description(description: str) -> str:
    """Normalize whitespace and verify description length bounds."""
    clean = " ".join(description.split()).strip()
    if len(clean) < MIN_DESCRIPTION_LENGTH:
        raise ValueError(
            f"Description must be at least {MIN_DESCRIPTION_LENGTH} characters and describe real work."
        )
    if len(clean) > MAX_DESCRIPTION_LENGTH:
        raise ValueError(f"Description must be {MAX_DESCRIPTION_LENGTH} characters or fewer.")
    return clean


def validate_category(category: str) -> str:
    """Ensure the provided work category is supported."""
    normalized = category.strip().lower()
    if normalized not in VALID_CATEGORIES:
        allowed = ", ".join(VALID_CATEGORIES)
        raise ValueError(f"Unsupported category '{category}'. Choose one of: {allowed}.")
    return normalized


def validate_watch_interval(interval: int) -> int:
    """Ensure watch interval meets the minimum polling threshold."""
    if isinstance(interval, bool) or not isinstance(interval, int) or interval < MIN_WATCH_INTERVAL_SECONDS:
        raise ValueError(f"Watch interval must be at least {MIN_WATCH_INTERVAL_SECONDS} seconds.")
    return interval


def validate_tags(tags: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    """Validate and deduplicate entry tags."""
    seen: list[str] = []
    for raw in tags:
        tag = raw.strip().lower()
        if not tag:
            continue
        if len(tag) > MAX_TAG_LENGTH:
            raise ValueError(f"Tag '{tag}' exceeds {MAX_TAG_LENGTH} characters.")
        if not TAG_PATTERN.match(tag):
            raise ValueError(
                f"Invalid tag '{tag}'. Use lowercase letters, digits, hyphens, or underscores."
            )
        if tag not in seen:
            seen.append(tag)
    if len(seen) > MAX_TAGS_PER_ENTRY:
        raise ValueError(f"At most {MAX_TAGS_PER_ENTRY} tags may be attached to one entry.")
    return tuple(seen)
