"""Worklog analytics and streak statistics for RH Activity Tracker."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta

from src.models import WorkEntry


@dataclass(frozen=True)
class WorklogStats:
    """Aggregated summary statistics across a collection of WorkEntry records."""

    total_entries: int
    active_days: int
    longest_streak_days: int
    current_streak_days: int
    total_duration_minutes: int
    by_category: dict[str, int]
    by_tag: dict[str, int]


def _compute_streaks(days: list[date], reference_day: date | None = None) -> tuple[int, int]:
    """Compute (longest_streak, current_streak) from sorted unique dates."""
    if not days:
        return 0, 0
    longest = 1
    run = 1
    for prev, curr in zip(days, days[1:]):
        if curr - prev == timedelta(days=1):
            run += 1
            longest = max(longest, run)
        else:
            run = 1

    anchor = reference_day or days[-1]
    if anchor - days[-1] > timedelta(days=1):
        current = 0
    else:
        current = 1
        for idx in range(len(days) - 1, 0, -1):
            if days[idx] - days[idx - 1] == timedelta(days=1):
                current += 1
            else:
                break
    return longest, current


def compute_stats(entries: list[WorkEntry], *, today: date | None = None) -> WorklogStats:
    """Calculate category counts, active days, streaks, and total duration."""
    cat_counter: Counter[str] = Counter()
    tag_counter: Counter[str] = Counter()
    unique_days: set[date] = set()
    total_minutes = 0

    for entry in entries:
        cat_counter[entry.category] += 1
        for tag in entry.tags:
            tag_counter[tag] += 1
        unique_days.add(entry.parsed_timestamp().date())
        if entry.duration_minutes is not None:
            total_minutes += entry.duration_minutes

    sorted_days = sorted(unique_days)
    longest_streak, current_streak = _compute_streaks(sorted_days, reference_day=today)

    return WorklogStats(
        total_entries=len(entries),
        active_days=len(sorted_days),
        longest_streak_days=longest_streak,
        current_streak_days=current_streak,
        total_duration_minutes=total_minutes,
        by_category=dict(sorted(cat_counter.items())),
        by_tag=dict(sorted(tag_counter.items())),
    )
