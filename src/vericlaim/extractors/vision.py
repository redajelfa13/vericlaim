"""Damage photo extractor for the synthetic SVG photos: deterministic geometry, no model (D41).

What is measured, and from where:
- damaged / not damaged and severity: from the geometry. A shape filled with a red colour is damage; its
  bounding box is compared with the bounding box of the vehicle shapes (`damage_ratio`).
- which sides the photo is about (`sides`): from the words of the SVG (title, description, captions), read
  with `vericlaim.zones`. A flat drawing has no left or right in its geometry, so this part is text, not vision.
Words never create damage: a caption that says "damage" without a red shape gives `damaged: False`.

Errors (recorded, never fatal): extraction_failed (file not found), low_quality (empty, not an SVG, not parseable,
entity declarations, too large). Other photo formats (.jpg, .png) are not analysed and produce nothing (known limit).
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional

from vericlaim.models import ErrorRecord, ErrorState, Evidence
from vericlaim.zones import sides_in

STEP = "vision"
CONFIDENCE_DAMAGED = 0.90  # values of the starter's expected-evidence-store.json, not measured
CONFIDENCE_CLEAR = 0.86
MAX_BYTES = 1_000_000
MODERATE_FROM = 0.03  # damage_ratio thresholds, fixed before any held-out run
SEVERE_FROM = 0.20

_NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_TOKEN = re.compile(r"[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
Box = tuple[float, float, float, float]


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _path_box(d: str) -> Optional[Box]:
    """Bounding box of the points of a path (M L H V C S Q T Z, absolute or relative; arcs are not used)."""
    xs: list[float] = []
    ys: list[float] = []
    cx = cy = 0.0
    cmd = ""
    nums: list[float] = []
    tokens = _TOKEN.findall(d)

    def flush() -> None:
        nonlocal cx, cy
        rel, c = cmd.islower(), cmd.upper()
        step = {"M": 2, "L": 2, "T": 2, "H": 1, "V": 1, "Q": 4, "S": 4, "C": 6}.get(c)
        if step is None:
            return
        for i in range(0, len(nums) - step + 1, step):
            chunk = nums[i:i + step]
            if c == "H":
                cx = chunk[0] + (cx if rel else 0)
                xs.append(cx); ys.append(cy)
                continue
            if c == "V":
                cy = chunk[0] + (cy if rel else 0)
                xs.append(cx); ys.append(cy)
                continue
            pts = [(chunk[j] + (cx if rel else 0), chunk[j + 1] + (cy if rel else 0)) for j in range(0, step, 2)]
            for x, y in pts:
                xs.append(x); ys.append(y)
            cx, cy = pts[-1]

    for tok in tokens:
        if tok.isalpha():
            if cmd:
                flush()
            cmd, nums = tok, []
            if tok in "zZ":
                cmd = ""
        else:
            nums.append(float(tok))
    if cmd:
        flush()
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def _shape_box(el: ET.Element) -> Optional[Box]:
    tag, get = _local(el.tag), el.get
    try:
        if tag == "path":
            return _path_box(get("d", ""))
        if tag == "rect":
            x, y, w, h = (float(get(k, 0)) for k in ("x", "y", "width", "height"))
            return (x, y, x + w, y + h)
        if tag in ("circle", "ellipse"):
            cx, cy = float(get("cx", 0)), float(get("cy", 0))
            rx = float(get("rx", get("r", 0)))
            ry = float(get("ry", get("r", 0)))
            return (cx - rx, cy - ry, cx + rx, cy + ry)
        if tag == "polygon":
            nums = [float(n) for n in _NUM.findall(get("points", ""))]
            return (min(nums[0::2]), min(nums[1::2]), max(nums[0::2]), max(nums[1::2])) if len(nums) >= 4 else None
    except ValueError:
        return None
    return None


def _is_red(el: ET.Element) -> bool:
    fill = (el.get("fill") or "").strip().lower()
    if fill.startswith("#") and len(fill) in (4, 7):
        digits = fill[1:] if len(fill) == 7 else "".join(c * 2 for c in fill[1:])
        try:
            r, g, b = (int(digits[i:i + 2], 16) for i in (0, 2, 4))
        except ValueError:
            return False
    elif fill.startswith("rgb("):
        try:
            r, g, b = (int(float(v)) for v in fill[4:].rstrip(") ").split(",")[:3])
        except ValueError:
            return False
    else:
        return False
    try:
        opacity = float(el.get("fill-opacity", 1))
    except ValueError:
        opacity = 1.0
    return r >= 150 and g <= 120 and b <= 120 and opacity > 0.3


def _area(box: Box) -> float:
    return max(box[2] - box[0], 0.0) * max(box[3] - box[1], 0.0)


def _union(boxes: list[Box]) -> Optional[Box]:
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes)) if boxes else None


def _evidence_id(path: Path) -> str:
    stem = re.sub(r"[^a-z0-9]+", "-", path.stem.lower()).strip("-")
    stem = stem[len("damage-"):] if stem.startswith("damage-") else stem
    return f"ev-photo-{stem or 'photo'}"


def _error(state: ErrorState, detail: str) -> tuple[list[Evidence], list[ErrorRecord]]:
    return [], [ErrorRecord(state=state, step=STEP, detail=detail)]


def extract_photo(path: Path) -> tuple[list[Evidence], list[ErrorRecord]]:
    """One `ev-photo-<view>` evidence for an SVG photo, or an error record. Never raises."""
    path = Path(path)
    if path.suffix.lower() != ".svg":
        return [], []  # not analysed: only the synthetic SVG photos are read
    try:
        if not path.is_file():
            return _error(ErrorState.EXTRACTION_FAILED, f"photo not found: {path.name}")
        if path.stat().st_size > MAX_BYTES:
            return _error(ErrorState.LOW_QUALITY, f"photo too large: {path.name}")
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        if "<!ENTITY" in text.upper():
            return _error(ErrorState.LOW_QUALITY, f"photo rejected (entity declarations): {path.name}")
        root = ET.fromstring(text)
        if _local(root.tag) != "svg":
            return _error(ErrorState.LOW_QUALITY, f"not an SVG image: {path.name}")
    except (OSError, ET.ParseError, ValueError):
        return _error(ErrorState.LOW_QUALITY, f"unreadable photo: {path.name}")

    try:
        view = [float(v) for v in _NUM.findall(root.get("viewBox", ""))]
        canvas_w = view[2] if len(view) == 4 else float(_NUM.findall(root.get("width", "0"))[0])
    except (ValueError, IndexError):
        canvas_w = 0.0
    red: list[Box] = []
    body: list[Box] = []
    for el in root.iter():
        box = _shape_box(el)
        if box is None:
            continue
        if _is_red(el):
            red.append(box)
        elif not canvas_w or box[2] - box[0] < 0.9 * canvas_w:  # skip the background and the ground
            body.append(box)
    words = " ".join(" ".join(el.itertext()) for el in root.iter() if _local(el.tag) in ("title", "desc", "text"))
    sides = sorted(sides_in(words))

    damage, vehicle = _union(red), _union(body)
    ratio = 0.0
    if damage:
        reference = _area(vehicle) if vehicle else (canvas_w * canvas_w * 0.58 or 1.0)
        ratio = min(_area(damage) / reference, 1.0) if reference else 0.0
    damaged = damage is not None
    severity = "none" if not damaged else "minor" if ratio < MODERATE_FROM else "moderate" if ratio < SEVERE_FROM else "severe"
    where = "/".join(sides) or "unspecified side"
    if damaged:
        claim = f"The photo {path.name} shows {severity} damage ({where})."
    else:
        claim = f"The photo {path.name} shows no notable damage ({where})."
    return [Evidence(
        evidence_id=_evidence_id(path), source_type="image",
        source_ref=f"{path.name}#{'damage' if damaged else 'title'}", claim=claim,
        confidence=CONFIDENCE_DAMAGED if damaged else CONFIDENCE_CLEAR,
        attributes={"damaged": damaged, "severity": severity, "sides": sides, "damage_ratio": round(ratio, 3)},
    )], []
