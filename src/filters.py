"""Filtering helpers for querying worklog entries."""

from __future__ import annotations

from datetime import date, datetime, time, timezone

from src.models import WorkEntry


def _parse_bound(raw: str, *, end_of_day: bool = False) -> datetime:
    """Parse an ISO date (YYYY-MM-DD) or full ISO timestamp into UTC datetime."""
    cleaned = raw.strip()
    if len(cleaned) == 10 and cleaned.count("-") == 2:
        d = date.fromisoformat(cleaned)
        t = time(23, 59, 59) if end_of_day else time(0, 0, 0)
        return datetime.combine(d, t, tzinfo=timezone.utc)
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def filter_entries(
    entries: list[WorkEntry],
    *,
    category: str | None = None,
    tag: str | None = None,
    since: str | None = None,
    until: str | None = None,
    query: str | None = None,
    limit: int | None = None,
) -> list[WorkEntry]:
    """Filter worklog entries by category, tag, date bounds, substring query, and limit."""
    since_dt = _parse_bound(since, end_of_day=False) if since else None
    until_dt = _parse_bound(until, end_of_day=True) if until else None
    cat_norm = category.strip().lower() if category else None
    tag_norm = tag.strip().lower() if tag else None
    query_norm = query.strip().lower() if query else None

    matched: list[WorkEntry] = []
    for entry in entries:
        if cat_norm and entry.category != cat_norm:
            continue
        if tag_norm and tag_norm not in entry.tags:
            continue
        ts = entry.parsed_timestamp()
        if since_dt and ts < since_dt:
            continue
        if until_dt and ts > until_dt:
            continue
        if query_norm and query_norm not in entry.description.lower():
            continue
        matched.append(entry)

    if limit is not None and limit >= 0:
        return matched[-limit:] if limit > 0 else []
    return matched
