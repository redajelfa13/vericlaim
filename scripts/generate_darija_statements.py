"""Speak the synthetic Darija statements of data/darija_v1/statements.json with a text-to-speech model (no person).

    python scripts/generate_darija_statements.py      # needs transformers and torch (the GPU venv)

Voice: `facebook/mms-tts-ara` (MMS, Arabic, CC BY-NC 4.0: non-commercial). It reads the Arabic script with a Modern
Standard Arabic voice, so the audio sounds less Moroccan than a real speaker. Because of that licence the audio is
written outside the repository, to `$VERICLAIM_DARIJA_AUDIO` (default ~/vericlaim-data/darija_v1_audio). The
references and the generator are in the repository. Runs on the CPU with a fixed seed per statement.
"""
from __future__ import annotations

import json
import os
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATEMENTS = ROOT / "data" / "darija_v1" / "statements.json"
AUDIO = Path(os.environ.get("VERICLAIM_DARIJA_AUDIO", Path.home() / "vericlaim-data" / "darija_v1_audio"))
VOICE = "facebook/mms-tts-ara"


def main() -> int:
    import torch
    from transformers import AutoTokenizer, VitsModel

    tokenizer, model = AutoTokenizer.from_pretrained(VOICE), VitsModel.from_pretrained(VOICE).eval()
    AUDIO.mkdir(parents=True, exist_ok=True)
    for i, case in enumerate(json.loads(STATEMENTS.read_text(encoding="utf-8"))):
        torch.manual_seed(1000 + i)
        with torch.no_grad():
            samples = model(**tokenizer(case["text"], return_tensors="pt")).waveform[0]
        pcm = (samples.clamp(-1, 1) * 32767).to(torch.int16).numpy().tobytes()
        with wave.open(str(AUDIO / case["audio"]), "wb") as f:
            f.setnchannels(1), f.setsampwidth(2), f.setframerate(model.config.sampling_rate)
            f.writeframes(pcm)
    print(f"{i + 1} statements written to {AUDIO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
