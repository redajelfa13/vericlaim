# 2. Project description

## The problem

Handling an auto insurance claim means cross-checking several documents: the claim form, the policy, a repair
estimate and, later, photos or a voice statement. The goal of the challenge is to speed this up **without losing
the ability to check every conclusion**. VeriClaim is our prototype: it turns a claim file into a *decision file*
that a human can audit.

> **Prototype, not a real insurance decision.** All claim data is synthetic.

## What VeriClaim does

For one claim it produces:

| Output | Values |
| --- | --- |
| `decision` | `covered`, `not_covered` or `undetermined` |
| `route` | `automatic`, `human_review` or `fraud_review` |
| eligible amount | estimate minus the policy deductible, only for a `covered` claim |
| fraud score | 0 to 1, built from explained indicators (never presented as proof of fraud) |
| citations | the evidences and contract clauses the decision rests on |
| confidence | the minimum confidence of the cited evidences |
| error states | every problem met on the way (missing file, unreadable PDF, timeout, invalid citation, ...) |
| counterfactual | what would have to change in the evidences to change the decision |
| trace | one line per pipeline step: status, duration, evidences produced |

Four design rules shape the whole system (`docs/decisions.md`, D5, D11, D23):

1. **A blind arbiter.** The decision is taken by deterministic rules that read only the EvidenceStore, never the
   raw files. A test runs the arbiter with file access disabled.
2. **Every decision cites what it rests on.** A citation that does not exist in the EvidenceStore is rejected and the
   claim goes to a human (`citation_invalid`).
3. **Doubt goes to a human.** Missing or unreadable documents, contradictions, low confidence and any failing
   step lead to `human_review` or `fraud_review`; the system never guesses.
4. **Local and key-free.** No API key, no cloud service: everything runs on a laptop CPU. The decision is taken by
   rules. Neural models are optional and off by default (Whisper for speech, RapidOCR for scanned
   estimates, an experimental YOLOv8s for real photos): they only produce evidence, they never decide.

## What was built (state of the prototype)

Implemented and covered by tests (775 tests in 60 files: all pass on the development machine, a few skip when the browser, the speech model or an optional install is missing):

- claim validation (domain, policy, file types, repair estimate present);
- extraction from the claim form, the policy and the repair estimate (`.txt` or text-based `.pdf`);
- contract clause retrieval with BM25 over the five clauses of the synthetic contract;
- damage photo analysis on the synthetic SVG photos, and voice statements (transcript file, or Whisper as an option);
- consistency audit between the form, the estimate, the photo and the voice, fraud indicators, and a fraud-ring check;
- the blind arbiter with five rules, a citation validator, and a counterfactual explanation;
- a fixed pipeline with per-step timeouts, extractors running in parallel, and per-step traces;
- a command line interface and a Streamlit review portal with a claim page (evidence graph, counterfactual,
  reviewer approve / override with a mandatory reason), an evaluation dashboard and a web front-end;
- a settlement letter from a template, in English and French;
- a frozen held-out evaluation set, the evaluation script and an attack benchmark (sections 7 to 12).

Specified in `docs/decisions.md` but **not built** (so not part of any result below): the claim-type router (D26), the HTTP
API and the local-model rewrite of the letter (D32, D34). A detector on real photos exists only as an experiment, off by
default, and no decision rule reads its output (D60, section 8). Hybrid retrieval with
embeddings was tried on the development claims and not kept (D47).

## Results on the four development cases

The synthetic pack of the challenge contains four labelled claims. They are our *development* cases, not a held-out
test, so the table shows that the system behaves as specified, not how well it generalises. Source:
`results/CLM-SYN-00X.json`, `data/synthetic-dataset/expected-results.json`.

| Claim | Scenario | Expected | Obtained | Cited | Confidence | Fraud score |
| --- | --- | --- | --- | --- | --- | --- |
| CLM-SYN-001 | covered collision, complete file | `covered` / `automatic` | `covered` / `automatic`, eligible 1850 - 300 = **1550 EUR** | C-01, C-05, `ev-form-incident-date`, `ev-pdf-estimate-amount`, `ev-policy-deductible` | 0.99 | 0.00 |
| CLM-SYN-002 | repair estimate missing | `undetermined` / `human_review` (C-03) | `undetermined` / `human_review` | C-03, `ev-validation-missing-estimate` | 1.00 | 0.00 |
| CLM-SYN-003 | amount and date contradictions | `undetermined` / `fraud_review` (C-01, C-04) | `undetermined` / `fraud_review` | C-01, C-04 and the four evidences behind the two issues | 0.99 | 0.80 |
| CLM-SYN-004 | mechanical failure, excluded | `not_covered` / `automatic` (C-02) | `not_covered` / `automatic` | C-02, `ev-form-incident-type`, `ev-policy-coverage` | 1.00 | 0.80 |

Decision and route match the expected values on **4 of 4** development cases.

Two points are reported honestly rather than hidden:

- **CLM-SYN-004 is a fraud false positive** against its label `low` (decision D10). Its repair estimate is the same
  file as CLM-SYN-001's, so it contradicts the declared amount (3100 vs 1850 EUR) and the declared date, and the
  indicators score 0.80. The decision stays `not_covered` because the exclusion rule runs before the fraud rule.
- **The organizers' sample claim** (`data/sample-claim/claim.json`) has no incident type and uses a policy that is not
  in the policy file. It is sent to `human_review` (`invalid_input`, `extraction_failed`). We keep it as our
  *degraded case* (see "Known limits" in `docs/decisions.md`).

## Human in the loop

The review portal lists the claims the system sent to a human. A reviewer can approve the outcome, or override it with
a mandatory reason; the override must change the decision or the route. Both the system's decision and the human one
are stored, and the arbiter is never modified by a review.
