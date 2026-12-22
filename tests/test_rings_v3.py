"""data/rings_v3/: the synthetic ring set for comparing ring detectors stays frozen and well formed."""
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

from vericlaim.network import load_history

ROOT = Path(__file__).resolve().parents[1]
SET = ROOT / "data" / "rings_v3"


def _generator():
    spec = importlib.util.spec_from_file_location("generate_rings_v3", ROOT / "scripts" / "generate_rings_v3.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("split", ["tune", "test"])
def test_files_match_their_manifest(split):
    folder = SET / split
    for line in (folder / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ")
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name


@pytest.mark.parametrize("split", ["tune", "test"])
def test_the_generator_rebuilds_the_same_split(split):
    gen = _generator()
    claims, truth = gen.build(split, gen.SPLITS[split])
    assert claims == json.loads((SET / split / "claims.json").read_text(encoding="utf-8"))
    assert truth == json.loads((SET / split / "truth.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("split", ["tune", "test"])
def test_truth_names_real_claims_and_rings_do_not_overlap(split):
    history = load_history(SET / split)   # also checks every value is a pseudonym
    ids = {h.claim_id for h in history}
    truth = json.loads((SET / split / "truth.json").read_text(encoding="utf-8"))
    rings = [set(m) for m in truth["rings"].values()]
    assert len(rings) == 6 and all(len(r) >= 3 for r in rings)
    assert sum(len(r) for r in rings) == len(set().union(*rings))
    for members in [*truth["rings"].values(), *truth["decoys"].values()]:
        assert set(members) <= ids
