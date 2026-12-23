"""Train the learned fraud score on data/scale-test/ and compare it with the rules and the LLM on data/val_v2/.

    python scripts/fraud_model.py            # features (cached in build/), train, validate, write the reports

Training split: the 1,000 claims of data/scale-test/ (labels in expected-results.json). The threshold is chosen by
5-fold cross-validation on that split only. Validation: the 125 claims of data/val_v2/, scored once, nothing tuned
on them. Fraud follows scripts/evaluate.py: positive = `high`, `unknown` left out. The held-out set is not read.
Outputs: reports/fraud_model_weights.json (the model) and reports/fraud_model.json (the numbers).
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import eval_v2  # noqa: E402
import evaluate  # noqa: E402
from vericlaim.fraud_model import FEATURES, features, train  # noqa: E402
from vericlaim.models import Policy  # noqa: E402
from vericlaim.pipeline import process_claim  # noqa: E402

TRAIN = ROOT / "data" / "scale-test"
CACHE = ROOT / "build" / "fraud_features"
WEIGHTS = ROOT / "reports" / "fraud_model_weights.json"
REPORT = ROOT / "reports" / "fraud_model.json"
SEED, FOLDS = 20261222, 5
GRID = [round(0.05 * i, 2) for i in range(1, 20)]


def _read(folder: Path, name: str) -> Any:
    return json.loads((folder / name).read_text(encoding="utf-8"))


def rows_for(name: str, folder: Path, labels: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Features and label of every claim, cached in build/ so a crash does not redo the pipeline runs."""
    cache = CACHE / f"{name}.json"
    if cache.exists():
        cached = json.loads(cache.read_text(encoding="utf-8"))
        if cached["features"] == list(FEATURES):
            return cached["rows"]
    policies = [Policy.model_validate(p) for p in _read(folder, "policies.json")]
    rows = []
    for raw in _read(folder, "claims.json"):
        result = process_claim(raw, policies, folder)
        label = labels[raw["claim_id"]]
        rows.append({"claim_id": raw["claim_id"], "x": features(result.store.evidences), "fraud_risk": label["fraud_risk"],
                     "rules_score": result.decision.fraud_score, "estimate_style": label.get("estimate_style")})
    CACHE.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"features": list(FEATURES), "rows": rows}), encoding="utf-8")
    return rows


def scored(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [r for r in rows if r["fraud_risk"] in ("high", "low")]


def counts(rows: list[dict[str, Any]], key: str, threshold: float) -> dict[str, Any]:
    """Precision, recall and confusion counts of `row[key] >= threshold`, with evaluate.fraud_metrics' definitions."""
    return evaluate.fraud_metrics([{"fraud_risk": r["fraud_risk"], "fraud_score": r[key]} for r in rows], threshold)


def choose_threshold(rows: list[dict[str, Any]]) -> tuple[float, dict[str, Any]]:
    """Out-of-fold probabilities on the training split, then the grid threshold with the best F1.

    Ties are common (the training claims separate cleanly), so the middle of the tied thresholds is taken, not an edge."""
    order = list(range(len(rows)))
    random.Random(SEED).shuffle(order)
    out = [dict(r) for r in rows]
    for k in range(FOLDS):
        test = set(order[k::FOLDS])
        fit = [rows[i] for i in order if i not in test]
        model = train([r["x"] for r in fit], [int(r["fraud_risk"] == "high") for r in fit])
        for i, p in zip(sorted(test), model.proba([rows[i]["x"] for i in sorted(test)])):
            out[i]["p"] = p
    by_t = {t: counts(out, "p", t) for t in GRID}
    top = max(by_t[t]["f1"] or 0 for t in GRID)
    tied = [t for t in GRID if (by_t[t]["f1"] or 0) == top]
    best = tied[len(tied) // 2]
    return best, by_t[best]


def baseline(path: Path, system: str) -> dict[str, Any]:
    return _read(path.parent, path.name)["systems"][system]["fraud"]["0.5"]


def main() -> int:
    eval_v2.check_frozen()
    train_rows = scored(rows_for("scale_test", TRAIN, {r["claim_id"]: r for r in _read(TRAIN, "expected-results.json")}))
    val_rows = rows_for("val_v2", eval_v2.VAL, {r["claim_id"]: r for r in _read(eval_v2.VAL, "labels.json")})
    threshold, cv = choose_threshold(train_rows)
    model = train([r["x"] for r in train_rows], [int(r["fraud_risk"] == "high") for r in train_rows])
    model.threshold = threshold
    model.save(WEIGHTS)
    for r, p in zip(val_rows, model.proba([r["x"] for r in val_rows])):
        r["p"] = p
    styles = sorted({r["estimate_style"] for r in val_rows}, key=str)
    report = {
        "train": {"set": "data/scale-test", "n_scored": len(train_rows),
                  "positives": sum(r["fraud_risk"] == "high" for r in train_rows),
                  "threshold_by_5fold_cv": threshold, "cv_at_threshold": cv},
        "validation": {
            "set": "data/val_v2", "manifest_sha256": eval_v2.check_frozen(),
            "rules_0.5": baseline(ROOT / "reports" / "eval_v2.json", "rules"),
            "llm_0.5": baseline(ROOT / "reports" / "eval_v2_llm.json", "llm:qwen2.5:7b-instruct"),
            "rules_recomputed_0.5": counts(val_rows, "rules_score", 0.5),
            "rules_recomputed_0.3": counts(val_rows, "rules_score", 0.3),   # the rules at a lower threshold, for a fair comparison
            "model_at_cv_threshold": counts(val_rows, "p", threshold),
            "model_0.5": counts(val_rows, "p", 0.5),
            "model_by_estimate_style": {str(s): counts([r for r in val_rows if r["estimate_style"] == s], "p", threshold)
                                        for s in styles},
        },
        "weights": dict(zip(FEATURES, [round(w, 4) for w in model.weights])),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    v = report["validation"]
    for name in ("rules_0.5", "rules_recomputed_0.3", "llm_0.5", "model_at_cv_threshold", "model_0.5"):
        m = v[name]
        print(f"{name:24} tp={m['tp']:3} fp={m['fp']:3} fn={m['fn']:3} tn={m['tn']:3} "
              f"precision={m['precision']} recall={m['recall']}")
    print("threshold (5-fold CV on training):", threshold, "| training CV:", {k: cv[k] for k in ("precision", "recall", "f1")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
