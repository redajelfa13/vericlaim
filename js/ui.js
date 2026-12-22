/* Shared helpers of the pro front-end: DOM builder, labels, plain-language wording, badges, meters. */
export const DATA = window.VERICLAIM_DATA;
const NS = "http://www.w3.org/2000/svg";

export const h = (tag, attrs = {}, ...kids) => {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) if (v !== null && v !== undefined && v !== false) k.startsWith("on") ? n.addEventListener(k.slice(2), v) : n.setAttribute(k, v === true ? "" : v);
  n.append(...kids.flat(9).filter((x) => x !== null && x !== undefined && x !== false)); return n;
};
export const s = (tag, attrs = {}, ...kids) => {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) if (v !== null && v !== undefined) n.setAttribute(k, v);
  n.append(...kids.flat(9).filter((x) => x !== null && x !== undefined)); return n;
};

export const ROUTE = { automatic: "Automatic", human_review: "Human review", fraud_review: "Fraud review" };
export const DECISION = { covered: "Covered", not_covered: "Not covered", undetermined: "Undetermined" };
const GLYPH = { covered: "M5 12.5l4.2 4.2L19 7", not_covered: "M6 6l12 12M18 6L6 18", undetermined: "M9.5 9a2.5 2.5 0 115 0c0 1.7-2.5 2-2.5 4M12 17v.5",
  automatic: "M5 12.5l4.2 4.2L19 7", human_review: "M12 12a3 3 0 100-6 3 3 0 000 6zM6 19c.6-3 3-4.5 6-4.5s5.4 1.5 6 4.5", fraud_review: "M12 4l9 16H3zM12 10v4M12 17v.5" };
export const badge = (v, text) => h("span", { class: "badge", "data-v": v }, s("svg", { viewBox: "0 0 24 24", class: "glyph", "aria-hidden": "true" }, s("path", { d: GLYPH[v] })), text);

/* Prose never shows codes: route and decision names become words, and evidence ids inside sentences are dropped. */
export function plain(text) {
  return String(text || "")
    .replace(/names the side: ([a-z]+), side\b/g, "names the $1 side").replace(/\((front|rear)\/(left|right)\/side\)/g, "($1-$2)").replace(/\((front|rear)\/(left|right)\)/g, "($1-$2)")
    .replace(/\((left|right|front|rear)\/side\)/g, "($1 side)").replace(/\b(front|rear), (left|right), side\b/g, "$1-$2").replace(/\b(left|right|front|rear), side\b/g, "$1 side")
    .replace(/\bfraud_review\b/g, "fraud review").replace(/\bhuman_review\b/g, "human review").replace(/\bnot_covered\b/g, "not covered")
    .replace(/,\s*ev-[a-z-]+(?=\))/g, "").replace(/\s*\((?:ev-[a-z0-9-]+(?::[^)]*)?)\)/g, "").replace(/\bbank_account\b/g, "bank account")
    .replace(/\s{2,}/g, " ").replace(/\s+([.,])/g, "$1");
}
export const money = (v) => (v === null || v === undefined ? "—" : `${Number(v).toLocaleString("en-GB")} EUR`);
export const fixed = (v) => Number(v).toFixed(2);
export const meter = (score) => h("span", { class: "meter" + (score >= 0.5 ? " high" : "") }, fixed(score),
  h("span", { class: "track", role: "img", "aria-label": `Fraud score ${fixed(score)} of 1; official threshold 0.5` }, h("span", { class: "fill", style: `width:${score * 100}%` })));
export const clauses = (d) => d.citations.filter((c) => c.startsWith("C-"));
export const ruleLine = (c) => `Rule ${c.rule.id} · ${clauses(c.decision).join(" + ")}`;

/* Plain labels for the evidence ids the counterfactual lists. */
export const FIX_LABEL = {
  "ev-form-description": "Declared side matches the photo", "ev-pdf-estimate-zone": "Estimate zone matches the photo",
  "ev-audio-side": "Voice names the same side", "ev-audio-date": "Voice gives the declared date", "ev-audio-amount": "Voice gives the estimate amount",
  "ev-form-amount": "Declared amount equals the estimate", "ev-pdf-estimate-date": "Estimate dated on the incident day",
};
export function sideWords(sides) {
  const set = ["left", "right", "front", "rear"].filter((x) => (sides || []).includes(x));
  const lateral = set.filter((x) => x === "left" || x === "right"), axial = set.filter((x) => x === "front" || x === "rear");
  const words = [...axial, ...lateral].join("-");
  return !words ? "a side" : set.length === 1 && lateral.length ? `${words} side` : words;
}
const NAMED = ["left", "right", "front", "rear"];
export const hasSide = (sides) => (sides || []).some((x) => NAMED.includes(x));
/* "front-left", "right"; when the evidence names no side ("a lateral impact"), say so instead of inventing one. */
export const shortSides = (sides) => (hasSide(sides) ? sideWords(sides).replace(/ side$/, "") : "side not stated");
export function pageTitle(crumbs) {
  document.getElementById("crumbs").replaceChildren(...crumbs.flatMap((c, i) => [i ? h("span", {}, "/") : null, c.href ? h("a", { href: c.href }, c.text) : h("span", {}, c.text)]).filter(Boolean));
}

/* Headline numbers count up once. The real value stays in the text (read by tests and screen readers); the counting
   number is drawn by `.counting::after`. Nothing moves with reduced motion. */
export function countUp(root, ms = 700, selector = ".kpi dd") {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  root.querySelectorAll(selector).forEach((dd) => {
    const m = dd.textContent.match(/^(\d+(?:\.\d+)?)([\s\S]*)$/);
    if (!m) return;
    const end = parseFloat(m[1]), dec = (m[1].split(".")[1] || "").length, rest = m[2], t0 = performance.now();
    dd.classList.add("counting");
    const tick = (t) => {
      const k = Math.min(1, (t - t0) / ms), eased = 1 - (1 - k) ** 3;
      dd.dataset.n = (end * eased).toFixed(dec) + rest;
      if (k < 1 && dd.isConnected) requestAnimationFrame(tick); else { dd.classList.remove("counting"); delete dd.dataset.n; }
    };
    requestAnimationFrame(tick);
  });
}

/* What each source of a claim says about the damaged side, and the headline of its outcome (claim file and queue). */
export function sourcesOf(z) {
  const out = [];
  if (z.declared) out.push({ key: "declared", title: "Form", evidence: z.declared.evidence, sides: z.declared.sides });
  (z.photos || []).forEach((p) => p.damaged && out.push({ key: "photo", title: "Photo", evidence: p.evidence, sides: p.sides }));
  if (z.voice) out.push({ key: "voice", title: "Voice", evidence: z.voice.evidence, sides: z.voice.sides });
  if (z.estimate) out.push({ key: "estimate", title: "Estimate", evidence: z.estimate.evidence, sides: z.estimate.sides });
  return out.map((x) => ({ ...x, words: sideWords(x.sides), short: shortSides(x.sides) }));
}
export function bullets(decision) {
  const text = decision.explanation.replace(/^.*?Indicators are not proof of fraud\.\s*/, "");
  let found = text.split(/(?<=\.)\s+(?=[A-Z])/).filter((x) => /ev-/.test(x) && !/^Indicator, not proof/.test(x));
  const lateral = found.filter((x) => /different lateral side/.test(x));
  found = found.filter((x) => !lateral.includes(x) || x === lateral[0]);
  const ring = found.find((x) => /ev-network-ring/.test(x));
  if (ring && found.indexOf(ring) > 2) found.splice(2, 1, found.splice(found.indexOf(ring), 1)[0]);
  const out = found.slice(0, 3).map((x) => {
    const clean = plain(x.replace(/\s*Indicator, not proof\./, "").replace(/^Indicator:\s*/, ""));
    return { text: clean.charAt(0).toUpperCase() + clean.slice(1), ids: [...new Set(x.match(/ev-[a-z-]+/g) || [])] };
  });
  if (out.length) return out;   // no cited sentence (a plain decision): say the reason as it is, with the evidence it cites
  return [{ text: plain(decision.explanation).replace(/_/g, " "), ids: decision.citations.filter((x) => !x.startsWith("C-")).slice(0, 4) }];
}
/* Do two sources name opposite sides (left against right, front against rear)? Unnamed sides never conflict. */
function conflicts(sources) {
  for (const axis of [["left", "right"], ["front", "rear"]]) {
    const named = sources.map((x) => x.sides.filter((y) => axis.includes(y))).filter((x) => x.length);
    for (let i = 0; i < named.length; i++) for (let j = i + 1; j < named.length; j++) if (!named[i].some((y) => named[j].includes(y))) return true;
  }
  return false;
}
/* One headline per outcome: covered, not covered, needs a person, fraud review. */
export function verdict(c, sources) {
  const d = c.decision, ev = (id) => c.evidence_store.evidences.find((e) => e.evidence_id === id);
  const past = c.network && c.network.nodes.length > 1 ? c.network.nodes.length - 1 : 0;
  const named = sources.filter((x) => hasSide(x.sides)), disagree = conflicts(sources);
  if (d.decision === "covered") {
    const ded = ((ev("ev-policy-deductible") || {}).claim || "").match(/deductible of (\d+)/);
    return `Covered: ${money(d.eligible_amount_eur)} ${ded ? `after the ${Number(ded[1]).toLocaleString("en-GB")} EUR deductible` : "eligible"}.${named.length > 1 && !disagree ? " All sources agree." : ""}`;
  }
  if (d.decision === "not_covered") return "Not covered: the policy does not cover this kind of incident.";
  if (d.route === "fraud_review") {
    const photo = named.find((x) => x.key === "photo"), form = named.find((x) => x.key === "declared");
    if (disagree && photo && form && photo.short !== form.short) return `Held for fraud review: the form says ${form.short}, the photo shows ${photo.short}${past ? `, and the claimant is linked to ${past} past claims` : ""}.`;
    return `Held for fraud review: ${past ? `linked to ${past} past claims and ` : ""}${bullets(d).length} ${bullets(d).length === 1 ? "indicator needs" : "indicators need"} a person to check (score ${fixed(d.fraud_score)}).`;
  }
  if (/missing or unusable/i.test(d.explanation)) return "Needs a person: a required document is missing or unusable.";
  return `Needs a person: the evidence is not enough for an automatic decision.`;
}
