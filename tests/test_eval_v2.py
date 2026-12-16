"""Scoring of the validation set v2 (scripts/eval_v2.py) and the saved report."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _module():
    spec = importlib.util.spec_from_file_location("eval_v2", ROOT / "scripts" / "eval_v2.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _row(decision, route, score, risk, expected_decision="covered", expected_route="automatic"):
    return {"decision": decision, "route": route, "fraud_score": score, "fraud_risk": risk, "latency_ms": 2.0,
            "scenario": "clean", "estimate_style": "usual",
            "expected": {"coverage_decision": expected_decision, "route": expected_route}}


def test_score_counts_a_missing_answer_as_wrong_and_excludes_unknown_fraud():
    module = _module()
    rows = [_row("covered", "automatic", 0.0, "low"), _row(None, None, 0.0, "high"),
            _row("covered", "automatic", 0.4, "unknown")]
    rows += [dict(rows[0], estimate_style=s) for s in ("new", None)]
    result = module.score(rows)
    assert result["decision"]["correct"] == 4 and result["route"]["n"] == 5
    assert result["fraud"]["0.5"]["unknown_excluded"] == 1 and result["fraud"]["0.5"]["fn"] == 1


def test_a_changed_file_stops_the_evaluation(tmp_path):
    module = _module()
    (tmp_path / "a.txt").write_text("x", encoding="utf-8")
    (tmp_path / "MANIFEST.sha256").write_text("0" * 64 + "  a.txt\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="changed since the freeze"):
        module.check_frozen(tmp_path)


def test_the_saved_report_is_for_the_committed_set():
    report = json.loads((ROOT / "reports" / "eval_v2.json").read_text(encoding="utf-8"))
    assert report["manifest_sha256"] == _module().check_frozen() and report["n_claims"] == 125


def test_the_evaluation_runs_on_five_claims():
    module = _module()
    result = module.score(module.rules_rows(module.load()[:5]))
    assert result["decision"]["n"] == result["route"]["n"] == 5 and result["latency_ms"]["max"] > 0
