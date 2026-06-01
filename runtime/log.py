"""Append-only JSONL logger for the harness.

Every meaningful event in a run lands here. The file is `state/progress.jsonl`
in the project's `.harness/`. Lines are independently valid JSON and never
rewritten — this is what lets a human resume a run, lets another agent pick
up after a crash, and powers the analytics that `tune-harness` and
`re-assess-harness` rely on.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def log(state_dir: Path, event: str, **fields: Any) -> dict[str, Any]:
    line = {"t": datetime.now(timezone.utc).isoformat(), "event": event, **fields}
    path = state_dir / "progress.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return line


def read_events(state_dir: Path) -> list[dict[str, Any]]:
    path = state_dir / "progress.jsonl"
    if not path.exists():
        return []
    out: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            out.append(json.loads(raw))
    return out


def last_event(state_dir: Path, event: str | None = None) -> dict[str, Any] | None:
    events = read_events(state_dir)
    if event is None:
        return events[-1] if events else None
    for e in reversed(events):
        if e.get("event") == event:
            return e
    return None
