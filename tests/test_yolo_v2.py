"""Splits of the second detector (scripts/yolo_v2.py): disjoint, seeded, no duplicate file. No training here."""
import importlib.util
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def _module():
    spec = importlib.util.spec_from_file_location("yolo_v2", ROOT / "scripts" / "yolo_v2.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _fake_vehide(data: Path) -> None:
    region = {"class": "rach", "all_x": [1, 5], "all_y": [2, 6]}
    for annotations, folder, names, first in (("0Train_via_annos.json", "image/image", 20, 0),
                                              ("0Val_via_annos.json", "validation/validation", 4, 100)):
        target = data / "full" / folder
        target.mkdir(parents=True)
        for i in range(names):
            Image.new("RGB", (10, 10), (first + i, 0, 0)).save(target / f"{first + i}.png")
        entries = {f"{first + i}.png": {"regions": [region]} for i in range(names)}
        (data / "full" / annotations).write_text(json.dumps(entries), encoding="utf-8")
    copy = data / "full" / "image" / "image" / "0.png"  # same bytes as a test image
    copy.write_bytes((data / "full" / "validation" / "validation" / "100.png").read_bytes())


def test_no_image_is_in_two_splits_and_the_split_is_seeded(tmp_path):
    module = _module()
    _fake_vehide(tmp_path)
    splits = module.split(tmp_path)
    hashes = {part: {item[4] for item in items} for part, items in splits.items()}
    assert not (hashes["train"] & hashes["val"] or hashes["train"] & hashes["test"] or hashes["val"] & hashes["test"])
    assert {p: len(i) for p, i in splits.items()} == {"train": 18, "val": 1, "test": 4}
    assert [i[0] for i in module.split(tmp_path)["val"]] == [i[0] for i in splits["val"]]


def test_labels_are_normalised_boxes():
    line = _module().label_line({"class": "rach", "all_x": [-4, 50], "all_y": [0, 25]}, ["rach"], 100, 100)
    assert line == "0 0.250000 0.125000 0.500000 0.250000"


def test_the_new_detector_must_win_on_both_figures():
    module = _module()
    old = {"map50": 0.3, "map50_95": 0.2}
    assert module.better({"map50": 0.4, "map50_95": 0.25}, old)
    assert not module.better({"map50": 0.4, "map50_95": 0.2}, old)
