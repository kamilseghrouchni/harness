---
name: run-harness
description: Use to execute the harness loop on a project that already has a .harness/ folder. Triggers on "/run-harness", "run the harness", "kick off the harness on [X]", "resume the harness". Reads .harness/config.json, runs planner once then iterates generator ↔ evaluator until success or budget cap, with continuous JSONL logging and pivot-on-stuck.
---

# run-harness

The one-line entry point. Reads `.harness/config.json` and starts the runner.

## When to invoke

- User says "run the harness" or "/run-harness".
- User says "resume" — pick up from the last entry in `state/progress.jsonl`.
- User says "re-run iteration N" — re-execute a single iteration from a known starting state.

## Procedure

1. **Verify the harness exists.** If no `.harness/config.json`, suggest `/instantiate-harness`.
2. **Verify calibration is non-empty.** If `.harness/calibration/` has no examples, warn loudly and ask before proceeding. Evaluator quality without calibration is poor (principle P6).
3. **Invoke the runner.** Shell out to `runtime/runner.py` with the project root as argument:
   ```
   python <plugin-root>/runtime/runner.py --project . [--resume] [--iteration N] [--dry]
   ```
4. **Stream progress.** The runner writes to `state/progress.jsonl` continuously. Tail it and surface meaningful events to the user (iteration starts, verdicts, pivots, halts).
5. **At completion**, surface the final artifact path and the summary line from the runner.

## Modes

- **Fresh:** `/run-harness` — runs planner, then iterates from scratch.
- **Resume:** `/run-harness --resume` — picks up after last successful event in `progress.jsonl`.
- **Re-iteration:** `/run-harness --iteration N` — re-runs only iteration N, useful for debugging a specific failure.
- **Dry:** `/run-harness --dry` — validates config and schemas without spending tokens. Used by `instantiate-harness` for the sanity check.

## What good looks like

- Every meaningful event lands in `state/progress.jsonl` within seconds of happening.
- A pivot, if triggered, archives the failing attempt under `state/archive/iter-N/` and starts fresh.
- Final summary line in `progress.jsonl` reports: total iterations, total cost (if available), pivot count, exit reason.

## Anti-patterns

- Surfacing every internal tool call to the user. Surface meaningful events only — start, verdict, pivot, halt.
- Letting the runner exceed the budget cap silently. The `on_budget_exceeded` hook must halt cleanly and write a summary.
- Approving a passing verdict without spot-checking on first run of a new harness. Tell the user: "first run — please spot-check at least one criterion against the artifact by hand."
