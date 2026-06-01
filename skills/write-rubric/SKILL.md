---
name: write-rubric
description: Use when authoring or revising .harness/rubric.json — the weighted criteria that define "good" for a project. Triggers on "/write-rubric", "draft the rubric", "fix the rubric", "the criteria aren't catching X". The rubric is the spine of the harness; the evaluator grades against it and the contract negotiation references it.
---

# write-rubric

The rubric is the most important file in `.harness/`. The planner frames success against it. The generator builds toward it. The evaluator grades against it. Three to five weighted criteria, each tight enough that two humans would score the same artifact similarly.

## When to invoke

- During `instantiate-harness` (the wizard collects criteria; this skill formalises them).
- During `tune-harness`, when traces show the evaluator missing failure modes the rubric didn't capture.

## Checklist

- [ ] **3 to 5 criteria. No more.** More than 5 produces noise; the evaluator can't anchor.
- [ ] **Weights sum to 1.0.** Validate. Reject otherwise.
- [ ] **Weighting biased toward the model's weak zone.** If the model is strong on basics and weak on taste, weight taste-criteria higher. The lift is largest where the model defaults are worst.
- [ ] **One-sentence pass/fail definition.** No multi-paragraph criteria — they become un-gradable.
- [ ] **Each criterion has a verification action.** If you can't say *how* the evaluator would test it, the criterion is too vague.
- [ ] **Hard-threshold criteria marked.** Some criteria (factual accuracy, claim integrity) should fail the whole iteration regardless of weighted score. Mark them.
- [ ] **No overlapping criteria.** If two criteria measure similar things, merge them and re-weight.

## Schema

```json
{
  "criteria": [
    {
      "id": "c1",
      "title": "factual accuracy",
      "definition": "Every cited fact (DOI, NCT, program name, person name) resolves to a real source.",
      "weight": 0.30,
      "verification_action": "Run hook-validator on every cited URL and ID.",
      "hard_threshold": true
    },
    {
      "id": "c2",
      "title": "voice consistency",
      "definition": "Every message reads in the sender's voice as captured in calibration/04.",
      "weight": 0.25,
      "verification_action": "Read each message aloud (LLM), compare tone vector to calibration/04.",
      "hard_threshold": false
    }
  ]
}
```

## Tuning heuristics

When traces show the evaluator missing a class of failure:

1. **Re-read the failed artifacts.** Find the common pattern.
2. **Decide: new criterion or sharpened existing one?** New only if the failure is orthogonal to all current criteria.
3. **If sharpening:** rewrite the definition with more specific language. Often "consistent" → "consistent with calibration/N".
4. **Re-weight.** Adding a criterion forces other weights down. Pick which to reduce by reading which criteria the model already nails.
5. **Add a calibration example** that demonstrates the new failure mode. The criterion without a calibration anchor will drift.

## Anti-patterns

- **More than 5 criteria.** Push back hard. The evaluator's signal-to-noise drops.
- **Weights summing to 0.95 or 1.05.** Just normalise — don't ship a broken sum.
- **Criteria without verification actions.** Untestable criteria are decorative.
- **"Quality" as a criterion.** Too abstract. Decompose into 2–3 specific dimensions.
- **No hard-threshold criteria.** Means a deeply flawed artifact can pass with a high weighted score. Always have at least one hard threshold.
