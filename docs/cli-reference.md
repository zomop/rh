# CLI Reference

`rh-tracker` (or `python src/activity_tracker.py` / `python -m src`) provides subcommands for recording, inspecting, verifying, and exporting real work completed in a Git repository.

## Global Options

| Flag | Description |
| :--- | :--- |
| `--version` | Display the installed `rh-tracker` version and exit. |
| `--log-file <path>` | Override the target JSONL worklog file (default: `activity/worklog.jsonl`). |

## Subcommands

### `log`

Record a real task you completed and commit `activity/worklog.jsonl`:

```bash
python src/activity_tracker.py log \
  --category coding \
  --description "Implemented duration parser for worklog entries" \
  --tags "cli,duration" \
  --duration "45m"
```

- `--category`: One of `coding`, `documentation`, `testing`, `research`, `design`, `maintenance`.
- `--description`: Required summary between 12 and 500 characters.
- `--tags`: Optional comma-separated tags (`cli,tests`).
- `--duration`: Optional human-readable duration (`30m`, `1h15m`, `90`).
- `--dry-run`: Validate inputs without writing to disk or creating a Git commit.
- `--push`: Push the created commit to the configured Git remote.

### `watch`

Poll the repository for real file modifications and commit them:

```bash
python src/activity_tracker.py watch --interval 10
```

### `list`

List recorded entries filtered by category, tag, date range, or count:

```bash
python src/activity_tracker.py list --category testing --since 2026-11-01 --limit 20
```

### `search`

Search descriptions, categories, and tags via literal text or regular expressions:

```bash
python src/activity_tracker.py search "parser" --regex
```

### `stats`

Display total entries, active days, longest/current streaks, total logged minutes, and category/tag breakdowns:

```bash
python src/activity_tracker.py stats
```

### `summary`

Generate chronological daily or ISO-weekly digests:

```bash
python src/activity_tracker.py summary --period weekly
```

### `export`

Export the worklog to Markdown (`md`), CSV (`csv`), or JSON (`json`):

```bash
python src/activity_tracker.py export --format md --output activity/report.md
```

### `verify`

Validate every JSONL line against schema, timestamp, category, description, and tag rules:

```bash
python src/activity_tracker.py verify
```

### `doctor`

Run repository health checks (Git work tree, `user.name`/`user.email`, remotes, and worklog integrity):

```bash
python src/activity_tracker.py doctor
```
