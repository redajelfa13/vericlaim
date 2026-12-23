"""Weighted-graph ring detection (offline comparison with the rule of network.py; not used by the pipeline).

Each pair of claims that shares identifiers gets an edge weighted by what it shares: a bank account or a witness
counts most, a plate less (families and fleets share cars), a phone less again, an address or a garage least. Edges
below `min_weight` are dropped; every connected group of at least `min_size` claims that remains is a ring. Unlike
the "every pair" rule, this finds a star (a hub linked to each member) and a ring held together by a witness at
one garage. `min_weight` is chosen on data/rings_v3/tune only (scripts/evaluate_rings_v3.py).
"""
from __future__ import annotations

from collections import defaultdict
from itertools import combinations

import networkx as nx

from vericlaim.network import HistoryClaim

WEIGHTS = {"bank_account": 1.0, "witness": 1.0, "plate": 0.6, "phone": 0.5, "address": 0.3, "garage": 0.3}


def build_graph(claims: list[HistoryClaim]) -> nx.Graph:
    """One node per claim; an edge for every pair sharing a value, with `weight` and the shared `types`."""
    owners: dict[tuple[str, str], list[str]] = defaultdict(list)
    for c in claims:
        for kind, value in c.identifiers.items():
            if kind in WEIGHTS:
                owners[(kind, value)].append(c.claim_id)
    shared: dict[tuple[str, str], set[str]] = defaultdict(set)
    for (kind, _), holders in owners.items():
        for a, b in combinations(sorted(set(holders)), 2):
            shared[(a, b)].add(kind)
    graph = nx.Graph()
    graph.add_nodes_from(c.claim_id for c in claims)
    for (a, b), kinds in shared.items():
        graph.add_edge(a, b, weight=round(sum(WEIGHTS[k] for k in kinds), 3), types=sorted(kinds))
    return graph


def detect(claims: list[HistoryClaim], min_weight: float, min_size: int = 3) -> list[set[str]]:
    """The rings: connected groups of at least `min_size` claims over edges of weight >= `min_weight`."""
    graph = build_graph(claims)
    strong = nx.Graph()
    strong.add_edges_from((a, b) for a, b, w in graph.edges(data="weight") if w >= min_weight)
    return [set(group) for group in nx.connected_components(strong) if len(group) >= min_size]
