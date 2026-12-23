"""OCR engines, preprocessing and the estimate reader on the synthetic scan set data/ocr_v1 -> `reports/ocr_v1.json`.

Two steps, because the OCR engines and the pipeline live in different environments:

    python scripts/ocr_eval.py read --engine rapidocr --prep none --split dev      # GPU venv (EasyOCR, docTR)
    python scripts/ocr_eval.py score                                               # project venv

`read` writes each page's text boxes (corners, text, score) to `$VERICLAIM_OCR_RUNS/<engine>__<prep>__<split>.jsonl`,
one line per invoice, so a stopped run resumes. It stops (exit 3) when the GPU is above 85 C.
`score` runs the pipeline's own estimate reader (`extract_estimate`, OCR path) on each engine's text:
- total and date: exact value read by the reader, the only two fields the pipeline extracts;
- plate and shop: present in the OCR text after normalisation (the pipeline does not extract them);
- CER: page text against the rendered lines.
Two ways of making lines from the boxes are scored: `boxes` (one line per box, top to bottom, what
`ocr.ocr_pdf` does today) and `rows` (boxes on the same row joined left to right, `ocr.rows_to_text`).
Labels: `strict` (today's patterns) and `extended` (`VERICLAIM_ESTIMATE_LABELS=extended`).
The baseline `pipeline-default` is the reader with OCR off (every scan is low_quality).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
SET = ROOT / "data" / "ocr_v1"
IMAGES = Path(os.environ.get("VERICLAIM_OCR_SET", Path.home() / "vericlaim-data" / "ocr_v1"))
RUNS = Path(os.environ.get("VERICLAIM_OCR_RUNS", Path.home() / "vericlaim-data" / "ocr_runs"))
REPORT = ROOT / "reports" / "ocr_v1.json"
PREPS = ("none", "deskew", "denoise", "contrast", "binarise", "all")
ENGINES = ("rapidocr", "easyocr-fr", "easyocr-ar", "doctr")


def cases(split: str) -> list[dict[str, Any]]:
    rows = json.loads((SET / "labels.json").read_text(encoding="utf-8"))
    return [c for c in rows if split == "all" or c["split"] == split]


# ------------------------------------------------------------------ read (GPU venv)
def preprocess(gray, prep: str):
    """One preprocessing step (or all of them) on a grayscale page; returns a grayscale page."""
    import cv2
    import numpy as np
    steps = ("deskew", "denoise", "contrast", "binarise") if prep == "all" else (prep,)
    for step in steps:
        if step == "deskew":   # the angle whose row profile of dark pixels is sharpest, from -5 to 5 degrees
            small = cv2.resize(gray, None, fx=0.25, fy=0.25)
            ink = (small < 128).astype(np.float32)
            h, w = ink.shape
            best = max(np.arange(-5, 5.01, 0.25), key=lambda a: np.var(cv2.warpAffine(
                ink, cv2.getRotationMatrix2D((w / 2, h / 2), a, 1), (w, h)).sum(axis=1)))
            H, W = gray.shape
            gray = cv2.warpAffine(gray, cv2.getRotationMatrix2D((W / 2, H / 2), float(best), 1), (W, H),
                                  flags=cv2.INTER_CUBIC, borderValue=255)
        elif step == "denoise":
            gray = cv2.fastNlMeansDenoising(gray, None, h=12, templateWindowSize=7, searchWindowSize=21)
        elif step == "contrast":
            gray = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
        elif step == "binarise":
            gray = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 15)
    return gray


def engine(name: str):
    """A function page (RGB array) -> [(corners, text, score)]."""
    if name == "rapidocr":
        from rapidocr_onnxruntime import RapidOCR
        rapid = RapidOCR()
        return lambda rgb: [(b, t, float(s)) for b, t, s in (rapid(rgb)[0] or [])]
    if name.startswith("easyocr"):
        import easyocr
        reader = easyocr.Reader(["fr", "en"] if name == "easyocr-fr" else ["ar", "en"], gpu=True, verbose=False)
        return lambda rgb: [(b, t, float(s)) for b, t, s in reader.readtext(rgb)]
    if name == "doctr":
        from doctr.models import ocr_predictor
        model = ocr_predictor(pretrained=True).cuda()

        def read(rgb):
            page = model([rgb]).pages[0]
            h, w = rgb.shape[:2]
            out = []
            for block in page.blocks:
                for line in block.lines:
                    (x0, y0), (x1, y1) = line.geometry
                    text = " ".join(word.value for word in line.words)
                    score = sum(word.confidence for word in line.words) / max(len(line.words), 1)
                    out.append(([[x0 * w, y0 * h], [x1 * w, y0 * h], [x1 * w, y1 * h], [x0 * w, y1 * h]], text, score))
            return out
        return read
    raise SystemExit(f"unknown engine {name}")


def gpu_temperature() -> int:
    try:
        return int(subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                                  capture_output=True, text=True, check=True).stdout.split()[0])
    except (OSError, subprocess.CalledProcessError, IndexError, ValueError):
        return 0


def read(engine_name: str, prep: str, split: str) -> int:
    import cv2
    RUNS.mkdir(parents=True, exist_ok=True)
    out = RUNS / f"{engine_name}__{prep}__{split}.jsonl"
    done = {json.loads(line)["id"] for line in out.read_text(encoding="utf-8").splitlines()} if out.exists() else set()
    ocr = engine(engine_name)
    with out.open("a", encoding="utf-8") as f:
        for case in cases(split):
            if case["id"] in done:
                continue
            if gpu_temperature() > 85:
                print("GPU above 85 C: stopping; rerun to resume", file=sys.stderr)
                return 3
            gray = cv2.imread(str(IMAGES / f"{case['id']}.jpg"), cv2.IMREAD_GRAYSCALE)
            started = time.perf_counter()
            page = preprocess(gray, prep) if prep != "none" else gray
            boxes = ocr(cv2.cvtColor(page, cv2.COLOR_GRAY2RGB))
            seconds = time.perf_counter() - started
            f.write(json.dumps({"id": case["id"], "seconds": round(seconds, 3), "boxes": [
                [[[round(float(x), 1), round(float(y), 1)] for x, y in b], t, round(s, 4)] for b, t, s in boxes]},
                ensure_ascii=False) + "\n")
            f.flush()
    print(f"{engine_name} {prep} {split}: done")
    return 0


# ------------------------------------------------------------------ score (project venv)
def _norm(text: str) -> str:
    t = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in t if c.isalnum() and not unicodedata.combining(c))


def _plate_found(plate: str, text: str) -> bool:
    """Every part of the plate appears, in any order (Arabic plates are drawn right to left)."""
    import re
    norm = _norm(text)
    return all(_norm(part) in norm for part in re.split(r"[-\s|]+", plate) if part)


def _cer(reference: str, hypothesis: str) -> tuple[int, int]:
    from vericlaim.wer import edits
    ref, hyp = " ".join(reference.split()), " ".join(hypothesis.split())
    return edits(list(ref), list(hyp)), len(ref)


def fields(pdf: Path, text: str | None, score: float | None) -> dict[str, Any]:
    """What the pipeline's estimate reader gets from this OCR text (None text = OCR off)."""
    from unittest import mock

    from vericlaim.extractors import ocr as ocr_module
    from vericlaim.extractors.estimate import extract_estimate
    if text is None:
        evidences, _ = extract_estimate(pdf, ocr_on=False)
    else:
        with mock.patch.object(ocr_module, "ocr_pdf", lambda _path: (text, score)):
            evidences, _ = extract_estimate(pdf, ocr_on=True)
    got = {e.evidence_id: e.attributes for e in evidences}
    return {"total": got.get("ev-pdf-estimate-amount", {}).get("amount_eur"),
            "date": got.get("ev-pdf-estimate-date", {}).get("estimate_date")}


def score_run(rows: list[dict[str, Any]] | None, split_cases: list[dict[str, Any]], lines: str) -> dict[str, Any]:
    from vericlaim.extractors.ocr import boxes_to_text, rows_to_text
    by_id = {r["id"]: r for r in rows} if rows is not None else {}
    right = {"total": 0, "date": 0, "plate": 0, "shop": 0}
    char_edits = chars = 0
    seconds = []
    for case in split_cases:
        reference = "\n".join(case["lines"])
        if rows is None:
            text, score = None, None
        else:
            row = by_id[case["id"]]
            boxes = [(b, t, s) for b, t, s in row["boxes"]]
            text = rows_to_text(boxes) if lines == "rows" else boxes_to_text(boxes)
            score = sum(s for _, _, s in boxes) / len(boxes) if boxes else None
            seconds.append(row["seconds"])
        got = fields(IMAGES / f"{case['id']}.pdf", text, score)
        right["total"] += got["total"] is not None and abs(got["total"] - case["total_eur"]) < 0.005
        right["date"] += got["date"] == case["date"]
        right["plate"] += bool(text) and _plate_found(case["plate"], text or "")
        right["shop"] += bool(text) and _norm(case["shop"].replace("(exemple)", "")) in _norm(text or "")
        e, n = _cer(reference, text or "")
        char_edits, chars = char_edits + e, chars + n
    n = len(split_cases)
    out: dict[str, Any] = {"invoices": n, **{f"{k}_accuracy": round(v / n, 3) for k, v in right.items()},
                           "fields_right": round(sum(right.values()) / (4 * n), 3), "cer": round(char_edits / chars, 4)}
    if seconds:
        out["seconds_per_page"] = round(sum(seconds) / len(seconds), 3)
    return out


def score(splits: tuple[str, ...]) -> int:
    results: dict[str, Any] = {}
    for split in splits:
        split_cases = cases(split)
        for labels in ("strict", "extended"):
            os.environ["VERICLAIM_ESTIMATE_LABELS"] = labels
            results.setdefault("pipeline-default (OCR off)", {}).setdefault(split, {})[labels] = \
                score_run(None, split_cases, "boxes")
            for path in sorted(RUNS.glob(f"*__{split}.jsonl")):
                engine_name, prep, _ = path.stem.split("__")
                rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
                if len(rows) < len(split_cases):
                    continue  # unfinished run
                for lines in ("boxes", "rows"):
                    key = f"{engine_name} | prep {prep} | {lines}"
                    results.setdefault(key, {}).setdefault(split, {})[labels] = score_run(rows, split_cases, lines)
    os.environ.pop("VERICLAIM_ESTIMATE_LABELS", None)
    old = json.loads(REPORT.read_text(encoding="utf-8")) if REPORT.exists() else {}
    merged = old.get("results", {})
    for key, by_split in results.items():
        merged.setdefault(key, {}).update(by_split)
    REPORT.write_text(json.dumps({
        "set": "data/ocr_v1: 60 synthetic invoices, rendered and damaged like scans (not real scans)",
        "splits": {"dev": "30 invoices, used for every choice", "heldout": "30 invoices, scored once at the end"},
        "fields": "total and date read by the pipeline's estimate reader; plate and shop found in the OCR text",
        "results": merged}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for key, by_split in sorted(merged.items()):
        for split, by_labels in by_split.items():
            for labels, r in by_labels.items():
                print(f"{key:44} {split:8} {labels:8} total {r['total_accuracy']:.2f} date {r['date_accuracy']:.2f} "
                      f"plate {r['plate_accuracy']:.2f} shop {r['shop_accuracy']:.2f} CER {r['cer']:.3f} "
                      f"{r.get('seconds_per_page', '')}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("read")
    r.add_argument("--engine", choices=ENGINES, required=True)
    r.add_argument("--prep", choices=PREPS, default="none")
    r.add_argument("--split", choices=["dev", "heldout"], required=True)
    s = sub.add_parser("score")
    s.add_argument("--split", choices=["dev", "heldout"], action="append")
    args = parser.parse_args()
    if args.command == "read":
        return read(args.engine, args.prep, args.split)
    return score(tuple(args.split or ["dev"]))


if __name__ == "__main__":
    sys.exit(main())
