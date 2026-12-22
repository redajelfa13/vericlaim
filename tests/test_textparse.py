"""vericlaim.textparse on sentences that are NOT in data/parsing_v1, plus the committed report."""
import datetime as dt
import importlib.util
import json
from pathlib import Path

import pytest

from vericlaim.textparse import parse_day, parse_money, polarity

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("text, expected", [
    ("Net à payer : 7 250 DH", (7250, "MAD")),
    ("quatre-vingt-dix euros", (90, "EUR")),
    ("deux cents dirhams", (200, "MAD")),
    ("المجموع ٤٥٠٠ درهم", (4500, "MAD")),
    ("2 آلاف درهم", (2000, "MAD")),
    ("the total is €1,250.50", (1250.5, "EUR")),
    ("devis n° 12 de 3 400 MAD", (3400, "MAD")),   # the number next to the currency, not the first one
    ("1 800", (1800, None)),
])
def test_amounts_and_currencies(text, expected):
    assert parse_money(text) == expected


@pytest.mark.parametrize("text", ["-1 200 DH", "pas de montant", "zéro dirham", "un devis", ""])
def test_no_amount_is_read_where_there_is_none(text):
    assert parse_money(text) is None


@pytest.mark.parametrize("text, year, expected", [
    ("le 2 avril", 2026, dt.date(2026, 4, 2)),
    ("devis du 07/01/2026", None, dt.date(2026, 1, 7)),
    ("December 3, 2026", None, dt.date(2026, 12, 3)),
    ("يوم ١٢ دجنبر ٢٠٢٦", None, dt.date(2026, 12, 12)),
    ("12 ديسمبر 2026", None, dt.date(2026, 12, 12)),
    ("f 3 dyal mai 2026", None, dt.date(2026, 5, 3)),
])
def test_dates(text, year, expected):
    assert parse_day(text, year) == expected


@pytest.mark.parametrize("text, year", [("le 30 février", 2026), ("le 4 juin", None), ("mais pas hier", 2026), ("32/01/2026", None)])
def test_impossible_or_incomplete_dates_give_nothing(text, year):
    assert parse_day(text, year) is None


@pytest.mark.parametrize("text, topic, expected", [
    ("aucune blessure", "injuries", False),
    ("nobody was hurt", "injuries", False),
    ("la portière est endommagée", "damage", True),
    ("pas de rayure, mais un blessé", "damage", False),
    ("pas de rayure, mais un blessé", "injuries", True),
    ("makaynch dégâts", "damage", False),
    ("كاين جريح", "injuries", True),
    ("la voiture roule bien", "damage", None),
])
def test_polarity(text, topic, expected):
    assert polarity(text, topic) is expected


def test_committed_report_matches_a_fresh_run():
    spec = importlib.util.spec_from_file_location("eval_parsing", ROOT / "scripts" / "eval_parsing.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cases = json.loads((ROOT / "data" / "parsing_v1" / "cases.json").read_text(encoding="utf-8"))
    report = json.loads((ROOT / "reports" / "parsing.json").read_text(encoding="utf-8"))
    for name, read in (("before", module.before), ("after", module.after)):
        assert module.accuracy(cases, read) == report[name], name


@pytest.mark.parametrize("line, expected", [("Date du devis: 18-11-2026", "2026-11-18"),
                                            ("Date du devis: 18 novembre 2026", "2026-11-18"),
                                            ("Estimate date: November 18, 2026", "2026-11-18")])
def test_the_estimate_reader_now_reads_these_dates(tmp_path, line, expected):
    from vericlaim.extractors.estimate import extract_estimate
    f = tmp_path / "estimate.txt"
    f.write_text(f"Montant total TTC: 1850 EUR\n{line}\n", encoding="utf-8")
    evidences, _ = extract_estimate(f)
    dates = [e.attributes["estimate_date"] for e in evidences if e.evidence_id == "ev-pdf-estimate-date"]
    assert dates == [expected]
