"""SDK hook fired when a handoff fails schema validation.

Records the violation in progress.jsonl and signals the writer agent
to re-emit. Prevents silent garbage from cascading downstream.
"""

from __future__ import annotations

from pathlib import Path

from log import log


def on_handoff_invalid(state_dir: Path, iteration: int, role: str, message: str) -> dict:
    log(state_dir, "halt_fail", iter=iteration, reason=f"handoff_schema:{role}:{message}")
    return {
        "instruction": (
            f"Your last handoff failed schema validation: {message}. "
            "Re-emit with the corrected shape. See runtime/schemas/handoff.schema.json."
        ),
        "retry": True,
    }
