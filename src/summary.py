"""Daily and weekly digest generator for RH Activity Tracker."""

from __future__ import annotations

from collections import defaultdict

from src.duration import format_duration
from src.models import WorkEntry


def _period_key(entry: WorkEntry, period: str) -> str:
    dt = entry.parsed_timestamp()
    if period == "daily":
        return dt.date().isoformat()
    if period == "weekly":
        iso_year, iso_week, _ = dt.isocalendar()
        return f"{iso_year}-W{iso_week:02d}"
    raise ValueError(f"Unsupported summary period '{period}'. Choose 'daily' or 'weekly'.")


def build_summary(entries: list[WorkEntry], period: str = "daily") -> str:
    """Group entries by day or ISO week and format a human-readable digest."""
    normalized = period.strip().lower()
    if normalized not in ("daily", "weekly"):
        raise ValueError(f"Unsupported summary period '{period}'. Choose 'daily' or 'weekly'.")

    if not entries:
        return "No worklog entries available for summary."

    grouped: dict[str, list[WorkEntry]] = defaultdict(list)
    for entry in entries:
        grouped[_period_key(entry, normalized)].append(entry)

    lines: list[str] = [f"Worklog {normalized.capitalize()} Digest", "=" * 28]
    for bucket in sorted(grouped):
        bucket_entries = grouped[bucket]
        total_min = sum(e.duration_minutes or 0 for e in bucket_entries)
        dur_label = f" ({format_duration(total_min)})" if total_min > 0 else ""
        lines.append(f"\n[{bucket}] — {len(bucket_entries)} item(s){dur_label}")
        for item in bucket_entries:
            lines.append(f"  * ({item.category}) {item.description}")
    return "\n".join(lines)
