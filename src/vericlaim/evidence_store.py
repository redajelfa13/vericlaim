"""EvidenceStore: collects validated evidences and checks citations.

The citation validator rejects any evidence_id or clause id that does not exist
(-> citation_invalid).

Citation rules (D11):
- an `ev-...` id must be the id of an evidence in the store;
- a `C-0X` id must be backed by a clause evidence (`source_type` contract, `attributes.clause_id`);
- anything else, including a malformed id, is invalid.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterable, Optional

import jsonschema

from vericlaim.models import (
    CLAUSE_ID_PATTERN, EVIDENCE_ID_PATTERN, Consistency, Decision, ErrorRecord, ErrorState, Evidence,
    EvidenceStore, Fraud,
)

SCHEMA_PATH = Path(__file__).resolve().parents[2] / "contracts" / "evidence-store.schema.json"
STEP = "citation_validator"
_EVIDENCE_ID = re.compile(EVIDENCE_ID_PATTERN)
_CLAUSE_ID = re.compile(CLAUSE_ID_PATTERN)


class DuplicateEvidenceError(ValueError):
    """Two evidences of the same store share an evidence_id."""


def build_store(claim_id: str, evidences: Iterable[Evidence], fraud: Optional[Fraud] = None,
                consistency: Optional[Consistency] = None) -> EvidenceStore:
    """Assemble an EvidenceStore; raises DuplicateEvidenceError if an evidence_id appears twice."""
    evidences = list(evidences)
    seen: set[str] = set()
    for ev in evidences:
        if ev.evidence_id in seen:
            raise DuplicateEvidenceError(f"duplicate evidence_id: {ev.evidence_id}")
        seen.add(ev.evidence_id)
    extra: dict[str, Any] = {}
    if fraud is not None:
        extra["fraud"] = fraud
    if consistency is not None:
        extra["consistency"] = consistency
    return EvidenceStore(claim_id=claim_id, evidences=evidences, **extra)


def validate_schema(store: EvidenceStore) -> None:
    """Check the store against contracts/evidence-store.schema.json (raises jsonschema.ValidationError)."""
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(store.to_json_dict(), schema)


def invalid_citations(store: EvidenceStore, citations: Iterable[str]) -> list[str]:
    """The citations that do not point to something in the store (D11), in their original order."""
    evidence_ids = {e.evidence_id for e in store.evidences}
    clause_ids = {e.attributes.get("clause_id") for e in store.evidences if e.source_type == "contract"}
    bad = []
    for citation in citations:
        if _CLAUSE_ID.fullmatch(citation):
            exists = citation in clause_ids
        elif _EVIDENCE_ID.fullmatch(citation):
            exists = citation in evidence_ids
        else:
            exists = False
        if not exists:
            bad.append(citation)
    return bad


def check_decision(store: EvidenceStore, decision: Decision) -> Decision:
    """Final citation check: return the decision itself if every citation exists, otherwise a rejected copy.

    A rejected decision is `undetermined` + `human_review` with a `citation_invalid` error, keeps only the
    citations that exist, and has confidence 0 (D11). A decision with no citation at all is rejected too.
    """
    bad = invalid_citations(store, decision.citations)
    if not bad and decision.citations:
        return decision
    detail = ", ".join(bad) if bad else "no citation"
    return decision.model_copy(update={
        "decision": "undetermined", "route": "human_review", "needs_human_review": True,
        "eligible_amount_eur": None, "confidence": 0.0,
        "citations": [c for c in decision.citations if c not in bad],
        "explanation": f"Decision withheld: invalid citation ({detail}). A human must review the claim.",
        "errors": [*decision.errors, ErrorRecord(state=ErrorState.CITATION_INVALID, step=STEP, detail=detail)],
    })
