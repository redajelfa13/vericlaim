"""Deterministic orchestrator: runs validation -> extractors -> EvidenceStore -> RAG,
consistency, fraud -> blind arbiter, and handles error states and routing.

The control flow is plain code; no LLM decides which steps run. Steps run one after the other, except the
independent extractors (form, estimate, photo, voice and the fraud-ring check) which run in parallel.
A step that fails is recorded as an error state and the claim still ends with a valid Decision.
Each step is timed (milliseconds) so latency can be reported per step.
"""
from __future__ import annotations

import functools
import threading
import time
from functools import partial
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Optional, TypeVar

from vericlaim import network
from vericlaim.arbiter import RULES, decide_with_rule
from vericlaim.consistency import audit
from vericlaim.contract_rag import DEFAULT_CONTRACT, Clause, ClauseRetriever, build_query_v2, clause_evidence, load_clauses
from vericlaim.evidence_store import build_store, check_decision
from vericlaim.extractors.audio import extract_audio
from vericlaim.extractors.estimate import extract_estimate
from vericlaim.extractors.form import extract_form
from vericlaim.extractors.photo_real import extract_real_photo, real_photo_enabled
from vericlaim.extractors.vision import extract_photo
from vericlaim.fraud import score_fraud
from vericlaim.models import Consistency, Decision, ErrorRecord, ErrorState, EvidenceStore, Fraud, Policy
from vericlaim.second_opinion import second_opinion
from vericlaim.second_opinion import summary as opinion_summary
from vericlaim.validation import ValidationResult, validate_claim

DEFAULT_HISTORY = network.DEFAULT_HISTORY
DISCLAIMER = "Prototype, not a real insurance decision."
DEFAULT_STEP_TIMEOUT_S = 30.0  # per step; a slower step becomes an `agent_timeout` error (D24)
RAG_TOP_K = 3
CLAUSE_SELECTION = "rule:contract_load"  # all clauses are loaded; the arbiter's rules choose which to cite (D37)

T = TypeVar("T")


@dataclass
class PipelineResult:
    """Everything produced for one claim."""

    claim_id: str
    store: EvidenceStore
    decision: Decision
    timings_ms: dict[str, float] = field(default_factory=dict)
    rag: dict[str, Any] = field(default_factory=dict)
    counterfactual: Optional[dict[str, Any]] = None  # filled by the CLI with --explain (D18)
    rule: int = 0  # the arbiter rule that fired (a key of arbiter.RULES), used by the evidence graph (D19)
    trace: list[dict[str, Any]] = field(default_factory=list)  # one entry per step (D30)
    second_opinion: dict[str, Any] = field(default_factory=dict)  # shown beside the decision, never used by it

    def to_json_dict(self) -> dict[str, Any]:
        """JSON-ready result: decision, EvidenceStore, timings and the clause-retrieval check (D37)."""
        out = {
            "claim_id": self.claim_id,
            "disclaimer": DISCLAIMER,
            "decision": self.decision.model_dump(mode="json"),
            "rule": {"id": self.rule, "name": RULES[self.rule]},
            "evidence_store": self.store.to_json_dict(),
            "timings_ms": self.timings_ms,
            "trace": self.trace,
            "rag": self.rag,
            "rag_agrees_with_rules": self.rag.get("agrees"),
            "rag_v2_agrees_with_rules": self.rag.get("v2", {}).get("agrees"),
            "second_opinion": self.second_opinion,
        }
        if self.counterfactual is not None:
            out["counterfactual"] = self.counterfactual
        return out


@functools.lru_cache(maxsize=4)
def _clauses(contract_path: Path) -> tuple[Clause, ...]:
    return tuple(load_clauses(contract_path))


class _Job:
    """One step running in a daemon thread, so a hung step can be abandoned without blocking the process."""

    def __init__(self, fn: Callable[[], Any]):
        self.value: Any = None
        self.error: Optional[Exception] = None
        self.started = time.perf_counter()
        self.ended: Optional[float] = None
        self.thread = threading.Thread(target=self._target, args=(fn,), daemon=True)
        self.thread.start()

    def _target(self, fn: Callable[[], Any]) -> None:
        try:
            self.value = fn()
        except Exception as exc:  # reported by the pipeline, never raised in the thread
            self.error = exc
        finally:
            self.ended = time.perf_counter()

    def wait(self, timeout: float) -> bool:
        """Wait until `timeout` seconds after the start; True when the step has finished."""
        self.thread.join(max(0.0, timeout - (time.perf_counter() - self.started)))
        return not self.thread.is_alive()


@dataclass
class _Pending:
    name: str
    job: _Job
    default: Any
    state: ErrorState


class _Run:
    """Error list, timings and trace of one claim, plus the step runner (timeout, crash guard, timing)."""

    def __init__(self, step_timeout_s: float):
        self.timeout = step_timeout_s
        self.errors: list[ErrorRecord] = []
        self.timings: dict[str, float] = {}
        self.trace: list[dict[str, Any]] = []

    def start(self, name: str, fn: Callable[[], Any], default: Any,
              state: ErrorState = ErrorState.NEEDS_HUMAN_REVIEW) -> _Pending:
        """Start a step now (several steps can be started before any is collected)."""
        return _Pending(name, _Job(fn), default, state)

    def collect(self, pending: _Pending) -> Any:
        """Wait for a started step: its value, or the default after a crash or a timeout (recorded as an error)."""
        name, job = pending.name, pending.job
        status, error = "ok", None
        if not job.wait(self.timeout):
            status, error = "timeout", f"step '{name}' timed out after {self.timeout:g} s"
            self.errors.append(ErrorRecord(state=ErrorState.AGENT_TIMEOUT, step=name, detail=error))
            duration, value = self.timeout * 1000, pending.default
        else:
            assert job.ended is not None  # the thread has finished
            duration = (job.ended - job.started) * 1000
            if job.error is not None:  # a failing step must never stop the claim
                status, error = "error", f"{type(job.error).__name__}: {job.error}"
                self.errors.append(ErrorRecord(state=pending.state, step=name, detail=error))
                value = pending.default
            else:
                value = job.value
        self.timings[name] = round(duration, 3)
        self.trace.append({"step": name, "status": status, "duration_ms": round(duration, 3), "output_ids": [],
                           "summary": "", "error": error})
        return value

    def run(self, name: str, fn: Callable[[], T], default: Any, state: ErrorState = ErrorState.NEEDS_HUMAN_REVIEW) -> T:
        """Run one step to completion."""
        return self.collect(self.start(name, fn, default, state))

    def note(self, name: str, output_ids: Optional[list[str]] = None, summary: str = "") -> None:
        """Describe what a finished step produced (evidence ids and a one-line summary) in its trace entry."""
        entry = next(t for t in reversed(self.trace) if t["step"] == name)
        entry["output_ids"], entry["summary"] = output_ids or [], summary


def _fallback_decision(claim_id: str) -> Decision:
    """Last-resort decision when even the arbiter could not run: a human must look at the claim."""
    return Decision(claim_id=claim_id, decision="undetermined", route="human_review", fraud_score=0.0,
                    confidence=0.0, needs_human_review=True,
                    explanation="The pipeline could not produce a decision; a human must review the claim.")


def _rag_block(retriever: ClauseRetriever, claim_text: str, decision: Decision) -> dict[str, Any]:
    """Measure BM25 against the rules (D37): are the clauses the rules cited in BM25's top 3?"""
    rule_clauses = [c for c in decision.citations if c.startswith("C-")]
    top = [e.attributes["clause_id"] for e in retriever.retrieve(claim_text, k=RAG_TOP_K)] if claim_text else []
    found = [c for c in rule_clauses if c in top]
    measurable = bool(claim_text) and bool(rule_clauses)
    return {
        "query": claim_text,
        "bm25_top3": top,
        "rule_clauses": rule_clauses,
        "recall": round(len(found) / len(rule_clauses), 3) if measurable else None,
        "agrees": len(found) == len(rule_clauses) if measurable else None,
    }


def _rag_check(retriever: ClauseRetriever, claim_text: str, store: EvidenceStore, decision: Decision) -> dict[str, Any]:
    """v1 block (query = type + description) with the v2 block (query built from the store, D38) under `v2`."""
    block = _rag_block(retriever, claim_text, decision)
    block["v2"] = _rag_block(retriever, build_query_v2(store), decision)
    return block


def process_claim(raw: Any, policies: list[Policy], base_dir: Path, contract_path: Path = DEFAULT_CONTRACT,
                  step_timeout_s: float = DEFAULT_STEP_TIMEOUT_S, history_dir: Path = DEFAULT_HISTORY) -> PipelineResult:
    """Run one raw claim through the whole pipeline and return its Decision, EvidenceStore, timings and trace.

    The extractors (form, estimate, photo, voice, fraud ring) are independent and run in parallel; every step has a timeout
    (`agent_timeout` error state, D24) and a crash guard, so the claim always ends with a valid Decision.
    A claim with identifiers also goes through the ring check against `history_dir` (D44); other claims skip it.
    """
    run = _Run(step_timeout_s)
    started = time.perf_counter()

    validation = run.run("validation", lambda: validate_claim(raw, policies, base_dir),
                         ValidationResult(claim_id="UNKNOWN"))
    run.note("validation", [e.evidence_id for e in validation.evidences], f"{len(validation.errors)} problem(s)")
    run.errors.extend(validation.errors)
    claim, evidences = validation.claim, list(validation.evidences)

    form_job = est_job = None
    if claim is not None:
        form_job = run.start("form", lambda: extract_form(claim, validation.policy), ([], []),
                             ErrorState.EXTRACTION_FAILED)
    estimate_path = validation.estimate_path
    if estimate_path is not None:
        est_job = run.start("estimate", lambda: extract_estimate(estimate_path), ([], []),
                            ErrorState.EXTRACTION_FAILED)
    net_job = None
    if claim is not None and claim.identifiers is not None:
        net_job = run.start("network", lambda: network.extract_network(claim, history_dir), ([], []),
                            ErrorState.NEEDS_HUMAN_REVIEW)
    photo_jobs = [run.start("vision", partial(extract_photo, path), ([], []), ErrorState.EXTRACTION_FAILED)
                  for path in validation.photo_paths]
    real_photo_jobs = [run.start("vision", partial(extract_real_photo, path, i), ([], []), ErrorState.EXTRACTION_FAILED)
                       for i, path in enumerate(validation.real_photo_paths, 1)] if real_photo_enabled() else []  # off by default (D60)
    audio_jobs = [run.start("audio", partial(extract_audio, path, ref=ref), ([], []),
                            ErrorState.EXTRACTION_FAILED) for ref, path in validation.audio]
    for name, job in (("form", form_job), ("estimate", est_job), ("network", net_job), *(("vision", j) for j in photo_jobs),
                      *(("vision", j) for j in real_photo_jobs), *(("audio", j) for j in audio_jobs)):
        if job is not None:
            found, found_errors = run.collect(job)
            evidences += found
            run.errors += found_errors
            run.note(name, [e.evidence_id for e in found], f"{len(found_errors)} error(s)")

    clauses = run.run("rag", lambda: list(_clauses(Path(contract_path))), [])
    evidences += [clause_evidence(c, CLAUSE_SELECTION) for c in clauses]
    run.note("rag", [], f"{len(clauses)} clauses loaded")

    consistency = run.run("consistency", lambda: audit(evidences),
                          Consistency(status="ambiguous", issues=["consistency check failed"]))
    run.note("consistency", [], f"{consistency.status}, {len(consistency.issues)} issue(s)")
    fraud = run.run("fraud", lambda: score_fraud(evidences), Fraud(score=0.0))
    run.note("fraud", [], f"score {fraud.score:g}, {len(fraud.signals)} indicator(s)")
    store = run.run("store", lambda: build_store(validation.claim_id, evidences, fraud, consistency),
                    EvidenceStore(claim_id=validation.claim_id))
    run.note("store", [], f"{len(store.evidences)} evidences")

    decision, rule = run.run("arbiter", lambda: decide_with_rule(store, run.errors),
                             (_fallback_decision(validation.claim_id), 0))
    run.note("arbiter", decision.citations, f"{decision.decision}/{decision.route} by rule {rule}")
    checked = run.run("citation_check", lambda: check_decision(store, decision), decision)
    run.note("citation_check", [], "ok" if checked is decision else "decision rejected: invalid citation")
    decision = checked

    claim_text = f"{claim.incident.type or ''} {claim.incident.description}".strip() if claim else ""
    rag = run.run("rag_check", lambda: _rag_check(ClauseRetriever(clauses), claim_text, store, decision), {})
    run.note("rag_check", [], f"v1 agrees: {rag.get('agrees')}; v2 agrees: {rag.get('v2', {}).get('agrees')}")
    opinion = run.run("second_opinion", lambda: second_opinion(claim, store, history_dir), {})  # after the decision
    run.note("second_opinion", [], opinion_summary(opinion))
    run.timings["total"] = round((time.perf_counter() - started) * 1000, 3)
    return PipelineResult(claim_id=validation.claim_id, store=store, decision=decision, timings_ms=run.timings, rag=rag,
                          rule=rule, trace=run.trace, second_opinion=opinion)
