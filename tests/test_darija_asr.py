"""Darija speech-to-text: the synthetic set, and the optional engine (off by default, falls back, changes nothing)."""
import json
import re
from pathlib import Path

import pytest

from vericlaim.extractors import audio, whisper_asr
from vericlaim.models import Policy
from vericlaim.pipeline import process_claim

ROOT = Path(__file__).resolve().parents[1]
SET = ROOT / "data" / "darija_v1"


def test_synthetic_set_has_at_least_20_arabic_script_statements_with_hashed_audio_names():
    cases = json.loads((SET / "statements.json").read_text(encoding="utf-8"))
    assert len(cases) >= 20 and len({c["id"] for c in cases}) == len(cases)
    assert all(re.search(r"[\u0600-\u06ff]", c["text"]) and not re.search(r"\d", c["text"]) for c in cases)
    hashed = {line.split("  ")[1] for line in (SET / "AUDIO.sha256").read_text(encoding="utf-8").splitlines()}
    assert hashed == {c["audio"] for c in cases}
    assert not list(SET.glob("*.wav"))   # the audio stays outside the repository (non-commercial voice licence)


def _run(folder: Path):
    policies = [Policy.model_validate(p) for p in json.loads((folder / "policies.json").read_text(encoding="utf-8"))]
    return [process_claim(c, policies, folder) for c in json.loads((folder / "claims.json").read_text(encoding="utf-8"))]


def test_default_engine_is_still_the_transcript_file(monkeypatch):
    monkeypatch.delenv("VERICLAIM_ASR", raising=False)
    assert audio.default_transcriber() is audio.transcript_file_transcriber


def test_missing_darija_model_falls_back_to_the_default_engine(monkeypatch, tmp_path, caplog):
    monkeypatch.setenv("VERICLAIM_ASR", "whisper-darija")
    monkeypatch.setenv(whisper_asr.DARIJA_ENV, str(tmp_path / "nowhere"))
    assert audio.default_transcriber() is audio.transcript_file_transcriber
    assert "no model" in caplog.text


def test_a_darija_model_folder_is_used_when_present(monkeypatch, tmp_path):
    (tmp_path / "model.bin").write_bytes(b"")
    monkeypatch.setenv("VERICLAIM_ASR", "whisper-darija")
    monkeypatch.setenv(whisper_asr.DARIJA_ENV, str(tmp_path))
    assert audio.default_transcriber() is whisper_asr.darija_transcriber


@pytest.mark.parametrize("folder", ["dev-audio", "synthetic-dataset", "demo-ring"])
def test_dev_claims_get_the_same_decisions_scores_and_routes_by_default(folder, monkeypatch, tmp_path):
    data = ROOT / "data" / folder
    monkeypatch.delenv("VERICLAIM_ASR", raising=False)
    default = _run(data)
    monkeypatch.setenv("VERICLAIM_ASR", "whisper-darija")   # flag set but no model: must behave exactly like the default
    monkeypatch.setenv(whisper_asr.DARIJA_ENV, str(tmp_path / "nowhere"))
    fallback = _run(data)
    for a, b in zip(default, fallback, strict=True):
        assert (a.decision.decision, a.decision.route, a.decision.fraud_score) == \
            (b.decision.decision, b.decision.route, b.decision.fraud_score)
        assert a.decision == b.decision and a.store == b.store
