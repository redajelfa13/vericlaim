# VeriClaim - team Copy Paste FC

> **Prototype, not a real insurance decision.** All claim data is synthetic.

VeriClaim turns an auto insurance claim file into a verifiable decision: it validates the claim, reads the
claim form and the repair estimate, retrieves the contract clauses, computes explainable fraud indicators and
lets a **blind arbiter** (deterministic rules that only see the EvidenceStore, never the raw files) decide:
`covered`, `not_covered` or `undetermined`, routed to `automatic`, `human_review` or `fraud_review`.
Every decision cites the evidences it rests on. No API key and no cloud: everything runs locally on a CPU.

**What "photo" means here:** synthetic drawing: damage measured from the shapes, side read from the drawing's caption. Real photos: optional YOLO detector, off by default (see [docs/MODEL_CARD.md](docs/MODEL_CARD.md)).

**Live demo (static replay):** https://haninimarwa.github.io/HackShield-Graduate-Hackathon-2026-Data-AI-Challenge/ (the Attack lab replays stored results of the real pipeline; run the repository locally for live attacks).

**Video:** [Watch the 2-min demo](https://haninimarwa.github.io/HackShield-Graduate-Hackathon-2026-Data-AI-Challenge/media/vericlaim-demo.mp4) (recorded on the live demo, no sound). The same file is in this repository: [docs/vericlaim-demo.mp4](docs/vericlaim-demo.mp4).

![Demo: the landing story, the fraud-ring claim CLM-DEMO-RING, the Attack lab](docs/demo.gif)

*A 20-second tour of the web demo (screen recording of `scripts/serve_web.py`; regenerate with `python scripts/record_demo_gif.py`).*

## Quick start: open the demo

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
Check the code: `make check`, `scripts/check.sh` or `scripts\check.ps1` (ruff, tests, coverage). Documents for the jury:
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

**Web front-end:** `python scripts/serve_web.py`, then open http://localhost:8000 (the landing story at `#/`, then the pages: claims, claim file with a 3D car (silver sedan with the four source zones) and the trail from decision to source line, rings explorer in 3D, results with a threshold reading aid, Attack lab that runs the real pipeline). It must be served: opening the
file directly shows a banner with this command. With `python -m http.server 8000 --directory web` everything works except the live Attack lab, which then replays the stored results. The first web demo is still at `/legacy.html`. Streamlit stays as the fallback and the place to approve or override.


```bash
python -m vericlaim.cli --all                 # the 4 synthetic claims of data/synthetic-dataset/
python -m vericlaim.cli --claim CLM-SYN-003   # one claim (the option can be repeated)
python -m vericlaim.cli --file path/to/claim.json
```

The same commands work on Linux and Windows (use `python` instead of `python3` on Windows). For each claim the
CLI prints the decision, route, confidence, eligible amount, fraud score and indicators, citations, error
states, the BM25 clause check and the **time of every step**. It writes `results/<claim_id>.json` (decision,
EvidenceStore, timings) and, for CLM-SYN-001, `results/example-decision.json` (a flat decision in the format of `RESULTS_EXPECTATIONS.md`, so without the disclaimer field that the other result files have). Use `--out DIR` to write
elsewhere and `--data DIR` to use another dataset folder (`claims.json` + `policies.json`).

| Claim | Scenario | Expected | Obtained |
| --- | --- | --- | --- |
| CLM-SYN-001 | covered collision, complete file | `covered`, `automatic`, 1850 - 300 = 1550 EUR | same |
| CLM-SYN-002 | repair estimate missing | `undetermined`, `human_review` (C-03) | same |
| CLM-SYN-003 | amount and date contradictions | `undetermined`, `fraud_review` (C-01, C-04) | same |
| CLM-SYN-004 | mechanical failure, excluded | `not_covered`, `automatic` (C-02) | same |

`data/sample-claim/claim.json` (the organizers' demo claim) has no incident type and uses a policy that is not
in `policies.json`, so it is sent to `human_review`: it is our degraded case (see `docs/decisions.md`, "Known limits").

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
pytest -q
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

Scanned (image-only) PDF estimates are read by OCR only on request. To enable it: `pip install -r requirements-ocr.txt`, then `python -m vericlaim.cli --all --ocr` (or `VERICLAIM_OCR=1`). Without the install, `--ocr` reports the scan as `low_quality` (a person looks) and nothing else changes. It uses `rapidocr-onnxruntime` (pinned in `requirements-ocr.txt`), lowers the confidence of what it reads (at most 0.85) and refuses what it cannot read; see D57 and `reports/ocr_metrics.json`.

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
PowerShell: `$env:VERICLAIM_DATA="data/demo-ring"` first); the claim page draws the ring. **Independent set** (42 history claims written and labelled by Marwa, run once, `reports/ring_metrics_independent.json`): **precision 57.1 %, recall 66.7 %**. **Dev set**
(200 history claims written by the rules author, `reports/ring_metrics.json`): precision 100 %, recall 100 % (before the household refinement it was 76.9 % / 100 % with 3 false positives
from one household decoy); this is not an independent result. Limits: `docs/decisions.md`, "Known limits".

## Architecture

The pipeline is a fixed graph written in plain Python; no language model decides which step runs. Specialist steps
write structured **evidences** into an **EvidenceStore**, and a **blind arbiter** (five deterministic rules) decides
from the store alone. Every citation is checked against the store, and doubt goes to a human.

```mermaid
flowchart TD
    A["Claim file<br/>claim JSON + attachments"] --> V["1 validation"]
    V --> F["2a form and policy extractor"]
    V --> E["2b repair estimate extractor<br/>.txt or text PDF"]
    K["2c contract clauses<br/>(BM25)"]
    F --> EV["Evidences"]
    E --> EV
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

## Results (baseline v1, held-out run once)

**Rules engine evaluated on 56 frozen synthetic claims.** Read these four together: decision accuracy 100.0 %, route accuracy 94.6 %, fraud F1 @0.3 88.9 % (reported only, the official threshold is 0.5) and fraud recall @0.5 only 16.7 %. A perfect decision score on claims whose rules and labels come from the team is not a claim about real insurance data.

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

---

# Starter kit (AXA): VeriClaim Hackathon

VeriClaim est un prototype de tri et d'arbitrage de sinistres d'assurance. Le systeme recoit un dossier de sinistre automobile et produit une decision traceable, un score de risque de fraude et un projet de lettre.

Ce depot est le kit de depart des equipes. Il contient le sujet, le perimetre recommande, les contrats d'echange, un dossier de demonstration et la grille d'evaluation.

## Demarrage rapide

1. Lire [BRIEF.md](BRIEF.md), puis choisir un niveau d'ambition.
2. Prendre connaissance du contrat [contracts/evidence-store.schema.json](contracts/evidence-store.schema.json).
3. Executer la chaine sur [data/sample-claim](data/sample-claim/).
4. Mesurer le resultat avec [EVALUATION.md](EVALUATION.md).
5. Pour noter les equipes, suivre [EVALUATOR_GUIDE.md](EVALUATOR_GUIDE.md).
6. Completer [SUBMISSION.md](SUBMISSION.md) avant la soutenance.
7. Pour le workflow des branches et les acces directs, suivre [COLLABORATION.md](COLLABORATION.md).
8. Pour les resultats et metriques a fournir, suivre [RESULTS_EXPECTATIONS.md](RESULTS_EXPECTATIONS.md).

## Travail demande aux equipes

Construire un prototype qui transforme un dossier de sinistre automobile en decision exploitable et verifiable.

Le prototype doit au minimum :

- recevoir et valider un dossier de sinistre ;
- analyser au moins deux modalites, par exemple formulaire + image ou formulaire + document ;
- produire des conclusions structurees dans l'EvidenceStore ;
- rechercher les clauses pertinentes du contrat et citer les preuves utilisees ;
- calculer un score de risque de fraude avec des signaux explicables ;
- prendre une decision ou orienter le dossier vers une revue humaine ;
- gerer au moins un fichier manquant, une information contradictoire ou une sortie invalide ;
- fournir une demonstration, des tests et des mesures ;
- documenter les choix techniques, les limites, la latence et le cout estime.

Les equipes peuvent choisir le niveau de base, intermediaire ou avance decrit dans [BRIEF.md](BRIEF.md). Elles doivent privilegier une chaine complete et mesuree plutot qu'une couverture superficielle de toutes les modalites.

## Dataset principal recommande

Le projet recommande **VehiDE** pour l'analyse des dommages automobiles. Il contient environ 13 945 photos haute resolution et plus de 32 000 instances annotees. La page du dataset indique une licence Apache 2.0. Les instructions de telechargement reproductibles sont dans [data/vehide/README.md](data/vehide/README.md).

Les images ne sont pas incluses dans GitHub en raison de leur taille ; chaque equipe les telecharge localement.

Le pack de cas synthetiques inclut aussi des declarations, polices, clauses de contrat et resultats attendus pour tester le flux complet : [data/synthetic-dataset/README.md](data/synthetic-dataset/README.md).



## Principes non negociables

- Les donnees de demonstration sont synthetiques : ne jamais deposer de donnees personnelles reelles.
- L'arbitre ne lit que l'EvidenceStore, jamais les pieces brutes.
- Toute affirmation de decision doit citer un `evidence_id` existant.
- Une sortie invalide doit etre rejetee explicitement et rester observable.
- Les secrets restent dans un fichier `.env` local et ne sont jamais commites.

## Structure

```text
BRIEF.md                 Sujet et objectifs
ARCHITECTURE.md          Architecture cible et flux de demo
DATASETS.md              Donnees autorisees et regles de confidentialite
EVALUATION.md            Mesures et grille de notation
SUBMISSION.md            Checklist de rendu des equipes
EVALUATOR_GUIDE.md       Procedure de notation commune
contracts/               Contrats JSON de l'interface entre agents
data/sample-claim/       Dossier synthetique de demonstration
data/synthetic-dataset/  Cas, polices et contrat synthetiques
data/vehide/             Instructions pour le dataset image principal
```

## Services optionnels

Une implementation locale est acceptable. Les services suivants sont facultatifs : un fournisseur LLM, Supabase pour la persistance et Langfuse pour la tracabilite. Les equipes doivent documenter leurs choix et les limites de leur prototype.

## Licence des donnees

Chaque equipe doit verifier la licence des jeux de donnees externes utilises et l'indiquer dans sa presentation. Le dossier `data/sample-claim` est synthetique et fourni uniquement pour la demonstration.