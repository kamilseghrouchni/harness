"""SDK hook fired when the runtime decides to pivot.

Archives the current attempt and prepares a fresh-context instruction
for the next generator session.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pivot import archive_attempt


def on_stuck_pivot(
    state_dir: Path,
    iteration: int,
    stuck_on: str | None,
) -> dict[str, Any]:
    archive_attempt(state_dir, iteration)
    return {
        "instruction": (
            f"Previous {iteration} iteration(s) failed on criterion '{stuck_on}'. "
            "Archive is in state/archive/. Take a different approach — do not patch "
            "what you had. Start fresh."
        ),
        "fresh_session": True,
    }
