"""Consistency auditor: cross-checks evidences across modalities (dates, amounts, damage zones).

Fills the EvidenceStore consistency block: consistent / ambiguous / inconsistent.

Issue-text convention: every issue is one sentence that names the evidence ids it rests on
(verbatim, e.g. `ev-form-amount`). `evidence_ids_in(issue)` is the ONLY place that parses
them back, so the arbiter can cite "the evidences behind each issue" without any regex.

Rules (thresholds shared with fraud.py and D13):
- declared amount vs estimate amount differ by more than 15%  -> inconsistent
- estimate dated before the incident                           -> inconsistent
- estimate dated more than 60 days after the incident          -> ambiguous
- photo vs declared side vs estimate zone (D41): a clear left/right or front/rear conflict -> inconsistent;
  damage declared but no photo shows any (it may be another angle) -> ambiguous
- voice statement vs form / photo / estimate (D42): another side, another date, or an amount more than 15% away
  -> ambiguous (a human checks; never a fraud indicator, because speech recognition makes mistakes).
  A fact the statement does not give is skipped.
Checks whose evidences are missing are skipped (a missing document is validation's job).
"""
from __future__ import annotations

import datetime as dt
import re
from typing import Optional

from vericlaim.formatting import format_amount
from vericlaim.models import Consistency, Evidence
from vericlaim.zones import conflicts, sides_in

AMOUNT_TOLERANCE = 0.15
LATE_ESTIMATE_DAYS = 60

_EVIDENCE_ID_IN_TEXT = re.compile(r"\bev-[a-z0-9]+(?:-[a-z0-9]+)*")


def evidence_ids_in(issue: str) -> list[str]:
    """Evidence ids (`ev-...`) named in an issue sentence, in order of appearance, without duplicates."""
    return list(dict.fromkeys(_EVIDENCE_ID_IN_TEXT.findall(issue)))


def attribute(evidences: list[Evidence], evidence_id: str, key: str):
    for ev in evidences:
        if ev.evidence_id == evidence_id:
            return ev.attributes.get(key)
    return None


def _day_month(evidences: list[Evidence]) -> Optional[tuple[int, int]]:
    """`(month, day)` of a voice date said without a year, or None."""
    day, month = attribute(evidences, "ev-audio-date", "statement_day"), attribute(evidences, "ev-audio-date", "statement_month")
    return (month, day) if isinstance(day, int) and isinstance(month, int) else None


def currency_of(evidences: list[Evidence], evidence_id: str) -> Optional[str]:
    """Currency of an amount evidence: "EUR" for `amount_eur`, else its `currency` attribute (D62); None if absent."""
    for ev in evidences:
        if ev.evidence_id == evidence_id:
            return "EUR" if ev.attributes.get("amount_eur") is not None else ev.attributes.get("currency")
    return None


_AMOUNT_SOURCES = (("estimate amount", "ev-pdf-estimate-amount"), ("voice amount", "ev-audio-amount"))


def currency_issues(evidences: list[Evidence]) -> list[str]:
    """Soft issues (D62): an amount in another currency than the declared amount is never compared or converted;
    the claim goes to a human (ambiguous, rule 4) and the fraud score is not touched."""
    declared = currency_of(evidences, "ev-form-amount")
    issues = []
    for label, evidence_id in _AMOUNT_SOURCES:
        other = currency_of(evidences, evidence_id)
        if declared and other and other != declared:
            issues.append(f"The {label} is in {other} ({evidence_id}) and the declared amount in {declared} "
                          "(ev-form-amount): different currencies are not compared.")
    return issues


def parse_date(value) -> Optional[dt.date]:
    try:
        return dt.date.fromisoformat(value) if value else None
    except ValueError:
        return None


def _photos(evidences: list[Evidence]) -> list[Evidence]:
    # ev-photo-real-* (experimental detector on real photos, D60) is shown to the reviewer and read by no check
    return [e for e in evidences if e.evidence_id.startswith("ev-photo-") and not e.evidence_id.startswith("ev-photo-real-")]


def cross_modal(evidences: list[Evidence]) -> tuple[list[str], list[str]]:
    """Photo side versus declared side versus estimate zone (D41): `(hard issues, soft issues)`.

    Hard: the damaged photos and the declared description (or the estimate zone) name opposite sides
    (left vs right, front vs rear). Soft: damage is declared but every photo shows none, which may only be
    another angle. A source that states no side is skipped; nothing is compared without a photo.
    """
    photos = _photos(evidences)
    if not photos:
        return [], []
    hard: list[str] = []
    soft: list[str] = []
    damaged = [p for p in photos if p.attributes.get("damaged") is True]
    description = next((e for e in evidences if e.evidence_id == "ev-form-description"), None)
    zone = next((e for e in evidences if e.evidence_id == "ev-pdf-estimate-zone"), None)
    declared = sides_in(description.attributes.get("description")) if description else frozenset()
    if damaged:
        seen = frozenset(s for p in damaged for s in p.attributes.get("sides", []))
        names = ", ".join(p.evidence_id for p in damaged)
        for source, label, evidence_id in ((declared, "declared description", "ev-form-description"),
                                           (sides_in(zone.attributes.get("zone")) if zone else frozenset(),
                                            "estimate zone", "ev-pdf-estimate-zone")):
            for axis in conflicts(seen, source):
                hard.append(f"Damage seen in the photo ({names}: {', '.join(sorted(seen)) or 'no side'}) is on a "
                            f"different {axis} side than the {label} ({evidence_id}: {', '.join(sorted(source))}).")
    elif declared:
        soft.append(f"Damage is declared (ev-form-description) but no photo shows any ({', '.join(p.evidence_id for p in photos)}); "
                    "it may be another angle, so a human should look.")
    return hard, soft


def audio_conflicts(evidences: list[Evidence]) -> list[str]:
    """Voice statement versus the form, the photos and the estimate (D42): the issues, one sentence each (soft)."""
    if not any(e.evidence_id.startswith("ev-audio-") for e in evidences):
        return []
    issues: list[str] = []
    said = frozenset(attribute(evidences, "ev-audio-side", "sides") or [])
    if said:
        description = attribute(evidences, "ev-form-description", "description")
        zone = attribute(evidences, "ev-pdf-estimate-zone", "zone")
        damaged = [p for p in _photos(evidences) if p.attributes.get("damaged") is True]
        sources = [("declared description", "ev-form-description", sides_in(description)),
                   ("estimate zone", "ev-pdf-estimate-zone", sides_in(zone)),
                   ("damaged photo", ", ".join(p.evidence_id for p in damaged),
                    frozenset(s for p in damaged for s in p.attributes.get("sides", [])))]
        for label, evidence_id, other in sources:
            for axis in conflicts(said, other):
                issues.append(f"The voice statement (ev-audio-side: {', '.join(sorted(said))}) names a different {axis} "
                              f"side than the {label} ({evidence_id}: {', '.join(sorted(other))}).")
    said_day = parse_date(attribute(evidences, "ev-audio-date", "statement_date"))
    incident = parse_date(attribute(evidences, "ev-form-incident-date", "incident_date"))
    year_reliable = attribute(evidences, "ev-audio-date", "year_reliable") is not False
    day_month = (said_day.month, said_day.day) if said_day else _day_month(evidences)  # no year said: day and month only (D58)
    if day_month and incident and ((day_month != (incident.month, incident.day))
                                   or (said_day and year_reliable and said_day.year != incident.year)):
        shown = said_day if said_day else f"{day_month[1]:02d}/{day_month[0]:02d} (no year stated)"
        issues.append(f"The voice statement gives the date {shown} (ev-audio-date), but the form declares the "
                      f"incident on {incident} (ev-form-incident-date)"
                      + ("." if year_reliable else "; only the day and month are compared, the year of a recognised "
                                                   "statement is not reliable."))
    said_amount = attribute(evidences, "ev-audio-amount", "amount_eur")
    if said_amount:
        for label, evidence_id, key in (("declared amount", "ev-form-amount", "amount_eur"),
                                        ("estimate amount", "ev-pdf-estimate-amount", "amount_eur")):
            other = attribute(evidences, evidence_id, key)
            if other and abs(said_amount - other) / other > AMOUNT_TOLERANCE:
                issues.append(f"The voice statement gives {format_amount(said_amount)} EUR (ev-audio-amount), more than "
                              f"{AMOUNT_TOLERANCE:.0%} away from the {label} {format_amount(other)} EUR ({evidence_id}).")
    return issues


def audit(evidences: list[Evidence]) -> Consistency:
    """Cross-check the form against the repair estimate and return the consistency block."""
    hard: list[str] = []
    soft: list[str] = []

    declared = attribute(evidences, "ev-form-amount", "amount_eur")
    estimated = attribute(evidences, "ev-pdf-estimate-amount", "amount_eur")
    if declared is not None and estimated is not None and estimated > 0:
        if abs(declared - estimated) / estimated > AMOUNT_TOLERANCE:
            hard.append(
                f"Declared amount {format_amount(declared)} EUR (ev-form-amount) differs by more than "
                f"{AMOUNT_TOLERANCE:.0%} from the estimate amount {format_amount(estimated)} EUR (ev-pdf-estimate-amount)."
            )

    incident = parse_date(attribute(evidences, "ev-form-incident-date", "incident_date"))
    estimate_day = parse_date(attribute(evidences, "ev-pdf-estimate-date", "estimate_date"))
    if incident and estimate_day:
        gap = (estimate_day - incident).days
        if gap < 0:
            hard.append(
                f"Estimate dated {estimate_day} (ev-pdf-estimate-date) is before the "
                f"incident date {incident} (ev-form-incident-date)."
            )
        elif gap > LATE_ESTIMATE_DAYS:
            soft.append(
                f"Estimate dated {estimate_day} (ev-pdf-estimate-date) is {gap} days after the "
                f"incident date {incident} (ev-form-incident-date)."
            )

    cross_hard, cross_soft = cross_modal(evidences)
    hard += cross_hard
    soft += cross_soft + audio_conflicts(evidences) + currency_issues(evidences)
    status = "inconsistent" if hard else "ambiguous" if soft else "consistent"
    return Consistency(status=status, issues=hard + soft)
