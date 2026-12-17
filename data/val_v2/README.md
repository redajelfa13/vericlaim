# Validation set v2 (125 synthetic claims)

Made by `python scripts/generate_val_v2.py` (seed 20261216) on 2026-12-16. Every file is hashed in
`MANIFEST.sha256`. The set was committed before the pipeline or the LLM baseline was ever run on it, and it is not
to be changed after seeing results.

## How labels are decided

From the scenario that built the claim and the contract clauses, never from running the rules:

| Scenario | Claims | Decision | Route | Fraud |
| --- | --- | --- | --- | --- |
| clean, no declared amount, no incident type | 34 + 6 + 6 | covered | automatic | low |
| mechanical failure, no collision cover, outside policy period | 12 + 8 + 8 | not_covered | automatic | low |
| unknown policy, no estimate, no attachment, no description | 6 + 8 + 5 + 5 | undetermined | human_review | unknown |
| estimate dated before the incident, declared amount 1.8 to 3.5 times the estimate, estimate names another area | 9 + 9 + 9 | undetermined | fraud_review | high |

Descriptions are in French, English or a mix, about 40 % with typos. Estimates use six new layouts: three keep the
field names of the starter estimate (`estimate_style: usual`), three word them differently (`new`).

## How independent it is

Independent of: the rules engine (no code of it is imported or run to label), the older generator's seed and text
templates, and the 56 held-out claims (not opened).

Not independent in these ways, so read the results with care:
- It was written by an AI assistant (Claude) at Reda's request, not by an outside person or a claims handler. The
  author had read the older generator, the four dev claims and the input data models, but not the consistency,
  fraud or arbiter code.
- The claim format, contract clauses, drawing style and most fraud patterns are the same as in the rest of the project.
- It is synthetic. It says nothing about real claims or real photos, and it has no voice statements.
- The routes above are a labelling policy (for example, a clear exclusion is closed automatically), not a
  handler's judgement.
