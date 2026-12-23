# Plan: fraud classifier and graph ring detection

Branch `improve/fraud-graph`. Written before any code. Nothing here touches the held-out set (`data/eval/`), the frozen
ring set (`data/eval-rings/`) or any `ring_labels.json`.

## What exists today

- `src/vericlaim/fraud.py`: a fixed-weight score (amount mismatch 0.4, estimate before incident 0.4, late estimate 0.2,
  photo side conflict 0.4, ring 0.5), reviewed at 0.5.
- `src/vericlaim/network.py`: a ring is 3 or more claims where every pair shares 2 identifier types, one of them strong
  (bank account, witness, plate). Built on networkx.
- On the 125-claim validation set `data/val_v2/` (101 claims scored, 27 high-risk), fraud recall at 0.5 is
  0 % for the rules and 22.2 % for the local LLM (`reports/eval_v2.json`, `reports/eval_v2_llm.json`).

## Data, and what each set is used for

| Set | Claims | Use |
| --- | --- | --- |
| `data/scale-test/` | 1,000, labels in `expected-results.json` (225 high, 575 low, 200 unknown) | **Training split** for the classifier, including the choice of threshold (cross-validation on this set only). Made by the older generator with its own seed; not the held-out set. |
| `data/val_v2/` | 125, labels in `labels.json` | **Validation only.** Scored once at the end; nothing is tuned on it. |
| New `data/rings_v3/tune/` and `data/rings_v3/test/` | synthetic, written for this work | Ring detection: thresholds on `tune`, numbers on `test`. |

Two limits found while reading, and how the plan handles them:

1. **The validation claims carry no identifiers** (no bank account, phone, plate or witness). Ring detection has
   nothing to link there, so it cannot change the validation numbers. It is measured on its own set instead.
2. **The only existing ring labels are in `ring_labels.json` files, which stay closed.** So ring detection gets a new
   synthetic set, generated from a seed, with its truth file named `truth.json`. It is hashed and committed before the
   old or the new method runs on `test`. Caveat: the same author writes the generator and the detector, so it is not an
   independent test, and it will be reported that way.

There is no photo fingerprint in the claim history, so the graph cannot link claims by photo. Garages are in the
history and are used, as a weak link.

## Fraud classifier

- **Features,** read from the evidences the current pipeline already writes for each claim: declared amount against
  estimate amount (log ratio), days from incident to estimate (before the incident, or late), photo side against
  declared side, estimate area against declared side, whether the estimate amount and date could be read, number of
  consistency conflicts, missing form fields. Missing values get an explicit "not read" flag rather than a guess.
- **Model:** logistic regression with L2 penalty, written in numpy (no new dependency), on standardised features.
  The weights are saved as a small JSON file, not a pickle, so they can be read and reviewed.
- **Threshold:** chosen by 5-fold cross-validation on the training split. Results are also given at 0.5.
- **Not wired into the arbiter** in this branch: it is an offline comparison. Wiring it in would change decisions and
  the numbers quoted across the docs, and should be its own decision.

## Graph ring detection

- Graph: one node per claim; an edge when two claims share an identifier, weighted by type (bank account, witness,
  plate strong; phone medium; address and garage weak).
- Candidate rings: groups of 3 or more claims joined by strong enough edges, found with connected components and
  communities, so a star (one hub linked to everyone) or a chain counts, which the "every pair" rule misses.
- Decoys the detector must leave alone: a household (address and phone), a rental fleet or family car (same plate,
  nothing else), a busy garage, single shared identifiers.
- Thresholds set on `tune` only.

## How it is evaluated

- **Fraud, validation set:** precision, recall and the confusion counts (TP, FP, FN, TN) for the rules, the LLM (from
  the existing reports) and the classifier, on the same 101 scored claims, also split by estimate wording (usual or
  new). Written to `reports/fraud_model.json`.
- **Rings, `rings_v3/test`:** claim-level precision, recall and confusion counts for the current rule and the graph
  method.
- No claim of improvement without these numbers. If the classifier does not beat the baselines, the report says so.

## Tests

New tests for the feature extraction, the logistic regression (it learns a separable toy set, its saved weights load
back the same), the graph detector on small hand-built cases (clique, star, chain, household, fleet), and the
generator (same seed, same bytes; hash check). The existing 705 tests stay green; the test count quoted in
`docs/report/` is updated with the new tests.

## Results (2026-12-22)

**Fraud, validation set `data/val_v2/`** (101 scored claims, 27 high-risk; `reports/fraud_model.json`). The
classifier's threshold came out at 0.5 from 5-fold cross-validation on the training split.

| System | TP | FP | FN | TN | Precision | Recall |
| --- | --- | --- | --- | --- | --- | --- |
| Rules, threshold 0.5 (baseline) | 0 | 0 | 27 | 74 | n/a | 0 % |
| Local LLM (baseline) | 6 | 0 | 21 | 74 | 100 % | 22.2 % |
| Rules, threshold 0.3 (for comparison) | 10 | 0 | 17 | 74 | 100 % | 37.0 % |
| Logistic regression | 9 | 0 | 18 | 74 | 100 % | 33.3 % |

- Usual estimate wording: 9 of 10 found. New wording: 0 of 17. Those estimates are not read, so the amount and
  date features are empty; that is a parsing problem (next branch), not a model one.
- The model beats both baselines at 0.5 but not the rules at 0.3: it mostly re-weights the rules' own signals.
- The training split separates perfectly (cross-validation F1 1.0), because one generator made it. It teaches little
  about wording the generator never used.

**Rings, `data/rings_v3/test`** (215 claims, 26 in planted rings; `reports/rings_v3.json`). Minimum edge weight 1.2,
chosen on `tune`.

| Method | TP | FP | FN | TN | Precision | Recall |
| --- | --- | --- | --- | --- | --- | --- |
| Current rule (every pair shares 2 types) | 9 | 6 | 17 | 183 | 60.0 % | 34.6 % |
| Weighted graph | 26 | 0 | 0 | 189 | 100 % | 100 % |

- The rule finds the cliques but misses both stars and both witness-at-one-garage rings, and flags both family cars.
- The graph's perfect score is not a real-world result: the same author wrote the ring shapes and the weights. What
  the set does show is where the current rule fails.
- Neither the classifier nor the graph detector is wired into the pipeline yet; that would change decisions and the
  numbers quoted across the docs, and is a separate decision.
