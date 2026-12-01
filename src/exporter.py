"""Export worklog entries to Markdown, CSV, or JSON files."""

from __future__ import annotations

from pathlib import Path

from src.formatters import format_csv, format_json, format_markdown
from src.models import WorkEntry

SUPPORTED_EXPORT_FORMATS: tuple[str, ...] = ("md", "csv", "json")


def render_export(entries: list[WorkEntry], fmt: str) -> str:
    """Render entries into the specified export format string."""
    normalized = fmt.strip().lower()
    if normalized == "md":
        return format_markdown(entries)
    if normalized == "csv":
        return format_csv(entries)
    if normalized == "json":
        return format_json(entries)
    allowed = ", ".join(SUPPORTED_EXPORT_FORMATS)
    raise ValueError(f"Unsupported export format '{fmt}'. Choose one of: {allowed}.")


def export_entries(entries: list[WorkEntry], output_path: Path, fmt: str) -> Path:
    """Write formatted entries to disk at output_path and return the path."""
    content = render_export(entries, fmt)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8", newline="\n")
    return output_path
