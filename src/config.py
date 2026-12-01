"""Configuration loader for optional .rh-tracker.json project settings."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from src.constants import DEFAULT_CONFIG_FILE, DEFAULT_LOG_FILE, ROOT
from src.validators import validate_category, validate_watch_interval


@dataclass(frozen=True)
class TrackerConfig:
    """Resolved configuration for RH Activity Tracker."""

    default_category: str = "coding"
    watch_interval: int = 10
    auto_push: bool = False
    log_file: Path = DEFAULT_LOG_FILE


def load_config(config_path: Path = DEFAULT_CONFIG_FILE, root: Path = ROOT) -> TrackerConfig:
    """Load configuration from JSON if present; otherwise return defaults."""
    if not config_path.exists():
        return TrackerConfig(log_file=root / "activity" / "worklog.jsonl")

    try:
        raw = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Malformed configuration file {config_path}: {exc}") from exc

    if not isinstance(raw, dict):
        raise ValueError(f"Configuration file {config_path} must contain a JSON object.")

    category = validate_category(str(raw.get("default_category", "coding")))
    interval = validate_watch_interval(int(raw.get("watch_interval", 10)))
    auto_push = bool(raw.get("auto_push", False))
    rel_log = raw.get("log_file", "activity/worklog.jsonl")
    if not isinstance(rel_log, str) or not rel_log.strip():
        raise ValueError("Configuration 'log_file' must be a non-empty string path.")

    resolved_log = Path(rel_log)
    if not resolved_log.is_absolute():
        resolved_log = root / resolved_log

    return TrackerConfig(
        default_category=category,
        watch_interval=interval,
        auto_push=auto_push,
        log_file=resolved_log,
    )
