"""Pivot triggers.

The runtime asks `should_pivot()` after each verdict. If yes, the current
attempt is archived and the next iteration starts from a fresh generator
session with explicit "take a different approach" instruction.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any


def update_failure_counts(
    counts: dict[str, int], verdict: dict[str, Any]
) -> dict[str, int]:
    failed_now = {
        cv["criterion_id"]
        for cv in verdict.get("criteria_verdicts", [])
        if not cv.get("pass")
    }
    for cid in list(counts.keys()):
        if cid in failed_now:
            counts[cid] += 1
        else:
            counts[cid] = 0
    for cid in failed_now:
        counts.setdefault(cid, 1)
    return counts


def should_pivot(counts: dict[str, int], threshold: int) -> tuple[bool, str | None]:
    for cid, n in counts.items():
        if n >= threshold:
            return True, cid
    return False, None


def detect_plateau(verdicts: list[dict[str, Any]], window: int) -> bool:
    if len(verdicts) < window:
        return False
    recent = verdicts[-window:]
    scores = [v.get("weighted_score") for v in recent if v.get("weighted_score") is not None]
    if len(scores) < window:
        return False
    return max(scores) - min(scores) < 0.05


def archive_attempt(state_dir: Path, iteration: int) -> Path:
    archive_root = state_dir / "archive"
    archive_root.mkdir(parents=True, exist_ok=True)
    dest = archive_root / f"iter-{iteration:03d}"
    dest.mkdir(parents=True, exist_ok=True)
    for sub in ("handoffs", "contracts", "verdicts"):
        src = state_dir / sub
        if not src.exists():
            continue
        for f in src.glob(f"*{iteration:03d}*"):
            shutil.copy2(f, dest / f.name)
    return dest
