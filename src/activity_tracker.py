#!/usr/bin/env python3
"""Record genuine project work, inspect worklogs, and commit real changes."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import __version__  # noqa: E402
from src.constants import DEFAULT_LOG_FILE, VALID_CATEGORIES  # noqa: E402
from src.doctor import run_doctor  # noqa: E402
from src.duration import parse_duration  # noqa: E402
from src.exporter import SUPPORTED_EXPORT_FORMATS, export_entries  # noqa: E402
from src.filters import filter_entries  # noqa: E402
from src.formatters import format_stats, format_table  # noqa: E402
from src.git_utils import ensure_repo, has_staged_changes, run_git  # noqa: E402
from src.models import WorkEntry  # noqa: E402
from src.search import search_entries  # noqa: E402
from src.server import run_server  # noqa: E402
from src.stats import compute_stats  # noqa: E402
from src.storage import append_entry, read_entries  # noqa: E402
from src.summary import build_summary  # noqa: E402
from src.tags import parse_tag_string  # noqa: E402
from src.validators import (  # noqa: E402
    validate_category,
    validate_description,
    validate_watch_interval,
)
from src.verify_log import verify_worklog  # noqa: E402

LOG_DIR = DEFAULT_LOG_FILE.parent
LOG_FILE = DEFAULT_LOG_FILE


def commit_changes(message: str, push: bool = False, log_file: Path = LOG_FILE) -> None:
    rel_path = str(log_file.relative_to(ROOT)) if log_file.is_relative_to(ROOT) else str(log_file)
    run_git("add", rel_path)
    if not has_staged_changes():
        print("No new changes to commit.")
        return
    run_git("commit", "-m", message)
    print(run_git("log", "-1", "--oneline").stdout.strip())
    if push:
        run_git("push")
        print("Pushed to the configured Git remote.")


def record_work(
    description: str,
    category: str,
    push: bool,
    *,
    tags: tuple[str, ...] = (),
    duration_minutes: int | None = None,
    dry_run: bool = False,
    log_file: Path = LOG_FILE,
) -> WorkEntry:
    clean_description = validate_description(description)
    clean_category = validate_category(category)
    entry = WorkEntry.create(
        description=clean_description,
        category=clean_category,
        tags=tags,
        duration_minutes=duration_minutes,
    )
    if dry_run:
        print(f"[dry-run] Would record {clean_category} work: {clean_description}")
        return entry
    append_entry(entry, log_file=log_file)
    display_path = log_file.relative_to(ROOT) if log_file.is_relative_to(ROOT) else log_file
    print(f"Recorded genuine work in {display_path}")
    commit_changes(f"docs(activity): record {clean_category} work", push=push, log_file=log_file)
    return entry


def watch(interval: int, push: bool, *, dry_run: bool = False) -> None:
    validate_watch_interval(interval)
    print(f"Watching {ROOT} for actual file changes every {interval}s. Press Ctrl+C to stop.")
    try:
        while True:
            status = run_git("status", "--porcelain").stdout.strip()
            if status:
                if dry_run:
                    print("[dry-run] Detected actual repository changes.")
                else:
                    run_git("add", "-A")
                    if has_staged_changes():
                        run_git("commit", "-m", "chore: save actual project changes")
                        print(run_git("log", "-1", "--oneline").stdout.strip())
                        if push:
                            run_git("push")
                            print("Pushed to the configured Git remote.")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nWatcher stopped.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Record genuine project work and commit real changes.")
    parser.add_argument("--version", action="version", version=f"rh-tracker {__version__}")
    parser.add_argument("--log-file", type=Path, default=LOG_FILE, help="Path to JSONL worklog file.")
    sub = parser.add_subparsers(dest="command", required=True)

    log_parser = sub.add_parser("log", help="Record a real task you completed, then commit it.")
    log_parser.add_argument("--description", required=True, help="What you actually completed.")
    log_parser.add_argument("--category", choices=list(VALID_CATEGORIES), default="coding")
    log_parser.add_argument("--tags", help="Comma-separated tags (e.g. cli,tests).")
    log_parser.add_argument("--duration", help="Time spent (e.g. 30m, 1h15m).")
    log_parser.add_argument("--dry-run", action="store_true", help="Validate without writing or committing.")
    log_parser.add_argument("--push", action="store_true", help="Push the new commit to origin.")

    watch_parser = sub.add_parser("watch", help="Commit actual repository file changes.")
    watch_parser.add_argument("--interval", type=int, default=10)
    watch_parser.add_argument("--dry-run", action="store_true", help="Detect changes without committing.")
    watch_parser.add_argument("--push", action="store_true", help="Push each new commit to origin.")

    list_parser = sub.add_parser("list", help="List and filter recorded worklog entries.")
    list_parser.add_argument("--category", choices=list(VALID_CATEGORIES))
    list_parser.add_argument("--tag", help="Filter by tag.")
    list_parser.add_argument("--since", help="ISO date/time lower bound (YYYY-MM-DD).")
    list_parser.add_argument("--until", help="ISO date/time upper bound (YYYY-MM-DD).")
    list_parser.add_argument("--limit", type=int, help="Maximum number of most recent entries.")

    search_parser = sub.add_parser("search", help="Search worklog descriptions, categories, and tags.")
    search_parser.add_argument("pattern", help="Substring or regular expression pattern.")
    search_parser.add_argument("--regex", action="store_true", help="Interpret pattern as a regex.")
    search_parser.add_argument("--case-sensitive", action="store_true", help="Match case exactly.")

    sub.add_parser("stats", help="Show aggregated statistics and streaks.")

    summary_parser = sub.add_parser("summary", help="Render daily or weekly worklog digest.")
    summary_parser.add_argument("--period", choices=["daily", "weekly"], default="daily")

    export_parser = sub.add_parser("export", help="Export worklog entries to md, csv, or json.")
    export_parser.add_argument("--format", choices=list(SUPPORTED_EXPORT_FORMATS), default="md")
    export_parser.add_argument("--output", type=Path, required=True, help="Output file path.")

    sub.add_parser("verify", help="Verify JSONL schema integrity of the worklog.")
    sub.add_parser("doctor", help="Run repository and worklog health diagnostics.")

    serve_parser = sub.add_parser("serve", help="Start live HTTP status and analytics dashboard.")
    serve_parser.add_argument("--host", default="0.0.0.0", help="Bind address (default: 0.0.0.0).")
    serve_parser.add_argument("--port", type=int, default=8000, help="TCP port (default: 8000).")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "log":
            if not args.dry_run:
                ensure_repo()
            record_work(
                args.description,
                args.category,
                args.push,
                tags=parse_tag_string(args.tags),
                duration_minutes=parse_duration(args.duration),
                dry_run=args.dry_run,
                log_file=args.log_file,
            )
            return 0
        if args.command == "watch":
            ensure_repo()
            watch(args.interval, args.push, dry_run=args.dry_run)
            return 0
        if args.command == "list":
            entries = filter_entries(
                read_entries(args.log_file),
                category=args.category,
                tag=args.tag,
                since=args.since,
                until=args.until,
                limit=args.limit,
            )
            print(format_table(entries))
            return 0
        if args.command == "search":
            matches = search_entries(
                read_entries(args.log_file),
                args.pattern,
                regex=args.regex,
                case_sensitive=args.case_sensitive,
            )
            print(format_table(matches))
            return 0
        if args.command == "stats":
            print(format_stats(compute_stats(read_entries(args.log_file))))
            return 0
        if args.command == "summary":
            print(build_summary(read_entries(args.log_file), period=args.period))
            return 0
        if args.command == "export":
            out = export_entries(read_entries(args.log_file), args.output, args.format)
            print(f"Exported worklog to {out}")
            return 0
        if args.command == "verify":
            report = verify_worklog(args.log_file)
            if report.ok:
                print(f"OK: {report.valid_count} valid record(s) verified.")
                return 0
            for err in report.errors:
                print(err, file=sys.stderr)
            return 1
        if args.command == "doctor":
            results = run_doctor(log_file=args.log_file)
            for item in results:
                badge = "PASS" if item.passed else "FAIL"
                print(f"[{badge}] {item.name}: {item.detail}")
            return 0 if all(r.passed for r in results) else 1
        if args.command == "serve":
            run_server(host=args.host, port=args.port, log_file=args.log_file)
            return 0
        return 0
    except (RuntimeError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
