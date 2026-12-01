"""JSONL storage engine for reading and appending worklog entries."""

from __future__ import annotations

import json
from pathlib import Path

from src.constants import DEFAULT_LOG_FILE
from src.models import WorkEntry


class WorklogStorageError(RuntimeError):
    """Raised when a JSONL worklog line is malformed or unreadable."""


def append_entry(entry: WorkEntry, log_file: Path = DEFAULT_LOG_FILE) -> Path:
    """Append a single validated WorkEntry to the JSONL worklog."""
    log_file.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(entry.to_dict(), ensure_ascii=False)
    with log_file.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(serialized + "\n")
    return log_file


def read_entries(
    log_file: Path = DEFAULT_LOG_FILE,
    *,
    strict: bool = True,
) -> list[WorkEntry]:
    """Read WorkEntry items from a JSONL worklog file."""
    if not log_file.exists():
        return []
    entries: list[WorkEntry] = []
    with log_file.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            try:
                payload = json.loads(stripped)
                entries.append(WorkEntry.from_dict(payload))
            except (json.JSONDecodeError, ValueError) as exc:
                if strict:
                    raise WorklogStorageError(
                        f"Invalid worklog entry at {log_file}:{line_number}: {exc}"
                    ) from exc
    return entries
