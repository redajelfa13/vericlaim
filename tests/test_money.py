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


ROOT = Path(__file__).resolve().parents[1]


def _ev(evidence_id: str, **attributes):
    from vericlaim.models import Evidence
    return Evidence(evidence_id=evidence_id, source_type="form", claim="x", confidence=1.0, attributes=attributes)


def test_mad_estimate_and_eur_form_is_ambiguous():
    from vericlaim.consistency import audit, evidence_ids_in
    result = audit([_ev("ev-form-amount", amount_eur=1850), _ev("ev-pdf-estimate-amount", amount=1850, currency="MAD")])
    assert result.status == "ambiguous" and len(result.issues) == 1
    assert evidence_ids_in(result.issues[0]) == ["ev-pdf-estimate-amount", "ev-form-amount"]
    assert "MAD" in result.issues[0] and "EUR" in result.issues[0] and "not compared" in result.issues[0]


def test_same_currency_gives_no_currency_issue():
    from vericlaim.consistency import audit
    result = audit([_ev("ev-form-amount", amount_eur=1850), _ev("ev-pdf-estimate-amount", amount_eur=1850)])
    assert result.status == "consistent" and result.issues == []


def test_mad_voice_and_eur_form_is_ambiguous():
    from vericlaim.consistency import audit, evidence_ids_in
    result = audit([_ev("ev-form-amount", amount_eur=1850), _ev("ev-pdf-estimate-amount", amount_eur=1850),
                    _ev("ev-audio-amount", amount=1850, currency="MAD")])
    assert result.status == "ambiguous"
    assert [evidence_ids_in(i) for i in result.issues] == [["ev-audio-amount", "ev-form-amount"]]


def test_currency_of_reads_both_shapes():
    from vericlaim.consistency import currency_of
    evs = [_ev("ev-form-amount", amount_eur=1850), _ev("ev-pdf-estimate-amount", amount=1850, currency="MAD")]
    assert currency_of(evs, "ev-form-amount") == "EUR" and currency_of(evs, "ev-pdf-estimate-amount") == "MAD"
    assert currency_of(evs, "ev-audio-amount") is None


def test_currency_mismatch_does_not_touch_the_fraud_score():
    from vericlaim.fraud import score_fraud
    with_mad = score_fraud([_ev("ev-form-amount", amount_eur=5000), _ev("ev-pdf-estimate-amount", amount=1850, currency="MAD")])
    without = score_fraud([_ev("ev-form-amount", amount_eur=5000)])
    assert with_mad.score == without.score == 0.0 and with_mad.signals == []


def test_dirham_claim_goes_to_human_review_end_to_end(tmp_path):
    import json
    import shutil
    from vericlaim.models import Policy
    from vericlaim.pipeline import process_claim
    sample, synthetic = ROOT / "data" / "sample-claim", ROOT / "data" / "synthetic-dataset"
    shutil.copy(sample / "damage-left-side.svg", tmp_path)
    estimate = (sample / "repair-estimate.txt").read_text(encoding="utf-8")
    (tmp_path / "estimate.txt").write_text(estimate.replace("1850 EUR", "1 850,00 DH"), encoding="utf-8")
    raw = json.loads((synthetic / "claims.json").read_text(encoding="utf-8"))[0]
    raw["attachments"] = ["damage-left-side.svg", "estimate.txt"]
    policies = [Policy.model_validate(p) for p in json.loads((synthetic / "policies.json").read_text(encoding="utf-8"))]
    result = process_claim(raw, policies, tmp_path)
    assert result.decision.route == "human_review" and result.decision.decision == "undetermined"
    assert result.decision.fraud_score == 0.0
    assert any("different currencies" in issue for issue in result.store.consistency.issues)
    assert "different currencies" in result.decision.explanation  # rule 4 (ambiguous), not the crash guard
