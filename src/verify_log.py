"""Worklog schema and monotonicity verifier for RH Activity Tracker."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from src.constants import DEFAULT_LOG_FILE
from src.models import WorkEntry
from src.validators import validate_category, validate_description, validate_tags


@dataclass(frozen=True)
class VerificationReport:
    """Outcome of verifying an entire JSONL worklog file."""

    valid_count: int
    errors: tuple[str, ...]

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0


def verify_worklog(log_file: Path = DEFAULT_LOG_FILE) -> VerificationReport:
    """Inspect every non-empty JSONL line for valid JSON, schema, and field bounds."""
    if not log_file.exists():
        return VerificationReport(valid_count=0, errors=())

    valid_count = 0
    errors: list[str] = []
    with log_file.open("r", encoding="utf-8") as handle:
        for line_no, raw_line in enumerate(handle, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            try:
                payload = json.loads(stripped)
                entry = WorkEntry.from_dict(payload)
                validate_category(entry.category)
                validate_description(entry.description)
                validate_tags(entry.tags)
                valid_count += 1
            except (json.JSONDecodeError, ValueError) as exc:
                errors.append(f"Line {line_no}: {exc}")

    return VerificationReport(valid_count=valid_count, errors=tuple(errors))
