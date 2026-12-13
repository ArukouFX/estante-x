"use strict";
/* Estante X 0.6: perfiles, vitrina, videos de fondo, juegos nuevos, logros externos,
   animación de arranque y decoración de temporada. Usa las piezas de estanteria.js e interfaz.js. */

/* ====================================================================== arranque */
const arranque = (() => {
  const el = $("arranque");
  let estado = "espera", alTerminar = [];
  function terminar() {
    if (estado === "fin") return;
    estado = "fin";
    el.classList.add("sale");
    setTimeout(() => { el.remove(); alTerminar.splice(0).forEach(f => f()); }, 650);
  }
  function iniciar(animar) {
    if (estado !== "espera") return;
    if (!animar || IDIOMA.recarga) { el.classList.add("rapido"); return terminar(); }
    estado = "anima";
    el.classList.add("on");
    if (ajustes.sonidos) setTimeout(() => sonido("arranque"), 250);
    setTimeout(terminar, 3100);
  }
  // si Python no responde, no quedarse con la pantalla negra
  setTimeout(() => iniciar(false), 6000);
  return {
    iniciar, terminar,
    activo: () => estado !== "fin",
    despues(f) { if (estado === "fin") f(); else alTerminar.push(f); },
  };
})();
addEventListener("keydown", () => arranque.activo() && arranque.terminar(), true);
addEventListener("mousedown", () => arranque.activo() && arranque.terminar(), true);

/* ====================================================================== temporadas */
function pascua(y) {          // algoritmo anónimo gregoriano
  const a = y % 19, b = Math.floor(y / 100), c = y % 100, d = Math.floor(b / 4), e = b % 4;
  const f = Math.floor((b + 8) / 25), g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30;
  const i = Math.floor(c / 4), k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451), mes = Math.floor((h + l - 7 * m + 114) / 31);
  return new Date(y, mes - 1, ((h + l - 7 * m + 114) % 31) + 1);
}
function temporadaDe(fecha) {
  const m = fecha.getMonth() + 1, d = fecha.getDate(), y = fecha.getFullYear();
  if ((m === 12 && d >= 31) || (m === 1 && d <= 2)) return "anionuevo";
  if (m === 12 || (m === 1 && d <= 6)) return "navidad";
  const carnaval = new Date(pascua(y).getTime() - 47 * 864e5);
  const dif = (fecha - carnaval) / 864e5;
  if (dif >= -4 && dif <= 1) return "carnaval";
  if ((m === 10 && d >= 24) || (m === 11 && d <= 2)) return "halloween";
  if ((m === 9 && d >= 21) || (m === 10 && d <= 12)) return "primavera";
  return "";
}
const temporada = (() => {
  const cv = $("temporada"), cx = cv.getContext("2d");
  let tipo = "", ps = [], t0 = 0, corriendo = false;
  const COLORES = {
    navidad: ["#ffffff"], anionuevo: ["#ffd36b", "#ff6b9d", "#6be0ff", "#ffffff"],
    carnaval: ["#ff3d7f", "#ffcf3d", "#3dd6ff", "#7dff6b", "#b36bff"],
    halloween: ["#ff8a1e", "#c2410c", "#7c2d12"], primavera: ["#ffc8dd", "#ffafcc", "#fde2e4"],
  };
  function nueva(arriba) {
    const col = COLORES[tipo];
    return { x: Math.random() * cv.width, y: arriba ? -20 : Math.random() * cv.height,
      r: tipo === "navidad" ? Math.random() * 2.2 + .8 : Math.random() * 4 + 3,
      v: tipo === "navidad" ? Math.random() * .6 + .3 : Math.random() * .9 + .5,
      f: Math.random() * 6.28, g: Math.random() * 6.28, c: col[Math.floor(Math.random() * col.length)] };
  }
  function ajustar() {
    cv.width = innerWidth; cv.height = innerHeight;
    const n = tipo === "navidad" ? 90 : tipo === "anionuevo" ? 0 : 45;
    ps = Array.from({ length: n }, () => nueva(false));
  }
  let chispas = [], proximo = 0;
  function fuego(t) {        // año nuevo: fuegos artificiales discretos al fondo
    if (t > proximo) {
      proximo = t + 1400 + Math.random() * 2200;
      const x = cv.width * (.15 + Math.random() * .7), y = cv.height * (.12 + Math.random() * .25);
      const c = COLORES.anionuevo[Math.floor(Math.random() * 4)];
      for (let i = 0; i < 46; i++) {
        const a = i / 46 * 6.28, v = 1.2 + Math.random() * 1.6;
        chispas.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, vida: 1, c });
      }
    }
    for (const p of chispas) {
      p.x += p.vx; p.y += p.vy; p.vy += .025; p.vx *= .985; p.vida -= .012;
      cx.globalAlpha = Math.max(0, p.vida) * .8;
      cx.fillStyle = p.c;
      cx.fillRect(p.x, p.y, 2.2, 2.2);
    }
    chispas = chispas.filter(p => p.vida > 0);
    cx.globalAlpha = 1;
  }
  function paso(t) {
    if (!tipo) { corriendo = false; cx.clearRect(0, 0, cv.width, cv.height); return; }
    if (t - t0 > 33 && !document.body.classList.contains("modo-nav")) {
      t0 = t;
      cx.clearRect(0, 0, cv.width, cv.height);
      if (tipo === "anionuevo") fuego(t);
      for (const p of ps) {
        p.y += p.v; p.f += .02; p.g += .05; p.x += Math.sin(p.f) * (tipo === "navidad" ? .4 : .9);
        if (p.y > cv.height + 20) Object.assign(p, nueva(true));
        cx.save();
        cx.translate(p.x, p.y);
        cx.globalAlpha = tipo === "navidad" ? .75 : .8;
        cx.fillStyle = p.c;
        if (tipo === "navidad") { cx.beginPath(); cx.arc(0, 0, p.r, 0, 6.28); cx.fill(); }
        else if (tipo === "carnaval") { cx.rotate(p.g); cx.scale(1, Math.abs(Math.sin(p.g)) + .15); cx.fillRect(-p.r, -p.r / 2, p.r * 2, p.r); }
        else if (tipo === "halloween") {   // hojas secas
          cx.rotate(p.g / 3); cx.beginPath(); cx.ellipse(0, 0, p.r * 1.4, p.r * .6, 0, 0, 6.28); cx.fill();
          cx.strokeStyle = "rgba(0,0,0,.35)"; cx.beginPath(); cx.moveTo(-p.r * 1.4, 0); cx.lineTo(p.r * 1.4, 0); cx.stroke();
        } else {                             // pétalos
          cx.rotate(p.g / 2); cx.beginPath(); cx.ellipse(0, 0, p.r, p.r * .55, 0, 0, 6.28); cx.fill();
        }
        cx.restore();
      }
    }
    requestAnimationFrame(paso);
  }
  addEventListener("resize", () => tipo && ajustar());
  return {
    poner(t) {
      if (t === tipo) return;
      tipo = t;
      document.body.dataset.temporada = t;
      if (t) { ajustar(); if (!corriendo) { corriendo = true; requestAnimationFrame(paso); } }
    },
  };
})();

/* ====================================================================== video de fondo */
const videoFondo = (() => {
  const capa = $("arte-video");
  let timer = null, idActual = "";
  function quitar() {
    clearTimeout(timer);
    idActual = "";
    for (const v of capa.querySelectorAll("video")) {
      v.classList.remove("on");
      setTimeout(() => { v.pause(); v.removeAttribute("src"); v.load(); v.remove(); }, 900);
    }
  }
  function revisar() {
    const j = actual();
    if (j && j.id === idActual) return;
    quitar();
    if (!j || !j.video || !ajustes.videos_fondo || modo !== "estanteria") return;
    const intentar = () => {
      if (actual() !== j || modo !== "estanteria") return;
      if (capas.length || enCarga) { timer = setTimeout(intentar, 2000); return; }
      idActual = j.id;
      const v = document.createElement("video");
      v.muted = true; v.loop = true; v.playsInline = true; v.src = j.video;
      v.oncanplay = () => { v.play().catch(() => {}); v.classList.add("on"); };
      capa.appendChild(v);
    };
    timer = setTimeout(intentar, 2500);
  }
  return { revisar, quitar };
})();

/* ====================================================================== perfiles */
let perfilActual = null;
const inicial = n => esc((n || "?").trim().charAt(0).toUpperCase());
function avatar(p, cls = "") {
  return `<span class="avatar ${cls}" style="--c:${p.color}">${inicial(p.nombre)}</span>`;
}

let selectorPerfiles = null, turnoPerfiles = 0;
function vistaPerfiles(lista, actualId, primera) {
  if (selectorPerfiles) selectorPerfiles.cerrar(true);
  const el = crear("div", "perfiles-pant");
  const tarjetas = [...lista, { nuevo: true }];
  let idx = Math.max(0, lista.findIndex(p => p.id === actualId));
  el.innerHTML = `<h1>${T("¿Quién juega?")}</h1><div class="perfiles-fila">${tarjetas.map((p, i) => p.nuevo
    ? `<button class="perfil-t nuevo" data-k="${i}"><span class="avatar"><svg class="i" viewBox="0 0 24 24">${ICONOS.mas}</svg></span><b>${T("Nuevo perfil")}</b></button>`
    : `<button class="perfil-t" data-k="${i}">${avatar(p, "xl")}<b>${esc(p.nombre)}</b>${p.pin ? `<small>${icono("candado")} ${T("con PIN")}</small>` : "<small>&nbsp;</small>"}</button>`).join("")}</div>
    <div class="ayuda-p">${T("A elegir · Y editar o borrar")}${primera ? "" : " · " + T("B volver")}<span class="solo-teclado"> · ${T("también con el ratón o las flechas")}</span></div>`;
  document.body.appendChild(el);
  requestAnimationFrame(() => el.classList.add("on"));
  const botones = [...el.querySelectorAll(".perfil-t")];
  function marcar(i) {
    idx = (i + botones.length) % botones.length;
    botones.forEach((b, k) => b.classList.toggle("sel", k === idx));
  }
  function elegir(i) {
    const p = tarjetas[i];
    sonido("elegir");
    if (p.nuevo) return py("nuevoPerfil");
    if (p.pin) return padPin(p);
    py("entrarPerfil", p.id, "");
  }
  function opciones(i) {
    const p = tarjetas[i];
    if (!p || p.nuevo) return;
    menu([
      { t: T("Editar perfil…"), i: "editar", accion: () => py("editarPerfil", p.id) },
      { t: T("Borrar perfil"), i: "basura", peligro: true, oculto: lista.length < 2,
        confirmar: T("Pulsa otra vez: se borran sus datos personales"), accion: () => py("borrarPerfil", p.id) },
    ], botones[i], { titulo: p.nombre });
  }
  botones.forEach((b, i) => {
    b.onmouseenter = () => marcar(i);
    b.onclick = () => { marcar(i); elegir(i); };
    b.oncontextmenu = e => { e.preventDefault(); marcar(i); opciones(i); };
  });
  const capa = {
    el,
    tecla(b) {
      if (b === "izq" || b === "lb") marcar(idx - 1), sonido("mover");
      else if (b === "der" || b === "rb") marcar(idx + 1), sonido("mover");
      else if (b === "a") elegir(idx);
      else if (b === "y" || b === "menu") opciones(idx);
      else if (b === "b" && !primera) capa.cerrar();
      return true;
    },
    cerrar(rapido) {
      el.classList.remove("on");
      setTimeout(() => el.remove(), rapido ? 0 : 400);
      quitarCapa(capa);
      if (selectorPerfiles === capa) selectorPerfiles = null;
    },
  };
  abrirCapa(capa);
  marcar(idx);
  selectorPerfiles = capa;
}

let pad = null;
function padPin(p) {
  if (pad) pad.cerrar();
  let pin = "", f = 0, c = 0;
  const TECLAS = [["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"], ["⌫", "0", "OK"]];
  const el = crear("div", "pinpad");
  document.body.appendChild(el);
  function pintar(error) {
    el.innerHTML = `<div class="caja-pin ${error ? "error" : ""}">${avatar(p, "l")}<h2>${esc(p.nombre)}</h2>
      <div class="puntos">${Array.from({ length: 6 }, (_, i) => `<i class="${i < pin.length ? "on" : ""} ${i >= 4 ? "opc" : ""}"></i>`).join("")}</div>
      <div class="msg">${error ? T("PIN incorrecto") : T("Escribe tu PIN")}</div>
      <div class="teclas-pin">${TECLAS.map((r, fi) => r.map((k, ci) =>
        `<button class="tp ${fi === f && ci === c ? "sel" : ""}" data-k="${k}">${k === "⌫" ? icono("izq") : k}</button>`).join("")).join("")}</div>
      <div class="ayuda-p">${T("A pulsar · B borrar · ☰ aceptar")}</div></div>`;
    el.querySelectorAll(".tp").forEach(b => b.onclick = () => pulsar(b.dataset.k));
  }
  function pulsar(k) {
    sonido("mover");
    if (k === "⌫") pin = pin.slice(0, -1);
    else if (k === "OK") { if (pin.length >= 4) py("entrarPerfil", p.id, pin); return; }
    else if (/\d/.test(k) && pin.length < 6) pin += k;
    pintar();
    if (pin.length === 6) py("entrarPerfil", p.id, pin);
  }
  const capa = {
    el,
    tecla(b) {
      const d = { arriba: [-1, 0], abajo: [1, 0], izq: [0, -1], der: [0, 1] }[b];
      if (d) { f = (f + d[0] + 4) % 4; c = (c + d[1] + 3) % 3; pintar(); sonido("mover"); }
      else if (b === "a") pulsar(TECLAS[f][c]);
      else if (b === "b") { if (pin) pulsar("⌫"); else capa.cerrar(); }
      else if (b === "menu") pulsar("OK");
      return true;
    },
    escribir(k) { if (/^\d$/.test(k)) pulsar(k); else if (k === "⌫") pulsar("⌫"); else if (k === "Aceptar") pulsar("OK"); },
    error() { pin = ""; pintar(true); sonido("error"); },
    cerrar() { el.remove(); quitarCapa(capa); if (pad === capa) pad = null; },
  };
  abrirCapa(capa);
  pintar();
  pad = capa;
}
// teclado físico en el PIN
addEventListener("keydown", e => {
  if (!pad) return;
  if (/^\d$/.test(e.key)) pad.escribir(e.key);
  else if (e.key === "Backspace") pad.escribir("⌫");
  else if (e.key === "Enter") pad.escribir("Aceptar");
  else return;
  e.preventDefault(); e.stopImmediatePropagation();
}, true);

$("b-perfil").onclick = () => py("perfiles");

/* ====================================================================== vitrina */
UI.vitrina = () => {
  if (!actual() || modo !== "estanteria") return;
  videoFondo.quitar();
  const el = crear("div", "vitrina");
  const v = velo(false, () => capa.cerrar());
  document.body.appendChild(el);
  let abierta = false;
  function pintar() {
    const j = actual();
    const h = tono(j.nombre);
    const arte = j.portada ? `background-image:url("${esc(j.portada)}")`
      : `background:linear-gradient(160deg,hsl(${h} 45% 42%),hsl(${(h + 40) % 360} 55% 16%))`;
    const t = fmtTiempo(j.tiempo), u = fmtUltima(j.ultima);
    el.innerHTML = `<div class="vit-escena"><div class="estuche ${abierta ? "abierto" : ""}">
        <div class="bandeja"><div class="disco" style='${arte}'><i></i></div><div class="clip-disco"></div></div>
        <div class="interior-tapa"><div class="librillo">
          <div class="lib-t">${esc(j.nombre)}</div>
          <div class="lib-l">${t ? T("Jugado: {t}", { t }) : T("Sin tiempo registrado")}</div>
          ${u ? `<div class="lib-l">${T("Última vez: {cuando}", { cuando: esc(u) })}</div>` : ""}
          ${j.horas_estimadas ? `<div class="lib-l">${T("Para completarlo: {rango}", { rango: esc(j.horas_estimadas) + " h" })}</div>` : ""}
          ${j.logros ? `<div class="lib-l">${T("{a}/{b} logros", { a: j.logros[0], b: j.logros[1] })}</div>` : ""}
          ${j.estado ? `<div class="lib-l">${ESTADOS[j.estado]}</div>` : ""}
          ${j.notas ? `<div class="lib-n">${esc(j.notas)}</div>` : ""}
        </div></div>
        <div class="tapa-frente" style='${arte}'><div class="plastico"></div></div>
        <div class="lomo-v"><span>${esc(j.nombre)}</span></div>
      </div></div>
      <div class="vit-info"><h2>${esc(j.nombre)}${j.favorito ? ' <span class="estrella">★</span>' : ""}</h2>
        <div class="vit-desc">${esc(j.descripcion || "")}</div>
        <div class="vit-botones"><button class="btn primario" data-a="jugar">${T("Jugar")}</button>
          <button class="btn" data-a="abrir">${abierta ? T("Cerrar la caja") : T("Abrir la caja")}</button>
          <button class="btn" data-a="cerrar">${T("Volver")}</button></div>
        <div class="ayuda-p">${T("A jugar · X abrir o cerrar · ← → otro juego · B volver")}</div></div>`;
    el.querySelector(".estuche").onclick = alternar;
    el.querySelectorAll(".vit-botones .btn").forEach(b => b.onclick = () => accion(b.dataset.a));
  }
  function alternar() {
    abierta = !abierta;
    sonido(abierta ? "abrir" : "elegir");
    el.querySelector(".estuche").classList.toggle("abierto", abierta);
    el.querySelector('[data-a="abrir"]').textContent = abierta ? T("Cerrar la caja") : T("Abrir la caja");
  }
  function accion(a) {
    if (a === "jugar") { capa.cerrar(); lanzar(); }
    else if (a === "abrir") alternar();
    else capa.cerrar();
  }
  function otro(d) {
    const fila = filas[sel.f];
    if (!fila || fila.juegos.length < 2) return;
    sel.i = (sel.i + d + fila.juegos.length) % fila.juegos.length;
    colocar();
    el.classList.add("cambia");
    setTimeout(() => { abierta = false; pintar(); el.classList.remove("cambia"); }, 220);
    sonido("mover");
  }
  const capa = {
    el,
    tecla(b) {
      if (b === "a") accion("jugar");
      else if (b === "x" || b === "y") alternar();
      else if (b === "izq" || b === "lb") otro(-1);
      else if (b === "der" || b === "rb") otro(1);
      else if (b === "b" || b === "r3") capa.cerrar();
      return true;
    },
    cerrar() {
      el.classList.remove("on");
      v.classList.remove("on");
      setTimeout(() => { el.remove(); v.remove(); }, 400);
      quitarCapa(capa);
      videoFondo.revisar();
    },
  };
  abrirCapa(capa);
  pintar();
  requestAnimationFrame(() => requestAnimationFrame(() => {
    el.classList.add("on");
    setTimeout(() => { if (!abierta && el.isConnected) alternar(); }, 650);
  }));
};

/* ====================================================================== juegos nuevos */
function vistaNuevos(lista) {
  let idx = 0;
  const filasHtml = lista.map((g, i) => `<div class="nuevo-f" data-k="${i}">
      <div class="np" style='${g.portada ? `background-image:url("${esc(g.portada)}")` : ""}'></div>
      <div class="nt"><b>${esc(g.nombre)}</b><small>${esc(g.origen || "")}</small></div>
      <button class="btn primario" data-a="agregar">${T("Agregar")}</button><button class="btn" data-a="ignorar">${T("Ignorar")}</button></div>`).join("");
  const capa = vista(T("Juegos nuevos encontrados"),
    T("Juegos instalados que no están en tu estantería: {n}. Nada se agrega sin tu permiso.", { n: lista.length }),
    lista.length ? `<div class="nuevos-top"><button class="btn primario" id="nv-todos">${T("Agregar todos")}</button></div><div class="nuevos-lista">${filasHtml}</div>`
      : `<div class="vacia"><b>${T("No hay juegos nuevos")}</b>${T("Estante X revisa Steam, Lutris, Heroic y tus carpetas de ROMs al iniciar y cada media hora.")}</div>`, {
      tecla(b) {
        const filasEl = [...capa.cuerpo.querySelectorAll(".nuevo-f")];
        if (!filasEl.length) return false;
        if (b === "abajo") marcar(idx + 1);
        else if (b === "arriba") marcar(idx - 1);
        else if (b === "a") actuar(filasEl[idx], "agregar");
        else if (b === "x") actuar(filasEl[idx], "ignorar");
        else if (b === "y") todos_();
        else return false;
        return true;
      },
    });
  function marcar(i) {
    const fs = [...capa.cuerpo.querySelectorAll(".nuevo-f")];
    if (!fs.length) return;
    idx = Math.max(0, Math.min(fs.length - 1, i));
    fs.forEach((f, k) => f.classList.toggle("sel", k === idx));
    fs[idx].scrollIntoView({ block: "nearest", behavior: "smooth" });
    sonido("mover");
  }
  function actuar(f, a) {
    const g = lista[+f.dataset.k];
    py(a === "agregar" ? "agregarNuevo" : "ignorarNuevo", g.comando);
    sonido(a === "agregar" ? "fav" : "elegir");
    f.classList.add("fuera");
    setTimeout(() => {
      f.remove();
      const quedan = capa.cuerpo.querySelectorAll(".nuevo-f").length;
      if (!quedan) capa.cerrar(); else marcar(Math.min(idx, quedan - 1));
    }, 260);
  }
  function todos_() { py("agregarTodosNuevos"); capa.cerrar(); }
  capa.cuerpo.querySelectorAll(".nuevo-f").forEach(f => {
    f.querySelectorAll("button").forEach(b => b.onclick = () => actuar(f, b.dataset.a));
  });
  const bt = capa.cuerpo.querySelector("#nv-todos");
  if (bt) bt.onclick = todos_;
  marcar(0);
}

/* ====================================================================== logros de Steam y RetroAchievements */
let vistaLogrosAbierta = null;
function logrosExternos(fuente, lista) {
  const capa = vistaLogrosAbierta;
  if (!capa || !capa.el.isConnected || !lista || !lista.length) return;
  const hechos = lista.filter(l => l.obtenido).length;
  const sec = crear("div", "externos", `<div class="h3">${esc(fuente)} · ${T("{a} de {b}", { a: hechos, b: lista.length })}</div>
    <div class="xp-linea"><div class="bar"><div style="width:${hechos / lista.length * 100}%"></div></div></div>
    <div class="rejilla-logros">${lista.map(l => `<div class="logro ${l.obtenido ? "" : "bloq"}">
      <div class="medalla img">${l.icono ? `<img loading="lazy" src="${esc(l.icono)}">` : icono("trofeo")}</div>
      <div style="flex:1;min-width:0"><div class="lt">${esc(l.titulo)}</div><div class="ld">${esc(l.desc || T("Logro oculto"))}</div>
      ${l.obtenido ? `<div class="ld">${T("Obtenido el {fecha}", { fecha: fmtFecha(l.obtenido) })}</div>` : ""}</div></div>`).join("")}</div>`);
  const ancla = capa.cuerpo.querySelector(".xp-linea");
  ancla.after(sec);
}

/* ====================================================================== sonidos nuevos */
const sonidoBase = sonido;
// eslint-disable-next-line no-global-assign
sonido = function (tipo) {
  if (!ajustes.sonidos) return;
  if (tipo === "arranque") {
    audioInit();
    if (!ctx) return;
    [261.6, 329.6, 392, 523.3].forEach((f, i) => tono1(f, 1.2 - i * .15, "triangle", .12, sfxBus, i * .12, .02));
    ruido(.6, 1800, 300, .05, 0);
    return;
  }
  if (tipo === "abrir") { audioInit(); if (ctx) { ruido(.12, 3000, 800, .08); tono1(660, .15, "sine", .08, sfxBus, .05); } return; }
  if (tipo === "error") { audioInit(); if (ctx) { tono1(220, .18, "square", .06); tono1(180, .22, "square", .06, sfxBus, .12); } return; }
  return sonidoBase(tipo);
};

/* ====================================================================== enganches */
const colocarBase = colocar;
// eslint-disable-next-line no-global-assign
colocar = function (opc) { colocarBase(opc); videoFondo.revisar(); };

const vistaBase = EX.vista;
window.EXTRA = {
  ajustes(a) {
    temporada.poner(a.temporadas ? temporadaDe(new Date()) : "");
    arranque.iniciar(a.animacion_inicio !== false);
    if (!a.videos_fondo) videoFondo.quitar(); else videoFondo.revisar();
  },
};
setInterval(() => ajustes.temporadas && temporada.poner(temporadaDe(new Date())), 3600e3);

Object.assign(EX, {
  vista(tipo, d) {
    if (tipo === "nuevos") return vistaNuevos(d);
    const antes = capas.length;
    vistaBase(tipo, d);
    if (tipo === "logros" && capas.length > antes) vistaLogrosAbierta = capas[capas.length - 1];
  },
  logrosExternos,
  perfiles(lista, actualId, primera) {
    const t = ++turnoPerfiles;
    arranque.despues(() => t === turnoPerfiles && vistaPerfiles(lista, actualId, primera));
  },
  perfil(p) {
    perfilActual = p;
    $("b-perfil").innerHTML = avatar(p);
    $("b-perfil").title = T("Perfil: {nombre} (cambiar)", { nombre: p.nombre });
  },
  pinIncorrecto() { if (pad) pad.error(); },
  perfilListo() {
    turnoPerfiles++;
    if (pad) pad.cerrar();
    if (selectorPerfiles) selectorPerfiles.cerrar();
    if (perfilActual) toast({ t1: T("Perfil"), t2: perfilActual.nombre, icono: "persona", dur: 2200 });
  },
  hayNuevos(n) {
    UI.nNuevos = n;
    $("b-mas").classList.toggle("con-aviso", n > 0);
    $("b-mas").dataset.n = n > 9 ? "9+" : String(n);
  },
});
const modoBase = EX.modo;
EX.modo = m => { modoBase(m); if (m !== "estanteria") videoFondo.quitar(); else videoFondo.revisar(); };
const juegoBase = EX.modoJuego;
EX.modoJuego = si => { juegoBase(si); if (si) videoFondo.quitar(); };
