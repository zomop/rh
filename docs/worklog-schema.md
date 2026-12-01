# Worklog JSONL Schema

RH Activity Tracker stores user-reported entries in `activity/worklog.jsonl` using UTF-8 JSON Lines (one JSON object per line, `\n` line endings).

## Fields

| Field | Type | Required | Constraints |
| :--- | :--- | :---: | :--- |
| `timestamp_utc` | `string` | Yes | Valid ISO-8601 timestamp normalized to UTC (`+00:00`). |
| `category` | `string` | Yes | One of `coding`, `documentation`, `testing`, `research`, `design`, `maintenance`. |
| `description` | `string` | Yes | Trimmed single-line string, 12 to 500 characters. |
| `record_type` | `string` | Yes | Defaults to `"user_reported_work"`. |
| `tags` | `string[]` | No | Optional array of up to 10 lowercase alphanumeric/hyphen/underscore tags (max 32 chars each). |
| `duration_minutes` | `integer` | No | Optional positive integer between `1` and `1440`. |

## Example Entry

```json
{"timestamp_utc": "2026-12-01T09:30:00+00:00", "category": "testing", "description": "Added unit tests for JSONL schema verifier", "record_type": "user_reported_work", "tags": ["cli", "schema"], "duration_minutes": 30}
```

## Verification

Run `python src/activity_tracker.py verify` at any time (or in CI) to check that every line in `activity/worklog.jsonl` conforms to this schema.
