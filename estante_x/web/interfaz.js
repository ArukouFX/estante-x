"use strict";
/* Estante X: barra superior, menus, vistas (estadisticas, logros, galeria), teclado en pantalla,
   notificaciones y entrada unificada de teclado, raton y mando. */

if (window.qt && window.QWebChannel) {
  new QWebChannel(qt.webChannelTransport, ch => { puente = ch.objects.puente; puente.listo(); });
}

let modo = "estanteria";
let navEstado = { url: "", atras: false, adelante: false, cargando: false, pestanas: [] };
let remotoInfo = null;
const crear = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };

/* ====================================================================== capas */
const capas = [];
const UI = { abierto: () => capas.length > 0 };
window.UI = UI;

function abrirCapa(capa) {
  if (!capas.length && modo === "navegador") py("congelar", true);
  capas.push(capa);
  mostrarBarra(true);
}
function quitarCapa(capa) {
  const i = capas.indexOf(capa);
  if (i < 0) return;
  capas.splice(i, 1);
  if (!capas.length && modo === "navegador") {
    $("congelado").classList.remove("on");
    py("congelar", false);
  }
}
function velo(claro, alCerrar) {
  const v = crear("div", "velo");
  if (claro) v.style.background = "transparent", v.style.backdropFilter = "none";
  document.body.appendChild(v);
  requestAnimationFrame(() => v.classList.add("on"));
  v.addEventListener("mousedown", e => { if (e.target === v) alCerrar(); });
  return v;
}

/* ====================================================================== menus */
function menu(items, ancla, opc = {}) {
  const el = crear("div", "menu");
  const v = opc.padre ? null : velo(true, () => cerrarCadena(capa));
  const filas = [];
  if (opc.titulo) el.appendChild(crear("div", "tit", esc(opc.titulo)));
  for (const it of items) {
    if (it === "-") { el.appendChild(crear("div", "sep")); continue; }
    if (it.oculto) continue;
    const f = crear("div", "mi" + (it.peligro ? " peligro" : ""),
      (it.i ? icono(it.i) : "") + `<span>${esc(it.t)}</span>` +
      (it.check ? `<span class="check">${icono("check")}</span>` : "") +
      (it.sub ? `<span class="ex">${icono("der", 'style="width:14px;height:14px"')}</span>` : it.ex ? `<span class="ex">${esc(it.ex)}</span>` : ""));
    f._it = it;
    f.addEventListener("mouseenter", () => marcar(filas.indexOf(f)));
    f.addEventListener("click", () => activar(f));
    el.appendChild(f);
    filas.push(f);
  }
  document.body.appendChild(el);
  // posicion: con un tamaño de texto mayor el menú tiene zoom, que agranda su tamaño y también
  // multiplica left y top; las cuentas se hacen en píxeles de pantalla y se dividen por el zoom
  const k = parseFloat(getComputedStyle(el).zoom) > 0 ? parseFloat(getComputedStyle(el).zoom) : 1;
  el.style.maxHeight = (innerHeight - 24) / k + "px";
  const w = el.offsetWidth * k, h = el.offsetHeight * k;
  const r = ancla instanceof Element ? ancla.getBoundingClientRect() : null;
  let x = r ? (opc.lado ? r.right + 6 : r.right - w) : ancla ? ancla.x : 0;
  let y = r ? (opc.lado ? r.top - 6 : r.bottom + 10) : ancla ? ancla.y : 0;
  if (opc.centro) { x = (innerWidth - w) / 2; y = 90; }
  if (opc.lado && r && x + w > innerWidth - 12) x = r.left - w - 6;   // submenú a la izquierda si no cabe
  x = Math.max(12, Math.min(x, innerWidth - w - 12));
  y = Math.max(12, Math.min(y, innerHeight - h - 12));
  el.style.left = x / k + "px"; el.style.top = y / k + "px";

  let idx = -1;
  function marcar(i) {
    if (!filas.length) return;
    idx = (i + filas.length) % filas.length;
    filas.forEach((f, k) => f.classList.toggle("sel", k === idx));
    filas[idx].scrollIntoView({ block: "nearest" });   // el menú tiene barra si no cabe en la pantalla
  }
  function activar(f) {
    const it = f._it;
    sonido("elegir");
    if (it.sub) {
      const sub = typeof it.sub === "function" ? it.sub() : it.sub;
      menu(sub, f, { padre: capa, lado: true });
      return;
    }
    if (it.confirmar && !f._confirmado) {
      f._confirmado = true;
      f.querySelector("span").textContent = it.confirmar;
      return;
    }
    if (!it.mantener) cerrarCadena(capa);
    if (it.accion) it.accion();
  }
  const capa = {
    el, padre: opc.padre,
    tecla(b) {
      if (b === "arriba") marcar(idx - 1), sonido("mover");
      else if (b === "abajo") marcar(idx + 1), sonido("mover");
      else if (b === "a" || (b === "der" && filas[idx] && filas[idx]._it.sub)) filas[idx] && activar(filas[idx]);
      else if (b === "b" || b === "izq" || b === "menu" && !opc.padre) capa.cerrar();
      return true;
    },
    cerrar() {
      el.remove();
      if (v) { v.classList.remove("on"); setTimeout(() => v.remove(), 300); }
      quitarCapa(capa);
    },
  };
  abrirCapa(capa);
  marcar(0);
  return capa;
}
function cerrarCadena(capa) { let c = capa; while (c) { const p = c.padre; c.cerrar(); c = p; } }

/* ----- menus concretos ----- */
function categoriasExistentes() {
  return [...new Set(todos.flatMap(j => j.categorias || []))].sort(comparar);
}
UI.menuJuego = (ancla) => {
  const j = actual();
  if (!j) return;
  const estados = [["", T("Sin estado")], ["pendiente", T("Pendiente")], ["jugando", T("En curso")],
    ["completado", T("Completado")], ["abandonado", T("Abandonado")]];
  menu([
    { t: T("Jugar"), i: "play", accion: lanzar },
    { t: T("Ficha del juego"), i: "juego", ex: "Y", accion: () => py("pedir", "ficha", j.id) },
    { t: T("Ver en vitrina"), i: "disco", ex: "V", accion: () => UI.vitrina() },
    { t: j.favorito ? T("Quitar de favoritos") : T("Marcar como favorito"), i: "estrella", accion: favorito },
    { t: T("Estado"), i: "bandera", ex: ESTADOS[j.estado] || "", sub: () => estados.map(([k, t]) =>
        ({ t, check: (j.estado || "") === k, accion: () => py("estado", j.id, k) })) },
    { t: T("Categorías"), i: "etiqueta", sub: () => [
        ...categoriasExistentes().map(c => ({ t: c, check: (j.categorias || []).includes(c), accion: () => py("categoria", j.id, c) })),
        ...(categoriasExistentes().length ? ["-"] : []),
        { t: T("Nueva categoría…"), i: "mas", accion: () => py("nuevaCategoria", j.id) }] },
    "-",
    { t: j.notas ? T("Editar nota") : T("Añadir nota"), i: "nota", accion: () => teclado.abrir("nota", j.notas || "", j.id) },
    { t: T("Tiempo para completarlo"), i: "reloj", ex: j.horas_estimadas ? `${j.horas_estimadas} h` : "", sub: () => [
        { t: T("Escribir horas…"), i: "editar", accion: () => teclado.abrir("horas", j.horas_estimadas || "", j.id) },
        { t: T("Consultar en IGDB"), i: "descargar", oculto: !ajustes.igdb, accion: () => py("accionJuego", "igdb", j.id) },
        { t: T("Ver en HowLongToBeat"), i: "globo", accion: () => py("accionJuego", "hltb", j.id) }] },
    { t: T("Video de fondo"), i: "video", ex: j.video ? T("Sí") : "", sub: () => [
        { t: T("Tráiler de Steam"), i: "descargar", oculto: !j.steam, accion: () => py("accionJuego", "trailer", j.id) },
        { t: T("Enlace de internet…"), i: "globo", accion: () => teclado.abrir("video", "", j.id) },
        { t: T("Archivo del equipo…"), i: "carpeta", accion: () => py("accionJuego", "video_archivo", j.id) },
        { t: T("Quitar video"), i: "basura", oculto: !j.video, accion: () => py("accionJuego", "video_quitar", j.id) }] },
    "-",
    { t: T("Capturas"), i: "imagen", ex: j.capturas ? String(j.capturas) : "", accion: () => py("pedir", "galeria", j.id) },
    { t: T("Partidas guardadas"), i: "respaldo", accion: () => py("pedir", "guardados", j.id) },
    { t: T("Logros del juego"), i: "trofeo", ex: j.logros ? `${j.logros[0]}/${j.logros[1]}` : "", accion: () => py("pedir", "logros", j.id) },
    { t: T("Rendimiento…"), i: "rayo", accion: () => py("editar", j.id, 1) },
    { t: T("Editar…"), i: "editar", accion: () => py("editar", j.id, 0) },
    { t: T("Actualizar datos e imágenes"), i: "descargar", oculto: !j.descargable, accion: () => py("actualizarDatos", j.id) },
    "-",
    { t: T("Quitar del catálogo"), i: "basura", peligro: true, confirmar: T("Pulsa otra vez para quitarlo"), accion: () => py("quitar", j.id) },
  ], ancla && ancla.clientX != null ? { x: ancla.clientX, y: ancla.clientY } : $("b-opciones"), { titulo: j.nombre });
};
function menuImportar() {
  return [
    { t: T("Desde {origen}", { origen: "Steam" }), i: "caja", accion: () => py("importar", "steam") },
    { t: T("Desde {origen}", { origen: "Lutris" }), i: "caja", accion: () => py("importar", "lutris") },
    { t: T("Desde {origen}", { origen: "Heroic (Epic, GOG, Amazon)" }), i: "caja", accion: () => py("importar", "heroic") },
    { t: T("Carpeta de ROMs…"), i: "carpeta", accion: () => py("importar", "roms") },
  ];
}
function menuMas(ancla) {
  menu([
    { t: T("Añadir juego…"), i: "mas", accion: () => py("anadir") },
    { t: T("Importar"), i: "caja", sub: menuImportar },
    { t: T("Juegos nuevos encontrados"), i: "caja", ex: String(UI.nNuevos || ""), oculto: !UI.nNuevos, accion: () => py("verNuevos") },
    "-",
    { t: T("Lista de deseos"), i: "corazon", accion: () => py("pedir", "deseos", "") },
    { t: T("Sincronizar ahora"), i: "sincro", oculto: !ajustes.sincro, accion: () => py("sincronizar") },
    { t: T("Copia de seguridad"), i: "respaldo", sub: [
      { t: T("Crear copia"), i: "descargar", accion: () => py("respaldo", "crear") },
      { t: T("Restaurar copia…"), i: "regreso", accion: () => py("respaldo", "restaurar") }] },
    { t: T("Enviar biblioteca a Sunshine"), i: "movil", oculto: !ajustes.conectividad, accion: () => py("sunshine") },
    { t: T("Buscar actualizaciones"), i: "actualizar", accion: () => py("actualizar") },
    { t: T("Medir el rendimiento"), i: "rayo", ex: "F3", accion: () => EX.diagnostico() },
  ], ancla);
}
function menuEnergia(ancla) {
  return menu(itemsEnergia(), ancla);
}
function itemsEnergia() {
  return [
    { t: T("Suspender"), i: "luna", accion: () => py("energia", "suspender") },
    { t: T("Reiniciar"), i: "reiniciar", confirmar: T("Pulsa otra vez para reiniciar"), accion: () => py("energia", "reiniciar") },
    { t: T("Apagar"), i: "energia", peligro: true, confirmar: T("Pulsa otra vez para apagar"), accion: () => py("energia", "apagar") },
    "-",
    { t: ajustes.consola ? T("Cerrar sesión") : T("Salir al escritorio"), i: "salir", accion: () => py("energia", "salir") },
  ];
}
function menuRapido() {
  const nav = modo === "navegador";
  menu([
    { t: nav ? T("Escribir dirección") : T("Buscar juego"), i: nav ? "globo" : "lupa", accion: () => teclado.abrir(nav ? "url" : "buscar") },
    { t: T("Filtros"), i: "filtro", oculto: nav, ex: hayFiltros() ? "•" : "", accion: () => menuFiltros() },
    { t: T("Vista"), i: "cuadricula", oculto: nav, sub: () => [["estanteria", T("Estantería 3D")], ["cuadricula", T("Cuadrícula")], ["lista", T("Lista")]]
        .map(([k, t]) => ({ t, check: coleccion.modo() === k, accion: () => py("ajusteCambiar", "", "vista", JSON.stringify(k)) })) },
    { t: nav ? T("Volver a la biblioteca") : T("Abrir el navegador"), i: nav ? "estante" : "globo", accion: () => cambiarModo(nav ? "estanteria" : "navegador") },
    { t: T("Añadir juego…"), i: "mas", oculto: nav, accion: () => py("anadir") },
    { t: T("Importar"), i: "caja", oculto: nav, sub: menuImportar },
    { t: T("Juegos nuevos encontrados"), i: "caja", ex: String(UI.nNuevos || ""), oculto: !UI.nNuevos, accion: () => py("verNuevos") },
    "-",
    { t: T("Cambiar de perfil"), i: "persona", accion: () => py("perfiles") },
    { t: T("Retos de la semana"), i: "bandera", accion: () => py("pedir", "retos", "") },
    { t: T("¿A qué juego? (ruleta)"), i: "dado", oculto: nav, accion: () => ruleta() },
    { t: T("Estadísticas"), i: "grafico", accion: () => py("pedir", "estadisticas", "") },
    { t: T("Resumen del año"), i: "calendario", accion: () => py("pedir", "resumen", "") },
    { t: T("Lista de deseos"), i: "corazon", accion: () => py("pedir", "deseos", "") },
    { t: T("Logros"), i: "trofeo", accion: () => py("pedir", "logros", (actual() || {}).id || "") },
    { t: T("Capturas del juego"), i: "imagen", oculto: nav || !actual(), accion: () => py("pedir", "galeria", actual().id) },
    { t: T("Tomar captura ahora"), i: "camara", accion: () => py("tomarCaptura") },
    { t: T("Notificaciones"), i: "campana", accion: () => historial.ver() },
    { t: T("Control remoto"), i: "qr", oculto: !ajustes.conectividad, accion: () => py("pedir", "remoto", "") },
    "-",
    { t: T("Ajustes"), i: "ajustes", accion: () => py("ajustes") },
    { t: T("Energía"), i: "energia", sub: itemsEnergia },
  ], null, { centro: true, titulo: "Estante X" });
}

/* ====================================================================== vistas */
function vista(titulo, sub, html, opc = {}) {
  const v = velo(!!opc.claro, () => capa.cerrar());
  const el = crear("section", "vista", `<header><div><h2>${esc(titulo)}</h2><div class="sub">${sub || ""}</div></div>
    <div class="sp"></div><button class="ic" aria-label="Cerrar">${icono("x")}</button></header><div class="cuerpo">${html}</div>`);
  document.body.appendChild(el);
  const cuerpo = el.querySelector(".cuerpo");
  el.querySelector("header .ic").onclick = () => capa.cerrar();
  const capa = {
    el, cuerpo,
    tecla(b) {
      if (opc.tecla && opc.tecla(b)) return true;
      if (b === "b") capa.cerrar();
      else if (b === "abajo") cuerpo.scrollBy({ top: 160 });
      else if (b === "arriba") cuerpo.scrollBy({ top: -160 });
      return true;
    },
    cerrar() {
      el.remove(); v.classList.remove("on"); setTimeout(() => v.remove(), 300);
      quitarCapa(capa);
      if (opc.alCerrar) opc.alCerrar();
    },
  };
  abrirCapa(capa);
  return capa;
}
const horas = s => {
  const h = Math.floor(s / 3600), m = Math.round((s % 3600) / 60);
  return h ? `${unidad(h, "hour")}<small> ${unidad(m, "minute")}</small>` : unidad(m, "minute");
};

function vistaEstadisticas(d) {
  const max = Math.max(1, ...d.dias.map(x => x.seg));
  const barras = d.dias.map(x => {
    const f = new Date(x.fecha + "T12:00");
    const alto = Math.max(2, x.seg / max * 100);
    return `<div class="barra-dia ${x.seg ? "" : "cero"}" title="${unidad(+(x.seg / 3600).toFixed(1), "hour")}">
      <div style="height:${alto}%"></div><span>${fmtFecha(f, { weekday: "short" })} ${fmtFecha(f, { day: "numeric" })}</span></div>`;
  }).join("");
  const topMax = Math.max(1, ...d.top.map(t => t.tiempo));
  const top = d.top.length ? d.top.map(t => `<div class="top-fila"><div class="mini" style="${t.portada ? `background-image:url('${t.portada}')` : ""}"></div>
      <div class="nom">${esc(t.nombre)}</div><div class="pista"><div style="width:${t.tiempo / topMax * 100}%"></div></div>
      <div class="hrs">${unidad(+(t.tiempo / 3600).toFixed(1), "hour")}</div></div>`).join("")
    : `<div class="vacia">${T("Juega desde Estante X para ver tu ranking.")}</div>`;
  const nombresEst = { "": T("Sin estado"), ...ESTADOS };
  const est = Object.entries(d.estados).map(([k, n]) => `<span class="chip ${k ? "estado " + k : ""}">${nombresEst[k]}: ${n}</span>`).join("");
  const n = d.nivel;
  vista(T("Estadísticas"), T("Sesiones registradas: {n}", { n: fmtNum(d.sesiones) }), `
    <div class="tarjetas">
      <div class="tarjeta"><div class="k">${T("Tiempo total")}</div><div class="v">${horas(d.total)}</div></div>
      <div class="tarjeta"><div class="k">${T("Últimos 7 días")}</div><div class="v">${horas(d.semana)}</div></div>
      <div class="tarjeta"><div class="k">${T("Racha actual")}</div><div class="v">${unidad(d.racha, "day")}<small> · ${T("mejor: {n}", { n: unidad(d.mejor_racha, "day") })}</small></div></div>
      <div class="tarjeta"><div class="k">${T("Completados")}</div><div class="v">${d.completados}<small> / ${d.juegos}</small></div></div>
    </div>
    <div class="h3">${T("Últimos 14 días")}</div><div class="barras">${barras}</div>
    <div class="h3">${T("Más jugados")}</div>${top}
    <div class="h3">${T("Nivel {n}", { n: n.nivel })}</div>
    <div class="xp-linea"><div class="bar"><div style="width:${n.frac * 100}%"></div></div>
      <span class="sub">${n.xp} / ${n.hasta} XP</span></div>
    <div class="h3">${T("Estados")}</div><div class="estados">${est}</div>`);
}

function tarjetaLogro(l) {
  const p = l.progreso && !l.obtenido ? `<div class="lp"><div style="width:${l.progreso[0] / l.progreso[1] * 100}%"></div></div>
    <div class="ld">${T("{a} de {b}", { a: fmtNum(l.progreso[0]), b: fmtNum(l.progreso[1]) })}</div>` : "";
  const fecha = l.obtenido ? `<div class="ld">${T("Obtenido el {fecha}", { fecha: fmtFecha(l.obtenido) })}</div>` : "";
  return `<div class="logro ${l.obtenido ? "" : "bloq"}"><div class="medalla">${icono(ICONOS_LOGRO[l.icono] || "trofeo")}</div>
    <div style="flex:1;min-width:0"><div class="lt">${esc(l.titulo)}</div><div class="ld">${esc(l.desc)}</div>${p}${fecha}</div>
    <div class="lx">+${l.xp} XP</div></div>`;
}
const ICONOS_LOGRO = { bandera: "bandera", play: "play", reloj: "reloj", corona: "corona", regreso: "regreso", llama: "llama",
  trofeo: "trofeo", estrella: "estrella", camara: "camara", estante: "estante", brujula: "brujula", luna: "luna", sol: "sol" };

function vistaLogros(d) {
  const n = d.nivel;
  const hechos = d.generales.filter(l => l.obtenido).length;
  const juego = d.juego.length ? `<div class="h3">${esc(d.juego_nombre)}</div><div class="rejilla-logros">${d.juego.map(tarjetaLogro).join("")}</div>` : "";
  const capa = vista(T("Logros"), `${T("Nivel {n}", { n: n.nivel })} · ${fmtNum(n.xp)} XP · ${T("Logros obtenidos: {n}", { n: d.total })}`, `
    <div class="xp-linea"><div class="medalla" style="width:54px;height:54px;font-weight:900;font-size:20px">${n.nivel}</div>
      <div class="bar"><div style="width:${n.frac * 100}%"></div></div><span class="sub">${T("faltan {xp} XP para el nivel {n}", { xp: fmtNum(n.hasta - n.xp), n: n.nivel + 1 })}</span></div>
    ${juego}
    <div class="h3">${T("Generales")} · ${T("{a} de {b}", { a: hechos, b: d.generales.length })}</div><div class="rejilla-logros">${d.generales.map(tarjetaLogro).join("")}</div>
    <div class="h3">${T("Por juego")}</div><div class="sub">${T("Logros obtenidos entre todos tus juegos: {n}. Cada juego tiene {m}: jugarlo, volver a él, sumar horas, completarlo y fotografiarlo.", { n: d.por_juego_total, m: d.n_juego })}</div>`);
  return capa;
}

/* ----- galeria ----- */
function vistaGaleria(d) {
  let i = 0;
  const medio = c => c.video
    ? (c.poster ? `<img loading="lazy" src="${c.poster}">` : `<video src="${c.url}#t=1" preload="metadata" muted></video>`)
    : `<img loading="lazy" src="${c.url}">`;
  const html = d.capturas.length ? `<div class="galeria">${d.capturas.map((c, k) => `
    <div class="cuadro" data-k="${k}"><div class="marco"><i class="esq1"></i><i class="esq2"></i>
      <div class="paspartu">${medio(c)}</div></div>
      ${c.video ? `<span class="play">${icono("play")}</span>` : ""}
      ${c.fav ? `<span class="fav-clip">${T("Guardado")}</span>` : ""}
      ${c.steam ? '<span class="etq">Steam</span>' : ""}<div class="placa-c">${c.video ? T("Clip") + " · " : ""}${esc(c.fecha)}</div></div>`).join("")}</div>`
    : `<div class="vacia"><b>${T("Todavía no hay capturas ni clips de este juego")}</b>${T("Mientras juegas, pulsa {combo} en el mando para guardar una captura, o {combo_clip} para guardar los últimos segundos como clip.", { combo: esc(d.combo), combo_clip: esc(d.combo_clip) })}</div>`;
  const nClips = d.capturas.filter(c => c.video).length, nFotos = d.capturas.length - nClips;
  const sub = T("Capturas: {a} · clips: {b}", { a: nFotos, b: nClips }) +
    (nClips && d.clips_dias ? " · " + T("los clips se borran a los {n} días salvo los guardados", { n: d.clips_dias }) : "");
  const capa = vista(`${T("Capturas y clips")} · ${d.nombre}`, sub, html, {
    tecla(b) {
      const cs = [...capa.el.querySelectorAll(".cuadro")];
      if (!cs.length) return false;
      const cols = cs.filter(c => c.offsetTop === cs[0].offsetTop).length || 1;
      const mapa = { izq: -1, der: 1, arriba: -cols, abajo: cols };
      if (b in mapa) { i = Math.max(0, Math.min(cs.length - 1, i + mapa[b])); marcarC(cs); sonido("mover"); return true; }
      if (b === "a") { visor(d, i); return true; }
      if (b === "x" && !d.capturas[i].video) { py("capturaAccion", "fondo", d.capturas[i].ruta, d.gid); return true; }
      return false;
    },
  });
  function marcarC(cs) {
    cs.forEach((c, k) => c.classList.toggle("sel", k === i));
    cs[i].scrollIntoView({ block: "nearest", behavior: "smooth" });
  }
  capa.el.querySelectorAll(".cuadro").forEach(c => c.onclick = () => { i = +c.dataset.k; visor(d, i); });
  const cs = [...capa.el.querySelectorAll(".cuadro")];
  if (cs.length) marcarC(cs);
}
function visor(d, i) {
  const el = crear("div", "", "");
  el.id = "visor";
  document.body.appendChild(el);
  let borrar = false;
  function pintar() {
    const c = d.capturas[i];
    borrar = false;
    const m = c.video ? `<video src="${c.url}" controls autoplay></video>` : `<img src="${c.url}">`;
    el.innerHTML = `<div class="marco"><i class="esq1"></i><i class="esq2"></i><div class="paspartu">${m}</div>
      <div class="placa-c">${esc(d.nombre)} · ${c.video ? T("Clip") + " · " : ""}${esc(c.fecha)}</div></div>
      <div class="acciones-v">
        <button class="btn" data-a="izq">${icono("izq")}</button>
        ${c.video ? `<button class="btn" data-a="favclip">${c.fav ? T("No conservar") : T("Conservar siempre")} <span class="xb x">X</span></button>
          <button class="btn" data-a="youtube">${icono("subir", 'style="width:14px;height:14px;vertical-align:-2px"')} ${T("Subir a YouTube")}</button>
          <button class="btn" data-a="subido">${T("Ya lo subí: borrar copia")}</button>`
        : `<button class="btn" data-a="fondo">${T("Usar como fondo")} <span class="xb x">X</span></button>`}
        ${c.video ? `<button class="btn" data-a="reproductor">${T("Ver en el reproductor")}</button>` : `<button class="btn" data-a="carpeta">${T("Abrir carpeta")}</button>`}
        ${c.steam ? "" : `<button class="btn" data-a="borrar">${T("Eliminar")} <span class="xb y">Y</span></button>`}
        <button class="btn" data-a="der">${icono("der")}</button>
        <button class="btn" data-a="cerrar">${T("Cerrar")} <span class="xb b">B</span></button></div>`;
    el.querySelectorAll("[data-a]").forEach(b => b.onclick = () => accion(b.dataset.a));
  }
  function accion(a) {
    const c = d.capturas[i];
    if (a === "izq" || a === "der") { i = (i + (a === "izq" ? -1 : 1) + d.capturas.length) % d.capturas.length; pintar(); sonido("mover"); }
    else if (a === "fondo") py("capturaAccion", "fondo", c.ruta, d.gid);
    else if (a === "favclip" || a === "youtube" || a === "subido") { py("capturaAccion", a, c.ruta, d.gid); capa.cerrar(); }
    else if (a === "carpeta" || a === "reproductor") py("capturaAccion", a, c.ruta, d.gid);
    else if (a === "borrar" && !c.steam) {
      if (!borrar) { borrar = true; el.querySelector('[data-a="borrar"]').firstChild.textContent = T("Pulsa otra vez para eliminar") + " "; return; }
      py("capturaAccion", "borrar", c.ruta, d.gid);
      capa.cerrar();
    } else if (a === "cerrar") capa.cerrar();
  }
  const capa = {
    el,
    tecla(b) {
      const m = { izq: "izq", der: "der", x: d.capturas[i].video ? "favclip" : "fondo", y: "borrar", b: "cerrar", a: "cerrar" };
      if (m[b]) accion(m[b]);
      return true;
    },
    cerrar() { el.remove(); quitarCapa(capa); },
  };
  abrirCapa(capa);
  pintar();
}

function vistaRemoto(d) {
  d = d || remotoInfo;
  if (!d) return py("pedir", "remoto", "");
  vista(T("Control remoto"), T("Escanea el código con el móvil, conectado a la misma red de casa"), `
    <div class="qr-caja"><div class="qr">${d.qr || ""}</div>
      <div><div class="sub">${T("Dirección")}</div><div class="remoto-url">${esc(d.url)}</div>
        <div class="sub" style="margin-top:26px">${T("PIN")}</div><div class="remoto-pin">${esc(d.pin)}</div>
        <div class="sub" style="margin-top:26px;line-height:1.6">${T("Desde el móvil puedes abrir juegos, tomar capturas y clips, cerrar el juego en curso y suspender o apagar la PC. En el navegador del móvil, «Añadir a pantalla de inicio» lo deja como una aplicación. El PIN se cambia en Ajustes.")}</div></div></div>`);
}

/* ----- retos de la semana ----- */
function fmtMeta(r, v) {
  if (["pendientes", "regreso", "larga"].includes(r.tipo)) {
    const h = x => x >= 3600 ? unidad(+(x / 3600).toFixed(1), "hour") : unidad(Math.round(x / 60), "minute");
    return T("{a} de {b}", { a: h(v), b: h(r.meta) });
  }
  return T("{a} de {b}", { a: v, b: r.meta });
}
function vistaRetos(d) {
  const html = d.lista.map(r => `<div class="reto ${r.hecho ? "hecho" : ""}">
      <div class="medalla">${icono(r.hecho ? "check" : "bandera")}</div>
      <div style="flex:1;min-width:0"><div class="rt">${esc(r.titulo)}</div><div class="rd">${esc(r.desc)}</div>
        <div class="rb"><div style="width:${r.avance / r.meta * 100}%"></div></div>
        <div class="rd">${r.hecho ? T("Cumplido") : fmtMeta(r, r.avance)}</div></div>
      <div class="rx">+${r.xp} XP<small>${r.hecho ? "" : T("pendiente")}</small></div></div>`).join("");
  vista(T("Retos de la semana"), `${T("Cumplidos: {a} de {b}", { a: d.hechos, b: d.total })} · ${T("Días restantes: {n}", { n: d.dias })} · ${T("cada lunes hay retos nuevos")}`,
    html + `<div class="sub" style="margin-top:8px">${T("Los retos se eligen según tu biblioteca: pendientes, juegos olvidados y los que tienes en curso.")}</div>`);
}

/* ----- ruleta ----- */
function ruleta() {
  if (!filas.length || ocupado || enCarga) return;
  EX.cerrarVistas();
  let f = filas.findIndex(x => x.etiqueta.startsWith(T("Pendientes")));
  if (f < 0) f = filas.findIndex(x => x.etiqueta.startsWith(T("Todos")));
  if (f < 0) f = 0;
  const n = filas[f].juegos.length;
  if (n < 2) return;
  ocupado = true;
  const aviso = crear("div", "", filas[f].etiqueta.startsWith(T("Pendientes")) ? T("Ruleta de pendientes") : T("Ruleta"));
  aviso.id = "ruleta-aviso";
  document.body.appendChild(aviso);
  sel = { f, i: sel.f === f ? sel.i : 0 };
  ocupado = false; colocar(); ocupado = true;
  const pasos = n * 2 + Math.floor(Math.random() * n);
  let k = 0;
  const paso = () => {
    sel.i = (sel.i + 1) % n;
    ocupado = false; colocar(); ocupado = true;
    sonido("mover");
    k++;
    if (k < pasos) {
      const t = k / pasos;
      setTimeout(paso, 45 + Math.pow(t, 3) * 420);
    } else {
      ocupado = false;
      aviso.remove();
      fanfarria(false);
      const j = actual();
      setTimeout(() => menu([
        { t: T("Jugar {nombre}", { nombre: j.nombre }), i: "play", accion: lanzar },
        { t: T("Girar otra vez"), i: "dado", accion: () => setTimeout(ruleta, 200) },
      ], $("b-opciones"), { titulo: T("La ruleta eligió") }), 500);
    }
  };
  setTimeout(paso, 200);
}

/* ====================================================================== teclado en pantalla */
const teclado = (() => {
  const LETRAS = [["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
    ["q", "w", "e", "r", "t", "y", "u", "i", "o", "p"],
    ["a", "s", "d", "f", "g", "h", "j", "k", "l", "ñ"],
    ["⇧", "´", "z", "x", "c", "v", "b", "n", "m", "⌫"]];
  const SIMBOLOS = [["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
    ["!", "@", "#", "$", "%", "&", "*", "(", ")", "_"],
    ["-", "+", "=", "/", ":", ";", "'", '"', "?", "¿"],
    ["⇧", ".", ",", "¡", "<", ">", "[", "]", "\\", "⌫"]];
  const ACENTOS = { a: "á", e: "é", i: "í", o: "ó", u: "ú", A: "Á", E: "É", I: "Í", O: "Ó", U: "Ú" };
  // alfabetos propios para los idiomas que los tienen en una sola fila de teclas
  const PROPIOS = {
    ru: { nombre: "абв", filas: [["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
      ["й", "ц", "у", "к", "е", "н", "г", "ш", "щ", "з", "х"],
      ["ф", "ы", "в", "а", "п", "р", "о", "л", "д", "ж", "э"],
      ["⇧", "я", "ч", "с", "м", "и", "т", "ь", "б", "ю", "⌫"]] },
    ar: { nombre: "أبج", filas: [["١", "٢", "٣", "٤", "٥", "٦", "٧", "٨", "٩", "٠"],
      ["ض", "ص", "ث", "ق", "ف", "غ", "ع", "ه", "خ", "ح", "ج"],
      ["ش", "س", "ي", "ب", "ل", "ا", "ت", "ن", "م", "ك", "ط"],
      ["ئ", "ء", "ؤ", "ر", "ى", "ة", "و", "ز", "ظ", "د", "⌫"]] },
  };
  const propio = PROPIOS[IDIOMA.codigo];
  let latino = !propio;
  const NOMBRES = { buscar: T("Buscar juego"), url: T("Dirección o búsqueda"), pagina: T("Texto para la página"),
    nota: T("Nota del juego"), horas: T("Horas para completarlo (ej. 25 o 25-60)"), video: T("Enlace del video"),
    deseo: T("Nombre del juego que quieres") };
  let el = null, capa = null, destino = "", texto = "", may = false, sim = false, acento = false, extra = "";
  let f = 1, c = 0, filas = [];

  // alAceptar: función que recibe el texto (campos de los ajustes); titulo: lo que se está escribiendo
  let alAceptar = null, tituloLibre = "";
  function abrir(dest, inicial = "", ex = "", cb = null, titulo = "") {
    if (capa) capa.cerrar();
    destino = dest; texto = inicial; extra = ex; may = sim = acento = false; f = 1; c = 0;
    alAceptar = cb; tituloLibre = titulo;
    el = crear("div");
    el.id = "teclado";
    document.body.appendChild(el);
    capa = {
      el,
      tecla(b) {
        const d = { arriba: [-1, 0], abajo: [1, 0], izq: [0, -1], der: [0, 1] }[b];
        if (d) { mover(...d); return true; }
        if (b === "a") pulsar(filas[f][c]);
        else if (b === "b") pulsar("⌫");
        else if (b === "x") pulsar(" ");
        else if (b === "y") pulsar("⇧");
        else if (b === "menu") pulsar("Aceptar");
        else if (b === "vista") cerrar();
        return true;
      },
      cerrar,
      escribir(k) { pulsar(k); },
    };
    abrirCapa(capa);
    pintar();
    if (destino === "buscar") { $("q").value = texto; filtrar(texto); }
  }
  function teclasActuales() {
    const letras = latino || !propio ? LETRAS : propio.filas;
    const base = (sim ? SIMBOLOS : letras).map(r => r.map(k => (may && k.length === 1 ? k.toUpperCase() : k)));
    const ultima = [sim ? "abc" : "?123", "espacio", "Borrar todo", "Aceptar"];
    if (propio && !sim) ultima.unshift(latino ? propio.nombre : "abc ");
    if (destino === "pagina") ultima.splice(3, 0, "Enviar");
    return [...base, ultima];
  }
  function pintar() {
    filas = teclasActuales();
    f = Math.min(f, filas.length - 1); c = Math.min(c, filas[f].length - 1);
    el.innerHTML = `<div class="campo"><span class="dest">${esc(NOMBRES[destino] || tituloLibre || "")}</span><span class="txt">${esc(texto)}</span></div>` +
      filas.map((r, fi) => `<div class="tfila">${r.map((k, ci) => {
        const ancha = k.length > 1 && k !== "⌫" && k !== "⇧";
        const cls = ["tecla", ancha ? "ancha" : "", k === "espacio" ? "espacio" : "", fi === f && ci === c ? "sel" : "",
          (k === "⇧" && may) || (k === "´" && acento) ? "on" : ""].join(" ");
        const etiqueta = ["Borrar todo", "Aceptar", "Enviar"].includes(k) ? T(k) : k;
        return `<button class="${cls}" data-f="${fi}" data-c="${ci}">${k === "espacio" ? "" : esc(etiqueta)}</button>`;
      }).join("")}</div>`).join("") +
      `<div class="ayuda-t">${T("A escribir · B borrar · X espacio · Y mayúsculas · ☰ aceptar · Vista cerrar · también puedes usar el teclado físico")}</div>`;
    el.querySelectorAll(".tecla").forEach(b => b.onclick = () => { f = +b.dataset.f; c = +b.dataset.c; pulsar(filas[f][c]); });
  }
  function mover(df, dc) {
    if (df) {
      const prop = c / Math.max(1, filas[f].length - 1);
      f = (f + df + filas.length) % filas.length;
      c = Math.round(prop * (filas[f].length - 1));
    } else c = (c + dc + filas[f].length) % filas[f].length;
    sonido("mover");
    pintar();
  }
  function pulsar(k) {
    if (k === "⌫") texto = texto.slice(0, -1);
    else if (k === "⇧") may = !may;
    else if (k === "´") acento = !acento;
    else if (k === "?123" || k === "abc") sim = !sim;
    else if (propio && (k === propio.nombre || k === "abc ")) latino = !latino;
    else if (k === "espacio" || k === " ") texto += " ";
    else if (k === "Borrar todo") texto = "";
    else if (k === "Aceptar") return aceptar(false);
    else if (k === "Enviar") return aceptar(true);
    else {
      let ch = k;
      if (acento && ACENTOS[ch]) { ch = ACENTOS[ch]; acento = false; }
      texto += ch;
      if (may && !sim) may = false;
    }
    if (destino === "buscar") { $("q").value = texto; filtrar(texto); }
    pintar();
  }
  function aceptar(enviar) {
    const t = texto, d = destino, ex = extra, cb = alAceptar;
    cerrar();
    if (cb) cb(t);
    else if (d === "nota" || d === "horas" || d === "video") py("guardarCampo", d === "nota" ? "nota" : d, ex, t);
    else if (d === "url") py("navIr", t);
    else if (d === "pagina") py("tecladoTexto", t, enviar);
    else if (d === "deseo") py("deseoBuscar", t);
  }
  function cerrar() {
    if (!capa) return;
    const k = capa;
    capa = null;
    el.remove();
    quitarCapa(k);
  }
  return { abrir, activo: () => !!capa };
})();

/* ====================================================================== notificaciones */
const colaToasts = [];
let toastActivo = false;
function toast(t) {
  if (modo === "navegador" && !capas.length) { py("notificar", t.t1 || "", [t.t2, t.t3].filter(Boolean).join(" · ")); return; }
  colaToasts.push(t);
  if (!toastActivo) siguienteToast();
}
function siguienteToast() {
  const t = colaToasts.shift();
  if (!t) { toastActivo = false; return; }
  toastActivo = true;
  const el = crear("div", "toast" + (t.subida ? " subida" : ""),
    `<div class="medalla">${t.subida ? t.nivel : icono(t.icono || "trofeo")}</div>
     <div><div class="t1">${esc(t.t1)}</div><div class="t2">${esc(t.t2)}</div>${t.t3 ? `<div class="t3">${esc(t.t3)}</div>` : ""}</div>`);
  $("toasts").appendChild(el);
  if (t.sonido) fanfarria(t.subida);
  setTimeout(() => { el.classList.add("sale"); setTimeout(() => el.remove(), 400); siguienteToast(); }, t.dur || 3800);
}
function fanfarria(grande) {
  if (!ajustes.sonidos) return;
  audioInit();
  const notas = grande ? [523, 659, 784, 1047, 1319] : [784, 988, 1319];
  notas.forEach((n, k) => tono1(n, grande ? 1.2 : .8, "triangle", .07, sfxBus, k * .09, .01));
}

/* ====================================================================== barra */
let barraTimer = null;
function mostrarBarra(fijar) {
  $("barra").classList.remove("oculta");
  clearTimeout(barraTimer);
  if (!fijar) barraTimer = setTimeout(ocultarBarra, 4000);
}
function ocultarBarra() {
  if (modo === "navegador" || capas.length || $("barra").matches(":hover") ||
      document.activeElement === $("q")) { barraTimer = setTimeout(ocultarBarra, 2500); return; }
  $("barra").classList.add("oculta");
}
$("sensor-barra").addEventListener("mouseenter", () => mostrarBarra());
addEventListener("mousemove", e => { if (e.clientY < 80) mostrarBarra(); });

function moverIndicador() {
  const on = $("seg").querySelector("button.on");
  const ind = $("seg").querySelector(".ind");
  ind.style.left = on.offsetLeft + "px";
  ind.style.width = on.offsetWidth + "px";
}
function cambiarModo(m) { if (m !== modo) py("modo", m); }
$("seg").querySelectorAll("button").forEach(b => b.onclick = () => cambiarModo(b.dataset.modo));

function aplicarModo(m) {
  modo = m;
  document.body.classList.toggle("modo-nav", m === "navegador");
  $("seg").querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.modo === m));
  moverIndicador();
  if (m === "navegador") { musica.parar(); mostrarBarra(true); }
  else { musica.aplicar(); mostrarBarra(); }
}

function reloj() {
  const d = new Date();
  $("reloj").innerHTML = `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}
    <small>${fmtFecha(d, { weekday: "short", day: "numeric", month: "short" })}</small>`;
}
setInterval(reloj, 10000);
reloj();
function red() { $("ic-red").classList.toggle("off", !navigator.onLine); $("ic-red").title = navigator.onLine ? T("Conectado") : T("Sin conexión"); }
addEventListener("online", red); addEventListener("offline", red); red();

$("b-mas").onclick = e => menuMas(e.currentTarget);
$("b-filtros").onclick = e => menuFiltros(e.currentTarget);
$("b-energia").onclick = e => menuEnergia(e.currentTarget);
$("b-ajustes").onclick = () => py("ajustes");
$("b-stats").onclick = () => py("pedir", "estadisticas", "");
$("b-nivel").onclick = () => py("pedir", "logros", (actual() || {}).id || "");
$("b-teclado").onclick = () => teclado.abrir(modo === "navegador" ? "url" : "buscar", modo === "navegador" ? "" : $("q").value);
$("ic-remoto").onclick = () => py("pedir", "remoto", "");
$("b-retos").onclick = () => py("pedir", "retos", "");
$("b-ruleta").onclick = () => ruleta();
$("b-atras").onclick = () => py("navAccion", "atras");
$("b-adelante").onclick = () => py("navAccion", "adelante");
$("b-recargar").onclick = () => py("navAccion", "recargar");
$("b-pestana").onclick = () => py("nuevaPestana");
$("b-jugar").onclick = lanzar;
$("b-fav").onclick = favorito;
$("b-capturas").onclick = () => actual() && py("pedir", "galeria", actual().id);
$("b-opciones").onclick = () => UI.menuJuego();
$("b-anadir").onclick = () => py("anadir");

// buscador de la estanteria
$("q").addEventListener("input", e => filtrar(e.target.value));
$("q").addEventListener("keydown", e => {
  if (e.key === "Enter") { e.target.blur(); }
  else if (e.key === "Escape") { e.target.value = ""; filtrar(""); e.target.blur(); }
  e.stopPropagation();
});
// barra de direcciones
$("url").addEventListener("focus", e => e.target.select());
$("url").addEventListener("keydown", e => {
  if (e.key === "Enter") { py("navIr", e.target.value); e.target.blur(); }
  else if (e.key === "Escape") { e.target.value = navEstado.url; e.target.blur(); }
  e.stopPropagation();
});

function pintarNav() {
  const n = navEstado;
  if (document.activeElement !== $("url")) $("url").value = n.url;
  $("url-caja").classList.toggle("cargando", n.cargando);
  $("b-atras").disabled = !n.atras;
  $("b-adelante").disabled = !n.adelante;
  $("pestanas").innerHTML = n.pestanas.map((p, i) =>
    `<div class="pes ${p.activa ? "on" : ""}" data-i="${i}"><span>${esc(p.titulo)}</span><button aria-label="${T("Cerrar pestaña")}">${icono("x")}</button></div>`).join("");
  $("pestanas").querySelectorAll(".pes").forEach(el => {
    el.onclick = () => py("pestana", +el.dataset.i);
    el.querySelector("button").onclick = e => { e.stopPropagation(); py("cerrarPestana", +el.dataset.i); };
  });
}

function favorito() { const j = actual(); if (j) { sonido("fav"); py("favorito", j.id); } }

/* ====================================================================== entrada unificada */
function entrada(b, deMando) {
  if (deMando) mostrarBarra();
  if (capas.length) { capas[capas.length - 1].tecla(b); return; }
  if (enCarga) { if (b === "b") py("cancelarEspera"); return; }
  if (modo === "navegador") {
    if (b === "vista") cambiarModo("estanteria");
    else if (b === "menu" || b === "guia") menuRapido();
    else if (b === "y" || b === "l3") teclado.abrir("pagina");
    else py("navMando", b);
    return;
  }
  switch (b) {
    case "izq": mover(0, -1); break;
    case "der": mover(0, 1); break;
    case "arriba": mover(-1, 0); break;
    case "abajo": mover(1, 0); break;
    case "lb": mover(-1, 0); break;
    case "rb": mover(1, 0); break;
    case "a": lanzar(); break;
    case "x": favorito(); break;
    case "y": if (actual()) py("pedir", "ficha", actual().id); break;
    case "menu": case "guia": menuRapido(); break;
    case "vista": cambiarModo("navegador"); break;
    case "l3": teclado.abrir("buscar", $("q").value); break;
    case "r3": UI.vitrina(); break;
    case "b": if (filtro) { $("q").value = ""; filtrar(""); } break;
  }
}

addEventListener("keydown", e => {
  if (e.target.tagName === "INPUT") return;
  if (teclado.activo() && e.key.length === 1 && !e.ctrlKey) { capas[capas.length - 1].escribir(e.key); e.preventDefault(); return; }
  if (teclado.activo() && e.key === "Backspace") { capas[capas.length - 1].escribir("⌫"); e.preventDefault(); return; }
  if (teclado.activo() && e.key === "Enter") { capas[capas.length - 1].escribir("Aceptar"); e.preventDefault(); return; }
  const mapa = { ArrowLeft: "izq", ArrowRight: "der", ArrowUp: "arriba", ArrowDown: "abajo", Enter: "a", " ": "a",
    Escape: "b", Backspace: "b", f: "x", F: "x", ContextMenu: "y", o: "y", PageUp: "lb", PageDown: "rb", Tab: "vista" };
  if (e.key === "Home" && !capas.length) { sel.i = 0; colocar(); }
  else if (e.key === "End" && !capas.length && filas[sel.f]) { sel.i = filas[sel.f].juegos.length - 1; colocar(); }
  else if ((e.key === "m" || e.key === "M") && !capas.length) py("alternarMusica");
  else if ((e.key === "r" || e.key === "R") && !capas.length && modo === "estanteria") ruleta();
  else if ((e.key === "c" || e.key === "C") && !capas.length && actual()) py("pedir", "galeria", actual().id);
  else if ((e.key === "v" || e.key === "V") && !capas.length && modo === "estanteria" && actual()) UI.vitrina();
  else if (e.key === "Delete" && !capas.length && actual()) UI.menuJuego();
  else if (mapa[e.key]) entrada(mapa[e.key], false);
  else return;
  e.preventDefault();
});

let ruedaT = 0;
addEventListener("wheel", e => {
  if (capas.length || modo !== "estanteria") return;
  const ahora = performance.now();
  if (ahora - ruedaT < 70) return;
  ruedaT = ahora;
  const d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY;
  if (e.shiftKey) mover(Math.sign(d), 0); else mover(0, Math.sign(d));
}, { passive: true });
addEventListener("mousemove", e => {
  const x = e.clientX / innerWidth - .5, y = e.clientY / innerHeight - .5;
  paralaje.style.transform = `rotateY(${x * 5}deg) rotateX(${-y * 3}deg)`;
});

// mando por la API del navegador, solo si Python no lee el mando directamente
const BOTONES_API = { 0: "a", 1: "b", 2: "x", 3: "y", 4: "lb", 5: "rb", 8: "vista", 9: "menu", 10: "l3", 11: "r3", 16: "guia",
  12: "arriba", 13: "abajo", 14: "izq", 15: "der" };
let previos = [], ultimoEje = 0;
function sondearMando() {
  if (!ajustes.mando_nativo && navigator.getGamepads) {
    for (const p of navigator.getGamepads()) {
      if (!p) continue;
      p.buttons.forEach((bt, i) => { if (bt.pressed && !previos[i] && BOTONES_API[i]) entrada(BOTONES_API[i], true); });
      previos = p.buttons.map(x => x.pressed);
      const ax = p.axes[0] || 0, ay = p.axes[1] || 0, ahora = performance.now();
      if (ahora - ultimoEje > 180) {
        const d = ax < -.6 ? "izq" : ax > .6 ? "der" : ay < -.6 ? "arriba" : ay > .6 ? "abajo" : null;
        if (d) { entrada(d, true); ultimoEje = ahora; }
      }
      break;
    }
  }
  requestAnimationFrame(sondearMando);
}
requestAnimationFrame(sondearMando);

/* ====================================================================== API para Python */
window.EX = {
  juegos: (lista, id) => ponerJuegos(lista, id),
  ajustes(a) {
    aplicarAjustesBase(a);
    remotoInfo = a.remoto || null;
    $("ic-remoto").style.display = remotoInfo ? "" : "none";
  },
  retos(v) {
    $("retos-txt").textContent = `${v.hechos}/${v.total}`;
    $("b-retos").classList.toggle("completos", v.total > 0 && v.hechos === v.total);
    $("b-retos").title = `${T("Retos de la semana")}: ${T("{a} de {b}", { a: v.hechos, b: v.total })}`;
  },
  ruleta: () => ruleta(),
  progreso(n) {
    $("nivel-txt").textContent = T("Nivel {n}", { n: n.nivel });
    $("anillo").style.strokeDashoffset = 69.1 * (1 - n.frac);
  },
  modo: aplicarModo,
  nav(n) { navEstado = n; pintarNav(); },
  mando: b => entrada(b, true),
  mandoConectado(nombre) {
    const ic = $("ic-mando");
    ic.classList.toggle("off", !nombre); ic.classList.toggle("on", !!nombre);
    ic.title = nombre ? T("Mando: {nombre}", { nombre }) : T("Sin mando");
  },
  congelar(url) { $("congelado").style.backgroundImage = `url("${url}")`; $("congelado").classList.add("on"); },
  vista(tipo, d) {
    if (tipo === "estadisticas") vistaEstadisticas(d);
    else if (tipo === "logros") vistaLogros(d);
    else if (tipo === "galeria") vistaGaleria(d);
    else if (tipo === "retos") vistaRetos(d);
    else if (tipo === "remoto") vistaRemoto(d);
  },
  cerrarVistas() { while (capas.length) capas[capas.length - 1].cerrar(); },
  logros(lista, subida) {
    // con muchos logros a la vez se muestran dos y un resumen, para no hacer esperar
    const extra = lista.length > 3 ? lista.splice(2) : [];
    for (const l of lista) toast({ t1: l.reto ? T("Reto cumplido") : l.juego ? `${T("Logro")} · ${l.juego}` : T("Logro desbloqueado"), t2: l.titulo,
      t3: `${l.desc} · +${l.xp} XP`, icono: ICONOS_LOGRO[l.icono] || "trofeo", sonido: true });
    if (extra.length) toast({ t1: T("Logros desbloqueados"), t2: T("y {n} más", { n: extra.length }),
      t3: `+${extra.reduce((n, l) => n + l.xp, 0)} XP · ${T("míralos en Logros")}`, icono: "trofeo", sonido: true });
    if (subida) toast({ subida: true, nivel: subida, t1: T("Subiste de nivel"), t2: T("Nivel {n}", { n: subida }), sonido: true, dur: 4500 });
  },
  aviso(t1, t2, ic) { toast({ t1, t2, icono: ic || "check", dur: 3000 }); },
  teclado: (dest, txt, ex) => teclado.abrir(dest, txt || "", ex || ""),
  buscar() { if (modo !== "estanteria") return; mostrarBarra(true); $("q").focus(); $("q").select(); },
  url() { $("url").focus(); },
  carga: window.carga,
  lanzarId(id) {
    EX.cerrarVistas();
    let pos = null;
    filas.forEach((fila, f) => fila.juegos.forEach((j, i) => { if (!pos && j.id === id) pos = { f, i }; }));
    if (!pos) { if (filtro) { $("q").value = ""; filtrar(""); return EX.lanzarId(id); } return; }
    sel = pos; colocar(); setTimeout(lanzar, 700);
  },
  modoJuego,
};

// el indicador del selector necesita las medidas finales de la fuente
addEventListener("load", moverIndicador);
setTimeout(moverIndicador, 300);
mostrarBarra();
