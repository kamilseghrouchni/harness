#!/usr/bin/env python3
"""Archive a failed iteration under .harness/state/archive/iter-{N:03d}/.

Moves (copies) the iteration's contract, handoffs, and verdict into the
archive folder. The next iteration's generator subagent must see the
archive and take a different approach.

Usage:
    python archive.py --project <path> --iteration N
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--project", required=True, type=Path)
    p.add_argument("--iteration", required=True, type=int)
    args = p.parse_args()

    state_dir = args.project.resolve() / ".harness" / "state"
    archive_root = state_dir / "archive"
    dest = archive_root / f"iter-{args.iteration:03d}"
    dest.mkdir(parents=True, exist_ok=True)

    moved = 0
    for sub in ("contracts", "handoffs", "verdicts"):
        src = state_dir / sub
        if not src.exists():
            continue
        for f in src.glob(f"*{args.iteration:03d}*"):
            shutil.copy2(f, dest / f.name)
            moved += 1

    print(f"ARCHIVED: {moved} files → {dest}")


if __name__ == "__main__":
    main()
