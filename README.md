# RH Activity Tracker

[![CI](https://github.com/zomop/rh/actions/workflows/ci.yml/badge.svg)](https://github.com/zomop/rh/actions/workflows/ci.yml)
[![24/7 Health Check](https://github.com/zomop/rh/actions/workflows/scheduled-health.yml/badge.svg)](https://github.com/zomop/rh/actions/workflows/scheduled-health.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

**RH Activity Tracker** is a zero-dependency Python CLI and library for recording real work completed in a Git project, analyzing streaks and worklogs, exporting reports, and committing genuine repository changes. It never invents tasks, creates fake activity, or creates empty commits.

## Requirements

- Python 3.9 or newer (standard library only — zero external dependencies)
- Git with a configured identity and remote

## Quickstart

Install in editable mode (optional) or run directly from the repository root:

```bash
python -m pip install -e .
```

### Record completed work

```bash
python src/activity_tracker.py log \
  --category coding \
  --description "Implemented input validation for the configuration parser" \
  --tags "config,validation" \
  --duration "45m"
```

This validates and appends one user-reported entry to `activity/worklog.jsonl` and commits it. Add `--dry-run` to validate without writing, or `--push` to push the commit to your configured Git remote.

### Query, analyze, and export worklogs

```bash
# List filtered entries
python src/activity_tracker.py list --category coding --limit 10

# Search with literal text or regular expressions
python src/activity_tracker.py search "parser" --regex

# Show summary statistics and streaks
python src/activity_tracker.py stats

# Build daily or ISO-weekly digests
python src/activity_tracker.py summary --period weekly

# Export to Markdown, CSV, or JSON
python src/activity_tracker.py export --format md --output activity/report.md

# Verify JSONL schema integrity & repository health
python src/activity_tracker.py verify
python src/activity_tracker.py doctor

# Launch live HTTP status & worklog dashboard
python src/activity_tracker.py serve --host 0.0.0.0 --port 8000
```

### Automated 24/7 Cloud Health Check

GitHub Actions runs [`.github/workflows/scheduled-health.yml`](./.github/workflows/scheduled-health.yml) automatically every 6 hours (`0 */6 * * *`) and on manual `workflow_dispatch` to verify schema integrity, run the full test suite, and publish a live Markdown digest to the GitHub Actions Job Summary—without generating synthetic commits.

### Automatically commit real file changes

```bash
python src/activity_tracker.py watch --interval 10
python tools/auto_commit.py --once --message "docs: update README"
```

Stop a continuous watcher with `Ctrl+C`. No changes means no commit.

## Testing

```bash
python -m unittest discover -s tests -v
```

## Documentation

- [CLI Reference](./docs/cli-reference.md)
- [Worklog JSONL Schema](./docs/worklog-schema.md)
- [Architecture Overview](./docs/architecture.md)
- [Configuration Guide (`.rh-tracker.json`)](./docs/configuration.md)
- [Contributing](./CONTRIBUTING.md) · [Changelog](./CHANGELOG.md)
