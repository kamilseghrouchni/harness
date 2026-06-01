# runtime

Utility scripts the `run-harness` skill calls via Bash, plus an optional headless Python orchestrator for non-interactive use.

## Two ways to run the harness

**Primary path — inside Claude Code.** The `run-harness` skill is the orchestrator. It dispatches each role (planner, generator, evaluator) as a fresh subagent via the Task tool and calls the scripts under `cli/` to validate JSON, append to `progress.jsonl`, decide pivots, and archive stuck attempts. Each subagent gets its own context window — that's where the adversarial pressure (principle P2) comes from.

**Headless path — `runner.py`.** A standalone Python orchestrator for automation (cron, CI, scheduled runs). It does not embed a Claude API client; it calls a pluggable adapter — a function that takes `(role, prompt_path, context)` and returns a JSON-shaped payload. Set `HARNESS_ROLE_ADAPTER=module.path:func_name` in the environment to wire your adapter.

Default adapter is a stub useful for `--dry` validation only. The headless path is v0.2+ — the primary path is Claude Code.

## Layout

| File | Purpose |
|---|---|
| `cli/validate.py` | Validate a JSON file against config / plan / contract / verdict / handoff / rubric schemas |
| `cli/log_event.py` | Append a structured event line to `.harness/state/progress.jsonl` |
| `cli/check_pivot.py` | Read recent verdicts and emit PASS / ITERATE / PIVOT / PLATEAU / BUDGET |
| `cli/archive.py` | Move a stuck iteration's state into `.harness/state/archive/iter-NNN/` |
| `runner.py` | Optional headless orchestrator (subprocess role invocations via adapter) |
| `handoff.py` | Library used by `runner.py` for schema-validated I/O |
| `log.py` | Library used by `runner.py` for JSONL writes |
| `pivot.py` | Library used by `runner.py` for pivot / plateau logic |
| `hooks/` | SDK-style hooks subscribers can register against (used by `runner.py`) |
| `schemas/` | JSON Schemas for every typed artifact (shared by both paths) |

## Dependencies

Optional but recommended: `jsonschema` for handoff validation. Without it, schema checks are silently skipped (runner still works, but malformed handoffs slip through).

```bash
pip install jsonschema
```

## Invocation

**Inside Claude Code (primary):**

```text
/run-harness
```

The skill at `skills/run-harness/SKILL.md` is the orchestrator. It calls the `cli/` scripts.

**Headless (automation):**

```bash
python runner.py --project /path/to/project [--resume] [--iteration N] [--dry]
```

- No args: planner runs once, then iteration loop until pass / budget / pivot cap.
- `--resume`: picks up after the last `iteration_start` event in `progress.jsonl`.
- `--iteration N`: re-runs a specific iteration only.
- `--dry`: validates config and rubric without invoking any role.

**CLI utilities (called from the Claude Code skill):**

```bash
python cli/validate.py rubric .harness/rubric.json
python cli/log_event.py --project . --event verdict --field iter=3 --field pass=false
python cli/check_pivot.py --project . --iteration 3
python cli/archive.py --project . --iteration 3
```
