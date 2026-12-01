"""Git helper utilities for RH Activity Tracker."""

from __future__ import annotations

import subprocess
from pathlib import Path

from src.constants import ROOT


def run_git(*args: str, cwd: Path = ROOT, check: bool = True) -> subprocess.CompletedProcess[str]:
    """Execute a git command in the given directory and return CompletedProcess."""
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or f"git {' '.join(args)} failed"
        raise RuntimeError(detail)
    return result


def ensure_repo(cwd: Path = ROOT) -> None:
    """Raise RuntimeError if cwd is not inside a Git work tree."""
    result = run_git("rev-parse", "--is-inside-work-tree", cwd=cwd, check=False)
    if result.returncode != 0 or result.stdout.strip() != "true":
        raise RuntimeError(f"{cwd} is not inside a Git repository.")


def has_staged_changes(cwd: Path = ROOT) -> bool:
    """Return True when the index has staged modifications ready to commit."""
    return run_git("diff", "--cached", "--quiet", cwd=cwd, check=False).returncode == 1


def current_branch(cwd: Path = ROOT) -> str:
    """Return the active branch name or 'HEAD' when detached."""
    result = run_git("rev-parse", "--abbrev-ref", "HEAD", cwd=cwd, check=False)
    return result.stdout.strip() if result.returncode == 0 else "unknown"


def head_short_sha(cwd: Path = ROOT) -> str | None:
    """Return the short commit SHA of HEAD, or None if the repo has no commits."""
    result = run_git("rev-parse", "--short", "HEAD", cwd=cwd, check=False)
    return result.stdout.strip() if result.returncode == 0 else None
