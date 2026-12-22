"""data/parsing_v1/: the hand-written parsing examples stay frozen and well formed."""
import hashlib
import json
from pathlib import Path

SET = Path(__file__).resolve().parents[1] / "data" / "parsing_v1"


def test_files_match_their_manifest():
    for line in (SET / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ")
        assert hashlib.sha256((SET / name).read_bytes()).hexdigest() == digest, name


def test_at_least_40_examples_with_unique_ids_and_known_fields():
    cases = json.loads((SET / "cases.json").read_text(encoding="utf-8"))
    assert len(cases) >= 40 and len({c["id"] for c in cases}) == len(cases)
    assert {c["field"] for c in cases} == {"amount", "date", "polarity"}
    for c in cases:
        if c["field"] == "amount" and c["expected"] is not None:
            assert c["expected"]["amount"] > 0 and c["expected"]["currency"] in ("EUR", "MAD", None)
        if c["field"] == "polarity":
            assert c["topic"] in ("injuries", "damage") and c["expected"] in (True, False, None)
