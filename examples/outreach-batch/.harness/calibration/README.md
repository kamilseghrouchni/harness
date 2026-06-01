# Calibration examples

Drop 3–5 worked examples here. Each is a short Markdown file with two parts:

1. **The artifact** — a real email (real or representative).
2. **The worked verdict** — per-criterion pass/fail with rationale.
3. **The label** — `excellent`, `slop`, or `broken`.

The evaluator's prompt references these files by name. On every verdict, the evaluator must anchor against at least one.

## Naming convention

- `excellent-01.md`, `excellent-02.md` — what passing looks like.
- `slop-01.md`, `slop-02.md` — what AI-generated outreach looks like when nothing tells the model not to.
- `broken-01.md` — what failure looks like (false claim, contradicted self, no real citation).

## Why this matters

Without calibration the evaluator's taste drifts run to run. Three rough examples beat zero.
