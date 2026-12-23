"""Darija speech-to-text: the synthetic statement set (data/darija_v1) and the evaluation report."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SET = ROOT / "data" / "darija_v1"


def test_synthetic_set_has_at_least_20_arabic_script_statements_with_hashed_audio_names():
    cases = json.loads((SET / "statements.json").read_text(encoding="utf-8"))
    assert len(cases) >= 20 and len({c["id"] for c in cases}) == len(cases)
    assert all(re.search(r"[\u0600-\u06ff]", c["text"]) and not re.search(r"\d", c["text"]) for c in cases)
    hashed = {line.split("  ")[1] for line in (SET / "AUDIO.sha256").read_text(encoding="utf-8").splitlines()}
    assert hashed == {c["audio"] for c in cases}
    assert not list(SET.glob("*.wav"))   # the audio stays outside the repository (non-commercial voice licence)
