---
name: write-planner-prompt
description: Use when authoring or revising the planner.md system prompt for a harness, either during instantiation or when tuning. Triggers on "/write-planner-prompt", "draft the planner prompt", "rewrite the planner", "tune the planner". Enforces principle P3 — planner output stays high-level, no granular task lists.
---

# write-planner-prompt

The planner's job is to take a short user prompt and emit a high-level spec the generator and evaluator can build against. The planner does **not** decide the path.

## When to invoke

- During `instantiate-harness`, to fill `templates/planner.template.md` with project context.
- During `tune-harness`, when traces show the planner is over-specifying or under-specifying.

## Checklist

Run this as a TodoWrite checklist while drafting. Every box must be checked before saving:

- [ ] **The output shape is a spec, not a task list.** ≤ 8 top-level deliverables. If you find yourself enumerating 50 steps, stop.
- [ ] **Constraints are framed as outer lines.** "Must produce N items" or "must cite real sources" — not "step 3 is to draft, step 4 is to edit".
- [ ] **Success criteria are observable by the evaluator.** Anything the planner says must be true should be something the evaluator can confirm by operating the artifact.
- [ ] **Scope explicitly mentions what is out.** This is what prevents scope creep.
- [ ] **AI-feature opportunities surfaced** (if applicable). The planner should suggest where intelligence in the artifact would help, not specify the implementation.
- [ ] **No technical implementation details.** Stack choices, library picks, file structures all belong downstream.

## Template

The base template lives at `templates/planner.template.md`. Slots the wizard fills:

- `{{DOMAIN}}` — code · research · outreach · data · etc.
- `{{USER_PROMPT}}` — the one-to-three sentence prompt from Q2.
- `{{DELIVERABLE_HINT}}` — domain-specific shape hint (e.g., "a set of emails", "a synthesis with sources", "a filtered list with provenance").
- `{{OUT_OF_SCOPE}}` — what is explicitly excluded.
- `{{CRITERIA_NAMES}}` — names of the rubric criteria so the planner can frame success in those terms.

## Anti-patterns

- **Planner writes the contract.** No. The contract is negotiated by generator and evaluator. The planner only sets outer lines.
- **Planner enumerates a task list.** No. That cascades errors across the whole run.
- **Planner picks the stack / tools / structure.** No. Implementation is the generator's job.
- **Planner output is one paragraph.** Usually too short — the spec should have explicit deliverables, scope-out, and success shape.
- **Planner re-runs every iteration.** The plan is frozen after iteration 0. Re-running the planner re-introduces drift.
