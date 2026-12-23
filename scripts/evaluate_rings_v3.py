"""Compare the ring rule of network.py with the weighted-graph detector on data/rings_v3/ -> reports/rings_v3.json.

    python scripts/evaluate_rings_v3.py

`min_weight` of the graph detector is chosen on the tune split (best F1, middle of ties); both methods are then scored
once on the test split. Claim level: a claim is positive when truth.json puts it in a planted ring, flagged when the
method puts it in a ring. The rule is run leave one out, as in scripts/evaluate_rings.py. This set never reads the
frozen ring sets (data/history, data/eval-rings) or their label files.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vericlaim.models import Claim  # noqa: E402
from vericlaim.network import HistoryClaim, find_ring, link_graph, load_history  # noqa: E402
from vericlaim.ring_graph import WEIGHTS, detect  # noqa: E402

SET = ROOT / "data" / "rings_v3"
REPORT = ROOT / "reports" / "rings_v3.json"
GRID = [round(0.1 * i, 1) for i in range(3, 21)]


def rule_flags(history: list[HistoryClaim]) -> set[str]:
    """Claims the current rule puts in a ring, each checked against all the others."""
    flagged = set()
    for past in history:
        claim = Claim.model_validate({"claim_id": past.claim_id, "policy_id": "P", "incident": {"date": "2026-01-01"},
                                      "identifiers": past.identifiers})
        if find_ring(link_graph(claim, [h for h in history if h.claim_id != past.claim_id]), past.claim_id):
            flagged.add(past.claim_id)
    return flagged


def score(flagged: set[str], history: list[HistoryClaim], truth: dict[str, Any]) -> dict[str, Any]:
    positives = set().union(*map(set, truth["rings"].values()))
    tp, fp, fn = len(flagged & positives), len(flagged - positives), len(positives - flagged)
    tn = len(history) - tp - fp - fn
    precision = round(tp / (tp + fp), 4) if tp + fp else None
    recall = round(tp / (tp + fn), 4) if tp + fn else None
    f1 = round(2 * precision * recall / (precision + recall), 4) if precision and recall else 0.0
    groups = {name: f"{len(flagged & set(m))}/{len(m)}" for kind in ("rings", "decoys") for name, m in truth[kind].items()}
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": precision, "recall": recall, "f1": f1,
            "flagged_by_group": groups}


def load(split: str) -> tuple[list[HistoryClaim], dict[str, Any]]:
    return load_history(SET / split), json.loads((SET / split / "truth.json").read_text(encoding="utf-8"))


def graph_flags(history: list[HistoryClaim], min_weight: float) -> set[str]:
    return set().union(*detect(history, min_weight)) if history else set()


def main() -> int:
    tune, tune_truth = load("tune")
    by_w = {w: score(graph_flags(tune, w), tune, tune_truth) for w in GRID}
    top = max(r["f1"] for r in by_w.values())
    tied = [w for w in GRID if by_w[w]["f1"] == top]
    min_weight = tied[len(tied) // 2]
    test, test_truth = load("test")
    report = {
        "set": "data/rings_v3", "weights": WEIGHTS,
        "tune": {"min_weight_grid": GRID, "f1_by_min_weight": {str(w): by_w[w]["f1"] for w in GRID},
                 "chosen_min_weight": min_weight, "tied": tied, "rule": score(rule_flags(tune), tune, tune_truth)},
        "test": {"claims": len(test), "rule": score(rule_flags(test), test, test_truth),
                 "graph": score(graph_flags(test, min_weight), test, test_truth)},
        "caveat": "Synthetic set written by the author of the graph detector: not an independent test.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("min_weight chosen on tune:", min_weight, "(tied:", tied, ")")
    for name in ("rule", "graph"):
        m = report["test"][name]
        print(f"test {name:5} tp={m['tp']:3} fp={m['fp']:3} fn={m['fn']:3} tn={m['tn']:3} "
              f"precision={m['precision']} recall={m['recall']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
