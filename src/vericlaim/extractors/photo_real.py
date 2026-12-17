"""Real damage photos (.jpg, .png) read by an optional YOLOv8s detector trained on VehiDE (D60, D62). Experimental.

Perception only, OFF by default. Switched on with `VERICLAIM_REAL_PHOTO=1`, it needs `requirements-vision.txt` and the weights
(`VERICLAIM_YOLO_WEIGHTS`, default `data/vehide/runs/yolov8s-vehide-v2/weights/best.pt`, git-ignored). It writes one evidence per
photo, `ev-photo-real-<n>`, with the boxes found and a low confidence (at most 0.5, measured quality in
`reports/yolo_v2.json`). No rule, no consistency check, no fraud signal and no arbiter decision reads it: the evidence is
shown to the reviewer next to the others and nothing more. The arbiter never sees an image, only this text.

Errors (recorded, never fatal): low_quality (file unreadable, not an image, model or weights not available).
"""
from __future__ import annotations

import os
from pathlib import Path

from vericlaim.models import ErrorRecord, ErrorState, Evidence

STEP = "vision"
REAL_PHOTO_ENV = "VERICLAIM_REAL_PHOTO"
WEIGHTS_ENV = "VERICLAIM_YOLO_WEIGHTS"
DEFAULT_WEIGHTS = Path(__file__).resolve().parents[3] / "data" / "vehide" / "runs" / "yolov8s-vehide-v2" / "weights" / "best.pt"
CONFIDENCE_CAP = 0.5      # never above this: an experiment, not a measured reading
CONFIDENCE_NONE = 0.3     # "nothing detected" is weaker still
MIN_BOX_SCORE = 0.25      # detections below this score are not reported
MAX_BYTES = 20_000_000
SUFFIXES = {".jpg", ".jpeg", ".png"}
LABELS = {  # VehiDE class (Vietnamese, as in the annotation files) -> English label
    "be_den": "broken lamp", "mat_bo_phan": "missing part", "mop_lom": "dent", "rach": "tear", "thung": "hole",
    "tray_son": "scratch", "vo_kinh": "broken glass"}

_model = None


def real_photo_enabled() -> bool:
    """True when `VERICLAIM_REAL_PHOTO` is 1, true or yes."""
    return os.environ.get(REAL_PHOTO_ENV, "").strip().lower() in {"1", "true", "yes"}


def _weights() -> Path:
    return Path(os.environ.get(WEIGHTS_ENV) or DEFAULT_WEIGHTS)


def _load_model():
    """The YOLO model, loaded once. Raises ImportError (no ultralytics) or FileNotFoundError (no weights)."""
    global _model
    if _model is None:
        weights = _weights()
        if not weights.is_file():
            raise FileNotFoundError(weights.name)
        from ultralytics import YOLO  # noqa: PLC0415 - optional dependency (AGPL-3.0, see docs/THIRD_PARTY.md)

        _model = YOLO(str(weights))
    return _model


def detect(path: Path) -> list[dict]:
    """The detections of one image, best first: `{"class", "label", "score", "box": [x, y, w, h] in 0-1}`."""
    result = _load_model().predict(str(path), device="cpu", conf=MIN_BOX_SCORE, verbose=False)[0]
    names = result.names
    found = []
    for box in result.boxes:
        x, y, w, h = (round(float(v), 4) for v in box.xywhn[0])
        cls = names[int(box.cls[0])]
        found.append({"class": cls, "label": LABELS.get(cls, cls), "score": round(float(box.conf[0]), 3), "box": [x, y, w, h]})
    return sorted(found, key=lambda d: -d["score"])


def extract_real_photo(path: Path, index: int = 1) -> tuple[list[Evidence], list[ErrorRecord]]:
    """One `ev-photo-real-<index>` evidence for a photo, or an error record. Never raises."""
    path = Path(path)

    def fail(detail: str) -> tuple[list[Evidence], list[ErrorRecord]]:
        return [], [ErrorRecord(state=ErrorState.LOW_QUALITY, step=STEP, detail=detail)]

    if not path.is_file():
        return [], [ErrorRecord(state=ErrorState.EXTRACTION_FAILED, step=STEP, detail=f"file not found: {path.name}")]
    if path.suffix.lower() not in SUFFIXES or path.stat().st_size == 0 or path.stat().st_size > MAX_BYTES:
        return fail(f"not a usable photo: {path.name}")
    try:
        found = detect(path)
    except ImportError:
        return fail("real-photo detector needs ultralytics (requirements-vision.txt)")
    except FileNotFoundError:
        return fail("real-photo weights not found (see VERICLAIM_YOLO_WEIGHTS)")
    except Exception as exc:  # unreadable image, model failure: never fatal
        return fail(f"real photo not analysed: {type(exc).__name__}")
    counts: dict[str, int] = {}
    for d in found:
        counts[d["label"]] = counts.get(d["label"], 0) + 1
    if found:
        said = ", ".join(f"{n} {label}" for label, n in counts.items())
        confidence = min(CONFIDENCE_CAP, round(sum(d["score"] for d in found) / len(found), 2))
        claim = f"An experimental damage detector found in the photo: {said}."
    else:
        confidence, claim = CONFIDENCE_NONE, "An experimental damage detector found no damage in the photo."
    return [Evidence(evidence_id=f"ev-photo-real-{index}", source_type="image", source_ref=f"{path.name}#detector", claim=claim,
                     confidence=confidence, attributes={"experimental": True, "model": _weights().parent.parent.name, "detections": found,
                                                        "counts": counts})], []
