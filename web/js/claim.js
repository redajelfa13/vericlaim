/* Claim file: the verdict is the hero; below it the traceability trail (decision, rule, evidence, source line) is the star. */
import { mountCar } from "./car.js";
import { DATA, h, ROUTE, DECISION, badge, plain, money, fixed, meter, ruleLine, FIX_LABEL, hasSide, pageTitle, sourcesOf, bullets, verdict } from "./ui.js";

/* The audio is fetched as a blob so its length shows whatever the static server (plain http.server has no byte ranges). */
const VOICE_NOTE = "Voice note: read from its transcript file by default. Whisper speech-to-text is optional (tested on 2 synthetic French clips, WER 0.29).";
function voiceNote(v) { return h("p", { class: "muted voice-note" }, (v && v.note) || VOICE_NOTE); }
function voice(file) {
  const audio = h("audio", { controls: true, preload: "metadata", "aria-label": "Voice statement" });
  fetch(`data/${file}`).then((r) => r.blob()).then((b) => { audio.src = URL.createObjectURL(b); }).catch(() => { audio.src = `data/${file}`; });
  return audio;
}

export async function renderClaim(root, c) {
  pageTitle([{ text: "Claims", href: "#/claims" }, { text: c.claim_id }]);
  const d = c.decision, sources = sourcesOf(c.zones), chains = c.graph.chains, byId = new Map(chains.map((x) => [x.citation, x]));
  let car = null, selected = null;
  const rows = new Map(), chips = new Set();
  const kindOf = (id) => (sources.find((x) => x.evidence === id) || {}).key;
  const path = h("ol", { class: "path", "aria-label": "Path from the decision to the source line" });
  const drawPath = (id) => {
    const x = byId.get(id || (chains.find((k) => !k.citation.startsWith("C-")) || chains[0]).citation), src = x.source;
    const nodes = [["Decision", `${DECISION[d.decision]}, ${ROUTE[d.route].toLowerCase()}`], ["Rule", `Rule ${c.rule.id}`], ["Evidence", x.citation], ["Source", src.found ? `${src.file}${src.line_no ? `, line ${src.line_no}` : ""}` : "not located"]];
    path.replaceChildren(...nodes.map(([k, v], i) => h("li", {}, h("span", { class: "k" }, k), h("span", { class: "v" + (i === 2 || i === 3 ? " mono" : "") }, v))));
  };
  const select = (id) => {
    selected = selected === id ? null : id;
    chips.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.id === selected)));
    rows.forEach((r, k) => { r.toggleAttribute("data-open", k === selected); r.querySelector(".trail-main").setAttribute("aria-expanded", String(k === selected)); });
    drawPath(selected); car && car.highlight(selected && sources.some((x) => x.evidence === selected) ? selected : null);
    if (selected && rows.get(selected)) rows.get(selected).scrollIntoView({ block: "nearest", behavior: "smooth" });
  };
  const chip = (id) => { const b = h("button", { class: "chip", type: "button", "data-id": id, "data-kind": kindOf(id) || "", "aria-pressed": "false", onclick: () => select(id) }, id); chips.add(b); return b; };

  /* header + hero */
  const head = h("header", { class: "claim-head" },
    h("div", {}, h("h1", {}, c.claim_id), h("p", { class: "muted" }, "Auto policy, collision damage")),
    h("div", { class: "head-status" }, badge(d.decision, DECISION[d.decision]), badge(d.route, ROUTE[d.route]), meter(d.fraud_score)));
  const facts = [["Confidence", `${Math.round(d.confidence * 100)}%`], ["Eligible amount", money(d.eligible_amount_eur)], ["Processing time", `${Math.round(c.timings_ms.total)} ms`], ["Needs a person", d.needs_human_review ? "Yes" : "No"]];
  const summary = h("section", { class: "panel summary" },
    h("p", { class: "rule-line" }, h("span", { class: "mono" }, ruleLine(c)), h("span", { class: "muted" }, plain(c.rule.name))),
    h("h2", { class: "verdict" }, verdict(c, sources)),
    h("p", { class: "disagree" }, sources.map((x) => h("span", { class: "src", "data-kind": x.key, "data-unstated": String(!hasSide(x.sides)) }, h("i"), `${x.title}: `, h("b", {}, x.short)))),
    h("ul", { class: "why" }, bullets(d).map((b) => h("li", {}, h("span", {}, b.text), h("span", { class: "ids" }, b.ids.map(chip))))),
    h("dl", { class: "facts" }, facts.map(([k, v]) => h("div", {}, h("dt", {}, k), h("dd", {}, v)))),
    c.second_opinion_text ? h("p", { class: "muted second-opinion" }, `Second opinion, not used in the decision: ${c.second_opinion_text}.`) : null);

  const stage = h("div", { class: "stage-canvas" });
  const tourBtn = h("button", { type: "button", class: "btn", onclick: () => car && car.tour((id) => chips.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.id === id)))) }, "Compare sources");
  const resetBtn = h("button", { type: "button", class: "btn ghost", onclick: () => { if (selected) select(selected); car && car.reset(); } }, "Reset view");
  const stagePanel = h("section", { class: "stage" }, stage, h("div", { class: "stage-bar" },
    h("p", { class: "muted" }, "Drag to turn the car, click a coloured zone for its evidence. Zones mark a side only: the evidence holds no exact spot."), h("div", { class: "stage-actions" }, tourBtn, resetBtn)));

  /* traceability */
  const trailRows = d.citations.map((id) => {
    const x = byId.get(id), src = x && x.source, ev = x && x.evidence, clause = id.startsWith("C-");
    const where = src && src.found ? `${src.file}${src.line_no ? `, line ${src.line_no}` : ""}` : "not located";
    const lines = src && src.found ? [...(src.context || []).filter((l) => l.line_no < src.line_no), { line_no: src.line_no, text: src.text, hit: true }, ...(src.context || []).filter((l) => l.line_no > src.line_no)] : [];
    const quote = h("div", { class: "quote" }, src && src.thumbnail ? h("img", { class: "thumb", src: `data/${src.thumbnail}`, alt: "Photo of the damage", width: 240, height: 180 }) : null,
      h("div", { class: "code" }, lines.length ? lines.map((l) => h("div", { class: l.hit ? "ln hit" : "ln" }, h("span", { class: "no" }, l.line_no ?? ""), h("span", {}, l.text))) : h("div", { class: "ln hit" }, h("span", { class: "no" }), h("span", {}, src && src.text ? src.text : "No source line."))),
      ev && ev.source_type === "audio" ? h("div", {}, voice(c.media.voice.file), voiceNote(c.media.voice)) : null);
    const row = h("li", { class: "trail-row", "data-kind": kindOf(id) || (clause ? "clause" : "other") },
      h("button", { type: "button", class: "trail-main", "aria-expanded": "false", onclick: () => select(id) },
        h("span", { class: "mono id" }, id), h("span", { class: "claim-text" }, plain(clause ? (src && src.text ? src.text.replace(/^## /, "") : id) : ev ? ev.claim : id)), h("span", { class: "mono where" }, where)),
      h("div", { class: "trail-detail" }, quote));
    rows.set(id, row); return row;
  });
  const trail = h("section", { class: "sec trace" }, h("h2", {}, "How we got here"), h("p", { class: "muted" }, "Every citation, from the decision down to the line it comes from. Click one to open it."), path,
    h("div", { class: "trail-head", "aria-hidden": "true" }, h("span", {}, "Citation"), h("span", {}, "What it says"), h("span", {}, "Source")), h("ol", { class: "trail-list" }, trailRows));
  drawPath(null);

  /* counterfactual */
  const cf = c.counterfactual, tried = cf.tried || [];
  const counter = h("section", { class: "sec" }, h("h2", {}, "What would change this?"), h("p", { class: "cf-sentence" }, plain(cf.sentence)),
    tried.length ? h("table", { class: "cf-table" }, h("caption", { class: "visually-hidden" }, "Effect of each single fix on the fraud score"),
      h("thead", {}, h("tr", {}, h("th", {}, "If this were fixed"), h("th", {}, "Fraud score"), h("th", {}, "Route"))),
      h("tbody", {}, tried.map((t) => h("tr", {}, h("td", {}, FIX_LABEL[t.evidence_id] || t.evidence_id), h("td", { class: "num" }, `${fixed(d.fraud_score)} to ${fixed(t.fraud_score_after)}`), h("td", {}, ROUTE[t.route_after]))),
        cf.all_fixes ? h("tr", { class: "all" }, h("td", {}, "All of them together"), h("td", { class: "num" }, `${fixed(d.fraud_score)} to ${fixed(cf.all_fixes.fraud_score_after)}`), h("td", {}, ROUTE[cf.all_fixes.route_after])) : null)) : null);

  /* material: photo, voice, letter, limits */
  const m = c.media, net = c.network;
  const material = h("section", { class: "sec" }, h("h2", {}, "Documents"),
    m.photos.length ? h("div", { class: "doc" }, h("img", { class: "thumb big", src: `data/${m.photos[0].file}`, alt: "Photo of the damage", width: 320, height: 240 }), h("p", { class: "muted" }, plain(m.photos[0].caption.replace(/^ev-[a-z-]+:\s*/, ""))), h("p", { class: "muted photo-note" }, "Synthetic drawing: damage measured from the shapes, side read from the drawing's caption. Real photos: optional experimental YOLO detector (mAP50 0.47 on test photos), off by default.")) : null,
    m.voice ? h("div", { class: "doc voice-doc" }, h("p", { class: "doc-title" }, "Voice statement"), voice(m.voice.file), voiceNote(m.voice), h("blockquote", {}, m.voice.transcript)) : null,
    net && net.nodes.length > 1 ? h("div", { class: "doc" }, h("p", { class: "doc-title" }, `Linked to ${net.nodes.length - 1} past claims`), h("p", { class: "muted" }, "They share a bank account and a phone with this claim. A link is an indicator, not proof."),
      h("p", { class: "mono ids-line" }, net.nodes.filter((n) => !n.focus).map((n) => n.id).join("  "))) : null);
  const A = DATA.audit, short = (x) => `${x.slice(0, 10)}…${x.slice(-6)}`;
  const audit = c.audit ? h("details", { class: "sec fold" }, h("summary", {}, "Audit trail", h("span", { class: "muted" }, `: entry ${c.audit.seq} of ${A.entries}, hash-chained`)),
    h("dl", { class: "audit-dl" }, h("dt", {}, "Entry hash"), h("dd", { class: "mono" }, short(c.audit.hash)), h("dt", {}, "Follows"), h("dd", { class: "mono" }, c.audit.prev_hash.replace(/^0+$/, "") ? short(c.audit.prev_hash) : "start of the log"),
      h("dt", {}, "Decision digest"), h("dd", { class: "mono" }, short(c.audit.decision_digest)), h("dt", {}, "Chain"), h("dd", {}, A.verified ? `Intact: ${A.entries} entries, head ${short(A.head)}` : `Broken: ${A.why}`)),
    h("p", { class: "muted" }, "Every decision is appended with a SHA-256 that covers the previous entry. Editing or removing a line breaks the chain from there. Check a real log with ", h("code", {}, A.command), ".")) : null;
  const pre = h("pre", { class: "letter", lang: "en" }, c.letter);
  const langBtn = (code, label) => h("button", { type: "button", class: "chip lang", "aria-pressed": code === "en" ? "true" : "false", "data-lang": code, onclick: (ev) => {
    pre.textContent = code === "fr" && c.letter_fr ? c.letter_fr : c.letter; pre.lang = code;
    ev.currentTarget.parentElement.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b === ev.currentTarget)));
  } }, label);
  const letter = h("details", { class: "sec fold" }, h("summary", {}, "Letter draft", h("span", { class: "muted" }, ": customer-safe, for a person to review")),
    h("div", { class: "langs", role: "group", "aria-label": "Letter language" }, langBtn("en", "English"), langBtn("fr", "Français")), pre);
  const limits = h("details", { class: "sec fold" }, h("summary", {}, "Known limits"), h("ul", { class: "limits" }, DATA.known_limits.map((x) => h("li", {}, x.replace(/`/g, "")))));

  root.append(head, h("div", { class: "hero" }, stagePanel, summary), trail, h("div", { class: "lower" }, h("div", {}, counter, letter, audit, limits), material));
  car = await mountCar(stage, sources, select);
  if (!car) { stage.replaceChildren(h("p", { class: "muted pad" }, "3D is not available in this browser. The chips above say the same in words.")); tourBtn.hidden = resetBtn.hidden = true; }
  else if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches && new Set(sources.map((x) => x.short)).size > 1) setTimeout(() => car && car.tour((id) => chips.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.id === id)))), 900);
  return () => car && car.dispose();
}
