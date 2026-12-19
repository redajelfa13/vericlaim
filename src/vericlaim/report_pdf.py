"""Markdown report sections -> PDF (used by scripts/build_report.py).

Only the markdown subset used in `docs/report/` is supported: headings, paragraphs, bullet and numbered lists,
tables, block quotes, code blocks, `inline code`, **bold**, *italic*, links, and mermaid flowcharts. A mermaid block is
drawn as an image with matplotlib (the source text is never printed). reportlab and matplotlib are imported lazily.
"""
from __future__ import annotations

import html
import io
import json
import re
import textwrap
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# ----------------------------------------------------------------------------- markdown blocks


@dataclass
class Block:
    kind: str  # heading, para, bullets, numbers, table, quote, code, mermaid
    text: str = ""
    level: int = 0
    items: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)


def _split_row(line: str) -> list[str]:
    line = line.strip().strip("|")
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line)]


def parse_markdown(text: str) -> list[Block]:
    """Split markdown into blocks (see the module docstring for the supported subset)."""
    lines, blocks, i = text.splitlines(), [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            lang, body = line[3:].strip(), []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i])
                i += 1
            i += 1
            blocks.append(Block("mermaid" if lang == "mermaid" else "code", "\n".join(body)))
        elif re.match(r"#{1,6}\s", line):
            level = len(line) - len(line.lstrip("#"))
            blocks.append(Block("heading", line[level:].strip(), level))
            i += 1
        elif line.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]):
            rows = [_split_row(line)]
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(_split_row(lines[i]))
                i += 1
            blocks.append(Block("table", rows=rows))
        elif line.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i].lstrip("> ").rstrip())
                i += 1
            blocks.append(Block("quote", " ".join(q for q in quote if q)))
        elif re.match(r"\s*[-*]\s+", line) or re.match(r"\s*\d+\.\s+", line):
            numbered = bool(re.match(r"\s*\d+\.\s+", line))
            pattern = r"\s*\d+\.\s+" if numbered else r"\s*[-*]\s+"
            items: list[str] = []
            while i < len(lines) and lines[i].strip():
                if re.match(pattern, lines[i]):
                    items.append(re.sub(pattern, "", lines[i], count=1).strip())
                elif lines[i].startswith((" ", "\t")) and items:
                    items[-1] += " " + lines[i].strip()
                else:
                    break
                i += 1
            blocks.append(Block("numbers" if numbered else "bullets", items=items))
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,6}\s|```|>|\s*[-*]\s+|\s*\d+\.\s+|\s*\|)", lines[i]):
                para.append(lines[i].strip())
                i += 1
            if not para:  # a line that matched a block start but not its full pattern: keep it as text
                para = [lines[i].strip()]
                i += 1
            blocks.append(Block("para", " ".join(para)))
    return blocks


def inline(text: str) -> str:
    """Inline markdown to reportlab paragraph markup."""
    text = html.escape(text, quote=False).replace("&lt;br/&gt;", "<br/>").replace("&lt;br&gt;", "<br/>")
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append(f'<font face="Mono" size="8.5" color="#7a1f1f">{part[1:-1]}</font>')
            continue
        part = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", part)
        part = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", part)
        part = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", part)  # a link keeps its text (files are not reachable in a PDF)
        out.append(part)
    return "".join(out)


# ----------------------------------------------------------------------------- mermaid -> image

_NODE = re.compile(r'([A-Za-z_][\w]*)\s*(\[\("(.*?)"\)\]|\{"(.*?)"\}|\["(.*?)"\]|\[([^\]"]*)\])?')


@dataclass
class Flow:
    labels: dict[str, str] = field(default_factory=dict)
    shapes: dict[str, str] = field(default_factory=dict)
    edges: list[tuple[str, str, str]] = field(default_factory=list)
    groups: dict[str, list[str]] = field(default_factory=dict)
    group_labels: dict[str, str] = field(default_factory=dict)


def parse_flowchart(source: str) -> Flow:
    """Parse the flowchart subset used in the docs: nodes, `-->` edges with optional labels, subgraphs."""
    flow = Flow()
    stack: list[str] = []

    def node(match: "re.Match[str]") -> str:
        name = match.group(1)
        text = next((g for g in match.groups()[2:] if g is not None), None)
        if text is not None:
            flow.labels[name] = text.replace("<br/>", "\n").replace("<br>", "\n")
            flow.shapes[name] = "decision" if match.group(4) is not None else "store" if match.group(3) is not None else "box"
        flow.labels.setdefault(name, name)
        if stack:
            flow.groups[stack[-1]].append(name)
        return name

    for raw in source.splitlines():
        line = raw.strip()
        if not line or line.startswith(("flowchart", "graph", "%%")):
            continue
        sub = re.match(r'subgraph\s+(\w+)(?:\["(.*?)"\])?', line)
        if sub:
            stack.append(sub.group(1))
            flow.groups[sub.group(1)] = []
            flow.group_labels[sub.group(1)] = (sub.group(2) or sub.group(1)).replace("<br/>", " ")
            continue
        if line == "end":
            stack.pop() if stack else None
            continue
        pieces = re.split(r"\s*-->\s*(?:\|\"?(.*?)\"?\|)?\s*", line)
        # pieces alternates: node text, edge label, node text, ...
        names, labels = [], []
        for index, piece in enumerate(pieces):
            if index % 2 == 0:
                match = _NODE.fullmatch(piece.strip())
                if match:
                    names.append(node(match))
            else:
                labels.append(piece or "")
        for k in range(len(names) - 1):
            flow.edges.append((names[k], names[k + 1], labels[k] if k < len(labels) else ""))
    return flow


def _layers(flow: Flow) -> dict[str, int]:
    """Longest-path layer of every node (cycles are broken by ignoring edges that go back)."""
    layer = {n: 0 for n in flow.labels}
    for _ in range(len(layer)):
        changed = False
        for a, b, _label in flow.edges:
            if layer[b] < layer[a] + 1 and layer[a] + 1 < len(layer):
                layer[b], changed = layer[a] + 1, True
        if not changed:
            break
    return layer


def render_flowchart(source: str, width_in: float = 6.9) -> bytes:
    """Draw a mermaid flowchart (top to bottom) as a PNG with matplotlib and return its bytes."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    flow = parse_flowchart(source)
    layer = _layers(flow)
    rows: dict[int, list[str]] = {}
    for name in flow.labels:
        rows.setdefault(layer[name], []).append(name)
    xs: dict[str, float] = {}
    for depth in sorted(rows):
        for index, name in enumerate(rows[depth]):
            xs[name] = index - (len(rows[depth]) - 1) / 2
    for _ in range(4):  # barycenter ordering: pull a node toward the nodes that point at it
        for depth in sorted(rows)[1:]:
            parents = {n: [xs[a] for a, b, _l in flow.edges if b == n and layer[a] < depth] for n in rows[depth]}
            order = sorted(rows[depth], key=lambda n: (sum(parents[n]) / len(parents[n])) if parents[n] else xs[n])
            for index, name in enumerate(order):
                xs[name] = index - (len(order) - 1) / 2
            rows[depth] = order
    wrap = {n: "\n".join(textwrap.fill(part, 21) for part in flow.labels[n].split("\n")) for n in flow.labels}
    columns = max(len(r) for r in rows.values())
    depth_count = max(rows) + 1
    fig_w, fig_h = width_in, max(2.0, 0.92 * depth_count)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=200)
    ax.set_xlim(-columns / 2 - 0.1, columns / 2 + 0.1)
    ax.set_ylim(-depth_count + 0.3, 0.7)
    ax.axis("off")
    box_w = 0.96
    pos = {n: (xs[n], -layer[n]) for n in flow.labels}
    colours = {"box": "#e8eef7", "decision": "#efe2f7", "store": "#e3f2e1"}
    for name, members in flow.groups.items():
        inside = [pos[m] for m in members if m in pos]
        if inside:
            x0, x1 = min(p[0] for p in inside) - box_w / 2 - 0.05, max(p[0] for p in inside) + box_w / 2 + 0.05
            y0, y1 = min(p[1] for p in inside) - 0.5, max(p[1] for p in inside) + 0.5
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, linestyle="--", edgecolor="#888888", linewidth=0.7))
            ax.text(x0 + 0.03, y1 + 0.02, flow.group_labels[name], fontsize=5.5, color="#555555", va="bottom")
    for a, b, label in flow.edges:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        ax.add_patch(FancyArrowPatch((x1, y1 - 0.4), (x2, y2 + 0.4), arrowstyle="-|>", mutation_scale=6,
                                     linewidth=0.6, color="#555555", shrinkA=0, shrinkB=0))
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, label, fontsize=5.5, color="#333333", ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none"))
    for name, (x, y) in pos.items():
        ax.add_patch(FancyBboxPatch((x - box_w / 2, y - 0.4), box_w, 0.8, boxstyle="round,pad=0.01,rounding_size=0.06",
                                    fc=colours[flow.shapes.get(name, "box")], ec="#44546a", linewidth=0.7))
        ax.text(x, y, wrap[name], ha="center", va="center", fontsize=6.6, color="#1b1b1b")
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    return buffer.getvalue()


# ----------------------------------------------------------------------------- assembling the report

SECTIONS = [  # (number, title, markdown file or None)
    (1, "Team", "01-team.md"),
    (2, "Project description", "02-project-description.md"),
    (3, "Architecture and workflow", "03-architecture-and-workflow.md"),
    (4, "Datasets and sources", "04-datasets-and-sources.md"),
    (5, "Models, algorithms and technologies", "05-models-algorithms-technologies.md"),
    (6, "Modifications to the starter project", "06-modifications-to-the-starter-project.md"),
    (7, "Test cases and protocol", "07-test-cases-and-protocol.md"),
    (8, "Results and metrics", "08-results-and-metrics.md"),
    (9, "Examples: correct, errors, false positives", "09-examples.md"),
    (10, "Fraud-detection performance", "10-fraud-detection-performance.md"),
    (11, "Decision accuracy and human-review rate", "11-decision-accuracy-and-human-review-rate.md"),
    (12, "Processing time, cost and limitations", "12-processing-time-cost-and-limitations.md"),
    (13, "Challenges and future improvements", "13-challenges-and-future-improvements.md"),
]
APPENDIX_A = "appendix-a-business-impact.md"
PLACEHOLDER = "TODO: this section is not written yet. {hint}"
HINTS = {
    4: "Describe the synthetic pack, the generated multimodal set (`data/dev-audio`, the held-out `data/eval/`) and say that VehiDE is used only for the optional photo experiment (D60).",
    7: "Dev set versus the frozen held-out set, the protocol of `docs/decisions.md`, the perturbation and attack tests.",
    8: "Held-out metrics from `reports/metrics.json` (not produced yet).",
    9: "Correct predictions, errors and false positives (including CLM-SYN-004) with file ids.",
    10: "Fraud precision, recall, F1 and confusion matrix on the held-out set (not measured yet).",
    11: "Decision accuracy, routing precision, human-review rate, invalid-citation rate (not measured yet).",
    12: "Latency mean and p95, cost per claim (local CPU, no API), and the Known limits of `docs/decisions.md`.",
}


def _first_heading_stripped(blocks: list[Block]) -> list[Block]:
    """The section file starts with its own `# N. Title` heading; the PDF writes the numbered title itself."""
    return blocks[1:] if blocks and blocks[0].kind == "heading" and blocks[0].level == 1 else blocks


def measured_tables(reports_dir: Path) -> dict[int, list[Block]]:
    """Blocks built from measured report files (only what exists): the audio WER table in section 8."""
    out: dict[int, list[Block]] = {}
    wer = reports_dir / "audio_wer.json"
    if wer.is_file():
        data = json.loads(wer.read_text(encoding="utf-8"))
        rows = [["Claim", "WER", "Day and month", "Year", "Amount", "Sides"]]
        for r in data["rows"]:
            ok = r["facts_correct"]
            rows.append([r["claim_id"], f"{r['wer']:.3f}"] + ["ok" if ok[k] else "wrong" for k in ("day_month", "year", "amount", "sides")])
        out.setdefault(8, []).extend([
            Block("heading", "Speech recognition on the audio dev set", 2),
            Block("para", f"Engine {data['engine']}; {data['set']}; mean word error rate {data['mean_wer']}. "
                          "Development numbers, not a held-out result (source: `reports/audio_wer.json`)."),
            Block("table", rows=rows)])
    # metrics.json is not dumped here: sections 8, 10, 11 and 12 quote its numbers per group (dev vs held-out).
    return out


def assemble(report_dir: Path, reports_dir: Path) -> tuple[list[tuple[int, str, list[Block]]], list[str]]:
    """The sections in order with their blocks, and the list of TODO sections (placeholders)."""
    measured = measured_tables(reports_dir)
    sections, todos = [], []
    for number, title, filename in SECTIONS:
        blocks: list[Block] = []
        path = report_dir / filename if filename else None
        if path is not None and path.is_file():
            blocks = _first_heading_stripped(parse_markdown(path.read_text(encoding="utf-8")))
        else:
            blocks = [Block("para", PLACEHOLDER.format(hint=HINTS.get(number, "")).strip())]
            todos.append(f"{number} {title}")
        sections.append((number, title, blocks + measured.get(number, [])))
    return sections, todos


def _keep_headings_with_next_lines(story: list[Any], width: float, tall: float, list_start: float) -> list[Any]:
    """Keep a heading with the first rows of a tall table, or the first lines of a list, never alone.

    reportlab's `keepWithNext` moves a heading and the complete table to the next page, which leaves a nearly empty
    page before a long table, and it lets a heading stand alone before a list. Short tables keep the default behaviour.
    """
    from reportlab.platypus import CondPageBreak, ListFlowable, Table

    out: list[Any] = []
    headings: list[Any] = []
    for item in story:
        if item.getKeepWithNext():
            headings.append(item)
            continue
        first = 0.0  # height that must fit under the headings
        if headings and isinstance(item, ListFlowable):
            first = list_start
        elif headings and isinstance(item, Table) and item.wrap(width, 10 ** 6)[1] > tall:
            first = sum(item._rowHeights[:3])  # the header row and two rows
        if first:
            out.append(CondPageBreak(first + sum(h.wrap(width, 10 ** 6)[1] + h.getSpaceBefore() + h.getSpaceAfter() for h in headings)))
            for heading in headings:
                heading.keepWithNext = 0
        out += [*headings, item]
        headings = []
    return out + headings


def build_pdf(report_dir: Path, reports_dir: Path, out: Path) -> list[str]:
    """Write the PDF; return the list of TODO sections."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (Image, ListFlowable, ListItem, PageBreak, Paragraph,
                                    Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle)
    import matplotlib

    fonts = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    for name, file in (("Body", "DejaVuSans.ttf"), ("Body-Bold", "DejaVuSans-Bold.ttf"), ("Body-Italic", "DejaVuSans-Oblique.ttf"),
                       ("Body-BoldItalic", "DejaVuSans-BoldOblique.ttf"), ("Mono", "DejaVuSansMono.ttf")):
        pdfmetrics.registerFont(TTFont(name, str(fonts / file)))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body-Italic", boldItalic="Body-BoldItalic")

    base = ParagraphStyle("base", fontName="Body", fontSize=9, leading=12.5, spaceAfter=5, textColor=colors.HexColor("#1b1b1b"))
    styles = {
        "h1": ParagraphStyle("h1", parent=base, fontName="Body-Bold", fontSize=17, leading=21, spaceBefore=4, spaceAfter=8, keepWithNext=1,
                             textColor=colors.HexColor("#1f3a5f")),
        "h2": ParagraphStyle("h2", parent=base, fontName="Body-Bold", fontSize=12, leading=15, spaceBefore=8, spaceAfter=4, keepWithNext=1,
                             textColor=colors.HexColor("#1f3a5f")),
        "h3": ParagraphStyle("h3", parent=base, fontName="Body-Bold", fontSize=10, leading=13, spaceBefore=6, spaceAfter=3, keepWithNext=1),
        "cell": ParagraphStyle("cell", parent=base, fontSize=7.4, leading=9.4, spaceAfter=0),
        "head": ParagraphStyle("head", parent=base, fontName="Body-Bold", fontSize=7.4, leading=9.4, spaceAfter=0,
                               textColor=colors.white),
        "quote": ParagraphStyle("quote", parent=base, leftIndent=10, textColor=colors.HexColor("#444444")),
        "todo": ParagraphStyle("todo", parent=base, backColor=colors.HexColor("#fff3cd"), borderColor=colors.HexColor("#d4a017"),
                               borderWidth=0.6, borderPadding=5, textColor=colors.HexColor("#6b4e00")),
        "code": ParagraphStyle("code", parent=base, fontName="Mono", fontSize=7.2, leading=9, backColor=colors.HexColor("#f4f4f4")),
    }
    width = A4[0] - 4 * cm

    def table(rows: list[list[str]]):
        columns = max(len(r) for r in rows)
        rows = [r + [""] * (columns - len(r)) for r in rows]
        weight = [max(4, min(60, max(len(re.sub(r"[`*]", "", r[c])) for r in rows))) ** 0.8 for c in range(columns)]
        widths = [width * w / sum(weight) for w in weight]
        data = [[Paragraph(inline(cell), styles["head" if r == 0 else "cell"]) for cell in row] for r, row in enumerate(rows)]
        flowable = Table(data, colWidths=widths, repeatRows=1)
        flowable.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f6fa")]),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#b8c2cf")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
        return flowable

    def flowables(block: Block) -> list[Any]:
        if block.kind == "heading":
            level = min(max(block.level, 2), 3)  # the section title is level 1; file headings start at 2
            return [Paragraph(inline(block.text), styles[f"h{level}"])]
        if block.kind == "para":
            style = styles["todo"] if block.text.startswith("TODO") else base
            return [Paragraph(inline(block.text), style)]
        if block.kind in ("bullets", "numbers"):
            items = [ListItem(Paragraph(inline(t), base), leftIndent=14) for t in block.items]
            return [ListFlowable(items, bulletType="bullet" if block.kind == "bullets" else "1", start=None if block.kind == "bullets" else 1,
                                 bulletFontSize=7, leftIndent=14), Spacer(1, 3)]
        if block.kind == "table":
            return [table(block.rows), Spacer(1, 6)]
        if block.kind == "quote":
            text = inline(block.text)
            return [Paragraph(text, styles["todo"] if "TODO" in block.text else styles["quote"])]
        if block.kind == "code":
            return [Preformatted(block.text, styles["code"]), Spacer(1, 4)]
        if block.kind == "mermaid":
            png = render_flowchart(block.text)
            from PIL import Image as PILImage
            w, h = PILImage.open(io.BytesIO(png)).size
            scale = min(width / w, 19 * cm / h)
            return [Image(io.BytesIO(png), width=w * scale, height=h * scale), Spacer(1, 6)]
        return []

    sections, todos = assemble(report_dir, reports_dir)
    story: list[Any] = [
        Spacer(1, 5 * cm), Paragraph("VeriClaim", ParagraphStyle("t", parent=styles["h1"], fontSize=30, leading=36)),
        Paragraph("Traceable triage of auto insurance claims", styles["h2"]),
        Paragraph("Team Copy Paste FC · AXA HackShield Graduate Hackathon 2026 · Data &amp; AI challenge", base), Spacer(1, 1 * cm),
        Paragraph("<b>Prototype, not a real insurance decision.</b> All claim data is synthetic.", base),
        Paragraph("<b>Final report</b>. Latest results: v2, 125 new synthetic claims (section 8). First version: held-out baseline v1 (149bd21).", base),
        Paragraph("Built from <font face='Mono'>docs/report/</font>. Numbers come from <font face='Mono'>results/</font>, "
                  "<font face='Mono'>reports/</font> and <font face='Mono'>docs/decisions.md</font>; they are development numbers "
                  "unless a section says otherwise.", base),
    ]
    if todos:
        story += [Spacer(1, 0.6 * cm), Paragraph("<b>TODO sections (placeholders):</b> " + ", ".join(todos), styles["todo"])]
    story.append(PageBreak())
    for number, title, blocks in sections:
        story.append(Paragraph(f"{number}. {html.escape(title)}", styles["h1"]))
        for block in blocks:
            story += flowables(block)
        story.append(Spacer(1, 10))
    appendix = report_dir / APPENDIX_A   # after the 13 sections, never among them
    if appendix.is_file():
        story.append(Paragraph("Appendix A. Business impact", styles["h1"]))
        for block in _first_heading_stripped(parse_markdown(appendix.read_text(encoding="utf-8"))):
            story += flowables(block)

    story = _keep_headings_with_next_lines(story, width, tall=8 * cm, list_start=2 * cm)

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Body", 7)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(2 * cm, 1.1 * cm, "VeriClaim · Copy Paste FC · Prototype, not a real insurance decision")
        canvas.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"{doc.page}")
        canvas.restoreState()

    out.parent.mkdir(parents=True, exist_ok=True)
    SimpleDocTemplate(str(out), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                      title="VeriClaim report", author="Copy Paste FC").build(story, onFirstPage=footer, onLaterPages=footer)
    return todos
