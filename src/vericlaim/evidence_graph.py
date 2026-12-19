"""Evidence graph (D19): decision -> rule -> evidence -> source line, for the claim page of the portal.

`build_graph` works from the result JSON only (decision, rule, EvidenceStore), so the graph is complete even
without any raw file. `source_line` then looks up the exact line of the raw file an evidence came from; this is
display only: the arbiter never calls it and never reads raw files. Lookups never raise and never leave the
given root folders.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Optional, Sequence

CONTEXT_LINES = 3  # lines shown before and after a located source line (display only)
NOT_FOUND = {"found": False, "file": None, "line_no": None, "text": None}
_KIND_COLOURS = {"form": "#dbeafe", "pdf": "#fef3c7", "contract": "#dcfce7", "image": "#fae8ff", "audio": "#ffe4e6"}


def _not_found(ref: Optional[str]) -> dict[str, Any]:
    return {**NOT_FOUND, "ref": ref}


def _locate(name: str, roots: Sequence[Path]) -> Optional[Path]:
    """The file `name` inside one of the roots (also in a `contracts/` subfolder); never outside them."""
    for root in roots:
        base = Path(root).resolve()
        for candidate in (base / name, base / "contracts" / name):
            try:
                resolved = candidate.resolve()
            except (OSError, ValueError):
                continue
            if resolved.is_file() and resolved.is_relative_to(base):
                return resolved
    return None


locate_file = _locate  # public name, used by the portal to show the photos


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def _found(path: Path, index: int, lines: list[str], ref: str) -> dict[str, Any]:
    context = [{"line_no": i + 1, "text": lines[i].rstrip()[:200]}
               for i in range(max(0, index - CONTEXT_LINES), min(len(lines), index + CONTEXT_LINES + 1))]
    return {"found": True, "ref": ref, "file": path.name, "line_no": index + 1, "text": lines[index].strip(),
            "context": context}


def _json_key_line(lines: list[str], owner_key: str, owner_id: str, key: str) -> Optional[int]:
    """Index of the line holding `key` inside the JSON object whose `owner_key` is `owner_id`."""
    owner = re.compile(rf'"{re.escape(owner_key)}"\s*:\s*"{re.escape(owner_id)}"')
    start = next((i for i, line in enumerate(lines) if owner.search(line)), None)
    if start is None:
        return None
    wanted = re.compile(rf'"{re.escape(key)}"\s*:')
    return next((i for i in range(start, len(lines)) if wanted.search(lines[i])), None)


_FILL_HEX = re.compile(r'fill="#([0-9a-fA-F]{6})"')


def _has_red_fill(line: str) -> bool:
    """True when a line of an SVG has a red fill (same colour test as the photo extractor)."""
    for digits in _FILL_HEX.findall(line):
        r, g, b = (int(digits[i:i + 2], 16) for i in (0, 2, 4))
        if r >= 150 and g <= 120 and b <= 120:
            return True
    return False


HISTORY_DB = "history-db"


def source_line(ref: Optional[str], roots: Sequence[Path]) -> dict[str, Any]:
    """Find the raw line an evidence `source_ref` points to: `{found, ref, file, line_no, text}`."""
    try:
        if not ref or "#" not in ref:
            return _not_found(ref)
        name, anchor = ref.split("#", 1)
        if not name or not anchor:
            return _not_found(ref)
        if name == HISTORY_DB:  # the ring check reads the insurer's past claims, not a file of this claim
            return {"found": True, "ref": ref, "file": "insurer history database", "line_no": None, "context": [],
                    "text": "past claims of the insurer; identifiers are pseudonymised and never shown"}
        if Path(name).suffix.lower() == ".wav":  # a voice statement: its transcript, next to the audio file
            audio = _locate(name, roots)
            transcript = audio.with_suffix(".txt") if audio else None
            if audio is None or transcript is None or not transcript.is_file():
                return _not_found(ref)
            lines = _lines(transcript)
            index = next((i for i, line in enumerate(lines) if line.strip()), None)
            if index is None:
                return _not_found(ref)
            found = _found(transcript, index, lines, ref)
            return {**found, "file": f"{audio.name} (transcript)"}
        if "/" not in name and "\\" not in name and Path(name).suffix == "":
            name, anchor = "claims.json", f"/{name}{anchor}"  # validation refs: "<claim_id>#/attachments"
        path = _locate(name, roots)
        if path is None:
            return _not_found(ref)
        lines = _lines(path)
        if path.suffix == ".json":
            owner_id, *keys = [p for p in anchor.split("/") if p]
            if not keys:
                return _not_found(ref)
            owner_key = "policy_id" if owner_id.startswith("POL") else "claim_id"
            index = _json_key_line(lines, owner_key, owner_id, keys[-1].split("..")[0])
        elif path.suffix == ".md":
            index = next((i for i, line in enumerate(lines) if line.startswith("#") and anchor in line), None)
        elif path.suffix == ".txt":
            label = re.compile(rf"^\s*{re.escape(anchor)}\s*:", re.IGNORECASE)
            index = next((i for i, line in enumerate(lines) if label.match(line)), None)
        elif path.suffix == ".svg":  # photo evidences (D41): `#damage` = the red shape, `#title` = the title line
            index = next((i for i, line in enumerate(lines) if (_has_red_fill(line) if anchor == "damage" else "<title" in line)),
                         None)
        else:  # e.g. a PDF: the file is known, the line is not
            index = None
        return _found(path, index, lines, ref) if index is not None else _not_found(ref)
    except (OSError, ValueError):
        return _not_found(ref)


def _evidence_for(store: dict[str, Any], citation: str) -> Optional[dict[str, Any]]:
    """The evidence a citation points to (a `C-0X` id is resolved through its clause evidence, D11)."""
    for ev in store.get("evidences", []):
        if ev["evidence_id"] == citation:
            return ev
        if citation.startswith("C-") and ev.get("attributes", {}).get("clause_id") == citation \
                and ev["source_type"] == "contract":
            return ev
    return None


def build_graph(result: dict[str, Any], roots: Sequence[Path]) -> dict[str, Any]:
    """Nodes, edges and one `chain` per citation for a result JSON (see PipelineResult.to_json_dict)."""
    decision, rule = result["decision"], result["rule"]
    decision_label = f"{decision['decision']} / {decision['route']}"
    rule_label = f"Rule {rule['id']}: {rule['name']}"
    nodes = [{"id": "decision", "kind": "decision", "label": decision_label, "detail": decision["explanation"]},
             {"id": "rule", "kind": "rule", "label": rule_label, "detail": rule["name"]}]
    edges = [{"from": "decision", "to": "rule"}]
    chains = []
    for citation in decision["citations"]:
        ev = _evidence_for(result["evidence_store"], citation) or {
            "evidence_id": citation, "source_type": "form", "claim": "(not in the store)", "confidence": 0.0,
            "source_ref": None, "attributes": {}}
        source = source_line(ev.get("source_ref"), roots)
        kind = "clause" if citation.startswith("C-") else "evidence"
        nodes.append({"id": citation, "kind": kind, "label": citation, "detail": ev["claim"],
                      "source_type": ev["source_type"], "confidence": ev["confidence"]})
        nodes.append({"id": f"src:{citation}", "kind": "source", "source": source,
                      "label": f"{source['file']} line {source['line_no']}" if source["found"]
                      else (ev.get("source_ref") or "no source"), "detail": source["text"] or ""})
        edges += [{"from": "rule", "to": citation}, {"from": citation, "to": f"src:{citation}"}]
        chains.append({"citation": citation, "decision": decision_label, "rule": rule_label, "evidence": ev,
                       "source": source})
    return {"nodes": nodes, "edges": edges, "chains": chains}


def _esc(text: Any) -> str:
    return str(text).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def to_dot(graph: dict[str, Any]) -> str:
    """Graphviz DOT text of the graph (rendered by `st.graphviz_chart`)."""
    shapes = {"decision": "box", "rule": "box", "evidence": "ellipse", "clause": "ellipse", "source": "note"}
    lines = ["digraph {", "  rankdir=LR;", '  label="";', '  node [fontname="Helvetica", fontsize=10, style=filled];']
    for node in graph["nodes"]:
        colour = {"decision": "#bfdbfe", "rule": "#e9d5ff", "source": "#f3f4f6", "clause": _KIND_COLOURS["contract"]}.get(
            node["kind"], _KIND_COLOURS.get(node.get("source_type", ""), "#ffffff"))
        style = ', style="filled,rounded"' if node["kind"] in ("rule", "decision") else ""
        lines.append(f'  "{_esc(node["id"])}" [label="{_esc(node["label"])}", shape={shapes[node["kind"]]}{style}, fillcolor="{colour}"];')
    lines += [f'  "{_esc(e["from"])}" -> "{_esc(e["to"])}";' for e in graph["edges"]]
    return "\n".join(lines + ["}"]) + "\n"
