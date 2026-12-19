"""Stage B (D42): real faster-whisper on the audio dev set. Skipped when the library or its cached model is missing."""
import json
from pathlib import Path

import pytest

pytest.importorskip("faster_whisper")
DATA = Path(__file__).resolve().parents[1] / "data" / "dev-audio"


@pytest.fixture(scope="module")
def whisper():
    from faster_whisper import WhisperModel
    try:
        WhisperModel("small", device="cpu", compute_type="int8", local_files_only=True)
    except Exception:
        pytest.skip("Whisper small model is not in the local cache (it is downloaded on first real use)")
    from vericlaim.extractors import whisper_asr
    return whisper_asr.whisper_transcriber


def test_dev_audio_labels_match_the_claims():
    claims = json.loads((DATA / "claims.json").read_text(encoding="utf-8"))
    assert len(claims) == 6
    for claim in claims:
        folder = DATA / claim["claim_id"]
        assert f"{claim['claim_id']}/statement.wav" in claim["attachments"]
        assert (folder / "statement.wav").stat().st_size < 400_000 and (folder / "statement.txt").read_text(encoding="utf-8").strip()
        assert not any(a.endswith(".txt") and "statement" in a for a in claim["attachments"])  # a .txt would be read as the estimate


def test_whisper_hears_the_sides_and_most_words(whisper):
    from vericlaim.wer import word_error_rate
    from vericlaim.zones import sides_in
    for claim_id in ("CLM-SYN-001", "CLM-AUD-005"):
        folder = DATA / claim_id
        label = (folder / "statement.txt").read_text(encoding="utf-8")
        heard = whisper(folder / "statement.wav")
        assert word_error_rate(label, heard) < 0.3
        assert sides_in(heard) & {"left", "right"} == sides_in(label) & {"left", "right"}


@pytest.mark.slow
def test_pipeline_with_the_whisper_engine_never_crashes_and_cites_valid_evidence(whisper, monkeypatch):
    from vericlaim.evidence_store import invalid_citations
    from vericlaim.models import Policy
    from vericlaim.pipeline import process_claim
    monkeypatch.setenv("VERICLAIM_ASR", "whisper")
    policies = [Policy.model_validate(p) for p in json.loads((DATA / "policies.json").read_text(encoding="utf-8"))]
    for claim in json.loads((DATA / "claims.json").read_text(encoding="utf-8")):
        r = process_claim(claim, policies, DATA)
        assert invalid_citations(r.store, r.decision.citations) == []
        assert any(e.evidence_id == "ev-audio-transcript" and e.attributes["engine"] == "whisper-small-int8"
                   for e in r.store.evidences)
        assert r.decision.fraud_score == 0.0 or claim["claim_id"] in {"CLM-SYN-003", "CLM-SYN-004"}  # audio never adds fraud score


def test_french_dev_statements_have_labels_and_a_measured_report():
    fr = DATA.parent / "dev-audio-fr"
    for claim_id in ("FR-001", "FR-002"):
        assert (fr / claim_id / "statement.wav").is_file() and "novembre 2026" in (fr / claim_id / "statement.txt").read_text(encoding="utf-8")
    report = json.loads((DATA.parents[1] / "reports" / "audio_wer_fr.json").read_text(encoding="utf-8"))
    assert {"whisper-base-int8", "whisper-small-int8"} <= set(report)
    assert report["whisper-small-int8"]["mean_wer"]["fr"] < report["whisper-small-int8"]["mean_wer"]["en"]  # French setting helps
