"""Build the second ring test set `data/eval-rings/` (written and labelled by the team, Reda Jelfa and Marwa Hanini,
2026-12-10; same people as the rules, so not fully independent). The `set` text written into the frozen
`ring_labels.json` predates this correction and is left unchanged.

42 synthetic past claims in the format of `scripts/evaluate_rings.py` (`claims.json`: claim id, date, identifiers as
pseudonyms only) and their ground truth (`ring_labels.json`). Every identifier value is an obviously fake token
(`CLM-IR-001/plate`, `ringA/bank_account`, ...; phones are all-zero numbers such as `000 000 001`, since a phone
keeps only its digits) replaced by its pseudonym with `vericlaim.pseudonym.pseudonymize`:
no raw value and no real-looking personal data is written. The labels say what a group really is, decided before any
run; they are not derived from the ring rule. See `data/eval-rings/README.md` for the groups.

The set is frozen (`data/eval-rings/FROZEN.sha256`, `tests/test_eval_rings.py`); rerunning this script must give the
same bytes. Usage (from the repository root):  python scripts/generate_ring_eval.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vericlaim.pseudonym import ALL_TYPES, pseudonymize  # noqa: E402

OUT = ROOT / "data" / "eval-rings"

# claim number -> identifier type -> fake token shared on purpose; every other type gets a token unique to the claim
SHARED: dict[int, dict[str, str]] = {}
OMITTED: dict[int, tuple[str, ...]] = {}
GROUPS: dict[str, tuple[str, list[int]]] = {}  # group name -> (label kind, claim numbers)
DATES: dict[int, str] = {}


def _group(name: str, kind: str, numbers: list[int], shared: dict[str, str], dates: list[str]) -> None:
    GROUPS[name] = (kind, numbers)
    for n, date in zip(numbers, dates):
        SHARED.setdefault(n, {}).update(shared)
        DATES[n] = date


# Ring A: staged collisions, 5 claims, one payout account and one recurring witness in all of them
_group("ring_A_staged_collisions", "rings", [1, 2, 3, 4, 5], {"bank_account": "ringA/bank_account", "witness": "ringA/witness"},
       ["2026-03-02", "2026-03-09", "2026-03-20", "2026-04-01", "2026-04-10"])
# Ring B: one car crashed under three identities, one contact phone
_group("ring_B_one_car_three_claimants", "rings", [6, 7, 8], {"plate": "ringB/plate", "phone": "000 999 001"},
       ["2026-05-04", "2026-05-18", "2026-06-02"])
# Ring C: a star around an organiser (claim 9); the spokes share at most the hub's phone between them
_group("ring_C_star_around_organiser", "rings", [9, 10, 11, 12], {}, ["2026-07-01", "2026-07-08", "2026-07-15", "2026-07-22"])
SHARED[9].update({"bank_account": "ringC/bank_account", "phone": "000 999 002", "plate": "ringC/plate",
                  "address": "ringC/address", "witness": "ringC/witness"})
SHARED[10].update({"bank_account": "ringC/bank_account", "phone": "000 999 002"})
SHARED[11].update({"plate": "ringC/plate", "address": "ringC/address"})
SHARED[12].update({"witness": "ringC/witness", "phone": "000 999 002"})

_group("family_household", "decoys", [13, 14, 15], {"address": "family/address", "phone": "000 999 003"},
       ["2025-02-11", "2025-09-30", "2026-08-14"])
_group("couple_joint_account", "decoys", [16, 17], {"address": "couple/address", "bank_account": "couple/bank_account"},
       ["2025-04-03", "2026-01-19"])
_group("busy_garage", "decoys", [18, 19, 20, 21, 22, 23], {"garage": "busy/garage"},
       ["2025-01-07", "2025-03-15", "2025-06-21", "2025-10-02", "2026-02-27", "2026-06-11"])
_group("tow_truck_witness", "decoys", [24, 25, 26], {"witness": "tow/witness"}, ["2025-05-05", "2025-11-23", "2026-04-17"])
_group("recycled_phone_pair_1", "decoys", [27, 28], {"phone": "000 999 004"}, ["2025-03-01", "2026-03-28"])
_group("recycled_phone_pair_2", "decoys", [29, 30], {"phone": "000 999 005"}, ["2025-07-12", "2026-05-30"])
_group("rental_car", "decoys", [31, 32, 33], {"plate": "rental/plate", "garage": "rental/garage"},
       ["2025-06-06", "2025-12-12", "2026-07-07"])
_group("family_with_one_car", "hard_decoys", [34, 35, 36], {"address": "onecar/address", "plate": "onecar/plate"},
       ["2025-01-25", "2025-11-08", "2026-09-03"])
_group("rental_fleet_company_phone", "hard_decoys", [37, 38, 39], {"plate": "fleet/plate", "phone": "000 999 006"},
       ["2025-08-19", "2026-02-06", "2026-08-21"])
for n, date in zip([40, 41, 42], ["2025-09-09", "2026-01-31", "2026-10-05"]):  # background: nothing shared
    DATES[n] = date
OMITTED[41] = ("witness", "bank_account")


def claim_id(n: int) -> str:
    return f"CLM-IR-{n:03d}"


def build() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The claims (pseudonyms only) and the labels of the set."""
    claims = []
    for n in range(1, 43):
        shared = SHARED.get(n, {})
        own = {kind: f"000 000 {n:03d}" if kind == "phone" else f"{claim_id(n)}/{kind}" for kind in ALL_TYPES}
        identifiers = {kind: pseudonymize(kind, shared.get(kind, own[kind]))
                       for kind in ALL_TYPES if kind not in OMITTED.get(n, ())}
        claims.append({"claim_id": claim_id(n), "date": DATES[n], "identifiers": identifiers})
    labels: dict[str, Any] = {"set": "independent ring test set, written and labelled by Marwa on 2026-12-10",
                              "rings": {}, "decoys": {}, "hard_decoys": {}}
    for name, (kind, numbers) in GROUPS.items():
        labels[kind][name] = [claim_id(n) for n in numbers]
    return claims, labels


def write(out: Path = OUT) -> None:
    claims, labels = build()
    out.mkdir(parents=True, exist_ok=True)
    for name, data in (("claims.json", claims), ("ring_labels.json", labels)):
        (out / name).write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    write()
    print(f"{OUT.relative_to(ROOT).as_posix()}: 42 claims, 3 rings, written")
