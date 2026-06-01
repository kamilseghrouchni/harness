# Example — outreach-batch

A worked instantiation of the harness for a cold-outreach use case: generate a batch of personalised partnering emails to a list of biotech companies, ensure every claim is literally true, and avoid template-smell across the batch.

## What this example shows

- A complete `.harness/` for a non-coding domain
- The planner stays high-level: "produce N emails, one per prospect, each with one verified hook"
- Generator and evaluator negotiate a contract per batch (chunk = batch of N prospects)
- The evaluator's verification action is **not** code execution — it's URL/DOI/NCT validation, cross-message similarity diff, and a forbidden-hedge grep
- Rubric weights tilted toward the model's weak zones: voice consistency and claim integrity

## How to use as a starting point

```bash
cp -r examples/outreach-batch/.harness /path/to/your/project/
cd /path/to/your/project
# Edit .harness/config.json — at minimum, replace user_prompt and the prospect list reference
# Drop your own calibration examples into .harness/calibration/
python <plugin-root>/runtime/runner.py --project . --dry
python <plugin-root>/runtime/runner.py --project .
```

## Files of interest

- [`.harness/config.json`](.harness/config.json) — model assignment, budget, pivot policy
- [`.harness/planner.md`](.harness/planner.md) — high-level spec instructions
- [`.harness/generator.md`](.harness/generator.md) — builder role, contract proposal flow
- [`.harness/evaluator.md`](.harness/evaluator.md) — skeptical voice, forbidden hedges, calibration anchoring
- [`.harness/rubric.json`](.harness/rubric.json) — four weighted criteria, two hard-thresholded
