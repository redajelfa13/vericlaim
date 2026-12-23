"""Stage B engine (D42): speech recognition with faster-whisper ("small" by default, int8, CPU, greedy decoding).

Imported only when `VERICLAIM_ASR=whisper`, so the rest of the project never needs the library. The size is set with
`VERICLAIM_WHISPER_MODEL` (default "small", D46; "base" is 3x faster but misheard the year in 6 of 6 dev statements) and the spoken language with `VERICLAIM_ASR_LANGUAGE` (default "en"; "fr" for
French, "auto" to detect). The model is
downloaded once by faster-whisper into its local cache; after that no network is used. Decoding is greedy
(`beam_size=1`, temperature 0), so the same audio gives the same text on the same machine.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

MODEL_SIZE = os.environ.get("VERICLAIM_WHISPER_MODEL", "small")
COMPUTE_TYPE = "int8"
LANGUAGE = {"auto": None}.get(os.environ.get("VERICLAIM_ASR_LANGUAGE", "en"), os.environ.get("VERICLAIM_ASR_LANGUAGE", "en"))


@lru_cache(maxsize=1)
def _model():
    from faster_whisper import WhisperModel
    return WhisperModel(MODEL_SIZE, device="cpu", compute_type=COMPUTE_TYPE)


def whisper_transcriber(path: Path) -> str:
    """The text Whisper hears in an audio file."""
    segments, _info = _model().transcribe(str(path), language=LANGUAGE, beam_size=1, temperature=0.0,
                                          condition_on_previous_text=False)
    return " ".join(segment.text.strip() for segment in segments).strip()


whisper_transcriber.engine = f"whisper-{MODEL_SIZE}-{COMPUTE_TYPE}"  # type: ignore[attr-defined]


# ---------------------------------------------------------------- optional Darija model (docs/plans/whisper-darija.md)
DARIJA_ENV = "VERICLAIM_DARIJA_MODEL"
DEFAULT_DARIJA_MODEL = Path.home() / "vericlaim-models" / "ct2" / "darija"


def darija_model_dir() -> Path | None:
    """The CTranslate2 folder of the Darija model (`$VERICLAIM_DARIJA_MODEL`), or None when it is not there."""
    folder = Path(os.environ.get(DARIJA_ENV, DEFAULT_DARIJA_MODEL)).expanduser()
    return folder if (folder / "model.bin").is_file() else None


@lru_cache(maxsize=1)
def _darija_model(folder: str):
    from faster_whisper import WhisperModel
    return WhisperModel(folder, device="cpu", compute_type=COMPUTE_TYPE)


def darija_transcriber(path: Path) -> str:
    """The text the Darija model hears (language "ar", same greedy decoding as the stock engine)."""
    folder = darija_model_dir()
    if folder is None:
        raise FileNotFoundError(f"no Darija model in ${DARIJA_ENV}")
    segments, _info = _darija_model(str(folder)).transcribe(str(path), language="ar", beam_size=1, temperature=0.0,
                                                           condition_on_previous_text=False)
    return " ".join(segment.text.strip() for segment in segments).strip()


darija_transcriber.engine = f"whisper-darija-{COMPUTE_TYPE}"  # type: ignore[attr-defined]
