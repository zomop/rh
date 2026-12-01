# Configuration Guide

RH Activity Tracker works out of the box without configuration files. Projects that wish to customize defaults can create an optional `.rh-tracker.json` file at the repository root.

## Example `.rh-tracker.json`

```json
{
  "default_category": "coding",
  "watch_interval": 10,
  "auto_push": false,
  "log_file": "activity/worklog.jsonl"
}
```

## Supported Keys

- **`default_category`** (`string`, default `"coding"`): Must be one of `coding`, `documentation`, `testing`, `research`, `design`, or `maintenance`.
- **`watch_interval`** (`integer`, default `10`): Polling interval in seconds (minimum `5`).
- **`auto_push`** (`boolean`, default `false`): Whether commits should be pushed automatically when `--push` is enabled by configuration.
- **`log_file`** (`string`, default `"activity/worklog.jsonl"`): Relative or absolute path to the JSONL worklog file.
