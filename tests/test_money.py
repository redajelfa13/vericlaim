"""Amounts in euros and dirhams, the currency kept with the amount (audit #16, D62). No conversion, ever."""
from pathlib import Path

import pytest

from vericlaim.extractors.estimate import extract_estimate, parse_money
from vericlaim.models import ErrorState

DIRHAM_AR = "\u062f\u0631\u0647\u0645"


def _estimate(tmp_path: Path, amount_line: str) -> Path:
    path = tmp_path / "estimate.txt"
    path.write_text(f"Devis de reparation\n{amount_line}\nDate du devis: 18/11/2026\nZone: aile avant gauche\n",
                    encoding="utf-8")
    return path


def _by_id(evidences):
    return {e.evidence_id: e for e in evidences}


@pytest.mark.parametrize("text", ["1 850,00 DH", "1.850 dh", "1850 MAD", "1850 dirhams", "1850 dirham",
                                  "1850 Dirhams", f"1850 {DIRHAM_AR}", f"{DIRHAM_AR} 1850",
                                  "1850DH", "1850dh", "1850MAD"])
def test_dirham_amounts(text):
    assert parse_money(text) == (1850, "MAD")


def test_dirham_amount_with_cents():
    assert parse_money("1 850,50 DH") == (1850.5, "MAD")


@pytest.mark.parametrize("text", ["1 850,00 EUR", "1850 euros", "1850 \u20ac", "1850"])
def test_euro_amounts_unchanged(text):
    assert parse_money(text) == (1850, "EUR")


@pytest.mark.parametrize("text", ["1850 DH (171 EUR)", "1850 MAD / 171 \u20ac", "1850 dh euros"])
def test_two_currencies_in_one_value_give_nothing(text):
    assert parse_money(text) is None


@pytest.mark.parametrize("text", ["-500 DH", "0 DH", "DH", "1e3 MAD", "environ 1850 DH"])
def test_bad_dirham_amounts_give_nothing(text):
    assert parse_money(text) is None


def test_estimate_in_dirhams_gives_a_mad_evidence(tmp_path):
    evidences, errors = extract_estimate(_estimate(tmp_path, "Montant total TTC: 1 850,00 DH"))
    amount = _by_id(evidences)["ev-pdf-estimate-amount"]
    assert errors == []
    assert amount.attributes == {"amount": 1850, "currency": "MAD"}
    assert amount.claim == "The repair estimate states a total amount of 1850 MAD."


def test_estimate_with_a_dh_line_and_an_eur_line_fails(tmp_path):
    evidences, errors = extract_estimate(_estimate(tmp_path, "Montant total TTC: 1850 DH\nTotal amount: 1850 EUR"))
    assert "ev-pdf-estimate-amount" not in _by_id(evidences)
    assert [e.state for e in errors] == [ErrorState.EXTRACTION_FAILED]


def test_euro_estimate_evidence_is_unchanged(tmp_path):
    evidences, errors = extract_estimate(_estimate(tmp_path, "Montant total TTC: 1850 EUR"))
    amount = _by_id(evidences)["ev-pdf-estimate-amount"]
    assert errors == [] and amount.attributes == {"amount_eur": 1850}
    assert amount.claim == "The repair estimate states a total amount of 1850 EUR."


def _voice(tmp_path, text):
    from tests.test_audio import make_wav, stub
    from vericlaim.extractors.audio import extract_audio
    return _by_id(extract_audio(make_wav(tmp_path / "statement.wav"), stub(text))[0])


def test_voice_dirhams():
    from vericlaim.extractors.audio import parse_spoken_money
    assert parse_spoken_money("ch7al? 1850 dh") == [(1850, "MAD")]
    assert parse_spoken_money("khlest 1 850 dirhams") == [(1850, "MAD")]


def test_voice_arabic_dirham_word():
    from vericlaim.extractors.audio import parse_spoken_money
    assert parse_spoken_money("1850 " + DIRHAM_AR) == [(1850, "MAD")]


def test_voice_euro_unchanged():
    from vericlaim.extractors.audio import parse_spoken_money
    assert parse_spoken_money("about 1850 euros") == [(1850, "EUR")]


def test_mad_as_a_word_is_not_a_currency():
    from vericlaim.extractors.audio import parse_spoken_money
    assert parse_spoken_money("I was mad, it cost 1850 euros") == [(1850, "EUR")]


def test_voice_dirham_amount_gives_a_mad_evidence(tmp_path):
    amount = _voice(tmp_path, "la reparation coute 1850 dh")["ev-audio-amount"]
    assert amount.attributes == {"amount": 1850, "currency": "MAD"}
    assert amount.claim == "The voice statement gives the amount 1850 MAD."


def test_voice_euro_evidence_is_unchanged(tmp_path):
    assert _voice(tmp_path, "it cost 1850 euros")["ev-audio-amount"].attributes == {"amount_eur": 1850}


def test_voice_two_currencies_give_no_amount_evidence(tmp_path):
    assert "ev-audio-amount" not in _voice(tmp_path, "1850 dh, ya3ni 171 euros")
