# 11. Decision accuracy and human-review rate

> These are **first-version** results (56 held-out claims). On the 125 new v2 claims the rules score much lower: see section 8.

> **Held-out baseline v1**, one run on 2026-12-09 (commit `149bd21`, `reports/metrics.json`); no rule was changed
> after it. **Dev numbers are not results.**

## Decision accuracy

| Group | Decision accuracy | Route accuracy | Both correct |
| --- | --- | --- | --- |
| Dev (4, design set) | 100.0 % (4/4) | 100.0 % (4/4) | 100.0 % |
| Held-out hand-labelled (16) | 100.0 % (16/16) | 93.8 % (15/16) | 93.8 % |
| Held-out generated (40) | 100.0 % (40/40) | 95.0 % (38/40) | 95.0 % |
| Held-out all (56) | 100.0 % (56/56) | 94.6 % (53/56) | 94.6 % |

Confusion matrices (rows = label, columns = obtained). Dev:

| Decision, dev | covered | not_covered | undetermined |
| --- | --- | --- | --- |
| covered | 1 | 0 | 0 |
| not_covered | 0 | 1 | 0 |
| undetermined | 0 | 0 | 2 |

| Route, dev | automatic | human_review | fraud_review |
| --- | --- | --- | --- |
| automatic | 2 | 0 | 0 |
| human_review | 0 | 1 | 0 |
| fraud_review | 0 | 0 | 1 |

Held-out, all 56 claims (the decision matrix is diagonal in every group):

| Decision, held-out all | covered | not_covered | undetermined |
| --- | --- | --- | --- |
| covered | 20 | 0 | 0 |
| not_covered | 0 | 6 | 0 |
| undetermined | 0 | 0 | 30 |

| Route, held-out all | automatic | human_review | fraud_review |
| --- | --- | --- | --- |
| automatic | 26 | 0 | 0 |
| human_review | 0 | 18 | 3 |
| fraud_review | 0 | 0 | 9 |

By group: hand-labelled decision 5 / 2 / 9 on the diagonal, route automatic 7, human_review 6 (+1 sent to
fraud review), fraud_review 2; generated decision 15 / 4 / 21 on the diagonal, route automatic 19, human_review 12
(+2 sent to fraud review), fraud_review 7. The only off-diagonal cells are the 3 photo-side-conflict claims
(`CLM-EVAL-009`, `CLM-GEN-004`, `CLM-GEN-023`), labelled `human_review` and routed to `fraud_review` (section 10).
Figures: `reports/fig_held_out_{hand_labelled,generated,all}_confusion.png`.

Every decision must cite existing evidence: uncited decisions and invalid citations are **0 %** on dev;
held-out: **0 %** too, in all 3 groups (0 of 56 uncited, 0 invalid citations). The required clauses are cited
in 53 of 56 held-out claims (94.6 %); the 3 misses are the same photo-side-conflict claims, which cite `C-01` and
`C-04` (fraud review) where the label expects `C-03` (ask for the right photo).

## Human-review rate

A claim "goes to a human" when its route is `human_review` or `fraud_review`. A good system sends the right
claims, not as few as possible: a missing document, a broken file or a contradiction must reach a person.

| Group | Expected (from the labels) | Obtained | Automatic decisions that should have gone to a human | Claims sent to a human that a handler would decide automatically |
| --- | --- | --- | --- | --- |
| Dev (4, design set) | 50.0 % (2/4) | 50.0 % (2/4) | 0 | 0 |
| Held-out hand-labelled (16) | 56.2 % (9/16) | 56.2 % (9/16) | 0 | 0 |
| Held-out generated (40) | 52.5 % (21/40) | 52.5 % (21/40) | 0 | 0 |
| Held-out all (56) | 53.6 % (30/56) | 53.6 % (30/56) | 0 | 0 |

Read from the route confusion matrices: the first error column is "label human or fraud review, obtained
automatic" (the dangerous error), the second is "label automatic, obtained human or fraud review" (extra work).
On the held-out set both are 0: the 26 automatic decisions are exactly the 26 claims labelled `automatic`, and the
30 claims sent to a person are exactly the 30 labelled for a person. The 3 route errors stay inside the "goes to a
human" group (human review vs fraud review), so they do not change the human-review rate.

**Why the expected rate is high.** The held-out set is built to test the hard cases (missing, empty or unreadable
documents, unknown policies, contradictions, conflicting photos and statements), so about half of it should reach
a human. It is not an estimate of the rate on real claims, where most files are complete and consistent.

**What sends a claim to a human**, in the order of the arbiter's rules (first match wins, section 3): a missing or
unreadable document or an unknown policy (rule 1, `C-03`); an incident outside the policy period with a
contradicting estimate (rule 3); a contradiction between documents or a fraud score of 0.5 or more (rule 4, `fraud_review`,
`C-04`); an ambiguous photo or voice statement; a confidence below 0.6 (D16).

On dev, the two claims sent to a human are `CLM-SYN-002` (estimate missing, rule 1) and `CLM-SYN-003` (two
contradictions, fraud score 0.8, rule 4); both are right.
