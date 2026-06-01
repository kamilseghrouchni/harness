# Failure modes catalogue

The patterns that keep showing up when a harness is misbehaving. Each pattern has a symptom, a root cause, and a first fix to try. When you see one of these in your traces, jump to the fix before generalising.

## Self-evaluation drift

**Symptom.** The evaluator approves work a human would obviously reject.
**Root cause.** Evaluator prompt is "balanced" or "fair" instead of skeptical. Or no calibration examples loaded. Or calibration loaded but not referenced per verdict.
**First fix.** Edit `evaluator.md`: switch tone to "looking for failure", add the forbidden-hedge list, require a calibration citation in every verdict.

## Generator self-approves

**Symptom.** Generator's `artifact_ready` handoff says "looks good, all criteria pass" — the evaluator then disagrees on most criteria.
**Root cause.** Generator's role was framed as "build and check" instead of "build, hand off for check".
**First fix.** Edit `generator.md`: explicit ban on self-grading verbs ("looks good", "should pass"), reframe self-check as "hint for evaluator only".

## Planner cascade

**Symptom.** Iteration N+5 is solving the wrong problem entirely. Going back to the trace, the planner specified the wrong shape upfront.
**Root cause.** Planner over-specified granular technical details; an error in step 3 propagated to step 8.
**First fix.** Edit `planner.md`: cap deliverables at 8, remove all implementation-detail language, push specifics down to contract negotiation.

## Vague criteria → vague critique

**Symptom.** Verdicts say "could be improved" or "feels off" with no specific citation. Generator shrugs and produces an iteration that's structurally identical.
**Root cause.** Rubric criteria are too high-level. "Be original" instead of "no two emails share > 40% of any paragraph".
**First fix.** Edit `rubric.json`: each criterion needs a specific, falsifiable definition + a concrete verification action. If you can't say *how* to test it, the criterion is decorative.

## Pivot never fires

**Symptom.** Same criterion fails for 6 iterations in a row, the generator just keeps patching.
**Root cause.** Either pivot threshold too high, or the criterion ID isn't tracked consistently across verdicts.
**First fix.** Check `config.json` for `pivot.consecutive_failure_threshold`. Default 3. Verify criterion IDs match between rubric and verdicts.

## Pivot fires too often

**Symptom.** Every other iteration triggers a pivot; nothing converges.
**Root cause.** Threshold too aggressive, OR the rubric is contradictory (two criteria can't both pass simultaneously).
**First fix.** Raise threshold to 4 or 5. Then re-read the rubric for orthogonality — if two criteria push in opposite directions, merge them or re-weight.

## Empty calibration folder

**Symptom.** First-run verdicts are erratic. Two consecutive iterations on near-identical artifacts get scored 0.4 apart.
**Root cause.** `.harness/calibration/` was never populated.
**First fix.** Add three examples: one excellent, one slop, one broken. Re-run. Verdict consistency should jump.

## Markdown handoff overwritten

**Symptom.** State files mysteriously truncated or rewritten between iterations. Resume picks up wrong state.
**Root cause.** Inter-agent state was put in Markdown instead of JSON. Models overwrite Markdown.
**First fix.** Migrate state to JSON. Markdown is for prompts only — the four `.md` files in `.harness/`.

## Evaluator skips verification action

**Symptom.** Verdicts pass, but a manual check finds broken citations or duplicate emails in the artifact.
**Root cause.** Evaluator graded from artifact description, not by running the verification action.
**First fix.** Edit `evaluator.md`: make the verification action invocation mandatory and require evidence in the verdict ("ran hook-validator at HH:MM:SS, output: ..."). Without evidence, the verdict is rejected.

## Plateau without pivot

**Symptom.** Weighted scores hover at 0.6 for 5 iterations. Pivot never fires because no single criterion crosses the consecutive-failure threshold.
**Root cause.** The plateau detector wasn't running or its window is too long.
**First fix.** Check `config.json` for `pivot.plateau_threshold`. Default 4. Lower if convergence is slow.

## Halt budget without a final summary

**Symptom.** Run ends with no clear pass/fail signal.
**Root cause.** `on_budget_exceeded` hook didn't write a halt event.
**First fix.** Verify `runtime/hooks/on_budget_exceeded.py` is being invoked. The runner's main loop should also write `halt_budget` on max-iter exit.
