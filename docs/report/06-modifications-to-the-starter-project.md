# 6. Modifications to the starter project

The starter project is the organizers' repository at its last official commit (`0209b9e`). Every change is also
logged, one line per change, in `docs/MODIFICATIONS.md`. The comparison below comes from
`git diff --name-status 0209b9e HEAD`.

## Starter files that were modified (3)

| File | Change |
| --- | --- |
| `README.md` | An English section was added on top (summary, disclaimer, install and run for Linux and Windows, demo, test, results table of the four development claims, architecture, folder map). The organizers' text is kept below it, unchanged except that its title line became "Starter kit (AXA): VeriClaim Hackathon". |
| `.gitignore` | Rules added: `.venv/`, `venv/`, `data/vehide/*` (the VehiDE dataset is never committed; its README stays), `results/*.tmp`, `traces/`, model weights (`*.pt`, `*.pth`, `*.safetensors`, `*.onnx`, `*.bin`), notebook checkpoints, editor folders, build artefacts of `pip install -e .`, the local review database (`local/`, `*.sqlite`, `*.sqlite3`), and local assistant files. |
| `SUBMISSION.md` | The organizers' checklist, ticked for our submission, with a short note where an item needs one. |

## Starter files left untouched

The other organizer documents (`BRIEF.md`, `ARCHITECTURE.md`, `DATASETS.md`, `EVALUATION.md`, `EVALUATOR_GUIDE.md`,
`COLLABORATION.md`, `RESULTS_EXPECTATIONS.md`, `.env.example`), the JSON contract
`contracts/evidence-store.schema.json`, and everything under `data/` (sample claim, synthetic dataset, VehiDE
instructions). The code was written to fit the contract, not the other way round.

## Files added

| Area | Files | Content |
| --- | --- | --- |
| `src/vericlaim/` | 29 modules + `extractors/` (8 files) | the pipeline: data contract, validation, extractors (form, estimate, photo, voice), contract retrieval, consistency, fraud, fraud rings, a learned fraud score and a ring graph (second opinion only), text parsing (amounts, dates, negations), evidence store, arbiter, counterfactual, letter, audit log, pipeline, CLI, HTTP API, portal and report code |
| `tests/` | 63 test files + `conftest.py` | 818 tests (all pass on the development machine; a few skip without a browser, the speech model or an optional install), including end-to-end tests on the four development claims, perturbation tests and headless tests of the Streamlit pages |
| `app/` | `streamlit_app.py`, `pages/claim_file.py`, `pages/dashboard.py` | the review portal, the claim page and the evaluation dashboard |
| `web/` | `index.html`, `js/`, `css/`, `data/`, vendored libraries | the web front-end (landing story, claims, rings, results, Attack lab) |
| `data/` (new folders) | `eval/`, `eval-rings/`, `history/`, `demo-ring/`, `dev-audio/`, `dev-audio-fr/` | synthetic data we generated: held-out set, ring sets, voice statements |
| `demo/` | 4 files | small demo claims and a PDF with a hidden instruction |
| `results/` | 4 result files, `example-decision.json`, `.gitkeep` | decisions written by the CLI for the four development claims, in the format of `RESULTS_EXPECTATIONS.md` |
| `docs/` | `decisions.md`, `PIPELINE.md`, `MODIFICATIONS.md`, `MODEL_CARD.md`, `DATA_CARD.md`, `THIRD_PARTY.md`, `report/` | technical decisions D1 to D61 with their sources, system description, change log, model and data cards, third-party credits, these report sections |
| `scripts/`, `reports/` | `evaluate.py`, `attack.py`, `evaluate_rings.py`, data generators, web export, report builder; measured outputs | the evaluation script (metrics on the dev and held-out sets), the attack benchmark, the ring evaluation, and their results (`metrics.json`, `robustness.json`, figures) |
| root | `requirements.txt`, `requirements-dev.txt`, `pyproject.toml`, `Makefile`, `ci/`, `.gitattributes` | dependencies, package definition (Python 3.11 or newer) and code checks |
| `.claude/` | not in the repository (git-ignored) | local assistant files; no project code or data |

## Dependencies added

`pydantic`, `pytest`, `rank_bm25`, `pypdf`, `jsonschema`, `streamlit` (1.68.0), `matplotlib` (3.11.2),
`networkx` (3.6.1), `faster-whisper` (1.2.1) with `av` (16.1.0), `pyttsx3` (2.99), `numpy` and `reportlab`.
No API key and no external service is required.

## Where we followed or extended the starter

- **Error states**: the five of `ARCHITECTURE.md` are used as written; one was added, `agent_timeout`, for a step
  that exceeds its time limit (D24).
- **Labels**: `decision` and `route` use exactly the values of `expected-results.json` (D2).
- **Output format**: the decision JSON has the fields of the example in `RESULTS_EXPECTATIONS.md`, plus an `errors`
  list; clauses are cited as `C-0X` like in that example (D11).
- **Evidence ids**: our ids (`ev-form-incident-date`, `ev-pdf-estimate-amount`, ...) follow the pattern of the
  schema; the policy facts use their own ids (`ev-policy-coverage`) instead of the `ev-policy-collision-coverage` of the
  sample store.
- **Domain**: a claim without a `domain` field is treated as `auto` (D22), because the four synthetic claims have none.
