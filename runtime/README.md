# runtime

The orchestrator. `runner.py` is the entry point; it reads `.harness/config.json` in a project, drives the planner → contract → generator ↔ evaluator loop, and writes all state to disk.

## Role invocation

`runner.py` does not embed a Claude API client. It calls a pluggable adapter — a function that takes `(role, prompt_path, context)` and returns a JSON-shaped payload. Set `HARNESS_ROLE_ADAPTER=module.path:func_name` in the environment to wire your adapter.

Default adapter is a stub that returns a "please wire me" payload — useful for `--dry` validation but does nothing on a real run.

Example adapter signatures live in `examples/`.

## Layout

| File | Purpose |
|---|---|
| `runner.py` | Main control flow — planner, contract negotiation, iteration loop, pivot, budget |
| `handoff.py` | Schema-validated read/write for plan, contract, handoff, verdict |
| `log.py` | Append-only JSONL writer for `state/progress.jsonl` |
| `pivot.py` | Failure-count tracking, plateau detection, attempt archiving |
| `hooks/` | SDK hooks subscribers can register against |
| `schemas/` | JSON Schemas for every typed artifact |

## Dependencies

Optional but recommended: `jsonschema` for handoff validation. Without it, schema checks are silently skipped (runner still works, but malformed handoffs slip through).

```bash
pip install jsonschema
```

## Invocation

```bash
python runner.py --project /path/to/project [--resume] [--iteration N] [--dry]
```

- No args: planner runs once, then iteration loop until pass / budget / pivot cap.
- `--resume`: picks up after the last `iteration_start` event in `progress.jsonl`.
- `--iteration N`: re-runs a specific iteration only.
- `--dry`: validates config and rubric without invoking any role.
