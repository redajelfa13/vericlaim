/* Small native SVG charts (no library): bars, a confusion matrix, a strip plot. Colours are the product tokens. */
import { s, h } from "./ui.js";
const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

export function hbars(rows, { max, width = 620, row = 30, label = 250, fmt = (v) => v, color = "--azure" }) {
  const top = max ?? Math.max(...rows.map((r) => r.value), 1), w = width - label - 70;
  const svg = s("svg", { viewBox: `0 0 ${width} ${rows.length * row + 4}`, class: "chart", role: "img", "aria-label": rows.map((r) => `${r.label} ${fmt(r.value)}`).join(", ") });
  rows.forEach((r, i) => {
    const y = i * row + 2, len = Math.max(2, (r.value / top) * w);
    svg.append(s("text", { x: 0, y: y + 18, class: "ax" }, r.label), s("rect", { x: label, y: y + 6, width: w, height: 12, rx: 6, fill: css("--neutral-soft") }),
      s("rect", { x: label, y: y + 6, width: len, height: 12, rx: 6, fill: css(r.color || color) }), s("text", { x: label + w + 10, y: y + 17, class: "val" }, fmt(r.value)));
  });
  return svg;
}

export function matrix(conf, title) {
  const n = conf.labels.length, cell = 96, pad = 116, svg = s("svg", { viewBox: `0 0 ${pad + n * cell + 8} ${pad + n * cell + 34}`, class: "chart matrix", role: "img",
    "aria-label": `${title}. ` + conf.rows_expected_columns_predicted.map((r, i) => `${conf.labels[i]}: ${r.join(", ")}`).join("; ") });
  const peak = Math.max(...conf.rows_expected_columns_predicted.flat(), 1);
  conf.labels.forEach((l, i) => {
    const name = l.replace(/_/g, " ");
    svg.append(s("text", { x: pad + i * cell + cell / 2, y: pad - 10, class: "ax", "text-anchor": "middle" }, name.replace(" review", "").replace("undetermined", "undeter.")), s("text", { x: pad - 10, y: pad + i * cell + cell / 2 + 4, class: "ax", "text-anchor": "end" }, name));
  });
  conf.rows_expected_columns_predicted.forEach((r, i) => r.forEach((v, j) => {
    const good = i === j, a = v ? 0.12 + 0.88 * (v / peak) : 0;
    svg.append(s("rect", { x: pad + j * cell + 3, y: pad + i * cell + 3, width: cell - 6, height: cell - 6, rx: 10, fill: v ? (good ? css("--azure") : css("--risk")) : css("--neutral-soft"), "fill-opacity": v ? Math.max(a, 0.35) : 1 }),
      s("text", { x: pad + j * cell + cell / 2, y: pad + i * cell + cell / 2 + 6, class: "cellv", "text-anchor": "middle", fill: v ? "#fff" : css("--muted") }, v));
  }));
  svg.append(s("text", { x: pad + (n * cell) / 2, y: pad + n * cell + 26, class: "ax", "text-anchor": "middle" }, "Predicted"), s("text", { x: 14, y: pad + (n * cell) / 2, class: "ax", transform: `rotate(-90 14 ${pad + (n * cell) / 2})`, "text-anchor": "middle" }, "Expected"));
  return svg;
}

/* Strip plot of fraud scores, one lane per ground-truth label; the dashed line is the threshold. */
export function strip(scores, threshold) {
  const lanes = ["high", "low", "unknown"], W = 640, left = 130, right = 20, H = 188, x = (v) => left + v * (W - left - right);
  const svg = s("svg", { viewBox: `0 0 ${W} ${H}`, class: "chart", role: "img", "aria-label": `Fraud scores by expected label, threshold ${threshold.toFixed(2)}` });
  lanes.forEach((l, i) => {
    const y = 18 + i * 50;
    svg.append(s("line", { x1: left, x2: W - right, y1: y + 20, y2: y + 20, stroke: css("--line"), "stroke-width": 1 }), s("text", { x: 0, y: y + 24, class: "ax" }, l === "high" ? "Expected fraud" : l === "low" ? "Expected clean" : "Unknown label"));
    const here = scores.filter((p) => p.label === l), seen = {};
    here.forEach((p) => {
      const key = Math.round(p.score * 50), k = (seen[key] = (seen[key] || 0) + 1) - 1, dy = (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 7;
      svg.append(s("circle", { cx: x(p.score), cy: y + 20 + dy, r: 4.2, fill: css(l === "high" ? "--risk" : l === "low" ? "--azure" : "--muted"), "fill-opacity": 0.8 }, s("title", {}, `${p.claim_id}: ${p.score.toFixed(2)}`)));
    });
  });
  [0, 0.25, 0.5, 0.75, 1].forEach((v) => svg.append(s("text", { x: x(v), y: H - 4, class: "ax", "text-anchor": "middle" }, v.toFixed(2))));
  svg.append(s("line", { x1: x(threshold), x2: x(threshold), y1: 6, y2: H - 18, stroke: css("--ink"), "stroke-width": 1.5, "stroke-dasharray": "5 4" }));
  return svg;
}
