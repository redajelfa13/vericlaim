"""Second damage detector: YOLOv8s on the full local VehiDE dataset, on a GPU (needs requirements-vision.txt).

    python scripts/yolo_v2.py prepare            # splits and labels under data/vehide/yolo_v2/
    python scripts/yolo_v2.py train --hours 3    # weights under data/vehide/runs/ (git-ignored)
    python scripts/yolo_v2.py evaluate           # old and new detector on the same test split -> reports/yolo_v2.json
    python scripts/yolo_v2.py figures            # charts of that report -> docs/img/

Splits (seed 42): test = the official VehiDE validation annotations; train and val = 90 / 10 of the official train
annotations. Files with identical bytes are kept once, so no image is in two splits. Images, labels and weights stay
on this machine: VehiDE photos carry an e-mail address and licence plates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
RUN = "yolov8s-vehide-v2"
OLD_RUN = "yolov8n-vehide"
SOURCES = {"train": ("0Train_via_annos.json", "image/image"), "test": ("0Val_via_annos.json", "validation/validation")}


def usable(data: Path, source: str) -> list[tuple[str, Path, list[dict], tuple[int, int], str]]:
    """(name, path, regions, size, sha256) of every annotated image of one official set that opens completely."""
    from PIL import Image

    annotations, folder = SOURCES[source]
    entries = json.loads((data / "full" / annotations).read_text(encoding="utf-8"))
    out = []
    for name in sorted(entries):
        path, regions = data / "full" / folder / name, entries[name].get("regions")
        if not regions or not path.is_file():
            continue
        try:
            with Image.open(path) as image:
                image.load()
                size = image.size
        except OSError:
            continue
        out.append((name, path, regions, size, hashlib.sha256(path.read_bytes()).hexdigest()))
    return out


def split(data: Path) -> dict[str, list]:
    """The three splits. A file content appears once; test keeps it first."""
    seen: set[str] = set()

    def unique(items: list) -> list:
        kept = []
        for item in items:
            if item[4] not in seen:
                seen.add(item[4])
                kept.append(item)
        return kept

    test = unique(usable(data, "test"))
    rest = unique(usable(data, "train"))
    random.Random(SEED).shuffle(rest)
    n_val = len(rest) // 10
    return {"train": rest[n_val:], "val": rest[:n_val], "test": test}


def label_line(region: dict, classes: list[str], width: int, height: int) -> str:
    """One YOLO box (class, x centre, y centre, width, height in 0-1) around a VIA polygon."""
    x0, x1 = max(min(region["all_x"]), 0), min(max(region["all_x"]), width)
    y0, y1 = max(min(region["all_y"]), 0), min(max(region["all_y"]), height)
    return (f"{classes.index(region['class'])} {(x0 + x1) / 2 / width:.6f} {(y0 + y1) / 2 / height:.6f} "
            f"{(x1 - x0) / width:.6f} {(y1 - y0) / height:.6f}")


def prepare(data: Path) -> dict:
    splits = split(data)
    classes = sorted({r["class"] for items in splits.values() for item in items for r in item[2]})
    out = data / "yolo_v2"
    if out.exists():
        shutil.rmtree(out)
    for part, items in splits.items():
        (out / "images" / part).mkdir(parents=True)
        (out / "labels" / part).mkdir(parents=True)
        for name, path, regions, (width, height), _ in items:
            (out / "images" / part / name).symlink_to(path.resolve())
            lines = [label_line(r, classes, width, height) for r in regions]
            (out / "labels" / part / f"{Path(name).stem}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    names = "\n".join(f"  {i}: {c}" for i, c in enumerate(classes))
    (out / "vehide.yaml").write_text(
        f"path: {out.resolve().as_posix()}\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n{names}\n",
        encoding="utf-8")
    summary = {"seed": SEED, "classes": classes, "images": {part: len(items) for part, items in splits.items()}}
    (out / "split.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    return summary


def train(data: Path, hours: float, batch: int, model: str) -> None:
    import os

    from ultralytics import YOLO  # optional dependency (AGPL-3.0)

    (data / "pretrained").mkdir(exist_ok=True)
    os.chdir(data / "pretrained")  # downloaded starting weights stay under data/
    last = data / "runs" / RUN / "weights" / "last.pt"
    if last.is_file():
        YOLO(str(last)).train(resume=True)
        return
    YOLO(model).train(data=str(data / "yolo_v2" / "vehide.yaml"), epochs=100, time=hours, imgsz=640, batch=batch,
                      device=0, workers=8, seed=SEED, deterministic=True, patience=15, plots=False,
                      project=str(data / "runs"), name=RUN, exist_ok=True)


def measure(weights: Path, data: Path, device: str) -> dict:
    """mAP and per-class precision / recall of one detector on the test split, then time per image on the CPU."""
    import statistics
    import time

    from ultralytics import YOLO

    model = YOLO(str(weights))
    metrics = model.val(data=str(data / "yolo_v2" / "vehide.yaml"), split="test", device=device, imgsz=640,
                        batch=8, plots=False, verbose=False, project=str(data / "runs"), name="val", exist_ok=True)
    box = metrics.box
    per_class = {metrics.names[int(c)]: {"precision": round(float(box.p[i]), 3), "recall": round(float(box.r[i]), 3),
                                         "ap50": round(float(box.ap50[i]), 3), "ap50_95": round(float(box.ap[i]), 3)}
                 for i, c in enumerate(box.ap_class_index)}
    images = sorted((data / "yolo_v2" / "images" / "test").iterdir())[:50]
    model.predict(str(images[0]), device="cpu", verbose=False)
    times = []
    for image in images:
        start = time.perf_counter()
        model.predict(str(image), device="cpu", verbose=False)
        times.append((time.perf_counter() - start) * 1000)
    return {"map50": round(float(box.map50), 3), "map50_95": round(float(box.map), 3),
            "precision": round(float(box.mp), 3), "recall": round(float(box.mr), 3), "per_class": per_class,
            "cpu_ms_mean": round(statistics.fmean(times), 1), "cpu_images_timed": len(times)}


def better(new: dict, old: dict) -> bool:
    """The new detector replaces the old one only if it wins on both mAP figures."""
    return new["map50"] > old["map50"] and new["map50_95"] > old["map50_95"]


def evaluate(data: Path, device: str) -> dict:
    results = data / "runs" / RUN / "results.csv"
    report = {
        "note": "Test = official VehiDE validation annotations, not used for training or early stopping of either "
                "detector. Both measured with the same settings.",
        "split": json.loads((data / "yolo_v2" / "split.json").read_text(encoding="utf-8")),
        "epochs_trained": sum(1 for _ in results.open(encoding="utf-8")) - 1,
        "old_yolov8n": measure(data / "runs" / OLD_RUN / "weights" / "best.pt", data, device),
        "new_yolov8s": measure(data / "runs" / RUN / "weights" / "best.pt", data, device),
    }
    report["new_is_better"] = better(report["new_yolov8s"], report["old_yolov8n"])
    (ROOT / "reports" / "yolo_v2.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return report


def figures(out: Path = ROOT / "docs" / "img") -> list[Path]:
    """Two small charts from reports/yolo_v2.json. Charts, not photos: VehiDE pictures carry personal data."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    report = json.loads((ROOT / "reports" / "yolo_v2.json").read_text(encoding="utf-8"))
    old, new = report["old_yolov8n"], report["new_yolov8s"]
    classes = {"vo_kinh": "broken glass", "mat_bo_phan": "missing part", "be_den": "broken lamp", "thung": "hole",
               "rach": "tear", "tray_son": "scratch", "mop_lom": "dent"}
    charts = {
        "yolo_v2_overall.jpg": (["mAP50", "mAP50-95", "precision", "recall"],
                                lambda r: [r["map50"], r["map50_95"], r["precision"], r["recall"]]),
        "yolo_v2_per_class.jpg": (list(classes.values()), lambda r: [r["per_class"][c]["ap50"] for c in classes]),
    }
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name, (labels, values) in charts.items():
        figure, axis = plt.subplots(figsize=(7, 3.6), dpi=110)
        x = range(len(labels))
        for offset, result, label, colour in ((-0.2, old, "YOLOv8n (first)", "#a7b4c2"),
                                              (0.2, new, "YOLOv8s (second)", "#1f4e79")):
            bars = axis.bar([i + offset for i in x], values(result), 0.38, label=label, color=colour)
            axis.bar_label(bars, fmt="%.2f", fontsize=7)
        axis.set_xticks(list(x), labels, fontsize=8)
        axis.set_ylim(0, 1)
        what = "AP50 by damage class" if "class" in name else "All classes"
        axis.set_title(f"{what}, {report['split']['images']['test']} VehiDE test photos", fontsize=10)
        axis.legend(frameon=False, fontsize=8)
        axis.spines[["top", "right"]].set_visible(False)
        figure.tight_layout()
        figure.savefig(out / name)
        plt.close(figure)
        written.append(out / name)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("step", choices=["prepare", "train", "evaluate", "figures"])
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "vehide")
    parser.add_argument("--hours", type=float, default=3.0)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--model", default="yolov8s.pt", help="yolov8n.pt if the GPU runs out of memory")
    parser.add_argument("--device", default="0")
    args = parser.parse_args(argv)
    data = args.data.resolve()
    if args.step == "prepare":
        print(json.dumps(prepare(data), indent=1))
    elif args.step == "train":
        train(data, args.hours, args.batch, args.model)
    elif args.step == "evaluate":
        print(json.dumps(evaluate(data, args.device), indent=1))
    else:
        print("\n".join(str(path) for path in figures()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
