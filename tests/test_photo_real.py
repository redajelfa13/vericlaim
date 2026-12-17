"""Experimental detector on real photos (D60): off by default, low confidence, read by no rule."""
import json
import shutil
from pathlib import Path

import pytest

from vericlaim.cli import DEFAULT_DATA, load_dataset
from vericlaim.extractors import photo_real
from vericlaim.extractors.photo_real import extract_real_photo
from vericlaim.pipeline import process_claim

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _flag_unset(monkeypatch):
    monkeypatch.delenv(photo_real.REAL_PHOTO_ENV, raising=False)
    monkeypatch.setattr(photo_real, "_model", None)


def _jpg(path: Path) -> Path:
    from PIL import Image
    Image.new("RGB", (64, 48), (120, 120, 120)).save(path, "JPEG")
    return path


FOUND = [{"class": "mop_lom", "label": "dent", "score": 0.9, "box": [0.5, 0.5, 0.2, 0.2]},
         {"class": "tray_son", "label": "scratch", "score": 0.6, "box": [0.3, 0.4, 0.1, 0.1]},
         {"class": "tray_son", "label": "scratch", "score": 0.4, "box": [0.7, 0.4, 0.1, 0.1]}]


def test_the_setting_is_off_unless_set(monkeypatch):
    assert not photo_real.real_photo_enabled()
    monkeypatch.setenv(photo_real.REAL_PHOTO_ENV, "1")
    assert photo_real.real_photo_enabled()


def test_detections_become_one_low_confidence_evidence(tmp_path, monkeypatch):
    monkeypatch.setattr(photo_real, "detect", lambda path: FOUND)
    evidences, errors = extract_real_photo(_jpg(tmp_path / "car.jpg"), 2)
    (ev,) = evidences
    assert not errors and ev.evidence_id == "ev-photo-real-2" and ev.source_ref == "car.jpg#detector"
    assert ev.confidence <= 0.5 and "1 dent, 2 scratch" in ev.claim
    assert ev.attributes["experimental"] is True and ev.attributes["counts"] == {"dent": 1, "scratch": 2}
    assert "damaged" not in ev.attributes and "sides" not in ev.attributes  # no side or damage flag for any check to read


def test_the_default_detector_is_the_second_one_and_the_evidence_names_it(tmp_path, monkeypatch):
    monkeypatch.delenv(photo_real.WEIGHTS_ENV, raising=False)
    monkeypatch.setattr(photo_real, "detect", lambda path: FOUND)
    (ev,), _ = extract_real_photo(_jpg(tmp_path / "car.jpg"))
    assert ev.attributes["model"] == "yolov8s-vehide-v2" and not photo_real.real_photo_enabled()


def test_no_detection_is_a_weak_statement_not_a_decision(tmp_path, monkeypatch):
    monkeypatch.setattr(photo_real, "detect", lambda path: [])
    (ev,), _ = extract_real_photo(_jpg(tmp_path / "car.png".replace("png", "jpg")))
    assert ev.confidence == 0.3 and "no damage" in ev.claim


def test_missing_weights_or_library_or_bad_file_is_a_recorded_error_never_a_crash(tmp_path, monkeypatch):
    photo = _jpg(tmp_path / "car.jpg")
    monkeypatch.setenv(photo_real.WEIGHTS_ENV, str(tmp_path / "nope.pt"))
    assert "weights not found" in extract_real_photo(photo)[1][0].detail
    monkeypatch.setattr(photo_real, "detect", lambda path: (_ for _ in ()).throw(ImportError("ultralytics")))
    assert "ultralytics" in extract_real_photo(photo)[1][0].detail
    monkeypatch.setattr(photo_real, "detect", lambda path: 1 / 0)
    assert extract_real_photo(photo)[1][0].state == "low_quality"
    (tmp_path / "empty.jpg").write_bytes(b"")
    assert extract_real_photo(tmp_path / "empty.jpg")[1][0].state == "low_quality"
    assert extract_real_photo(tmp_path / "absent.jpg")[1][0].state == "extraction_failed"


def _claim_with_photo(tmp_path):
    for name in ("repair-estimate.txt", "damage-left-side.svg"):
        shutil.copy(ROOT / "data" / "sample-claim" / name, tmp_path / name)
    _jpg(tmp_path / "real.jpg")
    raw = json.loads((DEFAULT_DATA / "claims.json").read_text(encoding="utf-8"))[0]
    raw["attachments"] = ["damage-left-side.svg", "repair-estimate.txt", "real.jpg"]
    return raw, load_dataset(DEFAULT_DATA)[1]


def test_flag_off_the_photo_is_ignored_and_the_result_is_the_same_as_without_it(tmp_path, monkeypatch):
    raw, policies = _claim_with_photo(tmp_path)
    monkeypatch.setattr(photo_real, "detect", lambda path: pytest.fail("detector used while the flag is off"))
    with_jpg = process_claim(raw, policies, tmp_path)
    without = process_claim({**raw, "attachments": raw["attachments"][:2]}, policies, tmp_path)
    key = lambda r: (r.decision.model_dump(), r.store.to_json_dict(), r.rule)  # noqa: E731 - timings differ run to run
    assert key(with_jpg) == key(without) and not any(e.evidence_id.startswith("ev-photo-real") for e in with_jpg.store.evidences)


def test_flag_on_adds_the_evidence_but_no_rule_reads_it(tmp_path, monkeypatch):
    raw, policies = _claim_with_photo(tmp_path)
    off = process_claim(raw, policies, tmp_path)
    monkeypatch.setenv(photo_real.REAL_PHOTO_ENV, "1")
    monkeypatch.setattr(photo_real, "detect", lambda path: FOUND)
    on = process_claim(raw, policies, tmp_path)
    assert any(e.evidence_id == "ev-photo-real-1" for e in on.store.evidences)
    assert (on.decision.decision, on.decision.route, on.decision.fraud_score, on.decision.eligible_amount_eur, on.rule) == \
           (off.decision.decision, off.decision.route, off.decision.fraud_score, off.decision.eligible_amount_eur, off.rule)
    assert on.store.consistency == off.store.consistency and on.store.fraud == off.store.fraud
    assert not any("ev-photo-real" in c for c in on.decision.citations)


def test_a_real_photo_alone_does_not_make_the_consistency_check_complain(tmp_path, monkeypatch):
    """Without any SVG photo, a real photo must not trigger 'damage declared but no photo shows any'."""
    raw, policies = _claim_with_photo(tmp_path)
    raw["attachments"] = ["repair-estimate.txt", "real.jpg"]
    monkeypatch.setenv(photo_real.REAL_PHOTO_ENV, "1")
    monkeypatch.setattr(photo_real, "detect", lambda path: [])
    on = process_claim(raw, policies, tmp_path)
    monkeypatch.delenv(photo_real.REAL_PHOTO_ENV)
    off = process_claim(raw, policies, tmp_path)
    assert on.store.consistency == off.store.consistency
