# harness plugin — auto-loaded principles

This plugin gives a project a planner / generator / evaluator loop. The full architecture lives in `docs/principles.html`. Below is the compact digest, auto-loaded every session.

## When a user asks to set up a harness

Invoke the `instantiate-harness` skill. It walks the AskUserQuestion wizard.

## When a harness already exists in the current project

Read `.harness/config.json` first. Treat it as ground truth for which role runs when, which model, and which budget.

## When the user asks to run the harness

Invoke the `run-harness` skill. You are the orchestrator — each role is a fresh subagent via the Task tool, never role-played inline. State is the file system; logs append to `.harness/state/progress.jsonl`. Pivot decisions come from `runtime/cli/check_pivot.py`, not vibes.

## Hard rules

1. **Never let a single agent both produce and grade.** Self-evaluation is the default failure mode.
2. **Planner output stays high-level.** If you find yourself writing more than ~20 line-items in the plan, stop and re-read principle P3.
3. **No work proceeds without an agreed contract.** Generator and evaluator must both have left a fingerprint on `state/contracts/iter-N.json` before any artifact is produced.
4. **Verification is through use, not description.** The evaluator must operate the artifact — open the page, run the script, walk the citations, dry-run the email.
5. **File system is the state. JSON for state, Markdown for prompts.** Inter-agent messages always go through disk.
6. **Read traces when tuning.** There is no shortcut. The `tune-harness` skill is fundamentally a discipline, not magic.

## On every model release

Run the `re-assess-harness` skill against every project that has a `.harness/`. Strip first, add later. Each scaffolding component must justify its continued presence.

## Anti-patterns

- Writing the evaluator's prompt as "grade this fairly" — too vague, will drift sycophantic.
- Letting the planner enumerate detailed technical decisions upfront — errors cascade.
- Skipping calibration examples — the evaluator's taste will drift across runs.
- Using markdown for inter-agent state — models overwrite it.
- Patching forever instead of pivoting when stuck on the same criterion.
