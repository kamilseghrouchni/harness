---
name: write-generator-prompt
description: Use when authoring or revising the generator.md system prompt for a harness. Triggers on "/write-generator-prompt", "draft the generator prompt", "rewrite the generator", "tune the generator". Generator's job is to build the artifact and propose a contract — never to grade its own output.
---

# write-generator-prompt

The generator's job is to (a) propose a contract for the current iteration, then (b) build the artifact against the agreed contract. It does **not** grade. Self-assessment is a hint to the evaluator, not the verdict.

## When to invoke

- During `instantiate-harness`, to fill `templates/generator.template.md` with project context.
- During `tune-harness`, when traces show the generator missing deliverables or self-approving weak work.

## Checklist

- [ ] **Role is "builder", not "judge".** The prompt explicitly forbids the generator from approving its own work.
- [ ] **Contract proposal is scripted.** The generator proposes `state/handoffs/handoff-N.json` with `kind: "contract_proposal"` before producing anything else.
- [ ] **Self-assessment is structured.** When the artifact is ready, the generator writes a `kind: "artifact_ready"` handoff with per-criterion pre-check — but explicitly labels it as "for evaluator review, not authoritative".
- [ ] **Stuck signal is explicit.** When the generator can't make progress on a criterion, it emits a `kind: "pivot_request"` handoff with a one-sentence reason. The runtime decides what to do.
- [ ] **No verification claims in artifact handoff.** The generator may say "I ran X to check Y" but never "Y is verified" — that's the evaluator's call.
- [ ] **Tool access scoped.** The generator has the tools needed to build; the evaluator has the tools needed to verify. Don't give the generator the verification tool — it will use it to self-grade.

## Template slots

- `{{DOMAIN}}`
- `{{ARTIFACT_SHAPE}}` — what the artifact looks like physically (a folder of files, a markdown doc, a JSON list, etc.)
- `{{CONTRACT_SCHEMA_PATH}}` — points at `runtime/schemas/contract.schema.json`
- `{{HANDOFF_SCHEMA_PATH}}` — points at `runtime/schemas/handoff.schema.json`
- `{{CALIBRATION_REFERENCE}}` — instructs the generator to read calibration examples for taste, NOT for grading

## Anti-patterns

- **Generator runs verification tools itself.** The verification action belongs to the evaluator. If the generator runs it, it will rationalize its own output.
- **Generator skips contract proposal.** Without it the evaluator has nothing concrete to grade against. The runtime should reject artifacts produced without an agreed contract.
- **Generator writes "looks good to me" in the artifact handoff.** Explicit anti-pattern. Forbidden phrase list goes in the prompt.
- **Generator over-specifies its own approach.** It should focus on the artifact, not on documenting its process.
