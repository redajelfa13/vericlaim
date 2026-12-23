"""data/ocr_v1: the synthetic OCR set is well formed, split in two halves, and its images stay out of git."""
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SET = ROOT / "data" / "ocr_v1"


def test_at_least_50_invoices_with_all_four_fields_and_two_halves():
    cases = json.loads((SET / "labels.json").read_text(encoding="utf-8"))
    assert len(cases) >= 50 and len({c["id"] for c in cases}) == len(cases)
    assert sum(c["split"] == "heldout" for c in cases) == sum(c["split"] == "dev" for c in cases)
    for c in cases:
        assert c["total_eur"] > 0 and dt.date.fromisoformat(c["date"]) and c["plate"] and c["shop"]
        assert "(exemple)" in c["shop"] or c["template"] == "ar_fr"   # invented names only
    assert {c["template"] for c in cases} == {"fr", "fr_noncolon", "ar_fr", "en"}
    hashed = {line.split("  ")[1] for line in (SET / "IMAGES.sha256").read_text(encoding="utf-8").splitlines()}
    assert hashed == {f"{c['id']}.jpg" for c in cases}
    assert not list(SET.glob("*.jpg")) and not list(SET.glob("*.pdf"))
