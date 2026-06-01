#!/usr/bin/env python3
"""Decide what the orchestrator should do next after iteration N.

Reads:
- .harness/config.json — for thresholds and budget
- .harness/state/verdicts/verdict-{N:03d}.json — for this iteration's result
- .harness/state/verdicts/*.json — for streak detection

Prints one of:
    PASS                          — verdict.iteration_pass is true, halt success
    ITERATE                       — failure, continue to N+1
    PIVOT <criterion_id>          — same criterion failed N_threshold times running
    PLATEAU                       — weighted scores haven't moved in plateau_threshold iterations
    BUDGET                        — max_iterations reached

Exit code 0 on success, 1 on missing state.

Usage:
    python check_pivot.py --project <path> --iteration N
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--project", required=True, type=Path)
    p.add_argument("--iteration", required=True, type=int)
    args = p.parse_args()

    project = args.project.resolve()
    config_path = project / ".harness" / "config.json"
    state_dir = project / ".harness" / "state"
    verdicts_dir = state_dir / "verdicts"
    current_verdict_path = verdicts_dir / f"verdict-{args.iteration:03d}.json"

    if not config_path.exists():
        print(f"MISSING: {config_path}")
        sys.exit(1)
    if not current_verdict_path.exists():
        print(f"MISSING: {current_verdict_path}")
        sys.exit(1)

    config = load_json(config_path)
    verdict = load_json(current_verdict_path)

    if verdict.get("iteration_pass"):
        print("PASS")
        return

    if args.iteration >= config["budget"]["max_iterations"]:
        print("BUDGET")
        return

    pivot_threshold = config["pivot"]["consecutive_failure_threshold"]
    plateau_threshold = config["pivot"]["plateau_threshold"]

    all_verdicts = []
    for vp in sorted(verdicts_dir.glob("verdict-*.json")):
        all_verdicts.append(load_json(vp))

    failure_streaks: dict[str, int] = {}
    for v in all_verdicts:
        failed_now = {
            cv["criterion_id"]
            for cv in v.get("criteria_verdicts", [])
            if not cv.get("pass")
        }
        for cid in list(failure_streaks):
            if cid in failed_now:
                failure_streaks[cid] += 1
            else:
                failure_streaks[cid] = 0
        for cid in failed_now:
            failure_streaks.setdefault(cid, 1)

    for cid, n in failure_streaks.items():
        if n >= pivot_threshold:
            print(f"PIVOT {cid}")
            return

    if len(all_verdicts) >= plateau_threshold:
        scores = [
            v.get("weighted_score")
            for v in all_verdicts[-plateau_threshold:]
            if v.get("weighted_score") is not None
        ]
        if len(scores) == plateau_threshold and max(scores) - min(scores) < 0.05:
            print("PLATEAU")
            return

    print("ITERATE")


if __name__ == "__main__":
    main()
