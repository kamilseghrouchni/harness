"""SDK hook fired when any budget cap is hit.

Halts cleanly, writes a summary, surfaces to the user.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from log import log, read_events


def on_budget_exceeded(state_dir: Path, reason: str, config: dict[str, Any]) -> None:
    events = read_events(state_dir)
    verdicts = [e for e in events if e.get("event") == "verdict"]
    pivots = [e for e in events if e.get("event") == "pivot"]
    log(
        state_dir,
        "halt_budget",
        reason=reason,
        iterations=len(verdicts),
        pivots=len(pivots),
    )
