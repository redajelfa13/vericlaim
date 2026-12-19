/* Business impact: what the prototype measured next to what a person would spend. Each number carries its origin:
   measured (reports/metrics.json, held-out), assumption (ours, labelled), or a public figure with its source. */
import { DATA, h, pageTitle } from "./ui.js";

const I = window.VERICLAIM_IMPACT;
const tag = (kind) => h("span", { class: "origin", "data-kind": kind.split(" ")[0] }, kind === "measured" ? "Measured, held-out" : kind === "assumption" ? "Assumption" : "Vendor claim");
const pct = (v) => `${(v * 100).toFixed(0)}%`;
const num = (v, d = 0) => Number(v).toLocaleString("en-GB", { maximumFractionDigits: d });

export function renderImpact(root) {
  pageTitle([{ text: "Impact" }]);
  const g = DATA.metrics.groups.held_out_all, routes = g.route_counts, n = g.n;
  const auto = routes.automatic / n, person = 1 - auto, ms = g.latency_ms.mean, cpu = DATA.metrics.cost.mean_cpu_seconds_per_claim.held_out_all;
  const kwh = (I.electricity.watts * cpu) / 3.6e6, eur = kwh * I.electricity.eur_per_kwh;
  let minutes = I.minutes[1].value;
  const out = h("div", { class: "impact-out" }), seg = h("div", { class: "seg", role: "group", "aria-label": "Minutes a person spends on one claim (assumption)" });
  const draw = () => {
    seg.replaceChildren(...I.minutes.map((m) => h("button", { type: "button", "aria-pressed": String(m.value === minutes), onclick: () => { minutes = m.value; draw(); } }, `${m.value} min`)));
    const perThousand = 1000 * auto * minutes / 60;
    out.replaceChildren(h("dl", { class: "kpis" },
      h("div", { class: "kpi" }, h("dd", {}, `${num(ms, 1)} ms`), h("dt", {}, "Pipeline time per claim", tag("measured"), h("span", { class: "note muted" }, "Mean over the 56 held-out claims. Voice is read from a transcript here; a real speech-to-text run adds seconds."))),
      h("div", { class: "kpi" }, h("dd", {}, `${minutes} min`), h("dt", {}, "A person, per claim", tag("assumption"), h("span", { class: "note muted" }, I.minutes.find((m) => m.value === minutes).note))),
      h("div", { class: "kpi" }, h("dd", {}, pct(auto)), h("dt", {}, "Decided automatically", tag("measured"), h("span", { class: "note muted" }, `${routes.automatic} of ${n} held-out claims took the automatic route.`))),
      h("div", { class: "kpi" }, h("dd", {}, pct(person)), h("dt", {}, "Routed to a person", tag("measured"), h("span", { class: "note muted" }, `${routes.human_review} human review, ${routes.fraud_review} fraud review.`))),
      h("div", { class: "kpi" }, h("dd", {}, "0 EUR"), h("dt", {}, "API cost per claim", tag("measured"), h("span", { class: "note muted" }, "No external API: everything runs locally."))),
      h("div", { class: "kpi" }, h("dd", {}, "< 0.00001 EUR"), h("dt", {}, "Electricity per claim, laptop CPU", tag("assumption"), h("span", { class: "note muted" }, `${num(cpu * 1000, 1)} ms of CPU at ${I.electricity.watts} W and ${I.electricity.eur_per_kwh} EUR per kWh. ${I.electricity.note}`)))),
      h("section", { class: "sec" }, h("h2", {}, "What it would mean for a team"),
        h("p", { class: "lead" }, `If a person needs ${minutes} minutes per claim, then out of 1,000 claims the ${pct(auto)} decided automatically would free about ${num(perThousand)} hours of handling time. The other ${pct(person)} still go to a person: this is a prioritiser and a drafter, not a replacement.`),
        h("p", { class: "fine" }, "Hours freed = 1,000 × automatic share × minutes ÷ 60. The automatic share is measured on held-out claims written by us, so a real portfolio will differ. Reviewing the 56 held-out routes against our own labels: route accuracy ", pct(g.route_accuracy), "; the 3 claims routed wrongly went to fraud review instead of human review: still a person, never an automatic decision.")));
  };
  draw();
  const f = I.public_figure;
  root.append(h("header", { class: "page-head" }, h("div", {}, h("h1", {}, "Business impact"), h("p", { class: "muted" }, "Measured numbers come from the held-out run. Time a person spends is an assumption you can change. Every number says which it is.")), seg), out,
    h("section", { class: "sec" }, h("h2", {}, "Where the 10, 30 and 60 minutes come from"),
      h("blockquote", { class: "figure" }, `“${f.quote}”`), h("p", { class: "muted" }, f.source, ", ", h("a", { href: f.url, rel: "noopener noreferrer", target: "_blank" }, "open source")),
      h("p", { class: "fine" }, f.caveat), I.other_figures.map((o) => h("p", { class: "fine" }, o.text, " ", tag(o.kind), " ", h("span", { class: "muted" }, `(${o.source})`)))));
  return null;
}
