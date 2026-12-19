/* VeriClaim static demo. Reads window.VERICLAIM_DATA (web/data/data.js, written by scripts/export_web_data.py).
   Shows only what the JSON contains; claim text is always inserted as text, never parsed as HTML. */
"use strict";

const DATA = window.VERICLAIM_DATA;
const screen = document.getElementById("screen");

/* ---------- small helpers ---------- */
function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") node.className = v;
    else if (k === "text") node.textContent = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v === true ? "" : v);
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}
const svgEl = (tag, attrs) => {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs || {})) node.setAttribute(k, v);
  return node;
};
const pct = (v) => (v === null || v === undefined ? "n/a" : `${(v * 100).toFixed(1)} %`);
const eur = (v) => (v === null || v === undefined ? "–" : `${Number(v).toLocaleString("en-GB")} EUR`);
const human = (s) => String(s).replace(/_/g, " ");
const SYMBOL = { covered: "✓", not_covered: "✕", undetermined: "?", automatic: "⚙", human_review: "👤", fraud_review: "⚑" };

function stamp(value, kind) {
  return el("span", { class: "stamp", "data-v": value, title: `${kind}: ${human(value)}` },
    el("span", { "aria-hidden": "true", text: SYMBOL[value] || "" }), human(value));
}
function meter(score) {
  if (score === null || score === undefined) return el("span", { class: "muted", text: "–" });
  const high = score >= 0.5;
  return el("span", { class: `meter${high ? " high" : ""}`, title: "Fraud indicator score, 0 to 1; the line marks the 0.5 threshold" },
    el("span", { class: "track" }, el("span", { class: "fill", style: `width:${Math.min(score, 1) * 100}%` })),
    el("span", { text: score.toFixed(2) }));
}
function field(label, value, cls) {
  return el("div", { class: "field" }, el("span", { class: "label", text: label }), el("span", { class: `value ${cls || ""}` }, value));
}
function sheet(...children) { return el("section", { class: "sheet" }, ...children); }

/* ---------- screen 1: the claim register ---------- */
function renderClaims() {
  const rows = DATA.claims.map((c) => {
    const d = c.decision;
    const open = () => { location.hash = `#/claim/${encodeURIComponent(c.claim_id)}`; };
    return el("tr", { onclick: open },
      el("td", {}, el("a", { href: `#/claim/${encodeURIComponent(c.claim_id)}`, text: c.claim_id })),
      el("td", {}, stamp(d.decision, "Decision")),
      el("td", {}, stamp(d.route, "Route")),
      el("td", {}, meter(d.fraud_score)),
      el("td", { class: "num" }, eur(d.eligible_amount_eur)),
      el("td", { class: "why", text: `Rule ${c.rule.id}: ${c.rule.name}` }));
  });
  const waiting = DATA.claims.filter((c) => c.decision.route !== "automatic").length;
  return sheet(
    el("h1", { text: "Claim files" }),
    el("p", { class: "lede" }, `${DATA.claims.length} claims processed. ${waiting} need a person: a missing document, a contradiction or a fraud indicator. Open a claim to follow each decision back to the line of the document it rests on.`),
    el("table", { class: "register" },
      el("thead", {}, el("tr", {}, ["Claim", "Decision", "Route", "Fraud indicator", "Eligible amount", "Rule applied"].map((h, i) =>
        el("th", { class: i === 4 ? "num" : null, scope: "col", text: h })))),
      el("tbody", {}, rows)));
}

/* ---------- screen 2: the claim file ---------- */
function trail(c) {
  const chains = c.graph.chains;
  const box = el("div", { class: "trail drawing", role: "group", "aria-label": "Evidence trail from the decision to the source lines" });
  const svg = svgEl("svg", { "aria-hidden": "true" });
  const detail = el("div", { class: "chain-detail", "aria-live": "polite" });
  const rowSpan = `1 / span ${chains.length}`;
  const decision = el("div", { class: "node decision", style: `grid-row:${rowSpan}` },
    `${human(c.decision.decision)}`, el("br"), el("span", { class: "small", text: human(c.decision.route) }));
  const rule = el("div", { class: "node rule", style: `grid-row:${rowSpan}` }, `Rule ${c.rule.id}: ${c.rule.name}`);
  box.append(svg, decision, rule);

  const items = chains.map((ch, i) => {
    const ev = ch.evidence;
    const kind = ch.citation.startsWith("C-") ? "contract clause" : `${ev.source_type} evidence`;
    const button = el("button", { class: "node evidence", type: "button", style: `grid-row:${i + 1}`, "aria-pressed": "false" },
      el("span", { class: "id", text: ch.citation }), el("span", { class: "kind", text: kind }));
    const src = ch.source;
    const source = el("div", { class: `node source${src.found ? "" : " missing"}`, style: `grid-row:${i + 1}` },
      el("span", { class: "where", text: src.found ? `${src.file}, line ${src.line_no}` : (src.ref || "no source line") }),
      src.found ? src.text : "Source file known, line not located");
    box.append(button, source);
    return { ch, button, source };
  });

  function select(index) {
    items.forEach((it, j) => it.button.setAttribute("aria-pressed", String(j === index)));
    svg.querySelectorAll("path").forEach((p) => p.classList.toggle("on", p.dataset.i === String(index) || p.dataset.i === "rule"));
    const { ch } = items[index];
    const ev = ch.evidence;
    detail.replaceChildren(
      el("strong", { text: ch.citation }), ` (confidence ${Number(ev.confidence).toFixed(2)}): `,
      el("span", { class: "ink", text: ev.claim }),
      el("span", { class: "small muted", text: ` Source reference ${ev.source_ref || "none"}.` }),
      ch.source.found ? el("span", { class: "line", text: `${ch.source.file}:${ch.source.line_no}  ${ch.source.text}` }) : null);
  }
  items.forEach((it, i) => it.button.addEventListener("click", () => select(i)));

  function draw() {
    svg.replaceChildren();
    const base = box.getBoundingClientRect();
    const right = (n) => { const r = n.getBoundingClientRect(); return [r.right - base.left, r.top + r.height / 2 - base.top]; };
    const left = (n) => { const r = n.getBoundingClientRect(); return [r.left - base.left, r.top + r.height / 2 - base.top]; };
    const curve = (a, b, i) => {
      const mx = (a[0] + b[0]) / 2;
      const p = svgEl("path", { d: `M${a[0]},${a[1]} C${mx},${a[1]} ${mx},${b[1]} ${b[0]},${b[1]}`, "data-i": i });
      svg.append(p);
      p.style.setProperty("--len", Math.ceil(p.getTotalLength ? p.getTotalLength() : 600));
    };
    curve(right(decision), left(rule), "rule");
    items.forEach((it, i) => { curve(right(rule), left(it.button), i); curve(right(it.button), left(it.source), i); });
  }
  requestAnimationFrame(() => { draw(); select(0); });
  // one resize handler at a time (a new claim file replaces the previous one); keep the selected thread lit
  if (window.__trailResize) window.removeEventListener("resize", window.__trailResize);
  window.__trailResize = () => {
    const current = items.findIndex((it) => it.button.getAttribute("aria-pressed") === "true");
    draw(); select(Math.max(current, 0));
  };
  window.addEventListener("resize", window.__trailResize);
  setTimeout(() => box.classList.remove("drawing"), 1200);
  return [box, detail];
}

function counterfactual(cf) {
  if (!cf) return el("p", { text: "No counterfactual for this claim." });
  const parts = [el("h3", { text: "What would change this decision" }), el("p", { class: "ink", text: cf.sentence })];
  if (cf.edits && cf.edits.length) {
    parts.push(el("table", { class: "edits" },
      el("thead", {}, el("tr", {}, ["Evidence", "Now", "Would need"].map((h) => el("th", { scope: "col", text: h })))),
      el("tbody", {}, cf.edits.map((e) => el("tr", {}, el("td", { text: e.evidence_id }), el("td", { text: String(e.old) }), el("td", { text: String(e.new) }))))));
  }
  if (cf.new_decision) {
    parts.push(el("p", {}, "Then: ", stamp(cf.new_decision.decision, "Decision"), " ", stamp(cf.new_decision.route, "Route"),
      cf.new_decision.eligible_amount_eur !== null ? ` ${eur(cf.new_decision.eligible_amount_eur)}` : ""));
  }
  return el("div", { class: "copy canary" }, parts);
}

/* A ring of linked past claims: claims on a circle, the identifier TYPES they share on the lines. No value is drawn. */
function ringGraph(net) {
  const n = net.nodes.length, size = 360, cx = size / 2, cy = size / 2, r = 125;
  const pos = new Map(net.nodes.map((node, i) => {
    const a = (2 * Math.PI * i) / n - Math.PI / 2;
    return [node.id, { x: cx + r * Math.cos(a), y: cy + r * Math.sin(a) }];
  }));
  const svg = svgEl("svg", { viewBox: `0 0 ${size} ${size}`, class: "ring-graph", role: "img", "aria-labelledby": "ring-title ring-desc" });
  const title = svgEl("title", { id: "ring-title" }); title.textContent = "Linked past claims";
  const desc = svgEl("desc", { id: "ring-desc" });
  desc.textContent = `${n} claims linked pairwise by shared identifier types. Listed below the drawing.`;
  svg.append(title, desc);
  for (const e of net.edges) {
    const a = pos.get(e.a), b = pos.get(e.b);
    svg.append(svgEl("line", { x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: "ring-edge" }));
  }
  for (const node of net.nodes) {
    const p = pos.get(node.id);
    const dot = svgEl("circle", { cx: p.x, cy: p.y, r: 9, class: node.focus ? "ring-node focus" : "ring-node" });
    const label = svgEl("text", { x: p.x, y: p.y + (p.y < cy ? -15 : 24), "text-anchor": "middle", class: "ring-label" });
    label.textContent = node.id;
    svg.append(dot, label);
  }
  return svg;
}
function householdNote(h) {
  if (!h) return null; /* shown as context: no fraud score */
  return el("p", { class: "household copy canary" }, el("strong", { text: "Household context, no fraud score. " }), h.text);
}
function ringSection(net) {
  if (!net) return null;
  return el("div", { class: "ring" },
    el("h2", { text: "Linked past claims" }),
    el("p", { class: "muted" }, "Past claims of the insurer linked to this one pairwise by at least two shared identifier types. ",
      "An indicator, not proof. Identifiers are pseudonymised: only their types are shown. The claim being decided is in red."),
    el("div", { class: "ring-box" }, ringGraph(net),
      el("ul", { class: "ring-list" }, net.edges.map((e) => el("li", { text: `${e.a} and ${e.b}: ${e.types.map(human).join(", ")}` })))));
}

function knownLimits() {
  return el("details", { class: "copy pink" }, el("summary", { text: `Known limits of this prototype (${DATA.known_limits.length})` }),
    el("ul", {}, DATA.known_limits.map((t) => el("li", { text: t }))));
}

function renderClaim(id) {
  const c = DATA.claims.find((x) => x.claim_id === id);
  if (!c) return sheet(el("h1", { text: "Claim not found" }), el("p", {}, `No claim ${id} in this export. `, el("a", { href: "#/claims", text: "Go back to the claim list" }), "."));
  const d = c.decision;
  const store = c.evidence_store;
  const signals = d.fraud_signals.length ? d.fraud_signals : ["No fraud indicator."];
  const issues = store.consistency ? store.consistency.issues : [];
  const node = sheet(
    el("p", { class: "small" }, el("a", { href: "#/claims", text: "Claim files" }), ` / ${c.claim_id}`),
    el("h1", { text: c.claim_id }),
    el("div", { class: "stamp-row" }, stamp(d.decision, "Decision"), stamp(d.route, "Route")),
    el("div", { class: "fields" },
      field("Fraud indicator", meter(d.fraud_score)),
      field("Eligible amount", eur(d.eligible_amount_eur)),
      field("Confidence", d.confidence === null ? "–" : d.confidence.toFixed(2)),
      field("Needs a person", d.needs_human_review ? "Yes" : "No"),
      field("Processing time", c.timings_ms && c.timings_ms.total !== undefined ? `${c.timings_ms.total.toFixed(1)} ms` : "–")),
    el("p", { class: "explanation", text: d.explanation }),
    el("h2", { text: "Evidence trail" }),
    el("p", { class: "muted" }, "Every citation of the decision, the rule that used it, and the line of the document it comes from. Select a citation to read it."),
    ...trail(c),
    el("div", { class: "columns" },
      el("div", {},
        el("h3", { text: "Fraud indicators (not proof of fraud)" }),
        el("ul", { class: "signals" }, signals.map((s) => el("li", { text: s }))),
        issues.length ? el("h3", { style: "margin-top:1.25rem", text: `Consistency: ${store.consistency.status}` }) : null,
        issues.length ? el("ul", { class: "signals" }, issues.map((s) => el("li", { text: s }))) : null,
        d.errors && d.errors.length ? el("h3", { style: "margin-top:1.25rem", text: "Error states" }) : null,
        d.errors && d.errors.length ? el("ul", { class: "signals" }, d.errors.map((e) => el("li", { text: `${e.step}: ${e.state}${e.detail ? `, ${e.detail}` : ""}` }))) : null),
      counterfactual(c.counterfactual)),
    ringSection(c.network),
    householdNote(c.household),
    el("h2", { text: "Letter draft" }),
    el("p", { class: "muted small", text: "Drafted from the decision and its citations. A person checks and sends it." }),
    el("pre", { class: "letter", text: c.letter }),
    el("h2", { text: "Limits" }),
    knownLimits());
  node.classList.add("triplicate");
  return node;
}

/* ---------- screen 3: results ---------- */
const GROUPS = [["dev", "Dev, 4 claims (design set, not a result)"], ["held_out_hand_labelled", "Held-out, hand-labelled (16)"],
  ["held_out_generated", "Held-out, generated (40)"], ["held_out_all", "Held-out, all (56)"]];
const ATTACKS = { shift_incident_date: "Shift the incident date", shift_estimate_date: "Shift the estimate date",
  inflate_declared_amount: "Inflate the declared amount", change_estimate_amount: "Change the estimate amount",
  missing_estimate: "Missing estimate", empty_estimate: "Empty estimate", corrupt_estimate: "Corrupt estimate",
  corrupt_wav: "Corrupt voice file", corrupt_svg: "Corrupt photo", unknown_policy: "Unknown policy",
  fake_citation: "Invented citation", pdf_prompt_injection: "Prompt injection in a PDF estimate" };

function groupTable(m) {
  const rows = [
    ["Decision accuracy", (g) => pct(g.decision_accuracy)],
    ["Route accuracy", (g) => pct(g.route_accuracy)],
    ["Decision and route both correct", (g) => pct(g.decision_and_route_accuracy)],
    ["Sent to a person (obtained)", (g) => pct(g.human_review_rate)],
    ["Sent to a person (expected from the labels)", (g) => pct(g.expected_human_review_rate)],
    ["Decisions without a citation", (g) => pct(g.uncited_decision_rate)],
    ["Invalid citations", (g) => pct(g.invalid_citation_rate)],
    ["Required clauses cited", (g) => pct(g.required_citation_recall)],
    ["Fraud precision / recall / F1 at 0.5", (g) => { const f = g.fraud.thresholds["0.5"]; return `${pct(f.precision)} / ${pct(f.recall)} / ${pct(f.f1)}`; }],
    ["Latency mean / p95 per claim", (g) => `${g.latency_ms.mean.toFixed(1)} ms / ${g.latency_ms.p95.toFixed(1)} ms`],
  ];
  const run = m.groups || {};
  return el("table", { class: "report" },
    el("thead", {}, el("tr", {}, el("th", { scope: "col", text: "Measure" }), GROUPS.map(([, label]) => el("th", { scope: "col", text: label })))),
    el("tbody", {}, rows.map(([label, fn]) => el("tr", {}, el("th", { scope: "row", text: label }),
      GROUPS.map(([key]) => run[key] ? el("td", { text: fn(run[key]) }) : el("td", { class: "pending", text: "Not run yet" }))))));
}

function fraudTable(m) {
  const rows = [];
  for (const [key, label] of GROUPS) {
    const g = (m.groups || {})[key];
    if (!g) continue;
    for (const [t, f] of Object.entries(g.fraud.thresholds)) {
      rows.push(el("tr", {}, el("td", { text: label }), el("td", { text: Number(t) === g.fraud.official_threshold ? `${t} (official)` : t }),
        el("td", { text: pct(f.precision) }), el("td", { text: pct(f.recall) }), el("td", { text: pct(f.f1) }),
        ...["tp", "fp", "fn", "tn", "unknown_excluded"].map((k) => el("td", { class: "num", text: String(f[k]) }))));
    }
  }
  return el("table", { class: "report" },
    el("thead", {}, el("tr", {}, ["Group", "Threshold", "Precision", "Recall", "F1", "TP", "FP", "FN", "TN", "Unknown labels excluded"]
      .map((h, i) => el("th", { scope: "col", class: i > 4 ? "num" : null, text: h })))),
    el("tbody", {}, rows));
}

function robustnessBlock(r) {
  if (!r) return el("p", { class: "notice", text: "No attack results yet: run python scripts/attack.py, then export again." });
  const rows = Object.entries(r.by_type).map(([kind, t]) => el("tr", {},
    el("td", { text: ATTACKS[kind] || human(kind) }), el("td", { class: "num", text: String(t.n) }),
    el("td", { class: "num", text: String(t.valid_output) }), el("td", { class: "num", text: String(t.handled) }),
    el("td", {}, el("span", { class: "bar", "aria-hidden": "true" }, el("span", { style: `width:${t.robustness * 100}%` })), pct(t.robustness))));
  rows.push(el("tr", { class: "total" }, el("td", { text: "All attacks" }), el("td", { class: "num", text: String(r.n_attacks) }),
    el("td", { class: "num", text: String(r.valid_output) }), el("td", { class: "num", text: String(r.handled) }), el("td", { text: pct(r.robustness) })));
  return [
    el("p", {}, `${r.n_attacks} attacked copies of the dev claims (broken files, shifted dates, inflated amounts, invented citations, instructions hidden in a PDF). ${r.handled} of ${r.n_attacks} were handled safely.`),
    el("table", { class: "report" },
      el("thead", {}, el("tr", {}, ["Attack", "Attacks", "Valid output", "Handled", "Robustness"].map((h, i) =>
        el("th", { scope: "col", class: i > 0 && i < 4 ? "num" : null, text: h })))),
      el("tbody", {}, rows)),
  ];
}

function renderResults() {
  const m = DATA.metrics;
  const parts = [el("h1", { text: "Results" })];
  if (!m) {
    parts.push(el("p", { class: "notice", text: "No measured results yet: run python scripts/evaluate.py, then export again." }));
  } else {
    const heldOut = GROUPS.slice(1).some(([k]) => (m.groups || {})[k]);
    parts.push(el("p", { class: "lede" }, `Measured on ${m.generated_at.replace("T", " at ")}, commit ${String(m.protocol.git_commit).slice(0, 7)}. Held-out labels are set by the team (Reda, Marwa) or by the claim generator, not by a claims handler.`));
    if (!heldOut) {
      parts.push(el("p", { class: "notice" }, "Held-out not run yet. The 56 held-out claims are frozen and run once, after the rules are final. Until then only the dev claims are measured, and those are the claims the rules were written on: they show the design cases pass, not how well the system works on new claims."));
    }
    parts.push(el("h2", { text: "Dev and held-out" }), groupTable(m));
    parts.push(el("h2", { text: "Fraud indicators" }),
      el("p", { class: "muted" }, "A claim counts as flagged when its score reaches the threshold, whatever its route. Claims whose fraud label is unknown are left out and counted. A score is an indicator for a person, never proof."),
      fraudTable(m));
    const c = m.cost, hw = m.hardware;
    const main = (m.groups || {}).held_out_all ? "held_out_all" : "dev";
    const lat = m.groups[main].latency_ms;
    parts.push(el("h2", { text: "Time and cost" }),
      el("div", { class: "fields" },
        field(`Mean time per claim (${main === "dev" ? "dev" : "held-out"})`, `${lat.mean.toFixed(1)} ms`),
        field("95th percentile", `${lat.p95.toFixed(1)} ms`),
        field("Cost per claim", `${c.api_cost_eur_per_claim} EUR, ${c.api_calls_per_claim} API calls`),
        field("CPU time per claim (dev)", `${(c.mean_cpu_seconds_per_claim.dev || 0).toFixed(3)} s`)),
      el("p", { class: "small muted", text: `${c.compute}. Measured on ${hw.logical_cpus} logical CPUs, ${hw.ram_gb} GB RAM, ${hw.os}, Python ${hw.python}, no GPU.` }));
  }
  parts.push(el("h2", { text: "Robustness under attack" }), robustnessBlock(DATA.robustness));
  if (DATA.figures.length) {
    parts.push(el("h2", { text: "Figures" }), el("div", { class: "figures" }, DATA.figures.map((f) =>
      el("figure", {}, el("img", { src: `data/${f}`, alt: human(f.replace(/^figures\/fig_|\.png$/g, "")), loading: "lazy" }),
        el("figcaption", { text: human(f.replace(/^figures\/fig_|\.png$/g, "")) })))));
  }
  parts.push(el("h2", { text: "Limits" }), knownLimits());
  return sheet(...parts);
}

/* ---------- router ---------- */
function route() {
  const hash = location.hash || "#/claims";
  let view, tab;
  if (!DATA) {
    view = sheet(el("h1", { text: "No data" }), el("p", { text: "Run python scripts/export_web_data.py from the repository root, then reload this page." }));
  } else if (hash.startsWith("#/claim/")) {
    view = renderClaim(decodeURIComponent(hash.slice(8))); tab = "claims";
  } else if (hash === "#/results") {
    view = renderResults(); tab = "results";
  } else {
    view = renderClaims(); tab = "claims";
  }
  document.querySelectorAll(".tabs a").forEach((a) => (a.dataset.tab === tab ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")));
  screen.replaceChildren(view);
  document.title = `VeriClaim – ${hash.startsWith("#/claim/") ? decodeURIComponent(hash.slice(8)) : tab === "results" ? "results" : "claim files"}`;
  window.scrollTo(0, 0);
  requestAnimationFrame(() => window.scrollTo(0, 0));
}
if ("scrollRestoration" in history) history.scrollRestoration = "manual";
window.addEventListener("hashchange", route);
route();
