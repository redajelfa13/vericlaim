"""A second opinion shown beside the rules' decision; it never changes the decision, the fraud score or the route.

- `fraud_model`: the logistic regression of docs/plans/fraud-graph.md (trained on data/scale-test only).
- `ring_graph`: the weighted-graph ring detector, run on the claim and the past-claims database.
- `hints`: injuries and damage read from the claim description, negations included ("pas de blessés").

Computed after the arbiter, so the rules, their scores and every reported figure are unchanged.
"""
from __future__ import annotations

import functools
from pathlib import Path
from typing import Any, Optional

from vericlaim import network, ring_graph
from vericlaim.fraud_model import Model, features
from vericlaim.models import Claim, EvidenceStore
from vericlaim.textparse import polarity

WEIGHTS = Path(__file__).resolve().parents[2] / "reports" / "fraud_model_weights.json"
RING_MIN_WEIGHT = 1.2  # chosen on data/rings_v3/tune only (reports/rings_v3.json, chosen_min_weight)


@functools.lru_cache(maxsize=2)
def _model(path: Path) -> Model:
    return Model.load(path)


def _ring(claim: Claim, history_dir: Path) -> Optional[list[str]]:
    """The other claims in this claim's ring, [] when none, None when there is nothing to compare with."""
    own = network._own_identifiers(claim)
    if not own or not network.history_available(history_dir):
        return None
    past = [h for h in network.load_history(history_dir) if h.claim_id != claim.claim_id]
    me = network.HistoryClaim(claim_id=claim.claim_id, date="", identifiers=own)
    for group in ring_graph.detect(past + [me], RING_MIN_WEIGHT):
        if claim.claim_id in group:
            return sorted(group - {claim.claim_id})
    return []


def second_opinion(claim: Optional[Claim], store: EvidenceStore, history_dir: Path = network.DEFAULT_HISTORY,
                   weights: Path = WEIGHTS) -> dict[str, Any]:
    """`{"fraud_model": {...}, "ring_graph": {...}, "hints": {...}}`; a part that cannot run is left out."""
    model = _model(weights)
    p = model.proba([features(store.evidences)])[0]
    out: dict[str, Any] = {"fraud_model": {"probability": round(p, 3), "high_risk": p >= model.threshold}}
    if claim is None:
        return out
    members = _ring(claim, history_dir)
    if members is not None:
        out["ring_graph"] = {"in_ring": bool(members), "members": members}
    text = claim.incident.description or ""
    hints = {topic: polarity(text, topic) for topic in ("injuries", "damage")}
    out["hints"] = {k: v for k, v in hints.items() if v is not None}
    return out


def summary(opinion: dict[str, Any]) -> str:
    """One line for the CLI and the claim page."""
    parts = []
    if "fraud_model" in opinion:
        m = opinion["fraud_model"]
        parts.append(f"fraud model {m['probability']:.2f} ({'high risk' if m['high_risk'] else 'low risk'})")
    if "ring_graph" in opinion:
        g = opinion["ring_graph"]
        parts.append(f"ring graph: linked to {', '.join(g['members'])}" if g["in_ring"] else "ring graph: no ring")
    for topic, present in opinion.get("hints", {}).items():
        parts.append(f"{topic} {'mentioned' if present else 'said to be absent'} in the description")
    return "; ".join(parts) or "-"
