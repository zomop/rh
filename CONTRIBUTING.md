# Contributing to RH Activity Tracker

Thank you for contributing to **RH Activity Tracker**!

## Development Setup

1. Clone the repository and ensure Python 3.9+ is installed.
2. Optionally install in editable mode:
   ```bash
   python -m pip install -e .
   ```

## Running the Test Suite

Run all unit and integration tests using Python's built-in `unittest` runner:

```bash
python -m unittest discover -s tests -v
```

Verify worklog schema integrity and syntax compilation:

```bash
python -m compileall -q src tools tests
python src/activity_tracker.py verify
```

## Guidelines

- Keep runtime code free of third-party dependencies (standard library only).
- Add focused unit tests in `tests/` for every new module or CLI option.
- Never generate synthetic commits or empty commits.
