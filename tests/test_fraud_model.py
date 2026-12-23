"""The learned fraud score: features read from evidences, the numpy logistic regression, and its saved weights."""
import json
from pathlib import Path

import pytest

from vericlaim.fraud_model import FEATURES, Model, features, train
from vericlaim.models import Evidence

ROOT = Path(__file__).resolve().parents[1]


def ev(evidence_id: str, **attributes) -> Evidence:
    return Evidence(evidence_id=evidence_id, source_type="form", claim="x", confidence=1.0, attributes=attributes)


def named(evidences: list[Evidence]) -> dict[str, float]:
    return dict(zip(FEATURES, features(evidences)))


def test_features_of_an_inflated_estimate_dated_before_the_incident():
    f = named([ev("ev-form-amount", amount_eur=3000.0), ev("ev-pdf-estimate-amount", amount_eur=1500),
               ev("ev-form-incident-date", incident_date="2026-07-13"), ev("ev-pdf-estimate-date", estimate_date="2026-07-05")])
    assert f["amount_mismatch"] == 1 and f["amount_log_ratio"] == pytest.approx(0.6931, abs=1e-4)
    assert f["estimate_before_incident"] == 1 and f["days_after_incident"] == pytest.approx(-8 / 30)
    assert f["amount_not_read"] == f["date_not_read"] == f["no_estimate"] == f["late_estimate"] == 0


def test_an_unread_estimate_is_flagged_not_guessed():
    f = named([ev("ev-form-amount", amount_eur=1000.0), ev("ev-pdf-estimate-zone", zone="pare-chocs")])
    assert f["amount_not_read"] == 1 and f["date_not_read"] == 1 and f["no_estimate"] == 0
    assert f["amount_log_ratio"] == 0 and f["days_after_incident"] == 0
    assert named([ev("ev-form-amount", amount_eur=1000.0)])["no_estimate"] == 1


def test_a_ring_and_a_late_estimate_are_features():
    f = named([ev("ev-network-ring", size=4), ev("ev-form-incident-date", incident_date="2026-01-01"),
               ev("ev-pdf-estimate-date", estimate_date="2026-03-15")])
    assert f["ring"] == 1 and f["late_estimate"] == 1 and f["days_after_incident"] == 2.0   # clipped at 60 days


def test_logistic_regression_learns_a_separable_set_and_round_trips(tmp_path):
    x = [[float(i % 2), float(i % 3 == 0)] + [0.0] * (len(FEATURES) - 2) for i in range(60)]
    y = [i % 2 for i in range(60)]
    model = train(x, y)
    p = model.proba(x)
    assert all((pi >= 0.5) == bool(yi) for pi, yi in zip(p, y))
    model.threshold = 0.4
    model.save(tmp_path / "m.json")
    again = Model.load(tmp_path / "m.json")
    assert again.threshold == 0.4 and again.proba(x) == pytest.approx(p)


def test_saved_weights_for_other_features_are_refused(tmp_path):
    path = tmp_path / "m.json"
    path.write_text(json.dumps({"features": ["old"], "mean": [0], "scale": [1], "weights": [1], "bias": 0,
                                "threshold": 0.5}), encoding="utf-8")
    with pytest.raises(ValueError, match="retrain"):
        Model.load(path)


def test_committed_report_matches_the_committed_weights():
    """reports/fraud_model.json was written with reports/fraud_model_weights.json, on the same 101 scored claims."""
    report = json.loads((ROOT / "reports" / "fraud_model.json").read_text(encoding="utf-8"))
    model = Model.load(ROOT / "reports" / "fraud_model_weights.json")
    v = report["validation"]
    assert report["train"]["set"] == "data/scale-test" and v["set"] == "data/val_v2"
    assert model.threshold == report["train"]["threshold_by_5fold_cv"]
    for key in ("rules_0.5", "llm_0.5", "model_at_cv_threshold"):
        m = v[key]
        assert m["n_scored"] == 101 and m["tp"] + m["fn"] == 27
    assert v["rules_recomputed_0.5"]["tp"] == v["rules_0.5"]["tp"]   # this run agrees with reports/eval_v2.json
