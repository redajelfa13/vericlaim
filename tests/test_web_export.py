"""Tests for the static web demo: scripts/export_web_data.py and the files web/index.html loads."""
import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


def _export_module():
    spec = importlib.util.spec_from_file_location("export_web_data", ROOT / "scripts" / "export_web_data.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def exported(tmp_path_factory):
    out = tmp_path_factory.mktemp("web") / "data"
    data = _export_module().export(out)
    return out, data


def test_export_runs_and_writes_every_claim(exported):
    out, data = exported
    assert (out / "data.js").is_file() and (out / "vericlaim.json").is_file()
    js = (out / "data.js").read_text(encoding="utf-8")
    assert js.startswith("window.VERICLAIM_DATA = ") and json.loads(js.split(" = ", 1)[1].rstrip().rstrip(";")) == data
    ids = [c["claim_id"] for c in data["claims"]]
    results = sorted(p.stem for p in (ROOT / "results").glob("CLM-*.json"))
    assert set(results) <= set(ids)  # every saved result is in the export
    for case in data["claims"]:
        assert case["disclaimer"] and case["decision"]["citations"]
        assert case["graph"]["chains"] and "letter" in case and "counterfactual" in case


def test_every_claim_carries_the_second_opinion_shown_beside_the_decision(exported):
    from vericlaim.second_opinion import summary
    _, data = exported
    ring = next(c for c in data["claims"] if c["claim_id"] == "CLM-DEMO-RING")
    assert "ring graph: linked to CLM-HIS-0048" in ring["second_opinion_text"]
    for case in data["claims"]:
        assert case["second_opinion_text"] == summary(case["second_opinion"]) and "fraud model" in case["second_opinion_text"]


def test_results_screen_data_is_copied_unchanged(exported):
    _, data = exported
    for name in ("metrics", "robustness", "ring_metrics", "ring_metrics_independent", "ocr_metrics", "scale", "vehide_metrics", "yolo_v2"):
        original = json.loads((ROOT / "reports" / f"{name}.json").read_text(encoding="utf-8"))
        assert data[name] == original  # shown as measured, nothing recomputed
    llm = json.loads((ROOT / "reports" / "eval_v2_llm.json").read_text(encoding="utf-8"))["systems"]["llm:qwen2.5:7b-instruct"]
    assert data["eval_v2"]["llm"]["route"] == llm["route"]["accuracy"] and data["eval_v2"]["n"] == 125
    assert data["known_limits"]


def test_every_file_the_page_loads_exists(exported):
    out, data = exported
    html = (WEB / "legacy.html").read_text(encoding="utf-8")
    refs = re.findall(r'(?:src|href)="([^"#:]+)"', html)
    assert "data/data.js" in refs
    for ref in refs:
        if ref.startswith("data/"):
            assert (out / ref[len("data/"):]).is_file(), ref
        else:
            assert (WEB / ref).is_file(), ref
    css = (WEB / "styles.css").read_text(encoding="utf-8")
    for font in re.findall(r'url\("([^"]+)"\)', css):
        assert (WEB / font).is_file(), font
    for fig in data["figures"]:
        assert (out / fig).is_file(), fig
    assert (WEB / "fonts" / "public-sans" / "OFL.txt").is_file() and (WEB / "fonts" / "courier-prime" / "OFL.txt").is_file()


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def test_no_personal_data_or_absolute_path_in_the_export(exported):
    """Checked on the decoded strings (data.js holds the same object, checked equal above) and on file names."""
    out, _ = exported
    personal = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}|(?<![A-Za-z])[A-Za-z]:[\\/]|/home/|/Users/|hanini|jelfa|lenovo",
                          re.IGNORECASE)
    data = json.loads((out / "vericlaim.json").read_text(encoding="utf-8"))
    hits = [s[:80] for s in _strings(data) if personal.search(s)]
    assert not hits, hits[:3]
    assert not [p.name for p in out.rglob("*") if personal.search(p.name)]


def test_disclaimer_is_on_every_screen():
    js = (WEB / "app.js").read_text(encoding="utf-8")
    html = (WEB / "legacy.html").read_text(encoding="utf-8")
    assert "Prototype, not a real insurance decision" in html  # one band, outside the screens, always visible
    assert "innerHTML" not in js  # claim text is inserted as text, never as HTML


def test_demo_ring_claim_is_exported_with_its_ring_and_no_identifier(exported):
    _, data = exported
    claim = next(c for c in data["claims"] if c["claim_id"] == "CLM-DEMO-RING")
    assert (claim["decision"]["decision"], claim["decision"]["route"]) == ("undetermined", "fraud_review")
    net = claim["network"]
    assert len(net["nodes"]) == 4 and len(net["edges"]) == 6 and [n["id"] for n in net["nodes"] if n["focus"]] == ["CLM-DEMO-RING"]
    assert all(e["types"] == ["bank_account", "phone"] for e in net["edges"])
    assert not re.search(r"pid:[0-9a-f]{16}", json.dumps(data))
    assert all(c["network"] is None for c in data["claims"] if c["claim_id"].startswith("CLM-SYN-"))


def test_page_draws_the_ring_from_the_exported_network_only():
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert "function ringGraph" in js and "c.network" in js and "not proof" in js


def test_household_note_is_exported_only_when_the_claim_has_one():
    module = _export_module()
    note = {"evidence_id": "ev-network-household", "claim": "Context only, no fraud score: 3 past claims share an address and a phone.",
            "attributes": {"claim_ids": ["A", "B", "C"], "types": ["address", "phone"]}}
    assert module.household_entry({"evidence_store": {"evidences": [note]}}) == {
        "claim_ids": ["A", "B", "C"], "types": ["address", "phone"], "text": note["claim"]}
    assert module.household_entry({"evidence_store": {"evidences": []}}) is None
    js = (WEB / "app.js").read_text(encoding="utf-8")
    assert "c.household" in js and "no fraud score" in js


def test_demo_claim_zones_name_the_sides_each_source_gives(exported):
    _, data = exported
    zones = next(c for c in data["claims"] if c["claim_id"] == "CLM-DEMO-RING")["zones"]
    assert zones["declared"] == {"evidence": "ev-form-description", "sides": ["right", "side"]}
    assert zones["photos"][0]["evidence"] == "ev-photo-left-side" and "left" in zones["photos"][0]["sides"] and zones["photos"][0]["damaged"]
    assert zones["voice"]["evidence"] == "ev-audio-side" and "left" in zones["voice"]["sides"]


def test_photos_and_voice_are_copied_next_to_the_data(exported):
    out, data = exported
    demo = next(c for c in data["claims"] if c["claim_id"] == "CLM-DEMO-RING")
    assert demo["media"]["photos"] and demo["media"]["voice"]["file"].endswith(".wav")
    for ref in [p["file"] for p in demo["media"]["photos"]] + [demo["media"]["voice"]["file"]]:
        assert (out / ref).is_file() and not ref.startswith(("/", "..")) and ".." not in ref
    assert demo["media"]["voice"]["transcript"].startswith("On 19 November")


def test_source_lines_come_with_their_context(exported):
    _, data = exported
    claim = next(c for c in data["claims"] if c["claim_id"] == "CLM-SYN-003")
    found = [ch["source"] for ch in claim["graph"]["chains"] if ch["source"]["found"]]
    assert found
    for source in found:
        lines = [c["line_no"] for c in source["context"]]
        assert source["line_no"] in lines and lines == sorted(lines) and len(lines) <= 7


def test_every_citation_of_the_demo_claim_has_a_known_source(exported):
    """No "line not located" where we know the source: clauses, transcript, the history database, photo thumbnail."""
    _, data = exported
    demo = next(c for c in data["claims"] if c["claim_id"] == "CLM-DEMO-RING")
    by_id = {ch["citation"]: ch["source"] for ch in demo["graph"]["chains"]}
    assert all(s["found"] for s in by_id.values()), [k for k, s in by_id.items() if not s["found"]]
    assert by_id["C-04"]["text"].startswith("## Clause C-04")
    assert "19 November" in by_id["ev-audio-date"]["text"] and by_id["ev-network-ring"]["file"] == "insurer history database"


def test_photo_source_shows_a_label_and_a_thumbnail_never_raw_svg(exported):
    out, data = exported
    demo = next(c for c in data["claims"] if c["claim_id"] == "CLM-DEMO-RING")
    photo = next(ch["source"] for ch in demo["graph"]["chains"] if ch["citation"] == "ev-photo-left-side")
    assert photo["file"] == "damage-left-side.svg" and photo["text"] == "red shape: the damaged area"
    assert "<" not in photo["text"] and photo["context"] == [] and (out / photo["thumbnail"]).is_file()


def test_letters_in_the_export_are_customer_safe(exported):
    _, data = exported
    for claim in data["claims"]:
        letter = claim["letter"].replace(claim["claim_id"], "CLAIM")  # the claim's own id is allowed
        assert not re.search(r"CLM-HIS|\bring\b|network|ev-", letter, re.IGNORECASE), claim["claim_id"]
