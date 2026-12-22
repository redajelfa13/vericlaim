/* Claim queue: one tile per route (counts from the data, they filter the table), the table, and the selected claim
   beside it with its headline and the evidence it rests on. The claim ID opens the full claim file. */
import { DATA, h, badge, ROUTE, DECISION, meter, money, ruleLine, pageTitle, plain, sourcesOf, verdict, hasSide, countUp } from "./ui.js";

/* the draft action in words, for the selected-claim panel */
const action = (d) => (d.route === "fraud_review" ? "Hold for fraud review" : d.route === "human_review" ? "Send to human review" : d.decision === "covered" ? "Approve as a draft" : "Decline as a draft");
const TITLE = { declared: () => "Claim form", photo: () => "Photo, synthetic drawing", estimate: () => "Repair estimate",
  voice: (c) => (c.media.voice && c.media.voice.engine !== "transcript" ? "Voice statement, Whisper" : "Voice statement, from its transcript") };

export function renderQueue(root) {
  pageTitle([{ text: "Claims" }]);
  const claims = DATA.claims; let filter = "all", selected = claims[0].claim_id;
  const count = (r) => claims.filter((c) => c.decision.route === r).length;
  const tiles = [["All claims", claims.length, "all"], ["Automatic", count("automatic"), "automatic"], ["Human review", count("human_review"), "human_review"], ["Fraud review", count("fraud_review"), "fraud_review"]];
  const tileBox = h("div", { class: "tiles", role: "group", "aria-label": "Filter by route" }), body = h("tbody"), panel = h("aside", { class: "picked", "aria-label": "Selected claim", "aria-live": "polite" });
  const visible = () => claims.filter((c) => filter === "all" || c.decision.route === filter);
  const open = (id) => (location.hash = `#/claim/${id}`);

  const drawPanel = () => {
    const c = claims.find((x) => x.claim_id === selected), d = c.decision, sources = sourcesOf(c.zones);
    const steps = [...sources.map((x) => [TITLE[x.key](c), hasSide(x.sides) ? `Names the ${x.words}.` : "Names no side.", x.key]), [ruleLine(c), plain(c.rule.name), "rule"]];
    panel.replaceChildren(
      h("div", { class: "picked-head" }, h("p", { class: "muted" }, `${c.claim_id}, ${DECISION[d.decision].toLowerCase()}, ${ROUTE[d.route].toLowerCase()}`),
        h("h2", {}, action(d)), h("p", { class: "muted" }, verdict(c, sources))),
      h("ol", { class: "steps", "aria-label": "Evidence" }, steps.map(([t, text, kind], i) => h("li", { "data-kind": kind, style: `--i:${i}` }, h("b", {}, t), h("span", {}, text)))),
      h("a", { class: "btn", href: `#/claim/${c.claim_id}` }, "Open claim"));
  };
  const pick = (id) => {
    selected = id; body.querySelectorAll("tr").forEach((tr) => tr.toggleAttribute("data-selected", tr.dataset.id === id)); drawPanel();
    if (panel.getBoundingClientRect().top > innerHeight) panel.scrollIntoView({ block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });   // phones: the panel sits below the table
  };
  const draw = () => {
    tileBox.querySelectorAll(".tile").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.v === filter)));
    body.replaceChildren(...visible().map((c, i) => {
      const d = c.decision, ring = c.network && c.network.nodes.length > 1;
      return h("tr", { tabindex: 0, "data-id": c.claim_id, "data-selected": c.claim_id === selected, style: `--i:${i}`, onclick: () => pick(c.claim_id), onkeydown: (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(c.claim_id); } } },
        h("td", {}, h("a", { href: `#/claim/${c.claim_id}`, class: "mono idlink", onclick: (e) => e.stopPropagation() }, c.claim_id)),
        h("td", {}, badge(d.decision, DECISION[d.decision])), h("td", {}, badge(d.route, ROUTE[d.route])), h("td", {}, meter(d.fraud_score)),
        h("td", { class: "num" }, money(d.eligible_amount_eur)), h("td", { class: "mono muted", title: ruleLine(c) }, `Rule ${c.rule.id}`),
        h("td", {}, ring ? h("span", { class: "pill-link" }, `${c.network.nodes.length - 1} linked`) : h("span", { class: "muted" }, "None")),
        h("td", { class: "num muted" }, `${Math.round(c.timings_ms.total)} ms`));
    }));
    drawPanel();
  };
  tileBox.append(...tiles.map(([label, n, v]) => h("button", { type: "button", class: "tile", "data-v": v, onclick: () => { filter = v; if (!visible().some((c) => c.claim_id === selected)) selected = visible()[0].claim_id; draw(); } },
    h("span", {}, label), h("b", { class: "tile-n" }, String(n)))));
  draw();
  root.append(h("header", { class: "page-head" }, h("div", {}, h("h1", {}, "Every claim decision, with its evidence."), h("p", { class: "muted" }, "Prototype with synthetic data. Every decision is a draft for a human to review."))),
    tileBox,
    h("div", { class: "queue" }, h("div", { class: "table-wrap" }, h("table", { class: "ledger" }, h("caption", { class: "visually-hidden" }, "Claims. Select a row to see its evidence; the claim ID opens the claim file."),
      h("thead", {}, h("tr", {}, ["Claim", "Decision", "Route", "Fraud score", "Eligible", "Rule", "Past claims", "Time"].map((x) => h("th", { scope: "col" }, x)))), body)), panel));
  countUp(tileBox, 900, ".tile-n");
  return null;
}
