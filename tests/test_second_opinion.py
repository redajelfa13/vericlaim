"""The second opinion is shown beside the decision and never changes it; dirham estimates are flagged, not converted."""
import json
from pathlib import Path

import pytest

from vericlaim import pipeline
from vericlaim.extractors.estimate import extract_estimate
from vericlaim.models import Policy
from vericlaim.second_opinion import summary

ROOT = Path(__file__).resolve().parents[1]


def _run(folder: str) -> list[pipeline.PipelineResult]:
    data = ROOT / "data" / folder
    policies = [Policy.model_validate(p) for p in json.loads((data / "policies.json").read_text(encoding="utf-8"))]
    raws = json.loads((data / "claims.json").read_text(encoding="utf-8"))
    return [pipeline.process_claim(raw, policies, data) for raw in raws]


@pytest.mark.parametrize("folder", ["synthetic-dataset", "demo-ring"])
def test_decisions_and_scores_are_the_same_with_or_without_the_second_opinion(folder, monkeypatch):
    with_it = _run(folder)
    monkeypatch.setattr(pipeline, "second_opinion", lambda *a, **k: {})
    without = _run(folder)
    for a, b in zip(with_it, without):
        assert a.decision == b.decision and a.rule == b.rule and a.store == b.store
        assert "probability" in a.second_opinion["fraud_model"] and b.second_opinion == {}


def test_a_crash_in_the_second_opinion_does_not_change_the_decision(monkeypatch):
    normal = _run("synthetic-dataset")

    def boom(*a, **k):
        raise RuntimeError("model file missing")

    monkeypatch.setattr(pipeline, "second_opinion", boom)
    for a, b in zip(normal, _run("synthetic-dataset")):
        assert a.decision == b.decision and b.second_opinion == {}


def test_the_ring_graph_finds_the_demo_ring_and_the_json_carries_it():
    (result,) = _run("demo-ring")
    ring = result.second_opinion["ring_graph"]
    assert ring["in_ring"] and len(ring["members"]) >= 2
    assert result.to_json_dict()["second_opinion"] == result.second_opinion


def test_summary_line():
    line = summary({"fraud_model": {"probability": 0.81, "high_risk": True},
                    "ring_graph": {"in_ring": False, "members": []}, "hints": {"injuries": False}})
    assert line == "fraud model 0.81 (high risk); ring graph: no ring; injuries said to be absent in the description"
    assert summary({}) == "-"


@pytest.mark.parametrize("amount, flagged", [("4 500 DH", True), ("12.300,50 MAD", True), ("environ 12 euros", False)])
def test_a_dirham_estimate_is_flagged_as_another_currency_not_converted(tmp_path, amount, flagged):
    f = tmp_path / "estimate.txt"
    f.write_text(f"Montant total TTC: {amount}\nDate du devis: 2026-11-18\n", encoding="utf-8")
    evidences, errors = extract_estimate(f)
    assert "ev-pdf-estimate-amount" not in {e.evidence_id for e in evidences}
    assert ("different currency, cannot compare" in errors[0].detail) is flagged


def test_the_voice_dirham_flag_changes_no_decision_or_score():
    from vericlaim.arbiter import decide_with_rule
    from vericlaim.fraud import score_fraud
    from vericlaim.models import Evidence
    flag = Evidence(evidence_id="ev-audio-amount-other-currency", source_type="audio", source_ref="s.wav#transcript",
                    claim="The voice statement gives an amount in dirhams (4500 MAD): different currency, cannot compare "
                          "with the euro amounts.", confidence=0.8, attributes={"amount": 4500, "currency": "MAD"})
    for result in _run("synthetic-dataset"):
        flagged = result.store.model_copy(update={"evidences": [*result.store.evidences, flag]})
        assert decide_with_rule(flagged, result.decision.errors) == decide_with_rule(result.store, result.decision.errors)
        assert score_fraud(flagged.evidences) == score_fraud(result.store.evidences)
