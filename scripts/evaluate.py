"""Evaluate VeriClaim against labelled claims and write `reports/metrics.json`, `reports/metrics.md` and figures.

Protocol (docs/decisions.md, "Evaluation protocol"): every metric is reported separately for 4 groups:
  dev                      the 4 cases of data/synthetic-dataset/ (design set, labels visible)
  held_out_hand_labelled   the 16 claims of data/eval/claims.json
  held_out_generated       the 40 claims of data/eval/generated/
  held_out_all             the 56 held-out claims together
The hand-labelled held-out claims were labelled by the team (Reda, Marwa), not by a claims handler (D31); a claim whose label says the rules are expected to disagree has
a `notes` field. Fraud metrics follow D12: positive = label `high`, predicted positive = score >= threshold
(whatever the route), `unknown` labels excluded and counted; reported at 0.3, 0.5 (official) and 0.7.

By default only the dev group runs. The held-out groups run only with `--held-out`, once, after the rules are
final; the frozen hashes are checked first and the run stops if any held-out file changed.

Usage (from the repository root):
  python scripts/evaluate.py                 # dev only
  python scripts/evaluate.py --held-out      # dev + the three held-out groups (run once)
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))  # also works without `pip install -e .`

from vericlaim.evidence_store import invalid_citations  # noqa: E402
from vericlaim.models import Decision, EvidenceStore, Policy  # noqa: E402
from vericlaim.pipeline import process_claim  # noqa: E402

DEV_DIR = ROOT / "data" / "synthetic-dataset"
EVAL_DIR = ROOT / "data" / "eval"
GROUPS = {
    "dev": [DEV_DIR],
    "held_out_hand_labelled": [EVAL_DIR],
    "held_out_generated": [EVAL_DIR / "generated"],
    "held_out_all": [EVAL_DIR, EVAL_DIR / "generated"],
}
HELD_OUT = [g for g in GROUPS if g != "dev"]
THRESHOLDS = (0.3, 0.5, 0.7)
OFFICIAL_THRESHOLD = 0.5
DECISIONS = ["covered", "not_covered", "undetermined"]
ROUTES = ["automatic", "human_review", "fraud_review"]
CONFLICTS = {"photo": ("photo_side_conflict", "ev-photo"), "voice": ("voice_date_conflict", "ev-audio")}


# ---------------------------------------------------------------- loading
def load_group(name: str) -> tuple[list[dict[str, Any]], list[str]]:
    """The labelled items of a group: raw claim, label, policies and base folder (no pipeline run)."""
    items, sources = [], []
    for folder in GROUPS[name]:
        claims = json.loads((folder / "claims.json").read_text(encoding="utf-8"))
        labels = {r["claim_id"]: r for r in json.loads((folder / "expected-results.json").read_text(encoding="utf-8"))}
        policies = [Policy.model_validate(p) for p in json.loads((folder / "policies.json").read_text(encoding="utf-8"))]
        for raw in claims:
            items.append({"raw": raw, "label": labels[raw["claim_id"]], "policies": policies, "base_dir": folder})
        sources.append(folder.relative_to(ROOT).as_posix())
    return items, sources


def check_frozen() -> None:
    """Stop if a held-out file changed since the freeze (data/eval/FROZEN.sha256)."""
    frozen = EVAL_DIR / "FROZEN.sha256"
    listed = {}
    for line in frozen.read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        listed[name] = digest
    present = {p.relative_to(EVAL_DIR).as_posix() for p in EVAL_DIR.rglob("*") if p.is_file() and p != frozen}
    changed = [n for n, d in listed.items() if not (EVAL_DIR / n).is_file()
               or hashlib.sha256((EVAL_DIR / n).read_bytes()).hexdigest() != d]
    if changed or present != set(listed):
        raise SystemExit(f"held-out set changed since the freeze: {sorted(set(changed) | (present ^ set(listed)))[:5]}")


# ---------------------------------------------------------------- one claim
def run_claim(item: dict[str, Any]) -> dict[str, Any]:
    """Run the pipeline on one claim and keep what the metrics need."""
    t0, c0 = time.perf_counter(), time.process_time()
    result = process_claim(item["raw"], item["policies"], item["base_dir"]).to_json_dict()
    wall_ms, cpu_s = (time.perf_counter() - t0) * 1000, time.process_time() - c0
    decision = Decision.model_validate(result["decision"])
    store = EvidenceStore.model_validate(result["evidence_store"])
    label = item["label"]
    issues = list(store.consistency.issues) if store.consistency else []
    evidence_ids = [e.evidence_id for e in store.evidences]
    rag = result.get("rag") or {}
    return {
        "claim_id": decision.claim_id, "scenario": label.get("scenario", "dev"), "has_note": bool(label.get("notes")),
        "expected": {k: label.get(k) for k in ("coverage_decision", "route", "fraud_risk", "required_citations",
                                                "eligible_amount_eur")},
        "decision": decision.decision, "route": decision.route, "fraud_score": decision.fraud_score,
        "fraud_label": decision.fraud_label, "fraud_risk": label["fraud_risk"], "citations": decision.citations,
        "invalid_citations": invalid_citations(store, decision.citations),
        "eligible_amount_eur": decision.eligible_amount_eur, "rule": (result.get("rule") or {}).get("id"),
        "consistency": store.consistency.status if store.consistency else None, "consistency_issues": issues,
        "modalities": {"photo": any(i.startswith("ev-photo") for i in evidence_ids),
                       "voice": any(i.startswith("ev-audio") for i in evidence_ids)},
        "errors": [e.state.value if hasattr(e.state, "value") else str(e.state) for e in decision.errors],
        "failed_steps": [t["step"] for t in result.get("trace", []) if t.get("status") != "ok"],
        "rag_recall": rag.get("recall"), "rag_agrees": result.get("rag_agrees_with_rules"),
        "rag_v2_agrees": result.get("rag_v2_agrees_with_rules"),
        "step_ms": {k: v for k, v in result.get("timings_ms", {}).items() if k != "total"},
        "latency_ms": round(wall_ms, 3), "cpu_s": cpu_s,
    }


# ---------------------------------------------------------------- metrics
def _rate(num: int, den: int) -> Optional[float]:
    return round(num / den, 4) if den else None


def _percentile(values: list[float], q: float) -> Optional[float]:
    """Linear-interpolation percentile (same as numpy's default)."""
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return round(s[lo] + (s[hi] - s[lo]) * (k - lo), 3)


def confusion(expected: list[str], predicted: list[str], labels: list[str]) -> dict[str, Any]:
    """Rows = expected, columns = predicted."""
    matrix = [[sum(1 for e, p in zip(expected, predicted) if e == r and p == c) for c in labels] for r in labels]
    return {"labels": labels, "rows_expected_columns_predicted": matrix}


def fraud_metrics(rows: list[dict[str, Any]], threshold: float) -> dict[str, Any]:
    """D12: positive = label `high`, predicted = score >= threshold; `unknown` labels excluded and counted.

    Precision, recall or F1 are `None` when undefined (no predicted or no actual positive), never 0 or 1."""
    scored = [r for r in rows if r["fraud_risk"] in ("high", "low")]
    tp = sum(1 for r in scored if r["fraud_risk"] == "high" and r["fraud_score"] >= threshold)
    fp = sum(1 for r in scored if r["fraud_risk"] == "low" and r["fraud_score"] >= threshold)
    fn = sum(1 for r in scored if r["fraud_risk"] == "high" and r["fraud_score"] < threshold)
    tn = len(scored) - tp - fp - fn
    precision, recall = _rate(tp, tp + fp), _rate(tp, tp + fn)
    f1 = round(2 * precision * recall / (precision + recall), 4) if precision and recall else (
        0.0 if precision == 0 or recall == 0 else None)
    return {"threshold": threshold, "n_scored": len(scored), "unknown_excluded": len(rows) - len(scored),
            "tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": precision, "recall": recall, "f1": f1}


def _fraud_routing(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Second table of D12: label `high` vs route `fraud_review` (unknown excluded)."""
    as_scores = [dict(r, fraud_score=1.0 if r["route"] == "fraud_review" else 0.0) for r in rows]
    m = fraud_metrics(as_scores, threshold=0.5)
    m.pop("threshold")
    return m


def _is_conflict(issue: str, prefix: str) -> bool:
    """A cross-modal CONFLICT issue of that modality. Photo: the side-conflict sentence of consistency.py
    ("Damage seen in the photo ... is on a different ... side"), not the "no photo shows any damage" one.
    Voice: every issue citing an `ev-audio-*` evidence is a conflict with another source."""
    if prefix == "ev-photo":
        return issue.startswith("Damage seen in the photo") and "different" in issue
    return prefix in issue


def _conflicts(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Photo / voice conflict detection: a conflict scenario is detected when a conflict issue of that modality
    is raised; a false alarm is such an issue on another claim that has the modality. For photos, the separate
    "damage declared but no photo shows any" issue is counted on its own (`no_damage_shown`)."""
    out = {}
    for modality, (scenario, prefix) in CONFLICTS.items():
        flagged = lambda r: any(_is_conflict(i, prefix) for i in r["consistency_issues"])  # noqa: E731,B023  (used inside this iteration only)
        conflicts = [r for r in rows if r["scenario"] == scenario]
        others = [r for r in rows if r["scenario"] != scenario and r["modalities"][modality]]
        detected = sum(1 for r in conflicts if flagged(r))
        alarms = sum(1 for r in others if flagged(r))
        out[modality] = {"n_conflicts": len(conflicts), "detected": detected, "recall": _rate(detected, len(conflicts)),
                         "n_other_claims_with_modality": len(others), "false_alarms": alarms,
                         "false_alarm_rate": _rate(alarms, len(others))}
    out["photo"]["no_damage_shown"] = sum(1 for r in rows for i in r["consistency_issues"]
                                          if i.startswith("Damage is declared") and "no photo shows any" in i)
    return out


def group_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Every metric of the protocol for one group of evaluated claims."""
    n = len(rows)
    exp_dec = [r["expected"]["coverage_decision"] for r in rows]
    exp_route = [r["expected"]["route"] for r in rows]
    dec_ok = [r["decision"] == e for r, e in zip(rows, exp_dec)]
    route_ok = [r["route"] == e for r, e in zip(rows, exp_route)]
    clause_ids = lambda cites: {c for c in cites if c.startswith("C-")}  # noqa: E731
    recall_ok = [set(r["expected"]["required_citations"]) <= clause_ids(r["citations"]) for r in rows]
    with_amount = [r for r in rows if r["expected"]["eligible_amount_eur"] is not None]
    amount_ok = sum(1 for r in with_amount if r["eligible_amount_eur"] is not None
                    and abs(r["eligible_amount_eur"] - r["expected"]["eligible_amount_eur"]) < 0.01)
    rag = [r["rag_recall"] for r in rows if r["rag_recall"] is not None]
    agrees = [r["rag_agrees"] for r in rows if r["rag_agrees"] is not None]
    agrees2 = [r["rag_v2_agrees"] for r in rows if r["rag_v2_agrees"] is not None]
    lat = [r["latency_ms"] for r in rows]
    steps = sorted({s for r in rows for s in r["step_ms"]})
    per_scenario: dict[str, dict[str, Any]] = {}
    for r, d, ro in zip(rows, dec_ok, route_ok):
        s = per_scenario.setdefault(r["scenario"], {"n": 0, "decision_and_route_correct": 0, "with_note": 0})
        s["n"] += 1
        s["decision_and_route_correct"] += int(d and ro)
        s["with_note"] += int(r["has_note"])
    return {
        "n": n,
        "decision_accuracy": _rate(sum(dec_ok), n),
        "route_accuracy": _rate(sum(route_ok), n),
        "decision_and_route_accuracy": _rate(sum(d and ro for d, ro in zip(dec_ok, route_ok)), n),
        "decision_confusion": confusion(exp_dec, [r["decision"] for r in rows], DECISIONS),
        "route_confusion": confusion(exp_route, [r["route"] for r in rows], ROUTES),
        "route_counts": dict(Counter(r["route"] for r in rows)),
        "human_review_rate": _rate(sum(r["route"] != "automatic" for r in rows), n),
        "expected_human_review_rate": _rate(sum(e != "automatic" for e in exp_route), n),
        "uncited_decision_rate": _rate(sum(not r["citations"] for r in rows), n),
        "invalid_citation_rate": _rate(sum(bool(r["invalid_citations"]) for r in rows), n),
        "required_citation_recall": _rate(sum(recall_ok), n),
        "clause_retrieval": {"bm25_recall_mean": round(sum(rag) / len(rag), 4) if rag else None,
                             "n_measurable": len(rag), "v1_agrees_rate": _rate(sum(agrees), len(agrees)),
                             "v2_agrees_rate": _rate(sum(agrees2), len(agrees2))},
        "fraud": {"official_threshold": OFFICIAL_THRESHOLD,
                  "thresholds": {str(t): fraud_metrics(rows, t) for t in THRESHOLDS},
                  "fraud_label_accuracy": _rate(sum(r["fraud_label"] == r["fraud_risk"] for r in rows), n),
                  "label_counts": dict(Counter(r["fraud_risk"] for r in rows)),
                  "scores": [{"claim_id": r["claim_id"], "label": r["fraud_risk"], "score": r["fraud_score"]}
                             for r in rows]},
        "fraud_routing": _fraud_routing(rows),
        "conflict_detection": _conflicts(rows),
        "eligible_amount_accuracy": {"n": len(with_amount), "correct": amount_ok,
                                     "rate": _rate(amount_ok, len(with_amount))},
        "error_states": dict(Counter(e for r in rows for e in r["errors"])),
        "step_failures": dict(Counter(s for r in rows for s in r["failed_steps"])),
        "latency_ms": {"mean": round(sum(lat) / n, 3) if n else None, "p95": _percentile(lat, 0.95),
                       "max": round(max(lat), 3) if lat else None,
                       "per_step_mean": {s: round(sum(r["step_ms"].get(s, 0) for r in rows) / n, 3) for s in steps}},
        "per_scenario": per_scenario,
        "claims": [{k: v for k, v in r.items() if k not in ("step_ms", "cpu_s")}
                   | {"decision_correct": d, "route_correct": ro, "required_citations_found": rc}
                   for r, d, ro, rc in zip(rows, dec_ok, route_ok, recall_ok)],
    }


# ---------------------------------------------------------------- context
def _ram_gb() -> Optional[float]:
    try:
        if os.name == "nt":
            import ctypes

            class _Mem(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
            mem = _Mem()
            mem.dwLength = ctypes.sizeof(_Mem)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
            return round(mem.ullTotalPhys / 1024 ** 3, 1)
        return round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3, 1)
    except (AttributeError, OSError, ValueError):
        return None


def hardware() -> dict[str, Any]:
    """The machine the numbers were measured on (cost and latency depend on it)."""
    return {"os": platform.platform(), "machine": platform.machine(), "processor": platform.processor() or None,
            "logical_cpus": os.cpu_count(), "ram_gb": _ram_gb(), "python": platform.python_version(), "gpu": "none used"}


def _git_commit() -> Optional[str]:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                              timeout=10).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


# ---------------------------------------------------------------- outputs
def write_markdown(report: dict[str, Any], path: Path) -> None:
    """A compact table: one column per group run."""
    groups = report["groups_run"]
    g = report["groups"]

    def pct(v):
        return "n/a" if v is None else f"{v * 100:.1f} %"

    def fr(name, t, key):
        return pct(g[name]["fraud"]["thresholds"][t][key])

    rows = [
        ("Claims", lambda n: str(g[n]["n"])),
        ("Decision accuracy", lambda n: pct(g[n]["decision_accuracy"])),
        ("Route accuracy", lambda n: pct(g[n]["route_accuracy"])),
        ("Decision + route accuracy", lambda n: pct(g[n]["decision_and_route_accuracy"])),
        ("Human-review rate (obtained / expected)", lambda n: f"{pct(g[n]['human_review_rate'])} / {pct(g[n]['expected_human_review_rate'])}"),
        ("Uncited decisions", lambda n: pct(g[n]["uncited_decision_rate"])),
        ("Invalid citations", lambda n: pct(g[n]["invalid_citation_rate"])),
        ("Required clauses cited", lambda n: pct(g[n]["required_citation_recall"])),
        ("BM25 clause recall (mean)", lambda n: "n/a" if g[n]["clause_retrieval"]["bm25_recall_mean"] is None else f"{g[n]['clause_retrieval']['bm25_recall_mean']:.3f}"),
        ("Fraud P / R / F1 @0.5", lambda n: f"{fr(n, '0.5', 'precision')} / {fr(n, '0.5', 'recall')} / {fr(n, '0.5', 'f1')}"),
        ("Fraud TP / FP / FN / TN @0.5", lambda n: "{tp} / {fp} / {fn} / {tn}".format(**g[n]["fraud"]["thresholds"]["0.5"])),
        ("Fraud unknown labels excluded", lambda n: str(g[n]["fraud"]["thresholds"]["0.5"]["unknown_excluded"])),
        ("Fraud F1 @0.3 / @0.7", lambda n: f"{fr(n, '0.3', 'f1')} / {fr(n, '0.7', 'f1')}"),
        ("Photo side conflicts detected (false alarms)", lambda n: "{detected} / {n_conflicts} ({false_alarms})".format(**g[n]["conflict_detection"]["photo"])),
        ("Photo shows no damage (separate check)", lambda n: str(g[n]["conflict_detection"]["photo"]["no_damage_shown"])),
        ("Voice conflicts detected (false alarms)", lambda n: "{detected} / {n_conflicts} ({false_alarms})".format(**g[n]["conflict_detection"]["voice"])),
        ("Eligible amount correct", lambda n: "{correct} / {n}".format(**g[n]["eligible_amount_accuracy"])),
        ("Latency mean / p95 / max (ms)", lambda n: "{mean} / {p95} / {max}".format(**g[n]["latency_ms"])),
    ]
    lines = [f"# Evaluation results ({report['generated_at']})", "",
             f"Groups run: {', '.join(groups)}. Commit `{report['protocol']['git_commit']}`. "
             f"Hardware: {report['hardware']['processor'] or report['hardware']['machine']}, "
             f"{report['hardware']['logical_cpus']} logical CPUs, {report['hardware']['ram_gb']} GB RAM, "
             f"{report['hardware']['os']}. Cost: {report['cost']['api_calls_per_claim']} API calls, "
             f"{report['cost']['api_cost_eur_per_claim']} EUR API cost per claim, "
             f"{report['cost']['mean_cpu_seconds_per_claim']['dev']} CPU s per dev claim.", "",
             "| Metric | " + " | ".join(groups) + " |", "|---|" + "---|" * len(groups)]
    lines += [f"| {label} | " + " | ".join(fn(n) for n in groups) + " |" for label, fn in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_figures(report: dict[str, Any], out: Path) -> list[Path]:
    """Per group: confusion matrices, fraud score strip plot, mean time per step (one hue, light surface)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    ink, ink2, grid, blue = "#191919", "#666666", "#e5e5e5", "#257de0"
    ramp = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#cce3fd", "#6aabf1", "#2370cd", "#0e3d7e"])
    plt.rcParams.update({"font.size": 10, "text.color": ink, "axes.labelcolor": ink2, "xtick.color": ink2,
                         "ytick.color": ink2, "axes.edgecolor": grid, "figure.facecolor": "#ffffff"})
    written = []
    for name in report["groups_run"]:
        g = report["groups"][name]
        fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
        for ax, key, title in ((axes[0], "decision_confusion", "Decision"), (axes[1], "route_confusion", "Route")):
            m, labels = g[key]["rows_expected_columns_predicted"], g[key]["labels"]
            top = max(max(r) for r in m) or 1
            ax.imshow(m, cmap=ramp, vmin=0, vmax=top)
            for i, row in enumerate(m):
                for j, v in enumerate(row):
                    ax.text(j, i, str(v), ha="center", va="center", color="#ffffff" if v > top * 0.55 else ink,
                            fontsize=12, fontweight="bold")
            ax.set_xticks(range(len(labels)), [l.replace("_", "\n") for l in labels])
            ax.set_yticks(range(len(labels)), [l.replace("_", "\n") for l in labels])
            ax.set_xlabel("obtained"), ax.set_ylabel("expected")
            ax.set_title(f"{title} (n = {g['n']})", color=ink, loc="left")
            ax.tick_params(length=0)
            for s in ax.spines.values():
                s.set_visible(False)
        fig.suptitle(f"{name}: expected vs obtained", x=0.02, ha="left", color=ink)
        fig.tight_layout()
        path = out / f"fig_{name}_confusion.png"
        fig.savefig(path, dpi=150), plt.close(fig), written.append(path)

        fig, ax = plt.subplots(figsize=(7, 2.6))
        order = ["high", "low", "unknown"]
        for i, lab in enumerate(order):
            xs = [s["score"] for s in g["fraud"]["scores"] if s["label"] == lab]
            jitter = [i + ((k % 5) - 2) * 0.06 for k in range(len(xs))]
            ax.scatter(xs, jitter, s=46, color=blue, edgecolors="#ffffff", linewidths=2, zorder=3)
        for t in THRESHOLDS:
            ax.axvline(t, color=ink if t == OFFICIAL_THRESHOLD else "#9c9c9c", lw=1.5 if t == OFFICIAL_THRESHOLD else 1,
                       ls="-" if t == OFFICIAL_THRESHOLD else "--", zorder=1)
            ax.text(t, len(order) - 0.45, f"{t}" + (" (official)" if t == OFFICIAL_THRESHOLD else ""), color=ink2,
                    fontsize=8, ha="center")
        ax.set_yticks(range(len(order)), [f"label {o}" for o in order])
        ax.set_xlim(-0.05, 1.05), ax.set_ylim(-0.6, len(order) - 0.2), ax.set_xlabel("fraud score (indicator, not proof)")
        ax.grid(axis="x", color=grid), ax.set_axisbelow(True), ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(f"{name}: fraud score by expected label", loc="left", color=ink)
        fig.tight_layout()
        path = out / f"fig_{name}_fraud_scores.png"
        fig.savefig(path, dpi=150), plt.close(fig), written.append(path)

        steps = sorted(g["latency_ms"]["per_step_mean"].items(), key=lambda kv: kv[1])
        fig, ax = plt.subplots(figsize=(7, 0.32 * len(steps) + 1.2))
        ax.barh([s for s, _ in steps], [v for _, v in steps], color=blue, height=0.6)
        for i, (_, v) in enumerate(steps):
            ax.text(v, i, f" {v:.1f}", va="center", color=ink2, fontsize=8)
        lat = g["latency_ms"]
        ax.set_title(f"{name}: mean time per step (ms) · per claim mean {lat['mean']:.0f}, p95 {lat['p95']:.0f}",
                     loc="left", color=ink)
        ax.grid(axis="x", color=grid), ax.set_axisbelow(True), ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        fig.tight_layout()
        path = out / f"fig_{name}_latency.png"
        fig.savefig(path, dpi=150), plt.close(fig), written.append(path)
    return written


# ---------------------------------------------------------------- main
def evaluate(groups: list[str]) -> dict[str, Any]:
    """Run each needed claim once and compute the metrics of every requested group."""
    rows: dict[str, dict[str, Any]] = {}
    cpu: dict[str, float] = {}
    group_rows: dict[str, list[dict[str, Any]]] = {}
    sources = {}
    for name in groups:
        items, sources[name] = load_group(name)
        group_rows[name] = []
        for item in items:
            cid = item["raw"]["claim_id"]
            if cid not in rows:
                rows[cid] = run_claim(item)
            group_rows[name].append(rows[cid])
        cpu[name] = round(sum(r["cpu_s"] for r in group_rows[name]) / len(group_rows[name]), 4)
    return {
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "groups_run": groups,
        "protocol": {"definition": "docs/decisions.md, Evaluation protocol", "group_sources": sources,
                     "labels": "hand-labelled set: labelled by the team (Reda, Marwa), not by a claims handler (D31); generated: scenario label; dev: starter pack; `notes` marks expected disagreements",
                     "fraud_positive": "label high; predicted = score >= threshold whatever the route (D12)",
                     "thresholds": list(THRESHOLDS), "official_threshold": OFFICIAL_THRESHOLD,
                     "asr_engine": os.environ.get("VERICLAIM_ASR", "transcript"), "git_commit": _git_commit()},
        "hardware": hardware(),
        "cost": {"api_calls_per_claim": 0, "api_cost_eur_per_claim": 0,
                 "compute": "local CPU only, no GPU, no paid service", "mean_cpu_seconds_per_claim": cpu},
        "groups": {name: group_metrics(group_rows[name]) for name in groups},
    }


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate VeriClaim (dev by default; --held-out runs it once).")
    parser.add_argument("--out", type=Path, default=ROOT / "reports", help="output folder (default reports/)")
    parser.add_argument("--held-out", action="store_true", help="also run the 3 held-out groups (after the freeze)")
    parser.add_argument("--no-figures", action="store_true", help="skip the PNG figures")
    args = parser.parse_args(argv)
    groups = ["dev"] + (HELD_OUT if args.held_out else [])
    if args.held_out:
        check_frozen()
    report = evaluate(groups)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "metrics.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    write_markdown(report, args.out / "metrics.md")
    figures = [] if args.no_figures else write_figures(report, args.out)
    print((args.out / "metrics.md").read_text(encoding="utf-8"))
    print(f"Written: metrics.json, metrics.md and {len(figures)} figures in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
