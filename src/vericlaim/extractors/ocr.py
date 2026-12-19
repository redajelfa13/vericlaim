"""Optional OCR for scanned (image-only) PDF estimates, with RapidOCR (D57).

Off by default: the setting is the environment variable `VERICLAIM_OCR=1` (the CLI flag `--ocr` sets it).
The text read here goes through the same strict labelled-line parser as a text PDF; only the confidence
of the evidences is lower. `rapidocr-onnxruntime` is imported on first use, so nothing changes when OCR is off.
"""
from __future__ import annotations

import io
import logging
import os
import unicodedata
from pathlib import Path
from typing import Optional

OCR_ENV = "VERICLAIM_OCR"
OCR_CONFIDENCE = 0.85  # ceiling for evidences read by OCR (text PDF and .txt: 0.99)
MIN_OCR_SCORE = 0.6    # below this mean recognition score the scan counts as unreadable (low_quality)

# Words of the damaged zones of an estimate (French and English, as in `zones.py`). OCR often drops the spaces between
# words ("aile avantgauche"), and `zones.sides_in` matches whole words, so a glued zone would lose its sides.
ZONE_WORDS = frozenset({
    "aile", "avant", "arriere", "portiere", "pare-chocs", "pare-brise", "capot", "toit", "coffre", "hayon", "retroviseur",
    "phare", "feu", "bas", "de", "caisse", "gauche", "droite", "droit", "cote", "lateral", "laterale", "moteur", "boite",
    "vitesses", "embrayage", "left", "right", "front", "rear", "side", "door", "wing", "bumper", "hood", "roof", "trunk",
    "engine", "gearbox", "clutch", "fender", "headlight", "mirror"})

_engine = None


def ocr_enabled() -> bool:
    """True when `VERICLAIM_OCR` is set to 1, true or yes."""
    return os.environ.get(OCR_ENV, "").strip().lower() in {"1", "true", "yes"}


def _get_engine():
    """The RapidOCR engine, created once (loading the models takes about a second)."""
    global _engine
    if _engine is None:
        from rapidocr_onnxruntime import RapidOCR  # noqa: PLC0415 - optional dependency

        _engine = RapidOCR()
    return _engine


def _page_images(path: Path) -> list:
    """The embedded images of every page, as numpy arrays (a scan is a page made of one image)."""
    import numpy as np
    from PIL import Image
    from pypdf import PdfReader

    logging.getLogger("pypdf").setLevel(logging.ERROR)
    arrays = []
    for page in PdfReader(path).pages:
        for image in page.images:
            arrays.append(np.array(Image.open(io.BytesIO(image.data)).convert("RGB")))
    return arrays


def ocr_pdf(path: Path) -> tuple[str, Optional[float]]:
    """Read the text of a scanned PDF: `(text, mean recognition score)`; `("", None)` when nothing was read.

    Lines are returned top to bottom. Raises ImportError when rapidocr-onnxruntime is not installed.
    """
    engine = _get_engine()
    lines: list[tuple[float, float, str]] = []
    scores: list[float] = []
    for page_number, array in enumerate(_page_images(path)):
        result, _ = engine(array)
        for box, text, score in result or []:
            lines.append((page_number, min(point[1] for point in box), text.strip()))
            scores.append(float(score))
    lines.sort(key=lambda item: (item[0], item[1]))
    text = "\n".join(t for _, _, t in lines if t)
    return text, (sum(scores) / len(scores) if scores else None)


def _segment(token: str) -> Optional[list[str]]:
    """Split a glued token into zone words with the fewest words, or None if some part is not a known word."""
    plain = "".join(c for c in unicodedata.normalize("NFKD", token.lower()) if not unicodedata.combining(c))
    if len(plain) != len(token):
        return None
    best: list[Optional[list[str]]] = [None] * (len(token) + 1)
    best[0] = []
    for end in range(1, len(token) + 1):
        for start in range(end):
            prefix, current = best[start], best[end]
            if prefix is not None and plain[start:end] in ZONE_WORDS:
                candidate = prefix + [token[start:end]]
                if current is None or len(candidate) < len(current):
                    best[end] = candidate
    return best[len(token)]


def normalise_zone(text: str) -> str:
    """Put back the spaces OCR dropped in a zone: "aile avantgauche" -> "aile avant gauche".

    Only a token that splits completely into known zone words is changed; anything else is returned as read
    (no fuzzy matching, no guessing of letters).
    """
    out = []
    for token in text.split():
        parts = _segment(token) if token.lower() not in ZONE_WORDS else None
        out.extend(parts if parts else [token])
    return " ".join(out)
