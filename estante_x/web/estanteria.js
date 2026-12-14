"use strict";
const W = 170, H = 240, D = 34;
const SLOT = D + 6, ABIERTO = W + 110, ALTO_FILA = H + 150, POR_FILA = 30, RECIENTES = 10;
const $ = id => document.getElementById(id);
const mundo = $("mundo"), paralaje = $("paralaje");
let puente = null;
let todos = [], filas = [], filtro = "";
let sel = { f: 0, i: 0 };
let primeraVez = true, ocupado = false, enCarga = false;
let ajustes = { tema: "madera", ambiente: "auto", sonidos: true, musica: true, volumen: 0.5, pistas: [], ayudas_mando: true, mando_nativo: false };

const py = (fn, ...a) => puente && puente[fn](...a);

/* ---------- utilidades ---------- */
const tono = s => [...s].reduce((a, c) => a + c.charCodeAt(0), 0) % 360;
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const actual = () => filas[sel.f] && filas[sel.f].juegos[sel.i];
const cajaActual = () => filas[sel.f] && filas[sel.f].cajas[sel.i];
const colorOrigen = { "Steam": "#1b2838", "Lutris": "#c6531c", "Mis juegos": "#3d4a63", "Epic": "#2a2a2a",
  "GOG": "#5b2a8c", "Amazon": "#232f3e", "Heroic": "#0d6f73" };
const ESTADOS = { pendiente: T("Pendiente"), jugando: T("En curso"), completado: T("Completado"), abandonado: T("Abandonado") };

function fmtTiempo(s) {
  s = Math.round(s || 0);
  if (s < 60) return null;
  const h = Math.floor(s / 3600), m = Math.round((s % 3600) / 60);
  return h ? `${unidad(h, "hour")} ${unidad(m, "minute")}` : unidad(m, "minute");
}
function fmtUltima(iso) {
  if (!iso) return null;
  const d = new Date(iso), hoy = new Date();
  const dias = Math.floor((new Date(hoy.toDateString()) - new Date(d.toDateString())) / 864e5);
  if (dias < 7) return relativo(-Math.max(0, dias), "day");
  if (dias < 30) return relativo(-Math.round(dias / 7), "week");
  return fmtFecha(d);
}

/* ---------- estantes ---------- */
// horas estimadas para completarlo (la primera cifra de «25» o «25-60»)
const horasEst = j => { const n = String(j.horas_estimadas || "").replace(",", ".").match(/\d+(\.\d+)?/); return n ? +n[0] : 0; };
const diasDesde = iso => iso ? (Date.now() - new Date(iso)) / 864e5 : Infinity;
const sinTerminar = j => j.estado !== "completado" && j.estado !== "abandonado";
const ESTANTES_AUTO = [
  ["casi", T("Casi terminados"), j => sinTerminar(j) && horasEst(j) > 0 && j.tiempo / 3600 >= horasEst(j) * .7,
    (a, b) => b.tiempo / 3600 / horasEst(b) - a.tiempo / 3600 / horasEst(a)],
  ["corto", T("Para una tarde"), j => sinTerminar(j) && horasEst(j) > 0 && horasEst(j) <= 5, (a, b) => horasEst(a) - horasEst(b)],
  ["sin_abrir", T("Sin estrenar"), j => !j.ultima && !j.tiempo && j.estado !== "completado"],
  ["olvidados", T("Hace mucho que no juegas"), j => sinTerminar(j) && j.ultima && diasDesde(j.ultima) > 60,
    (a, b) => a.ultima.localeCompare(b.ultima)],
  ["linux", T("Funcionan bien en Linux"), j => ["nativo", "platinum", "gold"].includes(j.proton)],
];
const NIVEL_PROTON = { nativo: T("Nativo de Linux"), platinum: T("Platino"), gold: T("Oro"), silver: T("Plata"),
  bronze: T("Bronce"), borked: T("No funciona") };
function armarFilas(lista) {
  const porNombre = (a, b) => comparar(a.nombre, b.nombre);
  const res = [];
  const trozos = (etiqueta, js) => {
    for (let n = 0; n < js.length; n += POR_FILA)
      res.push({ etiqueta: etiqueta + (js.length > POR_FILA ? ` · ${n / POR_FILA + 1}` : ""), juegos: js.slice(n, n + POR_FILA) });
  };
  const favs = lista.filter(j => j.favorito).sort(porNombre);
  if (favs.length) trozos(T("Favoritos"), favs);
  const rec = lista.filter(j => j.ultima).sort((a, b) => b.ultima.localeCompare(a.ultima)).slice(0, RECIENTES);
  if (rec.length) res.push({ etiqueta: T("Jugados recientemente"), juegos: rec });
  const curso = lista.filter(j => j.estado === "jugando").sort(porNombre);
  if (curso.length) trozos(T("En curso"), curso);
  const pend = lista.filter(j => j.estado === "pendiente").sort(porNombre);
  if (pend.length) trozos(T("Pendientes"), pend);
  for (const [clave, etiqueta, filtroAuto, orden] of ESTANTES_AUTO) {
    if (!(ajustes.estantes_auto || []).includes(clave)) continue;
    const js = lista.filter(filtroAuto).sort(orden || porNombre);
    if (js.length >= 2) trozos(etiqueta, js);
  }
  const cats = new Map();
  for (const j of lista) for (const c of (j.categorias || [])) {
    if (!cats.has(c)) cats.set(c, []);
    cats.get(c).push(j);
  }
  for (const c of [...cats.keys()].sort(comparar)) trozos(c, cats.get(c).sort(porNombre));
  if (lista.length) trozos(T("Todos"), [...lista].sort(porNombre));
  return res;
}

function crearCaja(j, pos) {
  const c = document.createElement("div");
  c.className = "caja";
  const h = tono(j.nombre);
  const color = colorOrigen[j.origen] || `hsl(${tono(j.origen || "x")} 35% 26%)`;
  const arte = j.portada ? `background-image:url("${esc(j.portada)}")`
    : `background:linear-gradient(160deg,hsl(${h} 45% 42%),hsl(${(h + 40) % 360} 55% 16%))`;
  const ini = (j.origen || "M")[0];
  const lomo = lado => `<div class="cara lomo ${lado}">
      <div class="franja-lomo" style="background:${color}"></div><div class="arte-lomo" style='${arte}'></div>
      ${j.favorito ? "<b>★</b>" : ""}<span>${esc(j.nombre)}</span><i>${ini}</i></div>`;
  c.innerHTML = `<div class="sombra"></div><div class="interior">
      <div class="cara frente">
        <div class="franja" style="background:${color}">${esc(T(j.origen || "Mis juegos"))}</div>
        ${j.portada ? `<div class="arte-caja" style='${arte}'></div>` : `<div class="generada" style='${arte}'>${esc(j.nombre)}</div>`}
        <div class="plastico"></div><div class="reflejo"></div>
      </div>
      ${lomo("izq")}${lomo("der")}<div class="cara tapa"></div></div>`;
  c._pos = pos;
  c.addEventListener("click", () => {
    if (c === cajaActual()) lanzar(); else { sel = { ...c._pos }; colocar(); sonido("elegir"); }
  });
  c.addEventListener("contextmenu", e => { e.preventDefault(); sel = { ...c._pos }; colocar(); UI.menuJuego(e); });
  return c;
}

function construir(mantener) {
  const lista = todos.filter(typeof pasaFiltros === "function" ? pasaFiltros : j => !filtro || j.nombre.toLowerCase().includes(filtro));
  filas = armarFilas(lista);
  mundo.innerHTML = "";
  $("vacio").style.display = todos.length ? "none" : "flex";
  for (const id of ["info", "ayuda"]) $(id).style.display = lista.length ? "" : "none";
  $("contador").textContent = todos.length ? T("Juegos: {n}", { n: fmtNum(lista.length) }) : "";
  if (!lista.length) $("arte").style.opacity = 0;

  sel = { f: 0, i: 0 };
  let encontrado = false;
  filas.forEach((fila, f) => {
    const el = document.createElement("div");
    el.className = "fila";
    el.style.top = (f * ALTO_FILA) + "px";
    el.innerHTML = `<div class="fondo-fila"></div><div class="tabla-sup"></div>
      <div class="tabla-frente"><div class="placa">${esc(fila.etiqueta)}</div></div>
      <div class="lateral izq"></div><div class="lateral der"></div>`;
    fila.el = el;
    fila.cajas = fila.juegos.map((j, i) => {
      const c = crearCaja(j, { f, i });
      el.appendChild(c);
      if (!encontrado && mantener && j.id === mantener.id && (!mantener.etiqueta || mantener.etiqueta === fila.etiqueta)) {
        sel = { f, i }; encontrado = true;
      }
      return c;
    });
    mundo.appendChild(el);
  });
  if (!encontrado && mantener) {   // el estante cambio: buscar el juego en cualquier estante
    filas.forEach((fila, f) => fila.juegos.forEach((j, i) => { if (!encontrado && j.id === mantener.id) { sel = { f, i }; encontrado = true; } }));
  }

  if (primeraVez && filas.length) {
    primeraVez = false;
    colocar({ entrada: true });
    mundo.classList.add("entrada");
    mundo.style.transform += " translateZ(-1600px) rotateY(-25deg)";
    filas.forEach(fila => fila.cajas.forEach((c, i) => c.style.transitionDelay = Math.min(i * 30, 900) + 200 + "ms"));
    requestAnimationFrame(() => requestAnimationFrame(() => {
      colocar();
      setTimeout(() => {
        mundo.classList.remove("entrada");
        filas.forEach(fila => fila.cajas.forEach(c => c.style.transitionDelay = ""));
      }, 2200);
    }));
  } else colocar();
}

// solo se dibujan las cajas cercanas a la cámara: con bibliotecas grandes, cientos de cajas 3D
// con varias caras cada una son lo que más carga la tarjeta gráfica (o la CPU si no hay aceleración)
const FILAS_CERCA = 2;
function colocar(opc = {}) {
  const maxAncho = Math.max(0, ...filas.map(fl => fl.juegos.length)) * SLOT + ABIERTO;
  // primera pasada: posiciones y cámara
  let camX = 0;
  const xs = filas.map((fila, f) => {
    let x = 0;
    return fila.cajas.map((c, i) => {
      const ancho = f === sel.f && i === sel.i ? ABIERTO : SLOT;
      const cx = x + ancho / 2;
      x += ancho;
      if (f === sel.f && i === sel.i) camX = cx;
      return cx;
    });
  });
  if (!camX && filas.length) camX = SLOT * sel.i;
  const radio = innerWidth * .8 + ABIERTO;
  filas.forEach((fila, f) => {
    const cerca = Math.abs(f - sel.f) <= FILAS_CERCA;
    fila.el.style.display = cerca ? "" : "none";
    if (!cerca) return;
    fila.cajas.forEach((c, i) => {
      const cx = xs[f][i];
      const visible = Math.abs(cx - camX) < radio;
      c.style.display = visible ? "" : "none";
      if (!visible) return;
      const elegido = f === sel.f && i === sel.i;
      let z = 0, rot = 90, y = 0;
      if (opc.entrada) { z = -500; y = -40; }
      else if (elegido) { z = 175; rot = 0; y = -18; }
      else if (f === sel.f) rot = i < sel.i ? 90 : -90;
      c.classList.toggle("sel", elegido && !opc.entrada);
      c.style.transform = `translate3d(${cx - W / 2}px, ${y}px, ${z}px) rotateY(${rot}deg)`;
    });
    const ancho = maxAncho + 160;
    if (fila.ancho !== ancho) {
      fila.ancho = ancho;
      for (const cls of ["fondo-fila", "tabla-frente", "tabla-sup"]) {
        const p = fila.el.querySelector("." + cls);
        p.style.left = "-80px"; p.style.width = ancho + "px";
      }
      fila.el.querySelector(".lateral.izq").style.left = "-108px";
      fila.el.querySelector(".lateral.der").style.left = (ancho - 80) + "px";
    }
  });
  if (!filas.length) return;
  mundo.style.transform = `translate3d(${-camX}px, ${-(sel.f * ALTO_FILA + H / 2)}px, 0) rotateX(6deg)`;
  actualizarInfo();
}

/* ---------- ficha y fondo del juego ---------- */
let infoTimer = null, arteActual = "", arteCapa = 0;
function actualizarInfo() {
  acentoPortada(actual());
  const j = actual();
  if (!j) return;
  const info = $("info");
  info.classList.add("cambio");
  clearTimeout(infoTimer);
  infoTimer = setTimeout(() => {
    $("estante-nombre").textContent = `${filas[sel.f].etiqueta} · ${T("{a} de {b}", { a: sel.i + 1, b: filas[sel.f].juegos.length })}`;
    $("nombre").innerHTML = esc(j.nombre) + (j.favorito ? '<span class="estrella">★</span>' : "");
    const chips = [T(j.origen || "Mis juegos"), ...(j.genero ? j.genero.split(",").map(s => s.trim()).filter(Boolean).slice(0, 4) : [])];
    $("chips").innerHTML = (j.estado ? `<span class="chip estado ${j.estado}">${ESTADOS[j.estado]}</span>` : "") +
      chips.map(c => `<span class="chip">${esc(c)}</span>`).join("") +
      (NIVEL_PROTON[j.proton] ? `<span class="chip proton ${j.proton}" title="ProtonDB">${icono("rayo", 'style="width:12px;height:12px;vertical-align:-2px"')} ${NIVEL_PROTON[j.proton]}</span>` : "") +
      (j.logros ? `<span class="chip">${icono("trofeo", 'style="width:12px;height:12px;vertical-align:-2px"')} ${T("{a}/{b} logros", { a: j.logros[0], b: j.logros[1] })}</span>` : "");
    $("descripcion").textContent = j.descripcion || "";
    $("nota").textContent = j.notas || "";
    $("nota").style.display = j.notas ? "" : "none";
    const t = fmtTiempo(j.tiempo), u = fmtUltima(j.ultima);
    $("stats").innerHTML = (t ? T("Jugado: {t}", { t: `<strong>${t}</strong>` }) : T("Sin tiempo registrado")) +
      " · " + (u ? T("Última vez: {cuando}", { cuando: `<strong>${u}</strong>` }) : T("Nunca abierto desde el launcher")) + textoDuracion(j);
    $("b-fav").textContent = j.favorito ? T("Quitar de favoritos") : T("Favorito");
    $("b-capturas").textContent = j.capturas ? `${T("Capturas")} (${fmtNum(j.capturas)})` : T("Capturas");
    info.classList.remove("cambio");
  }, 180);
  ponerArte(j.fondo || j.portada || "");
}
function textoDuracion(j) {
  const n = String(j.horas_estimadas || "").replace(",", ".").match(/\d+(\.\d+)?/g);
  if (!n) return "";
  const a = +n[0], b = n[1] ? +n[1] : 0;
  const rango = b ? `${fmtNum(a)}–${unidad(b, "hour")}` : unidad(a, "hour");
  const pct = j.tiempo && j.estado !== "completado" ? Math.min(99, Math.round(j.tiempo / 3600 / a * 100)) : 0;
  return " · " + T("Para completarlo: {rango}", { rango: `<strong>${rango}</strong>` }) + (pct ? " " + T("(llevas {pct} %)", { pct }) : "");
}
function ponerArte(url) {
  if (url === arteActual) return;
  arteActual = url;
  const capas = $("arte").children;
  arteCapa ^= 1;
  capas[arteCapa].style.backgroundImage = url ? `url("${url}")` : "none";
  capas[arteCapa].classList.add("on");
  capas[arteCapa ^ 1].classList.remove("on");
  const op = familia() === "neon" ? .22 : familia() === "mini" ? .2 : .26;
  $("arte").style.opacity = url ? op : 0;
}

/* ---------- movimiento ---------- */
function mover(df, di) {
  if (!filas.length || ocupado || enCarga) return;
  const antes = sel.f + ":" + sel.i;
  if (df) {
    const nf = Math.max(0, Math.min(filas.length - 1, sel.f + df));
    if (nf !== sel.f) {
      const prop = sel.i / Math.max(1, filas[sel.f].juegos.length - 1);
      sel = { f: nf, i: Math.round(prop * (filas[nf].juegos.length - 1)) };
    }
  }
  if (di) sel.i = Math.max(0, Math.min(filas[sel.f].juegos.length - 1, sel.i + di));
  if (antes !== sel.f + ":" + sel.i) { colocar(); sonido(df ? "estante" : "mover"); }
}

function lanzar() {
  const j = actual(), c = cajaActual();
  if (!j || ocupado || enCarga || (window.UI && UI.abierto())) return;
  ocupado = true;
  sonido("jugar");
  c.classList.add("lanzando");
  c.style.transform = c.style.transform.replace(/translate3d\(([^,]+), ([^,]+), [^)]+\)/, "translate3d($1, $2, 1300px)");
  $("destello").classList.add("on");
  setTimeout(() => { carga.inicio(j); py("jugar", j.id); }, 650);
  setTimeout(() => {
    c.classList.remove("lanzando");
    $("destello").classList.remove("on");
    ocupado = false;
    colocar();
  }, 1300);
}

/* ---------- pantalla de carga ---------- */
window.carga = {
  inicio(j) {
    enCarga = true;
    const el = $("carga");
    el.classList.remove("fallo");
    $("carga-fondo").style.backgroundImage = (j.fondo || j.portada) ? `url("${j.fondo || j.portada}")` : "none";
    $("carga-portada").style.background = j.portada ? `#222 center/cover no-repeat url("${j.portada}")`
      : `linear-gradient(160deg,hsl(${tono(j.nombre)} 45% 42%),hsl(${(tono(j.nombre) + 40) % 360} 55% 16%))`;
    $("carga-portada").textContent = j.portada ? "" : j.nombre;
    $("carga-portada").classList.toggle("generada-carga", !j.portada);
    $("carga-titulo").textContent = j.nombre;
    $("carga-msg").textContent = T("Iniciando…");
    el.classList.add("on");
    musica.atenuar(true);
  },
  estado(txt) { $("carga-msg").textContent = txt; },
  fallo(txt) {
    $("carga").classList.add("fallo");
    $("carga-msg").textContent = txt;
    setTimeout(() => carga.fin(), 4500);
  },
  fin() {
    if (!enCarga) return;
    enCarga = false;
    $("carga").classList.remove("on");
    musica.atenuar(false);
  },
};

/* ---------- sonido ---------- */
let ctx = null, master = null, sfxBus = null, musBus = null, reverb = null;
function audioInit() {
  if (ctx) return;
  ctx = new (window.AudioContext || window.webkitAudioContext)();
  master = ctx.createGain(); master.gain.value = 0.9; master.connect(ctx.destination);
  sfxBus = ctx.createGain(); sfxBus.gain.value = 0.5; sfxBus.connect(master);
  musBus = ctx.createGain(); musBus.gain.value = 0; musBus.connect(master);
  // reverberacion sintetica
  reverb = ctx.createConvolver();
  const len = ctx.sampleRate * 3.2, ir = ctx.createBuffer(2, len, ctx.sampleRate);
  for (let ch = 0; ch < 2; ch++) {
    const d = ir.getChannelData(ch);
    for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 2.6);
  }
  reverb.buffer = ir;
  const wet = ctx.createGain(); wet.gain.value = 0.55;
  reverb.connect(wet); wet.connect(master);
}
function tono1(freq, dur, tipo = "sine", vol = .2, destino = sfxBus, t0 = 0, ataque = .005) {
  const t = ctx.currentTime + t0, o = ctx.createOscillator(), g = ctx.createGain();
  o.type = tipo; o.frequency.value = freq;
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + ataque);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(g); g.connect(destino); g.connect(reverb);
  o.start(t); o.stop(t + dur + .05);
  return o;
}
function ruido(dur, desde, hasta, vol = .15, t0 = 0) {
  const t = ctx.currentTime + t0, n = ctx.createBufferSource();
  const b = ctx.createBuffer(1, ctx.sampleRate * dur, ctx.sampleRate), d = b.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  n.buffer = b;
  const f = ctx.createBiquadFilter(); f.type = "bandpass"; f.Q.value = 1.2;
  f.frequency.setValueAtTime(desde, t); f.frequency.exponentialRampToValueAtTime(hasta, t + dur);
  const g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + dur * .3);
  g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  n.connect(f); f.connect(g); g.connect(sfxBus); g.connect(reverb);
  n.start(t);
}
function sonido(tipo) {
  if (!ajustes.sonidos) return;
  audioInit();
  if (ctx.state === "suspended") ctx.resume();
  const neon = familia() === "neon", mini = familia() === "mini";
  if (tipo === "mover") {
    if (neon) tono1(880, .08, "square", .05); else if (mini) tono1(1320, .07, "sine", .07);
    else { ruido(.05, 2500, 1200, .12); tono1(420, .06, "triangle", .06); }
  } else if (tipo === "estante") {
    ruido(.35, 400, 3000, .10); tono1(neon ? 330 : 523, .25, neon ? "sawtooth" : "sine", .05);
  } else if (tipo === "elegir") {
    tono1(neon ? 660 : 784, .3, neon ? "square" : "sine", .06);
  } else if (tipo === "jugar") {
    ruido(.9, 300, 6000, .12);
    [523, 659, 784, 1047].forEach((f, k) => tono1(f, 1.4, neon ? "sawtooth" : "triangle", neon ? .03 : .06, sfxBus, k * .07, .02));
  } else if (tipo === "fav") {
    tono1(988, .2, "sine", .07); tono1(1319, .35, "sine", .06, sfxBus, .08);
  }
}

/* musica: generada por el launcher, o la carpeta del usuario */
const musica = {
  activa: false, timer: null, audio: new Audio(), lista: [], idx: 0, atenuada: false,
  volumen() { return this.atenuada ? 0 : ajustes.volumen; },
  aplicar() {
    const quiere = ajustes.musica && document.visibilityState !== "hidden";
    if (!quiere) return this.parar();
    audioInit();
    if (ctx.state === "suspended") ctx.resume();
    this.activa = true;
    if (ajustes.pistas && ajustes.pistas.length) {
      clearTimeout(this.timer); this.timer = null;
      musBus.gain.setTargetAtTime(0, ctx.currentTime, .3);
      const nueva = JSON.stringify(ajustes.pistas) !== JSON.stringify(this.listaOrig);
      if (nueva) {
        this.listaOrig = ajustes.pistas;
        this.lista = [...ajustes.pistas].sort(() => Math.random() - .5); this.idx = 0;
        this.audio.src = this.lista[0];
      }
      this.audio.volume = this.volumen();
      this.audio.play().catch(() => {});
    } else {
      this.audio.pause();
      musBus.gain.setTargetAtTime(this.volumen() * .5, ctx.currentTime, 1.5);
      if (!this.timer) this.generar();
    }
  },
  parar() {
    this.activa = false;
    this.audio.pause();
    clearTimeout(this.timer); this.timer = null;
    if (musBus) musBus.gain.setTargetAtTime(0, ctx.currentTime, .4);
  },
  atenuar(si) {
    this.atenuada = si;
    if (!this.activa) return;
    if (musBus) musBus.gain.setTargetAtTime(this.volumen() * .5, ctx.currentTime, .8);
    this.audio.volume = this.volumen();
  },
  // ambiente sintetizado: acordes largos con campanas suaves
  paso: 0,
  generar() {
    const tema = { neon: "neon", mini: "minimal" }[familia()] || "madera";
    const prog = tema === "neon" ? [[57, 64, 69, 72], [53, 60, 65, 69], [55, 62, 67, 71], [52, 59, 64, 67]]
      : tema === "minimal" ? [[60, 67, 71, 76], [57, 64, 67, 72], [53, 60, 64, 69], [55, 62, 67, 71]]
      : [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]];
    const hz = m => 440 * Math.pow(2, (m - 69) / 12);
    const acorde = prog[this.paso % prog.length];
    const dur = 9;
    for (const m of acorde) for (const det of [-6, 5]) {
      const t = ctx.currentTime, o = ctx.createOscillator(), g = ctx.createGain(), f = ctx.createBiquadFilter();
      o.type = tema === "neon" ? "sawtooth" : "triangle";
      o.frequency.value = hz(m); o.detune.value = det;
      f.type = "lowpass"; f.frequency.value = tema === "neon" ? 1100 : 700;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.035, t + 3);
      g.gain.linearRampToValueAtTime(.03, t + dur - 2); g.gain.linearRampToValueAtTime(0, t + dur + 1.5);
      o.connect(f); f.connect(g); g.connect(musBus); g.connect(reverb);
      o.start(t); o.stop(t + dur + 2);
    }
    // campanas o arpegio
    const notas = acorde.map(m => m + 12);
    const n = tema === "neon" ? 16 : 4;
    for (let k = 0; k < n; k++) {
      if (tema !== "neon" && Math.random() < .35) continue;
      const m = notas[tema === "neon" ? k % notas.length : Math.floor(Math.random() * notas.length)];
      const t0 = tema === "neon" ? k * (dur / n) : Math.random() * (dur - 1);
      const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime + t0;
      o.type = tema === "neon" ? "square" : "sine"; o.frequency.value = hz(m);
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(tema === "neon" ? .012 : .045, t + .01);
      g.gain.exponentialRampToValueAtTime(.0001, t + (tema === "neon" ? .35 : 3));
      o.connect(g); g.connect(musBus); g.connect(reverb);
      o.start(t); o.stop(t + 3.2);
    }
    this.paso++;
    this.timer = setTimeout(() => this.generar(), dur * 1000);
  },
};
musica.audio.addEventListener("ended", () => {
  if (!musica.lista.length) return;
  musica.idx = (musica.idx + 1) % musica.lista.length;
  musica.audio.src = musica.lista[musica.idx];
  musica.audio.play().catch(() => {});
});
musica.audio.addEventListener("error", () => musica.audio.dispatchEvent(new Event("ended")));

/* ---------- ambiente segun la hora ---------- */
function periodo() {
  if (ajustes.ambiente && ajustes.ambiente !== "auto") return ajustes.ambiente;
  const h = new Date().getHours();
  return h >= 7 && h < 17 ? "dia" : h >= 17 && h < 20 ? "tarde" : "noche";
}
function aplicarHora() { document.body.dataset.hora = periodo(); }
setInterval(aplicarHora, 60000);

/* ---------- API para Python ---------- */
function ponerJuegos(lista, mantenerId) {
  todos = lista;
  const a = actual();
  construir(mantenerId ? { id: mantenerId } : a ? { id: a.id, etiqueta: filas[sel.f].etiqueta } : null);
}
function filtrar(q) { filtro = (q || "").toLowerCase().trim(); const a = actual(); construir(a ? { id: a.id } : null); }
// familia de sonidos y partículas de cada material de estantería
const familia = () => ({ neon: "neon", arcade: "neon", minimal: "mini", consola: "mini", claro: "mini" })[ajustes.tema] || "madera";
function aplicarTema(def) {
  const b = document.body, raiz = document.documentElement.style;
  for (const v of ["--acento", "--acento2", "--fondo-propio"]) raiz.removeProperty(v);
  b.classList.remove("fondo-propio");
  delete b.dataset.fuente;
  if (def && def.propio) {
    if (def.acento) raiz.setProperty("--acento", def.acento);
    if (def.acento2) raiz.setProperty("--acento2", def.acento2);
    if (def.fondo) { raiz.setProperty("--fondo-propio", def.fondo); b.classList.add("fondo-propio"); }
  }
  if (def && def.fuente && def.fuente !== "tema") b.dataset.fuente = def.fuente;
  acentoTema = getComputedStyle(b).getPropertyValue("--acento").trim();
}
// acento tomado de la portada del juego elegido (si está activado)
let acentoTema = "";
function acentoPortada(j) {
  const raiz = document.documentElement.style;
  if (ajustes.acento_portada && j && j.color) raiz.setProperty("--acento", j.color);
  else if (ajustes.acento_portada) {
    const def = ajustes.tema_def || {};
    if (def.propio && def.acento) raiz.setProperty("--acento", def.acento); else raiz.removeProperty("--acento");
  }
}
function aplicarAjustesBase(a) {
  const temaCambio = a.tema !== ajustes.tema;
  ajustes = { ...ajustes, ...a };
  document.body.dataset.tema = ajustes.tema;
  aplicarTema(ajustes.tema_def);
  document.documentElement.dataset.texto = ajustes.tamano_texto || "normal";
  document.body.classList.toggle("contraste", !!ajustes.contraste);
  document.body.classList.toggle("menos-movimiento", !!ajustes.menos_movimiento);
  document.body.classList.toggle("mando-oculto", !ajustes.ayudas_mando);
  aplicarHora();
  if (temaCambio && musica.timer) { clearTimeout(musica.timer); musica.timer = null; }
  musica.aplicar();
  if (actual()) { arteActual = "-"; ponerArte(actual().fondo || actual().portada || ""); }
  if (window.EXTRA) EXTRA.ajustes(ajustes);
}
function modoJuego(si) { if (si) musica.parar(); else { carga.fin(); musica.aplicar(); } }

/* ---------- particulas en la luz ---------- */
(() => {
  const cv = $("polvo"), cx = cv.getContext("2d");
  let ps = [];
  const ajustar = () => {
    cv.width = innerWidth; cv.height = innerHeight;
    ps = Array.from({ length: 50 }, () => ({ x: Math.random() * cv.width, y: Math.random() * cv.height,
      r: Math.random() * 1.6 + .4, v: Math.random() * .25 + .05, f: Math.random() * 6.28 }));
  };
  ajustar();
  addEventListener("resize", ajustar);
  let t0 = 0;
  const paso = t => {
    if (t - t0 > 33 && !document.body.classList.contains("modo-nav") && !document.body.classList.contains("ligero")) {
      t0 = t;
      cx.clearRect(0, 0, cv.width, cv.height);
      const neon = familia() === "neon", mini = familia() === "mini";
      for (const p of ps) {
        p.y -= p.v * (neon ? 1.6 : 1); p.f += .01; p.x += Math.sin(p.f) * .2;
        if (p.y < -5) { p.y = cv.height + 5; p.x = Math.random() * cv.width; }
        const luz = Math.max(0, 1 - Math.hypot((p.x - cv.width / 2) / (cv.width * .45), (p.y - cv.height * .2) / (cv.height * .6)));
        const a = .06 + luz * (mini ? .2 : .45);
        cx.fillStyle = neon ? (p.r > 1.2 ? `rgba(94,242,255,${a})` : `rgba(200,75,255,${a})`)
          : mini ? `rgba(230,236,245,${a})` : `rgba(255,214,160,${a})`;
        cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.28); cx.fill();
      }
    }
    requestAnimationFrame(paso);
  };
  requestAnimationFrame(paso);
})();
aplicarHora();
