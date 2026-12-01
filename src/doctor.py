"""Repository and worklog health diagnostics for RH Activity Tracker."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.constants import DEFAULT_LOG_FILE, ROOT
from src.git_utils import current_branch, run_git
from src.storage import WorklogStorageError, read_entries


@dataclass(frozen=True)
class CheckResult:
    """Single diagnostic check outcome."""

    name: str
    passed: bool
    detail: str


def run_doctor(cwd: Path = ROOT, log_file: Path = DEFAULT_LOG_FILE) -> list[CheckResult]:
    """Run repository, Git identity, remote, and worklog integrity checks."""
    checks: list[CheckResult] = []

    inside = run_git("rev-parse", "--is-inside-work-tree", cwd=cwd, check=False)
    is_repo = inside.returncode == 0 and inside.stdout.strip() == "true"
    checks.append(
        CheckResult(
            name="git_repository",
            passed=is_repo,
            detail=f"Active branch: {current_branch(cwd)}" if is_repo else f"{cwd} is not a Git repository",
        )
    )

    user_name = run_git("config", "user.name", cwd=cwd, check=False).stdout.strip()
    user_email = run_git("config", "user.email", cwd=cwd, check=False).stdout.strip()
    has_identity = bool(user_name and user_email)
    checks.append(
        CheckResult(
            name="git_identity",
            passed=has_identity,
            detail=f"{user_name} <{user_email}>" if has_identity else "Git user.name or user.email is unset",
        )
    )

    remotes = run_git("remote", cwd=cwd, check=False).stdout.strip().splitlines()
    checks.append(
        CheckResult(
            name="git_remote",
            passed=bool(remotes),
            detail=f"Configured remotes: {', '.join(remotes)}" if remotes else "No Git remotes configured",
        )
    )

    try:
        entries = read_entries(log_file, strict=True)
        checks.append(
            CheckResult(
                name="worklog_integrity",
                passed=True,
                detail=f"Verified {len(entries)} valid JSONL record(s) in {log_file.name}",
            )
        )
    except WorklogStorageError as exc:
        checks.append(CheckResult(name="worklog_integrity", passed=False, detail=str(exc)))

    return checks
