# 10. Fraud-detection performance

> These are **first-version** results (56 held-out claims). On the 125 new v2 claims the rules score much lower: see section 8.

> **Held-out baseline v1**, one run on 2026-12-09 (commit `149bd21`, `reports/metrics.json`); the threshold and the
> weights were not changed after it. **Dev numbers are not results** (4 design claims, rules written while looking at
> them). The fraud-ring indicator (D44) was added after this run; the held-out claims carry no identifiers, so it
> would not change these numbers. Ring results are at the end of this section.

A fraud score is an **indicator that a human should look**, never a proof of fraud. VeriClaim never rejects a
claim for fraud: a score of 0.5 or more sends the claim to `fraud_review`, where a person decides.

## How the score works (fixed before any held-out run, D14)

| Signal | Weight | Evidence it cites |
| --- | --- | --- |
| Declared amount and estimate amount more than 15% apart | 0.4 | `ev-form-amount`, `ev-pdf-estimate-amount` |
| Estimate dated before the incident | 0.4 | `ev-pdf-estimate-date`, `ev-form-incident-date` |
| Estimate dated more than 30 days after the incident | 0.2 | same |
| Photo shows damage on another side than declared | 0.4 | photo and form evidences |

The score is the sum, capped at 1.0. A high amount alone is not a signal (honest expensive repairs exist).
Voice-statement conflicts never add to the score (the speech recogniser misreads years, section 12): they only
send the claim to a human.

## How it is measured (D12)

Positive = label `high`. Predicted positive = score ≥ threshold, **whatever the route** (a claim can be
`not_covered` and still score high). Claims labelled `unknown` (fraud cannot be judged, e.g. the estimate is
missing) are excluded from precision, recall and F1 and counted. The official threshold is 0.5; 0.3 and 0.7 are
reported to show how sensitive the results are.

## Results

| Group | Threshold | Precision | Recall | F1 | TP | FP | FN | TN | `unknown` excluded |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dev (design set) | 0.3 | 50.0 % | 100.0 % | 66.7 % | 1 | 1 | 0 | 1 | 1 |
| Dev (design set) | **0.5** | 50.0 % | 100.0 % | 66.7 % | 1 | 1 | 0 | 1 | 1 |
| Dev (design set) | 0.7 | 50.0 % | 100.0 % | 66.7 % | 1 | 1 | 0 | 1 | 1 |
| Held-out hand-labelled (16) | 0.3 | 75.0 % | 100.0 % | 85.7 % | 3 | 1 | 0 | 8 | 4 |
| Held-out hand-labelled (16) | **0.5** | n/a (none flagged) | 0.0 % | 0.0 % | 0 | 0 | 3 | 9 | 4 |
| Held-out hand-labelled (16) | 0.7 | n/a (none flagged) | 0.0 % | 0.0 % | 0 | 0 | 3 | 9 | 4 |
| Held-out generated (40) | 0.3 | 81.8 % | 100.0 % | 90.0 % | 9 | 2 | 0 | 21 | 8 |
| Held-out generated (40) | **0.5** | 100.0 % | 22.2 % | 36.4 % | 2 | 0 | 7 | 23 | 8 |
| Held-out generated (40) | 0.7 | 100.0 % | 22.2 % | 36.4 % | 2 | 0 | 7 | 23 | 8 |
| Held-out all (56) | 0.3 | 80.0 % | 100.0 % | 88.9 % | 12 | 3 | 0 | 29 | 12 |
| Held-out all (56) | **0.5** | 100.0 % | 16.7 % | 28.6 % | 2 | 0 | 10 | 32 | 12 |
| Held-out all (56) | 0.7 | 100.0 % | 16.7 % | 28.6 % | 2 | 0 | 10 | 32 | 12 |

The number of `unknown` labels excluded is known from the labels (section 4); everything else is measured.

**Dev scores:** `CLM-SYN-001` 0.0 (label low), `CLM-SYN-002` 0.0 (unknown, excluded), `CLM-SYN-003` 0.8 (high),
`CLM-SYN-004` 0.8 (low). The thresholds 0.3, 0.5 and 0.7 give the same counts on dev because the scores are only
0.0 or 0.8. The one false positive, `CLM-SYN-004`, reuses the estimate of `CLM-SYN-001` and so shows two real
contradictions; it stays correctly `not_covered` (exclusion rule first) and is explained in section 9 (D10).

**Held-out scores.** Of the 12 claims labelled `high`, 10 score exactly 0.4 and 2 score 0.8 (`CLM-GEN-010` and
`CLM-GEN-028`, each with an amount and a date contradiction). Every indicator a held-out claim can trigger weighs 0.4 or 0.2 (the ring indicator, 0.5, needs identifiers the held-out claims do not have), so a claim with a
single indicator never reaches 0.5: that is why recall is 16.7 % at 0.5 and at 0.7 (no score falls between 0.5 and
0.8) and 100 % at 0.3, where the 3 false positives are the photo-side-conflict claims. **The official threshold stays
0.5:** choosing 0.3 after seeing these numbers would be tuning on the test set. The result says the weights are
miscalibrated, not that the signals are wrong; calibrating them needs a separate validation set (section 13).

Figures written by `scripts/evaluate.py`: `reports/fig_dev_fraud_scores.png` and `reports/fig_dev_confusion.png`, and
for the held-out groups `reports/fig_held_out_{hand_labelled,generated,all}_{fraud_scores,confusion}.png`.

## Fraud review routing

Separate from the score: is the **route** `fraud_review` right? On dev, the one `fraud_review` claim is
`CLM-SYN-003`, labelled `high`: precision 100 %, recall 100 % (1 claim). `CLM-SYN-004` scores 0.8 but is
`not_covered` by rule 2 before the fraud rule runs, so it is not sent to fraud review.

Held-out fraud review routing (all 56, `unknown` excluded: 12): **precision 75.0 %, recall 75.0 %, F1 75.0 %**.
9 of the 12 `high` claims are routed to `fraud_review`; 3 `low` claims are routed there too (the photo-side
conflicts) and 3 `high` claims are not (the outside-period claims, routed to `human_review`). Hand-labelled: 66.7 %
/ 66.7 % / 66.7 % (2 of 3); generated: 77.8 % / 77.8 % / 77.8 % (7 of 9). The route catches far more than the score
because rule 4 sends a claim to fraud review when the consistency check finds a contradiction, even at a score of
0.4. A person sees every one of these claims; none of the 12 `high` claims was decided automatically.

## Errors expected by construction (written into the labels before any run)

The held-out labels are the team's view (Reda Jelfa, Marwa Hanini), not a claims handler's, so some disagreements with the rules are known in advance and
marked in the `notes` field:

- **False positives expected:** photo-side conflicts (`CLM-EVAL-009` and 2 generated claims). The form and the
  estimate agree on one side, only the photo shows the other; a careful handler would first ask for the right photo (label
  `low`), the rules add 0.4 and route to fraud review.
- **False negatives expected:** an incident outside the policy period with a contradicting estimate
  (`CLM-EVAL-003` and 2 generated claims). A careful handler would see two red flags (label `high`); the rules see one 0.4
  signal, below the 0.5 threshold.
- **Fraud label mismatch expected:** voice statements giving another date (`CLM-EVAL-010` and 2 generated claims).
  The rules cite `C-03` (evidence to be completed) and so report the fraud label `unknown`; a careful handler with all the
  documents would see no fraud sign (label `low`). This does not change P/R/F1 (the label `low` is scored), only
  the fraud-label accuracy.

**What happened in the run.** Before the run, 9 of the 56 held-out claims were given a written note saying
that the rules would probably disagree with the team's label, and how (3 groups of 3, listed above). All 9
disagreed exactly as predicted. On the other 47 claims, the system's fraud label matches the team's.
- **Photo-side conflicts** (`CLM-EVAL-009`, `CLM-GEN-004`, `CLM-GEN-023`, team label `low`): score 0.4, sent to
  `fraud_review` instead of `human_review`. These are the only 3 route errors in the held-out set (section 11).
  They are also the 3 claims wrongly sent to fraud review, and the 3 false alarms if the threshold were 0.3. At the
  official 0.5 they are not flagged.
- **Outside the policy period with a contradicting estimate** (`CLM-EVAL-003`, `CLM-GEN-005`, `CLM-GEN-018`, team
  label `high`): score 0.4, sent to `human_review` as labelled, so a person sees them, but neither the score nor the
  route marks them as possible fraud.
- **Voice statement with another date** (`CLM-EVAL-010`, `CLM-GEN-027`, `CLM-GEN-031`, team label `low`): sent to
  `human_review` as labelled, score 0.0. The system's fraud label is `unknown` instead of `low`, which does not
  change precision, recall or F1.

**Missed high-risk claims at threshold 0.5.** A "miss" here is a claim the team labelled `high` whose fraud
score stays below 0.5. There are 12 such `high` claims; the score catches 2 and misses 10:
- **3 misses were expected:** the 3 outside-period claims above, predicted in their notes.
- **7 misses were not expected**, because no note predicted them. Each has a single fraud indicator, worth 0.4:
  4 estimates dated before the incident (`CLM-EVAL-004`, `CLM-GEN-012`, `CLM-GEN-024`, `CLM-GEN-032`) and 3
  declared amounts far from the estimate (`CLM-EVAL-015`, `CLM-GEN-007`, `CLM-GEN-022`). All 7 are still sent to
  `fraud_review`, as labelled, because rule 4 routes any contradiction there, so a person checks them. Only the
  score misses them.

## Fraud rings (added after the held-out run, D44)

The ring check flags a claim when it and at least 2 past claims are all linked pairwise by at least 2 shared
identifier types, one of them strong (bank account, witness or plate); it adds 0.5 to the score. It runs only on
claims with identifiers, which the held-out set does not have, so it was measured on two separate histories of past
claims (leave one out: each past claim is checked against all the others):

| Set | Claims | Precision | Recall | Rings fully found | Decoys flagged |
| --- | --- | --- | --- | --- | --- |
| Dev history, written by the rules' author (`reports/ring_metrics.json`) | 200 | 100.0 % | 100.0 % | 3 of 3 | 0 of 41 |
| Second ring set, written and labelled by the team (Reda Jelfa, Marwa Hanini) before one run (`reports/ring_metrics_independent.json`, D55) | 42 | 57.1 % | 66.7 % | 2 of 3 | 6 of 27 |

On the second set the rule misses a **star-shaped ring** (one organiser linked to 3 claims that are not linked
to each other: 4 false negatives), because it needs every pair of a ring to be linked. It flags 2 **honest groups**:
a family making 3 claims with one car (address and plate) and a rental fleet sharing a plate and the company phone,
which has the same shape as a real ring (6 false positives). It flags none of the easy decoys (a household, a joint
account, a busy garage, a tow-truck witness, recycled phone numbers, a rental car). The dev numbers are optimistic;
the second set's are the more honest estimate, on 42 synthetic claims. That set was
written by the team, separately from the dev claims, but by the same people who wrote the rules, so it is not fully independent.
