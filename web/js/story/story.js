/* The landing page: a scroll story on the demo claim of the fraud-ring case (CLM-DEMO-RING).
   Every value on screen is read from window.VERICLAIM_DATA (the exported pipeline results); nothing is typed in here
   except wording. One fixed WebGL stage, one scrubbed GSAP timeline, one list of DOM cards. With prefers-reduced-motion
   the same facts are shown as a static page. */
import * as THREE from "three";
import { createStage, loadCar } from "./hero.js";

const DEMO = "CLM-DEMO-RING";
const NAMED = ["front", "rear", "left", "right"];
const TYPE_NAME = { bank_account: "bank account", phone: "phone", plate: "plate", witness: "witness", address: "address" };
/* the same source colours as the claim desk (tokens.css --src-*) and the 3D car */
const COLOR = { form: 0x8fb0ff, photo: 0xff8fa3, voice: 0x2dd4bf, estimate: 0xf5b94a };
const CSS_COLOR = { form: "#8fb0ff", photo: "#ff8fa3", voice: "#2dd4bf", estimate: "#f5b94a" };
const RISK = 0xff7a7a;

const el = (tag, attrs = {}, ...kids) => {
  const n = tag === "svg" || tag === "line" ? document.createElementNS("http://www.w3.org/2000/svg", tag) : document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) { if (v === false || v == null) continue; k === "class" ? n.setAttribute("class", v) : n.setAttribute(k, v === true ? "" : v); }
  n.append(...kids.flat().filter((x) => x != null)); return n;
};
const loadScript = (src) => new Promise((ok, no) => { if (document.querySelector(`script[data-src="${src}"]`)) return ok(); const s = el("script", { src, "data-src": src }); s.onload = ok; s.onerror = () => no(new Error(src)); document.head.append(s); });
const pct = (v) => `${(v * 100).toFixed(v === 1 || v === 0 ? 0 : 1)}%`;
const sidesText = (sides) => { const w = (sides || []).filter((x) => NAMED.includes(x)); const lat = w.filter((x) => x === "left" || x === "right"), lon = w.filter((x) => x === "front" || x === "rear");
  return w.length ? [...lon, ...lat].join("-") : "no side"; };

/** The facts of the story, all from the exported data. */
export function storyFacts() {
  const D = window.VERICLAIM_DATA, c = D.claims.find((x) => x.claim_id === DEMO);
  const ev = (id) => c.evidence_store.evidences.find((e) => e.evidence_id === id);
  const g = D.metrics.groups.held_out_all, R = D.robustness, z = c.zones, net = c.network;
  const types = new Set(net.edges.flatMap((e) => e.types));
  return {
    n: g.n, claim: c, id: DEMO, score: c.decision.fraud_score, route: c.decision.route, rule: c.rule,
    sources: {
      form: { sides: z.declared.sides, amount: ev("ev-form-amount")?.attributes.amount_eur, text: ev("ev-form-description")?.attributes.description },
      photo: { sides: z.photos[0].sides, file: c.media.photos[0].file },
      voice: { sides: z.voice.sides, quote: c.media.voice.transcript, note: c.media.voice.note },
      estimate: { sides: z.estimate.sides, amount: ev("ev-pdf-estimate-amount")?.attributes.amount_eur, zone: ev("ev-pdf-estimate-zone")?.attributes.zone },
    },
    past: net.nodes.filter((n) => !n.focus).map((n) => n.id), edges: net.edges, shared: [...types].map((t) => TYPE_NAME[t] || t),
    v2: D.eval_v2, yolo: D.yolo_v2,
  };
}

/* the v2 results side by side: whichever system did better on a row is marked, in words as well as colour */
function versus(v2) {
  const rows = [["decision", "decisions correct", `always the most frequent answer: ${pct(v2.majority.coverage_decision)}`],
    ["route", "routes correct", `always the most frequent route: ${pct(v2.majority.route)}`],
    ["fraud_recall", "fraud recall @0.5", "share of the high-risk claims found by the score"]];
  const cell = (mine, other) => el("td", mine > other ? { class: "best" } : {}, el("b", {}, pct(mine)), ...(mine > other ? [el("small", {}, "better")] : []));
  return el("table", { class: "s-vs" }, el("thead", {}, el("tr", {}, el("td", {}), el("th", { scope: "col" }, "Rules engine"), el("th", { scope: "col" }, "Local LLM"))),
    el("tbody", {}, ...rows.map(([k, label, note]) => el("tr", {}, el("th", { scope: "row" }, el("span", {}, label), el("small", {}, note)), cell(v2.rules[k], v2.llm[k]), cell(v2.llm[k], v2.rules[k])))));
}

function cardsFor(F) {
  const S = F.sources, money = (v) => (v == null ? "" : `${Number(v).toLocaleString("en-GB")} EUR`);
  return [
    { key: "form", title: "Claim form", head: `Hit on the ${sidesText(S.form.sides)} side`, line: S.form.amount != null ? `Declared ${money(S.form.amount)}` : "Declared by the customer" },
    { key: "photo", title: "Photo", head: `Damage at the ${sidesText(S.photo.sides)}`, line: "Synthetic drawing: damage measured from the shapes, side read from the drawing's caption. Real photos: optional experimental YOLO detector (mAP50 0.47 on test photos), off by default.", img: `data/${S.photo.file}` },
    { key: "voice", title: "Voice statement", head: `Says the ${sidesText(S.voice.sides)} side`, line: `"${S.voice.quote.split(". ")[0].replace(/^On [^,]*? \d{4} /, "")}." ${S.voice.note}` },
    { key: "estimate", title: "Repair estimate", head: `Repair at the ${sidesText(S.estimate.sides)}`, line: `${money(S.estimate.amount)} · ${S.estimate.zone}` },
  ];
}

export async function mountStory(root) {
  const F = storyFacts(), reduced = matchMedia("(prefers-reduced-motion: reduce)").matches, cards = cardsFor(F);
  root.replaceChildren();
  const stageHost = el("div", { class: "s-stage", "aria-hidden": "true" });
  const svg = el("svg", { class: "s-lines", "aria-hidden": "true" });
  const cardEls = cards.map((c) => el("article", { class: "s-card", "data-src": c.key, style: `--c:${CSS_COLOR[c.key]}` },
    c.img ? el("img", { src: c.img, alt: "", width: 120, height: 90 }) : null, el("h3", {}, c.title), el("p", { class: "s-head" }, c.head), el("p", { class: "s-sub" }, c.line)));
  const tagEls = F.past.map((id) => el("span", { class: "s-tag" }, id));
  const score = el("div", { class: "s-score", "aria-live": "off" }, el("b", { class: "s-num" }, "0.00"), el("span", {}, "fraud score"), el("i", { class: "s-bar" }, el("u", {}), el("em", {}, "0.5")));
  const stamp = el("div", { class: "s-stamp", role: "img", "aria-label": "Fraud review" }, el("b", {}, "Fraud review"), el("span", {}, "Sent to a person. Never an automatic accusation."));
  const caps = [
    ["s-cap c2", "Four sources, one claim", "The form, the photo, the voice statement and the repair estimate each say where the car was hit."],
    ["s-cap c3", "They do not agree", `The form says ${sidesText(F.sources.form.sides)}. The photo, the voice and the estimate say ${sidesText(F.sources.voice.sides)}.`],
    ["s-cap c4", "The same details, again", `This claim shares a ${F.shared.join(" and a ")} with ${F.past.length} past claims, all linked to each other.`],
    ["s-cap c5", "A score, not a verdict", "Contradictions and the ring raise the fraud score. A score above 0.5 goes to a person."],
    ["s-cap c6", "A person decides", `Rule ${F.rule.id} sends it to fraud review. Every step can be traced to its source.`],
  ].map(([cls, h, p]) => el("div", { class: cls }, el("h2", {}, h), el("p", {}, p)));
  const hero = el("section", { class: "s-hero", id: "hero" }, el("h1", {}, "Every decision, traced to its proof."), el("p", {}, "VeriClaim reads the claim form, the photo, the voice statement and the repair estimate, then drafts a decision that cites each source. A person makes the final call."),
    el("div", { class: "s-ctas" }, el("a", { class: "s-btn primary", href: "#/claims" }, "Open the claims desk"), el("a", { class: "s-btn", href: "#/attack" }, "Try the attack lab")));
  const hint = el("div", { class: "s-hint" }, "Scroll");   // not inside the hero: the hero is animated, and a transform would stop "fixed" from meaning the viewport
  const end = el("section", { class: "s-end" }, el("p", { class: "s-fine s-kpi-title" }, `Rules engine evaluated on ${F.v2.n} new synthetic claims, against a small local LLM (${F.v2.model})`),
    versus(F.v2), el("p", { class: "s-fine s-note" }, `Real-photo detector (optional, off by default), new against old, no LLM involved: mAP50 ${F.yolo.new_yolov8s.map50.toFixed(3)}, up from ${F.yolo.old_yolov8n.map50.toFixed(3)}.`),
    el("a", { class: "s-btn primary", href: "#/claims" }, "Open the claims desk"),
    el("p", { class: "s-fine" }, "Prototype with synthetic data. Every decision is a draft for a human to review."));
  const nav = el("nav", { class: "s-nav", "aria-label": "Main" }, el("b", {}, "VeriClaim"),
    el("span", { class: "s-links" }, ...[["claims", "Claims"], ["rings", "Rings"], ["results", "Results"], ["impact", "Impact"], ["attack", "Attack lab"]].map(([k, t]) => el("a", { href: `#/${k}` }, t))),
    el("a", { class: "s-open", href: "#/claims" }, "Open the claims desk"));
  const track = el("div", { class: "s-track" });
  root.append(nav, stageHost, svg, el("div", { class: "s-layer" }, hero, hint, ...caps, el("div", { class: "s-cards" }, ...cardEls), ...tagEls, score, stamp, end), track);
  root.classList.toggle("is-static", reduced); root.classList.remove("is-ready");

  const stage = createStage(stageHost); await loadCar(stage); const rig = rigCar(stage);
  const state = { ang: 0.2, cam: new THREE.Vector3(-6.4, 1.9, 7.6), look: new THREE.Vector3(0, 0.5, 0), drop: 0.3, mark: 0, ring: 0, tags: 1, dim: 1 };
  const markers = buildMarkers(stage, rig, F), ring = buildRing(stage, rig, F);
  stage.dropY = state.drop; stage.resize();
  const project = (v) => { const p = v.clone().project(stage.camera); const r = stageHost.getBoundingClientRect(); return [(p.x + 1) / 2 * r.width, (1 - p.y) / 2 * r.height]; };
  const lines = markers.list.map((m) => { const l = el("line", { stroke: CSS_COLOR[m.key], "stroke-width": 1.5, opacity: 0 }); svg.append(l); return l; });

  function frame() {
    stage.pivot.rotation.y = state.ang; stage.camera.position.copy(state.cam); stage.camera.lookAt(state.look);
    if (stage.dropY !== state.drop) { stage.dropY = state.drop; stage.resize(); }
    stage.renderer.toneMappingExposure = 1.05 * state.dim; markers.group.visible = state.mark > 0.01; markers.update(state.mark);
    ring.update(state.ring); stage.camera.updateMatrixWorld(); stage.scene.updateMatrixWorld(true);
    const sr = svg.getBoundingClientRect();
    markers.list.forEach((m, i) => { const [x, y] = project(m.anchor), card = cardEls[cards.findIndex((c) => c.key === m.key)].getBoundingClientRect(), a = state.mark;
      const cx = card.left - sr.left + card.width / 2, cy = card.top - sr.top + (y > card.top - sr.top + card.height / 2 ? card.height : 0);
      lines[i].setAttribute("x1", cx); lines[i].setAttribute("y1", cy); lines[i].setAttribute("x2", x); lines[i].setAttribute("y2", y); lines[i].setAttribute("opacity", (a * 0.85).toFixed(3)); });
    const tr = stageHost.getBoundingClientRect();
    ring.nodes.forEach((n, i) => { const [x, y] = project(n.mesh.position.clone().applyMatrix4(stage.pivot.matrixWorld)); const half = (tagEls[i].offsetWidth || 90) / 2 + 8; tagEls[i].style.transform = `translate(${Math.min(Math.max(x, half), innerWidth - half).toFixed(1)}px, ${(innerWidth < 760 ? Math.min(Math.max(y - 26, 190), innerHeight - 24) : y - 26).toFixed(1)}px) translate(-50%, -100%)`; tagEls[i].style.opacity = Math.max(0, state.ring * 1.4 - 0.4) * state.tags; });   // tags leave before the score scene: they sat on its caption and on the score label
    stage.renderer.render(stage.scene, stage.camera);
  }
  let alive = true, tl = null, lenis = null, onResize = () => frame();
  if (reduced) { buildStatic(); frame(); addEventListener("resize", onResize); window.__story = { ready: true, reduced: true }; return () => { alive = false; removeEventListener("resize", onResize); stage.renderer.dispose(); root.replaceChildren(); }; }

  await Promise.all([loadScript("vendor/gsap/gsap.min.js"), loadScript("vendor/gsap/ScrollTrigger.min.js"), loadScript("vendor/gsap/lenis.min.js")]);
  const { gsap, ScrollTrigger, Lenis } = window; gsap.registerPlugin(ScrollTrigger);
  lenis = new Lenis({ lerp: 0.1 }); lenis.on("scroll", ScrollTrigger.update); gsap.ticker.add((t) => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
  const from = { form: { x: 0, y: -380 }, photo: { x: -520, y: 300 }, voice: { x: 0, y: 380 }, estimate: { x: 520, y: 300 } };
  gsap.set(cardEls, { autoAlpha: 0 }); gsap.set(caps, { autoAlpha: 0, y: 24 }); gsap.set([score, stamp, end], { autoAlpha: 0 }); gsap.set(tagEls, { opacity: 0 });
  root.classList.add("is-ready");   // the CSS hid these layers until now: without it they all show at once while the car loads
  tl = gsap.timeline({ defaults: { ease: "power2.inOut" }, scrollTrigger: { trigger: track, start: "top top", end: "bottom bottom", scrub: 0.6 } });
  const at = (t) => t;
  // 1 hero -> 2 documents arrive
  tl.to(hero, { autoAlpha: 0, y: -60, duration: 0.5 }, at(0.35))
    .to(hint, { autoAlpha: 0, duration: 0.3 }, at(0.35))
    .to(state.cam, { x: -5.2, y: 3.6, z: 8.4, duration: 1 }, at(0.4)).to(state, { drop: 0.02, ang: 0.7, duration: 1 }, at(0.4))
    .to(caps[0], { autoAlpha: 1, y: 0, duration: 0.4 }, at(1.0));
  cardEls.forEach((c, i) => tl.fromTo(c, { x: from[cards[i].key].x, y: from[cards[i].key].y, scale: 0.7, autoAlpha: 0, rotate: i % 2 ? 6 : -6 }, { x: 0, y: 0, scale: 1, autoAlpha: 1, rotate: 0, duration: 0.7, ease: "back.out(1.2)" }, at(1.1 + i * 0.15)));
  // 3 contradictions
  tl.to(caps[0], { autoAlpha: 0, y: -20, duration: 0.3 }, at(2.0))
    .to(state.cam, { x: 0, y: 12, z: 4.2, duration: 1 }, at(2.0)).to(state.look, { x: 0, y: 0, z: 0, duration: 1 }, at(2.0)).to(state, { ang: 0, drop: 0, duration: 1 }, at(2.0))
    .to(state, { mark: 1, duration: 0.7 }, at(2.4)).to(caps[1], { autoAlpha: 1, y: 0, duration: 0.4 }, at(2.5));
  // 4 ring
  tl.to(caps[1], { autoAlpha: 0, y: -20, duration: 0.3 }, at(3.0)).to(cardEls, { autoAlpha: 0.0, duration: 0.4 }, at(3.0)).to(state, { mark: 0.0, duration: 0.5 }, at(3.0))
    .to(state.cam, { x: 0, y: 8.4, z: 12.8, duration: 1 }, at(3.0)).to(state.look, { y: 0.5, duration: 1 }, at(3.0))
    .to(state, { ring: 1, duration: 1.1 }, at(3.1)).to(caps[2], { autoAlpha: 1, y: 0, duration: 0.4 }, at(3.5));
  // 5 score
  tl.to(state, { tags: 0, duration: 0.3 }, at(3.95));
  tl.to(caps[2], { autoAlpha: 0, y: -20, duration: 0.3 }, at(4.0)).to(caps[3], { autoAlpha: 1, y: 0, duration: 0.4 }, at(4.2)).to(score, { autoAlpha: 1, duration: 0.3 }, at(4.2));
  const counter = { v: 0 }, num = score.querySelector(".s-num"), fill = score.querySelector("u");
  tl.to(counter, { v: F.score, duration: 0.7, ease: "power1.out", onUpdate: () => { num.textContent = counter.v.toFixed(2); fill.style.transform = `scaleX(${counter.v})`; } }, at(4.25))
    .to(state, { ang: 1.6, duration: 1.2 }, at(4.0));
  // 6 stamp
  tl.to(caps[3], { autoAlpha: 0, y: -20, duration: 0.3 }, at(5.0)).to(caps[4], { autoAlpha: 1, y: 0, duration: 0.4 }, at(5.5))
  tl.fromTo(stamp, { autoAlpha: 0, scale: 2.6, rotate: -14 }, { autoAlpha: 1, scale: 1, rotate: -6, duration: 0.35, ease: "power4.in" }, at(5.25))
;
  // 7 numbers and entry
  tl.to([caps[4], score], { autoAlpha: 0, duration: 0.3 }, at(6.0)).to(stamp, { autoAlpha: 0, scale: 0.9, duration: 0.3 }, at(6.0)).to(state, { dim: 0.28, ring: 0, duration: 0.8 }, at(6.0))
    .to(state.cam, { x: -2, y: 2.2, z: 11, duration: 1 }, at(6.0)).to(state.look, { y: -0.6, duration: 1 }, at(6.0)).to(end, { autoAlpha: 1, duration: 0.4 }, at(6.25));
  tl.set({}, {}, 7);
  function tick() { if (!alive) return; frame(); requestAnimationFrame(tick); } tick();
  stage.key.intensity = 70;
  window.__story = { ready: true, reduced: false, tl, duration: () => track.offsetHeight - innerHeight };
  return () => { alive = false; tl?.scrollTrigger?.kill(); tl?.kill(); lenis?.destroy(); stage.renderer.dispose(); root.replaceChildren(); };

  /* reduced motion: the same facts on a static page, final values, no scroll animation */
  function buildStatic() {
    root.classList.add("is-static"); score.querySelector(".s-num").textContent = F.score.toFixed(2); score.querySelector("u").style.transform = `scaleX(${F.score})`;
    state.mark = 0; state.ring = 0; /* the hero view stays: the facts below are text */
  }

  /* the car's own frame: forward and left, measured from its wheels, so "left" means the car's left */
  function rigCar(st) {
    const box = new THREE.Box3().setFromObject(st.car), size = box.getSize(new THREE.Vector3()), find = (n) => { let o; st.car.traverse((x) => { if (x.name === n) o = x; }); return new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3()); };
    const fl = find("WheelFrontL"), fr = find("WheelFrontR"), rl = find("WheelRearL"), rr = find("WheelRearR");
    const fwd = fl.clone().add(fr).multiplyScalar(0.5).sub(rl.clone().add(rr).multiplyScalar(0.5)); fwd.y = 0; fwd.normalize();
    const left = fl.clone().sub(fr); left.y = 0; left.normalize();
    st.car.parent.rotation.y = 0; const ang = Math.atan2(-fwd.z, fwd.x); st.car.rotation.y = ang; if (st.mirror) { st.mirror.rotation.y = ang; st.mirror.position.set(st.car.position.x, -st.car.position.y, st.car.position.z); }       // forward -> +x
    st.pivot.updateMatrixWorld(true); const l2 = left.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), ang);
    return { half: new THREE.Vector2(size.x, size.z).multiplyScalar(0.5), length: Math.max(size.x, size.z), width: Math.min(size.x, size.z), height: size.y, leftZ: Math.sign(l2.z) || -1 };
  }
}

/* markers on the car: one glowing disc per source, at the side that source names */
function buildMarkers(stage, rig, F) {
  const group = new THREE.Group(); stage.pivot.add(group); const list = [], tex = glowTexture();
  const place = (sides, lift, spread) => { const lat = (sides || []).includes("left") ? rig.leftZ : (sides || []).includes("right") ? -rig.leftZ : 0;
    const lon = (sides || []).includes("front") ? 1 : (sides || []).includes("rear") ? -1 : 0;
    return new THREE.Vector3(lon * rig.length * 0.27 + spread, rig.height * lift, lat * rig.width * 0.46); };
  const spec = { form: [0.5, 0], photo: [0.62, 0.0], voice: [0.5, -0.45], estimate: [0.62, 0.45] };
  for (const key of Object.keys(spec)) {
    const [lift, spread] = spec[key], p = place(F.sources[key].sides, lift, spread);
    const core = new THREE.Mesh(new THREE.SphereGeometry(0.14, 24, 16), new THREE.MeshBasicMaterial({ color: COLOR[key], transparent: true, depthTest: false }));
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: COLOR[key], transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, depthTest: false }));
    core.position.copy(p); halo.position.copy(p); core.renderOrder = halo.renderOrder = 10; halo.scale.setScalar(1.3); group.add(core, halo); list.push({ key, core, halo, anchor: p.clone().applyMatrix4(stage.pivot.matrixWorld) });
  }
  return { group, list, update(a) { stage.pivot.updateMatrixWorld(true); const t = performance.now() / 1000;
    list.forEach((m, i) => { m.anchor.copy(m.core.position).applyMatrix4(stage.pivot.matrixWorld); m.core.material.opacity = a; m.halo.material.opacity = a * (0.55 + 0.25 * Math.sin(t * 2.4 + i)); m.halo.scale.setScalar(1.15 + 0.2 * Math.sin(t * 2.4 + i)); }); } };
}

/* the ring: the past claims fly in from far away and settle on a circle around the claim, joined by lines */
function buildRing(stage, rig, F) {
  const group = new THREE.Group(); stage.pivot.add(group); const R = rig.length * 0.95, y = rig.height * 1.3, n = F.past.length;
  const mat = (c, o = 1) => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o });
  const focus = new THREE.Mesh(new THREE.SphereGeometry(0.2, 24, 16), mat(RISK)); focus.position.set(0, y, 0); group.add(focus);
  const nodes = F.past.map((id, i) => { const a = (i / n) * Math.PI * 2 + 0.5, home = new THREE.Vector3(Math.cos(a) * R, y, Math.sin(a) * R), rnd = (k) => Math.sin(i * 12.9898 + k * 78.233) * 43758.5453 % 1;
    const far = new THREE.Vector3(Math.cos(a) * 26 + rnd(1) * 6, y + 6 + rnd(2) * 6, Math.sin(a) * 26 + rnd(3) * 6), mesh = new THREE.Mesh(new THREE.SphereGeometry(0.2, 24, 16), mat(0xffa3a3)); group.add(mesh); return { id, home, far, mesh }; });
  const ids = [F.id, ...F.past], pos = (id) => (id === F.id ? focus.position : nodes[F.past.indexOf(id)].mesh.position);
  const geo = new THREE.BufferGeometry(), lines = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: RISK, transparent: true, opacity: 0 })); group.add(lines);
  const torus = new THREE.Mesh(new THREE.TorusGeometry(R, 0.02, 8, 160), mat(RISK, 0)); torus.rotation.x = Math.PI / 2; torus.position.y = y; group.add(torus);
  group.visible = false;
  return { nodes, update(a) { group.visible = a > 0.01; const e = a * a * (3 - 2 * a);
    nodes.forEach((o) => { o.mesh.position.lerpVectors(o.far, o.home, e); o.mesh.material.opacity = Math.min(1, a * 2); }); focus.material.opacity = Math.min(1, a * 3);
    const pts = []; F.edges.forEach((ed) => { pts.push(...pos(ed.a).toArray(), ...pos(ed.b).toArray()); }); geo.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
    lines.material.opacity = Math.max(0, (a - 0.6) * 2.2); torus.material.opacity = Math.max(0, (a - 0.7) * 1.6); } };
}

function glowTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), r = g.createRadialGradient(64, 64, 2, 64, 64, 64);
  r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.35, "rgba(255,255,255,0.35)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}
