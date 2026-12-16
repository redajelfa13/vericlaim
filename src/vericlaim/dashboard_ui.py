"""Evaluation dashboard (D29): shows `reports/metrics.json` and `reports/robustness.json`, nothing else.

The page never runs the pipeline or the evaluation: it reads the measured files written by
`scripts/evaluate.py` and `scripts/attack.py`, and says so when a file or a group is missing.
Reports folder: `$VERICLAIM_REPORTS` or `reports/` at the repository root.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Optional

import pandas as pd
import streamlit as st

from vericlaim.portal_ui import show_disclaimer, show_known_limits

REPORTS_ENV = "VERICLAIM_REPORTS"
ROOT = Path(__file__).resolve().parents[2]
GROUP_NAMES = {
    "dev": "Dev (design set)",
    "held_out_hand_labelled": "Held-out, hand-labelled",
    "held_out_generated": "Held-out, generated",
    "held_out_all": "Held-out, all",
}
HELD_OUT = [g for g in GROUP_NAMES if g != "dev"]


def reports_dir() -> Path:
    return Path(os.environ.get(REPORTS_ENV, ROOT / "reports"))


def load_json(name: str, folder: Optional[Path] = None) -> Optional[dict[str, Any]]:
    """A report file, or None when it does not exist or cannot be read."""
    path = (folder or reports_dir()) / name
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _pct(value: Optional[float]) -> str:
    return "n/a" if value is None else f"{value * 100:.1f} %"


def comparison_table(metrics: dict[str, Any]) -> pd.DataFrame:
    """One row per metric, one column per group that was run (dev next to held-out)."""
    groups = [g for g in GROUP_NAMES if g in metrics.get("groups", {})]
    rows = {
        "Claims": lambda g: str(g["n"]),
        "Decision accuracy": lambda g: _pct(g["decision_accuracy"]),
        "Route accuracy": lambda g: _pct(g["route_accuracy"]),
        "Decision + route accuracy": lambda g: _pct(g["decision_and_route_accuracy"]),
        "Human-review rate (obtained)": lambda g: _pct(g["human_review_rate"]),
        "Human-review rate (expected)": lambda g: _pct(g["expected_human_review_rate"]),
        "Uncited decisions": lambda g: _pct(g["uncited_decision_rate"]),
        "Invalid citations": lambda g: _pct(g["invalid_citation_rate"]),
        "Required clauses cited": lambda g: _pct(g["required_citation_recall"]),
        "BM25 clause recall (mean)": lambda g: "n/a" if g["clause_retrieval"]["bm25_recall_mean"] is None
        else f"{g['clause_retrieval']['bm25_recall_mean']:.3f}",
        "Photo side conflicts detected": lambda g: "{detected} / {n_conflicts}".format(**g["conflict_detection"]["photo"]),
        "Voice conflicts detected": lambda g: "{detected} / {n_conflicts}".format(**g["conflict_detection"]["voice"]),
        "Eligible amount correct": lambda g: "{correct} / {n}".format(**g["eligible_amount_accuracy"]),
    }
    data = {GROUP_NAMES[name]: [fn(metrics["groups"][name]) for fn in rows.values()] for name in groups}
    return pd.DataFrame(data, index=list(rows)).rename_axis("Metric").reset_index()


def fraud_table(metrics: dict[str, Any]) -> pd.DataFrame:
    """Fraud P / R / F1 and counts at each threshold, per group (D12: unknown labels excluded and counted)."""
    rows = []
    for name in GROUP_NAMES:
        g = metrics.get("groups", {}).get(name)
        if not g:
            continue
        official = g["fraud"]["official_threshold"]
        for t, m in g["fraud"]["thresholds"].items():
            rows.append({"Group": GROUP_NAMES[name], "Threshold": t + (" (official)" if float(t) == official else ""),
                         "Precision": _pct(m["precision"]), "Recall": _pct(m["recall"]), "F1": _pct(m["f1"]),
                         "TP": m["tp"], "FP": m["fp"], "FN": m["fn"], "TN": m["tn"],
                         "Unknown labels excluded": m["unknown_excluded"]})
    return pd.DataFrame(rows)


def robustness_table(robustness: dict[str, Any]) -> pd.DataFrame:
    """One row per attack type."""
    return pd.DataFrame([{"Attack type": kind, "Attacks": r["n"], "Valid output": r["valid_output"],
                          "Handled": r["handled"], "Robustness": _pct(r["robustness"])}
                         for kind, r in robustness["by_type"].items()])


def _table(df: pd.DataFrame) -> None:
    """A table tall enough to show every row (no inner scroll box during the demo)."""
    st.dataframe(df, hide_index=True, width="stretch", height=36 * (len(df) + 1) + 12)


def _figures(folder: Path, groups: list[str]) -> None:
    present = [g for g in groups if any((folder / f"fig_{g}_{k}.png").is_file() for k in ("confusion", "fraud_scores", "latency"))]
    if not present:
        return
    st.subheader("Figures")
    for tab, name in zip(st.tabs([GROUP_NAMES[g] for g in present]), present):
        with tab:
            for kind in ("confusion", "fraud_scores", "latency"):
                path = folder / f"fig_{name}_{kind}.png"
                if path.is_file():
                    st.image(str(path))


def render_dashboard() -> None:
    """The dashboard page: dev vs held-out, fraud, robustness, latency, cost and known limits."""
    st.title("Evaluation dashboard")
    show_disclaimer()
    folder = reports_dir()
    metrics, robustness = load_json("metrics.json", folder), load_json("robustness.json", folder)
    if metrics is None:
        st.info("No measured results yet: run `python scripts/evaluate.py` (dev) to write reports/metrics.json.")
    else:
        run = metrics.get("groups_run", [])
        st.caption(f"Measured on {metrics.get('generated_at', '?')}, commit {str(metrics['protocol'].get('git_commit'))[:7]}. "
                   "Held-out labels are set by the team or the claim generator, not by a claims handler; dev numbers are optimistic (the rules were written on it).")
        if not any(g in run for g in HELD_OUT):
            st.info("Held-out results: not run yet. The frozen held-out set (56 claims) is run once, after the rules "
                    "are final, with `python scripts/evaluate.py --held-out`. Only dev numbers are shown below.")
        st.subheader("Dev vs held-out")
        _table(comparison_table(metrics))

        st.subheader("Fraud detection (indicator, not proof)")
        st.caption("Positive = label high; predicted positive = score at or above the threshold, whatever the route; "
                   "unknown labels are excluded from precision, recall and F1 and counted.")
        _table(fraud_table(metrics))

        st.subheader("Processing time and cost")
        main = "held_out_all" if "held_out_all" in run else "dev"
        lat = metrics["groups"][main]["latency_ms"]
        cost, hw = metrics["cost"], metrics["hardware"]
        cols = st.columns(4)
        cols[0].metric(f"Latency mean, {GROUP_NAMES[main].lower()}", f"{lat['mean']:.1f} ms")
        cols[1].metric(f"Latency p95, {GROUP_NAMES[main].lower()}", f"{lat['p95']:.1f} ms")
        cols[2].metric("API cost per claim", f"{cost['api_cost_eur_per_claim']} EUR")
        cols[3].metric("CPU time per claim (dev)", f"{cost['mean_cpu_seconds_per_claim'].get('dev', 0):.3f} s")
        st.caption(f"{cost['compute']}; {cost['api_calls_per_claim']} API calls. Hardware: {hw.get('processor') or hw.get('machine')}, "
                   f"{hw.get('logical_cpus')} logical CPUs, {hw.get('ram_gb')} GB RAM, {hw.get('os')}, Python {hw.get('python')}.")
        _figures(folder, [g for g in GROUP_NAMES if g in run])

    st.subheader("Robustness (attack benchmark)")
    if robustness is None:
        st.info("No attack results yet: run `python scripts/attack.py` to write reports/robustness.json.")
    else:
        st.markdown(f"{robustness['n_attacks']} attacked copies of the dev claims: valid output "
                    f"{robustness['valid_output']} / {robustness['n_attacks']}, handled {robustness['handled']} / "
                    f"{robustness['n_attacks']} ({_pct(robustness['robustness'])}).")
        _table(robustness_table(robustness))
        if robustness["failures"]:
            with st.expander(f"Unhandled attacks ({len(robustness['failures'])})"):
                for f in robustness["failures"]:
                    st.text(f"{f['attack_id']}: {f['reason']}; obtained "
                            f"{f['outcome']['decision'] if f['outcome'] else 'no output'} / "
                            f"{f['outcome']['route'] if f['outcome'] else ''}")
    show_known_limits()
