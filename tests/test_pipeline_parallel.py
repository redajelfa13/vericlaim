"""Per-step timeouts, parallel extractors and traces of the pipeline (D24, D30)."""
import json
import time
from pathlib import Path

from vericlaim import pipeline
from vericlaim.cli import main
from vericlaim.models import ErrorState, Policy
from vericlaim.pipeline import process_claim

ROOT = Path(__file__).resolve().parents[1]
SYNTHETIC = ROOT / "data" / "synthetic-dataset"
RAW = json.loads((SYNTHETIC / "claims.json").read_text(encoding="utf-8"))
POLICIES = [Policy.model_validate(p) for p in json.loads((SYNTHETIC / "policies.json").read_text(encoding="utf-8"))]
STEPS = ["validation", "form", "estimate", "vision", "rag", "consistency", "fraud", "store", "arbiter", "citation_check",
         "rag_check", "second_opinion"]


def test_slow_agent_times_out_and_claim_still_decided(monkeypatch):
    real = pipeline.extract_estimate

    def slow(path):
        time.sleep(2)
        return real(path)

    monkeypatch.setattr(pipeline, "extract_estimate", slow)
    started = time.perf_counter()
    r = process_claim(RAW[0], POLICIES, SYNTHETIC, step_timeout_s=0.2)
    assert time.perf_counter() - started < 1.5  # the claim did not wait for the slow step
    assert (r.decision.decision, r.decision.route) == ("undetermined", "human_review")
    assert ErrorState.AGENT_TIMEOUT in {e.state for e in r.decision.errors}
    assert any("estimate" in e.detail and "timed out" in e.detail for e in r.decision.errors)
    entry = next(t for t in r.trace if t["step"] == "estimate")
    assert entry["status"] == "timeout" and entry["duration_ms"] >= 200


def test_form_and_estimate_run_in_parallel(monkeypatch):
    real_form, real_estimate = pipeline.extract_form, pipeline.extract_estimate

    def slow_form(*args):
        time.sleep(0.4)
        return real_form(*args)

    def slow_estimate(path):
        time.sleep(0.4)
        return real_estimate(path)

    monkeypatch.setattr(pipeline, "extract_form", slow_form)
    monkeypatch.setattr(pipeline, "extract_estimate", slow_estimate)
    started = time.perf_counter()
    r = process_claim(RAW[0], POLICIES, SYNTHETIC)
    assert time.perf_counter() - started < 0.7  # two 0.4 s steps overlapped (sequentially they would take 0.8 s)
    assert (r.decision.decision, r.decision.route) == ("covered", "automatic") and r.decision.errors == []
    assert r.timings_ms["form"] >= 400 and r.timings_ms["estimate"] >= 400


def test_a_hung_step_does_not_keep_the_process_alive(monkeypatch):
    monkeypatch.setattr(pipeline, "extract_form", lambda *a: time.sleep(30))
    started = time.perf_counter()
    r = process_claim(RAW[0], POLICIES, SYNTHETIC, step_timeout_s=0.1)
    assert time.perf_counter() - started < 1.0 and r.decision.route == "human_review"


def test_trace_has_one_entry_per_step_with_status_and_duration():
    r = process_claim(RAW[2], POLICIES, SYNTHETIC)
    assert [t["step"] for t in r.trace] == STEPS
    for entry in r.trace:
        assert entry["status"] == "ok" and entry["duration_ms"] >= 0 and entry["error"] is None
    by_step = {t["step"]: t for t in r.trace}
    assert "ev-form-amount" in by_step["form"]["output_ids"] and "ev-pdf-estimate-date" in by_step["estimate"]["output_ids"]
    assert "inconsistent" in by_step["consistency"]["summary"] and "0.8" in by_step["fraud"]["summary"]
    assert "fraud_review" in by_step["arbiter"]["summary"] and "rule 4" in by_step["arbiter"]["summary"]
    assert by_step["arbiter"]["output_ids"] == r.decision.citations


def test_trace_marks_a_crashing_step_as_error(monkeypatch):
    monkeypatch.setattr(pipeline, "audit", lambda evidences: 1 / 0)
    r = process_claim(RAW[0], POLICIES, SYNTHETIC)
    entry = next(t for t in r.trace if t["step"] == "consistency")
    assert entry["status"] == "error" and "ZeroDivisionError" in entry["error"]


def test_trace_is_in_the_result_json_and_skips_steps_that_did_not_run():
    r = process_claim(RAW[1], POLICIES, SYNTHETIC)  # CLM-SYN-002 has no estimate
    assert "estimate" not in [t["step"] for t in r.trace] and "vision" in [t["step"] for t in r.trace]
    assert r.to_json_dict()["trace"] == r.trace


def test_cli_writes_one_jsonl_trace_per_claim(tmp_path, capsys):
    assert main(["--all", "--out", str(tmp_path / "res"), "--traces", str(tmp_path / "traces")]) == 0
    files = sorted(p.name for p in (tmp_path / "traces").iterdir())
    assert files == ["CLM-SYN-001.jsonl", "CLM-SYN-002.jsonl", "CLM-SYN-003.jsonl", "CLM-SYN-004.jsonl"]
    lines = (tmp_path / "traces" / "CLM-SYN-003.jsonl").read_text(encoding="utf-8").splitlines()
    entries = [json.loads(line) for line in lines]
    assert [e["step"] for e in entries] == STEPS
    assert all(e["claim_id"] == "CLM-SYN-003" and e["status"] == "ok" for e in entries)
    assert str(tmp_path / "traces" / "CLM-SYN-003.jsonl") in capsys.readouterr().out
