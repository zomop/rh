"""Data models for RH Activity Tracker worklog entries."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class WorkEntry:
    """Represents a single recorded work item in the JSONL worklog."""

    timestamp_utc: str
    category: str
    description: str
    record_type: str = "user_reported_work"
    tags: tuple[str, ...] = field(default_factory=tuple)
    duration_minutes: int | None = None

    @classmethod
    def create(
        cls,
        description: str,
        category: str,
        tags: list[str] | tuple[str, ...] = (),
        duration_minutes: int | None = None,
        timestamp: datetime | None = None,
    ) -> WorkEntry:
        dt = timestamp or datetime.now(timezone.utc)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        iso_ts = dt.astimezone(timezone.utc).isoformat(timespec="seconds")
        clean_tags = tuple(dict.fromkeys(t.strip().lower() for t in tags if t.strip()))
        return cls(
            timestamp_utc=iso_ts,
            category=category.strip().lower(),
            description=" ".join(description.split()).strip(),
            tags=clean_tags,
            duration_minutes=duration_minutes,
        )

    def parsed_timestamp(self) -> datetime:
        dt = datetime.fromisoformat(self.timestamp_utc)
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "timestamp_utc": self.timestamp_utc,
            "category": self.category,
            "description": self.description,
            "record_type": self.record_type,
        }
        if self.tags:
            payload["tags"] = list(self.tags)
        if self.duration_minutes is not None:
            payload["duration_minutes"] = self.duration_minutes
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkEntry:
        if not isinstance(data, dict):
            raise ValueError("WorkEntry payload must be a JSON object.")
        for key in ("timestamp_utc", "category", "description"):
            if key not in data or not isinstance(data[key], str) or not data[key].strip():
                raise ValueError(f"Missing or invalid required field: {key}")
        # Validate ISO timestamp
        datetime.fromisoformat(data["timestamp_utc"])
        raw_tags = data.get("tags") or []
        if not isinstance(raw_tags, list) or not all(isinstance(t, str) for t in raw_tags):
            raise ValueError("Field 'tags' must be a list of strings.")
        duration = data.get("duration_minutes")
        if duration is not None and (not isinstance(duration, int) or isinstance(duration, bool) or duration < 0):
            raise ValueError("Field 'duration_minutes' must be a non-negative integer.")
        return cls(
            timestamp_utc=data["timestamp_utc"],
            category=data["category"],
            description=data["description"],
            record_type=str(data.get("record_type", "user_reported_work")),
            tags=tuple(raw_tags),
            duration_minutes=duration,
        )
