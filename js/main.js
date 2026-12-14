/* =====================================================================
   Portafolio · Rodrigo Alaya Cabrera
   JavaScript puro. Módulos pequeños, cada uno con una sola tarea:
   1. Tema claro/oscuro        5. Ventana de proyecto (dialog)
   2. Nombre letra por letra   6. Estudio 3D (conexión con scene.js)
   3. Revelado con scroll      7. Navegación (ocultar al bajar, activo)
   4. Inclinación de tarjetas  8. Año del pie
   ===================================================================== */
(() => {
  "use strict";

  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = matchMedia("(hover: hover) and (pointer: fine)").matches;

  // Traduce textos armados aquí (js/i18n.js); sin ese archivo quedan en español
  const L = (s) => (window.I18N ? window.I18N.t(s) : s);

  let studio = null; // instancia de la escena 3D cuando esté lista
  let avatar = null; // avatar 3D de la sección Contacto

  /* ---------- 1. Tema -------------------------------------------------- */
  const themeBtn = $("[data-theme-toggle]");
  const themeMeta = $('meta[name="theme-color"]');

  function applyTheme(t) {
    root.dataset.theme = t;
    localStorage.setItem("theme", t);
    themeBtn.setAttribute("aria-label", t === "dark" ? "Cambiar a modo claro" : "Cambiar a modo oscuro");
    themeMeta.setAttribute("content", t === "dark" ? "#11142b" : "#e8edf4");
    if (studio) studio.setTheme(t);
    if (avatar && avatar.setTheme) avatar.setTheme(t);
    loadLogos(t);
  }

  // Logos PNG originales: solo se descarga el del tema activo (pesan ~3 MB
  // cada uno); el otro se pide la primera vez que se cambia de tema.
  function loadLogos(t) {
    const want = t === "dark" ? ".logo__img--dark" : ".logo__img--light";
    $$(want).forEach((img) => { if (!img.getAttribute("src")) img.src = img.dataset.logoSrc; });
  }
  const toggleTheme = () => applyTheme(root.dataset.theme === "dark" ? "light" : "dark");
  themeBtn.addEventListener("click", toggleTheme);
  applyTheme(root.dataset.theme || "dark");

  /* ---------- 2. Nombre letra por letra -------------------------------- */
  // Divide el texto en palabras y letras; cada letra recibe su índice (--i)
  // para escalonar la animación definida en CSS.
  $$("[data-split-letters]").forEach((el) => {
    const text = el.textContent.trim();
    el.setAttribute("aria-label", text);
    el.textContent = "";
    let i = 0;
    text.split(" ").forEach((word, w) => {
      const wEl = document.createElement("span");
      wEl.className = "word";
      wEl.setAttribute("aria-hidden", "true");
      for (const ch of word) {
        const c = document.createElement("span");
        c.className = "ch";
        c.textContent = ch;
        c.style.setProperty("--i", i++);
        wEl.append(c);
      }
      el.append(wEl);
      if (w < text.split(" ").length - 1) el.append(" ");
    });
  });

  /* ---------- 3. Revelado con scroll ----------------------------------- */
  // Índice para el escalonado de la cuadrícula y de las listas.
  $$("[data-grid] > li").forEach((li, i) => li.style.setProperty("--i", i % 3));
  $$(".xp li, .side > *, .also li, .contact__title, .contact__mail, .contact__links, .cblock").forEach((el, i) => {
    el.dataset.reveal = "";
    el.style.setProperty("--i", i % 4);
  });

  const revealTargets = $$(".h-section, [data-grid] > li, [data-reveal]");
  if ("IntersectionObserver" in window && !reduceMotion) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.12 });
    revealTargets.forEach((el) => io.observe(el));
  } else {
    revealTargets.forEach((el) => el.classList.add("is-in"));
  }

  /* ---------- 4. Inclinación de tarjetas ------------------------------- */
  // Inclinación 3D leve que sigue al cursor. Solo con ratón y sin
  // preferencia de movimiento reducido.
  if (finePointer && !reduceMotion) {
    $$(".card").forEach((card) => {
      card.addEventListener("pointermove", (e) => {
        const r = card.getBoundingClientRect();
        const px = (e.clientX - r.left) / r.width - 0.5;
        const py = (e.clientY - r.top) / r.height - 0.5;
        card.style.setProperty("--ry", `${px * 7}deg`);
        card.style.setProperty("--rx", `${-py * 7}deg`);
      });
      card.addEventListener("pointerleave", () => {
        card.style.removeProperty("--ry");
        card.style.removeProperty("--rx");
      });
    });
  }

  /* ---------- 5. Ventana de proyecto ----------------------------------- */
  const win = $("[data-win]");
  const winTitle = $("[data-win-title]");
  const winBody = $("[data-win-body]");
  const TITLES = {
    sivet: "SIVET", tripmatch: "TripMatch", easyhouse: "EasyHouse", bikeshare: "BikeShare", mineguard: "MineGuard", "cuatro-mineros": "Cuatro Mineros",
    "split-easy": "Split Easy", prezto: "Prezto", novacode: "NovaCode",
    greeni: "Greeni", "meca-paws": "Meca Paws", "sobre-mi": "Sobre mí", plantsync: "PlantSync",
  };
  let lastFocus = null;

  // Abre la ficha `key`. `from` = punto de pantalla desde el que crece.
  function openProject(key, from) {
    const tpl = document.getElementById(`p-${key}`);
    if (!tpl) return;
    lastFocus = document.activeElement;
    winTitle.textContent = TITLES[key] || key;
    winBody.replaceChildren(tpl.content.cloneNode(true));
    winBody.scrollTop = 0;
    skeletonImages(winBody);
    if (key === "sobre-mi") loadGitHub(winBody);

    win.classList.remove("is-closing");
    win.showModal();

    // Origen de la animación relativo a la ventana ya posicionada
    const r = win.getBoundingClientRect();
    const fx = from ? from.x : innerWidth / 2;
    const fy = from ? from.y : innerHeight / 2;
    win.style.setProperty("--ox", `${fx - r.left}px`);
    win.style.setProperty("--oy", `${fy - r.top}px`);
    win.classList.remove("is-anim");
    void win.offsetWidth; // reinicia la animación
    win.classList.add("is-anim", "is-open");
    history.replaceState(null, "", `#${key}`);
  }

  function closeProject() {
    if (!win.open || win.classList.contains("is-closing")) return;
    const done = () => {
      win.classList.remove("is-closing", "is-anim", "is-open");
      win.close();
      history.replaceState(null, "", location.pathname + location.search);
      if (lastFocus) lastFocus.focus({ preventScroll: true });
    };
    if (reduceMotion) return done();
    win.classList.add("is-closing");
    setTimeout(done, 240); // dura lo mismo que @keyframes win-out
  }

  // Delegado: también sirve para los botones que se crean después (Stack).
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-open]");
    if (!btn) return;
    const r = btn.getBoundingClientRect();
    openProject(btn.dataset.open, { x: r.left + r.width / 2, y: r.top + r.height / 2 });
  });
  $("[data-win-close]").addEventListener("click", closeProject);
  // Esc: animamos el cierre en lugar del cierre seco del navegador
  win.addEventListener("cancel", (e) => { e.preventDefault(); closeProject(); });
  // Clic en el fondo oscuro cierra
  win.addEventListener("click", (e) => { if (e.target === win) closeProject(); });

  // Enlace directo: /#sivet abre esa ficha
  const hashKey = location.hash.slice(1);
  if (TITLES[hashKey]) requestAnimationFrame(() => openProject(hashKey));

  /* ---------- 5b. Skeletons de carga ----------------------------------- */
  // Mientras una imagen baja, muestra un bloque con brillo (CSS .is-loading)
  // del mismo tamaño; al terminar aparece con un fundido.
  function skeletonImages(scope = document) {
    scope.querySelectorAll(".card__img img, .chapter__img img, .w-hero img, .w-gallery img").forEach((img) => {
      if (img.complete && img.naturalWidth) return;
      img.classList.add("is-loading");
      const done = () => img.classList.remove("is-loading");
      img.addEventListener("load", done, { once: true });
      img.addEventListener("error", done, { once: true });
    });
  }
  skeletonImages();
  // Logo: brillo hasta que el PNG del tema activo termina de bajar
  $$(".logo").forEach((logo) => {
    logo.classList.add("is-loading");
    const check = () => {
      const want = logo.querySelector(root.dataset.theme === "dark" ? ".logo__img--dark" : ".logo__img--light");
      if (want && want.complete && want.naturalWidth) logo.classList.remove("is-loading");
    };
    logo.querySelectorAll("img").forEach((i) => i.addEventListener("load", check));
    check();
  });

  /* ---------- 5c. "Sobre mí": mi GitHub en vivo ------------------------ */
  // Pide perfil y repos a la API pública (sin token: 60 consultas/hora por
  // visitante) y guarda 30 min en sessionStorage. Si falla, usa la foto fija.
  const GH_USER = "ALAYA1803";
  const GH_SNAPSHOT = {
    user: { public_repos: 26, created_at: "2023-04-11T16:25:54Z" },
    repos: [
      ["Meca-Paws", "JavaScript", "2026-12-13"], ["landing-cuatro.mineros", "JavaScript", "2026-12-07"],
      ["inivtacion-Luis", "CSS", "2026-11-17"], ["Mineguard-Landing", "HTML", "2026-07-17"],
      ["prezto-app", "Kotlin", "2026-07-14"], ["prezto-back", "Kotlin", "2026-07-14"],
      ["sivet-app", "TypeScript", "2026-06-28"], ["sivet-backend", "Java", "2026-06-28"],
      ["NovaCode-landing", "TypeScript", "2026-06-22"], ["front-new_proyect", "Kotlin", "2026-03-29"],
      ["Front-Mobile-SPLITEASY", "Kotlin", "2025-11-13"], ["front-splieasy", "TypeScript", "2025-11-12"],
      ["back-spliteasy", "Java", "2025-11-12"], ["BIKESHARE-API-MONOLITIC", "Java", "2025-11-03"],
      ["front-bikeshare", "TypeScript", "2025-09-07"], ["report-spliteasy", null, "2025-09-07"],
      ["BACKEND-PRUEBA", "C#", "2025-07-10"], ["BACKEND-TRIPMATCH", "C#", "2025-07-09"],
      ["upc-pre-202501-si385-1775-Greeni", "CSS", "2025-07-05"], ["PRUEBITA-LANDING", "HTML", "2025-06-21"],
      ["PRUEBITA1", "TypeScript", "2025-06-19"], ["PRUEBITA-A", "Vue", "2025-06-13"], ["PRUEBITA2", null, "2025-06-12"],
    ].map(([name, language, pushed]) => ({
      name, language, fork: false, pushed_at: pushed + "T12:00:00Z", html_url: "https://github.com/" + GH_USER + "/" + name,
    })),
  };
  const LANG_COLOR = {
    TypeScript: "#3178c6", JavaScript: "#f1e05a", Kotlin: "#a97bff", Java: "#b07219", "C#": "#178600",
    CSS: "#663399", HTML: "#e34c26", Vue: "#41b883", Python: "#3572a5", Dart: "#00b4ab",
  };
  // Nombres legibles para "En lo que estuve trabajando"
  const REPO_LABEL = {
    "Meca-Paws": "Meca Paws", "landing-cuatro.mineros": "Cuatro Mineros · landing", "Mineguard-Landing": "MineGuard · landing",
    "prezto-app": "Prezto · app Android", "prezto-back": "Prezto · API", "sivet-app": "SIVET · web", "sivet-backend": "SIVET · API",
    "NovaCode-landing": "NovaCode · landing", "Front-Mobile-SPLITEASY": "Split Easy · app", "front-splieasy": "Split Easy · web",
    "back-spliteasy": "Split Easy · API", "BIKESHARE-API-MONOLITIC": "BikeShare · API", "front-bikeshare": "BikeShare · web",
    "BACKEND-TRIPMATCH": "TripMatch · API", "upc-pre-202501-si385-1775-Greeni": "Greeni",
  };
  // Repos de prueba o personales que no muestro en la lista de actividad
  const HIDE = new Set([GH_USER, "PRUEBITA-LANDING", "PRUEBITA1", "PRUEBITA-A", "PRUEBITA2", "BACKEND-PRUEBA", "inivtacion-Luis", "report-spliteasy", "front-new_proyect"]);

  async function fetchGitHub() {
    const KEY = "gh-cache-v1";
    try {
      const c = JSON.parse(sessionStorage.getItem(KEY) || "null");
      if (c && Date.now() - c.t < 30 * 60 * 1000) return c.d;
    } catch { /* sin sessionStorage */ }
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 7000);
    const get = (path) => fetch("https://api.github.com/" + path, { signal: ctrl.signal, headers: { Accept: "application/vnd.github+json" } })
      .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); });
    try {
      const [user, repos] = await Promise.all([get("users/" + GH_USER), get("users/" + GH_USER + "/repos?per_page=100&sort=pushed")]);
      const d = { live: true, user, repos };
      try { sessionStorage.setItem(KEY, JSON.stringify({ t: Date.now(), d })); } catch { /* sin espacio */ }
      return d;
    } finally { clearTimeout(timer); }
  }

  function hace(iso) {
    const rtf = new Intl.RelativeTimeFormat(root.lang === "en" ? "en" : "es", { numeric: "auto" });
    const days = Math.round((new Date(iso) - Date.now()) / 86400000);
    if (Math.abs(days) < 7) return rtf.format(days, "day");
    if (Math.abs(days) < 60) return rtf.format(Math.round(days / 7), "week");
    if (Math.abs(days) < 365) return rtf.format(Math.round(days / 30), "month");
    return rtf.format(Math.round(days / 365), "year");
  }

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function dot(lang) {
    const i = el("i");
    i.style.setProperty("--c", LANG_COLOR[lang] || "var(--muted)");
    return i;
  }

  async function loadGitHub(scope) {
    const box = scope.querySelector("[data-gh]");
    if (!box) return;
    let d;
    try { d = await fetchGitHub(); } catch { d = { live: false, ...GH_SNAPSHOT }; }
    if (!box.isConnected) return; // la ventana se cerró mientras cargaba

    const own = d.repos.filter((r) => !r.fork);
    const counts = {};
    own.forEach((r) => { if (r.language) counts[r.language] = (counts[r.language] || 0) + 1; });
    const langs = Object.entries(counts).sort((a, b) => b[1] - a[1]);
    const max = langs.length ? langs[0][1] : 1; // la barra más larga = el lenguaje más usado

    const put = (k, v) => { const n = box.querySelector('[data-gh-n="' + k + '"]'); if (n) n.textContent = v; };
    put("repos", d.user.public_repos);
    put("langs", langs.length);
    put("since", new Date(d.user.created_at).getFullYear());

    box.querySelector("[data-gh-langs]").replaceChildren(...langs.map(([name, c], i) => {
      const li = el("li");
      const label = el("span", "gh-lang__name");
      label.append(dot(name), name, el("small", null, c + (c === 1 ? " repo" : " repos")));
      const bar = el("span", "gh-lang__bar");
      const fill = el("span");
      fill.style.setProperty("--p", Math.round((c / max) * 100) + "%");
      fill.style.setProperty("--c", LANG_COLOR[name] || "var(--muted)");
      fill.style.setProperty("--d", i * 70 + "ms");
      bar.append(fill);
      li.append(label, bar);
      return li;
    }));

    const recent = own.filter((r) => !HIDE.has(r.name)).sort((a, b) => b.pushed_at.localeCompare(a.pushed_at)).slice(0, 6);
    box.querySelector("[data-gh-recent]").replaceChildren(...recent.map((r) => {
      const li = el("li");
      const a = el("a");
      a.href = r.html_url; a.target = "_blank"; a.rel = "noopener";
      a.append(dot(r.language), el("span", "gh-recent__name", REPO_LABEL[r.name] || r.name), el("small", null, (r.language || "Docs") + " · " + hace(r.pushed_at)));
      li.append(a);
      return li;
    }));

    box.querySelector("[data-gh-src]").textContent = d.live
      ? "Datos en vivo de api.github.com"
      : "Sin conexión con GitHub: muestro los datos del 14 de diciembre de 2026";
    box.setAttribute("aria-busy", "false");
    box.classList.add("is-loaded");
  }

  /* ---------- 6. Estudio 3D -------------------------------------------- */
  const canvas = $("[data-studio]");
  const tip = $("[data-tip]");
  const hint = $(".hero__hint");

  // Qué hace cada objeto del estudio al pulsarlo
  function onSelect(key, point) {
    if (TITLES[key]) return openProject(key, point);
    if (key === "trayectoria") return $("#experiencia").scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth" });
    if (key === "contacto") return $("#contacto").scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth" });
    if (key === "lampara") return toggleTheme();
    if (key === "cuadro") return loveClick(point);
  }

  /* ---------- 6b. El cuadro: 10 clics y aparece un corazón ------------- */
  // Los clics cuentan si van seguidos (menos de 4 s entre uno y otro).
  let loveN = 0, loveT = 0, loveBusy = false;
  function loveClick(point) {
    const now = performance.now();
    loveN = now - loveT < 4000 ? loveN + 1 : 1;
    loveT = now;
    if (loveN >= 10 && !loveBusy) { loveN = 0; showHeart(point); }
  }
  const HEART = "M12 21.2 10.6 20C5.4 15.3 2 12.2 2 8.4 2 5.3 4.4 3 7.4 3c1.7 0 3.4.8 4.6 2.1C13.2 3.8 14.9 3 16.6 3 19.6 3 22 5.3 22 8.4c0 3.8-3.4 6.9-8.6 11.6L12 21.2Z";
  function showHeart(point) {
    loveBusy = true;
    const r = canvas.getBoundingClientRect();
    const x = point ? point.x : r.left + r.width / 2;
    const y = point ? point.y : r.top + r.height / 2;
    const box = document.createElement("div");
    box.className = "love";
    box.setAttribute("aria-hidden", "true");
    box.style.setProperty("--x", x + "px");
    box.style.setProperty("--y", y + "px");
    let bits = '<i class="love__glow"></i><i class="love__ring"></i><i class="love__ring love__ring--2"></i>';
    // Corazón principal: degradado, brillo y contorno suave
    bits += '<svg class="love__heart" viewBox="0 0 24 24"><defs>' +
      '<linearGradient id="love-g" x1="0.2" y1="0" x2="0.8" y2="1"><stop offset="0" stop-color="#ff8fa3"/><stop offset="0.55" stop-color="#ff4d6d"/><stop offset="1" stop-color="#c9184a"/></linearGradient>' +
      '<radialGradient id="love-s" cx="0.32" cy="0.28" r="0.35"><stop offset="0" stop-color="#fff" stop-opacity="0.75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>' +
      '</defs><path d="' + HEART + '" fill="url(#love-g)"/><path d="' + HEART + '" fill="url(#love-s)"/>' +
      '<path d="' + HEART + '" fill="none" stroke="#fff" stroke-opacity="0.35" stroke-width="0.4"/></svg>';
    // Corazoncitos y destellos que salen en todas direcciones
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * Math.PI * 2 + Math.random() * 0.3;
      const d = 90 + Math.random() * 90;
      const sparkle = i % 3 === 2;
      bits += '<i class="love__bit' + (sparkle ? " love__bit--spark" : "") + '" style="--dx:' + (Math.cos(a) * d).toFixed(1) +
        'px;--dy:' + (Math.sin(a) * d - 40).toFixed(1) + 'px;--r:' + Math.round(Math.random() * 60 - 30) +
        'deg;--s:' + (0.5 + Math.random() * 0.6).toFixed(2) + ';--d:' + Math.round(380 + Math.random() * 260) + 'ms">' +
        (sparkle ? "" : '<svg viewBox="0 0 24 24"><path d="' + HEART + '"/></svg>') + "</i>";
    }
    box.innerHTML = bits;
    document.body.append(box);
    // Se quita al terminar la animación del corazón (con un respaldo por si no corre)
    const done = () => { if (!box.isConnected) return; box.remove(); loveBusy = false; };
    box.querySelector(".love__heart").addEventListener("animationend", done);
    setTimeout(done, 6000);
  }

  // Etiqueta flotante: "SIVET · gestión..." + acción
  function onHover(info, p) {
    if (!info) { tip.classList.remove("is-on"); return; }
    const [title, sub] = L(info.label).split(" · ");
    const action = L(TITLES[info.key] ? "Clic para abrir" : info.key === "lampara" ? "Clic para cambiar" : info.key === "cuadro" ? "Dale unos clics" : "Clic para ir");
    tip.innerHTML = `<b>${title}</b><small>${sub ? sub + " · " : ""}${action}</small>`;
    tip.style.setProperty("--x", `${p.x + 18}px`);
    tip.style.setProperty("--y", `${p.y + 18}px`);
    tip.classList.add("is-on");
  }

  // Dónde termina el texto del hero (px desde el borde izquierdo del canvas)
  function heroTextEdge() {
    const c = canvas.getBoundingClientRect();
    const range = document.createRange();
    let right = 0;
    $$(".hero__copy > *").forEach((el) => {
      range.selectNodeContents(el);
      right = Math.max(right, range.getBoundingClientRect().right);
    });
    return right ? right - c.left + 32 : c.width * 0.4;
  }

  function startStudio() {
    if (studio || !window.Studio || !canvas) return;
    try {
      studio = window.Studio.create(canvas, { onSelect, onHover, theme: root.dataset.theme, textEdge: heroTextEdge });
      // Al cargar las fuentes o cambiar de idioma el texto cambia de ancho: reencuadrar
      if (document.fonts) document.fonts.ready.then(() => studio && studio.resize());
      document.addEventListener("langchange", () => studio && studio.resize());
      requestAnimationFrame(() => canvas.classList.add("is-ready"));
    } catch (err) {
      // Sin WebGL: el contenido sigue completo debajo; quitamos la pista.
      console.warn("Estudio 3D no disponible:", err);
      if (hint) hint.hidden = true;
      const sk = $(".hero__skeleton");
      if (sk) sk.hidden = true;
    }
  }
  if (window.Studio) startStudio();
  else window.addEventListener("studio:ready", startStudio, { once: true });
  if (!finePointer && hint) hint.lastChild.textContent = "Toca un objeto del estudio para abrirlo";

  /* ---------- 6b. Avatar 3D (se carga al acercarse a Contacto) ------- */
  const avatarCanvas = $("[data-avatar]");

  // En un servidor usamos el .glb; con doble clic (file://) el navegador
  // bloquea fetch, así que cargamos la copia en base64.
  function loadGLB() {
    if (location.protocol.startsWith("http")) {
      return fetch("assets/models/rodrigo-final.glb").then((r) => r.arrayBuffer());
    }
    return new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = "js/avatar-data.js";
      s.onload = () => {
        const bin = atob(window.AVATAR_GLB);
        const buf = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
        resolve(buf.buffer);
      };
      s.onerror = reject;
      document.head.append(s);
    });
  }

  function startAvatar() {
    if (avatar || !avatarCanvas || !window.Studio || !window.Studio.createAvatar) return;
    avatar = "loading";
    loadGLB()
      .then((glb) => window.Studio.createAvatar(avatarCanvas, glb, { theme: root.dataset.theme }))
      .then((a) => { avatar = a; avatarCanvas.classList.add("is-ready"); })
      .catch((err) => { console.warn("Avatar 3D no disponible:", err); avatarCanvas.parentElement.hidden = true; });
  }

  if (avatarCanvas && "IntersectionObserver" in window) {
    const avIO = new IntersectionObserver((entries) => {
      if (!entries[0].isIntersecting) return;
      avIO.disconnect();
      if (window.Studio) startAvatar();
      else window.addEventListener("studio:ready", startAvatar, { once: true });
    }, { rootMargin: "600px 0px" });
    avIO.observe(avatarCanvas);
  }

  /* ---------- 6c. Scroll storytelling ---------------------------------- */
  // a) Hero: al bajar, el texto sube y se desvanece y el estudio se aleja.
  // b) Recorrido: la sección se fija y el scroll vertical mueve los
  //    capítulos en horizontal; el capítulo central se activa.
  const hero = $(".hero");
  const story = $("[data-story]");
  const track = $("[data-story-track]");
  const bar = $("[data-story-bar]");
  const chapters = $$(".chapter");
  const wide = matchMedia("(min-width: 901px)");
  let storyMax = 0;

  function layoutStory() {
    if (!story) return;
    const pin = !reduceMotion && wide.matches;
    story.classList.toggle("is-pinned", pin);
    if (!pin) { track.style.removeProperty("--x"); chapters.forEach((c) => c.classList.add("is-active")); return; }
    storyMax = Math.max(0, track.scrollWidth - innerWidth);
    // alto = una pantalla + el recorrido horizontal (1px horizontal = 1px de scroll)
    story.style.setProperty("--story-h", `${innerHeight + storyMax}px`);
  }

  let ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      ticking = false;
      if (hero && !reduceMotion) {
        const out = Math.min(1, Math.max(0, scrollY / (hero.offsetHeight * 0.9)));
        hero.style.setProperty("--out", out.toFixed(3));
      }
      if (story && story.classList.contains("is-pinned")) {
        const top = story.getBoundingClientRect().top;
        const p = Math.min(1, Math.max(0, -top / Math.max(1, storyMax)));
        track.style.setProperty("--x", `${(-p * storyMax).toFixed(1)}px`);
        bar.style.setProperty("--p", p.toFixed(3));
        const mid = innerWidth / 2;
        chapters.forEach((c) => {
          const r = c.getBoundingClientRect();
          c.classList.toggle("is-active", r.left < mid + r.width * 0.6 && r.right > mid - r.width * 0.6);
        });
      } else if (bar && story) {
        const r = story.getBoundingClientRect();
        bar.style.setProperty("--p", Math.min(1, Math.max(0, (innerHeight - r.top) / (r.height + innerHeight))).toFixed(3));
      }
    });
  }
  layoutStory();
  addEventListener("resize", () => { layoutStory(); onScroll(); });
  addEventListener("load", () => { layoutStory(); onScroll(); });
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();


  /* ---------- 6d. Copiar (correo e IDs) con aviso --------------------- */
  const toast = $("[data-toast]");
  const toastText = $("[data-toast-text]");
  let toastT = 0;
  function say(msg) {
    toastText.textContent = msg;
    toast.classList.add("is-on");
    clearTimeout(toastT);
    toastT = setTimeout(() => toast.classList.remove("is-on"), 1800);
  }
  async function copy(text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (_) {
      const ta = Object.assign(document.createElement("textarea"), { value: text });
      ta.style.cssText = "position:fixed;opacity:0"; document.body.append(ta); ta.select();
      const ok = document.execCommand("copy"); ta.remove(); return ok;
    }
  }
  document.addEventListener("click", async (e) => {
    const b = e.target.closest("[data-copy]");
    if (!b) return;
    const ok = await copy(b.dataset.copy);
    if (!ok) { say("No se pudo copiar"); return; }
    say(b.dataset.copyLabel || `ID ${b.dataset.copy} copiado`);
    b.classList.add("is-copied");
    const use = b.querySelector("use");
    if (use) use.setAttribute("href", "#i-check");
    setTimeout(() => { b.classList.remove("is-copied"); if (use) use.setAttribute("href", "#i-copy"); }, 1600);
  });

  /* ---------- 6e. Stack: dominio → capas y proyectos ------------------ */
  const arch = $(".arch");
  const stackProjects = $("[data-stack-projects]");
  const techs = $$(".arch__layer li");
  function showProjects(keys) {
    stackProjects.replaceChildren(...[...keys].map((k, i) => {
      const b = document.createElement("button");
      b.type = "button"; b.className = "pchip"; b.dataset.open = k; b.textContent = TITLES[k] || k;
      b.style.setProperty("--i", i);
      return b;
    }));
  }
  function projectsOf(list) {
    const set = new Set();
    list.forEach((li) => (li.dataset.p || "").split(" ").filter(Boolean).forEach((k) => set.add(k)));
    return set;
  }
  let domain = "all";
  function setDomain(d) {
    domain = d;
    $$(".stab").forEach((t) => { const on = t.dataset.domain === d; t.classList.toggle("is-on", on); t.setAttribute("aria-selected", on); });
    arch.classList.toggle("is-filtered", d !== "all");
    const hit = techs.filter((li) => d === "all" || li.dataset.d === d);
    techs.forEach((li) => li.classList.toggle("is-hit", hit.includes(li)));
    showProjects(projectsOf(hit));
  }
  if (arch) {
    $$(".stab").forEach((t) => t.addEventListener("click", () => setDomain(t.dataset.domain)));
    // Flechas para moverse entre pestañas
    $(".stack__tabs").addEventListener("keydown", (e) => {
      if (!["ArrowDown", "ArrowUp", "ArrowRight", "ArrowLeft"].includes(e.key)) return;
      const tabs = $$(".stab"); const i = tabs.findIndex((t) => t.classList.contains("is-on"));
      const n = tabs[(i + (e.key === "ArrowDown" || e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
      n.focus(); setDomain(n.dataset.domain); e.preventDefault();
    });
    // Pasar por una tecnología muestra solo sus proyectos
    techs.forEach((li) => {
      if (li.dataset.p) li.tabIndex = 0;
      const peek = () => { li.classList.add("is-peek"); if (li.dataset.p) showProjects(projectsOf([li])); };
      const unpeek = () => { li.classList.remove("is-peek"); setDomain(domain); };
      li.addEventListener("pointerenter", peek); li.addEventListener("focus", peek);
      li.addEventListener("pointerleave", unpeek); li.addEventListener("blur", unpeek);
      li.addEventListener("click", () => { const k = (li.dataset.p || "").split(" ")[0]; if (k) { const r = li.getBoundingClientRect(); openProject(k, { x: r.left + r.width / 2, y: r.top + r.height / 2 }); } });
    });
    setDomain("all");
  }

  /* ---------- 6f. Contadores ------------------------------------------- */
  const counters = $$("[data-count-to]");
  if ("IntersectionObserver" in window && !reduceMotion) {
    const cio = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (!e.isIntersecting) return;
      cio.unobserve(e.target);
      const el = e.target, to = +el.dataset.countTo, t0 = performance.now(), dur = 900 + to * 20;
      const step = (now) => {
        const k = Math.min(1, (now - t0) / dur), v = Math.round(to * (1 - Math.pow(1 - k, 4)));
        el.textContent = v;
        if (k < 1) requestAnimationFrame(step);
      };
      el.textContent = "0"; requestAnimationFrame(step);
    }), { threshold: 0.6 });
    counters.forEach((c) => cio.observe(c));
  }

  /* ---------- 6g. Certificaciones: filtros, riel y linterna ---------- */
  const certsSec = $("[data-certs]");
  if (certsSec) {
    const cards = $$(".cert", certsSec);
    const blocks = $$(".cblock", certsSec);
    const railItems = $$("[data-rail]", certsSec);
    const railBar = $("[data-certs-bar]", certsSec);
    const countEl = $("[data-certs-count]", certsSec);
    const empty = $("[data-certs-empty]", certsSec);
    const f = { area: "all", year: "all" };
    cards.forEach((c, i) => c.style.setProperty("--i", i % 3));

    function applyFilter() {
      let shown = 0;
      cards.forEach((c) => {
        const ok = (f.area === "all" || c.dataset.area === f.area) && (f.year === "all" || c.dataset.cyear === f.year);
        if (ok) {
          shown++;
          if (c.hidden) { c.hidden = false; c.classList.add("is-out"); requestAnimationFrame(() => requestAnimationFrame(() => c.classList.remove("is-out"))); }
        } else if (!c.hidden) {
          if (reduceMotion) c.hidden = true;
          else { c.classList.add("is-out"); setTimeout(() => { if (c.classList.contains("is-out")) c.hidden = true; }, 260); }
        }
      });
      blocks.forEach((b) => {
        const n = $$(".cert", b).filter((c) => (f.area === "all" || c.dataset.area === f.area) && (f.year === "all" || c.dataset.cyear === f.year)).length;
        b.hidden = n === 0;
        const rail = railItems.find((r) => r.dataset.rail === b.dataset.block);
        rail.classList.toggle("is-empty", n === 0);
        $("[data-rail-n]", rail).textContent = n;
      });
      countEl.textContent = `Mostrando ${shown} de ${cards.length}`;
      empty.hidden = shown > 0;
      requestAnimationFrame(onCertScroll);
    }
    function setChip(attr, val) {
      f[attr] = val;
      $$(`[data-f-${attr}]`, certsSec).forEach((c) => { const on = c.dataset[`f${attr[0].toUpperCase()}${attr.slice(1)}`] === val; c.classList.toggle("is-on", on); c.setAttribute("aria-pressed", on); });
      applyFilter();
    }
    $$("[data-f-area]", certsSec).forEach((c) => c.addEventListener("click", () => setChip("area", c.dataset.fArea)));
    $$("[data-f-year]", certsSec).forEach((c) => c.addEventListener("click", () => setChip("year", c.dataset.fYear)));
    $("[data-f-reset]", certsSec).addEventListener("click", () => { setChip("year", "all"); setChip("area", "all"); });

    // Riel: el bloque que cruza el centro de la pantalla queda activo y la
    // barra avanza con el recorrido por la sección.
    function onCertScroll() {
      const body = $(".certs__blocks", certsSec).getBoundingClientRect();
      const mid = innerHeight * 0.45;
      const p = Math.min(1, Math.max(0, (mid - body.top) / Math.max(1, body.height)));
      railBar.style.setProperty("--p", p.toFixed(3));
      let active = null;
      blocks.forEach((b) => { if (b.hidden) return; const r = b.getBoundingClientRect(); if (r.top < mid) active = b.dataset.block; });
      if (!active) { const first = blocks.find((b) => !b.hidden); active = first && first.dataset.block; }
      railItems.forEach((r) => r.classList.toggle("is-active", r.dataset.rail === active));
    }
    let ct = false;
    addEventListener("scroll", () => { if (ct) return; ct = true; requestAnimationFrame(() => { ct = false; onCertScroll(); }); }, { passive: true });
    onCertScroll();

    // Linterna: un solo listener; solo se escriben las tarjetas cercanas.
    if (matchMedia("(hover: hover)").matches && !reduceMotion) {
      let px = 0, py = 0, pend = false, lit = [];
      certsSec.addEventListener("pointermove", (e) => {
        px = e.clientX; py = e.clientY;
        if (pend) return; pend = true;
        requestAnimationFrame(() => {
          pend = false;
          const next = [];
          cards.forEach((c) => {
            if (c.hidden) return;
            const r = c.getBoundingClientRect();
            const dx = Math.max(0, r.left - px, px - r.right), dy = Math.max(0, r.top - py, py - r.bottom);
            if (Math.hypot(dx, dy) < 140) {
              c.style.setProperty("--mx", `${px - r.left}px`); c.style.setProperty("--my", `${py - r.top}px`);
              c.style.setProperty("--lit", 1); next.push(c);
            }
          });
          lit.forEach((c) => { if (!next.includes(c)) c.style.setProperty("--lit", 0); });
          lit = next;
        });
      });
      certsSec.addEventListener("pointerleave", () => { lit.forEach((c) => c.style.setProperty("--lit", 0)); lit = []; });
    }
  }

  /* ---------- 6h. Proceso: la línea se llena con el scroll ------------- */
  const steps = $("[data-steps]");
  if (steps) {
    const fill = $("[data-steps-fill]", steps);
    const items = $$("[data-step]", steps);
    const upd = () => {
      const r = steps.getBoundingClientRect();
      const p = reduceMotion ? 1 : Math.min(1, Math.max(0, (innerHeight * 0.8 - r.top) / (r.height + innerHeight * 0.3)));
      fill.style.setProperty("--p", p.toFixed(3));
      items.forEach((it, i) => it.classList.toggle("is-on", p >= (i + 0.2) / items.length || reduceMotion));
    };
    let st = false;
    addEventListener("scroll", () => { if (st) return; st = true; requestAnimationFrame(() => { st = false; upd(); }); }, { passive: true });
    upd();
  }

  /* ---------- 6i. Dock de acción rápida -------------------------------- */
  const dock = $("[data-dock]");
  const contactSec = $("#contacto");
  if (dock) {
    let inContact = false;
    const updDock = () => dock.classList.toggle("is-on", scrollY > innerHeight * 0.8 && !inContact);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(([e]) => { inContact = e.isIntersecting; updDock(); }, { threshold: 0.15 }).observe(contactSec);
    }
    addEventListener("scroll", updDock, { passive: true });
    updDock();
  }

  /* ---------- 7. Navegación -------------------------------------------- */
  // Se oculta al bajar y reaparece al subir; marca la sección visible.
  const nav = $("[data-nav]");
  let lastY = scrollY;
  addEventListener("scroll", () => {
    const y = scrollY;
    nav.classList.toggle("is-hidden", y > lastY && y > 200);
    lastY = y;
  }, { passive: true });

  const links = $$(".nav__links a");
  const sections = links.map((a) => $(a.getAttribute("href")));
  if ("IntersectionObserver" in window) {
    const navIO = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (!e.isIntersecting) return;
        links.forEach((a) => a.classList.toggle("is-active", a.getAttribute("href") === `#${e.target.id}`));
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    sections.forEach((s) => s && navIO.observe(s));
  }

  /* ---------- 8. Año ---------------------------------------------------- */
  $$("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));

  /* ---------- 9. Menú de CV (español / inglés) ------------------------- */
  // Un solo menú abierto a la vez; se cierra al elegir, al hacer clic fuera o con Esc.
  const cvMenus = $$("[data-cvmenu]");
  cvMenus.forEach((m) => m.addEventListener("toggle", () => {
    if (m.open) cvMenus.forEach((o) => o !== m && (o.open = false));
  }));
  document.addEventListener("click", (e) => {
    cvMenus.forEach((m) => {
      if (!m.open) return;
      if (!m.contains(e.target) || e.target.closest(".cvmenu__list a")) m.open = false;
    });
  });
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    cvMenus.forEach((m) => { if (m.open) { m.open = false; m.querySelector("summary").focus(); } });
  });

  /* ---------- 10. Cambio de idioma ------------------------------------- */
  // Las fechas relativas de GitHub ("hace 3 días") se vuelven a armar en el idioma nuevo.
  document.addEventListener("langchange", () => {
    if (win.open && winBody.querySelector("[data-gh]")) loadGitHub(winBody);
  });
})();
