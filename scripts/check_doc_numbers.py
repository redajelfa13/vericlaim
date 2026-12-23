"""Check that the numbers quoted in the README, the report and the cards match `reports/*.json` and the test count.

    python scripts/check_doc_numbers.py            # exits 1 and lists every mismatch

Each fact is read from a file under `reports/` (or from `pytest --collect-only` for the test count), written the way the
documents write it, and searched in the documents that must quote it. It never edits anything: a mismatch means a document
is stale, fix the document (or re-run the evaluation that writes the JSON).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "report"


def _json(name: str) -> dict:
    return json.loads((ROOT / "reports" / f"{name}.json").read_text(encoding="utf-8"))


def _pct(x: float, digits: int = 1) -> str:
    return f"{x * 100:.{digits}f}"


def test_count() -> tuple[int, int]:
    """`(tests collected, test files)` as pytest sees them."""
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-m", "slow or not slow", "-p", "no:cacheprovider"], cwd=ROOT,
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    total = int(re.search(r"(\d+) tests? collected", out).group(1))
    return total, len(list((ROOT / "tests").glob("test_*.py")))


def module_count() -> tuple[int, int]:
    """`(modules of src/vericlaim/ without __init__.py, .py files of src/vericlaim/extractors/)`."""
    pkg = ROOT / "src" / "vericlaim"
    return len([p for p in pkg.glob("*.py") if p.name != "__init__.py"]), len(list((pkg / "extractors").glob("*.py")))


def facts() -> list[tuple[str, list[str], list[Path]]]:
    """`(name, accepted spellings, documents that must contain one of them)`."""
    metrics = _json("metrics")["groups"]
    held, dev = metrics["held_out_all"], metrics["dev"]
    ring_dev, ring_ind = _json("ring_metrics"), _json("ring_metrics_independent")
    scale, vehide, ocr = _json("scale"), _json("vehide_metrics"), _json("ocr_metrics")["summary"]
    whisper = {r["model"]: r for r in _json("whisper_compare")["results"]}
    robust = _json("robustness")
    tests, files = test_count()
    modules, extractors = module_count()
    cov = _json("coverage")
    darija, darija_plan = _json("darija_asr")["results"], ROOT / "docs" / "plans" / "whisper-darija.md"
    readme, exec_sum = ROOT / "README.md", REPORT / "executive-summary.md"
    r = lambda n: REPORT / n   # noqa: E731
    ring_ind_claim = ring_ind["claim_level"]
    return [
        ("tests collected", [f"{tests} tests"], [exec_sum, r("02-project-description.md"), r("05-models-algorithms-technologies.md"), r("06-modifications-to-the-starter-project.md"), r("07-test-cases-and-protocol.md")]),
        ("test files", [f"{files} test files", f"{files} files"], [r("06-modifications-to-the-starter-project.md"), r("07-test-cases-and-protocol.md")]),
        ("source modules", [f"{modules} modules + `extractors/` ({extractors} files)"], [r("06-modifications-to-the-starter-project.md")]),
        ("Darija kept model WER", [f"{_pct(darija['ychafiqui-small']['prism']['wer'])} %"], [readme, darija_plan]),
        ("Darija stock small WER", [f"{_pct(darija['stock-small']['prism']['wer'])} %"], [readme, darija_plan]),
        ("line coverage", [f"{cov['percent']}%", f"{cov['percent']} %"], [exec_sum, r("07-test-cases-and-protocol.md")]),
        ("held-out decision accuracy", [f"{_pct(held['decision_accuracy'], 0)}%", f"{_pct(held['decision_accuracy'])} %"], [readme, exec_sum, r("08-results-and-metrics.md"), r("11-decision-accuracy-and-human-review-rate.md")]),
        ("held-out decisions correct", [f"{held['n']} of {held['n']}", f"{held['n']}/{held['n']}"], [exec_sum, r("11-decision-accuracy-and-human-review-rate.md")]),
        ("held-out route accuracy", [f"{_pct(held['route_accuracy'])} %", f"{_pct(held['route_accuracy'])}%"], [readme, exec_sum, r("08-results-and-metrics.md"), r("11-decision-accuracy-and-human-review-rate.md")]),
        ("held-out human review rate", [f"{_pct(held['human_review_rate'])}"], [readme, r("11-decision-accuracy-and-human-review-rate.md")]),
        ("held-out fraud routing recall", [f"{_pct(held['fraud_routing']['recall'])}"], [readme, r("10-fraud-detection-performance.md")]),
        ("held-out latency mean", [f"{held['latency_ms']['mean']:.1f} ms", f"{held['latency_ms']['mean']:.1f} /", f"{held['latency_ms']['mean']:.1f}"], [readme, exec_sum, r("12-processing-time-cost-and-limitations.md")]),
        ("dev decision accuracy", [f"{_pct(dev['decision_accuracy'])} %"], [readme]),
        ("ring dev precision and recall", [f"precision {_pct(ring_dev['claim_level']['precision'], 0)} %"], [readme]),
        ("independent ring precision", [_pct(ring_ind_claim["precision"])], [r("10-fraud-detection-performance.md"), exec_sum]),
        ("independent ring recall", [_pct(ring_ind_claim["recall"])], [r("10-fraud-detection-performance.md")]),
        ("independent false positives", [f"{ring_ind_claim['fp']} false positive", f"{ring_ind_claim['fp']} false alarm", f"{ring_ind_claim['fp']} innocent"], [r("10-fraud-detection-performance.md")]),
        ("robustness", [f"{robust['handled']} of {robust['n_attacks']}", f"{robust['handled']}/{robust['n_attacks']}"], [exec_sum, r("08-results-and-metrics.md"), r("12-processing-time-cost-and-limitations.md")]),
        ("scale claims per minute", [f"{scale['claims_per_minute']:,.0f}", f"about {round(scale['claims_per_minute'], -3):,.0f}"], [r("12-processing-time-cost-and-limitations.md")]),
        ("scale mean latency", [f"mean {scale['latency_ms']['mean']:.1f} ms"], [r("12-processing-time-cost-and-limitations.md")]),
        ("scale peak memory", [f"{scale['peak_memory_mb']:.1f}", f"{scale['peak_memory_mb']:.0f}"], [r("12-processing-time-cost-and-limitations.md")]),
        ("YOLO test mAP50", [f"{vehide['test']['map50']}"], [r("08-results-and-metrics.md"), ROOT / "docs" / "MODEL_CARD.md"]),
        ("YOLO test mAP50-95", [f"{vehide['test']['map50_95']}"], [r("08-results-and-metrics.md")]),
        ("YOLO latency", [f"{vehide['latency_cpu']['mean_ms']:.0f} ms", f"{vehide['latency_cpu']['mean_ms']} ms"], [r("08-results-and-metrics.md")]),
        ("OCR clean scan amount", [f"2 of {ocr['scan-clean']['files']}"], [r("08-results-and-metrics.md")]),
        ("Whisper base WER", [f"{whisper['base']['mean_wer']}", f"{_pct(whisper['base']['mean_wer'])} %"], [ROOT / "docs" / "MODEL_CARD.md", r("12-processing-time-cost-and-limitations.md")]),
        ("Whisper small year correct", [f"{whisper['small']['year_correct']} of {whisper['small']['statements']}"], [ROOT / "docs" / "MODEL_CARD.md"]),
        ("appendix latency", [f"{held['latency_ms']['mean']:.1f} ms (95th percentile {held['latency_ms']['p95']:.1f} ms)"], [r("appendix-a-business-impact.md")]),
        ("appendix automatic share", [f"{held['route_counts']['automatic']} of {held['n']} = {_pct(held['route_counts']['automatic'] / held['n'], 0)}%"], [r("appendix-a-business-impact.md")]),
        ("appendix routed to a person", [f"{held['route_counts']['human_review'] + held['route_counts']['fraud_review']} of {held['n']} = {_pct((held['route_counts']['human_review'] + held['route_counts']['fraud_review']) / held['n'], 0)}% ({held['route_counts']['human_review']} human review, {held['route_counts']['fraud_review']} fraud review)"], [r("appendix-a-business-impact.md")]),
        ("appendix route accuracy", [f"{_pct(held['route_accuracy'])}%"], [r("appendix-a-business-impact.md")]),
        ("held-out size", [f"{held['n']} claims"], [r("04-datasets-and-sources.md"), r("13-challenges-and-future-improvements.md")]),
        ("attack count", [f"{robust['n_attacks']}"], [r("04-datasets-and-sources.md"), r("09-examples.md")]),
        ("attack types", [f"{len(robust['by_type'])} attack types", f"{len(robust['by_type'])} kinds"], [r("09-examples.md")]),
        ("attacks handled", [f"{robust['handled']}/{robust['n_attacks']}", f"{robust['handled']} of {robust['n_attacks']}"], [r("09-examples.md")]),
        ("dev decisions", [f"{dev['n']} of {dev['n']}"], [r("09-examples.md")]),
        ("Whisper base WER in the challenges", [f"{whisper['base']['mean_wer']}"], [r("13-challenges-and-future-improvements.md")]),
        ("Whisper small WER", [f"{whisper['small']['mean_wer']}", f"{_pct(whisper['small']['mean_wer'])} %"], [ROOT / "docs" / "MODEL_CARD.md", r("12-processing-time-cost-and-limitations.md")]),
    ]


def check() -> list[str]:
    """Every mismatch, as a readable line; empty when the documents agree with the files."""
    problems = []
    for name, spellings, documents in facts():
        for doc in documents:
            text = doc.read_text(encoding="utf-8")
            if not any(s in text for s in spellings):
                problems.append(f"{doc.relative_to(ROOT) if doc.is_relative_to(ROOT) else doc}: '{name}' should appear as one of {spellings}")
    return problems


if __name__ == "__main__":
    found = check()
    print("\n".join(found) if found else "All quoted numbers match reports/*.json and the test count.")
    sys.exit(1 if found else 0)
