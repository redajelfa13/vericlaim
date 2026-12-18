/* Premium 3D constat car (three.js, vendored): the real CC0 glTF sedan with a soft contact shadow and smooth camera
   moves. Each source paints the sides it names, in its fixed colour: form = light navy arrow, photo = rose, voice = teal
   dashed outline, estimate = amber. Only sides are drawn: the evidence holds only sides. Returns null without WebGL. */
import * as THREE from "three";
import { OrbitControls } from "three/addons/OrbitControls.js";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";   // the sedan is meshopt-compressed (2.0 MB -> 0.55 MB)
const CAR_URL = "assets/car/Sedan.glb";   // the claim page car: an unbranded CC0 family sedan (the landing uses the concept car)

export const SIDES = ["left", "right", "front", "rear"];
export const COLORS = { declared: "#8fb0ff", photo: "#ff8fa3", voice: "#2dd4bf", estimate: "#f5b94a" };
const W = 1.88, L = 4.4, Y0 = 0.42, Y1 = 1.02;   // body width and length of the scaled sedan; Y0..Y1 is the door and panel band
const NORMAL = { left: [0, 0, -1], right: [0, 0, 1], front: [1, 0, 0], rear: [-1, 0, 0] };
const TARGET = new THREE.Vector3(0, 0.95, 0);
const HOME = new THREE.Vector3(4.9, 3.0, -4.75);   // three-quarter view from the front left; the right side's arrow shows beyond the roof
const reduce = () => window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function frame(side, lift) {
  const n = new THREE.Vector3(...NORMAL[side]), lateral = side === "left" || side === "right";
  const pos = n.clone().multiplyScalar((lateral ? W : L) / 2 + lift).add(new THREE.Vector3(0, (Y0 + Y1) / 2, 0));
  return { n, w: lateral ? L - 1.0 : W - 0.5, h: Y1 - Y0, pos, rotY: { left: Math.PI, right: 0, front: Math.PI / 2, rear: -Math.PI / 2 }[side] };
}
function tex(draw, w = 512, h = 256) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
const patch = (color, kind) => tex((g, w, h) => {
  if (kind === "photo") {   // soft red wash with fine diagonal hatch
    rr(g, 10, 10, w - 20, h - 20, 40); g.fillStyle = color + "55"; g.fill();
    g.save(); g.clip(); g.strokeStyle = color + "aa"; g.lineWidth = 5;
    for (let i = -h; i < w + h; i += 22) { g.beginPath(); g.moveTo(i, h); g.lineTo(i + h, 0); g.stroke(); }
    g.restore(); rr(g, 10, 10, w - 20, h - 20, 40); g.strokeStyle = color; g.lineWidth = 8; g.stroke();
  } else if (kind === "declared") {   // the form: a navy band with chevrons, on the panel the form names
    rr(g, 10, 10, w - 20, h - 20, 40); g.fillStyle = color + "2e"; g.fill(); g.strokeStyle = color; g.lineWidth = 8; g.stroke();
    g.strokeStyle = color; g.lineWidth = 14; g.lineCap = "round"; g.lineJoin = "round";
    for (let x = 120; x < w - 100; x += 90) { g.beginPath(); g.moveTo(x, h / 2 - 42); g.lineTo(x + 40, h / 2); g.lineTo(x, h / 2 + 42); g.stroke(); }
  } else if (kind === "estimate") {
    rr(g, 10, 10, w - 20, h - 20, 40); g.fillStyle = color + "66"; g.fill(); g.strokeStyle = color; g.lineWidth = 8; g.stroke();
  } else {   // voice: dashed outline, inset
    rr(g, 34, 34, w - 68, h - 68, 28); g.setLineDash([26, 18]); g.strokeStyle = color; g.lineWidth = 11; g.stroke();
  }
});
function pill(text, color) {
  const t = tex((g, w, h) => {
    g.font = '600 46px Geist, system-ui, sans-serif'; const tw = g.measureText(text).width, pw = tw + 70;
    rr(g, (w - pw) / 2, 22, pw, h - 44, 36); g.fillStyle = "#151924"; g.shadowColor = "rgba(0,0,0,.55)"; g.shadowBlur = 18; g.shadowOffsetY = 6; g.fill();
    g.shadowColor = "transparent"; g.fillStyle = color; g.beginPath(); g.arc((w - pw) / 2 + 36, h / 2, 11, 0, 7); g.fill();
    g.fillStyle = "#f3f4f6"; g.textBaseline = "middle"; g.fillText(text, (w - pw) / 2 + 58, h / 2 + 2);
  }, 512, 128);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthTest: false })); s.scale.set(1.7, 0.425, 1); s.renderOrder = 20; return s;
}

/** Recolour the baked green paint to a classic silver (greens only; dark glass and tyres, bright rims and lamps are kept). */
function silver(map) {
  const img = map.image, c = document.createElement("canvas"); c.width = img.width; c.height = img.height;
  const g = c.getContext("2d", { willReadFrequently: true }); g.drawImage(img, 0, 0);
  const px = g.getImageData(0, 0, c.width, c.height), d = px.data;
  for (let i = 0; i < d.length; i += 4) {
    const r = d[i], gr = d[i + 1], b = d[i + 2];
    if (gr > r * 1.12 && gr > b * 1.02 && gr > 24) { const l = 0.3 * r + 0.55 * gr + 0.15 * b, v = Math.min(235, 150 + l * 1.1); d[i] = v; d[i + 1] = v + 2; d[i + 2] = v + 6; }
  }
  g.putImageData(px, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = map.flipY; t.anisotropy = 8; t.channel = map.channel; return t;
}

export async function mountCar(container, sources, onPick) {
  let renderer;
  try {
    if (document.fonts && document.fonts.load) await document.fonts.load('600 46px Geist');
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  } catch (e) { return null; }
  const free = [], scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(32, 1, 0.1, 80);
  camera.position.copy(HOME);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; free.push(pmrem);
  const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(-3, 7, 4); sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024); Object.assign(sun.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 20 }); sun.shadow.radius = 6;
  scene.add(sun);
  const ground = new THREE.Mesh(new THREE.CircleGeometry(9, 64), new THREE.ShadowMaterial({ opacity: 0.5 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const rings = new THREE.Mesh(new THREE.RingGeometry(3.3, 3.33, 96), new THREE.MeshBasicMaterial({ color: 0x2c3446, transparent: true, opacity: 0.9 }));
  rings.rotation.x = -Math.PI / 2; rings.position.y = 0.002; scene.add(rings);

  const car = new THREE.Group();   // the real glTF sedan, scaled to 4.4 units long, forward = +x, wheels on the floor
  try {
    const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(CAR_URL), model = gltf.scene;
    const raw = new THREE.Box3().setFromObject(model).getSize(new THREE.Vector3());
    model.rotation.y = Math.PI / 2; model.scale.setScalar(L / Math.max(raw.x, raw.z));
    const box = new THREE.Box3().setFromObject(model), c = box.getCenter(new THREE.Vector3());
    model.position.set(-c.x, -box.min.y, -c.z);
    model.traverse((o) => {   // one scanned mesh with a baked texture: recolour the green paint to silver, keep glass, tyres and rims, add a clearcoat
      if (!o.isMesh) return; o.castShadow = true;
      const old = o.material, map = silver(old.map);
      o.material = new THREE.MeshPhysicalMaterial({ map, normalMap: old.normalMap, metalness: 0.55, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.04, envMapIntensity: 1.6 });
      free.push(o.geometry, o.material, map);
    });
    car.add(model);
  } catch (e) { renderer.dispose(); return null; }
  scene.add(car);

  const hit = [], fade = [], planes = [];
  const add = (obj, evidence) => { obj.userData.evidence = evidence; obj.traverse((o) => { o.userData.evidence = evidence; }); hit.push(obj); scene.add(obj); };
  const mat = (map, base = 1) => { const m = new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, opacity: base, toneMapped: false, side: THREE.FrontSide }); fade.push([m, base]); free.push(m, map); return m; };
  for (const s of sources) for (const side of s.sides.filter((x) => SIDES.includes(x))) {
    const f = frame(side, s.key === "voice" ? 0.07 : s.key === "photo" ? 0.055 : 0.04);
    const geo = new THREE.PlaneGeometry(f.w, f.h); free.push(geo);
    const mesh = new THREE.Mesh(geo, mat(patch(COLORS[s.key], s.key), 1)); mesh.position.copy(f.pos); mesh.rotation.y = f.rotY;
    mesh.renderOrder = { declared: 2, estimate: 3, photo: 4, voice: 5 }[s.key]; add(mesh, s.evidence); mesh.userData.normal = new THREE.Vector3(...NORMAL[side]); planes.push(mesh);
  }
  sources.filter((x) => x.sides.some((y) => SIDES.includes(y))).forEach((x, i) => {   // pills float above the car, stacked, each toward its side
    const side = x.sides.find((y) => SIDES.includes(y)), n = new THREE.Vector3(...NORMAL[side]);
    const label = pill(`${x.title}: ${x.short}`, COLORS[x.key]); label.position.copy(n).multiplyScalar(0.6).setY(1.75 + i * 0.42); label.position.x += (i % 2 ? 0.5 : -0.5); label.position.z += (i % 2 ? 0.3 : -0.3);
    fade.push([label.material, 1]); label.userData.evidence = x.evidence; hit.push(label); scene.add(label);
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  const canvas = renderer.domElement; canvas.style.cssText = "display:block;width:100%;height:100%;touch-action:none;cursor:grab";
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", "Car in 3D. " + sources.map((s) => `${s.title}: ${s.words}`).join(". ") + ". The chips beside the car say the same in words.");
  container.append(canvas);
  const controls = new OrbitControls(camera, canvas);
  Object.assign(controls, { enableDamping: !reduce(), dampingFactor: 0.09, minDistance: 5, maxDistance: 20, maxPolarAngle: Math.PI / 2 - 0.06, enablePan: false });
  controls.target.copy(TARGET);

  let queued = false, tween = null, disposed = false, fit = 1, timers = [];
  const home = () => TARGET.clone().add(HOME.clone().sub(TARGET).multiplyScalar(fit));
  const request = () => { if (!queued && !disposed) { queued = true; requestAnimationFrame(tick); } };
  function tick(now) {
    queued = false; if (disposed) return;
    if (tween) {
      const k = Math.min(1, (now - tween.t0) / tween.ms), e = 1 - Math.pow(1 - k, 3);
      const a = tween.from, b = tween.to, ra = Math.hypot(a.x, a.z), rb = Math.hypot(b.x, b.z);
      let d = Math.atan2(b.z, b.x) - Math.atan2(a.z, a.x); d = Math.atan2(Math.sin(d), Math.cos(d));
      const ang = Math.atan2(a.z, a.x) + d * e, r = ra + (rb - ra) * e;
      camera.position.set(Math.cos(ang) * r, a.y + (b.y - a.y) * e, Math.sin(ang) * r);
      if (k >= 1) tween = null;
    }
    const moving = controls.update();
    for (const m of planes) m.visible = m.userData.normal.dot(camera.position.clone().sub(m.position).normalize()) > 0.22;   // a patch seen edge-on would show as a thin line: hide it
    renderer.render(scene, camera); if (tween || moving) request();
  }
  const flyTo = (to) => { const t = to.clone().sub(TARGET); t.y = to.y; if (reduce()) { camera.position.copy(to); request(); return; } tween = { from: camera.position.clone(), to, t0: performance.now(), ms: 900 }; request(); };
  controls.addEventListener("change", request);
  const resize = () => {
    const w = container.clientWidth || 600, h = container.clientHeight || 400;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
    const next = Math.max(1, 1.7 / camera.aspect); if (next !== fit) { camera.position.sub(TARGET).multiplyScalar(next / fit).add(TARGET); fit = next; } request();
  };
  const observer = new ResizeObserver(resize); observer.observe(container); resize();
  const ray = new THREE.Raycaster(), pointer = new THREE.Vector2(); let down = null;
  canvas.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; stopTour(); });
  canvas.addEventListener("pointerup", (e) => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 4) return;
    const r = canvas.getBoundingClientRect(); pointer.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(pointer, camera); const found = ray.intersectObjects(hit, true)[0];
    if (found && found.object.userData.evidence && onPick) onPick(found.object.userData.evidence);
  });
  container.tabIndex = 0; container.setAttribute("aria-label", "3D car: arrow keys turn it, plus and minus zoom, 0 resets the view");
  container.addEventListener("keydown", (e) => {
    const step = { ArrowLeft: 0.2, ArrowRight: -0.2 }[e.key];
    if (step) { camera.position.sub(TARGET).applyAxisAngle(new THREE.Vector3(0, 1, 0), step).add(TARGET); request(); e.preventDefault(); }
    if (e.key === "+" || e.key === "-") { camera.position.sub(TARGET).multiplyScalar(e.key === "+" ? 0.9 : 1.1).add(TARGET); request(); }
    if (e.key === "0") flyTo(home());
  });
  function highlight(id) {
    const known = hit.some((o) => o.userData.evidence === id);
    for (const [m, base] of fade) m.opacity = base;
    if (known) {
      for (const o of hit) if (o.userData.evidence !== id) o.traverse((x) => { if (x.material && x.material.opacity !== undefined) x.material.opacity = 0.14; });
      const sides = sources.filter((s) => s.evidence === id).flatMap((s) => s.sides).filter((x) => SIDES.includes(x));
      if (sides.length) {
        const d = sides.reduce((a, s) => a.add(new THREE.Vector3(...NORMAL[s])), new THREE.Vector3()).normalize();
        flyTo(TARGET.clone().add(new THREE.Vector3(d.x * 7.6 * fit, 3.6 * fit, d.z * 7.6 * fit)));
      }
    }
    request();
  }
  const stopTour = () => { timers.forEach(clearTimeout); timers = []; };
  function tour(onStep, done) {
    stopTour(); const order = sources.filter((s) => s.sides.some((x) => SIDES.includes(x)));
    order.forEach((s, i) => timers.push(setTimeout(() => { highlight(s.evidence); onStep && onStep(s.evidence); }, i * 2100)));
    timers.push(setTimeout(() => { highlight(null); flyTo(home()); onStep && onStep(null); done && done(); }, order.length * 2100));
  }
  return { highlight, tour, stopTour, reset: () => { stopTour(); highlight(null); flyTo(home()); },
    dispose() { disposed = true; stopTour(); observer.disconnect(); controls.dispose(); free.forEach((d) => d.dispose && d.dispose()); renderer.dispose(); canvas.remove(); } };
}
