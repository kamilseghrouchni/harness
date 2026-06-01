#!/usr/bin/env python3
"""Append a structured event to .harness/state/progress.jsonl.

Usage:
    python log_event.py --project <path> --event <name> [--field key=value ...]

Examples:
    python log_event.py --project . --event iteration_start --field iter=3
    python log_event.py --project . --event verdict --field iter=3 --field pass=false --field fails=c2,c4
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def parse_value(v: str):
    if v.lower() in ("true", "false"):
        return v.lower() == "true"
    try:
        if "." in v:
            return float(v)
        return int(v)
    except ValueError:
        pass
    if "," in v:
        return [x.strip() for x in v.split(",")]
    return v


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--project", required=True, type=Path)
    p.add_argument("--event", required=True)
    p.add_argument("--field", action="append", default=[])
    args = p.parse_args()

    state_dir = args.project / ".harness" / "state"
    state_dir.mkdir(parents=True, exist_ok=True)

    line = {"t": datetime.now(timezone.utc).isoformat(), "event": args.event}
    for f in args.field:
        if "=" not in f:
            continue
        k, _, v = f.partition("=")
        line[k] = parse_value(v)

    path = state_dir / "progress.jsonl"
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    print(f"LOGGED: {args.event}")


if __name__ == "__main__":
    main()
