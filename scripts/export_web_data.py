"""Export the data of the static web demo (`web/`) into `web/data/`.

The page shows only what the pipeline and the evaluation already wrote; nothing is recomputed in JavaScript.
- claims: `results/<id>.json` copied unchanged when it exists (else the same pipeline output), plus what the
  Streamlit portal also shows: the counterfactual, the evidence graph with the raw source lines, the letter draft;
- `reports/metrics.json` and `reports/robustness.json` copied unchanged, and the figures they come with;
- the OCR numbers (`ocr_metrics.json`, D57) the scale test (`scale.json`) and the real-photo detector (`vehide_metrics.json`, D60), copied unchanged;
- the ring numbers, dev (`ring_metrics.json`) and second set (`ring_metrics_independent.json`), copied unchanged;
- the sides each source puts the damage on (`zones`: declared, photo, voice, estimate, with the evidence ids), and the
  photos and voice statement copied into `web/data/media/` (`media`), for the claim file's car diagram, with the voice
  `note` that says whether the text comes from the transcript file (default) or from Whisper;
- the ring of linked past claims of a claim (`network`: claims and the identifier TYPES they share, never a value);
- the demo claim of `data/demo-ring/` (the fraud-ring story, D44) next to the dataset claims;
- the "Known limits" of docs/decisions.md.
Everything goes into `web/data/vericlaim.json` and `web/data/data.js` (the same object, so the page also works when
`index.html` is opened from disk, where browsers block reading JSON files).
File references keep only repository-relative names: no absolute path leaves this script.

Usage (from the repository root):  python scripts/export_web_data.py
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vericlaim.second_opinion import summary as opinion_summary  # noqa: E402
from vericlaim.cases import known_limits, load_cases, photo_files, source_roots, voice_statement  # noqa: E402
from vericlaim.evidence_graph import build_graph  # noqa: E402
from vericlaim.audit_log import GENESIS, make_entry, verify_entries  # noqa: E402
from vericlaim.review_store import DEFAULT_DB, DB_ENV, review_metrics  # noqa: E402
from vericlaim.letter import draft_letter, draft_letter_fr  # noqa: E402
from vericlaim.models import Decision, EvidenceStore  # noqa: E402
from vericlaim.network import ring_graph  # noqa: E402
from vericlaim.pipeline import DISCLAIMER  # noqa: E402
from vericlaim.zones import sides_in  # noqa: E402

RESULTS, REPORTS, OUT = ROOT / "results", ROOT / "reports", ROOT / "web" / "data"
DEMO_RING = ROOT / "data" / "demo-ring"


def _read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def eval_v2_summary(reports: Path = REPORTS) -> Optional[dict[str, Any]]:
    """The headline numbers of the v2 evaluation (rules engine against a local LLM), copied from its two reports."""
    paths = [reports / "eval_v2.json", reports / "eval_v2_llm.json"]
    if not all(p.is_file() for p in paths):
        return None
    rules_report, llm_report = (_read(p) for p in paths)
    (model, llm), = llm_report["systems"].items()
    pick = lambda s: {"decision": s["decision"]["accuracy"], "route": s["route"]["accuracy"], "fraud_recall": s["fraud"]["0.5"]["recall"]}  # noqa: E731
    return {"n": rules_report["n_claims"], "model": model.removeprefix("llm:"), "majority": rules_report["majority_class_accuracy"],
            "rules": pick(rules_report["systems"]["rules"]), "llm": pick(llm)}


def network_entry(entry: dict[str, Any]) -> Optional[dict[str, Any]]:
    """The ring of a claim for the page: `{nodes, edges}` with claim ids and identifier types only, or None."""
    ring = next((e for e in entry["evidence_store"]["evidences"] if e["evidence_id"] == "ev-network-ring"), None)
    if ring is None:
        return None
    graph = ring_graph(ring["attributes"])
    focus = ring["attributes"]["claim_ids"][0]
    return {"nodes": [{"id": n, "focus": n == focus} for n in graph.nodes],
            "edges": [{"a": a, "b": b, "types": d["types"]} for a, b, d in graph.edges(data=True)]}


def household_entry(entry: dict[str, Any]) -> Optional[dict[str, Any]]:
    """The household note of a claim (past claims sharing only an address and a phone): context, never scored."""
    note = next((e for e in entry["evidence_store"]["evidences"] if e["evidence_id"] == "ev-network-household"), None)
    if note is None:
        return None
    return {"claim_ids": note["attributes"]["claim_ids"], "types": note["attributes"]["types"], "text": note["claim"]}


def _sides(text: Any) -> list[str]:
    return sorted(sides_in(text))


def zones_entry(entry: dict[str, Any]) -> dict[str, Any]:
    """Where each source puts the damage: sides and the evidence id they come from (all `None` when absent)."""
    evidences = {e["evidence_id"]: e for e in entry["evidence_store"]["evidences"]}

    def one(evidence_id: str, key: str, as_text: bool) -> Optional[dict[str, Any]]:
        ev = evidences.get(evidence_id)
        if ev is None:
            return None
        value = ev["attributes"].get(key)
        sides = _sides(value) if as_text else sorted(value or [])
        return {"evidence": evidence_id, "sides": sides} if sides else None

    photos = [{"evidence": e["evidence_id"], "sides": sorted(e["attributes"].get("sides", [])),
               "damaged": e["attributes"].get("damaged") is True}
              for e in evidences.values() if e["evidence_id"].startswith("ev-photo-")]
    return {"declared": one("ev-form-description", "description", True),
            "estimate": one("ev-pdf-estimate-zone", "zone", True),
            "photos": photos, "voice": one("ev-audio-side", "sides", False)}


VOICE_NOTE = ("Voice note: read from its transcript file by default. Whisper speech-to-text is optional "
              "(tested on 2 synthetic French clips, WER 0.29).")
VOICE_NOTE_WHISPER = ("Voice note: transcribed from the audio by Whisper (optional; tested on 2 synthetic French clips, "
                      "WER 0.29).")


def voice_note(engine: str) -> str:
    """The honest one-line label shown next to the audio player: where the voice evidence really comes from."""
    return VOICE_NOTE_WHISPER if engine == "whisper" else VOICE_NOTE


def media_entry(entry: dict[str, Any], roots: list[Path], out: Path) -> dict[str, Any]:
    """Copy the photos and the voice file of a claim into `out/media/<claim_id>/`; names only, no absolute path."""
    claim_id = entry["claim_id"]
    folder = Path(out) / "media" / claim_id
    photos, voice = [], None
    for evidence_id, path, caption in photo_files(entry, roots):
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, folder / path.name)
        photos.append({"evidence": evidence_id, "file": f"media/{claim_id}/{path.name}", "caption": caption})
    said = voice_statement(entry, roots)
    if said:
        audio = None
        if said["path"] is not None and said["path"].suffix.lower() == ".wav":
            folder.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(said["path"], folder / said["path"].name)
            audio = f"media/{claim_id}/{said['path'].name}"
        voice = {"transcript": said["transcript"], "engine": said["engine"], "file": audio, "note": voice_note(said["engine"])}
    return {"photos": photos, "voice": voice}


def tidy_photo_sources(entry: dict[str, Any]) -> None:
    """A photo evidence shows the file name, what was measured and a thumbnail, never the raw SVG markup."""
    thumbs = {p["evidence"]: p["file"] for p in entry["media"]["photos"]}
    for chain in entry["graph"]["chains"]:
        source = chain["source"]
        if source.get("found") and str(source.get("file", "")).lower().endswith(".svg"):
            red = "<title" not in str(source.get("text", ""))
            source["text"] = "red shape: the damaged area" if red else "title of the drawing"
            source["context"] = []
            source["thumbnail"] = thumbs.get(chain["citation"])


def claim_entry(case: dict[str, Any], roots: Optional[list[Path]] = None, out: Path = OUT) -> dict[str, Any]:
    """One claim for the page: the saved result (or the fresh one) plus graph, counterfactual and letter."""
    saved = RESULTS / f"{case['claim_id']}.json"
    fresh = {k: v for k, v in case.items() if k != "counterfactual"}
    entry = _read(saved) if saved.is_file() else fresh
    if entry["decision"] != fresh["decision"]:  # a stale saved result: show the current pipeline output instead
        print(f"warning: {saved.name} differs from the current pipeline output; exporting the current one")
        entry = fresh
    entry["result_file"] = f"results/{saved.name}" if entry is not fresh else None
    entry["counterfactual"] = case["counterfactual"]
    # saved results older than the second opinion lack it: take the fresh one (it never changes the decision)
    entry["second_opinion"] = fresh.get("second_opinion", {})
    entry["second_opinion_text"] = opinion_summary(entry["second_opinion"])
    entry["graph"] = build_graph(entry, roots or source_roots())
    entry["network"] = network_entry(entry)
    entry["household"] = household_entry(entry)
    entry["zones"] = zones_entry(entry)
    entry["media"] = media_entry(entry, roots or source_roots(), out)
    tidy_photo_sources(entry)
    entry["letter"] = draft_letter(Decision.model_validate(entry["decision"]),
                                   EvidenceStore.model_validate(entry["evidence_store"]))
    entry["letter_fr"] = draft_letter_fr(Decision.model_validate(entry["decision"]),
                                         EvidenceStore.model_validate(entry["evidence_store"]))
    return entry


def audit_chain(claims: list[dict]) -> dict[str, Any]:
    """Chain the exported decisions in order (D50) and attach each claim's entry; the demo shows what `verify` checks."""
    entries, prev = [], GENESIS
    for claim in claims:
        entry = make_entry(len(entries) + 1, prev, Decision.model_validate(claim["decision"]))
        claim["audit"] = {k: entry[k] for k in ("seq", "hash", "prev_hash", "decision_digest")}
        entries.append(entry)
        prev = entry["hash"]
    ok, why = verify_entries(entries)
    return {"entries": len(entries), "head": prev, "verified": ok, "why": why,
            "command": "python -m vericlaim.audit_log verify local/audit-log.jsonl"}


def export(out: Path = OUT) -> dict[str, Any]:
    """Write `vericlaim.json`, `data.js` and the figures into `out`; return the exported object."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    cases = load_cases()
    demo_cases = load_cases(DEMO_RING, sample_dir=DEMO_RING / "no-sample-claim")  # D44: the fraud-ring story
    figures = []
    for fig in sorted(REPORTS.glob("fig_*.png")):
        (out / "figures").mkdir(exist_ok=True)
        shutil.copyfile(fig, out / "figures" / fig.name)
        figures.append(f"figures/{fig.name}")
    data = {
        "disclaimer": DISCLAIMER,
        "claims": [claim_entry(case, out=out) for case in cases.values()]
                  + [claim_entry(case, source_roots(DEMO_RING), out) for case in demo_cases.values()],
        "metrics": _read(REPORTS / "metrics.json") if (REPORTS / "metrics.json").is_file() else None,
        "robustness": _read(REPORTS / "robustness.json") if (REPORTS / "robustness.json").is_file() else None,
        "ring_metrics": _read(REPORTS / "ring_metrics.json") if (REPORTS / "ring_metrics.json").is_file() else None,
        "ring_metrics_independent": _read(REPORTS / "ring_metrics_independent.json") if (REPORTS / "ring_metrics_independent.json").is_file() else None,
        "ocr_metrics": _read(REPORTS / "ocr_metrics.json") if (REPORTS / "ocr_metrics.json").is_file() else None,  # D57, copied unchanged
        "scale": _read(REPORTS / "scale.json") if (REPORTS / "scale.json").is_file() else None,  # throughput of 1,000 claims, copied unchanged
        "vehide_metrics": _read(REPORTS / "vehide_metrics.json") if (REPORTS / "vehide_metrics.json").is_file() else None,  # D60, copied unchanged
        "yolo_v2": _read(REPORTS / "yolo_v2.json") if (REPORTS / "yolo_v2.json").is_file() else None,  # D62, copied unchanged
        "eval_v2": eval_v2_summary(),
        "figures": figures,
        "known_limits": known_limits(),
    }
    data["audit"] = audit_chain(data["claims"])
    data["review_metrics"] = review_metrics(Path(os.environ.get(DB_ENV, DEFAULT_DB)))  # the reviews saved on this machine
    text = json.dumps(data, ensure_ascii=False, indent=1)
    (out / "vericlaim.json").write_text(text + "\n", encoding="utf-8")
    (out / "data.js").write_text(f"window.VERICLAIM_DATA = {text};\n", encoding="utf-8")
    return data


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Export the data of the static web demo.")
    parser.add_argument("--out", type=Path, default=OUT, help="output folder (default web/data/)")
    data = export(parser.parse_args().out)
    print(f"web/data: {len(data['claims'])} claims, {len(data['figures'])} figures, "
          f"metrics groups {data['metrics']['groups_run'] if data['metrics'] else 'none'}, "
          f"robustness {'yes' if data['robustness'] else 'no'}")


if __name__ == "__main__":
    main()
