# 5. Models, algorithms and technologies

## Rules decide, models only produce evidence

Every decision comes from explicit rules and simple statistics that can be read, tested and explained. By default
the pipeline runs **no neural model**. Three are optional and off by default: **Whisper** (`faster-whisper`, speech
recognition), **RapidOCR** (scanned PDF estimates, D57) and an experimental **YOLOv8s** (real photos, D62). They only
*produce evidence with a confidence*; they never decide (decision D23). Without Whisper, the pipeline reads the transcript
file next to the audio. This fits the constraints of the challenge: no API key, no cloud, a laptop CPU.

## Algorithms

| Purpose | Algorithm | Where | Why this choice |
| --- | --- | --- | --- |
| Read the repair estimate | Regular expressions on labelled lines (`Montant total TTC:`, `Date du devis:`, `Zone:` and the English equivalents); only labelled lines count, other text is ignored; conflicting values are not guessed | `extractors/estimate.py` | Deterministic and testable; ignores instructions hidden in a document (D15, D17) |
| Parse amounts and dates | Amount: `1850`, `1 850,00`, `1.850,50`, `1,850.50`; sign, exponent, zero and free text are rejected. Date: ISO or day-first `18/11/2026`; impossible dates and US order are refused | `parse_amount`, `parse_date` | Never guess a value that would change a decision |
| Read a PDF | `pypdf` text layer; a PDF without text is `low_quality`. Optional (off by default): RapidOCR reads a scan, then the same strict parser; evidences get confidence 0.85 at most (text 0.99) | `extractors/estimate.py`, `extractors/ocr.py` | No heavy dependency by default; a scan is flagged instead of misread, and OCR is opt-in so the measured results do not change (D15, D57) |
| Real photos (optional, off by default) | YOLOv8s trained on 10,431 VehiDE photos (GPU, 2.2 h, D62; the first one was a YOLOv8n on 300 photos): boxes of 7 damage classes; one evidence with confidence at most 0.5, read by no rule | `extractors/photo_real.py`, `scripts/yolo_v2.py` | An experiment on real photos with a stated, modest result; perception only, the arbiter never sees an image (D60) |
| Analyse a damage photo | Geometry of the synthetic SVG (red damage area over vehicle area); the side is read from the SVG text; no model | `extractors/vision.py` | Deterministic; a stand-in for real photos (D41) |
| Read a voice statement | Transcript file by default, or Whisper "small" (int8, CPU, greedy decoding); then plain rules extract the date, amount and side | `extractors/audio.py`, `extractors/whisper_asr.py` | A conflict only sends the claim to a human, never adds to the fraud score (D42, D46) |
| Find fraud rings | Cliques of at least 3 claims whose pairs all share 2 identifier types, one of them strong; pseudonymised identifiers | `network.py` | An explainable link between claims, an indicator and not proof (D44) |
| Retrieve contract clauses | **BM25 (Okapi)** over the title and text of the five clauses; lower-cased alphanumeric tokens | `contract_rag.py` | Classical, deterministic, no model download (D6) |
| Retrieval query | v1: incident type and description. v2: incident type, consistency issues (evidence ids removed) and validation states, all taken from the EvidenceStore (D38) | `build_query_v2` | Make retrieval measurable next to the rules |
| Consistency audit | Threshold rules: amount gap above 15%, estimate dated before the incident, estimate more than 60 days after | `consistency.py` | Explainable; every issue names its evidences |
| Fraud indicators | Weighted sum of indicators capped at 1.0: amount gap 0.4, estimate before the incident 0.4, late estimate 0.2 (D14), photo side conflict 0.4 (D41), fraud ring 0.5 (D44); threshold 0.5 | `fraud.py` | Explainable score; weights fixed before any held-out run |
| Decision | **Five ordered rules**, first match wins (see section 3) | `arbiter.py` | Deterministic, auditable, citations by construction (D5) |
| Confidence | Minimum confidence of the cited evidences (form and policy fields 1.0, labelled estimate lines 0.99, a clause chosen by a rule 1.0); below 0.6 an automatic decision goes to a human (D16) | `arbiter.py` | A documented heuristic, not a probability |
| Citation check | Set membership: an `ev-` id must be in the store; a `C-0X` id must be backed by a contract clause evidence (D11) | `evidence_store.py` | Rejects invented citations |
| Counterfactual | Search on a copy of the store: try the natural fixes of a form-versus-estimate contradiction (one, then two edits), recompute consistency and fraud, run the arbiter again, keep the smallest set that changes the outcome (D18) | `counterfactual.py` | Tells the reviewer what would change the decision |
| Evidence graph | Graph built from the result JSON (decision, rule, evidence, source), drawn as Graphviz DOT; raw line lookup restricted to the dataset folders | `evidence_graph.py` | Traceability down to the raw line (D19) |
| Orchestration | Fixed sequence; the extractors run in parallel in daemon threads; per-step timeout of 30 s by default; every failure becomes an error state | `pipeline.py` | The coordinator is code (D24) |

## Technologies

| Technology | Version | Used for |
| --- | --- | --- |
| Python | 3.11 or newer required; used on 3.13 (Linux) and 3.11 (Windows) | everything |
| Pydantic | 2.14.4 installed (`>=2,<3`) | data contract: Claim, Policy, Evidence, EvidenceStore, Decision |
| jsonschema | 4.26.0 installed (`>=4,<5`) | checks every EvidenceStore against `contracts/evidence-store.schema.json` |
| rank_bm25 | 0.2.2 installed (`>=0.2,<0.3`) | BM25 clause retrieval |
| pypdf | 6.21.4 installed (`>=5,<7`) | text layer of PDF estimates, and the images of a scanned PDF |
| ultralytics 8.4 (AGPL-3.0), PyTorch CPU 2.15 | optional, off by default (`requirements-vision.txt`) | the experimental real-photo detector (D60); licence in `docs/THIRD_PARTY.md` |
| rapidocr-onnxruntime | 1.2.3 (pinned), optional, off by default | OCR of scanned PDF estimates (D57) |
| faster-whisper | 1.2.1 (pinned) | optional speech recognition |
| networkx | 3.6.1 (pinned) | fraud-ring graph |
| reportlab | 5.1.3 installed (`>=4,<6`) | PDF report without LaTeX (fallback) |
| pandoc, tectonic (LaTeX) | 3.14, 0.17.0 (programs, not Python packages) | this PDF report |
| SQLite (`sqlite3`, standard library) | - | reviewer decisions of the portal |
| Streamlit | 1.68.0 (pinned) | review portal and claim page |
| pandas | 3.1.2, installed with Streamlit | tables in the portal |
| matplotlib | 3.11.2 (pinned) | evaluation figures and the diagrams of this report |
| pytest | 9.2.0 installed (`>=8`) | 781 tests in 60 files, run headless (Streamlit pages with `AppTest`) |

Everything is local and open source: no API key, no `.env` file is needed, and no data leaves the machine (the Whisper model is downloaded once, on first use). Paths use
`pathlib` and files are read as UTF-8, so the same commands work on Linux and Windows.

## Reproducibility

Results are deterministic: there is no random component in the current pipeline, so the same claim always gives the
same decision (only the timings vary). The versions above are those of the development environment; `requirements.txt`
pins the libraries marked "pinned" above and gives ranges for the others.

## Tried or planned, not in the pipeline

- Hybrid retrieval (BM25 plus a small embedding model) was measured on the development claims and **not kept**, because it
  did not beat the BM25 query (D47, section 8). The code stays as an experiment, outside the pipeline.
- The photo detector trained on a VehiDE sample (D60) is an experiment, off by default; no decision rule reads its output.
- A zero-shot claim-type router (D26) and a local-model rewrite of the letter (D34) are not built.

Such components would only add evidences with a confidence; the arbiter would stay rule-based.
