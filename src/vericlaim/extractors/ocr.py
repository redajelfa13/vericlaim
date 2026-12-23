"""Optional OCR for scanned (image-only) PDF estimates, with RapidOCR (D57).

Off by default: the setting is the environment variable `VERICLAIM_OCR=1` (the CLI flag `--ocr` sets it).
The text read here goes through the same strict labelled-line parser as a text PDF; only the confidence
of the evidences is lower. `rapidocr-onnxruntime` is imported on first use, so nothing changes when OCR is off.

Engine: `VERICLAIM_OCR_ENGINE=doctr` reads with docTR (python-doctr, Apache-2.0; GPU when torch sees one) instead of
RapidOCR. It read the synthetic scan set data/ocr_v1 better (docs/plans/ocr.md). When docTR is not installed or does
not load, OCR falls back to RapidOCR with a logged warning. Unset or any other value: RapidOCR, as before.
"""
from __future__ import annotations

import io
import logging
import os
import unicodedata
from pathlib import Path
from typing import Optional

OCR_ENV = "VERICLAIM_OCR"
ENGINE_ENV = "VERICLAIM_OCR_ENGINE"
OCR_CONFIDENCE = 0.85  # ceiling for evidences read by OCR (text PDF and .txt: 0.99)
MIN_OCR_SCORE = 0.6    # below this mean recognition score the scan counts as unreadable (low_quality)

# Words of the damaged zones of an estimate (French and English, as in `zones.py`). OCR often drops the spaces between
# words ("aile avantgauche"), and `zones.sides_in` matches whole words, so a glued zone would lose its sides.
ZONE_WORDS = frozenset({
    "aile", "avant", "arriere", "portiere", "pare-chocs", "pare-brise", "capot", "toit", "coffre", "hayon", "retroviseur",
    "phare", "feu", "bas", "de", "caisse", "gauche", "droite", "droit", "cote", "lateral", "laterale", "moteur", "boite",
    "vitesses", "embrayage", "left", "right", "front", "rear", "side", "door", "wing", "bumper", "hood", "roof", "trunk",
    "engine", "gearbox", "clutch", "fender", "headlight", "mirror"})

Box = tuple  # (four corners [[x, y], ...], text, score)
_engine = None
_engine_name: Optional[str] = None
log = logging.getLogger(__name__)


def ocr_enabled() -> bool:
    """True when `VERICLAIM_OCR` is set to 1, true or yes."""
    return os.environ.get(OCR_ENV, "").strip().lower() in {"1", "true", "yes"}


def engine_name() -> str:
    """The engine asked for: "doctr" when `VERICLAIM_OCR_ENGINE=doctr`, otherwise "rapidocr"."""
    return "doctr" if os.environ.get(ENGINE_ENV, "").strip().lower() == "doctr" else "rapidocr"


def _rapidocr():
    from rapidocr_onnxruntime import RapidOCR  # noqa: PLC0415 - optional dependency

    rapid = RapidOCR()
    return lambda rgb: [(box, text, float(score)) for box, text, score in (rapid(rgb)[0] or [])]


def _doctr():
    import torch  # noqa: PLC0415 - optional dependency
    from doctr.models import ocr_predictor  # noqa: PLC0415

    model = ocr_predictor(pretrained=True)
    if torch.cuda.is_available():
        model = model.cuda()

    def read(rgb) -> list[Box]:
        h, w = rgb.shape[:2]
        boxes = []
        for block in model([rgb]).pages[0].blocks:
            for line in block.lines:
                (x0, y0), (x1, y1) = line.geometry
                score = sum(word.confidence for word in line.words) / max(len(line.words), 1)
                boxes.append(([[x0 * w, y0 * h], [x1 * w, y0 * h], [x1 * w, y1 * h], [x0 * w, y1 * h]],
                              " ".join(word.value for word in line.words), float(score)))
        return boxes
    return read


def _get_engine():
    """The OCR engine, created once: a function page (RGB array) -> [(corners, text, score)].

    docTR when asked for and loadable, otherwise RapidOCR (raises ImportError when that is not installed either)."""
    global _engine, _engine_name
    wanted = engine_name()
    if _engine is None or _engine_name != wanted:
        _engine, _engine_name = None, wanted
        if wanted == "doctr":
            try:
                _engine = _doctr()
            except Exception as exc:  # noqa: BLE001 - not installed, no weights, no memory: fall back, never crash
                log.warning("docTR OCR unavailable (%s); falling back to RapidOCR", exc)
        if _engine is None:
            _engine = _rapidocr()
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
    pages: list[str] = []
    scores: list[float] = []
    for array in _page_images(path):
        boxes = engine(array)
        pages.append(boxes_to_text(boxes))
        scores += [score for _, _, score in boxes]
    text = "\n".join(p for p in pages if p)
    return text, (sum(scores) / len(scores) if scores else None)


def boxes_to_text(boxes: list[Box]) -> str:
    """One line per text box, top to bottom (by the top of the box): what the OCR path has always done."""
    lines = sorted(((min(point[1] for point in corners), text.strip()) for corners, text, _ in boxes), key=lambda line: line[0])
    return "\n".join(t for _, t in lines if t)


def rows_to_text(boxes: list[Box]) -> str:
    """Boxes on the same row joined left to right, rows top to bottom.

    An engine often cuts "Net à payer ...... 1 850,00 €" into two boxes; read one per line, the label and its value
    end up on different lines and the reader finds neither. Two boxes share a row when their vertical centres are
    closer than half the smaller box height."""
    items = []
    for corners, text, _ in boxes:
        ys, xs = [p[1] for p in corners], [p[0] for p in corners]
        if text.strip():
            items.append(((min(ys) + max(ys)) / 2, max(max(ys) - min(ys), 1.0), min(xs), text.strip()))
    rows: list[list[tuple[float, float, float, str]]] = []
    for item in sorted(items):
        if rows and abs(item[0] - rows[-1][-1][0]) < min(item[1], rows[-1][-1][1]) / 2:
            rows[-1].append(item)
        else:
            rows.append([item])
    return "\n".join(" ".join(t for *_, t in sorted(row, key=lambda i: i[2])) for row in rows)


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
