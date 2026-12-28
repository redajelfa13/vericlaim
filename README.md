# VeriClaim

[![CI](https://github.com/redajelfa13/vericlaim/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/redajelfa13/vericlaim/actions/workflows/ci.yml)

VeriClaim reads a car-insurance claim (the claim form, a photo, the voice statement and the repair estimate) and drafts a decision that cites each piece of evidence it rests on. When the sources disagree, or the claimant is linked to past claims, it sends the file to a person instead of guessing.

> **Prototype with synthetic data. Every decision is a draft for a human to review.** Prototype, not a real insurance decision: every claim, person and document here is invented. No API key, no cloud: everything runs locally on a CPU.

**Live site:** https://redajelfa13.github.io/vericlaim/ (the Attack lab there replays stored results of the real pipeline; run the repository locally for live attacks).

| Claims desk | One claim, traced to its sources | Rules vs LLM vs detector |
| --- | --- | --- |
| ![Claims desk with the fraud-ring claim selected](docs/media/screen-claims.jpg) | ![Claim CLM-DEMO-RING: the 3D car marks where each source places the damage](docs/media/screen-claim.jpg) | ![Results page comparing the rules engine and the local LLM](docs/media/screen-results.jpg) |

![One claim end to end: the fraud-ring claim CLM-DEMO-RING, from the claims desk to its decision and the trail back to each source line](docs/media/claim-end-to-end.gif)

**Video:** [30-second tour](docs/media/vericlaim-demo.mp4) (Home, Claims, one claim, Rings, Results, Attack lab; no sound, synthetic claims only).

## Key numbers (honest version)

**v2: 125 new synthetic claims.** The unchanged rules engine against a small local LLM (`qwen2.5:7b-instruct`, zero-shot). The claims were written by an AI assistant and frozen before either system ran on them. They are not real insurance data.

| 125 new claims | Rules engine | Local LLM | Better |
| --- | --- | --- | --- |
| Decisions correct | **64.0 %** | 46.4 % | rules |
| Routes correct | 50.4 % | **64.8 %** | LLM |
| Fraud recall @0.5, the official threshold (27 positives) | 0 % | **22.2 %** | LLM |

**Where the LLM did better:** it routes more claims correctly, and it finds some fraud at the official threshold where the rules' score finds none. It reads an estimate whatever its wording; the rules' estimate reader misses new wording. The rules' 50.4 % route accuracy is also below always answering the most frequent route (59.2 %).

**Where the rules did better:** decisions overall, and claims where something needed to decide is missing: the LLM never asks for human review. At a 0.3 threshold the rules' fraud recall is 37.0 %, against 22.2 % for the LLM.

**Real-photo damage detector** (optional, off by default, no LLM involved): retraining raised YOLO mAP50 from **0.168** to **0.471** on the same 2,322 test photos.

Method, causes and limits: [evaluation v2](docs/EVALUATION_V2.md), [full table](#results-v2-125-synthetic-claims-with-new-wording). The first version's results, on a smaller set, are [further down](#first-version-56-synthetic-claims-small-set).

**Fraud rings:** second ring set (42 history claims written and labelled by the team (Reda Jelfa, Marwa Hanini), run once; written by the team, separately from the dev claims, but by the same people who wrote the rules, so it is not fully independent) **precision 57.1 %, recall 66.7 %**; dev set (written by the rules author) 100 % / 100 %, not an independent result. Details and limits: [model card](docs/MODEL_CARD.md), [first-version results](#first-version-56-synthetic-claims-small-set).

**What "photo" means here:** synthetic drawing: damage measured from the shapes, side read from the drawing's caption. Real photos: optional experimental YOLO detector (mAP50 0.47 on test photos), off by default (see [docs/MODEL_CARD.md](docs/MODEL_CARD.md)).

**Voice note:** read from its transcript file by default. Whisper speech-to-text is optional (tested on 2 synthetic French clips, WER 0.29).

## Team

Built by **Reda Jelfa** and **Marwa Hanini** for the AXA HackShield Graduate Hackathon 2026, Data & AI track, on the starter kit (problem statement, exchange contracts, synthetic data) provided by AXA GBS Morocco.

- **Reda Jelfa**: reasoning side and the web demo: consistency, fraud indicators, blind arbiter, pipeline orchestration, review portal, photo and voice steps, the scroll-story landing page and claim file, static-site publishing, optional OCR and YOLO experiments, honest-metrics clean-up.
- **Marwa Hanini**: data and evaluation side: claim form, estimate and PDF extractors, evidence store, synthetic data generation, the held-out set, the second ring set (with Reda), evaluation script, attack benchmark, dashboard, report PDF and CI.

## Quick start

```bash
git clone https://github.com/redajelfa13/vericlaim.git && cd vericlaim
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && pip install -e .   # Windows: see below
python scripts/serve_web.py   # demo at http://localhost:8000   (tests: python -m pytest -q)
```

## What it does

VeriClaim turns an auto insurance claim file into a verifiable decision: it validates the claim, reads the
claim form, the repair estimate, the photo (a drawing) and the voice note, retrieves the contract clauses, computes explainable fraud indicators and
lets a **blind arbiter** (deterministic rules that only see the EvidenceStore, never the raw files) decide:
`covered`, `not_covered` or `undetermined`, routed to `automatic`, `human_review` or `fraud_review`.
Every decision cites the evidences it rests on.

## Run the demo (details)

```bash
python scripts/serve_web.py      # then open http://localhost:8000
# no install: the static demo can be published on GitHub Pages (docs/GITHUB_PAGES.md); its Attack lab replays stored results
```

It opens on a **scroll story** (landing page, 3D car): scroll down to follow one claim from four contradicting
sources to a fraud-ring flag and a "fraud review" stamp, then press **Open the claims desk** to enter the app: claims,
the claim file with its trail from decision to source line, a 3D rings explorer, results, impact and the Attack lab.
Same command on Linux and Windows (after the install below). With reduced motion set in your system, the story is a static page.

**Linux:** `python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && pip install -e . && python scripts/serve_web.py`
**Windows (PowerShell):** `py -3.11 -m venv venv; venv\Scripts\activate; pip install -r requirements.txt; pip install -e .; python scripts\serve_web.py`

Rebuild everything that can be rebuilt (dev only): `scripts/reproduce.sh` (Linux) or `scripts\reproduce.ps1` (Windows).
Check the code: `make check`, `scripts/check.sh` or `scripts\check.ps1` (ruff, mypy, tests, coverage). Documents for the jury:
[executive summary](docs/report/executive-summary.md), [model card](docs/MODEL_CARD.md), [data card](docs/DATA_CARD.md),
[decisions](docs/decisions.md), [third-party credits](docs/THIRD_PARTY.md).

## Install

You need **Python 3.11 or newer** and `git`. Run the commands from the repository root.

**Linux / macOS**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

**Windows** (PowerShell or cmd)

```bat
py -3.11 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

`py -3.11` asks the Windows launcher for Python 3.11, even when an older `python` comes first on the PATH; if
`python --version` already shows 3.11 or newer, `python -m venv venv` works too.
In PowerShell, if activation is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`
once in that window, then `venv\Scripts\Activate.ps1`.

## Run

**Web front-end:** `python scripts/serve_web.py`, then open http://localhost:8000 (the landing story at `#/`, then the pages: claims, claim file with a 3D car (the same concept car as the landing, with the four source zones) and the trail from decision to source line, rings explorer in 3D, results with a threshold reading aid, Attack lab that runs the real pipeline). It must be served: opening the
file directly shows a banner with this command. With `python -m http.server 8000 --directory web` everything works except the live Attack lab, which then replays the stored results. The first web demo is still at `/legacy.html`. Streamlit stays as the fallback and the place to approve or override.


```bash
python -m vericlaim.cli --all                 # the 4 synthetic claims of data/synthetic-dataset/
python -m vericlaim.cli --claim CLM-SYN-003   # one claim (the option can be repeated)
python -m vericlaim.cli --file path/to/claim.json
```

The same commands work on Linux and Windows (use `python` instead of `python3` on Windows). For each claim the
CLI prints the decision, route, confidence, eligible amount, fraud score and indicators, citations, error
states, the BM25 clause check and the **time of every step**. It writes `results/<claim_id>.json` (decision,
EvidenceStore, timings) and, for CLM-SYN-001, `results/example-decision.json` (a flat decision in the format of `docs/hackathon/RESULTS_EXPECTATIONS.md`, so without the disclaimer field that the other result files have). Use `--out DIR` to write
elsewhere and `--data DIR` to use another dataset folder (`claims.json` + `policies.json`).

| Claim | Scenario | Expected | Obtained |
| --- | --- | --- | --- |
| CLM-SYN-001 | covered collision, complete file | `covered`, `automatic`, 1850 - 300 = 1550 EUR | same |
| CLM-SYN-002 | repair estimate missing | `undetermined`, `human_review` (C-03) | same |
| CLM-SYN-003 | amount and date contradictions | `undetermined`, `fraud_review` (C-01, C-04) | same |
| CLM-SYN-004 | mechanical failure, excluded | `not_covered`, `automatic` (C-02) | same |

`data/sample-claim/claim.json` (the organizers' demo claim) has no incident type and uses a policy that is not
in `policies.json`, so it is sent to `human_review`: it is our degraded case (see `docs/decisions.md`, "Known limits").

## HTTP API and Docker

`src/vericlaim/api.py` puts the pipeline behind two endpoints. It calls `process_claim`, the same function as the CLI, so a claim gets the same decision both ways.

- `GET /health` answers `{"status": "ok", "policies": 4}`.
- `POST /audit` takes a JSON claim, or a multipart form with a `claim` field and the attachment files. It returns the decision, its fraud flags, the second opinion and the ring check.

Run it with Docker (no Python install needed):

```bash
docker compose up --build        # or: docker build -t vericlaim-api . && docker run --rm -p 8000:8000 vericlaim-api
curl http://localhost:8000/health
```

Or locally: `pip install -r requirements-api.txt`, then `uvicorn vericlaim.api:app --app-dir src --port 8000`.

Audit a claim with its files. In the form, `attachments` lists the names of the uploaded files:

```bash
curl -X POST http://localhost:8000/audit \
  -F 'claim={"claim_id": "CLM-SYN-001", "policy_id": "POL-SYN-AUTO-001", "incident": {"date": "2026-11-17", "type": "collision", "description": "Lateral impact while parking."}, "estimated_amount_eur": 1850, "attachments": ["damage-left-side.svg", "repair-estimate.txt"], "reported_by": "policyholder"}' \
  -F files=@data/sample-claim/damage-left-side.svg \
  -F files=@data/sample-claim/repair-estimate.txt
```

This answers `covered`, `automatic`, 1550 EUR eligible. A claim sent as plain JSON with no files goes to a person, because its estimate and photos are missing.

The image (224 MB, `python:3.13-slim`) runs as a non-root user. It holds the code, the synthetic policies and contract, the synthetic claim history for the ring check, and the small fraud-model coefficients file (`reports/fraud_model_weights.json`). Uploads go to a temporary folder that is deleted after each call.

Not included:
- **Model weights.** The YOLO photo model (`best.pt`) and the Whisper models are not in the image or in git. To use them, put them in `./models`, which `docker-compose.yml` mounts read-only at `/models`. Then build with `--build-arg EXTRA_REQUIREMENTS=requirements-vision.txt` and set the model's own flag.
- **VehiDE.** No VehiDE image or weight trained on it is included. Check its licence before you share anything trained on it.
- **Security for real data.** The API has no login, no HTTPS and no rate limit. Run it on synthetic data only.

## Demo (Streamlit)

```bash
streamlit run app/streamlit_app.py
```

The demo also starts when the package is not installed with `pip install -e .`. Open the address printed in the terminal (usually http://localhost:8501). The **Review portal** page lists the claims
the system sent to a human (`human_review`, `fraud_review`). The **claim file** page (sidebar) shows, for one claim:
the decision, the fraud indicators, what would change the decision (counterfactual), the **evidence graph**
(decision, rule, evidence, source line; click a citation to follow it back to the raw line) and a reviewer panel:
approve, or override with a mandatory reason. Reviews are saved in `local/reviews.sqlite` (git-ignored; set
`VERICLAIM_REVIEW_DB` to use another file). The disclaimer is shown on every page.

## Web demo (static page)

A read-only presentation of the same results: claim list, claim file with the evidence trail (decision, rule,
evidence, source line), results (dev vs held-out, fraud, time and cost, robustness). No extra dependency; it shows
only what `results/` and `reports/` contain.

```bash
python scripts/export_web_data.py
python scripts/serve_web.py
```

Then open http://localhost:8000. `web/index.html` needs this local server (opened from disk it only shows a banner
with the command); only the first demo, `web/legacy.html`, also opens directly from disk. To approve or override a
decision, use the Streamlit portal above.

## Test

```bash
pytest -q                          # quick run: skips the few tests marked slow (animated browser walks, speech-to-text)
pytest -q -m "slow or not slow"    # everything, as the CI does
```

The tests run the real extractors, the arbiter and the CLI on the 4 synthetic claims, plus perturbations
(removed estimate, changed date, unreadable PDF, invented citation).

### Voice statements (optional)

A claim can list a `.wav` voice statement. **Voice note: read from its transcript file by default. Whisper speech-to-text is optional
(tested on 2 synthetic French clips, WER 0.29).** The pipeline reads the transcript text file next to the audio
(`statement.txt`); `python -m vericlaim.cli --data data/dev-audio --all --asr whisper` transcribes the audio with
faster-whisper (the model is downloaded once, then it runs offline on the CPU). To rebuild the audio dev set and measure
the word error rate: `python scripts/generate_statements.py` then `python scripts/audio_wer.py`
(needs the OS speech voice: `espeak-ng` on Linux, built in on Windows).

**Moroccan Darija (optional, off by default).** `--asr whisper-darija` (or `VERICLAIM_ASR=whisper-darija`) runs
`ychafiqui/whisper-small-darija` (Apache-2.0), converted for faster-whisper, from `VERICLAIM_DARIJA_MODEL` (default
`~/vericlaim-models/ct2/darija`). The model is not in the repository; create it with
`python scripts/convert_darija_model.py ychafiqui/whisper-small-darija darija` (needs `transformers`). Without the model the
claim falls back to the transcript file, and decisions stay the same.

The numbers below come from the real recorded speech of DarijaCS-Prism (357 clips, CC BY 4.0; see
`docs/plans/whisper-darija.md` and `reports/darija_asr.json`):
- the word error rate goes from 80.9 % with stock Whisper small to 54.4 % with this model;
- stock Whisper medium scores 73.8 %;
- on the CPU in int8, the model runs about 4 times faster than real time.

What this does not cover:
- in a voice statement the rules read the sides of the car in French, English, Darija and Arabic, with simple negations
  ("machi lisr"; word list and limits in D63). Dates are read only as numbers or with French or English month names. Amounts
  are compared only in euros; an amount in dirhams is noted but never compared. So a Darija transcript still gives little
  beyond the sides;
- nothing has been measured on real claim calls.

The 24 synthetic Darija statements in `data/darija_v1/` are hand-written sentences with no real person in them.
Their audio comes from `facebook/mms-tts-ara`, which is licensed CC BY-NC 4.0 (non-commercial), so it stays on your
machine: `.gitignore` keeps every audio file in that folder out of git. To rebuild the audio, run
`python scripts/generate_darija_statements.py`. On the CPU it gives the same files every time, and
`data/darija_v1/AUDIO.sha256` lists their hashes so you can check.

Scanned (image-only) PDF estimates are read by OCR only on request. To enable it: `pip install -r requirements-ocr.txt`, then `python -m vericlaim.cli --all --ocr` (or `VERICLAIM_OCR=1`). Without the install, `--ocr` reports the scan as `low_quality` (a person looks) and nothing else changes. It uses `rapidocr-onnxruntime` (pinned in `requirements-ocr.txt`), lowers the confidence of what it reads (at most 0.85) and refuses what it cannot read; see D57 and `reports/ocr_metrics.json`.

Two opt-in settings came from the OCR work (`docs/plans/ocr.md`, `reports/ocr_v1.json`). Both are off by default, and with them off every dev claim keeps its decision.
- `VERICLAIM_ESTIMATE_LABELS=extended` reads more estimate labels: `Net à payer`, `Total TTC` with no colon, `Grand total incl. tax`, `Issued on`, `Le 18 novembre 2026`, `Area to repair - ...`, and Arabic labels.
- `VERICLAIM_OCR_ENGINE=doctr` reads scans with docTR (`pip install python-doctr==1.2.0`, Apache-2.0). It falls back to RapidOCR when docTR is missing.

On 60 synthetic invoices that I rendered and damaged like scans (not real scans), docTR with the extended labels read 90 % of the held-out totals and 100 % of the dates. RapidOCR as it is today read 17 % of totals and 23 % of dates. With the extended labels, val_v2 route accuracy goes from 50.4 % to 74.4 %. That figure is not independent: I knew val_v2's labels when I chose them.

### Report PDF

The submitted PDF, `reports/VeriClaim_report.pdf`, is committed in this repository. It is built with LaTeX from `docs/report/*.md`, in section order:
`python scripts/build_report_latex.py --out reports/VeriClaim_report.pdf` (needs [pandoc](https://pandoc.org) 3 and [tectonic](https://tectonic-typesetting.github.io)).
Without LaTeX, `python scripts/build_report.py` writes the same content to the same file with a simpler layout (only `requirements.txt` needed).
In both, mermaid diagrams are drawn as images and measured tables are read from `reports/`.

## Fraud-ring check

A claim can carry optional identifiers (`phone`, `plate`, `witness`, `bank_account`, `address`, `garage`; see D44). They are
hashed as soon as the claim is read, then compared with the insurer's 200 synthetic past claims in `data/history/`
(pseudonyms only). A **ring** is a cluster of at least 3 claims, every pair sharing at least 2 identifier types including a strong one (bank account, witness or plate): it adds
a fraud *indicator* of 0.5 (`ev-network-ring`, "indicator, not proof") and the claim goes to `fraud_review`. A shared
garage, a single shared identifier, or an address and a phone alone (a household) is context only. The demo claim `CLM-DEMO-RING` (declared right side, photo
left, voice with another day, same phone and bank account as 3 past claims):

```bash
python -m vericlaim.cli --data data/demo-ring --all --explain
python scripts/evaluate_rings.py                       # dev ring precision and recall -> reports/ring_metrics.json
python scripts/export_neo4j.py                         # optional Neo4j Browser view -> reports/fraud_ring.cypher
python scripts/generate_history.py                     # rebuild data/history and data/demo-ring (seed 42)
```

The portal shows the demo claim with `VERICLAIM_DATA=data/demo-ring streamlit run app/streamlit_app.py` (Windows
PowerShell: `$env:VERICLAIM_DATA="data/demo-ring"` first); the claim page draws the ring. **Second ring set** (42 history claims written and labelled by the team (Reda Jelfa, Marwa Hanini), run once, `reports/ring_metrics_independent.json`; written by the team, separately from the dev claims, but by the same people who wrote the rules, so it is not fully independent): **precision 57.1 %, recall 66.7 %**. **Dev set**
(200 history claims written by the rules author, `reports/ring_metrics.json`): precision 100 %, recall 100 % (before the household refinement it was 76.9 % / 100 % with 3 false positives
from one household decoy); this is not an independent result. Limits: `docs/decisions.md`, "Known limits".

## Architecture

The pipeline is a fixed graph written in plain Python; no language model decides which step runs. Specialist steps
write structured **evidences** into an **EvidenceStore**, and a **blind arbiter** (five deterministic rules) decides
from the store alone. Every citation is checked against the store, and doubt goes to a human.

```mermaid
flowchart TD
    A["Claim file<br/>claim JSON + attachments"] --> V["1 validation"]
    V --> F["2a form and policy"]
    V --> E["2b repair estimate<br/>.txt or text PDF, optional OCR"]
    V --> PH["2c photo<br/>SVG drawing: damage from shapes, side from caption<br/>optional YOLO on real photos, off by default"]
    V --> VO["2d voice note<br/>transcript file by default<br/>optional Whisper"]
    V --> RG["2e fraud-ring check<br/>hashed identifiers vs claim history"]
    K["2f contract clauses<br/>(BM25)"]
    F --> EV["Evidences"]
    E --> EV
    PH --> EV
    VO --> EV
    RG --> EV
    K --> EV
    V --> EV
    EV --> S[("EvidenceStore<br/>+ consistency + fraud indicators")]
    subgraph BLIND["Blind zone: only the EvidenceStore is visible"]
        S --> AR["3 arbiter: 5 rules"]
        AR --> CC["4 citation check"]
    end
    CC --> D["Decision + citations + confidence"]
    D --> P["Review portal: approve or override"]
```

Details, the arbiter rules and the error states are in
[docs/report/03-architecture-and-workflow.md](docs/report/03-architecture-and-workflow.md); the choices behind them
are in [docs/decisions.md](docs/decisions.md).

## Where things are

| Path | Content |
| --- | --- |
| `src/vericlaim/` | the pipeline: `validation`, `extractors/` (form, estimate), `network` and `pseudonym` (fraud rings), `contract_rag`, `consistency`, `fraud`, `evidence_store`, `arbiter`, `counterfactual`, `pipeline`, `cli`; the portal: `portal_ui`, `evidence_graph`, `review_store`, `cases` |
| `app/` | the Streamlit pages (`streamlit_app.py`, `pages/claim_file.py`) |
| `tests/` | pytest tests, including end-to-end tests |
| `results/` | decisions written by the CLI |
| `docs/PIPELINE.md` | approach and architecture |
| `docs/decisions.md` | technical choices (D1...), specification, known limits |

## Results v2 (125 synthetic claims with new wording)

A second set (`data/val_v2/`), frozen before either system ran on it, to compare the unchanged rules engine with a small local LLM (`qwen2.5:7b-instruct`, zero-shot). Synthetic claims, written by an AI assistant: not real insurance data.

| Metric (v2) | rules engine | local LLM | most frequent answer |
| --- | --- | --- | --- |
| Decision accuracy (125) | 64.0 % | 46.4 % | 40.8 % |
| Route accuracy (125) | 50.4 % | 64.8 % | 59.2 % |
| Decision, estimate with the old wording (51) | 86.3 % | 54.9 % | |
| Decision, estimate with new wording (61) | 37.7 % | 49.2 % | |
| Fraud recall @0.5 (27 positives) | 0 % | 22.2 % | |
| Fraud recall @0.3 | 37.0 % | 22.2 % | |
| Mean latency | 4.8 ms (CPU) | 566 ms (laptop GPU) | |

Method, examples, causes and limits: [docs/EVALUATION_V2.md](docs/EVALUATION_V2.md). Sources: `reports/eval_v2.json`, `reports/eval_v2_llm.json`.

## First version: 56 synthetic claims, small set

**Rules engine evaluated on 56 frozen synthetic claims** (baseline v1, run once; 16 hand-labelled, 40 generated). Their wording matches the data the rules were written against, which is why v2 is far lower. Read these four together: decision accuracy 100.0 %, route accuracy 94.6 %, fraud F1 @0.3 88.9 % (reported only, the official threshold is 0.5) and fraud recall @0.5 only 16.7 %. A perfect decision score on claims whose rules and labels come from the team is not a claim about real insurance data.

Measured by `python scripts/evaluate.py --held-out` (`reports/metrics.json`). No rule or threshold was changed after seeing these numbers. The 4 dev cases are the design set and are shown apart.

| Metric | dev (4) | held-out (56) |
| --- | --- | --- |
| Decision accuracy | 100.0 % | 100.0 % |
| Route accuracy | 100.0 % | 94.6 % |
| Human-review rate (obtained / expected) | 50.0 / 50.0 % | 53.6 / 53.6 % |
| Uncited / invalid citations | 0 % / 0 % | 0 % / 0 % |
| Fraud P / R / F1 @0.5 (official threshold) | 50.0 / 100.0 / 66.7 % | 100.0 / **16.7** / 28.6 % |
| Fraud F1 @0.3 | 66.7 % | 88.9 % (reported only, threshold not changed) |
| `fraud_review` routing P / R | 100 / 100 % | 75.0 / 75.0 % |
| Latency mean / p95 (ms) | 2.8 / 3.7 | 4.2 / 4.7 |
| Cost per claim | 0 API calls, 0 EUR | 0 API calls, 0 EUR |

**Fraud limit:** at 0.5 the score finds only 2 of 12 high-risk claims; the routing finds 9 of 12 through the consistency rule. Next step: calibrate the threshold on a separate validation set. Details by group (hand-labelled, generated), latency and cost: `docs/decisions.md`, "Results".
