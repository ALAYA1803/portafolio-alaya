/* =========================================================================
   Avatar 3D · Rodrigo (versión final pintada)
   -------------------------------------------------------------------------
   Carga assets/models/rodrigo-final.glb: la figura pintada en Blender,
   reducida a ~70 k triángulos y con todo el pintado horneado en una sola
   textura (src/blender/optimizar_para_web.py; meshopt + WebP).
   - Entra girando desde abajo y luego respira y se balancea suave.
   - Gira el cuerpo hacia el cursor.
   - Al pasar el cursor da saltitos; al hacer clic da una vuelta completa.
   El bucle solo corre cuando el canvas está en pantalla.
   ========================================================================= */
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";

const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

export async function createAvatar(canvas, glb, { theme = "dark" } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(26, 1, 0.05, 20);

  // Luz tipo estudio: principal suave, relleno del cielo y contraluz cálido
  const hemi = new THREE.HemisphereLight(0xffffff, 0x5b4636, 1.3);
  const key = new THREE.DirectionalLight(0xffffff, 2.3);
  key.position.set(-1.6, 2.6, 2.4);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  Object.assign(key.shadow.camera, { left: -0.7, right: 0.7, top: 1.3, bottom: -0.2, near: 0.5, far: 6 });
  key.shadow.normalBias = 0.015;
  const rim = new THREE.DirectionalLight(0xffc68a, 1.2);
  rim.position.set(1.8, 1.6, -2);
  const fill = new THREE.DirectionalLight(0xdfe8ff, 0.6);
  fill.position.set(2, 0.8, 2);
  scene.add(hemi, key, rim, fill);

  // El .glb viene en Y-arriba y en metros (la figura mide 1 m con su base).
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(glb, "");
  const model = gltf.scene;
  model.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = o.receiveShadow = true;
    o.material.metalness = 0;
    if (o.material.map) o.material.map.anisotropy = renderer.capabilities.getMaxAnisotropy();
  });

  // Pivote en el centro de la base para girar sobre su propio eje.
  const box = new THREE.Box3().setFromObject(model);
  const c = box.getCenter(new THREE.Vector3());
  model.position.set(-c.x, -box.min.y, -c.z);
  const H = box.max.y - box.min.y;
  const figure = new THREE.Group(); // balanceo y giro
  const hopper = new THREE.Group(); // saltos (squash & stretch)
  hopper.add(model);
  figure.add(hopper);
  scene.add(figure);

  // Sombra de contacto bajo la base
  const cv = document.createElement("canvas");
  cv.width = cv.height = 128;
  const g2 = cv.getContext("2d");
  const gr = g2.createRadialGradient(64, 64, 10, 64, 64, 64);
  gr.addColorStop(0, "rgba(0,0,0,0.5)");
  gr.addColorStop(1, "rgba(0,0,0,0)");
  g2.fillStyle = gr;
  g2.fillRect(0, 0, 128, 128);
  const blob = new THREE.Mesh(
    new THREE.PlaneGeometry(0.95, 0.95),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false })
  );
  blob.rotation.x = -Math.PI / 2;
  blob.position.y = -0.002;
  scene.add(blob);

  function setTheme(t) {
    const night = t === "dark";
    hemi.intensity = night ? 1.1 : 1.5;
    hemi.color.set(night ? 0xd2dcff : 0xffffff);
    key.intensity = night ? 2.0 : 2.4;
    rim.color.set(night ? 0xf6b058 : 0xffd9ae);
    rim.intensity = night ? 1.8 : 0.9;
    renderer.toneMappingExposure = night ? 1.0 : 1.05;
  }

  // Encuadre con aire arriba: el salto y la vuelta nunca se salen del canvas.
  const TOP = H * 1.22, BOTTOM = -H * 0.16; // aire para los saltos y para el borde delantero de la base
  const target = new THREE.Vector3(0, (TOP + BOTTOM) / 2, 0);
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    const fit = ((TOP - BOTTOM) / 2) / Math.tan((camera.fov * Math.PI) / 360);
    const d = fit * (camera.aspect < 0.85 ? 0.85 / camera.aspect : 1);
    camera.position.set(0, target.y + H * 0.12, d);
    camera.lookAt(target);
    camera.updateProjectionMatrix();
  }
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);

  // Puntero: gira la figura hacia el cursor y detecta hover sobre ella
  const ptr = { x: 0, y: 0, on: false };
  const ray = new THREE.Raycaster();
  let over = false;
  canvas.addEventListener("pointermove", (e) => {
    const r = canvas.getBoundingClientRect();
    ptr.x = ((e.clientX - r.left) / r.width) * 2 - 1;
    ptr.y = -((e.clientY - r.top) / r.height) * 2 + 1;
    ptr.on = true;
    ray.setFromCamera(new THREE.Vector2(ptr.x, ptr.y), camera);
    over = ray.intersectObject(figure, true).length > 0;
    canvas.style.cursor = over ? "pointer" : "";
  });
  canvas.addEventListener("pointerleave", () => { ptr.on = false; over = false; canvas.style.cursor = ""; });
  let spinT = -1;
  canvas.addEventListener("click", () => { if (over && spinT < 0) spinT = performance.now(); });

  let running = false, raf = 0;
  const t0 = performance.now();
  const io = new IntersectionObserver(([e]) => { running = e.isIntersecting; if (running) loop(); });
  io.observe(canvas);
  document.addEventListener("visibilitychange", () => { if (!document.hidden && running) loop(); });
  const loop = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(frame); };

  let ry = 0, rx = 0, hop = 0;
  const easeOut = (k) => 1 - Math.pow(1 - k, 4);
  function frame(now) {
    const t = (now - t0) / 1000;
    if (!reduceMotion) {
      // Entrada: sube desde abajo girando hasta mirar al frente
      const e = easeOut(Math.min(1, t / 1.5));
      const wantY = (ptr.on ? ptr.x * 0.55 : Math.sin(t * 0.5) * 0.22) - (1 - e) * Math.PI * 1.2;
      const wantX = ptr.on ? -ptr.y * 0.06 : 0;
      ry += (wantY - ry) * 0.07;
      rx += (wantX - rx) * 0.07;

      // Clic: una vuelta completa con salto
      let spin = 0, spinHop = 0;
      if (spinT > 0) {
        const k = (now - spinT) / 1000;
        if (k < 1) {
          spin = easeOut(k) * Math.PI * 2;
          spinHop = Math.sin(Math.min(1, k * 1.4) * Math.PI) * 0.12;
        } else spinT = -1;
      }
      figure.rotation.set(rx, ry + spin, 0);
      figure.position.y = -(1 - e) * 0.6;

      // Hover: saltitos con squash & stretch; en reposo, respira
      const wantHop = over ? Math.abs(Math.sin(t * 7)) * 0.05 : 0;
      hop += (wantHop - hop) * 0.25;
      const y = hop + spinHop;
      const stretch = 1 + y * 0.5;
      const side = 1 / Math.sqrt(stretch);
      hopper.position.y = y;
      hopper.scale.set(side, stretch * (1 + Math.sin(t * 2.2) * 0.008), side);
      const s = 1 - Math.min(0.5, y * 2.2);
      blob.scale.setScalar(s * Math.min(1, e + 0.2));
      blob.material.opacity = s * e;
    }
    renderer.render(scene, camera);
    if (running && !document.hidden) raf = requestAnimationFrame(frame);
  }

  setTheme(theme);
  resize();
  loop();
  return { setTheme, dispose() { cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); renderer.dispose(); } };
}
