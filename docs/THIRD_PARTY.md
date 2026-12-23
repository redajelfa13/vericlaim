# Third-party assets of the web front-end

| Asset | Where | Licence | Credit |
| --- | --- | --- | --- |
| Car 3D model "CarConcept" (glTF) | `web/assets/car/CarConcept.glb` (landing page and claim file) | CC BY 4.0 | (c) 2024 Darmstadt Graphics Group GmbH; model and textures by Eric Chadwick; derived from the public-domain (CC0) "Free Concept Car 004" by Unity Fan. Source: KhronosGroup/glTF-Sample-Assets, Models/CarConcept. Modified: compressed for the web with `gltf-transform optimize` (meshopt geometry compression, WebP textures, geometry simplified at a 0.05 % tolerance; node names, materials and the scene graph kept), 11.8 MB to 1.9 MB. |
| three.js r187 and its loaders | `web/vendor/three/` | MIT | three.js authors |
| meshopt decoder (from three.js r187 `examples/jsm/libs`) | `web/vendor/three/libs/meshopt_decoder.module.js` | MIT | Arseny Kapoulkine (meshoptimizer) |
| GSAP 3.13.0 and ScrollTrigger | `web/vendor/gsap/` (notice: `LICENSE`) | GSAP standard "no charge" licence (https://gsap.com/standard-license) | GreenSock |
| Lenis 1.3.11 | `web/vendor/gsap/lenis.min.js` (licence: `LICENSE-lenis.txt`) | MIT | Darkroom Engineering |
| Geist fonts | `web/fonts/geist/` | SIL OFL 1.1 | Vercel |
| Inter 5.3 (Latin subset, weights 400 to 700, from the Fontsource package) | `web/fonts/inter/` | SIL OFL 1.1 | The Inter Project Authors (rsms/inter) |

All files are vendored: the page loads nothing from a network.

## Optional vision experiment (not part of the prototype)

| Asset | Where | Licence | Note |
| --- | --- | --- | --- |
| Ultralytics (YOLOv8) | `requirements-vision.txt`, optional install only | **AGPL-3.0** | Used only for an offline experiment; not imported by `src/vericlaim`, not shipped with the demo. Pretrained weights (`*.pt`) are downloaded locally and git-ignored. Distributing a product built on it would require AGPL compliance or an Ultralytics enterprise licence. |
| VehiDE dataset | `data/vehide/` (git-ignored) | CC BY-NC 4.0 for the annotations, non-commercial research only, no redistribution of images or annotations (Kaggle page, checked 2026-12-23; it said Apache 2.0 when we downloaded it). A detector trained on it (`best.pt`, Ultralytics, AGPL-3.0) is not released | Source: https://www.kaggle.com/datasets/hendrichscullen/vehide-dataset-automatic-vehicle-damage-detection. Images are never committed. |
| PyTorch (CPU) | `requirements-vision.txt` instructions | BSD-3-Clause | Optional. |
