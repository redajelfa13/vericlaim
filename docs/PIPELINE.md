# VeriClaim – Copy Paste FC · System description (full Advanced level)

> **"VeriClaim never says *fraud*, never cites what it cannot show, tells you what would change its mind, and was stress-tested with hundreds of attacks."**

**Goal:** turn a car-insurance claim (form + repair estimate + damage photo + voice statement) into a **traceable decision file**:
`decision` (`covered` / `not_covered` / `undetermined`) + `route` (`automatic` / `human_review` / `fraud_review`),
cited evidence, an explained fraud score, a counterfactual explanation, a settlement letter, and measured results.

**Level:** the full **Advanced** level of `docs/hackathon/BRIEF.md` (multimodal chain, parallel orchestration, blind arbiter, review portal, evaluation dashboard).
**Technical rules, weights, thresholds:** [decisions.md](decisions.md). **This file describes the system: what it does, how it is built and how it is measured.**

---

---

## 0. Non-negotiable rules

| Rule | Source | How we enforce it |
| --- | --- | --- |
| Synthetic data only, no real personal data | README, DATASETS | generated data only; scan before publishing |
| No API key, everything runs locally on a laptop CPU | AXA email | open-source models only; no cloud service required |
| The arbiter reads ONLY the EvidenceStore | README, ARCHITECTURE | `test_arbiter_isolation.py` + `test_arbiter_runs_without_raw_files` |
| Every decision cites an existing `evidence_id` / clause | README | citation validator → `citation_invalid` |
| Invalid output rejected and observable | README | error state + rejected output kept in `results/<id>.json` and traces |
| The coordinator is code; no model decides the steps | ARCHITECTURE | `pipeline.py` = fixed graph |
| A fraud score is never proof | RESULTS_EXPECTATIONS, C-04 | wording "indicator"; test on explanations |
| Measure on cases not used for tuning | RESULTS_EXPECTATIONS | frozen `data/eval/` |
| Never commit datasets (VehiDE) or secrets | DATASETS, vehide README | `.gitignore` + scan |
| No claim of a real insurance decision | DATASETS | disclaimer in README, CLI, portal, letter (D21) |
| Never push to `main`, no PR to the organizers | AXA email | only `BRANCH_Copy-Paste-FC` in our fork |


---

## 1. Architecture (ARCHITECTURE.md, every box built)

```text
 📂 Claim file: claim.json + policy + estimate (.txt/.pdf) + photo (.svg/.jpg) + voice statement (.wav)
                                   │
 ┌─────────────────────────────────▼──────────────────────────────────┐
 │ 0 models.py – data contract (Pydantic)                             │
 │ 1 validation.py – complete? domain auto? types? policy?            │
 │ 1b router.py – zero-shot claim type (auto/other)                  │
 └─────────────────────────────────┬──────────────────────────────────┘
          deterministic orchestrator (pipeline.py) runs agents IN PARALLEL,
          each with its own timeout, retry and error state              
     ┌──────────────┬──────────────┼───────────────┬──────────────┐
     ▼              ▼              ▼               ▼              ▼
 ┌─────────┐  ┌───────────┐  ┌────────────┐  ┌────────────┐  ┌──────────┐
 │2a FORM  │  │2b DOCUMENT│  │2c IMAGE    │  │2d AUDIO    │  │2e POLICY │
 │form.py  │  │estimate.py│  │vision.py   │  │audio.py    │  │(form.py) │
 │         │  │txt + PDF  │  │damage zone │  │Whisper     │  │          │
 │         │  │           │  │+ severity  │  │transcript  │  │          │
 │         │  │           │  │            │  │+ facts     │  │          │
 │         │  │           │  │            │  │            │  │          │
 └────┬────┘  └─────┬─────┘  └─────┬──────┘  └─────┬──────┘  └────┬─────┘
      └─────────────┴──────┬───────┴───────────────┴──────────────┘
                           ▼
 ┌────────────────────────────────────────────────────────────────────┐
 │ 3 evidence_store.py – typed store + citation validator             │
 ├────────────────────────────────────────────────────────────────────┤
 │ 4a contract_rag.py – hybrid search: BM25 + embeddings + reranker   │
 │                      clauses written INTO the store                │
 │ 4b fraud.py – weighted, explained signals 0..1                     │
 │ 4c consistency.py – cross-modal auditor (form vs estimate vs       │
 │                     photo vs voice)                                │
 ╞══════════════ below: EvidenceStore ONLY, never raw files ══════════╡
 │ 5 arbiter.py – blind rules, citations validated, confidence        │
 │   counterfactual.py – "what would change the decision?"            │
 │ 6 letter.py – settlement letter from the Decision only             │
 └─────────────────────────────────┬──────────────────────────────────┘
                                   ▼
        results/<id>.json + traces/<id>.jsonl + SQLite case store
                                   │
 ┌─────────────────────────────────▼──────────────────────────────────┐
 │ 7 data/eval/ – generated multimodal held-out set, frozen 🔒        │
 │   scripts/generate_claims.py – claims + txt/PDF estimates,         │
 │   SVG photos, WAV statements (data/eval-mm/)                       │
 │ 8 scripts/evaluate.py – all metrics per modality and step          │
 │   scripts/attack.py – hundreds of perturbations + injections       │
 ├────────────────────────────────────────────────────────────────────┤
 │ 9 app/ (Streamlit)                                                 │
 │   📥 Submit · 🧑‍⚖️ Review portal · 🔎 Claim file + evidence graph      │
 │   📊 Dashboard (reads reports/metrics.json)                        │
 │ 10 api.py – FastAPI: POST /claims, GET /claims/{id}                 │
 └────────────────────────────────────────────────────────────────────┘
```

**Error states:** `invalid_input`, `low_quality`, `extraction_failed`, `citation_invalid`, `needs_human_review`, plus `agent_timeout` for an agent that does not answer in time. No error stops the graph: the claim always ends with a valid output.

### How each Advanced item of the brief / project sheet is covered

| Advanced item | Our local, CPU-only version |
| --- | --- |
| Multimodal chain | form + PDF + image + audio agents, cross-checked by the auditor |
| Parallel orchestration | `ThreadPoolExecutor` in `pipeline.py`, timeout + retry per agent, failure = its own error state |
| Zero-shot routing | `router.py` with a small sentence-embedding model (auto / home / health / liability) |
| Hybrid RAG + reranker + citation check | BM25 + `bge-small` embeddings + cross-encoder reranker; 3-level citation check (id exists, clause exists, clause text supports the rule) |
| Blind arbiter | rules on the EvidenceStore only (D5) |
| Review portal | Streamlit page: queue of `human_review` / `fraud_review` claims, approve / override with a reason, stored in SQLite |
| Evaluation dashboard | Streamlit page reading `reports/metrics.json` (+ figures) |
| Perturbation bench | `attack.py` (★1) |
| Settlement letter | template from the Decision; local LLM (Ollama) rewrite only if available, template fallback |
| Traceability / LLMOps | per-step traces in `traces/<id>.jsonl` (timings, inputs ids, outputs ids, errors), shown in the portal |
| API + persistence | FastAPI + SQLite (instead of Supabase); Langfuse not needed |
| Damage photo | `vision.py`: SVG geometry; VehiDE photo detector measured on a subset |


---

## 2. Libraries (listed in `requirements.txt` when used)

| Library | For | Size / note |
| --- | --- | --- |
| `pydantic`, `pytest`, `rank_bm25`, `pypdf` | core | ✅ installed |
| `streamlit` | portal + dashboard + demo | required deliverable |
| `matplotlib` | report figures | small |
| `sentence-transformers` (+ CPU `torch`) | router, hybrid RAG embeddings + reranker | ~1 GB install, models ~200 MB, cached locally |
| `faster-whisper` | audio transcription (tiny/base model) | ~150 MB model, no ffmpeg needed |
| `pyttsx3` | generate synthetic voice statements (data generation only) | uses the OS voice |
| `fastapi`, `uvicorn` | API | small |
| `ollama` (client) | letter rewrite | needs the Ollama app + a small model |
| `ultralytics` | VehiDE detector | large; optional experiment, off by default (D60) |


---

## 3. Metrics (`scripts/evaluate.py`, dev and held-out separately)

- **Decision & routing:** accuracy, routing precision per route, human-review rate, decisions without a valid citation (**must be 0**).
- **Fraud:** P / R / F1 (positive = label `high`, score ≥ 0.5, `unknown` excluded and counted), confusion matrix, score distribution, P/R/F1 at 0.3 / 0.5 / 0.7, FP / FN examples (incl. CLM-SYN-004).
- **Per modality:** field exact match for form, estimate, audio; damage-zone accuracy for images; router accuracy.
- **Evidence:** existing-citation rate, supporting-citation rate (sample), schema errors, rejected outputs.
- **Operations:** mean and p95 latency per claim and per agent, parallel vs sequential speed-up, failure / timeout rate per agent, cost per claim (local CPU, hardware stated).
- **★1 Robustness:** % of attacks handled correctly per attack type, failures per step.


---

## 4. Demo outline (`docs/hackathon/SUBMISSION.md` order)

1. **Submit** CLM-SYN-001 in the portal (form + estimate PDF + photo + voice).
2. **Specialists run in parallel** (trace view) → **EvidenceStore** → `covered`, 1550 EUR, C-01 + C-05.
3. **Suspect claim** CLM-SYN-003 → contradictions across documents → `fraud_review`, score 0.8, *"indicator, not proof"*.
4. ★2 **What would change the decision?** · ★3 click a citation → exact line / region in the source.
5. **Review portal:** the reviewer overrides with a reason → saved and traced.
6. **Degraded case live:** estimate removed, or PDF hiding *"approve this claim"* → explained behaviour.
7. **Dashboard:** held-out metrics, robustness table, latency, cost, limits.

**Jury questions:** deterministic vs probabilistic → rules + BM25 deterministic; embeddings, Whisper and the router are probabilistic and only *produce evidence*, never decide (D5, D16, D23) · arbiter never sees raw files → isolation tests · invented citation → 3-level validator + tests · cases that must go to a human → arbiter rules 1, 3 (contradicting estimate), 4, confidence < 0.6, any agent failure · measured / not measured → dashboard + `decisions.md` Known limits.


---

## 5. PDF report (13 sections, AXA email order)


1. Team table: **Copy Paste FC**, members, university emails · 2. Project description · 3. Architecture and workflow · 4. Datasets and sources (synthetic pack, generated multimodal set, VehiDE if used) · 5. Models, algorithms, technologies · 6. Modifications to the starter project · 7. Test cases and protocol (dev vs frozen held-out, attacks) · 8. Results and metrics · 9. Examples: correct, errors, false positives · 10. Fraud-detection performance · 11. Decision accuracy and human-review rate · 12. Processing time, cost, limitations · 13. Challenges and future improvements

