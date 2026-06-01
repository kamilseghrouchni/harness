"""Typed handoff read/write with schema validation.

Every inter-agent message in the harness goes through this module. Malformed
handoffs are rejected here — that stops the failure mode where an agent
silently produces unusable output downstream.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from jsonschema import validate, ValidationError
except ImportError:
    validate = None
    ValidationError = Exception


SCHEMAS_DIR = Path(__file__).parent / "schemas"


def _load_schema(name: str) -> dict[str, Any]:
    with (SCHEMAS_DIR / f"{name}.schema.json").open("r", encoding="utf-8") as f:
        return json.load(f)


def _validate(payload: dict[str, Any], schema_name: str) -> None:
    if validate is None:
        return
    schema = _load_schema(schema_name)
    try:
        validate(instance=payload, schema=schema)
    except ValidationError as e:
        raise HandoffSchemaError(f"{schema_name} schema violation: {e.message}") from e


class HandoffSchemaError(Exception):
    pass


def write_handoff(
    state_dir: Path,
    iteration: int,
    from_role: str,
    to_role: str,
    kind: str,
    payload: dict[str, Any],
    refs: list[str] | None = None,
) -> Path:
    handoff = {
        "from": from_role,
        "to": to_role,
        "iteration": iteration,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "kind": kind,
        "payload": payload,
        "refs": refs or [],
    }
    _validate(handoff, "handoff")
    out_dir = state_dir / "handoffs"
    out_dir.mkdir(parents=True, exist_ok=True)
    seq = len(list(out_dir.glob("handoff-*.json")))
    path = out_dir / f"handoff-{seq:03d}.json"
    with path.open("w", encoding="utf-8") as f:
        json.dump(handoff, f, indent=2, ensure_ascii=False)
    return path


def read_handoff(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    _validate(data, "handoff")
    return data


def write_contract(state_dir: Path, iteration: int, contract: dict[str, Any]) -> Path:
    contract = dict(contract)
    contract.setdefault("iteration", iteration)
    _validate(contract, "contract")
    out_dir = state_dir / "contracts"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"iter-{iteration:03d}.json"
    with path.open("w", encoding="utf-8") as f:
        json.dump(contract, f, indent=2, ensure_ascii=False)
    return path


def read_contract(state_dir: Path, iteration: int) -> dict[str, Any]:
    path = state_dir / "contracts" / f"iter-{iteration:03d}.json"
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    _validate(data, "contract")
    return data


def write_verdict(state_dir: Path, iteration: int, verdict: dict[str, Any]) -> Path:
    verdict = dict(verdict)
    verdict.setdefault("iteration", iteration)
    _validate(verdict, "verdict")
    out_dir = state_dir / "verdicts"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"verdict-{iteration:03d}.json"
    with path.open("w", encoding="utf-8") as f:
        json.dump(verdict, f, indent=2, ensure_ascii=False)
    return path


def write_plan(state_dir: Path, plan: dict[str, Any]) -> Path:
    _validate(plan, "plan")
    state_dir.mkdir(parents=True, exist_ok=True)
    path = state_dir / "plan.json"
    with path.open("w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)
    return path
