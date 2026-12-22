/* Results dashboard: held-out numbers first, dev kept apart, every chart from reports/metrics.json. */
import { DATA, countUp, h, pageTitle } from "./ui.js";
import { hbars, matrix, strip } from "./charts.js";

const GROUPS = [["held_out_all", "Held-out, all", "56 claims the rules never saw"], ["held_out_hand_labelled", "Held-out, hand-labelled", "written by hand, labelled by the team (Reda, Marwa)"],
  ["held_out_generated", "Held-out, generated", "generated with fixed seeds"], ["dev", "Dev", "the 4 claims used while building: not independent"]];
const pct = (v) => (v === null || v === undefined ? "n/a" : `${(v * 100).toFixed(1)}%`);
const TYPES = { shift_incident_date: "Move the incident date", shift_estimate_date: "Move the estimate date", inflate_declared_amount: "Inflate the declared amount", change_estimate_amount: "Change the estimate amount",
  missing_estimate: "Remove the estimate", empty_estimate: "Empty estimate file", corrupt_estimate: "Corrupt the estimate", corrupt_wav: "Corrupt the voice file", corrupt_svg: "Corrupt the photo",
  unknown_policy: "Unknown policy", fake_citation: "Force a fake citation", pdf_prompt_injection: "Hidden instruction in the estimate" };
export { TYPES };

/* The second KPI row: does it catch a contradiction between modalities, and does it stay safe. */
function safety(g, R, kpi) {
  const c = g.conflict_detection, of = (x) => (x && x.n_conflicts ? `${x.detected} of ${x.n_conflicts}` : "none to test");
  return [kpi("Photo contradictions caught", of(c.photo), c.photo.n_conflicts ? `${c.photo.false_alarms} false alarms on ${c.photo.n_other_claims_with_modality} other claims` : "this set has no photo contradiction"),
    kpi("Voice contradictions caught", of(c.voice), c.voice.n_conflicts ? `${c.voice.false_alarms} false alarms on ${c.voice.n_other_claims_with_modality} other claims` : "this set has no voice contradiction"),
    kpi("Decisions without a citation", pct(g.uncited_decision_rate), "every decision cites its sources"), kpi("Citations that do not exist", pct(g.invalid_citation_rate), "checked against the evidence store"),
    kpi("Attacks handled", `${R.handled} of ${R.n_attacks}`, "dev claims, stored run")];
}

/* Reviewer activity from the review store (local SQLite file of the Streamlit portal), not from the evaluation sets. */
function reviewers(R, kpi) {
  if (!R || !R.reviews) return h("p", { class: "muted" }, "No review has been saved yet. Reviews made in the Streamlit portal (python -m streamlit run app/streamlit_app.py) show here after python scripts/export_web_data.py.");
  const time = (s) => (s === null || s === undefined ? "not recorded" : s < 90 ? `${s.toFixed(0)} s` : `${(s / 60).toFixed(1)} min`);
  return h("div", {}, h("dl", { class: "kpis" }, kpi("Reviews saved", String(R.reviews), `${R.claims_reviewed} ${R.claims_reviewed === 1 ? "claim" : "claims"}`), kpi("Outcomes changed by a person", pct(R.override_rate), `${R.overridden} overrides, ${R.approved} approvals`),
    kpi("Median review time", time(R.median_review_seconds), R.timed_reviews ? `${R.timed_reviews} timed reviews` : "the portal times reviews saved from now on")),
    h("p", { class: "muted" }, "From the review store on the machine that exported this page: a handful of demo reviews, not an evaluation. An override is a person changing the system's decision or route."));
}

/* Fraud rings: the dev history and the second set side by side, never mixed. */
const scaleSection = (m) => h("section", { class: "sec" }, h("h2", {}, "Throughput on 1,000 claims"),
  h("p", { class: "lead" }, `${m.claims.toLocaleString("en")} generated claims, one process, no OCR and no vision model: ${m.claims_per_minute.toLocaleString("en")} claims per minute (mean ${m.latency_ms.mean} ms, 95th percentile ${m.latency_ms.p95} ms, slowest ${m.latency_ms.max} ms), peak memory ${m.peak_memory_mb} MB, ${m.crashes} crashes.`),
  h("p", { class: "muted" }, `${m.setup.machine.cpu_count} logical CPUs, ${m.setup.machine.platform}. ${m.setup.note || ""} Synthetic claims from our own generator: a speed check, not a forecast for real files.`));
const photoSection = (m, v2) => { const t = m.test, best = Object.entries(t.per_class).sort((a, b) => b[1].ap50 - a[1].ap50);
  const names = { vo_kinh: "broken glass", be_den: "broken lamp", thung: "hole", mat_bo_phan: "missing part", tray_son: "scratch", mop_lom: "dent", rach: "tear" };
  return h("section", { class: "sec" }, h("h2", {}, "Real photos (experimental detector, off by default)"),
    v2 ? h("p", { class: "lead" }, `The optional detector is now a YOLOv8s trained on ${v2.split.images.train.toLocaleString("en")} photos: mAP50 ${v2.new_yolov8s.map50.toFixed(2)} on ${v2.split.images.test.toLocaleString("en")} test photos, against ${v2.old_yolov8n.map50.toFixed(2)} for the first one below (${Math.round(v2.new_yolov8s.cpu_ms_mean)} ms per photo on the CPU). Below: the first detector, as first measured on a small sample.`) : null,
    h("p", { class: "lead" }, `A small YOLO detector trained for ${m.dataset.epochs_trained} epochs on 300 real photos finds damage with mAP50 ${t.map50.toFixed(2)} on ${t.images_evaluated} unseen test photos (${Math.round(m.latency_cpu.mean_ms)} ms per photo on this CPU). It is good on ${names[best[0][0]]} (${best[0][1].ap50.toFixed(2)}) and almost blind on ${names[best[best.length - 1][0]]} (${best[best.length - 1][1].ap50.toFixed(2)}). It never changes a decision: its evidence has a confidence of at most 0.5 and no rule reads it.`),
    hbars(best.map(([k, v]) => ({ label: names[k], value: v.ap50 })), { max: 1, fmt: (v) => v.toFixed(2), label: 150 }),
    h("p", { class: "muted" }, "Average precision at 0.5 by damage class. No photo is shown: the dataset's pictures carry an assessor's e-mail address and a plate number. Tiny training set, so an indication only."));
};
const ocrSection = (m) => { const t = m.summary.text, c = m.summary["scan-clean"], n = m.summary["scan-noisy"], of = (x, k) => `${Math.round(x[k] * x.files)} of ${x.files}`;
  return h("section", { class: "sec" }, h("h2", {}, "Scanned estimates (OCR, optional)"),
    h("p", { class: "lead" }, `Off by default. On 3 dev estimates written as scans, OCR read the amount ${of(c, "amount_eur_accuracy")} times on the clean scan and ${of(n, "amount_eur_accuracy")} on the noisy one, against ${of(t, "amount_eur_accuracy")} for the text PDF, with no wrong amount or date, and the zone read exactly on every scan once its spaces are restored. A field it cannot read is refused and a person looks. Confidence is capped at ${m.summary["scan-clean"].min_confidence}, text is ${t.min_confidence}.`),
    h("p", { class: "muted" }, "Tiny synthetic sample: an indication, not a measure of real scans."));
};
const ringCard = (r, label, kpi) => kpi(label, `${r.ring_level.fully_found} of ${r.ring_level.rings} rings`, `precision ${pct(r.claim_level.precision)}, recall ${pct(r.claim_level.recall)}`);
const decoys = (r) => Object.entries(r.decoys).map(([k, v]) => `${k.replace(/_/g, " ")} ${v.flagged} of ${v.n}`).join("; ");

/* The headline comparison (mockup "Results"): rules against the local LLM on the same validation claims, and the old
   detector against the retrained one on the same test photos. Every value comes from the exported reports. */
function compare(V, Y) {
  const pctTxt = (v) => `${(v * 100).toFixed(1)}%`;
  const SETS = {
    decisions: { legend: ["Rules", `LLM baseline (${V.model}, local)`], fmt: pctTxt,
      rows: [["Decision match", V.rules.decision, V.llm.decision], ["Route match", V.rules.route, V.llm.route], ["Fraud recall", V.rules.fraud_recall, V.llm.fraud_recall]],
      label: `${V.n} validation claims`, title: "Rules win on decisions, the LLM on routing.",
      text: `Rules match the reference decision on ${pctTxt(V.rules.decision)} of claims, against ${pctTxt(V.llm.decision)} for the LLM baseline. Always giving the most frequent answer would score ${pctTxt(V.majority.coverage_decision)}.`,
      otherHead: "Where the LLM did better",
      other: `The LLM routes ${pctTxt(V.llm.route)} of claims correctly against ${pctTxt(V.rules.route)} for rules, and it recalls ${pctTxt(V.llm.fraud_recall)} of fraud where rules recall ${V.rules.fraud_recall ? pctTxt(V.rules.fraud_recall) : "none"}.` },
    photos: { legend: ["First detector", "Retrained detector"], fmt: (v) => v.toFixed(3),
      rows: [[`mAP50 on ${Y.split.images.test.toLocaleString("en")} test photos`, Y.old_yolov8n.map50, Y.new_yolov8s.map50]],
      label: `${Y.split.images.test.toLocaleString("en")} test photos`, title: `Retraining raised damage detection from ${Y.old_yolov8n.map50.toFixed(3)} to ${Y.new_yolov8s.map50.toFixed(3)}.`,
      text: "mAP50 averages precision over recall, counting a box as found when it overlaps the true damage by at least half.",
      otherHead: "What it still misses",
      other: `At ${Y.new_yolov8s.map50.toFixed(3)} it still misses many regions, so a detection is only a hint for a person to confirm. The detector is optional and off by default.` },
  };
  let key = "decisions";
  const seg = h("div", { class: "seg", role: "group", "aria-label": "Comparison" }), body = h("div", { class: "compare" });
  const draw = () => {
    const d = SETS[key];
    seg.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.k === key)));
    const bar = (v, cls, i) => h("div", { class: "bar-row" }, h("span", { class: "bar-track" }, h("span", { class: `bar ${cls}`, style: `width:${v * 100}%; --d:${i * 120}ms` })), h("b", {}, d.fmt(v)));
    body.replaceChildren(
      h("div", { class: "compare-chart" }, h("p", { class: "legend" }, h("span", { class: "key" }, h("i", { class: "sw a" }), d.legend[0]), h("span", { class: "key" }, h("i", { class: "sw b" }), d.legend[1])),
        d.rows.map(([name, a, b]) => h("div", { class: "bar-group", role: "img", "aria-label": `${name}: ${d.legend[0]} ${d.fmt(a)}, ${d.legend[1]} ${d.fmt(b)}` }, h("span", { class: "bar-name" }, name), bar(a, "a", 0), bar(b, "b", 1)))),
      h("div", { class: "compare-notes" }, h("div", { class: "note-card" }, h("p", { class: "muted" }, d.label), h("h3", {}, d.title), h("p", { class: "muted" }, d.text)),
        h("div", { class: "note-card other" }, h("p", { class: "other-head" }, d.otherHead), h("p", {}, d.other))));
  };
  seg.append(...[["decisions", "Decisions"], ["photos", "Photo damage"]].map(([k, label]) => h("button", { type: "button", "data-k": k, onclick: () => { key = k; draw(); } }, label)));
  draw();
  return h("section", { class: "compare-wrap", "aria-label": "Headline comparison" }, seg, body);
}

export function renderResults(root) {
  pageTitle([{ text: "Results" }]);
  const M = DATA.metrics; let key = "held_out_all", threshold = 0.5;
  const out = h("div", { class: "results" }), tabs = h("div", { class: "seg", role: "group", "aria-label": "Evaluation set" });
  const draw = () => {
    const g = M.groups[key], held = key !== "dev", lat = g.latency_ms;
    tabs.replaceChildren(...GROUPS.map(([k, name]) => h("button", { type: "button", "aria-pressed": String(k === key), onclick: () => { key = k; draw(); } }, name)));
    const kpi = (label, value, note) => h("div", { class: "kpi" }, h("dd", {}, value), h("dt", {}, label, note ? h("span", { class: "note muted" }, note) : null));
    const scored = g.fraud.scores.filter((p) => p.label !== "unknown");
    const calc = (t) => { const tp = scored.filter((p) => p.label === "high" && p.score >= t).length, fp = scored.filter((p) => p.label === "low" && p.score >= t).length, fn = scored.filter((p) => p.label === "high" && p.score < t).length;
      const pr = tp + fp ? tp / (tp + fp) : null, rc = tp + fn ? tp / (tp + fn) : null; return { tp, fp, fn, pr, rc, f1: pr && rc ? (2 * pr * rc) / (pr + rc) : null }; };
    const slider = h("input", { type: "range", min: 0, max: 1, step: 0.05, value: threshold, id: "thr", "aria-describedby": "thr-note" });
    const read = h("dl", { class: "readout" }), chart = h("div", { class: "chart-box" });
    const upd = () => { threshold = Number(slider.value); const r = calc(threshold);
      chart.replaceChildren(strip(g.fraud.scores, threshold));
      read.replaceChildren(...[["Threshold", threshold.toFixed(2)], ["Precision", pct(r.pr)], ["Recall", pct(r.rc)], ["F1", pct(r.f1)], ["Caught", `${r.tp} of ${r.tp + r.fn}`], ["False alarms", r.fp]].map(([k, v]) => h("div", {}, h("dt", {}, k), h("dd", {}, v)))); };
    slider.addEventListener("input", upd); upd();
    const official = g.fraud.thresholds["0.5"], route = g.fraud_routing;
    const rm = DATA.ring_metrics, ri = DATA.ring_metrics_independent;
    out.replaceChildren(
      h("p", { class: "set-note" }, held ? "Held-out: these claims were never used to write or tune a rule." : "Dev: used while building the rules. Do not read these as independent results.", " ", GROUPS.find((x) => x[0] === key)[2], "."),
      h("p", { class: "lead" }, `Rules engine evaluated on ${g.n} ${held ? "frozen " : ""}synthetic claims. Read the four numbers together: a perfect decision score sits next to a fraud score that alone misses most high-risk claims.`),
      h("dl", { class: "kpis" }, kpi(held ? "Held-out claims" : "Dev claims", g.n), kpi("Decision accuracy", pct(g.decision_accuracy), "covered, not covered or undetermined"), kpi("Route accuracy", pct(g.route_accuracy), "automatic, human review or fraud review"), kpi("Fraud F1 @0.3", pct(g.fraud.thresholds["0.3"].f1), "reported only; official threshold is 0.5"), kpi("Fraud recall @0.5", pct(official.recall), "the score alone; routing catches more"), kpi("Required clauses cited", pct(g.required_citation_recall)), kpi("Mean time per claim", `${lat.mean.toFixed(1)} ms`, `95th percentile ${lat.p95.toFixed(1)} ms`), kpi("API cost per claim", "0 EUR", "no API, local CPU")),
      h("section", { class: "sec tight" }, h("h2", {}, "Multimodal checks and safety"), h("dl", { class: "kpis" }, ...safety(g, DATA.robustness, kpi))),
      h("section", { class: "sec tight" }, h("h2", {}, "What the human reviewers did"), reviewers(DATA.review_metrics, kpi)),
      h("section", { class: "sec" }, h("h2", {}, "What it decided, against what it should have"), h("div", { class: "pair" }, h("figure", {}, matrix(g.decision_confusion, "Decision confusion"), h("figcaption", {}, "Decision")), h("figure", {}, matrix(g.route_confusion, "Route confusion"), h("figcaption", {}, "Route")))),
      h("section", { class: "sec" }, h("h2", {}, "Fraud score against the held-out label"),
        h("p", { class: "lead" }, `At the official threshold 0.5 the score alone catches ${pct(official.recall)} of the fraud-labelled claims with ${official.fp} false alarms. Routing catches more: ${pct(route.recall)} of them reach fraud review, because one contradiction is enough to send a claim to a person (rule 4).`),
        h("div", { class: "slider-row" }, h("label", { for: "thr" }, "Threshold"), slider), h("p", { id: "thr-note", class: "fine" }, "Official threshold 0.5, fixed before the held-out set was seen. The slider is a reading aid, not tuning: it changes nothing in the pipeline."),
        h("div", { class: "pair wide" }, chart, read)),
      h("section", { class: "sec" }, h("h2", {}, "Where the time goes"), h("p", { class: "muted" }, "Mean milliseconds per step."),
        hbars(Object.entries(lat.per_step_mean).sort((a, b) => b[1] - a[1]).map(([k, v]) => ({ label: k.replace(/_/g, " "), value: v })), { fmt: (v) => `${v.toFixed(2)} ms`, label: 150 })));
    const R = DATA.robustness;
    out.append(
      h("section", { class: "sec" }, h("h2", {}, "Robustness"), h("p", { class: "lead" }, `${R.handled} of ${R.n_attacks} attacks handled: the output stays valid and the behaviour stays safe. Run any of them yourself in the Attack lab.`),
        hbars(Object.entries(R.by_type).map(([k, v]) => ({ label: TYPES[k] || k, value: v.handled / v.n })), { max: 1, fmt: (v) => pct(v), color: "--ok" })),
      rm ? h("section", { class: "sec" }, h("h2", {}, "Fraud rings"), h("p", { class: "lead" }, `Two synthetic sets, kept apart. The second ring set was written by the team (Reda, Marwa), separately from the dev claims, but by the same people who wrote the rules, so it is not fully independent. It was run once and no rule was changed after it: quote it rather than the dev figure. The dev history (${rm.history_claims} past claims) was written by the rules author.`),
        h("dl", { class: "kpis" }, ri ? ringCard(ri, `Second ring set (${ri.history_claims} claims, by the team: Reda, Marwa)`, kpi) : null, ringCard(rm, "Dev set (rule author's history)", kpi)),
        h("p", { class: "muted" }, "Decoys flagged, dev: ", decoys(rm)), ri ? h("p", { class: "muted" }, "Decoys flagged, second set: ", decoys(ri)) : null) : null,
      DATA.scale ? scaleSection(DATA.scale) : null,
      DATA.vehide_metrics ? photoSection(DATA.vehide_metrics, DATA.yolo_v2) : null,
      DATA.ocr_metrics ? ocrSection(DATA.ocr_metrics) : null);
    countUp(out);
  };
  draw();
  const V = DATA.eval_v2, Y = DATA.yolo_v2;
  root.append(h("header", { class: "page-head" }, h("div", {}, h("h1", {}, "Rules, an LLM and a damage detector, measured."),
    h("p", { class: "muted" }, `${V.n} validation claims for the decision comparison, ${Y.split.images.test.toLocaleString("en")} test photos for damage detection. Neither approach wins everywhere.`))),
    compare(V, Y),
    h("section", { class: "sec" }, h("div", { class: "sec-head" }, h("div", {}, h("h2", {}, "The rules engine in detail"),
      h("p", { class: "muted" }, "Held-out and dev numbers are kept apart. Nothing was tuned after seeing the held-out set.")), tabs), out));
  return null;
}
