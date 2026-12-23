# 4. Datasets used and their sources

All claim data used by VeriClaim is **synthetic**: no real customer, no real claim, no personal data. Every file listed
here is in the repository except VehiDE, a public photo dataset used only for one optional experiment (see the end of
this section).

## Overview

| Set | Folder | Claims | Origin | Labels | Used for |
| --- | --- | --- | --- | --- | --- |
| Synthetic pack (dev) | `data/synthetic-dataset/` | 4 (`CLM-SYN-001` to `004`) | Starter project (AXA) | `expected-results.json`, visible | Writing and testing the rules (design set) |
| Sample claim | `data/sample-claim/` | 1 (`CLM-DEMO-001` in the portal) | Starter project (AXA) | Expected EvidenceStore only | Demo of an incomplete claim; its 3 SVG drawings are reused by the dev claims |
| Dev voice set | `data/dev-audio/` | 6 (the 4 dev claims + `CLM-AUD-005`, `006`) | Our script `scripts/generate_statements.py` | Same as dev + the spoken text | Voice extractor and its word error rate (D42) |
| Held-out, hand-labelled | `data/eval/` | 16 (`CLM-EVAL-001` to `016`) | Written by hand, one scenario per claim | Labelled by the team (Reda Jelfa, Marwa Hanini) | Final results only |
| Held-out, generated | `data/eval/generated/` | 40 (`CLM-GEN-001` to `040`) | Our script `scripts/generate_claims.py`, seed 42 | Known by construction | Final results only |
| Attack benchmark | temporary folder, never saved in `data/` | 230 | `scripts/attack.py`, seed 42, from the 4 dev claims | Expected safe behaviour, from the claim facts | Robustness (section 7) |

## Starter project data (AXA)

- `data/synthetic-dataset/`: `claims.json` (4 claim forms with their attachment lists), `policies.json` (4
  policies: coverage, deductible, period), `contracts/auto-policy-synthetic.md` (5 clauses `C-01` to `C-05`, the
  corpus of the clause retrieval) and `expected-results.json` (decision, route and fraud label of each claim). The
  pack's own README says the labels are visible for development and asks teams to keep a separate hidden split
  for final metrics; this is what we did.
- `data/sample-claim/`: one claim form, one text repair estimate (`repair-estimate.txt`, French labels such as
  `Montant total TTC`), three SVG vehicle drawings (front, left side, rear) and an expected EvidenceStore. The
  claim is incomplete on purpose (no incident type, a policy id not in `policies.json`).

- `data/vehide/` (git-ignored, not in the repository): the public VehiDE dataset (Kaggle, 13,945 photos; source cited here; licence: see below), used only for the optional photo experiment of D60: a sample of 400 photos (train 300, val 50 from the official train annotations, test 50 from the official validation annotations). Its photos carry a burned-in overlay with an assessor e-mail address and a plate number, so no photo is committed or shown.

## Data we created

**Dev voice set** (`data/dev-audio/`). Six short English statements, spoken by the operating-system voice
(`pyttsx3`) and saved as mono 16 kHz WAV, each with its exact text in `statement.txt` (the reference for the word
error rate). Four repeat the dev claims; two (`CLM-AUD-005`, `CLM-AUD-006`) contradict their form, to test the
voice-versus-form check. It is a dev set: one synthetic voice, short sentences.

**Held-out set** (`data/eval/`, 56 claims, frozen). Planned to be written by the team member who does not write the
consistency, fraud and arbiter rules; the 16 hand labels were made by the team (Reda Jelfa, Marwa Hanini), including the rules author, so they are not fully independent of the rules. Frozen with
SHA-256 hashes before the pipeline was ever run on it (section 7).

- *16 hand-labelled claims*: one scenario each, labelled one by one by the team (Reda Jelfa, Marwa Hanini), aiming at what a careful claims handler would decide.
  Scenarios: missing estimate; incident outside the policy period with a consistent estimate, then with a
  contradicting estimate; estimate dated before the incident; empty estimate; PDF estimate without text;
  honest text-PDF estimate; unknown policy; photo showing the other side; voice statement giving another date;
  three honest high-amount claims (fraud false-positive check); mechanical failure on a collision-only policy;
  amount mismatch; estimate 45 days after the incident.
- *40 generated claims*: 17 scenarios (the ones above plus honest covered claims, late estimates of 31 to 55 days,
  consistent voice statements, and claims with both an amount and a date contradiction), labels known by
  construction.
- 53 of the 56 claims have a photo: an SVG drawing with a red damage shape on the declared side, one per claim,
  except the photo-conflict scenarios where the drawing shows the other side. Estimates are `.txt` files or text
  PDFs written with `reportlab` (17 claims have a PDF). 6 claims have a `statement.wav` + `statement.txt` (D42).
- Labels are **ground truth, not rule output**: where a handler would decide differently from our rules, the label
  keeps the team's view and a `notes` field says so (9 of 56 claims, e.g. `CLM-EVAL-009`: a person first
  asks for the right photo, the rules send it to fraud review).

| Labels in the held-out set | Hand-labelled (16) | Generated (40) | All (56) |
| --- | --- | --- | --- |
| Decision covered / not covered / undetermined | 5 / 2 / 9 | 15 / 4 / 21 | 20 / 6 / 30 |
| Route automatic / human review / fraud review | 7 / 7 / 2 | 19 / 14 / 7 | 26 / 21 / 9 |
| Fraud low / high / unknown | 9 / 3 / 4 | 23 / 9 / 8 | 32 / 12 / 12 |
| Claims with a `notes` field | 3 | 6 | 9 |

## VehiDE: one optional experiment only

VehiDE (Kaggle, about 13,945 photos of damaged vehicles with annotated regions, see `data/vehide/README.md`) is the vehicle-damage dataset recommended by the challenge. We used a
sample of 400 photos to train and test an experimental detector (D60, results in section 8). It is **off by default, no
decision rule reads its output, and no result on claims depends on it**. The photo step of the pipeline reads the
synthetic SVG drawings of the claim files (D41): the damage side comes from the drawing's text and the damage size from
its geometry. No image dataset is committed in the repository.

Licence: the starter kit and the Kaggle page listed Apache 2.0 when we downloaded the data. On 2026-12-23 the page
(version 2.0) says CC BY-NC 4.0 for the annotations, use for non-commercial research and teaching only, and no
redistribution of the images or annotations. The source photos belong to third parties. The detector trained on it
(`best.pt`) is also bound by Ultralytics' AGPL-3.0, so it is kept local and not released.
