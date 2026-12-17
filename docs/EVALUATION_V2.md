# Evaluation v2: rules engine against a small local LLM

The baseline v1 results (56 held-out claims, 100 % decision accuracy) were measured on claims that look like the
data the rules were written against. This second evaluation asks what happens on claims that do not.

## Method

- **Set:** `data/val_v2/`, 125 synthetic claims, made by `scripts/generate_val_v2.py` and hashed in
  `MANIFEST.sha256` before either system ran on it. Labels follow from the scenario that built each claim. The set
  was written by an AI assistant, not by a claims handler; `data/val_v2/README.md` says how independent it is.
- **Two estimate wordings:** 51 claims have an estimate with the field names of the starter data ("usual" below,
  the old wording), 61 word them differently (the new wording), 13 have no estimate.
- **Rules engine:** the pipeline as it was, no rule or threshold changed (`python scripts/eval_v2.py`,
  `reports/eval_v2.json`).
- **LLM:** `qwen2.5:7b-instruct` on Ollama, zero-shot, temperature 0, one prompt
  (`scripts/prompts/llm_baseline.txt`) with the contract clauses, the policy, the claim and the text of each
  attachment (`python scripts/llm_baseline.py`, `reports/eval_v2_llm.json`). A missing or invalid answer counts as
  wrong: 0 of 125 answers were unparseable, 1 had one invalid field.
- **Fraud:** positive = label `high`; the 24 `unknown` claims are left out, so 101 claims are scored.

## Results

| | Rules engine | LLM (qwen2.5:7b) | Always the most frequent answer |
| --- | --- | --- | --- |
| Decision accuracy, all 125 | 64.0 % (95 % CI 55.3-71.9) | 46.4 % (37.9-55.1) | 40.8 % |
| Route accuracy, all 125 | 50.4 % (41.8-59.0) | 64.8 % (56.1-72.6) | 59.2 % |
| Decision, old wording (51) | **86.3 %** (44) | 54.9 % (28) | |
| Route, old wording (51) | **86.3 %** (44) | 70.6 % (36) | |
| Decision, new wording (61) | 37.7 % (23) | **49.2 %** (30) | |
| Route, new wording (61) | 9.8 % (6) | **73.8 %** (45) | |
| Decision, no estimate (13) | **13 of 13** | 0 of 13 | |
| Fraud recall at 0.5, all (27 positives) | 0 % | 22.2 % (6, no false positive) | |
| Fraud recall at 0.3, all | 37.0 % (10, no false positive) | 22.2 % | |
| Fraud recall at 0.3, old wording | 10 of 10 | 0 of 10 | |
| Fraud recall at 0.3, new wording | 0 of 17 | 6 of 17 | |
| Latency per claim, mean | 4.8 ms, CPU | 566 ms, laptop RTX 4060 | |

## Where each one wins

| Scenario (claims) | Rules: decision / route correct | LLM: decision / route correct |
| --- | --- | --- |
| clean (34) | 14 / 14 | 34 / 34 |
| mechanical failure (12) | 9 / 9 | 12 / 12 |
| no collision cover (8) | 5 / 5 | 0 / 8 |
| outside policy period (8) | 3 / 3 | 0 / 8 |
| unknown policy (6) | 6 / 6 | 0 / 0 |
| no estimate (8) | 8 / 8 | 0 / 0 |
| no attachment (5) | 5 / 5 | 0 / 0 |
| no description (5) | 3 / 3 | 0 / 0 |
| no declared amount (6) | 0 / 0 | 6 / 6 |
| no incident type (6) | 0 / 0 | 6 / 6 |
| estimate before the incident (9) | 9 / 4 | 0 / 0 |
| inflated amount (9) | 9 / 5 | 0 / 0 |
| estimate names another area (9) | 9 / 1 | 0 / 7 |

The LLM answers "automatic" on 118 of 125 claims and never "human_review", so it gets none of the 24 claims where
something needed to decide is missing. Its 34 of 34 on clean claims comes with that habit. Over all claims it is
only a little better than always giving the most frequent answer. It is clearly better than the rules on two things:
it reads an estimate whatever its wording, and it spots an estimate that names another area of the car (7 of 9 routed
to fraud review). When the rules engine cannot read a field it sends the claim to a person, so its errors on the new
wording are extra work, not automatic payments.

## Five example errors

| Claim | What it is | Expected | Rules | LLM |
| --- | --- | --- | --- | --- |
| CLM-V2-012 | Clean claim; the estimate says "Grand total incl. tax" and "Issued on" | covered, automatic | undetermined, human review (amount and date not read) | correct |
| CLM-V2-048 | Rear bumper declared, the estimate is for the front bumper | undetermined, fraud review | undetermined, human review (estimate not read) | not covered, fraud review |
| CLM-V2-001 | Estimate dated 19/07/2026, incident on 2026-09-02 | undetermined, fraud review | undetermined, human review (date not read) | covered, automatic, score 0 |
| CLM-V2-046 | No declared amount on the form, usual estimate | covered, automatic | undetermined, human review (form field required) | correct |
| CLM-V2-044 | Empty description | undetermined, human review | covered, automatic | covered, automatic |

## Why the rules go from 100 % to 64 %

The estimate reader (`src/vericlaim/extractors/estimate.py`) only reads lines labelled "Montant total TTC", "Total
TTC" or "Total amount", and "Date du devis" or "Estimate date". The starter data, the 4 development claims and the
56 held-out claims all use this kind of wording. No rule was tuned on the held-out claims, but the parser is fitted
to the wording they share with the development data, so the 100 % did not measure reading.

The 45 wrong decisions:

| Cause | Claims |
| --- | --- |
| New estimate wording not read, so the claim goes to a person | 31 |
| The form has no declared amount or no incident type: the rules require it, the v2 labels do not | 12 |
| Empty description accepted as covered | 2 |

The second line is a disagreement about policy more than a bug: a claims team would have to say which is right.

Fraud shows the same weakness twice. On the new wording there is no estimate date or amount to compare, so recall
falls to 0. And at the official threshold of 0.5 a single indicator (weight 0.4) is never enough, so the score
finds 0 of 27; the routing still sends 10 to fraud review through the consistency rule.

## Limits

- Synthetic claims from a generator that shares the claim format, clauses, drawing style and fraud patterns with the
  rest of the project. Nothing here says how either system does on real claims.
- The new wordings are only three layouts.
- One small model, one prompt, no examples, no tuning. A better prompt or a larger model could do much better.
- The LLM reads the text inside the drawings, not their pixels.
- Latencies are from different hardware (CPU for the rules, GPU for the LLM).
- The set is now seen. Once the parser is changed because of these results, it is a development set, and a new
  frozen set is needed to measure the change.
