"""The second ring test set `data/eval-rings/` is valid and frozen.

`data/eval-rings/FROZEN.sha256` lists the SHA-256 of every file of the set (sha256sum format, paths relative to
`data/eval-rings/`). Any change, addition or removal of a file breaks `test_ring_set_matches_frozen_hashes`.
Check by hand on Linux:  cd data/eval-rings && sha256sum -c FROZEN.sha256
"""
import hashlib
import importlib.util
import json
from pathlib import Path

from vericlaim.network import load_history

ROOT = Path(__file__).resolve().parents[1]
RINGS = ROOT / "data" / "eval-rings"
FROZEN = RINGS / "FROZEN.sha256"


def _files() -> list[str]:
    return sorted(p.relative_to(RINGS).as_posix() for p in RINGS.rglob("*") if p.is_file() and p != FROZEN)


def test_ring_set_matches_frozen_hashes():
    frozen = {}
    for line in FROZEN.read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        frozen[name.lstrip("*")] = digest
    assert sorted(frozen) == _files(), "a file was added to or removed from the frozen ring set"
    for name, digest in frozen.items():
        assert hashlib.sha256((RINGS / name).read_bytes()).hexdigest() == digest, f"{name} changed after freezing"


def test_ring_set_is_valid_and_labels_cover_known_claims():
    history = load_history(RINGS)  # raises if a value is not a pseudonym
    ids = [h.claim_id for h in history]
    assert len(ids) == 42 and len(set(ids)) == 42
    labels = json.loads((RINGS / "ring_labels.json").read_text(encoding="utf-8"))
    assert len(labels["rings"]) == 3
    groups = [m for kind in ("rings", "decoys", "hard_decoys") for m in labels[kind].values()]
    members = [i for group in groups for i in group]
    assert len(members) == len(set(members)), "a claim is in two groups"
    assert set(members) <= set(ids)
    assert all(len(ring) >= 3 for ring in labels["rings"].values())


def test_generator_reproduces_the_frozen_set(tmp_path):
    spec = importlib.util.spec_from_file_location("generate_ring_eval", ROOT / "scripts" / "generate_ring_eval.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.write(tmp_path)
    for name in ("claims.json", "ring_labels.json"):
        assert (tmp_path / name).read_bytes() == (RINGS / name).read_bytes()
