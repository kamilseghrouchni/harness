#!/usr/bin/env python3
"""Validate a JSON file against one of the harness schemas.

Usage:
    python validate.py <kind> <path>

Where <kind> is one of: config, plan, contract, verdict, handoff, rubric.
Exit code 0 on success, 1 on schema error, 2 on usage error.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

SCHEMAS_DIR = Path(__file__).resolve().parent.parent / "schemas"

CONFIG_REQUIRED = {"harness_version", "project_name", "domain", "user_prompt", "models", "paths"}
RUBRIC_REQUIRED = {"criteria"}


def fail(msg: str, code: int = 1) -> None:
    print(f"VALIDATE_FAIL: {msg}")
    sys.exit(code)


def validate_with_jsonschema(payload: dict, schema_name: str) -> None:
    try:
        from jsonschema import validate, ValidationError
    except ImportError:
        print("VALIDATE_SKIP: jsonschema not installed; structural check only")
        return
    schema_path = SCHEMAS_DIR / f"{schema_name}.schema.json"
    if not schema_path.exists():
        fail(f"no schema at {schema_path}")
    with schema_path.open("r", encoding="utf-8") as f:
        schema = json.load(f)
    try:
        validate(instance=payload, schema=schema)
    except ValidationError as e:
        fail(f"{schema_name}: {e.message} at {list(e.absolute_path)}")


def main() -> None:
    if len(sys.argv) != 3:
        fail("usage: validate.py <kind> <path>", code=2)
    kind, path = sys.argv[1], Path(sys.argv[2])
    if not path.exists():
        fail(f"no file at {path}")
    with path.open("r", encoding="utf-8") as f:
        try:
            payload = json.load(f)
        except json.JSONDecodeError as e:
            fail(f"json decode: {e}")

    if kind == "config":
        missing = CONFIG_REQUIRED - set(payload.keys())
        if missing:
            fail(f"config missing keys: {sorted(missing)}")
    elif kind == "rubric":
        missing = RUBRIC_REQUIRED - set(payload.keys())
        if missing:
            fail(f"rubric missing keys: {sorted(missing)}")
        criteria = payload.get("criteria", [])
        if not 1 <= len(criteria) <= 5:
            fail(f"rubric must have 1–5 criteria, got {len(criteria)}")
        total = sum(c.get("weight", 0) for c in criteria)
        if abs(total - 1.0) > 0.01:
            fail(f"rubric weights sum to {total:.3f}, must be 1.0")
    elif kind in ("plan", "contract", "verdict", "handoff"):
        validate_with_jsonschema(payload, kind)
    else:
        fail(f"unknown kind: {kind}", code=2)

    print(f"VALIDATE_OK: {kind} at {path}")


if __name__ == "__main__":
    main()
