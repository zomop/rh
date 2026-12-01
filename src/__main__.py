"""Allow running RH Activity Tracker via `python -m src`."""

from __future__ import annotations

from src.activity_tracker import main

if __name__ == "__main__":
    raise SystemExit(main())
