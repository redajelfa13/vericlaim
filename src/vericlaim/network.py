"""Fraud-ring check (D44): link a new claim to the insurer's past claims through shared identifiers.

A ring is a cluster of at least 3 claims (the new one included) in which EVERY pair shares at least 2 identifier
types (phone, plate, witness, bank account, address), at least one of them a STRONG identifier (bank account,
witness or plate). Two claims that share only an address and a phone look like one household or a shared line: that
is shown as context (`ev-network-household`), never scored. It is an indicator, never proof. A shared garage, or a
single shared identifier, is context only and adds nothing to the fraud score.

The past claims are `data/history/claims.json`: only pseudonyms (see `pseudonym.py`), no raw value. The evidences
written here name claims and identifier TYPES, never an identifier or its pseudonym. The step is a normal
pipeline step (timeout, crash guard, trace); a missing history folder or a claim without identifiers is skipped.
The arbiter does not know this module: it only sees the `ev-network-*` evidences through the fraud score.

`ev-network-*` evidences use source type `form` because the organizers' schema allows only form, image, pdf,
audio and contract: the identifiers come from the claim form, compared with the past claims; `attributes.modality`
is `network` so the pages can tell them apart.
"""
from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Optional

import networkx as nx

from vericlaim.models import Claim, ErrorRecord, ErrorState, Evidence
from vericlaim.pseudonym import ALL_TYPES, IDENTIFIER_TYPES, is_pseudonym

STEP = "network"
DEFAULT_HISTORY = Path(__file__).resolve().parents[2] / "data" / "history"
RING_MIN_CLAIMS = 3  # claims in a ring, the new one included
RING_MIN_SHARED_TYPES = 2  # identifier types shared by every pair of the ring
STRONG_TYPES = ("bank_account", "witness", "plate")  # a ring edge needs at least one of these (household refinement, D44)
GARAGE_CONTEXT_MIN = 5  # past claims at the same garage from which we call it a busy garage
RING_ID = "ev-network-ring"
CONTEXT_ID = "ev-network-context"
HOUSEHOLD_ID = "ev-network-household"
SOURCE = "history-db"


class HistoryError(ValueError):
    """The past-claims file is unreadable or does not hold pseudonyms only (the message never quotes a value)."""


@dataclass(frozen=True)
class HistoryClaim:
    """One past claim: its id, its date and its identifiers as pseudonyms (type -> pseudonym)."""

    claim_id: str
    date: str
    identifiers: dict[str, str]


def history_available(history_dir: Path) -> bool:
    """True when the folder holds a `claims.json`."""
    return (Path(history_dir) / "claims.json").is_file()


def load_history(history_dir: Path) -> list[HistoryClaim]:
    """Read `claims.json` of the history folder; HistoryError if it is not valid or holds a raw value."""
    path = Path(history_dir) / "claims.json"
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
    except OSError:
        raise HistoryError("history file cannot be read") from None
    except ValueError:
        raise HistoryError("history file is not valid JSON") from None
    if not isinstance(rows, list):
        raise HistoryError("history file must hold a list of claims")
    claims = []
    for row in rows:
        ids = row.get("identifiers") if isinstance(row, dict) else None
        if not isinstance(row, dict) or not isinstance(row.get("claim_id"), str) or not isinstance(ids, dict):
            raise HistoryError("history claim without claim_id or identifiers")
        known = {k: v for k, v in ids.items() if k in ALL_TYPES}
        if not all(is_pseudonym(v) for v in known.values()):
            raise HistoryError("history holds a value that is not a pseudonym")
        claims.append(HistoryClaim(claim_id=row["claim_id"], date=str(row.get("date", "")), identifiers=known))
    return claims


def _own_identifiers(claim: Claim) -> dict[str, str]:
    return claim.identifiers.model_dump(exclude_none=True) if claim.identifiers is not None else {}


def link_graph(claim: Claim, history: list[HistoryClaim]) -> nx.Graph:
    """Graph of claims (the new one and the past ones); an edge joins two claims that share at least 2 identifier
    types, one of them strong, and carries those types in `types`. The garage never counts."""
    mine = {k: v for k, v in _own_identifiers(claim).items() if k in IDENTIFIER_TYPES}
    people = {claim.claim_id: mine}
    people.update({h.claim_id: {k: v for k, v in h.identifiers.items() if k in IDENTIFIER_TYPES}
                   for h in history if h.claim_id != claim.claim_id})
    owners: dict[tuple[str, str], list[str]] = defaultdict(list)
    for claim_id, ids in people.items():
        for kind, value in ids.items():
            owners[(kind, value)].append(claim_id)
    shared: dict[tuple[str, str], set[str]] = defaultdict(set)
    for (kind, _), holders in owners.items():
        for a, b in combinations(sorted(holders), 2):
            shared[(a, b)].add(kind)
    graph = nx.Graph()
    graph.add_nodes_from(people)
    for (a, b), kinds in shared.items():
        if len(kinds) >= RING_MIN_SHARED_TYPES and kinds & set(STRONG_TYPES):
            graph.add_edge(a, b, types=sorted(kinds))
    return graph


def find_ring(graph: nx.Graph, claim_id: str) -> Optional[list[str]]:
    """The largest cluster of at least 3 claims, all linked pairwise, that contains `claim_id`:
    `[claim_id, past claims sorted]`, or None."""
    if claim_id not in graph:
        return None
    around = graph.subgraph(graph[claim_id])
    best = max((sorted(c) for c in nx.find_cliques(around)), key=lambda c: (len(c), [-ord(ch) for ch in "".join(c)]),
               default=None)
    if best is None or len(best) + 1 < RING_MIN_CLAIMS:
        return None
    return [claim_id] + best


def ring_graph(attributes: dict) -> nx.Graph:
    """Small graph for the pages from the attributes of an `ev-network-ring` evidence: claims and the types they share."""
    graph = nx.Graph()
    graph.add_nodes_from(attributes.get("claim_ids", []))
    for pair in attributes.get("pairs", []):
        graph.add_edge(pair["a"], pair["b"], types=list(pair["types"]))
    return graph


def _esc(text: object) -> str:
    return str(text).replace("\\", "\\\\").replace('"', '\\"')


def ring_dot(attributes: dict) -> str:
    """Graphviz DOT text of the ring (for `st.graphviz_chart`): claims as nodes, shared identifier TYPES on the edges.
    The first claim of the ring (the one being decided) is highlighted. No identifier value is drawn."""
    graph = ring_graph(attributes)
    focus = (attributes.get("claim_ids") or [None])[0]
    lines = ["graph {", '  label="";', '  node [fontname="Helvetica", fontsize=10, style=filled, shape=ellipse];',
             '  edge [fontname="Helvetica", fontsize=8];']
    for node in graph.nodes:
        lines.append(f'  "{_esc(node)}" [fillcolor="{"#fecaca" if node == focus else "#e5e7eb"}"];')
    for a, b, data in graph.edges(data=True):
        label = ", ".join(t.replace("_", " ") for t in data["types"])
        lines.append(f'  "{_esc(a)}" -- "{_esc(b)}" [label="{_esc(label)}"];')
    return "\n".join(lines + ["}"]) + "\n"


def _ring_evidence(claim: Claim, graph: nx.Graph, members: list[str]) -> Evidence:
    pairs = [{"a": a, "b": b, "types": graph.edges[a, b]["types"]} for a, b in combinations(members, 2)]
    types = sorted({t for p in pairs for t in p["types"]})
    past = members[1:]
    text = (f"This claim and {len(past)} past claims ({', '.join(past)}) are linked pairwise: every pair of the "
            f"{len(members)} claims shares at least {RING_MIN_SHARED_TYPES} identifier types "
            f"({', '.join(types)}). Indicator, not proof: a human must check these links.")
    return Evidence(evidence_id=RING_ID, source_type="form", source_ref=f"{SOURCE}#ring", claim=text, confidence=1.0,
                    attributes={"modality": "network", "size": len(members), "claim_ids": members, "pairs": pairs,
                                "shared_types": types, "min_shared_types": RING_MIN_SHARED_TYPES})


def _household_evidence(claim: Claim, history: list[HistoryClaim]) -> Optional[Evidence]:
    """Past claims that share 2 or more identifier types with this claim but no strong one (only an address and a
    phone): one household or a shared line, shown as context and never scored."""
    mine = {k: v for k, v in _own_identifiers(claim).items() if k in IDENTIFIER_TYPES}
    members, types = [], set()
    for past in history:
        if past.claim_id == claim.claim_id:
            continue
        shared = {k for k, v in mine.items() if past.identifiers.get(k) == v}
        if len(shared) >= RING_MIN_SHARED_TYPES and not shared & set(STRONG_TYPES):
            members.append(past.claim_id)
            types |= shared
    if not members:
        return None
    members, shared_types = sorted(members), sorted(types)
    text = (f"Context only, no fraud score: {len(members)} past claim(s) ({', '.join(members)}) share "
            f"{' and '.join(k.replace('_', ' ') for k in shared_types)} with this claim and no strong identifier "
            "(bank account, witness, plate): it looks like one household or a shared line.")
    return Evidence(evidence_id=HOUSEHOLD_ID, source_type="form", source_ref=f"{SOURCE}#household", claim=text,
                    confidence=1.0, attributes={"modality": "network", "claim_ids": members, "types": shared_types})


def _context_evidence(claim: Claim, history: list[HistoryClaim]) -> Optional[Evidence]:
    """Weak links (one shared identifier, a garage): counted per type, never scored."""
    mine = _own_identifiers(claim)
    links = {kind: n for kind in ALL_TYPES if kind in mine
             and (n := sum(1 for h in history if h.claim_id != claim.claim_id and h.identifiers.get(kind) == mine[kind]))}
    if not links:
        return None
    parts = [f"{kind.replace('_', ' ')} shared with {n} past claim(s)" for kind, n in links.items()]
    text = "Context only, no fraud score: " + "; ".join(parts) + "."
    if links.get("garage", 0) >= GARAGE_CONTEXT_MIN:
        text += " A busy garage is normal: many honest clients use it."
    elif "garage" in links:
        text += " Sharing a garage is normal."
    return Evidence(evidence_id=CONTEXT_ID, source_type="form", source_ref=f"{SOURCE}#context", claim=text,
                    confidence=1.0, attributes={"modality": "network", "links": links})


def extract_network(claim: Claim, history_dir: Path = DEFAULT_HISTORY) -> tuple[list[Evidence], list[ErrorRecord]]:
    """`ev-network-*` evidences of one claim, or nothing: no identifiers or no history folder -> skipped.

    An unreadable history file is an error record (a human checks), never an exception.
    """
    if not _own_identifiers(claim) or not history_available(history_dir):
        return [], []
    try:
        history = load_history(history_dir)
        graph = link_graph(claim, history)
        members = find_ring(graph, claim.claim_id)
    except HistoryError as exc:
        return [], [ErrorRecord(state=ErrorState.NEEDS_HUMAN_REVIEW, step=STEP, detail=f"past-claims database unusable: {exc}")]
    evidences = [_ring_evidence(claim, graph, members)] if members else []
    evidences += [e for e in (_household_evidence(claim, history), _context_evidence(claim, history)) if e is not None]
    return evidences, []
