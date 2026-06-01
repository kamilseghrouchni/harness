# Wizard script

Pseudo-code for the AskUserQuestion sequence the `instantiate-harness` skill runs.

## Q1 — Domain

```
AskUserQuestion {
  question: "What domain does this harness serve?",
  header: "Domain",
  options: [
    {label: "Code", description: "Web app, library, CLI, infra"},
    {label: "Research brief", description: "Competitive intel, evidence review, literature scan"},
    {label: "Outreach batch", description: "Cold emails, partnering messages, follow-ups"},
    {label: "Data deliverable", description: "Filtered list, dashboard, classification, taxonomy"}
  ]
}
```

(If "Other" — branch to free-text capture and load no domain-specific defaults.)

## Q2 — User prompt

Free-text: "What prompt do you want to run through this harness? (one to three sentences)"

## Q3 — Verification action

Branches on Q1. Examples:

For Code:
```
options: [
  {label: "Drive the live app", description: "Playwright clicks through UI, asserts state"},
  {label: "Run unit tests + curl endpoints", description: "Schema + behaviour checks via shell"},
  {label: "Both", description: "Tests as gate, Playwright as smoke"}
]
```

For Outreach:
```
options: [
  {label: "Dry-run each message vs calibration", description: "Per-message rubric scoring"},
  {label: "Validate every cited URL/DOI/program", description: "Hook-validator runs against every claim"},
  {label: "Cross-message template-smell check", description: "Pairwise similarity diff across the batch"}
]
```

For Research:
```
options: [
  {label: "Walk every citation, fact-check", description: "Open each source, confirm the claim is supported"},
  {label: "Steelman each alternative argued against", description: "Adversarial review of the synthesis"},
  {label: "Both", description: "Cite-check as gate, steelman as quality bar"}
]
```

For Data deliverable:
```
options: [
  {label: "Re-run filter on output", description: "Confirm zero filter violations"},
  {label: "Cross-source schema completeness", description: "No row may have all critical fields empty"},
  {label: "Link quality check", description: "No URL lands on search results / disambiguation"}
]
```

(MultiSelect allowed for verification actions — most projects want more than one.)

## Q4 — Criteria

Free-text + structured: "Name 3–5 weighted criteria for 'good'. For each, give a one-sentence pass/fail definition and a weight (must sum to 1.0)."

Validate inline: reject if >5 criteria, weights don't sum to 1.0, or any definition is vague (no verb, no observable).

## Q5 — Model per role

```
AskUserQuestion {
  question: "Model assignment for each role?",
  options: [
    {label: "Opus everywhere", description: "Highest quality, highest cost"},
    {label: "Opus planner + Sonnet generator + Opus evaluator (recommended)", description: "Plan and judge with Opus, do work with Sonnet"},
    {label: "Sonnet everywhere", description: "Cheaper; for shorter runs"},
    {label: "Custom", description: "Pick per role manually"}
  ]
}
```

## Q6 — Session strategy

```
AskUserQuestion {
  question: "Session strategy across iterations?",
  options: [
    {label: "Continuous", description: "One long session with native compaction. Default for Opus 4.6+."},
    {label: "Reset", description: "Fresh context per iteration with file-based handoff. For models with context anxiety."}
  ]
}
```

## Q7 — Budget cap

Free-text: "Budget cap? (e.g., 'max 8 iterations', '4 hours', '$50'). Use any combination."

## Q8 — Pivot policy

```
AskUserQuestion {
  question: "How many consecutive failures on the same criterion before the harness pivots?",
  options: [
    {label: "3 (recommended)", description: "Standard; balances iteration with not patching forever"},
    {label: "2", description: "Aggressive; pivots quickly"},
    {label: "5", description: "Patient; lets the generator hill-climb longer"}
  ]
}
```

## Emit

Write into `.harness/`:
- `config.json` (assembled from answers)
- `planner.md`, `generator.md`, `evaluator.md` (templates filled in)
- `rubric.json` (from Q4)
- `calibration/README.md` (instructions for the user)
- empty `state/` and `traces/`

Print:
```
Instantiated harness for <domain> in .harness/.
Next: drop 3–5 calibration examples into .harness/calibration/ (see README there).
Then: /run-harness
```
