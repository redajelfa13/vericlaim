"""The validation set data/val_v2/ is frozen, reproducible, and built without the rules."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAL = ROOT / "data" / "val_v2"
SCRIPT = ROOT / "scripts" / "generate_val_v2.py"


def _generator():
    spec = importlib.util.spec_from_file_location("generate_val_v2", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_generator_never_touches_the_rules():
    source = SCRIPT.read_text(encoding="utf-8")
    assert "import vericlaim" not in source and "from vericlaim" not in source


def test_the_generator_is_deterministic_and_labels_follow_the_scenario(tmp_path):
    module = _generator()
    assert module.generate(tmp_path / "a") == module.generate(tmp_path / "b") == 125
    assert module.manifest_lines(tmp_path / "a") == module.manifest_lines(tmp_path / "b")
    for label in json.loads((tmp_path / "a" / "labels.json").read_text(encoding="utf-8")):
        assert (label["fraud_risk"] == "high") == (label["scenario"] in module.FRAUD)
        assert (label["route"] == "human_review") == (label["scenario"] in module.MISSING)


def test_the_committed_set_matches_its_manifest():
    listed = (VAL / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines()
    assert listed == _generator().manifest_lines(VAL)
