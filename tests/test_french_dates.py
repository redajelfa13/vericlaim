"""French dates with month names and abbreviations, in the estimate and the voice (audit #16, D62)."""
import datetime as dt

import pytest

from tests.test_audio import make_wav, stub
from vericlaim.extractors.audio import extract_audio, parse_spoken_dates, parse_spoken_day_months
from vericlaim.extractors.estimate import parse_date
from vericlaim.french_dates import MONTHS, month_number


@pytest.mark.parametrize("text", ["17 novembre 2026", "17 nov. 2026", "17 nov 2026", "17 Novembre 2026",
                                  "le 17 nov. 2026", "17/11/2026", "2026-11-17"])
def test_estimate_reads_french_dates(text):
    assert parse_date(text) == dt.date(2026, 11, 17)


@pytest.mark.parametrize("text,expected", [("1er d\u00e9cembre 2026", dt.date(2026, 12, 1)),
                                           ("3 f\u00e9vr. 2026", dt.date(2026, 2, 3)),
                                           ("3 janv. 2027", dt.date(2027, 1, 3)),
                                           ("15 ao\u00fbt 2026", dt.date(2026, 8, 15))])
def test_estimate_reads_accents_abbreviations_and_first_of_month(text, expected):
    assert parse_date(text) == expected


def test_estimate_date_without_year_gives_nothing():
    assert parse_date("le 17 nov.") is None


def test_estimate_impossible_named_date_gives_nothing():
    assert parse_date("31 novembre 2026") is None


def test_voice_reads_abbreviated_day_month():
    assert parse_spoken_day_months("le 17 nov.") == [(11, 17)]


def test_voice_reads_abbreviated_full_date_once():
    assert parse_spoken_dates("le 17 nov. 2026") == [dt.date(2026, 11, 17)]
    assert parse_spoken_day_months("le 17 nov. 2026") == []


def test_voice_two_different_abbreviated_dates_give_no_date_evidence(tmp_path):
    evidences, _ = extract_audio(make_wav(tmp_path / "statement.wav"), stub("le 17 nov. ou le 18 nov., je ne sais plus"))
    assert "ev-audio-date" not in {e.evidence_id for e in evidences}


def test_shared_month_table_has_every_french_abbreviation():
    wanted = {"janv": 1, "fev": 2, "fevr": 2, "avr": 4, "juil": 7, "sept": 9, "oct": 10, "nov": 11, "dec": 12}
    assert {k: MONTHS[k] for k in wanted} == wanted


def test_month_number_ignores_case_accents_and_the_dot():
    assert month_number("F\u00e9vr.") == 2 and month_number("Novembre") == 11
