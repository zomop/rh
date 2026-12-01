# Architecture Overview

RH Activity Tracker separates CLI parsing, domain validation, JSONL persistence, analytics, output formatting, and Git subprocess execution into focused zero-dependency Python modules.

## Module Graph

```mermaid
flowchart TD
    CLI["src/activity_tracker.py"] --> V["src/validators.py"]
    CLI --> D["src/duration.py"]
    CLI --> T["src/tags.py"]
    CLI --> S["src/storage.py"]
    CLI --> F["src/filters.py"]
    CLI --> SR["src/search.py"]
    CLI --> ST["src/stats.py"]
    CLI --> SM["src/summary.py"]
    CLI --> EX["src/exporter.py"]
    CLI --> VF["src/verify_log.py"]
    CLI --> DC["src/doctor.py"]
    CLI --> G["src/git_utils.py"]
    S --> M["src/models.py"]
    EX --> FM["src/formatters.py"]
```

## Design Principles

1. **Zero third-party runtime dependencies**: Uses only the Python 3.9+ standard library so any contributor can run the CLI immediately.
2. **Real work only**: Never generates synthetic commits or empty commits (`git diff --cached --quiet` guards every commit path).
3. **Immutable domain records**: `WorkEntry` and `WorklogStats` use frozen dataclasses for predictable testing and serialization.
