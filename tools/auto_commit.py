#!/usr/bin/env python3
"""Commit real repository changes; never generates synthetic activity."""

from __future__ import annotations

import argparse
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args: str, cwd: Path = ROOT, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=check,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Watch this Git repository and commit actual file changes."
    )
    parser.add_argument("--interval", type=int, default=10, help="Seconds between checks (default: 10)")
    parser.add_argument("--once", action="store_true", help="Check once, then exit")
    parser.add_argument("--dry-run", action="store_true", help="Inspect changes without staging or committing")
    parser.add_argument("--cwd", type=Path, default=ROOT, help="Target Git repository directory")
    parser.add_argument("--message", default="chore: save project changes", help="Commit message")
    parser.add_argument("--push", action="store_true", help="Push each created commit to the configured remote")
    args = parser.parse_args(argv)

    if args.interval < 1:
        parser.error("--interval must be at least 1 second")

    repo_dir = args.cwd.resolve()
    check_repo = git("rev-parse", "--is-inside-work-tree", cwd=repo_dir, check=False)
    if check_repo.returncode != 0 or check_repo.stdout.strip() != "true":
        print("ERROR: This folder is not inside a Git repository.")
        return 1

    print(f"Watching {repo_dir} for real file changes. Press Ctrl+C to stop.")
    while True:
        status = git("status", "--porcelain", cwd=repo_dir).stdout.strip()
        if status:
            if args.dry_run:
                print("[dry-run] Detected real file changes; skipping commit.")
            else:
                git("add", "-A", cwd=repo_dir)
                result = git("diff", "--cached", "--quiet", cwd=repo_dir, check=False)
                if result.returncode == 1:
                    git("commit", "-m", args.message, cwd=repo_dir)
                    commit_hash = git("rev-parse", "--short", "HEAD", cwd=repo_dir).stdout.strip()
                    subject = git("log", "-1", "--pretty=%s", cwd=repo_dir).stdout.strip()
                    print(f"Committed {commit_hash}: {subject}")
                    if args.push:
                        git("push", cwd=repo_dir)
                        print("Pushed to the configured Git remote.")
                elif result.returncode not in (0,):
                    print("Could not inspect staged changes:", result.stderr.strip())
        else:
            print("No real changes detected; nothing to commit.")

        if args.once:
            return 0
        time.sleep(args.interval)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nStopped.")
