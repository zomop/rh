"""Output formatters for rendering worklog entries and statistics."""

from __future__ import annotations

import csv
import io
import json

from src.models import WorkEntry
from src.stats import WorklogStats


def format_table(entries: list[WorkEntry]) -> str:
    """Format entries into an aligned plain-text terminal table."""
    if not entries:
        return "No worklog entries found."
    lines = [
        f"{'TIMESTAMP (UTC)':<25} | {'CATEGORY':<13} | {'DURATION':<8} | DESCRIPTION",
        "-" * 88,
    ]
    for entry in entries:
        dur = f"{entry.duration_minutes}m" if entry.duration_minutes is not None else "-"
        tag_suffix = f" [{' '.join(f'#{t}' for t in entry.tags)}]" if entry.tags else ""
        lines.append(
            f"{entry.timestamp_utc:<25} | {entry.category:<13} | {dur:<8} | {entry.description}{tag_suffix}"
        )
    return "\n".join(lines)


def format_markdown(entries: list[WorkEntry]) -> str:
    """Render worklog entries as a GitHub-flavored Markdown table."""
    lines = [
        "# Worklog Export",
        "",
        "| Timestamp (UTC) | Category | Duration | Tags | Description |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for entry in entries:
        dur = f"{entry.duration_minutes}m" if entry.duration_minutes is not None else "-"
        tags = ", ".join(f"`{t}`" for t in entry.tags) if entry.tags else "-"
        desc = entry.description.replace("|", "\\|")
        lines.append(f"| `{entry.timestamp_utc}` | {entry.category} | {dur} | {tags} | {desc} |")
    return "\n".join(lines) + "\n"


def format_csv(entries: list[WorkEntry]) -> str:
    """Render worklog entries as RFC 4180 CSV text."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["timestamp_utc", "category", "duration_minutes", "tags", "description", "record_type"])
    for entry in entries:
        writer.writerow([
            entry.timestamp_utc,
            entry.category,
            "" if entry.duration_minutes is None else entry.duration_minutes,
            ";".join(entry.tags),
            entry.description,
            entry.record_type,
        ])
    return buf.getvalue()


def format_json(entries: list[WorkEntry]) -> str:
    """Render worklog entries as pretty-printed JSON array."""
    return json.dumps([e.to_dict() for e in entries], indent=2, ensure_ascii=False) + "\n"


def format_stats(stats: WorklogStats) -> str:
    """Format aggregated WorklogStats as a readable summary block."""
    lines = [
        "Worklog Summary",
        "===============",
        f"Total entries       : {stats.total_entries}",
        f"Active days         : {stats.active_days}",
        f"Longest streak      : {stats.longest_streak_days} day(s)",
        f"Current streak      : {stats.current_streak_days} day(s)",
        f"Total logged time   : {stats.total_duration_minutes} minute(s)",
    ]
    if stats.by_category:
        lines.append("\nBy category:")
        for cat, count in stats.by_category.items():
            lines.append(f"  - {cat:<15} {count}")
    if stats.by_tag:
        lines.append("\nBy tag:")
        for tag, count in stats.by_tag.items():
            lines.append(f"  - #{tag:<14} {count}")
    return "\n".join(lines)
