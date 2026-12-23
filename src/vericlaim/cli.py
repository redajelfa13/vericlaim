"""Command line interface: run claims through the pipeline and show the decision.

    python -m vericlaim.cli --all                  # the 4 synthetic claims
    python -m vericlaim.cli --claim CLM-SYN-003    # one claim of the dataset
    python -m vericlaim.cli --file claim.json      # one claim file (policies from the dataset)
    python -m vericlaim.cli --all --explain        # also say what would change each decision

Every decision is also appended to the hash-chained audit log (`--audit`, default `local/audit-log.jsonl`).
Results are written to `results/<claim_id>.json`; CLM-SYN-001 also writes `results/example-decision.json`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Optional

from vericlaim.audit_log import DEFAULT_LOG, append_decision
from vericlaim.counterfactual import explain
from vericlaim.models import Policy
from vericlaim.pipeline import DEFAULT_HISTORY, DISCLAIMER, PipelineResult, process_claim
from vericlaim.second_opinion import summary as opinion_summary

DEFAULT_DATA = Path(__file__).resolve().parents[2] / "data" / "synthetic-dataset"
DEFAULT_OUT = Path("results")
DEFAULT_TRACES = Path("traces")
EXAMPLE_CLAIM_ID = "CLM-SYN-001"


class CliError(Exception):
    """A problem with the inputs of the command line (reported without a traceback)."""


def _read_json(path: Path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))  # utf-8-sig: accept a BOM (Windows editors)
    except FileNotFoundError:
        raise CliError(f"file not found: {path}")
    except (json.JSONDecodeError, UnicodeDecodeError, OSError) as exc:
        raise CliError(f"cannot read {path}: {exc}")


def load_dataset(data_dir: Path) -> tuple[list, list[Policy]]:
    """Read claims.json and policies.json of a dataset folder."""
    claims = _read_json(Path(data_dir) / "claims.json")
    try:
        policies = [Policy.model_validate(p) for p in _read_json(Path(data_dir) / "policies.json")]
    except ValueError as exc:
        raise CliError(f"invalid policies.json: {exc}")
    if not isinstance(claims, list):
        raise CliError("claims.json must contain a list of claims")
    return claims, policies


def safe_name(claim_id: str) -> str:
    """A claim id made safe to use as a file name (no path separators)."""
    return re.sub(r"[^A-Za-z0-9_.-]", "_", claim_id).strip(".") or "UNKNOWN"


def write_results(result: PipelineResult, out_dir: Path) -> list[Path]:
    """Write `<claim_id>.json` (and `example-decision.json` for CLM-SYN-001); return the paths written."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = [out_dir / f"{safe_name(result.claim_id)}.json"]
    written[0].write_text(json.dumps(result.to_json_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if result.claim_id == EXAMPLE_CLAIM_ID:
        example = out_dir / "example-decision.json"
        example.write_text(json.dumps(result.decision.model_dump(mode="json"), indent=2, ensure_ascii=False) + "\n",
                           encoding="utf-8")
        written.append(example)
    return written


def write_trace(result: PipelineResult, traces_dir: Path) -> Path:
    """Write `traces/<claim_id>.jsonl`: one JSON line per pipeline step (D30)."""
    traces_dir = Path(traces_dir)
    traces_dir.mkdir(parents=True, exist_ok=True)
    path = traces_dir / f"{safe_name(result.claim_id)}.jsonl"
    lines = [json.dumps({"claim_id": result.claim_id, **entry}, ensure_ascii=False) for entry in result.trace]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def format_result(result: PipelineResult) -> str:
    """Human-readable summary of one claim (ASCII only, so it prints on any console)."""
    d, rag = result.decision, result.rag
    amount = f"{d.eligible_amount_eur:g} EUR" if d.eligible_amount_eur is not None else "-"
    signals = "; ".join(d.fraud_signals) or "none"
    errors = "; ".join(f"{e.state.value} ({e.step}: {e.detail})" for e in d.errors) or "none"
    v2 = rag.get("v2", {})
    agrees = {True: "yes", False: "no", None: "n/a"}[rag.get("agrees")]
    agrees_v2 = {True: "yes", False: "no", None: "n/a"}[v2.get("agrees")]
    timings = " | ".join(f"{k} {v:.1f}" for k, v in result.timings_ms.items())
    return "\n".join([
        f"=== {result.claim_id} ===",
        f"Decision: {d.decision}   Route: {d.route}   Confidence: {d.confidence:.2f}   Human review: {d.needs_human_review}",
        f"Eligible amount: {amount}",
        f"Fraud score: {d.fraud_score:.2f}   Indicators: {signals}",
        f"Citations: {', '.join(d.citations) or 'none'}",
        f"Explanation: {d.explanation}",
        f"Errors: {errors}",
        f"Clause retrieval v1 (BM25 top 3): {', '.join(rag.get('bm25_top3', [])) or '-'}"
        f"   rules cited: {', '.join(rag.get('rule_clauses', [])) or '-'}   agree: {agrees}",
        f"Clause retrieval v2 (BM25 top 3): {', '.join(v2.get('bm25_top3', [])) or '-'}   agree: {agrees_v2}",
        f"Second opinion (not used in the decision): {opinion_summary(result.second_opinion)}",
        f"Timings (ms): {timings}",
    ] + ([f"What would change it: {result.counterfactual['sentence']}"] if result.counterfactual else []))


def _select(claims: list, args: argparse.Namespace, policies_dir: Path) -> tuple[list, Path]:
    """The raw claims to run and the folder their attachment paths are relative to."""
    if args.file:
        return [_read_json(Path(args.file))], Path(args.file).resolve().parent
    if args.claim:
        chosen = [c for c in claims if isinstance(c, dict) and c.get("claim_id") in args.claim]
        missing = set(args.claim) - {c["claim_id"] for c in chosen}
        if missing:
            raise CliError(f"claim not found in {policies_dir}: {', '.join(sorted(missing))}")
        return chosen, policies_dir
    return claims, policies_dir


def main(argv: Optional[list[str]] = None) -> int:
    """Entry point; returns 0 on success (a claim sent to a human is a success) and 2 on bad inputs."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="vericlaim", description="Run claims through the VeriClaim pipeline.")
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--all", action="store_true", help="run every claim of the dataset")
    what.add_argument("--claim", action="append", metavar="ID", help="run this claim id (repeatable)")
    what.add_argument("--file", metavar="PATH", help="run one claim JSON file")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="dataset folder (claims.json, policies.json)")
    parser.add_argument("--history", type=Path, default=DEFAULT_HISTORY,
                        help="past-claims folder for the ring check (default: data/history)")
    parser.add_argument("--explain", action="store_true",
                        help="add the counterfactual: what would change the decision (D18)")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="folder for the result files")
    parser.add_argument("--traces", type=Path, default=DEFAULT_TRACES, help="folder for the per-step trace files")
    parser.add_argument("--audit", type=Path, default=DEFAULT_LOG,
                        help="tamper-evident decision log (hash chain, D50); verify with: python -m vericlaim.audit_log verify")
    parser.add_argument("--asr", choices=("transcript", "whisper", "whisper-darija"),
                        help="speech engine for voice statements (default: VERICLAIM_ASR or transcript)")
    parser.add_argument("--ocr", action="store_true",
                        help="read scanned (image-only) PDF estimates with OCR; off by default (D57, needs rapidocr-onnxruntime)")
    args = parser.parse_args(argv)
    if args.asr:
        os.environ["VERICLAIM_ASR"] = args.asr
    if args.ocr:
        os.environ["VERICLAIM_OCR"] = "1"

    try:
        claims, policies = load_dataset(args.data)
        selected, base_dir = _select(claims, args, args.data)
    except CliError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(f"[{DISCLAIMER}]\n")
    for raw in selected:
        result = process_claim(raw, policies, base_dir, history_dir=args.history)
        if args.explain:
            counterfactual = explain(result.store, result.decision)
            result.counterfactual = counterfactual.to_json_dict()
        print(format_result(result))
        append_decision(args.audit, result.decision)
        for path in write_results(result, args.out) + [write_trace(result, args.traces)]:
            print(f"Written: {path}")
        print()
    print(f"[{DISCLAIMER}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
