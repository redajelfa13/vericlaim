/* Router: "#/" is the landing story; #/claims, #/claim/ID, #/results, #/rings, #/impact, #/attack are the app. Each page may return a cleanup. */
const screen = document.getElementById("screen");
let leave = null;
let navigation = 0;   // counts route() calls; a page that is still loading when a newer navigation starts must not draw itself
/* Each page gets `alive()`: false once a newer navigation started. A page module is loaded with `await import`, so the check
   comes right after it, before anything is drawn or the breadcrumb is set (fast navigation showed the wrong claim). */
const PAGES = {
  claims: async (id, alive) => { const m = await import("./queue.js"); return alive() ? m.renderQueue(screen) : null; },
  claim: async (id, alive) => { const c = window.VERICLAIM_DATA.claims.find((x) => x.claim_id === id);
    if (!c) { screen.textContent = `No claim ${id} in the data.`; return null; }
    const m = await import("./claim.js"); return alive() ? m.renderClaim(screen, c) : null; },
  results: async (id, alive) => { const m = await import("./results.js"); return alive() ? m.renderResults(screen) : null; },
  rings: async (id, alive) => { const m = await import("./rings.js"); return alive() ? m.renderRings(screen) : null; },
  impact: async (id, alive) => { const m = await import("./impact.js"); return alive() ? m.renderImpact(screen) : null; },
  attack: async (id, alive) => { const m = await import("./attack.js"); return alive() ? m.renderAttack(screen) : null; },
};
/* Ledger tables stack into cards on phones (pages.css): each cell needs its column name as data-label, and the table roles stay
   explicit because display:block on table parts makes some screen readers drop the table. Rows are redrawn by the pages, so watch the screen. */
const labelLedgers = () => document.querySelectorAll("#screen table.ledger").forEach((t) => {
  if ([...t.rows].every((r) => r.hasAttribute("role"))) return;   // labelled already; a redrawn row has no role yet, even when the count is the same
  t.setAttribute("role", "table");
  const names = [...t.tHead.rows[0].cells].map((c) => c.textContent);
  t.tHead.setAttribute("role", "rowgroup"); t.tBodies[0].setAttribute("role", "rowgroup");
  for (const tr of t.rows) { tr.setAttribute("role", "row"); [...tr.cells].forEach((c, i) => { c.setAttribute("role", c.tagName === "TH" ? "columnheader" : "cell"); if (c.tagName === "TD") c.dataset.label = names[i] || ""; }); }
});
new MutationObserver(labelLedgers).observe(screen, { childList: true, subtree: true });
const landing = document.getElementById("landing");
async function route() {
  const mine = ++navigation;
  const alive = () => mine === navigation;
  if (leave) { leave(); leave = null; }
  const [, page = "", id] = location.hash.split("/");
  const home = page === "" || page === "home";           // "#/" and an empty hash open the landing story
  document.body.classList.toggle("on-landing", home); landing.hidden = !home;
  if (home) { window.scrollTo(0, 0); const off = await (await import("./story/story.js")).mountStory(landing);
    if (!alive()) { if (typeof off === "function") off(); return; }   // the user already went elsewhere
    leave = off; return; }
  const name = PAGES[page] ? page : "claims";
  screen.replaceChildren();
  document.querySelectorAll("[data-nav]").forEach((a) => { const on = a.dataset.nav === (name === "claim" ? "claims" : name); on ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"); });
  let done;
  try { done = await PAGES[name](id, alive); }
  catch (e) {   // a page module that fails to load (network, 404) must not leave a blank screen
    if (alive()) { const p = document.createElement("p"); p.className = "muted pad"; p.setAttribute("role", "alert");
      p.textContent = "This page could not be loaded. Reload the page, or open another section from the menu."; screen.replaceChildren(p); }
    return;
  }
  if (!alive()) { if (typeof done === "function") done(); return; }   // a newer navigation owns the screen
  screen.classList.remove("enter"); void screen.offsetWidth; screen.classList.add("enter");   // fade the new page in
  if (typeof done === "function") leave = done;
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", route); route();
