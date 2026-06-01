# Case study — outreach-batch

A worked instantiation of the harness for a non-coding domain: drafting personalised partnering emails to a list of biotech companies.

## Why this is a good first case study

It exercises every primitive in a domain that has nothing to do with code:

- **Planner stays high-level.** "N emails, one per prospect, each citing one real hook." No implementation detail; the generator picks the structure.
- **Generator and evaluator negotiate a real contract.** For each batch the contract specifies which prospects, which hooks are eligible, what counts as "personalised" vs "slot-filled".
- **Verification is not code execution.** It's URL/DOI/NCT validation, cross-message similarity diff, and forbidden-hedge grep. Same loop, different verification tool.
- **Hard-threshold criteria.** Claim integrity (`c1`) and cross-message originality (`c3`) are hard-thresholded — a single false claim fails the whole iteration regardless of weighted score.
- **Pivot has teeth.** When voice consistency fails three iterations running, the harness archives the attempt and restarts the generator from a different angle (e.g., shorter emails with a different opener cadence).

## What the rubric weights tell you

Looking at `.harness/rubric.json`:

| Criterion | Weight | Hard threshold |
|---|---|---|
| Claim integrity | 0.30 | yes |
| Voice consistency | 0.25 | no |
| Cross-message originality | 0.25 | yes |
| Binary CTA | 0.20 | no |

Two of four criteria are hard-thresholded. That tells you what matters: a single false claim or a single template-smelled pair sinks the batch. Voice and CTA are quality dimensions, but the hard floor is "nothing is fabricated and nothing is copy-paste".

## What "good" looks like at the end of a run

- `out/` contains N email files, each with a per-email rationale block at the top.
- `out/index.md` lists every email and the hook it cites.
- `.harness/state/verdicts/verdict-{final}.json` shows `iteration_pass: true` with per-criterion citations.
- `.harness/state/progress.jsonl` shows the full history: contracts, verdicts, any pivots.

## What to copy when adapting this to a different outreach use case

1. The rubric structure — two hard-thresholded "integrity" criteria, two soft quality criteria.
2. The forbidden-hedge list — extend with phrases specific to your domain's failure modes.
3. The calibration shape — one excellent, one slop, one broken.
4. The pivot threshold (3 is sane).

## What NOT to copy

- The specific deliverable shape. Yours might be one big doc, not N files.
- The specific verification actions. Yours might be a CRM cross-reference, not URL resolution.
- The model assignment. Re-pick per your budget.
