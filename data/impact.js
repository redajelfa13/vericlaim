/* Business-impact inputs that are NOT measured by us. Every entry says where it comes from: a public source, or
   "assumption". The measured numbers (time, routes, cost) come from reports/metrics.json at page load. */
window.VERICLAIM_IMPACT = {
  minutes: [
    { value: 10, label: "Fast, simple claim", kind: "assumption", note: "Our assumption for a clean claim that only needs a check." },
    { value: 30, label: "Typical", kind: "assumption", note: "Our assumption, the low end of the public figure below." },
    { value: 60, label: "Slow, with documents to chase", kind: "assumption", note: "Our assumption, the high end of the public figure below." },
  ],
  public_figure: {
    quote: "Manual processing typically handles 15 to 25 simple claims per day, with each requiring 30 to 60 minutes of staff time.",
    source: "Gennexa, \"AI BPO vs Manual Claims: Which Is Faster?\" (blog, 7 Aug 2026, last updated 5 Nov 2026)",
    url: "https://gennexa.ai/blog/ai-bpo-vs-manual-processing-which-is-faster-for-claims/",
    caveat: "A vendor blog. The sentence has no study behind it, so we use it only to bound our own assumption range, not as a measurement. We found no independent per-claim minutes figure for motor claims.",
  },
  other_figures: [
    { text: "Average property claim cycle time of 32.4 days in 2025 (days from filing to payment, not hands-on minutes).", source: "same Gennexa page, unsourced there", kind: "vendor claim" },
  ],
  electricity: { watts: 30, eur_per_kwh: 0.2, kind: "assumption", note: "A laptop CPU drawing 30 W at 0.20 EUR per kWh. Both numbers are assumptions." },
};
