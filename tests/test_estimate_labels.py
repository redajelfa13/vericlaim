"""Extended estimate labels (VERICLAIM_ESTIMATE_LABELS=extended) and same-row OCR lines; both off by default."""
from pathlib import Path

import pytest

from vericlaim.extractors.estimate import extract_estimate
from vericlaim.extractors.ocr import boxes_to_text, rows_to_text

ROOT = Path(__file__).resolve().parents[1]

CASES = {
    "net": ("Garage X\nLe 18 novembre 2026\nTotal HT 1 000,00 €\nTVA 20 % 200,00 €\nNet à payer 1 200,00 €\n", 1200, "2026-11-18"),
    "en": ("REPAIR QUOTE Q-1\nIssued on 19/07/2026\nGrand total incl. tax: EUR 1640.00\n", 1640, "2026-07-19"),
    "ar": ("التاريخ / Date : 03/02/2026\nTotal HT : 1 255,11 EUR\nالمبلغ الإجمالي / Total TTC : 1 506,13 EUR\n", 1506.13, "2026-02-03"),
    "ar_visual": ("Date : 03/02/2026 / التاريخ\nالمجموع 1 506,13 EUR\n", 1506.13, "2026-02-03"),
    "no_colon": ("Le garage vous remercie\nDate : 18/11/2026\nMontant HT : 900 EUR\nTotal TTC 1 080,00 €\n", 1080, "2026-11-18"),
}


def _read(tmp_path, text):
    f = tmp_path / "estimate.txt"
    f.write_text(text, encoding="utf-8")
    evidences, errors = extract_estimate(f)
    got = {e.evidence_id: e.attributes for e in evidences}
    return got.get("ev-pdf-estimate-amount", {}).get("amount_eur"), got.get("ev-pdf-estimate-date", {}).get("estimate_date"), errors


@pytest.mark.parametrize("name", CASES)
def test_extended_labels_read_amount_and_date(tmp_path, monkeypatch, name):
    monkeypatch.setenv("VERICLAIM_ESTIMATE_LABELS", "extended")
    text, amount, day = CASES[name]
    got_amount, got_day, errors = _read(tmp_path, text)
    assert got_amount == pytest.approx(amount) and got_day == day and errors == []


@pytest.mark.parametrize("name", CASES)
def test_default_labels_are_unchanged_and_still_strict(tmp_path, monkeypatch, name):
    monkeypatch.delenv("VERICLAIM_ESTIMATE_LABELS", raising=False)
    got_amount, got_day, errors = _read(tmp_path, CASES[name][0])
    assert got_amount is None and errors   # none of these layouts is read without the flag


def test_extended_labels_still_refuse_dirhams_negative_amounts_and_conflicts(tmp_path, monkeypatch):
    monkeypatch.setenv("VERICLAIM_ESTIMATE_LABELS", "extended")
    assert "different currency" in _read(tmp_path, "Date : 18/11/2026\nTotal TTC 4 500 DH\n")[2][0].detail
    assert _read(tmp_path, "Date : 18/11/2026\nNet à payer -500 €\n")[0] is None
    amount, _, errors = _read(tmp_path, "Date : 18/11/2026\nNet à payer 500 €\nTotal TTC 900 €\n")
    assert amount is None and "conflicting" in errors[0].detail


def test_extended_labels_read_the_zone_after_a_dash_but_not_an_address(tmp_path, monkeypatch):
    monkeypatch.setenv("VERICLAIM_ESTIMATE_LABELS", "extended")
    f = tmp_path / "estimate.txt"
    f.write_text("Zone industrielle Nord (exemple)\nIssued on 31/07/2026\nArea to repair - pare-chocs avant\n"
                 "Grand total incl. tax: EUR 3150\n", encoding="utf-8")
    zones = [e.attributes["zone"] for e in extract_estimate(f)[0] if e.evidence_id == "ev-pdf-estimate-zone"]
    assert zones == ["pare-chocs avant"]


def test_rows_join_boxes_on_one_line_and_boxes_keep_the_old_order():
    boxes = [([[300, 100], [500, 100], [500, 130], [300, 130]], "1 200,00 €", 0.9),
             ([[50, 102], [250, 102], [250, 128], [50, 128]], "Net à payer", 0.9),
             ([[50, 200], [250, 200], [250, 230], [50, 230]], "Merci", 0.9)]
    assert rows_to_text(boxes) == "Net à payer 1 200,00 €\nMerci"
    assert boxes_to_text(boxes) == "1 200,00 €\nNet à payer\nMerci"


@pytest.mark.parametrize("folder", ["synthetic-dataset", "dev-audio", "demo-ring", "val_v2"])
def test_dev_claims_get_the_same_decisions_scores_and_routes_by_default(folder, monkeypatch):
    """The new OCR engine and labels are opt-in: with the flags unset, or set to anything but their own value, or with
    docTR asked for but unavailable, every dev claim keeps its decision, route, fraud score and evidences."""
    import sys

    from vericlaim.cli import load_dataset
    from vericlaim.extractors import ocr
    from vericlaim.pipeline import process_claim

    data = ROOT / "data" / folder
    claims, policies = load_dataset(data)

    def run():
        return [process_claim(c, policies, data) for c in claims]

    for name in ("VERICLAIM_OCR", "VERICLAIM_OCR_ENGINE", "VERICLAIM_ESTIMATE_LABELS"):
        monkeypatch.delenv(name, raising=False)
    default = run()
    monkeypatch.setenv("VERICLAIM_ESTIMATE_LABELS", "strict")
    monkeypatch.setenv("VERICLAIM_OCR_ENGINE", "doctr")
    monkeypatch.setitem(sys.modules, "doctr", None)   # docTR asked for, not importable
    monkeypatch.setattr(ocr, "_engine", None)
    flagged = run()
    for a, b in zip(default, flagged, strict=True):
        assert (a.decision.decision, a.decision.route, a.decision.fraud_score) == \
            (b.decision.decision, b.decision.route, b.decision.fraud_score)
        assert a.decision == b.decision and a.store == b.store


def test_doctr_asked_for_but_missing_falls_back_to_rapidocr(monkeypatch, caplog):
    import sys

    from vericlaim.extractors import ocr
    monkeypatch.setenv("VERICLAIM_OCR_ENGINE", "doctr")
    monkeypatch.setitem(sys.modules, "doctr", None)
    monkeypatch.setattr(ocr, "_engine", None)
    monkeypatch.setattr(ocr, "_rapidocr", lambda: "rapid")
    assert ocr.engine_name() == "doctr" and ocr._get_engine() == "rapid" and "falling back to RapidOCR" in caplog.text
    monkeypatch.delenv("VERICLAIM_OCR_ENGINE")
    assert ocr.engine_name() == "rapidocr"
