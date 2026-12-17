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
   number is drawn by `.kpi dd.counting::after`. Nothing moves with reduced motion. */
export function countUp(root, ms = 700) {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  root.querySelectorAll(".kpi dd").forEach((dd) => {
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
