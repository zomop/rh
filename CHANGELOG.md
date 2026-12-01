# Changelog

All notable changes to **RH Activity Tracker** are documented in this file.

## [0.2.0] - 2026-12-01

### Added
- PEP 621 `pyproject.toml` packaging and `rh-tracker` console script entry point.
- `python -m src` module execution support.
- Immutable `WorkEntry` and `WorklogStats` dataclasses with strict ISO-8601 validation.
- CLI subcommands: `list`, `search`, `stats`, `summary`, `export`, `verify`, and `doctor`.
- Optional `--tags`, `--duration`, and `--dry-run` flags on `log`, plus `--dry-run` and `--cwd` on `tools/auto_commit.py`.
- Export support for Markdown (`.md`), CSV (`.csv`), and JSON (`.json`).
- Optional `.rh-tracker.json` configuration loader.
- Full `unittest` suite covering all modules and CLI workflows, plus documentation under `docs/`.

## [0.1.0] - 2026-11-05

### Added
- Initial `src/activity_tracker.py` (`log` and `watch`) and `tools/auto_commit.py`.
