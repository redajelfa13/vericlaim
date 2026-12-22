/* Fraud-ring explorer: the 200 past claims plus the demo claim in 3D. Each ring sits in a glowing volume with its
   shared identifiers written on it; pick one and the camera flies there, its members are named and everything else
   dims. Garages are hubs (context only). Positions are precomputed (seeded) by scripts/export_network.py. */
import * as THREE from "three";
import { OrbitControls } from "three/addons/OrbitControls.js";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { h, pageTitle } from "./ui.js";

const NET = window.VERICLAIM_NETWORK;
const TYPE_NAME = { bank_account: "bank account", phone: "phone", plate: "plate", witness: "witness", address: "address" };
const reduce = () => window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const typesText = (ts) => ts.map((t) => TYPE_NAME[t]).join(" + ");
const SHORT = { couple: "Couple", household: "Household", single_trio: "Trio", single_pairs: "Pair", busy_garage: "Garage" };
const ringName = (k) => k.replace("RING-", "Ring ");

/* The identifier types every pair of a group shares. */
function sharedTypes(ids) {
  const set = new Set(ids), edges = NET.edges.filter((e) => e.kind === "ring" && set.has(e.a) && set.has(e.b));
  return edges.length ? edges.map((e) => e.types).reduce((a, b) => a.filter((x) => b.includes(x))) : [];
}

/* the page title names what the found rings really share, e.g. "a bank account, a phone or a plate" */
const title = () => { const kinds = [...new Set(Object.values(NET.rings).flatMap(sharedTypes))].map((x) => `a ${TYPE_NAME[x]}`);
  return `Claims that share ${kinds.length > 1 ? `${kinds.slice(0, -1).join(", ")} or ${kinds[kinds.length - 1]}` : kinds[0]}.`; };

export async function renderRings(root) {
  pageTitle([{ text: "Rings" }]);
  const byId = new Map(NET.nodes.map((n) => [n.id, n])), links = new Map(NET.nodes.map((n) => [n.id, []]));
  NET.edges.forEach((e) => { links.get(e.a).push(e); links.get(e.b).push(e); });
  let three = null, active = null;
  const panel = h("aside", { class: "ring-panel", "aria-live": "polite", "aria-label": "Selected ring" }), stage = h("div", { class: "ring-stage" });
  const members = (ids) => h("ul", { class: "ring-list" }, ids.map((id) => h("li", {}, h("button", { type: "button", class: "mono linkbtn", onclick: () => pickClaim(id) }, id), h("span", { class: "muted" }, byId.get(id).focus ? "demo claim" : `filed ${byId.get(id).date}`))));
  const showRing = (name) => {
    active = name; const ids = NET.rings[name], ts = sharedTypes(ids);
    panel.replaceChildren(h("h2", {}, ringName(name)), h("p", { class: "flag on" }, "Ring indicator"),
      h("p", {}, `${ids.length} claims. Every pair of them shares ${typesText(ts)}. That is enough to flag each one for a person to check.`), members(ids),
      h("p", { class: "fine" }, "Indicator, not proof. Identifiers are pseudonymised: only their types are shown."));
    three && three.group(ids, { labels: true });
  };
  const showDecoy = (key) => {
    const d = NET.decoys[key]; active = key;
    panel.replaceChildren(h("h2", {}, d.title), h("p", { class: "flag" }, "Not flagged"), h("p", {}, d.why), h("p", { class: "muted" }, `${d.claims.length} claims in this group.`),
      h("p", { class: "fine" }, "A decoy is a pattern that looks like a ring but is not one. These are labelled by the rules author (dev), not an independent test."));
    three && three.group(d.claims, { labels: false });
  };
  const pickClaim = (id) => {
    const n = byId.get(id), ls = links.get(id), why = n.flagged ? `Flagged: in a group of at least 3 claims where every pair shares 2 identifier types, one of them strong.` :
      n.decoy ? NET.decoys[n.decoy].why : n.garage ? "Uses a busy garage. A shared garage alone is context and adds nothing to the fraud score." : "No ring link.";
    panel.replaceChildren(h("h2", { class: "mono" }, id), h("p", { class: "muted" }, `Filed ${n.date}`), h("p", { class: n.flagged ? "flag on" : "flag" }, n.flagged ? "Ring indicator" : "Not flagged"), h("p", {}, why),
      ls.length ? h("ul", { class: "ring-list" }, ls.map((e) => { const o = e.a === id ? e.b : e.a; return h("li", {}, h("button", { type: "button", class: "mono linkbtn", onclick: () => pickClaim(o) }, o), h("span", { class: "muted" }, `shares ${typesText(e.types)}, ${e.kind === "ring" ? "ring link" : e.kind === "household" ? "household, context" : "single link, context"}`)); })) : h("p", { class: "muted" }, "Shares nothing with another claim."));
    three && three.group([id, ...ls.flatMap((e) => [e.a, e.b])], { labels: true, primary: id });
  };
  const overview = () => {
    active = null;
    panel.replaceChildren(h("h2", {}, "Three rings found"), h("p", { class: "muted" }, `${NET.nodes.length} claims on the map. Red clusters are rings: claims that share a bank account, a witness or a plate, plus more. Pick one.`),
      h("div", { class: "group-list" }, Object.entries(NET.rings).map(([k, ids]) => h("button", { type: "button", class: "group", onclick: () => showRing(k) }, h("b", {}, `${ringName(k)}, ${ids.length} claims`), h("span", { class: "muted" }, `Every pair shares ${typesText(sharedTypes(ids))}${k === "RING-A" ? ". Includes the demo claim." : "."}`)))));
  };
  overview();
  const decoyList = h("div", { class: "decoy-list", hidden: true }, h("p", { class: "muted" }, "Patterns that look like rings but are not. Pick one to see why."),
    Object.entries(NET.decoys).map(([k, d]) => h("button", { type: "button", class: "group", onclick: () => showDecoy(k) }, h("b", {}, d.title), h("span", { class: "muted" }, "Not flagged"))));
  const decoyBox = h("input", { type: "checkbox", id: "decoys", onchange: (e) => { three && three.decoys(e.target.checked); decoyList.hidden = !e.target.checked; } });
  const reset = h("button", { type: "button", class: "btn ghost", onclick: () => { overview(); three && three.reset(); } }, "Reset view");
  root.append(h("header", { class: "page-head" }, h("div", {}, h("h1", {}, title()), h("p", { class: "muted" }, "A ring is 3 or more past claims that all share at least two identifier types, one of them strong (bank account, witness or plate). Labels come from a synthetic dev history: dev labels, not independent."))),
    h("div", { class: "rings" }, h("section", { class: "stage" }, stage, h("div", { class: "stage-bar" }, h("div", { class: "legend" },
      h("span", { class: "key" }, h("i", { style: `background:${css("--risk")}` }), "In a ring"), h("span", { class: "key" }, h("i", { style: `background:${css("--azure")}` }), "Demo claim"), h("span", { class: "key" }, h("i", { style: "background:#9aa8bd" }), "Other claim"), h("span", { class: "key" }, h("i", { style: `background:${css("--src-estimate")}; border-radius:2px` }), "Garage, context only")),
      h("div", { class: "stage-actions" }, h("label", { class: "toggle", for: "decoys" }, decoyBox, "Show decoys"), reset))),
      h("div", { class: "ring-side" }, panel, decoyList)));
  three = await mount(stage, byId, pickClaim);
  if (!three) stage.replaceChildren(h("p", { class: "muted pad" }, "3D is not available in this browser. The groups on the right list the same claims."));
  return () => three && three.dispose();
}

function pillTexture(text, color, free) {
  const c = document.createElement("canvas"), g = c.getContext("2d"); g.font = '600 40px Inter, system-ui, sans-serif';
  const w = Math.ceil(g.measureText(text).width) + 76; c.width = w; c.height = 84;
  g.font = '600 40px Inter, system-ui, sans-serif'; g.shadowColor = "rgba(0,0,0,.55)"; g.shadowBlur = 14; g.shadowOffsetY = 4; g.fillStyle = "#1a1e28"; g.beginPath(); g.roundRect(8, 6, w - 16, 60, 30); g.fill();
  g.shadowColor = "transparent"; g.fillStyle = color; g.beginPath(); g.arc(34, 36, 9, 0, 7); g.fill(); g.fillStyle = "#f3f5f9"; g.textBaseline = "middle"; g.fillText(text, 54, 38);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; free.push(t); return [t, w / 84];
}

async function mount(container, byId, onPick) {
  let renderer;
  try { if (document.fonts && document.fonts.load) await document.fonts.load('600 40px Inter'); renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); } catch (e) { return null; }
  const free = [], scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 1, 0.1, 200), HOME = new THREE.Vector3(8.5, 5.5, 9.5), CENTER = new THREE.Vector3(0, 0, 0);
  camera.position.copy(HOME);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; free.push(pm);
  const key = new THREE.DirectionalLight(0xffffff, 1.2); key.position.set(4, 8, 6); scene.add(key);
  const P = (id) => new THREE.Vector3(byId.get(id).x, byId.get(id).y, byId.get(id).z);
  const centre = (ids) => ids.map(P).reduce((a, p) => a.add(p), new THREE.Vector3()).multiplyScalar(1 / ids.length);
  const group = new THREE.Group(); scene.add(group);
  const sphere = new THREE.SphereGeometry(1, 20, 14); free.push(sphere);
  const mat = (c, r = 0.35) => { const m = new THREE.MeshPhysicalMaterial({ color: c, roughness: r, clearcoat: 0.6, transparent: true }); free.push(m); return m; };
  const M = { other: mat(0x3a4258), ring: mat(0xff7a7a, 0.25), demo: mat(0x5b8cff, 0.2), decoy: mat(0xffc15a, 0.3) };
  const mesh = new Map();
  for (const n of NET.nodes) {
    const m = new THREE.Mesh(sphere, n.focus ? M.demo : n.flagged ? M.ring : M.other); m.position.copy(P(n.id));
    m.scale.setScalar(n.focus ? 0.34 : n.flagged ? 0.26 : 0.15); m.userData = { id: n.id, base: m.scale.x, mat: m.material }; mesh.set(n.id, m); group.add(m);
  }
  /* ring links are solid tubes; household and single links appear with the decoys */
  const tubeMat = { ring: new THREE.MeshBasicMaterial({ color: 0xff7a7a, transparent: true, opacity: 0.9 }), household: new THREE.MeshBasicMaterial({ color: 0xffc15a, transparent: true, opacity: 0 }), single: new THREE.MeshBasicMaterial({ color: 0x9aa8bd, transparent: true, opacity: 0 }) };
  free.push(...Object.values(tubeMat));
  const tubes = [];
  for (const e of NET.edges) {
    const a = P(e.a), b = P(e.b), len = a.distanceTo(b), geo = new THREE.CylinderGeometry(e.kind === "ring" ? 0.035 : 0.025, e.kind === "ring" ? 0.035 : 0.025, len, 8); free.push(geo);
    const m = new THREE.Mesh(geo, tubeMat[e.kind]); m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
    m.userData = { a: e.a, b: e.b, kind: e.kind }; tubes.push(m); group.add(m);
  }
  const hubLines = new THREE.LineBasicMaterial({ color: 0xb9c4d6, transparent: true, opacity: 0.1 }); free.push(hubLines);
  const sprites = { hub: [], ring: [], decoy: [], member: [] };
  const pill = (text, color, kind, pos, h2 = 0.42) => {
    const [t, ratio] = pillTexture(text, color, free); const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthTest: false, opacity: 0 }));
    sp.scale.set(h2 * ratio, h2, 1); sp.position.copy(pos); sp.renderOrder = 10; sp.userData.kind = kind; group.add(sp); sprites[kind].push(sp); free.push(sp.material); return sp;
  };
  for (const hub of NET.hubs) {
    const o = new THREE.Mesh(new THREE.OctahedronGeometry(0.28), mat(0xffc15a, 0.3)); o.position.set(hub.x, hub.y, hub.z); group.add(o); free.push(o.geometry); o.userData.hub = true;
    const g = new THREE.BufferGeometry().setFromPoints(hub.members.flatMap((id) => [new THREE.Vector3(hub.x, hub.y, hub.z), P(id)])); free.push(g); group.add(new THREE.LineSegments(g, hubLines));
    pill(`${hub.label}: context only`, "#ffc15a", "hub", new THREE.Vector3(hub.x, hub.y + 0.6, hub.z));
  }
  const volumes = [];
  for (const [name, ids] of Object.entries(NET.rings)) {
    const pts = ids.map(P), c = centre(ids), r = Math.max(...pts.map((p) => p.distanceTo(c))) + 0.45;
    const v = new THREE.Mesh(new THREE.SphereGeometry(r, 40, 28), new THREE.MeshPhysicalMaterial({ color: 0xff7a7a, transparent: true, opacity: 0.1, roughness: 0.15, depthWrite: false })); v.position.copy(c);
    const w = new THREE.Mesh(new THREE.SphereGeometry(r, 40, 28), new THREE.MeshBasicMaterial({ color: 0xff7a7a, wireframe: true, transparent: true, opacity: 0.1 })); w.position.copy(c);
    group.add(v, w); volumes.push({ name, ids, v, w }); free.push(v.geometry, v.material, w.geometry, w.material);
    const ts = sharedTypes(ids); const lab = pill(`${name.replace("RING-", "Ring ")}: every pair shares ${ts.map((x) => TYPE_NAME[x]).join(" + ")}`, "#ff7a7a", "ring", c.clone().add(new THREE.Vector3(0, r + 0.35, 0)), 0.46);
    lab.userData.ring = name;
  }
  /* decoy groups: connected claims that look like a ring and are not */
  const comp = new Map(); const decoyEdges = NET.edges.filter((e) => e.kind !== "ring" && byId.get(e.a).decoy && byId.get(e.b).decoy);
  const parent = new Map(); const find = (x) => { while ((parent.get(x) ?? x) !== x) x = parent.get(x); return x; };
  decoyEdges.forEach((e) => parent.set(find(e.a), find(e.b)));
  decoyEdges.forEach((e) => { for (const id of [e.a, e.b]) { const r = find(id); (comp.get(r) || comp.set(r, new Set()).get(r)).add(id); } });
  let n = 0;
  for (const set of comp.values()) { const ids = [...set]; if (ids.length > 3 || byId.get(ids[0]).decoy === "single_pairs") continue;   // the 16 loose pairs are listed in the panel, not labelled
    pill(`${SHORT[byId.get(ids[0]).decoy] || "Decoy"}: not flagged`, "#ffc15a", "decoy", centre(ids).add(new THREE.Vector3(0, 0.45 + 0.35 * (n++ % 3), 0)), 0.32); }
  const canvas = renderer.domElement; canvas.style.cssText = "display:block;width:100%;height:100%;touch-action:none;cursor:grab"; container.append(canvas);
  canvas.setAttribute("role", "img"); canvas.setAttribute("aria-label", `3D map of ${NET.nodes.length} claims. ${Object.entries(NET.rings).map(([k, v]) => `${ringName(k)}: ${v.length} claims`).join(". ")}. The list beside the map names the same groups.`);
  const tip = h("div", { class: "tip", hidden: true }); container.append(tip);
  const intro = h("p", { class: "stage-hint" }, "Red clusters are rings: claims linked through shared identifiers. Drag to turn, scroll to zoom."); container.append(intro);
  const controls = new OrbitControls(camera, canvas); Object.assign(controls, { enableDamping: !reduce(), dampingFactor: 0.08, minDistance: 2.5, maxDistance: 40 }); controls.target.copy(CENTER);
  let queued = false, tween = null, disposed = false, focusSet = null, decoysOn = false, showMembers = false;
  const request = () => { if (!queued && !disposed) { queued = true; requestAnimationFrame(tick); } };
  function tick(now) {
    queued = false; if (disposed) return;
    if (tween) { const k = Math.min(1, (now - tween.t0) / tween.ms), e = 1 - Math.pow(1 - k, 3); camera.position.lerpVectors(tween.p0, tween.p1, e); controls.target.lerpVectors(tween.c0, tween.c1, e); if (k >= 1) tween = null; }
    const moving = controls.update(); renderer.render(scene, camera); if (tween || moving) request();
  }
  const fly = (to, target) => { if (reduce()) { camera.position.copy(to); controls.target.copy(target); request(); return; } tween = { p0: camera.position.clone(), p1: to, c0: controls.target.clone(), c1: target.clone(), t0: performance.now(), ms: 1000 }; request(); };
  controls.addEventListener("change", request);
  const resize = () => { const w = container.clientWidth || 700, hh = container.clientHeight || 500; renderer.setSize(w, hh, false); camera.aspect = w / hh; camera.updateProjectionMatrix(); request(); };
  const ro = new ResizeObserver(resize); ro.observe(container); resize();
  /* what is visible: with a focus set, its members are full and named, the rest is dim */
  const apply = () => {
    mesh.forEach((m, id) => { const on = !focusSet || focusSet.has(id); m.material.opacity = on ? 1 : 0.12; m.scale.setScalar(focusSet && on ? 0.32 : m.userData.base); });
    tubes.forEach((t) => { const base = t.userData.kind === "ring" ? 0.9 : decoysOn ? 0.85 : 0; const on = !focusSet || (focusSet.has(t.userData.a) && focusSet.has(t.userData.b)); t.material = tubeMat[t.userData.kind]; t.visible = base > 0 && on; });
    volumes.forEach((x) => { const on = !focusSet || x.ids.some((id) => focusSet.has(id)); x.v.material.opacity = focusSet ? (on ? 0.05 : 0.0) : 0.1; x.w.material.opacity = focusSet ? (on ? 0.12 : 0.0) : 0.1; });
    sprites.ring.forEach((s) => { s.material.opacity = !focusSet || (NET.rings[s.userData.ring] || []).some((id) => focusSet.has(id)) ? 1 : 0; });
    sprites.hub.forEach((s) => { s.material.opacity = decoysOn && !focusSet ? 1 : 0; });
    sprites.decoy.forEach((s) => { s.material.opacity = decoysOn ? 1 : 0; });
    sprites.member.forEach((s) => { s.material.opacity = showMembers ? 1 : 0; s.visible = showMembers; });
    intro.hidden = !!focusSet; request();
  };
  apply();
  const ray = new THREE.Raycaster(), pointer = new THREE.Vector2(); let down = null;
  const hitAt = (e) => { const r = canvas.getBoundingClientRect(); pointer.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(pointer, camera); return ray.intersectObjects([...mesh.values()], false)[0]; };
  canvas.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
  canvas.addEventListener("pointerup", (e) => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 4) return; const hit = hitAt(e); if (hit) onPick(hit.object.userData.id); });
  canvas.addEventListener("pointermove", (e) => {
    if (e.buttons) { tip.hidden = true; return; }
    const hit = hitAt(e);
    if (hit) { const n = byId.get(hit.object.userData.id), r = container.getBoundingClientRect(); tip.textContent = `${n.id}${n.flagged ? ", in a ring" : n.focus ? ", demo claim" : ""}`; tip.style.left = `${e.clientX - r.left + 12}px`; tip.style.top = `${e.clientY - r.top + 12}px`; tip.hidden = false; canvas.style.cursor = "pointer"; }
    else { tip.hidden = true; canvas.style.cursor = "grab"; }
  });
  canvas.addEventListener("pointerleave", () => { tip.hidden = true; });
  const setMembers = (ids, on) => { sprites.member.forEach((s) => { group.remove(s); }); sprites.member.length = 0;
    if (on) ids.forEach((id) => { const n = byId.get(id); pill(id, n.focus ? "#5b8cff" : "#ff7a7a", "member", P(id).add(new THREE.Vector3(0, 0.5, 0)), 0.3); }); };
  return {
    group(ids, { labels = false, primary = null } = {}) {
      focusSet = new Set(ids); showMembers = labels; setMembers(ids, labels); apply();
      const c = centre(ids), r = Math.max(1.2, ...ids.map((id) => P(id).distanceTo(c)));
      fly(c.clone().add(new THREE.Vector3(1, 0.65, 1.15).normalize().multiplyScalar(Math.max(6.5, r * 4 + 3.5))), primary ? P(primary) : c);
    },
    decoys(on) {
      decoysOn = on; const ids = new Set(Object.values(NET.decoys).flatMap((d) => d.claims));
      mesh.forEach((m, id) => { if (ids.has(id) && !byId.get(id).flagged) m.material = on ? M.decoy : m.userData.mat; }); apply();
    },
    reset() { focusSet = null; showMembers = false; setMembers([], false); apply(); fly(HOME.clone(), CENTER); },
    dispose() { disposed = true; ro.disconnect(); controls.dispose(); free.forEach((d) => d.dispose && d.dispose()); renderer.dispose(); canvas.remove(); },
  };
}
