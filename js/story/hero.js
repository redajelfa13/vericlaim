/* The hero scene of the landing page: the real glTF car in a dark studio. One renderer, shared by every frame of the story. */
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";   // the concept car is meshopt-compressed (11.8 MB -> 1.9 MB)
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";

export const CAR_URL = "assets/car/CarConcept.glb";

/** Build the studio: renderer, camera, lights, floor. Returns what the story needs to animate it. */
export function createStage(host) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  host.append(renderer.domElement);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0a0c11);
  scene.fog = new THREE.Fog(0x0a0c11, 14, 34);
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55;
  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 80);

  const key = new THREE.SpotLight(0xffffff, 70, 30, 0.38, 0.9, 1.6); key.position.set(-4, 8, 5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004;
  const rim = new THREE.SpotLight(0x78a8ff, 55, 30, 0.3, 1, 1.6); rim.position.set(6, 1.2, -5); rim.target.position.set(0, 1.0, 0);
  const fill = new THREE.PointLight(0xffffff, 3, 20); fill.position.set(5, 2, 6);
  scene.add(key, key.target, rim, rim.target, fill);

  const floorTex = radialTexture();
  const floor = new THREE.Mesh(new THREE.CircleGeometry(15, 96), new THREE.MeshStandardMaterial({ color: 0x0d0f15, roughness: 0.92, metalness: 0, envMapIntensity: 0.1, alphaMap: floorTex, transparent: true, opacity: 0.94 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(6.2, 3), new THREE.MeshBasicMaterial({ map: shadowTexture(), transparent: true, depthWrite: false }));
  blob.rotation.x = -Math.PI / 2; blob.position.y = 0.012; scene.add(blob);
  const pivot = new THREE.Group(); scene.add(pivot);

  function resize() {
    const w = host.clientWidth || innerWidth, h = host.clientHeight || innerHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h;
    if (stage.dropY) camera.setViewOffset(w, h, 0, -h * stage.dropY, w, h); else camera.clearViewOffset();
    camera.updateProjectionMatrix();
  }
  const stage = { renderer, scene, camera, pivot, key, rim, floor, resize, dropY: 0 };
  addEventListener("resize", resize); resize();
  return stage;
}

/** A soft dark ellipse under the car: the contact shadow that keeps it from floating. */
function shadowTexture() {
  const c = document.createElement("canvas"); c.width = 512; c.height = 256;
  const g = c.getContext("2d"), r = g.createRadialGradient(256, 128, 10, 256, 128, 250);
  r.addColorStop(0, "rgba(0,0,0,0.95)"); r.addColorStop(0.5, "rgba(0,0,0,0.6)"); r.addColorStop(1, "rgba(0,0,0,0)");
  g.setTransform(1, 0, 0, 0.5, 0, 64); g.fillStyle = r; g.fillRect(0, -64, 512, 512);
  return new THREE.CanvasTexture(c);
}

/** A radial alpha fade so the floor melts into the background instead of ending in an edge. */
function radialTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 512;
  const g = c.getContext("2d"), r = g.createRadialGradient(256, 256, 10, 256, 256, 256);
  r.addColorStop(0, "#fff"); r.addColorStop(0.45, "#aaa"); r.addColorStop(1, "#000");
  g.fillStyle = r; g.fillRect(0, 0, 512, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

/** Load the CC BY 4.0 concept car, scale it to 4.4 units long, sit it on the floor, centred. */
export async function loadCar(stage, onProgress) {
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(CAR_URL, (e) => e.total && onProgress?.(e.loaded / e.total));
  const car = gltf.scene, box = new THREE.Box3().setFromObject(car), size = box.getSize(new THREE.Vector3());
  const k = 4.4 / Math.max(size.x, size.z); car.scale.setScalar(k);
  box.setFromObject(car); const c = box.getCenter(new THREE.Vector3());
  car.position.set(-c.x, -box.min.y, -c.z);
  car.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const mirror = car.clone(true); mirror.scale.y *= -1; mirror.traverse((o) => { o.castShadow = false; o.receiveShadow = false; });
  stage.pivot.add(mirror, car); stage.car = car; stage.mirror = mirror; return car;
}
