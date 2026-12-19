"""Counterfactual explanation (D18): the smallest change of the evidences that would change the decision.

Reads the EvidenceStore and the Decision only (same blindness rule as the arbiter). It tries the natural
fixes of a contradiction on a copy of the store, recomputes consistency and fraud, runs the arbiter again and
keeps the smallest set of fixes that changes the decision or the route.

Candidate fixes (they resolve a contradiction between the form and the estimate, nothing else):
- the estimate is dated on the incident date (when it is dated before it or too long after it);
- the declared amount equals the estimate amount (when they differ by more than the tolerance);
- the declared side (or the estimate zone) names the side the photo shows (when they clearly conflict, D41);
- the voice statement gives the declared date, the estimate amount, or the side of the other evidences (D42).
Missing documents, unreadable files and excluded incident types cannot be fixed this way: the sentence says so.
This text is for the human reviewer; it is not advice for a claimant.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Any, Optional

from vericlaim.arbiter import decide
from vericlaim.consistency import AMOUNT_TOLERANCE, LATE_ESTIMATE_DAYS, _day_month, attribute, audit, parse_date
from vericlaim.formatting import format_amount
from vericlaim.zones import conflicts, sides_in
from vericlaim.fraud import score_fraud
from vericlaim.models import Decision, EvidenceStore


_ORDER = ("front", "rear", "left", "right")


@dataclass(frozen=True)
class Edit:
    """One change of one evidence attribute."""

    evidence_id: str
    attribute: str
    old: Any
    new: Any

    def to_json_dict(self) -> dict[str, Any]:
        return {"evidence_id": self.evidence_id, "attribute": self.attribute, "old": self.old, "new": self.new}

    def phrase(self) -> str:
        """The edit as a conditional clause, naming the evidence."""
        if self.evidence_id == "ev-pdf-estimate-date":
            return f"the estimate were dated {self.new} instead of {self.old} ({self.evidence_id})"
        if self.evidence_id == "ev-audio-date":
            return f"the voice statement gave {self.new} instead of {self.old} ({self.evidence_id})"
        if self.evidence_id == "ev-audio-amount":
            return (f"the voice statement gave {format_amount(self.new)} EUR instead of "
                    f"{format_amount(self.old)} EUR ({self.evidence_id})")
        if self.evidence_id == "ev-audio-side":
            return f"the voice statement named the side the other evidences show ({', '.join(self.new)}) ({self.evidence_id})"
        if self.evidence_id in ("ev-form-description", "ev-pdf-estimate-zone"):
            what = "declared side" if self.evidence_id == "ev-form-description" else "estimate zone"
            return f"the {what} matched the photo ({', '.join(side for side in _ORDER if side in sides_in(self.new))}) ({self.evidence_id})"
        return (f"the declared amount were {format_amount(self.new)} EUR instead of "
                f"{format_amount(self.old)} EUR ({self.evidence_id})")


@dataclass
class Counterfactual:
    """The answer to "what would change this decision?"."""

    changed: bool
    sentence: str
    edits: list[Edit] = field(default_factory=list)
    new_decision: Optional[Decision] = None
    single_edit_effects: list[dict[str, Any]] = field(default_factory=list)
    tried: list[dict[str, Any]] = field(default_factory=list)  # every natural fix and what it does to the score
    all_fixes: Optional[dict[str, Any]] = None  # the outcome when every fix is applied together, and what blocks it

    def to_json_dict(self) -> dict[str, Any]:
        return {
            "changed": self.changed,
            "edits": [e.to_json_dict() for e in self.edits],
            "new_decision": self.new_decision.model_dump(mode="json") if self.new_decision else None,
            "single_edit_effects": self.single_edit_effects,
            "tried": self.tried,
            "all_fixes": self.all_fixes,
            "sentence": self.sentence,
        }


def _candidates(store: EvidenceStore) -> list[Edit]:
    """The natural fixes that apply to this store, in a fixed order."""
    evs = store.evidences
    edits: list[Edit] = []
    incident = parse_date(attribute(evs, "ev-form-incident-date", "incident_date"))
    estimate_day = parse_date(attribute(evs, "ev-pdf-estimate-date", "estimate_date"))
    if incident and estimate_day and not 0 <= (estimate_day - incident).days <= LATE_ESTIMATE_DAYS:
        edits.append(Edit("ev-pdf-estimate-date", "estimate_date", estimate_day.isoformat(), incident.isoformat()))
    declared = attribute(evs, "ev-form-amount", "amount_eur")
    estimated = attribute(evs, "ev-pdf-estimate-amount", "amount_eur")
    if declared is not None and estimated and abs(declared - estimated) / estimated > AMOUNT_TOLERANCE:
        edits.append(Edit("ev-form-amount", "amount_eur", declared, estimated))
    photo_sides = frozenset(side for e in evs if e.evidence_id.startswith("ev-photo-")
                            and e.attributes.get("damaged") is True for side in e.attributes.get("sides", []))
    if photo_sides:
        wording = "Damage on the " + " ".join(side for side in _ORDER if side in photo_sides)
        for evidence_id, key in (("ev-form-description", "description"), ("ev-pdf-estimate-zone", "zone")):
            current = attribute(evs, evidence_id, key)
            if conflicts(photo_sides, sides_in(current)):
                edits.append(Edit(evidence_id, key, current, wording))
    said_day = parse_date(attribute(evs, "ev-audio-date", "statement_date"))
    if said_day and incident and said_day != incident:
        edits.append(Edit("ev-audio-date", "statement_date", said_day.isoformat(), incident.isoformat()))
    elif not said_day and incident and (spoken := _day_month(evs)) and spoken != (incident.month, incident.day):
        month, day = spoken  # a voice date without a year: the fix gives it the declared date
        edits.append(Edit("ev-audio-date", "statement_date", f"{day:02d}/{month:02d}", incident.isoformat()))
    said_amount = attribute(evs, "ev-audio-amount", "amount_eur")
    reference = estimated or declared
    if said_amount and reference and abs(said_amount - reference) / reference > AMOUNT_TOLERANCE:
        edits.append(Edit("ev-audio-amount", "amount_eur", said_amount, reference))
    said = frozenset(attribute(evs, "ev-audio-side", "sides") or [])
    if said:
        others = [sides_in(attribute(evs, "ev-pdf-estimate-zone", "zone")), sides_in(attribute(evs, "ev-form-description", "description")),
                  photo_sides]
        target = next((o for o in others if conflicts(said, o)), None)
        if target is not None:
            edits.append(Edit("ev-audio-side", "sides", sorted(said), [side for side in _ORDER if side in target]))
    return edits


def _apply(store: EvidenceStore, edits: tuple[Edit, ...]) -> EvidenceStore:
    """A copy of the store with the edits applied and consistency and fraud recomputed."""
    wanted = {e.evidence_id: e for e in edits}
    evidences = [
        ev.model_copy(update={"attributes": {**ev.attributes, wanted[ev.evidence_id].attribute: wanted[ev.evidence_id].new}})
        if ev.evidence_id in wanted else ev
        for ev in store.evidences
    ]
    return store.model_copy(update={"evidences": evidences, "consistency": audit(evidences),
                                    "fraud": score_fraud(evidences)})


def _outcome(decision: Decision) -> tuple[str, str]:
    return decision.decision, decision.route


def _no_change_sentence(decision: Decision, store: EvidenceStore) -> str:
    """Why no small change of the evidences would change this decision."""
    base = f"No small change of the evidences would change the decision ({decision.decision}, {decision.route})."
    validation = [e for e in store.evidences if e.evidence_id.startswith("ev-validation-")]
    if validation:
        details = "; ".join(f"{e.attributes.get('detail', e.claim)} ({e.evidence_id})" for e in validation)
        return f"{base} Fix the file first: {details}."
    if decision.decision == "not_covered":
        return f"{base} The refusal rests on the contract (cited: {', '.join(decision.citations)}), not on a contradiction."
    if decision.decision == "covered":
        return f"{base} There is no contradiction to resolve between the form and the estimate."
    return f"{base} The remaining doubt is not a form-versus-estimate contradiction."


def _tried(effects: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The natural fixes, flat, with the fraud score and route each one gives when applied alone."""
    return [{**e["edit"], "fraud_score_after": e["fraud_score_after"], "route_after": e["route_after"]} for e in effects]


def _ring_sentence(decision: Decision, store: EvidenceStore, after: Decision) -> str:
    """Why nothing small flips a claim that is linked to past claims: the ring indicator alone keeps the review."""
    ring = next(e for e in store.evidences if e.evidence_id == "ev-network-ring")
    past = int(ring.attributes.get("size", 1)) - 1
    return (f"Even if every contradiction were fixed (photo, voice and estimate matching the form), the link to {past} "
            f"past claims (ring indicator 0.50, ev-network-ring) alone keeps the claim in {after.route} "
            f"(fraud score {after.fraud_score:.2f}). A ring link is not something an edit of this claim can remove.")


def explain(store: EvidenceStore, decision: Decision) -> Counterfactual:
    """Find the smallest set of fixes (1, then 2, ...) that changes the decision or the route."""
    candidates = _candidates(store)
    errors = decision.errors
    effects = []
    for edit in candidates:
        after = decide(_apply(store, (edit,)), errors)
        effects.append({
            "edit": edit.to_json_dict(),
            "fraud_score_before": decision.fraud_score, "fraud_score_after": after.fraud_score,
            "route_after": after.route, "changes_route": _outcome(after) != _outcome(decision),
        })
    tried = _tried(effects)
    for size in range(1, len(candidates) + 1):
        for subset in itertools.combinations(candidates, size):
            new_decision = decide(_apply(store, subset), errors)
            if _outcome(new_decision) != _outcome(decision):
                return Counterfactual(True, _flip_sentence(decision, subset, new_decision, effects, size),
                                      list(subset), new_decision, effects, tried)
    ring = any(e.evidence_id == "ev-network-ring" for e in store.evidences)
    if ring and candidates:
        every = decide(_apply(store, tuple(candidates)), errors)
        blocked = {"fraud_score_after": every.fraud_score, "route_after": every.route, "blocked_by": "ev-network-ring"}
        return Counterfactual(False, _ring_sentence(decision, store, every), [], None, effects, tried, blocked)
    return Counterfactual(False, _no_change_sentence(decision, store), [], None, effects, tried)


def _flip_sentence(decision: Decision, edits: tuple[Edit, ...], new: Decision, effects: list[dict[str, Any]],
                   size: int) -> str:
    """One sentence for the reviewer: what would change, to what, and what a single fix does alone."""
    sentence = (f"The decision would change from {decision.decision}/{decision.route} to "
                f"{new.decision}/{new.route} if " + " and ".join(e.phrase() for e in edits) + ".")
    if size > 1:
        drops = [f"{e['fraud_score_before']:.2f} -> {e['fraud_score_after']:.2f}" for e in effects
                 if e["fraud_score_after"] < e["fraud_score_before"]]
        if drops:
            sentence += (f" Each change alone only lowers the fraud score ({'; '.join(sorted(set(drops)))}) "
                         f"and the route stays {decision.route}.")
    return sentence
