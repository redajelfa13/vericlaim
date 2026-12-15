"""Pydantic models: the data contract shared by every step of the pipeline.

Aligned with contracts/evidence-store.schema.json and docs/decisions.md:
D2 (labels), D3 (fraud score 0..1), D11 (citation format), D16 (confidence),
D22 (domain), D24 (agent_timeout error state).
"""
from __future__ import annotations

import re
import datetime as dt
from enum import Enum
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, ValidationInfo, field_validator, model_validator

from vericlaim.pseudonym import is_pseudonym, pseudonymize

EVIDENCE_ID_PATTERN = r"^ev-[a-z0-9-]+$"
CLAUSE_ID_PATTERN = r"^C-\d{2}$"
_CITATION_RE = re.compile(f"{EVIDENCE_ID_PATTERN}|{CLAUSE_ID_PATTERN}")

SourceType = Literal["form", "image", "pdf", "audio", "contract"]
DecisionLabel = Literal["covered", "not_covered", "undetermined"]
Route = Literal["automatic", "human_review", "fraud_review"]
FraudLabel = Literal["low", "high", "unknown"]  # expected-results.json "fraud_risk" (D40)
ConsistencyStatus = Literal["consistent", "ambiguous", "inconsistent"]


# --------------------------------------------------------------------------- errors


class ErrorState(str, Enum):
    """Error states of ARCHITECTURE.md, plus agent_timeout for the parallel orchestrator (D24)."""

    INVALID_INPUT = "invalid_input"
    LOW_QUALITY = "low_quality"
    EXTRACTION_FAILED = "extraction_failed"
    CITATION_INVALID = "citation_invalid"
    NEEDS_HUMAN_REVIEW = "needs_human_review"
    AGENT_TIMEOUT = "agent_timeout"


class ErrorRecord(BaseModel):
    """One error raised by a pipeline step; recorded, never fatal."""

    state: ErrorState
    step: str = Field(description="Step or agent that raised it, e.g. 'validation', 'estimate'.")
    detail: str = ""


# --------------------------------------------------------------------------- inputs


class Incident(BaseModel):
    """What happened, as declared by the claimant."""

    date: dt.date
    type: Optional[str] = None
    description: str = ""
    location: Optional[str] = None


class Identifiers(BaseModel):
    """Identifiers of the claimant side used by the ring check (D44), kept only as pseudonyms.

    A raw value is replaced by its pseudonym as soon as the claim is read, so the model never holds it.
    """

    phone: Optional[str] = None
    plate: Optional[str] = None
    witness: Optional[str] = None
    bank_account: Optional[str] = None
    address: Optional[str] = None
    garage: Optional[str] = None  # context only, never links claims

    @field_validator("*", mode="before")
    @classmethod
    def _pseudonymise(cls, value: Any, info: ValidationInfo) -> Optional[str]:
        """Blank -> None; a pseudonym is kept; any other value is hashed."""
        if value is None or not str(value).strip():
            return None
        text = str(value).strip()
        return text if is_pseudonym(text) else pseudonymize(info.field_name, text)


class Claim(BaseModel):
    """An incoming claim file.

    Accepts the synthetic-dataset format (claims.json) and the sample-claim format
    (data/sample-claim/claim.json), which nests the amount and the policy differently.
    """

    claim_id: str
    domain: str = "auto"  # D22: a missing domain is treated as auto
    policy_id: str
    incident: Incident
    estimated_amount_eur: Optional[float] = Field(default=None, ge=0)
    attachments: list[str] = Field(default_factory=list)
    reported_by: Optional[str] = None
    declared_at: Optional[str] = None
    identifiers: Optional[Identifiers] = Field(default=None, exclude=True, repr=False)  # D44, never dumped

    @model_validator(mode="before")
    @classmethod
    def _normalise_sample_format(cls, data: Any) -> Any:
        """Map the sample-claim layout onto the synthetic-dataset layout."""
        if not isinstance(data, dict):
            return data
        data = dict(data)
        incident = dict(data.get("incident") or {})
        if "estimated_amount_eur" not in data and "estimated_amount_eur" in incident:
            data["estimated_amount_eur"] = incident.pop("estimated_amount_eur")
        data["incident"] = incident
        if "policy_id" not in data and isinstance(data.get("policy"), dict):
            data["policy_id"] = data["policy"].get("policy_id")
        data.pop("policy", None)
        data["attachments"] = [
            a.get("path") if isinstance(a, dict) else a for a in data.get("attachments", [])
        ]
        return data

    @property
    def is_auto(self) -> bool:
        """True when the claim belongs to the auto domain (the only one we handle)."""
        return self.domain == "auto"


class Policy(BaseModel):
    """An insurance policy from policies.json."""

    policy_id: str
    product: Optional[str] = None
    effective_from: dt.date
    effective_to: dt.date
    coverage: list[str]
    deductible_eur: float = Field(ge=0)

    def is_active_on(self, day: dt.date) -> bool:
        """True when `day` falls inside the policy period (bounds included)."""
        return self.effective_from <= day <= self.effective_to


# --------------------------------------------------------------------------- evidence store


class Evidence(BaseModel):
    """One structured fact written by a specialist, with its source and confidence."""

    evidence_id: str = Field(pattern=EVIDENCE_ID_PATTERN)
    source_type: SourceType
    source_ref: Optional[str] = None
    claim: str
    confidence: float = Field(ge=0, le=1)
    attributes: dict[str, Any] = Field(default_factory=dict)


class Fraud(BaseModel):
    """Fraud-risk assessment: a score in 0..1 (D3) and the explained signals behind it."""

    score: float = Field(ge=0, le=1)
    signals: list[str] = Field(default_factory=list)


class Consistency(BaseModel):
    """Result of the consistency auditor across the evidences."""

    status: ConsistencyStatus
    issues: list[str] = Field(default_factory=list)


class EvidenceStore(BaseModel):
    """Everything the blind arbiter is allowed to see for one claim."""

    claim_id: str
    domain: Literal["auto"] = "auto"
    evidences: list[Evidence] = Field(default_factory=list)
    fraud: Fraud = Field(default_factory=lambda: Fraud(score=0.0))
    consistency: Consistency = Field(default_factory=lambda: Consistency(status="consistent"))

    def to_json_dict(self) -> dict[str, Any]:
        """JSON-ready dict, comparable with contracts/evidence-store.schema.json."""
        return self.model_dump(mode="json", exclude_none=True)


# --------------------------------------------------------------------------- output


class Decision(BaseModel):
    """Final output of the blind arbiter (format of docs/hackathon/RESULTS_EXPECTATIONS.md)."""

    claim_id: str
    decision: DecisionLabel
    route: Route
    fraud_score: float = Field(ge=0, le=1)
    fraud_label: FraudLabel = "low"
    fraud_signals: list[str] = Field(default_factory=list)
    eligible_amount_eur: Optional[float] = Field(default=None, ge=0)
    citations: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0, le=1)
    needs_human_review: bool
    explanation: str
    errors: list[ErrorRecord] = Field(default_factory=list)

    @field_validator("citations")
    @classmethod
    def _citations_well_formed(cls, citations: list[str]) -> list[str]:
        """D11: an evidence id (ev-...) or a clause id (C-0X); existence is checked elsewhere."""
        bad = [c for c in citations if not _CITATION_RE.fullmatch(c)]
        if bad:
            raise ValueError(f"badly formatted citation(s): {bad}")
        return citations

    @model_validator(mode="after")
    def _route_matches_review_flag(self) -> "Decision":
        """A non-automatic route always means human review; 'undetermined' is never automatic."""
        if self.needs_human_review != (self.route != "automatic"):
            raise ValueError("needs_human_review must be True exactly when route is not 'automatic'")
        if self.decision == "undetermined" and self.route == "automatic":
            raise ValueError("an 'undetermined' decision cannot be routed 'automatic'")
        return self
