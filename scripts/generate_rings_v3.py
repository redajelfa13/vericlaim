"""Build the ring set `data/rings_v3/` (tune and test splits) for comparing ring detectors. Synthetic, from a seed.

Each split is a past-claims file in the format of `data/history/claims.json` (claim id, date, identifiers as
pseudonyms only) and `truth.json`, the groups that were planted. Values are fake tokens (`tune/C017/plate`,
`test/clique0/bank_account`, ...; phones become 000... numbers) replaced by their pseudonym, so no raw or real-looking value is written.

Planted rings (positive), shapes the "every pair shares 2 types" rule handles badly or well:
  clique  3 to 5 claims, all sharing a bank account and a phone
  star    a hub linked to each spoke by 2 types with a strong one, spokes not linked to each other
  witness 4 claims with the same witness and the same garage, nothing else shared
Decoys (negative): a household (address and phone), a family car (plate and address), a rental fleet (company phone
and address), a busy garage (10 claims, garage only), pairs sharing a single strong identifier.

Written by the same author as the detector, so it is not an independent test: see docs/plans/fraud-graph.md. The
files are hashed in `MANIFEST.sha256`; rerunning gives the same bytes.

    python scripts/generate_rings_v3.py
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vericlaim.pseudonym import pseudonymize  # noqa: E402

OUT = ROOT / "data" / "rings_v3"
SPLITS = {"tune": 31, "test": 47}
BACKGROUND = 160
TYPES = ("phone", "plate", "witness", "bank_account", "address", "garage")


def _fake(kind: str, token: str) -> str:
    """A phone keeps only its digits once normalised, so its token becomes an obviously fake 000... number."""
    return "000" + str(int(hashlib.sha256(token.encode()).hexdigest()[:10], 16)).zfill(13) if kind == "phone" else token


def build(split: str, seed: int) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Claims (sorted by id) and the truth of one split."""
    rnd = random.Random(seed)
    claims: list[dict[str, str]] = []

    def new_claim() -> dict[str, str]:
        n = len(claims) + 1
        ids = {t: f"{split}/C{n:03d}/{t}" for t in TYPES}
        if rnd.random() < 0.25:
            del ids["witness"]
        claims.append(ids)
        return ids

    def index(ids: dict[str, str]) -> str:
        return f"RV3-{split.upper()}-{claims.index(ids) + 1:03d}"

    for _ in range(BACKGROUND):
        new_claim()
    truth: dict[str, Any] = {"rings": {}, "decoys": {}}

    def group(kind: str, name: str, members: list[dict[str, str]]) -> None:
        truth["rings" if kind == "ring" else "decoys"][name] = sorted(index(m) for m in members)

    for r in range(2):   # cliques
        members = [new_claim() for _ in range(rnd.randint(3, 5))]
        for m in members:
            m["bank_account"], m["phone"] = f"{split}/clique{r}/bank_account", f"{split}/clique{r}/phone"
        group("ring", f"clique-{r}", members)
    for r in range(2):   # stars: spoke i shares a different pair of the hub's identifiers
        hub, spokes = new_claim(), [new_claim() for _ in range(rnd.randint(3, 4))]
        hub["witness"] = f"{split}/star{r}/hub-witness"
        pairs = [("bank_account", "phone"), ("witness", "plate"), ("bank_account", "address"), ("witness", "phone")]
        for spoke, kinds in zip(spokes, pairs):
            for k in kinds:
                spoke[k] = hub[k]
        group("ring", f"star-{r}", [hub, *spokes])
    for r in range(2):   # same witness at the same garage
        members = [new_claim() for _ in range(4)]
        for m in members:
            m["witness"], m["garage"] = f"{split}/witness{r}/witness", f"{split}/witness{r}/garage"
        group("ring", f"witness-{r}", members)

    for r in range(2):
        members = [new_claim() for _ in range(3)]
        for m in members:
            m["address"], m["phone"] = f"{split}/house{r}/address", f"{split}/house{r}/phone"
        group("decoy", f"household-{r}", members)
    for r in range(2):
        members = [new_claim() for _ in range(3)]
        for m in members:
            m["plate"], m["address"] = f"{split}/family{r}/plate", f"{split}/family{r}/address"
        group("decoy", f"family-car-{r}", members)
    fleet = [new_claim() for _ in range(5)]
    for m in fleet:
        m["phone"], m["address"] = f"{split}/fleet/phone", f"{split}/fleet/address"
    group("decoy", "rental-fleet", fleet)
    busy = rnd.sample(claims[:BACKGROUND], 10)
    for m in busy:
        m["garage"] = f"{split}/busy/garage"
    group("decoy", "busy-garage", busy)
    for r in range(6):
        a, b = new_claim(), new_claim()
        kind = ("bank_account", "plate", "witness")[r % 3]
        a[kind] = b[kind] = f"{split}/pair{r}/{kind}"
        group("decoy", f"single-{kind}-{r}", [a, b])

    start = date(2025, 1, 1)
    rows = [{"claim_id": f"RV3-{split.upper()}-{i + 1:03d}", "date": (start + timedelta(days=rnd.randint(0, 700))).isoformat(),
             "identifiers": {k: pseudonymize(k, _fake(k, v)) for k, v in sorted(ids.items())}} for i, ids in enumerate(claims)]
    return rows, truth


def write(out: Path = OUT) -> None:
    for split, seed in SPLITS.items():
        folder = out / split
        folder.mkdir(parents=True, exist_ok=True)
        claims, truth = build(split, seed)
        for name, data in (("claims.json", claims), ("truth.json", truth)):
            (folder / name).write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8", newline="\n")
        lines = [f"{hashlib.sha256((folder / n).read_bytes()).hexdigest()}  {n}" for n in ("claims.json", "truth.json")]
        (folder / "MANIFEST.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print(f"{folder.relative_to(ROOT).as_posix()}: {len(claims)} claims, {len(truth['rings'])} rings, "
              f"{len(truth['decoys'])} decoy groups")


if __name__ == "__main__":
    write()
