"""Blind arbiter: produces the decision from the EvidenceStore ONLY.

Rule: this module must never import from vericlaim.extractors and never read raw
files (no open(), pathlib, file paths). Enforced by tests/test_arbiter_isolation.py.

Rules (docs/decisions.md, first match wins):
1. a required evidence is missing, or a validation / error state exists -> human_review, C-03
2. incident type not covered by the policy                              -> not_covered, C-02
3. incident date outside the policy period (D13)                        -> not_covered or human_review, C-01
4. inconsistent evidences or fraud score >= 0.5                         -> fraud_review, C-01 + C-04
   (ambiguous evidences only                                            -> human_review, C-03, D41)
5. otherwise                                                            -> covered, estimate - deductible, C-01 + C-05
"""
from __future__ import annotations

import datetime as dt
from typing import Iterable, Optional

from vericlaim.consistency import LATE_ESTIMATE_DAYS, attribute, evidence_ids_in, parse_date
from vericlaim.evidence_store import invalid_citations
from vericlaim.formatting import format_amount
from vericlaim.models import Decision, DecisionLabel, FraudLabel, ErrorRecord, ErrorState, Evidence, EvidenceStore, Route

FRAUD_REVIEW_THRESHOLD = 0.5
MIN_CONFIDENCE = 0.6
STEP = "arbiter"

# Incident type declared in the form -> coverage name in the policy (other types map to themselves).
COVERAGE_FOR_INCIDENT = {"collision": "collision_damage"}
# Incident types the rules know how to judge (the contract has C-01 collision and C-02 mechanical failure).
# Any other type goes to a human instead of being denied automatically (D40).
KNOWN_INCIDENT_TYPES = ("collision", "mechanical_failure")

REQUIRED_EVIDENCES = (
    "ev-form-incident-date",
    "ev-form-incident-type",
    "ev-pdf-estimate-amount",
    "ev-policy-period",
    "ev-policy-coverage",
    "ev-policy-deductible",
)
BLOCKING_STATES = {
    ErrorState.INVALID_INPUT,
    ErrorState.LOW_QUALITY,
    ErrorState.EXTRACTION_FAILED,
    ErrorState.NEEDS_HUMAN_REVIEW,
    ErrorState.AGENT_TIMEOUT,
}


def _find(store: EvidenceStore, evidence_id: str) -> Optional[Evidence]:
    return next((e for e in store.evidences if e.evidence_id == evidence_id), None)


def _confidence(store: EvidenceStore, citations: Iterable[str]) -> float:
    """D16: minimum confidence of the cited evidences; a clause chosen by a rule counts as 1.0."""
    values = [1.0 if c.startswith("C-") else _find(store, c).confidence for c in citations]  # type: ignore[union-attr]  # cited ids come from the store
    return min(values) if values else 0.0


def _fraud_label(store: EvidenceStore, citations: list[str], route: Route) -> FraudLabel:
    """`high` for a fraud_review route or a score from 0.5; `unknown` when the key evidences are missing or
    ambiguous (C-03); else `low`. The numeric score is reported as it is (D40)."""
    if route == "fraud_review" or store.fraud.score >= FRAUD_REVIEW_THRESHOLD:
        return "high"
    return "unknown" if "C-03" in citations else "low"


def _result(store: EvidenceStore, decision: DecisionLabel, route: Route, citations: list[str],
            explanation: str, errors: list[ErrorRecord], amount: Optional[float] = None) -> Decision:
    """Build the Decision, citing only what exists in the store (D11) and applying the confidence floor."""
    unique = list(dict.fromkeys(citations))
    missing = invalid_citations(store, unique)
    cited = [c for c in unique if c not in missing]
    errors = list(errors)
    if missing:
        decision, route, amount = "undetermined", "human_review", None
        explanation = f"Decision withheld: cited evidence not found in the store ({', '.join(missing)})."
        errors.append(ErrorRecord(state=ErrorState.CITATION_INVALID, step=STEP, detail=", ".join(missing)))
    confidence = _confidence(store, cited)
    if route == "automatic" and confidence < MIN_CONFIDENCE:
        decision, route, amount = "undetermined", "human_review", None
        explanation = f"Confidence {confidence:.2f} is below {MIN_CONFIDENCE}; a human must check this claim."
        errors.append(ErrorRecord(state=ErrorState.NEEDS_HUMAN_REVIEW, step=STEP, detail="low confidence"))
    return Decision(
        claim_id=store.claim_id, fraud_label=_fraud_label(store, citations, route), decision=decision, route=route,
        fraud_score=store.fraud.score, fraud_signals=list(store.fraud.signals),
        eligible_amount_eur=amount, citations=cited, confidence=round(confidence, 2),
        needs_human_review=route != "automatic", explanation=explanation, errors=errors,
    )


def _rule_1_missing_evidence(store: EvidenceStore, errors: list[ErrorRecord]) -> Optional[Decision]:
    """Missing or unusable evidence: undetermined, human review (clause C-03, D36)."""
    validation = [e for e in store.evidences
                  if e.evidence_id.startswith("ev-validation-")
                  and e.attributes.get("state") in {s.value for s in BLOCKING_STATES}]
    missing = [i for i in REQUIRED_EVIDENCES if _find(store, i) is None]
    blocking = [e for e in errors if e.state in BLOCKING_STATES]
    incident_type = attribute(store.evidences, "ev-form-incident-type", "incident_type")
    unknown_type = _find(store, "ev-form-incident-type") is not None and incident_type not in KNOWN_INCIDENT_TYPES
    if not (validation or missing or blocking or unknown_type):
        return None
    reasons = [e.attributes.get("detail") or e.claim for e in validation]
    reasons += [f"{e.state.value} in {e.step}" for e in blocking]
    reasons += [f"missing {i}" for i in missing]
    if unknown_type:
        reasons.append(f"unrecognised incident type '{incident_type}'")
    explanation = ("Required evidence is missing or unusable (" + "; ".join(reasons) + "). "
                   "Missing evidence does not prove fraud; a human must review the claim.")
    return _result(store, "undetermined", "human_review", ["C-03"] + [e.evidence_id for e in validation],
                   explanation, errors)


def _rule_2_not_covered_type(store: EvidenceStore, errors: list[ErrorRecord]) -> Optional[Decision]:
    """Incident type not covered by the policy: not_covered, automatic (clause C-02)."""
    incident_type = attribute(store.evidences, "ev-form-incident-type", "incident_type")
    coverage = attribute(store.evidences, "ev-policy-coverage", "coverage")
    needed = COVERAGE_FOR_INCIDENT.get(incident_type, incident_type)
    if needed in coverage:
        return None
    explanation = (f"Incident type '{incident_type}' is not covered: the policy covers "
                   f"{', '.join(coverage)}.")
    return _result(store, "not_covered", "automatic",
                   ["C-02", "ev-form-incident-type", "ev-policy-coverage"], explanation, errors)


def _rule_3_outside_period(store: EvidenceStore, errors: list[ErrorRecord]) -> Optional[Decision]:
    """Incident date outside the policy period (D13): only the incident date is compared."""
    day = parse_date(attribute(store.evidences, "ev-form-incident-date", "incident_date"))
    start = parse_date(attribute(store.evidences, "ev-policy-period", "effective_from"))
    end = parse_date(attribute(store.evidences, "ev-policy-period", "effective_to"))
    if day is None or start is None or end is None:
        return _result(store, "undetermined", "human_review", ["C-03"],
                       "A date needed to check the policy period is unreadable.", errors)
    if start <= day <= end:
        return None
    estimate_day = parse_date(attribute(store.evidences, "ev-pdf-estimate-date", "estimate_date"))
    consistent = estimate_day is not None and dt.timedelta(0) <= estimate_day - day <= dt.timedelta(days=LATE_ESTIMATE_DAYS)
    if consistent:
        explanation = (f"Incident date {day} is outside the policy period {start} to {end}, "
                       "and the repair estimate agrees with that date.")
        return _result(store, "not_covered", "automatic",
                       ["C-01", "ev-form-incident-date", "ev-policy-period"], explanation, errors)
    explanation = (f"Incident date {day} is outside the policy period {start} to {end}, but the repair "
                   "estimate date does not support it; a human must check the dates.")
    return _result(store, "undetermined", "human_review",
                   ["C-01", "ev-form-incident-date", "ev-pdf-estimate-date", "ev-policy-period"],
                   explanation, errors)


def _rule_4_fraud_review(store: EvidenceStore, errors: list[ErrorRecord]) -> Optional[Decision]:
    """Inconsistent evidences or fraud score above the threshold: fraud review (clause C-04)."""
    if store.consistency.status != "inconsistent" and store.fraud.score < FRAUD_REVIEW_THRESHOLD:
        if store.consistency.status == "ambiguous":  # not a contradiction, but not safe to automate (D41)
            behind = [i for text in store.consistency.issues for i in evidence_ids_in(text)]
            explanation = ("The evidences are ambiguous, not contradictory: " + " ".join(store.consistency.issues)
                           + " A human must check the file; this is not a fraud finding.")
            return _result(store, "undetermined", "human_review", ["C-03"] + behind, explanation, errors)
        return None
    behind = [i for text in store.consistency.issues + store.fraud.signals for i in evidence_ids_in(text)]
    in_issues = {i for text in store.consistency.issues for i in evidence_ids_in(text)}
    extra = [s for s in store.fraud.signals if not set(evidence_ids_in(s)) <= in_issues]  # an indicator no issue states
    explanation = (f"Fraud indicators need a human check (score {store.fraud.score:.2f}, consistency "
                   f"{store.consistency.status}). Indicators are not proof of fraud. "
                   + " ".join(store.consistency.issues + extra))
    return _result(store, "undetermined", "fraud_review", ["C-01", "C-04"] + behind,
                   explanation.strip(), errors)


def _rule_5_covered(store: EvidenceStore, errors: list[ErrorRecord]) -> Decision:
    """Covered collision: eligible amount = estimate - deductible (clause C-05), never below 0."""
    estimate = attribute(store.evidences, "ev-pdf-estimate-amount", "amount_eur")
    deductible = attribute(store.evidences, "ev-policy-deductible", "deductible_eur")
    eligible = max(estimate - deductible, 0.0)
    explanation = (f"Covered. Eligible amount is the estimate of {format_amount(estimate)} EUR minus the "
                   f"deductible of {format_amount(deductible)} EUR.")
    return _result(store, "covered", "automatic",
                   ["C-01", "C-05", "ev-form-incident-date", "ev-pdf-estimate-amount", "ev-policy-deductible"],
                   explanation, errors, amount=eligible)


RULES = {
    0: "safety net: the arbiter could not process the claim",
    1: "required evidence is missing or unusable (clause C-03)",
    2: "incident type not covered by the policy (clause C-02)",
    3: "incident date outside the policy period (clause C-01)",
    4: "contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
    5: "covered, deductible subtracted (clauses C-01 and C-05)",
}


def decide_with_rule(store: EvidenceStore, errors: Iterable[ErrorRecord] = ()) -> tuple[Decision, int]:
    """Decide a claim and also say which rule fired (a key of RULES; 0 is the safety net).

    Never raises: an unexpected failure becomes `undetermined` + `human_review` with rule 0.
    """
    errors = list(errors)
    try:
        rules = (_rule_1_missing_evidence, _rule_2_not_covered_type, _rule_3_outside_period, _rule_4_fraud_review)
        for number, rule in enumerate(rules, start=1):
            decision = rule(store, errors)
            if decision is not None:
                return decision, number
        return _rule_5_covered(store, errors), 5
    except Exception as exc:  # safety net: a claim must always end with a valid decision
        errors.append(ErrorRecord(state=ErrorState.NEEDS_HUMAN_REVIEW, step=STEP, detail=repr(exc)))
        return Decision(
            claim_id=store.claim_id, decision="undetermined", route="human_review",
            fraud_score=store.fraud.score, fraud_signals=list(store.fraud.signals), citations=[],
            confidence=0.0, needs_human_review=True,
            explanation="The arbiter could not process this claim; a human must review it.", errors=errors,
        ), 0


def decide(store: EvidenceStore, errors: Iterable[ErrorRecord] = ()) -> Decision:
    """Decide a claim from its EvidenceStore (and the error states raised by earlier steps)."""
    return decide_with_rule(store, errors)[0]
