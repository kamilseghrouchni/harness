"""SDK hook fired after each evaluator verdict is written.

Decides what the runtime should do next: continue, pivot, or halt.
The runner's main loop already calls this logic inline; this file exists
so a Claude Code SDK consumer can subscribe to the same decision point.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pivot import detect_plateau, should_pivot, update_failure_counts


def on_iteration_complete(
    state_dir: Path,
    verdict: dict[str, Any],
    counts: dict[str, int],
    verdicts: list[dict[str, Any]],
    config: dict[str, Any],
) -> str:
    if verdict.get("iteration_pass"):
        return "halt_success"
    counts = update_failure_counts(counts, verdict)
    do_pivot, _ = should_pivot(counts, config["pivot"]["consecutive_failure_threshold"])
    if do_pivot:
        return "pivot"
    if detect_plateau(verdicts, config["pivot"]["plateau_threshold"]):
        return "pivot"
    return "iterate"
