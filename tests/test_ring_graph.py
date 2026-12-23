"""Weighted-graph ring detection on small hand-built groups, and the committed comparison report."""
import json
from pathlib import Path

from vericlaim.network import HistoryClaim
from vericlaim.pseudonym import pseudonymize
from vericlaim.ring_graph import build_graph, detect

ROOT = Path(__file__).resolve().parents[1]
MIN_WEIGHT = json.loads((ROOT / "reports" / "rings_v3.json").read_text(encoding="utf-8"))["tune"]["chosen_min_weight"]


def claim(cid: str, **shared: str) -> HistoryClaim:
    """A claim with its own values for every type, except those given in `shared` (a token shared on purpose)."""
    own = {t: f"{cid}/{t}" for t in ("plate", "witness", "bank_account", "address", "garage")}
    own["phone"] = "000" + str(int.from_bytes(cid.encode(), "big") % 10**9)
    own.update(shared)
    return HistoryClaim(claim_id=cid, date="2026-01-01", identifiers={k: pseudonymize(k, v) for k, v in own.items()})


def found(claims: list[HistoryClaim]) -> set[str]:
    return set().union(*detect(claims, MIN_WEIGHT)) if claims else set()


def test_edge_weight_adds_up_the_shared_types():
    a, b = claim("A", bank_account="x", phone="0001"), claim("B", bank_account="x", phone="0001")
    edge = build_graph([a, b]).edges["A", "B"]
    assert edge["types"] == ["bank_account", "phone"] and edge["weight"] == 1.5


def test_a_star_and_a_witness_at_one_garage_are_rings():
    hub = claim("H", bank_account="b", witness="w", plate="p", phone="0009")
    spokes = [claim("S1", bank_account="b", phone="0009"), claim("S2", witness="w", plate="p"),
              claim("S3", bank_account="b", address="h/address")]
    assert found([hub, *spokes]) == {"H", "S1", "S2", "S3"}
    staged = [claim(f"W{i}", witness="same", garage="g") for i in range(4)]
    assert found(staged) == {f"W{i}" for i in range(4)}


def test_households_family_cars_fleets_and_busy_garages_are_not_rings():
    household = [claim(f"H{i}", address="home", phone="0001") for i in range(3)]
    family_car = [claim(f"F{i}", plate="car", address="home2") for i in range(3)]
    fleet = [claim(f"R{i}", phone="0002", address="depot") for i in range(5)]
    garage = [claim(f"G{i}", garage="busy") for i in range(10)]
    assert found(household + family_car + fleet + garage) == set()


def test_two_claims_never_make_a_ring():
    assert found([claim("A", bank_account="x", witness="y"), claim("B", bank_account="x", witness="y")]) == set()


def test_report_scores_both_methods_on_the_same_test_claims():
    report = json.loads((ROOT / "reports" / "rings_v3.json").read_text(encoding="utf-8"))
    test = report["test"]
    for name in ("rule", "graph"):
        m = test[name]
        assert m["tp"] + m["fp"] + m["fn"] + m["tn"] == test["claims"]
    assert report["tune"]["chosen_min_weight"] in report["tune"]["tied"]
