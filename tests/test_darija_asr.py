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


@pytest.mark.slow
def test_the_real_darija_model_reads_a_synthetic_statement_and_runs_in_the_pipeline(monkeypatch):
    """Runs only where the model and the generated audio exist (not in CI): ~/vericlaim-models, ~/vericlaim-data."""
    pytest.importorskip("faster_whisper")
    from vericlaim.evidence_store import invalid_citations
    from vericlaim.wer import darija_error_counts
    clip = Path.home() / "vericlaim-data" / "darija_v1_audio" / "S05.wav"
    if whisper_asr.darija_model_dir() is None or not clip.exists():
        pytest.skip("Darija model or synthetic audio not on this machine")
    reference = next(c["text"] for c in json.loads((SET / "statements.json").read_text(encoding="utf-8")) if c["id"] == "S05")
    counts = darija_error_counts(reference, whisper_asr.darija_transcriber(clip))
    assert counts["char_edits"] / counts["chars"] < 0.5
    monkeypatch.setenv("VERICLAIM_ASR", "whisper-darija")
    for r in _run(ROOT / "data" / "dev-audio"):
        assert invalid_citations(r.store, r.decision.citations) == []
        engines = {e.attributes.get("engine") for e in r.store.evidences if e.evidence_id == "ev-audio-transcript"}
        assert engines <= {"whisper-darija-int8"}


def test_report_covers_every_split_in_full_and_the_kept_model_beats_stock_small_on_the_test_split():
    results = json.loads((ROOT / "reports" / "darija_asr.json").read_text(encoding="utf-8"))["results"]
    sizes = {"prism": 357, "probe": 109, "synthetic": 24}
    for runs in results.values():
        for split, r in runs.items():
            assert r["clips"] == sizes[split] and r["wer_95ci"][0] <= r["wer"] <= r["wer_95ci"][1]
    kept, stock = results["ychafiqui-small"]["prism"], results["stock-small"]["prism"]
    assert kept["wer_95ci"][1] < stock["wer_95ci"][0]   # the intervals do not overlap


@pytest.mark.parametrize("name", ["S01.wav", "S01.ogg", "S01.opus", "S01.mp3", "S01.flac", "S01.m4a", "audio/S01.wav"])
def test_synthetic_audio_in_the_set_folder_is_git_ignored(name):
    import shutil
    import subprocess
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        pytest.skip("not a git checkout")
    ignored = subprocess.run(["git", "check-ignore", "-q", f"data/darija_v1/{name}"], cwd=ROOT).returncode == 0
    assert ignored, name   # the voice is CC BY-NC 4.0: its audio must never be committed
