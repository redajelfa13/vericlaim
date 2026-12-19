/* Claim queue: counts on top, then one table; a row opens the claim file. */
import { DATA, h, badge, ROUTE, DECISION, meter, money, ruleLine, pageTitle } from "./ui.js";

export function renderQueue(root) {
  pageTitle([{ text: "Claims" }]);
  const claims = DATA.claims; let filter = "all";
  const count = (r) => claims.filter((c) => c.decision.route === r).length;
  const linked = claims.filter((c) => c.network && c.network.nodes.length > 1).length;
  const kpis = [["Claims", claims.length, "all"], ["Automatic", count("automatic"), "automatic"], ["Human review", count("human_review"), "human_review"], ["Fraud review", count("fraud_review"), "fraud_review"]];
  const body = h("tbody"), tabs = h("div", { class: "seg", role: "group", "aria-label": "Filter by route" });
  const draw = () => {
    tabs.replaceChildren(...kpis.map(([k, n, v]) => h("button", { type: "button", "aria-pressed": String(filter === v), onclick: () => { filter = v; draw(); } }, `${k} `, h("b", {}, n))));
    body.replaceChildren(...claims.filter((c) => filter === "all" || c.decision.route === filter).map((c) => {
      const d = c.decision, ring = c.network && c.network.nodes.length > 1;
      return h("tr", { tabindex: 0, onclick: () => (location.hash = `#/claim/${c.claim_id}`), onkeydown: (e) => e.key === "Enter" && (location.hash = `#/claim/${c.claim_id}`) },
        h("td", {}, h("a", { href: `#/claim/${c.claim_id}`, class: "mono idlink", onclick: (e) => e.stopPropagation() }, c.claim_id)),
        h("td", {}, badge(d.decision, DECISION[d.decision])), h("td", {}, badge(d.route, ROUTE[d.route])), h("td", {}, meter(d.fraud_score)),
        h("td", { class: "num" }, money(d.eligible_amount_eur)), h("td", { class: "mono muted" }, ruleLine(c)),
        h("td", {}, ring ? h("span", { class: "pill-link" }, `${c.network.nodes.length - 1} linked`) : h("span", { class: "muted" }, "None")),
        h("td", { class: "num muted" }, `${Math.round(c.timings_ms.total)} ms`));
    }));
  };
  draw();
  root.append(h("header", { class: "page-head" }, h("div", {}, h("h1", {}, "Claims"), h("p", { class: "muted" }, `${claims.length} claims in the queue, ${linked} linked to past claims. Open one to see how the decision was reached.`)), tabs),
    h("div", { class: "table-wrap" }, h("table", { class: "ledger" }, h("thead", {}, h("tr", {}, ["Claim", "Decision", "Route", "Fraud score", "Eligible", "Rule", "Past claims", "Time"].map((x) => h("th", {}, x)))), body)));
  return null;
}
