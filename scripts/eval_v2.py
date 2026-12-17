"""Score the rules pipeline on the validation set data/val_v2/ and write `reports/eval_v2.json`.

Same definitions as scripts/evaluate.py (fraud: positive = label `high`, `unknown` labels excluded). Nothing is
tuned on this set. The held-out set of scripts/evaluate.py is not read.

    python scripts/eval_v2.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import evaluate  # noqa: E402
from vericlaim.models import Policy  # noqa: E402

VAL = ROOT / "data" / "val_v2"
REPORT = ROOT / "reports" / "eval_v2.json"
THRESHOLDS = (0.3, 0.5)


def check_frozen(folder: Path = VAL) -> str:
    """Stop if a file differs from MANIFEST.sha256; return the manifest's own hash."""
    manifest = folder / "MANIFEST.sha256"
    listed = dict(line.split("  ", 1)[::-1] for line in manifest.read_text(encoding="utf-8").splitlines())
    present = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() and p != manifest}
    changed = {n for n in present & set(listed) if hashlib.sha256((folder / n).read_bytes()).hexdigest() != listed[n]}
    if changed or present != set(listed):
        raise SystemExit(f"val_v2 changed since the freeze: {sorted(changed | (present ^ set(listed)))[:5]}")
    return hashlib.sha256(manifest.read_bytes()).hexdigest()


def load() -> list[dict[str, Any]]:
    """One item per claim: raw claim, label, policies and base folder (the shape evaluate.run_claim takes)."""
    read = lambda name: json.loads((VAL / name).read_text(encoding="utf-8"))  # noqa: E731
    labels = {r["claim_id"]: r for r in read("labels.json")}
    policies = [Policy.model_validate(p) for p in read("policies.json")]
    return [{"raw": raw, "label": labels[raw["claim_id"]], "policies": policies, "base_dir": VAL}
            for raw in read("claims.json")]


def wilson(correct: int, n: int) -> list[float]:
    """95 % Wilson interval of a proportion."""
    z, p = 1.96, correct / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / (1 + z * z / n)
    return [round(centre - half, 4), round(centre + half, 4)]


def accuracy(rows: list[dict[str, Any]], key: str, expected: str) -> dict[str, Any]:
    correct = sum(1 for r in rows if r[key] == r["expected"][expected])
    if not rows:
        return {"correct": 0, "n": 0, "accuracy": None, "ci95": None}
    return {"correct": correct, "n": len(rows), "accuracy": round(correct / len(rows), 4),
            "ci95": wilson(correct, len(rows))}


def score(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Every metric of one system. A row needs decision, route, fraud_score, fraud_risk, expected, latency_ms,
    scenario and estimate_style. A missing decision or route counts as wrong."""
    def block(group: list[dict[str, Any]]) -> dict[str, Any]:
        return {"decision": accuracy(group, "decision", "coverage_decision"),
                "route": accuracy(group, "route", "route"),
                "fraud": {str(t): evaluate.fraud_metrics(group, t) for t in THRESHOLDS}}

    latency = [r["latency_ms"] for r in rows]
    out = block(rows)
    out["latency_ms"] = {"mean": round(sum(latency) / len(latency), 3), "p50": evaluate._percentile(latency, 0.5),
                         "p95": evaluate._percentile(latency, 0.95), "max": round(max(latency), 3)}
    out["by_estimate_style"] = {s or "no_estimate": block([r for r in rows if r["estimate_style"] == s])
                                for s in ("usual", "new", None)}
    out["by_scenario"] = {s: {"n": len(g), "decision_correct": accuracy(g, "decision", "coverage_decision")["correct"],
                              "route_correct": accuracy(g, "route", "route")["correct"]}
                          for s in sorted({r["scenario"] for r in rows})
                          for g in [[r for r in rows if r["scenario"] == s]]}
    for key, expected, values in (("decision", "coverage_decision", evaluate.DECISIONS), ("route", "route", evaluate.ROUTES)):
        out[f"{key}_confusion"] = evaluate.confusion([r["expected"][expected] for r in rows],
                                                     [r[key] for r in rows], values)
    return out


def save(system: str, result: dict[str, Any], manifest_sha256: str, path: Path = REPORT) -> None:
    """Write one system's result into the report at `path`, keeping the other systems already there."""
    report = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    if report.get("manifest_sha256") != manifest_sha256:
        report = {}
    labels = [item["label"] for item in load()]
    majority = {key: max(sum(1 for x in labels if x[key] == v) for v in {x[key] for x in labels}) / len(labels)
                for key in ("coverage_decision", "route")}
    report.update({"set": "data/val_v2", "manifest_sha256": manifest_sha256, "n_claims": len(labels),
                   "majority_class_accuracy": {k: round(v, 4) for k, v in majority.items()}})
    report.setdefault("systems", {})[system] = result
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")


def rules_rows(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    evaluate.run_claim(items[0])  # warm-up, so that loading is not counted in the first latency
    rows = []
    for item in items:
        row = evaluate.run_claim(item)
        row["scenario"], row["estimate_style"] = item["label"]["scenario"], item["label"]["estimate_style"]
        rows.append(row)
    return rows


def main() -> int:
    digest = check_frozen()
    rows = rules_rows(load())
    result = score(rows)
    result.update({"code_commit": evaluate._git_commit(), "hardware": evaluate.hardware(),
                   "claims": [{k: r[k] for k in ("claim_id", "scenario", "estimate_style", "decision", "route",
                                                 "fraud_score", "errors", "latency_ms")} for r in rows]})
    save("rules", result, digest)
    print(json.dumps({k: result[k] for k in ("decision", "route", "fraud", "latency_ms")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
