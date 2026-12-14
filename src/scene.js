/* =========================================================================
   Estudio 3D interactivo · Rodrigo Alaya Cabrera
   -------------------------------------------------------------------------
   Una habitación isométrica de "arcilla" con los objetos de mi trabajo:
   el monitor muestra SIVET, la laptop tiene mi fondo de pantalla (abre "Sobre mí"), el casco y
   la placa ESP32 son MineGuard, el teléfono es Prezto, el servidor es el
   backend de Split Easy, la planta grande es PlantSync, la chica es Greeni
   y el teclado 50 % (negro, con la V roja) es Meca Paws. Al pasar el cursor el objeto
   se eleva; al hacer clic se abre su ficha. La lámpara cambia día/noche.

   Se compila con esbuild a un script clásico (js/scene.js) para que
   funcione al abrir index.html con doble clic (file://).
   ========================================================================= */
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import * as TEX from "./textures.js";
import { createAvatar } from "./avatar.js";

const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

/* ---------- Paleta de materiales (arcilla mate) ---------- */
const C = {
  wall: 0xe6e1d8, wallTrim: 0xbfb6a8, floor: 0xa7744b, floorEdge: 0x7d5534,
  rug: 0x2f5878, desk: 0x8b5a36, metal: 0x2a2c33, screen: 0x111318,
  chair: 0x3c4a63, chairSeat: 0x52627f, plant: 0x4f8f4b, plantDark: 0x3a7037,
  pot: 0xd48a58, hat: 0xf2b417, pcb: 0x1f6f43, chip: 0x1a1a1a, rack: 0x2c303d,
  book1: 0xc8463c, book2: 0x2f6db5, book3: 0xe2b33c, paper: 0xf4f1ea,
  bottle: 0xdfe8e6, label: 0x2b2018, mug: 0xf1efe9, lampShade: 0xf3e3c4,
};

const mat = (color, extra = {}) =>
  new THREE.MeshStandardMaterial({ color, roughness: 0.82, metalness: 0.02, ...extra });
const rbox = (w, h, d, r = 0.06, seg = 2) => new RoundedBoxGeometry(w, h, d, seg, r);

function mesh(geo, material, { x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, cast = true, receive = true } = {}) {
  const m = new THREE.Mesh(geo, material);
  m.position.set(x, y, z);
  m.rotation.set(rx, ry, rz);
  m.castShadow = cast;
  m.receiveShadow = receive;
  return m;
}

// Cilindro entre dos puntos (brazos, tubos de la bici, asas)
function tube(a, b, r, material) {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b);
  const m = mesh(new THREE.CylinderGeometry(r, r, va.distanceTo(vb), 10), material);
  m.position.copy(va).add(vb).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
  return m;
}

function screenTexture(src) {
  const t = new THREE.TextureLoader().load(src);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

/* Textura de canvas para el teléfono (Prezto) y el cielo de la ventana */
function canvasTexture(w, h, draw) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/* =========================================================================
   Construcción de la escena
   ========================================================================= */
function buildRoom(scene) {
  const parts = [];           // piezas que "caen" en la intro, en orden
  const interactive = [];     // grupos con userData.key

  const add = (obj, key = null, label = "") => {
    scene.add(obj);
    obj.userData.baseY = obj.position.y;
    parts.push(obj);
    if (key) {
      obj.userData.key = key;
      obj.userData.label = label;
      interactive.push(obj);
    }
    return obj;
  };

  /* --- Suelo con canto de madera --- */
  const floor = new THREE.Group();
  floor.add(mesh(rbox(10, 0.5, 10, 0.12), mat(C.floor), { y: -0.25 }));
  floor.add(mesh(rbox(10.02, 0.2, 10.02, 0.08), mat(C.floorEdge), { y: -0.55 }));
  // tablones
  for (let i = -4; i <= 4; i++) {
    floor.add(mesh(new THREE.BoxGeometry(0.02, 0.01, 10), mat(C.floorEdge), { x: i, y: 0.005, cast: false }));
  }
  add(floor);

  /* --- Paredes --- */
  const walls = new THREE.Group();
  walls.add(mesh(rbox(0.35, 6.2, 10, 0.08), mat(C.wall), { x: -5.18, y: 3.1 }));
  walls.add(mesh(rbox(10.35, 6.2, 0.35, 0.08), mat(C.wall), { x: -0.18, y: 3.1, z: -5.18 }));
  walls.add(mesh(new THREE.BoxGeometry(0.06, 0.25, 10), mat(C.wallTrim), { x: -4.98, y: 0.12 }));
  walls.add(mesh(new THREE.BoxGeometry(10, 0.25, 0.06), mat(C.wallTrim), { y: 0.12, z: -4.98 }));
  add(walls);

  /* --- Ventana con el cielo (noche: Lima con luna; día: cielo claro) --- */
  const sky = { night: null, day: null };
  sky.night = canvasTexture(256, 200, (g, w, h) => {
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, "#0b1030"); grd.addColorStop(1, "#2a3570");
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    g.fillStyle = "#f6f0d8"; g.beginPath(); g.arc(70, 52, 16, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#0b1030"; g.beginPath(); g.arc(78, 46, 14, 0, Math.PI * 2); g.fill();
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,255,${0.3 + Math.random() * 0.6})`; g.fillRect(Math.random() * w, Math.random() * h * 0.6, 1.5, 1.5); }
    // silueta de edificios
    g.fillStyle = "#151a3a";
    let x = 0; while (x < w) { const bw = 14 + Math.random() * 26, bh = 30 + Math.random() * 60; g.fillRect(x, h - bh, bw, bh); x += bw + 2; }
    g.fillStyle = "rgba(255,210,120,0.8)";
    for (let i = 0; i < 26; i++) g.fillRect(Math.random() * w, h - 10 - Math.random() * 60, 3, 3);
  });
  sky.day = canvasTexture(256, 200, (g, w, h) => {
    const grd = g.createLinearGradient(0, 0, 0, h);
    grd.addColorStop(0, "#8fc3ec"); grd.addColorStop(1, "#dbeefb");
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    g.fillStyle = "rgba(255,255,255,0.9)";
    [[60, 50, 22], [84, 46, 18], [180, 80, 20], [200, 76, 15]].forEach(([cx, cy, r]) => { g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.fill(); });
    g.fillStyle = "#b9c9d8";
    let x = 0; while (x < w) { const bw = 14 + Math.random() * 26, bh = 30 + Math.random() * 60; g.fillRect(x, h - bh, bw, bh); x += bw + 2; }
  });
  const windowGlass = new THREE.MeshBasicMaterial({ map: sky.night });
  const win = new THREE.Group();
  win.add(mesh(rbox(0.2, 2.5, 3.1, 0.05), mat(0xf4f1ea), { x: -4.95, y: 4.0, z: -1.8 }));
  win.add(mesh(new THREE.PlaneGeometry(2.8, 2.2), windowGlass, { x: -4.84, y: 4.0, z: -1.8, ry: Math.PI / 2, cast: false }));
  win.add(mesh(new THREE.BoxGeometry(0.08, 2.2, 0.07), mat(0xf4f1ea), { x: -4.8, y: 4.0, z: -1.8 }));
  win.add(mesh(new THREE.BoxGeometry(0.08, 0.07, 2.8), mat(0xf4f1ea), { x: -4.8, y: 4.0, z: -1.8 }));
  win.add(mesh(rbox(0.5, 0.12, 3.3, 0.04), mat(0xf4f1ea), { x: -4.75, y: 2.72, z: -1.8 }));
  add(win);

  /* --- Alfombra --- */
  add(mesh(new THREE.CylinderGeometry(2.7, 2.7, 0.05, 48), mat(C.rug), { x: 0.9, y: 0.03, z: -0.6, cast: false }));

  /* --- Escritorio --- */
  const desk = new THREE.Group();
  desk.add(mesh(rbox(5.6, 0.18, 2.3, 0.06), mat(C.desk), { x: 1.1, y: 2.6, z: -3.75 }));
  [[-1.55, -2.75], [3.75, -2.75], [-1.55, -4.75], [3.75, -4.75]].forEach(([x, z]) =>
    desk.add(mesh(rbox(0.14, 2.52, 0.14, 0.04), mat(C.metal), { x, y: 1.26, z })));
  desk.add(mesh(rbox(1.6, 0.9, 2.1, 0.05), mat(C.desk), { x: 3.05, y: 2.05, z: -3.75 }));
  add(desk);

  /* --- Monitor con SIVET --- */
  const monitor = new THREE.Group();
  monitor.position.set(1.1, 2.69, -4.35);
  monitor.add(mesh(rbox(0.9, 0.06, 0.55, 0.03), mat(C.metal), { y: 0.03 }));
  monitor.add(mesh(rbox(0.14, 0.9, 0.1, 0.03), mat(C.metal), { y: 0.5, z: -0.1 }));
  monitor.add(mesh(rbox(2.95, 1.85, 0.12, 0.06), mat(C.screen), { y: 1.55 }));
  const sivetScreen = new THREE.MeshBasicMaterial({ map: screenTexture(TEX.sivet), toneMapped: false });
  monitor.add(mesh(new THREE.PlaneGeometry(2.8, 1.72), sivetScreen, { y: 1.55, z: 0.065, cast: false }));
  add(monitor, "sivet", "SIVET · gestión para veterinarias");

  /* --- Laptop con Cuatro Mineros --- */
  const laptop = new THREE.Group();
  laptop.position.set(-0.75, 2.69, -3.35);
  laptop.rotation.y = 0.35;
  laptop.add(mesh(rbox(1.5, 0.06, 1.0, 0.03), mat(0xb9bec8, { metalness: 0.3, roughness: 0.5 }), { y: 0.03 }));
  const lid = new THREE.Group();
  lid.position.set(0, 0.06, -0.5);
  lid.rotation.x = -0.32;
  lid.add(mesh(rbox(1.5, 0.95, 0.04, 0.03), mat(0xb9bec8, { metalness: 0.3, roughness: 0.5 }), { y: 0.47 }));
  const wallScreen = new THREE.MeshBasicMaterial({ map: screenTexture(TEX.wallpaper), toneMapped: false });
  lid.add(mesh(new THREE.PlaneGeometry(1.38, 0.86), wallScreen, { y: 0.47, z: 0.022, cast: false }));
  laptop.add(lid);
  add(laptop, "sobre-mi", "Sobre mí · quién soy y mi GitHub");

  /* --- Teléfono con Prezto --- */
  const prezto = canvasTexture(180, 360, (g, w, h) => {
    g.fillStyle = "#121212"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#00e676"; g.font = "bold 30px sans-serif"; g.fillText("Prezto", 18, 48);
    for (let i = 0; i < 4; i++) {
      g.fillStyle = "rgba(255,255,255,0.08)"; g.fillRect(14, 90 + i * 64, w - 28, 54);
      g.fillStyle = "#00e676"; g.fillRect(22, 98 + i * 64, 38, 38);
      g.fillStyle = "rgba(255,255,255,0.7)"; g.fillRect(70, 104 + i * 64, 80, 8);
      g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(70, 120 + i * 64, 54, 7);
    }
  });
  // A la derecha del teclado, lejos de la laptop para que se vea entero
  const phone = new THREE.Group();
  phone.position.set(2.05, 2.69, -3.1);
  phone.rotation.set(0, -0.32, 0);
  phone.add(mesh(rbox(0.42, 0.05, 0.82, 0.04), mat(0x15171c), { y: 0.025 }));
  phone.add(mesh(new THREE.PlaneGeometry(0.36, 0.74), new THREE.MeshBasicMaterial({ map: prezto, toneMapped: false }), { y: 0.052, rx: -Math.PI / 2, cast: false }));
  add(phone, "prezto", "Prezto · marketplace P2P (Kotlin)");

  /* --- Teclado 50 % con Meca Paws: negro, solo la V en rojo --- */
  const kb = new THREE.Group();
  kb.position.set(1.08, 2.69, -3.22);
  kb.rotation.y = -0.06;
  const U = 0.095, GAP = 0.014;          // paso de una tecla (1u) y separación
  const keyMat = mat(0x1d1e23, { roughness: 0.6 });
  const vMat = mat(0xe0283c, { roughness: 0.5, emissive: 0x5a0610, emissiveIntensity: 0.35 });
  const keyGeo = new Map();              // una geometría por ancho de tecla
  const keyOf = (w) => {
    if (!keyGeo.has(w)) keyGeo.set(w, rbox(w * U - GAP, 0.045, U - GAP, 0.014, 1));
    return keyGeo.get(w);
  };
  // Filas de 12.5u: Tab QWERTYUIOP Borrar / Bloq ASDFGHJKL Enter / Shift ZXCVBNM ,. Shift / fila de espacio
  const rows = [
    [1.5, "Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P", 1],
    [1.75, "A", "S", "D", "F", "G", "H", "J", "K", "L", 1.75],
    [2.25, "Z", "X", "C", "V", "B", "N", "M", ",", ".", 1.25],
    [1.25, 1.25, 1.25, 6.25, 1.25, 1.25],
  ];
  const kbW = 12.5 * U, kbD = rows.length * U;
  kb.add(mesh(rbox(kbW + 0.07, 0.06, kbD + 0.07, 0.025), mat(0x0d0e11, { roughness: 0.5 }), { y: 0.03 }));
  rows.forEach((row, r) => {
    let x = -kbW / 2;
    const z = -kbD / 2 + (r + 0.5) * U;
    row.forEach((k) => {
      const w = typeof k === "number" ? k : 1;
      kb.add(mesh(keyOf(w), k === "V" ? vMat : keyMat, { x: x + (w * U) / 2, y: 0.082, z, cast: false }));
      x += w * U;
    });
  });
  add(kb, "meca-paws", "Meca Paws · mecanografía con música");

  /* --- Libros (trayectoria) y taza --- */
  const books = new THREE.Group();
  books.position.set(3.2, 2.69, -3.2);
  [[C.book1, 0.0, 0.1], [C.book2, 0.17, -0.12], [C.book3, 0.32, 0.18]].forEach(([c, y, r]) =>
    books.add(mesh(rbox(0.95, 0.16, 0.7, 0.03), mat(c), { y: y + 0.08, ry: r })));
  books.add(mesh(new THREE.CylinderGeometry(0.17, 0.15, 0.32, 20), mat(C.mug), { x: 0.05, y: 0.6, z: 0.05 }));
  add(books, "trayectoria", "Trayectoria y certificaciones");

  /* --- Lámpara de escritorio: cambia día / noche --- */
  const lamp = new THREE.Group();
  lamp.position.set(3.4, 2.69, -4.45);
  lamp.rotation.y = 0.6; // la pantalla mira hacia el frente del escritorio
  const lampMetal = mat(C.metal, { roughness: 0.45, metalness: 0.35 });
  const joint = (p) => mesh(new THREE.SphereGeometry(0.075, 14, 10), lampMetal, { x: p[0], y: p[1], z: p[2] });
  const pie = [0, 0.1, 0], codo = [0.2, 1.15, 0], cabeza = [-0.5, 1.58, 0];
  lamp.add(mesh(new THREE.CylinderGeometry(0.3, 0.34, 0.08, 28), lampMetal, { y: 0.04 }));
  lamp.add(joint(pie), joint(codo), joint(cabeza));
  lamp.add(tube(pie, codo, 0.04, lampMetal), tube(codo, cabeza, 0.04, lampMetal));
  // Pantalla cónica: cerrada por fuera, abierta hacia abajo, visible por dentro
  const dir = new THREE.Vector3(-0.42, -1, 0).normalize(); // hacia donde ilumina
  const shade = new THREE.Group();
  shade.position.set(...cabeza);
  shade.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir);
  const shadeOut = mat(C.lampShade, { roughness: 0.55 });
  shade.add(mesh(new THREE.CylinderGeometry(0.075, 0.105, 0.1, 16), lampMetal, { y: 0.03, cast: false }));
  shade.add(mesh(new THREE.CylinderGeometry(0.09, 0.36, 0.42, 32, 1, true), shadeOut, { y: -0.21, cast: false }));
  const shadeMat = mat(0xfff2d8, { emissive: 0xffc46b, emissiveIntensity: 1.4, side: THREE.DoubleSide });
  shade.add(mesh(new THREE.CylinderGeometry(0.085, 0.35, 0.41, 32, 1, true), shadeMat, { y: -0.21, cast: false, receive: false }));
  shade.add(mesh(new THREE.SphereGeometry(0.1, 16, 12), shadeMat, { y: -0.2, cast: false, receive: false }));
  lamp.add(shade);
  const bulb = new THREE.PointLight(0xffb85c, 18, 9, 1.6);
  bulb.position.copy(new THREE.Vector3(...cabeza).addScaledVector(dir, 0.6));
  bulb.castShadow = true;
  bulb.shadow.mapSize.set(512, 512);
  lamp.add(bulb);
  add(lamp, "lampara", "Lámpara · cambia día / noche");

  /* --- Silla --- */
  const chair = new THREE.Group();
  chair.position.set(1.2, 0, -1.35);
  chair.rotation.y = -0.18;
  chair.add(mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.1, 5), mat(C.metal), { y: 0.12 }));
  chair.add(mesh(new THREE.CylinderGeometry(0.08, 0.08, 1.4, 10), mat(C.metal), { y: 0.85 }));
  chair.add(mesh(rbox(1.5, 0.22, 1.4, 0.1), mat(C.chairSeat), { y: 1.62 }));
  chair.add(mesh(rbox(1.5, 1.9, 0.22, 0.1), mat(C.chair), { y: 2.6, z: 0.7, rx: 0.12 }));
  add(chair);

  /* --- Estante con MineGuard: casco, placa ESP32 y pisco --- */
  const shelf = new THREE.Group();
  shelf.add(mesh(rbox(1.2, 0.12, 3.8, 0.04), mat(C.desk), { x: -4.4, y: 3.3, z: 2.0 }));
  [0.6, 3.4].forEach((z) => shelf.add(mesh(new THREE.BoxGeometry(0.5, 0.4, 0.08), mat(C.metal), { x: -4.75, y: 3.06, z })));
  add(shelf);

  /* --- Cuadro en la pared, sobre el estante: "Hora de Vane" --- */
  // Marco de madera oscura, paspartú claro y la ilustración. La imagen tiene un
  // poco de brillo propio para que se vea también en el modo noche.
  const frame = new THREE.Group();
  frame.position.set(-4.96, 4.95, 1.95);
  frame.rotation.y = Math.PI / 2; // mira hacia el cuarto
  const art = screenTexture(TEX.cuadro);
  frame.add(mesh(rbox(1.92, 1.92, 0.09, 0.03), mat(0x2a1f1a, { roughness: 0.55 }), { z: 0.02 }));
  frame.add(mesh(new THREE.PlaneGeometry(1.72, 1.72), mat(0xf3efe6, { roughness: 0.9 }), { z: 0.068, cast: false }));
  frame.add(mesh(new THREE.PlaneGeometry(1.48, 1.48),
    new THREE.MeshStandardMaterial({ map: art, emissiveMap: art, emissive: 0xffffff, emissiveIntensity: 0.5, roughness: 0.7 }),
    { z: 0.072, cast: false }));
  add(frame, "cuadro", "");
  frame.userData.secret = true; // easter egg: no se resalta ni muestra etiqueta

  const mineguard = new THREE.Group();
  mineguard.position.set(-4.35, 3.36, 1.1);
  // casco de seguridad
  mineguard.add(mesh(new THREE.SphereGeometry(0.48, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2), mat(C.hat, { roughness: 0.45 }), { y: 0.05 }));
  mineguard.add(mesh(new THREE.CylinderGeometry(0.66, 0.66, 0.05, 28), mat(C.hat, { roughness: 0.45 }), { y: 0.06 }));
  mineguard.add(mesh(rbox(0.08, 0.18, 0.5, 0.03), mat(C.hat, { roughness: 0.45 }), { y: 0.48 }));
  // placa ESP32 con LED que parpadea
  const pcb = new THREE.Group();
  pcb.position.set(0.05, 0.0, 1.1);
  pcb.add(mesh(rbox(0.7, 0.06, 0.45, 0.015), mat(C.pcb), { y: 0.03 }));
  pcb.add(mesh(rbox(0.3, 0.06, 0.24, 0.01), mat(0xb8bcc4, { metalness: 0.6, roughness: 0.35 }), { x: -0.08, y: 0.09 }));
  pcb.add(mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.08, 16), mat(0x6a90b8), { x: 0.2, y: 0.1, z: -0.08 }));
  pcb.add(mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.08, 16), mat(0x6a90b8), { x: 0.2, y: 0.1, z: 0.1 }));
  const ledMat = new THREE.MeshBasicMaterial({ color: 0xff3b30, toneMapped: false });
  pcb.add(mesh(new THREE.SphereGeometry(0.035, 10, 8), ledMat, { x: 0.28, y: 0.08, z: -0.18, cast: false }));
  const ledLight = new THREE.PointLight(0xff3b30, 1.2, 1.6, 2);
  ledLight.position.set(0.28, 0.2, -0.18);
  pcb.add(ledLight);
  mineguard.add(pcb);
  add(mineguard, "mineguard", "MineGuard · IoT para minería");

  const bottle = new THREE.Group();
  bottle.position.set(-4.35, 3.36, 3.25);
  const glass = new THREE.MeshPhysicalMaterial({ color: C.bottle, roughness: 0.1, transmission: 0.6, thickness: 0.3, transparent: true, opacity: 0.85 });
  bottle.add(mesh(new THREE.CylinderGeometry(0.22, 0.24, 0.8, 24), glass, { y: 0.4 }));
  bottle.add(mesh(new THREE.CylinderGeometry(0.09, 0.16, 0.25, 20), glass, { y: 0.92 }));
  bottle.add(mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.16, 16), mat(C.label), { y: 1.1 }));
  bottle.add(mesh(new THREE.CylinderGeometry(0.235, 0.235, 0.32, 24, 1, true), mat(0xefe4cf), { y: 0.38 }));
  add(bottle, "cuatro-mineros", "Cuatro Mineros · pisco de Ica");

  /* --- Servidor (backend de Split Easy) con LEDs --- */
  const rack = new THREE.Group();
  rack.position.set(-3.75, 0, -3.65);
  rack.add(mesh(rbox(1.3, 2.3, 1.2, 0.06), mat(C.rack), { y: 1.15 }));
  const rackLeds = [];
  for (let i = 0; i < 5; i++) {
    rack.add(mesh(rbox(1.08, 0.3, 0.04, 0.02), mat(0x3a3f50), { y: 0.45 + i * 0.4, z: 0.6 }));
    const l = new THREE.MeshBasicMaterial({ color: 0x34d17a, toneMapped: false });
    rackLeds.push(l);
    rack.add(mesh(new THREE.BoxGeometry(0.08, 0.05, 0.02), l, { x: 0.4, y: 0.45 + i * 0.4, z: 0.625, cast: false }));
  }
  add(rack, "split-easy", "Split Easy · API en Spring Boot");

  /* --- Planta grande (PlantSync) --- */
  const plant = new THREE.Group();
  plant.position.set(-3.7, 0, 3.6);
  plant.add(mesh(new THREE.CylinderGeometry(0.6, 0.45, 1.0, 24), mat(C.pot), { y: 0.5 }));
  plant.add(mesh(new THREE.CylinderGeometry(0.56, 0.56, 0.06, 24), mat(0x4a3424), { y: 0.98 }));
  const leaves = new THREE.Group();
  leaves.position.y = 1.0;
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2;
    const leaf = mesh(new THREE.SphereGeometry(0.42, 14, 10), mat(i % 2 ? C.plant : C.plantDark), { x: Math.cos(a) * 0.38, y: 0.75 + (i % 3) * 0.3, z: Math.sin(a) * 0.38 });
    leaf.scale.set(0.55, 1.4, 0.3);
    leaf.rotation.set(Math.sin(a) * 0.5, -a, Math.cos(a) * 0.5);
    leaves.add(leaf);
  }
  plant.add(leaves);
  // Sensor IoT clavado en la maceta: PlantSync mide humedad y temperatura
  plant.add(mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.5, 8), mat(C.metal), { x: 0.3, y: 1.15, z: 0.22, rz: -0.12 }));
  plant.add(mesh(rbox(0.22, 0.14, 0.08, 0.025), mat(0xf3f1ea), { x: 0.33, y: 1.42, z: 0.22 }));
  plant.add(mesh(new THREE.SphereGeometry(0.025, 8, 6), new THREE.MeshBasicMaterial({ color: 0x5be37d }), { x: 0.33, y: 1.43, z: 0.265, cast: false }));
  add(plant, "plantsync", "PlantSync · plantas con IA e IoT");

  /* --- Planta chica (Greeni) --- */
  const sprout = new THREE.Group();
  sprout.position.set(-2.45, 0, 4.05);
  sprout.add(mesh(new THREE.CylinderGeometry(0.32, 0.24, 0.5, 20), mat(0xece6da), { y: 0.25 }));
  sprout.add(mesh(new THREE.CylinderGeometry(0.29, 0.29, 0.04, 20), mat(0x4a3424), { y: 0.49 }));
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2 + 0.3;
    const leaf = mesh(new THREE.SphereGeometry(0.22, 12, 8), mat(i % 2 ? 0x8cc26a : 0x6aa84f), { x: Math.cos(a) * 0.14, y: 0.72 + (i % 2) * 0.1, z: Math.sin(a) * 0.14 });
    leaf.scale.set(0.5, 1.15, 0.28);
    leaf.rotation.set(Math.sin(a) * 0.7, -a, Math.cos(a) * 0.7);
    sprout.add(leaf);
  }
  add(sprout, "greeni", "Greeni · cuidado de plantas");

  /* --- Tubo entre dos puntos (para el cuadro de la bicicleta) --- */
  /* --- Bicicleta (BikeShare: microservicios en Azure) --- */
  const bike = new THREE.Group();
  bike.position.set(3.15, 0, 3.55);
  bike.rotation.y = 0.35;
  const tire = mat(0x1b1c20, { roughness: 0.6 });
  const frameMat = mat(0xf2c46b, { roughness: 0.45, metalness: 0.2 });
  [-0.8, 0.8].forEach((x) => {
    bike.add(mesh(new THREE.TorusGeometry(0.56, 0.07, 10, 32), tire, { x, y: 0.63 }));
    bike.add(mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.16, 10), mat(C.metal), { x, y: 0.63, rx: Math.PI / 2 }));
  });
  const rear = [-0.8, 0.63, 0], front = [0.8, 0.63, 0], crank = [-0.05, 0.63, 0], seat = [-0.3, 1.45, 0], head = [0.55, 1.42, 0];
  [[rear, crank], [crank, seat], [seat, head], [crank, head], [rear, seat], [head, front]].forEach(([a, b]) => bike.add(tube(a, b, 0.045, frameMat)));
  bike.add(mesh(rbox(0.42, 0.08, 0.2, 0.04), mat(0x1b1c20), { x: -0.33, y: 1.53 }));
  bike.add(tube([0.55, 1.42, 0], [0.5, 1.65, 0], 0.04, frameMat));
  bike.add(tube([0.5, 1.65, -0.32], [0.5, 1.65, 0.32], 0.035, mat(C.metal)));
  bike.add(mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.05, 16), mat(C.metal), { x: -0.05, y: 0.63, rx: Math.PI / 2 }));
  add(bike, "bikeshare", "BikeShare · microservicios en Azure");

  /* --- Maqueta de casa sobre el servidor (EasyHouse: crédito hipotecario) --- */
  const house = new THREE.Group();
  house.position.set(-3.7, 2.3, -3.6);
  house.rotation.y = 0.5;
  house.add(mesh(rbox(0.8, 0.55, 0.62, 0.03), mat(0xf3f4f6), { y: 0.28 }));
  // tejado: prisma triangular (cilindro de 3 lados acostado, con la arista arriba)
  house.add(mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.92, 3), mat(0x1d2a44), { y: 0.76, rx: -Math.PI / 2, rz: Math.PI / 2 }));
  house.add(mesh(rbox(0.16, 0.26, 0.03, 0.01), mat(0x3b82f6), { y: 0.14, z: 0.31 }));
  [-0.22, 0.22].forEach((x) => house.add(mesh(rbox(0.14, 0.14, 0.03, 0.01), mat(0x9cc3ff, { emissive: 0x3b82f6, emissiveIntensity: 0.3 }), { x, y: 0.33, z: 0.31 })));
  house.add(mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.05, 24), mat(0xf2b417, { metalness: 0.6, roughness: 0.3 }), { x: 0.62, y: 0.21, z: 0.1, rx: Math.PI / 2 - 0.2 }));
  add(house, "easyhouse", "EasyHouse · simulador hipotecario");

  /* --- Maleta de viaje (TripMatch) --- */
  const bag = new THREE.Group();
  bag.position.set(1.55, 0, 3.75);
  bag.rotation.y = -0.45;
  bag.add(mesh(rbox(0.95, 1.15, 0.45, 0.1), mat(0x2a9d97), { y: 0.68 }));
  bag.add(mesh(rbox(0.97, 0.12, 0.47, 0.04), mat(0xf07c2b), { y: 0.82 }));
  bag.add(tube([-0.18, 1.25, 0], [-0.18, 1.6, 0], 0.03, mat(C.metal)));
  bag.add(tube([0.18, 1.25, 0], [0.18, 1.6, 0], 0.03, mat(C.metal)));
  bag.add(tube([-0.2, 1.6, 0], [0.2, 1.6, 0], 0.04, mat(C.metal)));
  [-0.32, 0.32].forEach((x) => bag.add(mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.06, 12), mat(0x1b1c20), { x, y: 0.06, z: 0.12, rz: Math.PI / 2 })));
  add(bag, "tripmatch", "TripMatch · viajes con agencias locales");

  /* --- Avión de papel flotando: contacto --- */
  const plane = new THREE.Group();
  plane.position.set(3.2, 6.6, 2.6);
  const paper = mat(C.paper, { side: THREE.DoubleSide, roughness: 0.9 });
  const wingGeo = new THREE.BufferGeometry();
  wingGeo.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, -0.7, 0, 0, 0.7, 0.55, 0.05, 0.55, 0, 0, -0.7, 0, 0, 0.7, -0.55, 0.05, 0.55, 0, 0, -0.7, 0, 0, 0.7, 0, -0.25, 0.55], 3));
  wingGeo.computeVertexNormals();
  plane.add(mesh(wingGeo, paper, { cast: false })); // se mueve siempre: sin sombra para no recalcularla
  plane.rotation.set(0.1, 0.8, 0.05);
  add(plane, "contacto", "Escríbeme");

  return { parts, interactive, windowGlass, sky, shadeMat, bulb, ledMat, ledLight, rackLeds, leaves, plane, picture: frame };
}

/* =========================================================================
   Estudio: cámara, luces, interacción, bucle
   ========================================================================= */
export function createStudio(canvas, { onSelect = () => {}, onHover = () => {}, theme = "dark", textEdge = null } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  // Sombras estáticas: solo se recalculan cuando algo se mueve (intro, hover, tema).
  renderer.shadowMap.autoUpdate = false;
  let shadowDirty = true;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();

  // Cámara ortográfica isométrica
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 200);
  const target = new THREE.Vector3(-0.2, 2.2, -0.6);
  const baseAz = Math.PI / 4, baseEl = 0.6, dist = 40;
  let az = baseAz, el = baseEl, zoom = 1;

  // Luces
  const hemi = new THREE.HemisphereLight(0xbfd4ff, 0x3a2a20, 0.5);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffffff, 1);
  sun.position.set(-14, 16, -4);
  sun.target.position.set(0, 0, 0);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 50 });
  sun.shadow.bias = -0.0008;
  sun.shadow.normalBias = 0.02;
  scene.add(sun, sun.target);
  const fill = new THREE.DirectionalLight(0xffffff, 0.35);
  fill.position.set(12, 10, 14);
  scene.add(fill);
  const screenGlow = new THREE.PointLight(0x8fb4ff, 4, 6, 2);
  screenGlow.position.set(1.1, 4.1, -3.4);
  scene.add(screenGlow);

  const room = buildRoom(scene);

  /* --- Tema: día o noche --- */
  function setTheme(t) {
    const night = t === "dark";
    room.windowGlass.map = night ? room.sky.night : room.sky.day;
    room.windowGlass.needsUpdate = true;
    hemi.intensity = night ? 0.45 : 1.25;
    hemi.color.set(night ? 0x9fb6ff : 0xfff4e6);
    sun.color.set(night ? 0x9db4ff : 0xfff1d6);
    sun.intensity = night ? 0.9 : 2.6;
    fill.intensity = night ? 0.25 : 0.7;
    room.bulb.intensity = night ? 22 : 0;
    room.bulb.castShadow = night; // de día la lámpara no proyecta: 6 pasadas menos
    shadowDirty = true;
    room.shadeMat.emissiveIntensity = night ? 1.4 : 0;
    screenGlow.intensity = night ? 5 : 0.5;
    renderer.toneMappingExposure = night ? 1.05 : 1.0;
    needsRender = true;
  }

  /* --- Tamaño --- */
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    const aspect = w / h;
    // encuadre: la habitación ocupa ~ 15 unidades; en pantallas angostas se aleja.
    // En escritorio la habitación se centra en el espacio libre a la derecha del
    // texto (textEdge = px donde termina el texto); si ese espacio es chico, como
    // en laptops de 13", la cámara se aleja para que el cuarto quepa sin taparse.
    const wide = aspect >= 1.15;
    let view = wide ? 7.75 : Math.max(7.0, 8.0 / aspect);
    let shift = 0;
    if (wide) {
      const ROOM_W = 15.2; // ancho visible del cuarto en unidades de cámara
      const edge = Math.min(Math.max(textEdge ? textEdge() : w * 0.4, w * 0.25), w * 0.55);
      const free = w - edge;
      view = Math.max(view, (ROOM_W * h) / (2 * free));
      shift = (edge + free / 2 - w / 2) * ((2 * view * aspect) / w);
    }
    camera.left = -view * aspect - shift; camera.right = view * aspect - shift;
    // el cuarto baja un poco para no quedar bajo la barra de navegación
    camera.top = view * 1.05; camera.bottom = -view * 0.95;
    camera.updateProjectionMatrix();
    needsRender = true;
  }
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);

  /* --- Interacción: raycast sobre objetos con userData.key --- */
  const ray = new THREE.Raycaster();
  const ndc = new THREE.Vector2(9, 9);
  let hovered = null;
  let pointer = { x: 0, y: 0, inside: false };

  const rootOf = (obj) => { while (obj && !obj.userData.key) obj = obj.parent; return obj; };
  function pick() {
    ray.setFromCamera(ndc, camera);
    const hits = ray.intersectObjects(room.interactive, true);
    return hits.length ? rootOf(hits[0].object) : null;
  }
  function setNdc(e) {
    const r = canvas.getBoundingClientRect();
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    pointer = { x: e.clientX - r.left, y: e.clientY - r.top, inside: true };
  }
  canvas.addEventListener("pointermove", (e) => {
    setNdc(e);
    const hit = pick();
    const h = hit && hit.userData.secret ? null : hit; // el cuadro no se delata al pasar el cursor
    if (h !== hovered) {
      hovered = h;
      canvas.style.cursor = h ? "pointer" : "";
      onHover(h ? { key: h.userData.key, label: h.userData.label } : null, pointer);
    } else if (h) onHover({ key: h.userData.key, label: h.userData.label }, pointer);
  });
  canvas.addEventListener("pointerleave", () => { hovered = null; pointer.inside = false; canvas.style.cursor = ""; onHover(null); });
  canvas.addEventListener("click", (e) => {
    setNdc(e);
    const h = pick();
    if (h) onSelect(h.userData.key, { x: e.clientX, y: e.clientY });
  });

  /* --- Easter egg: corazones rojos que salen del borde de arriba del cuadro --- */
  // Son planos dentro del cuadro, así que siguen su misma orientación en la pared.
  const heartGeo = (() => {
    const s = new THREE.Shape();
    s.moveTo(5, 5);
    s.bezierCurveTo(5, 5, 4, 0, 0, 0);
    s.bezierCurveTo(-6, 0, -6, 7, -6, 7);
    s.bezierCurveTo(-6, 11, -3, 15.4, 5, 19);
    s.bezierCurveTo(12, 15.4, 16, 11, 16, 7);
    s.bezierCurveTo(16, 7, 16, 0, 10, 0);
    s.bezierCurveTo(7, 0, 5, 5, 5, 5);
    const g = new THREE.ShapeGeometry(s, 10);
    g.translate(-5, -9.5, 0);
    g.scale(1 / 21, -1 / 21, 1); // ~1 unidad de ancho, con la punta hacia abajo
    return g;
  })();
  const heartMat = new THREE.MeshBasicMaterial({ color: 0xb8230a, side: THREE.DoubleSide, transparent: true, depthWrite: false, toneMapped: false });
  const hearts = [];
  function burstHearts() {
    const now = performance.now();
    const n = reduceMotion ? 6 : 14;
    for (let i = 0; i < n; i++) {
      const m = new THREE.Mesh(heartGeo, heartMat.clone());
      m.userData = {
        t0: now + i * 95 + Math.random() * 120,
        life: 1600 + Math.random() * 900,
        x: (Math.random() * 2 - 1) * 0.8,
        rise: 0.9 + Math.random() * 1.0,
        size: 0.22 + Math.random() * 0.14,
        sway: Math.random() * Math.PI * 2,
        swayAmp: 0.04 + Math.random() * 0.08,
      };
      m.position.set(m.userData.x, 0.98, 0.08);
      m.scale.setScalar(0.0001);
      m.material.opacity = 0;
      room.picture.add(m);
      hearts.push(m);
    }
  }
  function updateHearts(now) {
    for (let i = hearts.length - 1; i >= 0; i--) {
      const m = hearts[i], u = m.userData;
      const k = (now - u.t0) / u.life;
      if (k < 0) continue;
      if (k >= 1) { room.picture.remove(m); m.material.dispose(); hearts.splice(i, 1); continue; }
      const pop = Math.min(1, k / 0.14);
      m.scale.setScalar(u.size * easeOutBack(pop));
      m.position.set(u.x + Math.sin(u.sway + k * 6) * u.swayAmp, 1.0 + k * u.rise, 0.08 + k * 0.1);
      m.rotation.z = Math.sin(u.sway + k * 5) * 0.22;
      m.material.opacity = k < 0.6 ? 1 : 1 - (k - 0.6) / 0.4;
    }
  }

  /* --- Intro: las piezas caen en orden con un rebote leve --- */
  const t0 = performance.now();
  const easeOutBack = (x) => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  room.parts.forEach((p, i) => { p.userData.delay = i * 55; p.userData.hover = 0; });

  /* --- Bucle (se pausa fuera de pantalla o con la pestaña oculta) --- */
  let running = true, needsRender = true, raf = 0;
  const io = new IntersectionObserver(([e]) => { running = e.isIntersecting; if (running) loop(); });
  io.observe(canvas);
  document.addEventListener("visibilitychange", () => { if (!document.hidden && running) loop(); });

  function loop() {
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(frame);
  }

  function frame(now) {
    const t = now - t0;
    const intro = !reduceMotion && t < 2400;

    // Cámara: parallax suave con el puntero
    const tx = pointer.inside ? (pointer.x / canvas.clientWidth - 0.5) : 0;
    const ty = pointer.inside ? (pointer.y / canvas.clientHeight - 0.5) : 0;
    az += ((baseAz + tx * 0.18) - az) * 0.06;
    el += ((baseEl - ty * 0.08) - el) * 0.06;
    const zTarget = intro ? 0.82 + 0.18 * Math.min(1, t / 2000) : 1;
    zoom += (zTarget - zoom) * 0.08;
    camera.zoom = zoom;
    camera.position.set(
      target.x + dist * Math.cos(el) * Math.sin(az),
      target.y + dist * Math.sin(el),
      target.z + dist * Math.cos(el) * Math.cos(az));
    camera.lookAt(target);
    camera.updateProjectionMatrix();

    // Piezas: caída de intro + elevación al hover
    room.parts.forEach((p) => {
      const k = reduceMotion ? 1 : Math.min(1, Math.max(0, (t - p.userData.delay) / 700));
      const drop = (1 - easeOutBack(k)) * 6;
      const want = p === hovered ? 1 : 0;
      p.userData.hover += (want - p.userData.hover) * 0.18;
      const lift = p.userData.hover * 0.22;
      p.position.y = p.userData.baseY + drop + lift;
      const s = (k < 1 ? 0.6 + 0.4 * easeOutBack(k) : 1) * (1 + p.userData.hover * 0.05);
      p.scale.setScalar(s);
    });

    // Detalles vivos
    if (!reduceMotion) {
      const blink = Math.sin(t / 260) > 0.2 ? 1 : 0.08;
      room.ledMat.color.setRGB(blink, 0.23 * blink, 0.19 * blink);
      room.ledLight.intensity = 1.2 * blink;
      room.rackLeds.forEach((m, i) => m.color.setHex(Math.sin(t / (180 + i * 70) + i) > -0.3 ? 0x34d17a : 0x0d3b22));
      room.leaves.rotation.z = Math.sin(t / 1400) * 0.04;
      room.plane.position.y = room.plane.userData.baseY + Math.sin(t / 700) * 0.18 + (room.plane === hovered ? 0.22 : 0);
      room.plane.rotation.z = 0.05 + Math.sin(t / 900) * 0.08;
    }

    if (hearts.length) updateHearts(performance.now());

    const moving = intro || room.parts.some((p) => Math.abs((p === hovered ? 1 : 0) - p.userData.hover) > 0.005);
    if (moving || shadowDirty) { renderer.shadowMap.needsUpdate = true; shadowDirty = false; }
    renderer.render(scene, camera);
    if (running && !document.hidden) raf = requestAnimationFrame(frame);
  }

  setTheme(theme);
  resize();
  loop();

  return { setTheme, resize, hearts: burstHearts, dispose() { cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); renderer.dispose(); } };
}

// API global para el script principal (script clásico, sin módulos)
window.Studio = { create: createStudio, createAvatar };
window.dispatchEvent(new Event("studio:ready"));
