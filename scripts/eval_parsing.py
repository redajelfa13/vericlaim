"""Accuracy of the old and new parsers on data/parsing_v1/ (52 hand-written synthetic examples) -> reports/parsing.json.

    python scripts/eval_parsing.py

Before: the code that existed (amounts: parse_spoken_amounts, then parse_amount, read as euros since the pipeline
assumes euros; dates: parse_spoken_dates, then parse_spoken_day_months with the example's year, then the estimate's
parse_date; negation: none, so a mentioned keyword counts as present). After: vericlaim.textparse. An example is
correct only when the whole output matches, currency included.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vericlaim.extractors.audio import parse_spoken_amounts, parse_spoken_dates, parse_spoken_day_months  # noqa: E402
from vericlaim.extractors.estimate import parse_amount  # noqa: E402
from vericlaim.textparse import _TOPICS, parse_day, parse_money, plain, polarity  # noqa: E402

SET = ROOT / "data" / "parsing_v1"
REPORT = ROOT / "reports" / "parsing.json"


def old_estimate_date(text: str) -> dt.date | None:
    """The estimate's parse_date as it was before this branch (it now calls textparse.parse_day)."""
    for pattern, order in ((r"(\d{4})-(\d{2})-(\d{2})", "ymd"), (r"(\d{2})[/.](\d{2})[/.](\d{4})", "dmy")):
        m = re.search(pattern, text)
        if m:
            a, b, c = (int(g) for g in m.groups())
            try:
                return dt.date(a, b, c) if order == "ymd" else dt.date(c, b, a)
            except ValueError:
                return None
    return None


def before(case: dict[str, Any]) -> Any:
    text = case["text"]
    if case["field"] == "amount":
        found = parse_spoken_amounts(text)
        value = found[0] if found else parse_amount(text)
        return None if value is None else {"amount": value, "currency": "EUR"}
    if case["field"] == "date":
        dates = parse_spoken_dates(text)
        if dates:
            return dates[0].isoformat()
        partial = parse_spoken_day_months(text)
        if partial and case.get("year"):
            month, day = partial[0]
            return dt.date(case["year"], month, day).isoformat()
        day_ = old_estimate_date(text)
        return day_.isoformat() if day_ else None
    return True if _TOPICS[case["topic"]].search(plain(text)) else None   # keyword present, negation ignored


def after(case: dict[str, Any]) -> Any:
    text = case["text"]
    if case["field"] == "amount":
        money = parse_money(text)
        return None if money is None else {"amount": money[0], "currency": money[1]}
    if case["field"] == "date":
        day_ = parse_day(text, case.get("year"))
        return day_.isoformat() if day_ else None
    return polarity(text, case["topic"])


def accuracy(cases: list[dict[str, Any]], read: Callable[[dict[str, Any]], Any]) -> dict[str, Any]:
    rows = [{"id": c["id"], "got": read(c), "expected": c["expected"]} for c in cases]
    fields = sorted({c["field"] for c in cases})
    by_field = {}
    for f in fields:
        group = [r for r, c in zip(rows, cases) if c["field"] == f]
        ok = sum(r["got"] == r["expected"] for r in group)
        by_field[f] = {"correct": ok, "n": len(group), "accuracy": round(ok / len(group), 4)}
    ok = sum(r["got"] == r["expected"] for r in rows)
    return {"correct": ok, "n": len(rows), "accuracy": round(ok / len(rows), 4), "by_field": by_field,
            "wrong": [r for r in rows if r["got"] != r["expected"]]}


def main() -> int:
    cases = json.loads((SET / "cases.json").read_text(encoding="utf-8"))
    report = {"set": "data/parsing_v1", "n": len(cases), "before": accuracy(cases, before), "after": accuracy(cases, after),
              "caveat": "Same author wrote the examples and the parser: coverage of the listed cases, not real documents.",
              "first_run": "The first run of the new parser scored 51/52: A20 (Arabic hundreds) failed because the word list "
                           "was not normalised like the text. That bug was fixed after seeing it, so the 52/52 is not blind."}
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name in ("before", "after"):
        r = report[name]
        fields = ", ".join(f"{f} {v['correct']}/{v['n']}" for f, v in r["by_field"].items())
        print(f"{name:6} {r['correct']}/{r['n']} ({r['accuracy']:.1%})  {fields}")
    for w in report["after"]["wrong"]:
        print("  after wrong:", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
