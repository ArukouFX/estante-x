"use strict";
/* Novedades de la 1.0 en la biblioteca: vistas en cuadrícula y en lista, búsqueda tolerante y filtros,
   ficha completa de cada juego, asistente de bienvenida e historial de notificaciones. */

/* ====================================================================== búsqueda y filtros */
const normalizar = s => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9\u0080-￿]+/g, " ").trim();
// cada palabra buscada tiene que aparecer en el nombre, o al menos sus letras en orden («gtav» encuentra «Grand Theft Auto V»)
function coincideTexto(nombre, q) {
  if (!q) return true;
  const n = normalizar(nombre);
  const palabras = normalizar(q).split(" ").filter(Boolean);
  if (palabras.every(p => n.includes(p))) return true;
  const iniciales = n.split(" ").map(w => w[0]).join("");
  const junto = palabras.join("");
  if (junto.length >= 2 && iniciales.includes(junto)) return true;
  let k = 0;
  for (const c of n.replace(/ /g, "")) if (c === junto[k]) k++;
  return junto.length >= 3 && k === junto.length;
}
const filtros = { origen: "", estado: "", categoria: "", favoritos: false, linux: false };
const hayFiltros = () => Object.values(filtros).some(Boolean);
function pasaFiltros(j) {
  if (!coincideTexto(j.nombre, filtro)) return false;
  if (filtros.origen && (j.origen || "Mis juegos") !== filtros.origen) return false;
  if (filtros.estado && (j.estado || "-") !== filtros.estado) return false;
  if (filtros.categoria && !(j.categorias || []).includes(filtros.categoria)) return false;
  if (filtros.favoritos && !j.favorito) return false;
  if (filtros.linux && !["nativo", "platinum", "gold"].includes(j.proton)) return false;
  return true;
}
function reconstruir() { const a = actual(); construir(a ? { id: a.id } : null); }
function menuFiltros(ancla) {
  const distintos = f => [...new Set(todos.map(f).filter(Boolean))].sort(comparar);
  const opcion = (clave, valor, t) => ({ t, check: filtros[clave] === valor, accion: () => { filtros[clave] = filtros[clave] === valor ? "" : valor; reconstruir(); } });
  menu([
    { t: T("Plataforma"), i: "caja", ex: filtros.origen ? T(filtros.origen) : "", sub: () =>
        distintos(j => j.origen || "Mis juegos").map(o => opcion("origen", o, T(o))) },
    { t: T("Estado"), i: "bandera", ex: filtros.estado ? (ESTADOS[filtros.estado] || T("Sin estado")) : "", sub: () =>
        [["-", T("Sin estado")], ...Object.entries(ESTADOS)].map(([k, t]) => opcion("estado", k, t)) },
    { t: T("Categoría"), i: "etiqueta", ex: filtros.categoria, oculto: !categoriasExistentes().length, sub: () =>
        categoriasExistentes().map(c => opcion("categoria", c, c)) },
    { t: T("Solo favoritos"), i: "estrella", check: filtros.favoritos, accion: () => { filtros.favoritos = !filtros.favoritos; reconstruir(); } },
    { t: T("Funcionan bien en Linux"), i: "check", check: filtros.linux, accion: () => { filtros.linux = !filtros.linux; reconstruir(); } },
    "-",
    { t: T("Buscar juego"), i: "lupa", accion: () => teclado.abrir("buscar", $("q").value) },
    { t: T("Quitar filtros"), i: "x", oculto: !hayFiltros() && !filtro, accion: quitarFiltros },
  ], ancla || $("b-filtros"), { titulo: T("Filtros") });
}
function quitarFiltros() {
  for (const k of Object.keys(filtros)) filtros[k] = typeof filtros[k] === "boolean" ? false : "";
  $("q").value = ""; filtro = "";
  reconstruir();
}
function pintarFiltros() {
  const chips = [];
  if (filtros.origen) chips.push(T(filtros.origen));
  if (filtros.estado) chips.push(ESTADOS[filtros.estado] || T("Sin estado"));
  if (filtros.categoria) chips.push(filtros.categoria);
  if (filtros.favoritos) chips.push(T("Favoritos"));
  if (filtros.linux) chips.push(T("Linux"));
  let el = $("filtros-activos");
  if (!el) { el = crear("div", "", ""); el.id = "filtros-activos"; document.body.appendChild(el); }
  el.innerHTML = chips.length ? chips.map(c => `<span class="chip">${esc(c)}</span>`).join("") +
    `<button class="chip quitar">${icono("x")}${T("Quitar filtros")}</button>` : "";
  const q = el.querySelector(".quitar");
  if (q) q.onclick = quitarFiltros;
  $("b-filtros") && $("b-filtros").classList.toggle("activo", hayFiltros());
}

/* ====================================================================== cuadrícula y lista */
const coleccion = (() => {
  let el = null;
  const modo = () => (ajustes.vista === "cuadricula" || ajustes.vista === "lista") ? ajustes.vista : "estanteria";
  function tarjeta(j, f, i) {
    const h = tono(j.nombre);
    const arte = j.portada ? `<img loading="lazy" decoding="async" src="${esc(j.portada)}" alt="">`
      : `<div class="col-gen" style="background:linear-gradient(160deg,hsl(${h} 45% 42%),hsl(${(h + 40) % 360} 55% 16%))">${esc(j.nombre)}</div>`;
    const tiempo = fmtTiempo(j.tiempo), ultima = fmtUltima(j.ultima);
    return `<div class="col-j" data-f="${f}" data-i="${i}">
      <div class="col-arte">${arte}${j.favorito ? `<b class="col-fav">★</b>` : ""}</div>
      <div class="col-txt"><div class="col-nom">${esc(j.nombre)}</div>
        <div class="col-meta"><span>${esc(T(j.origen || "Mis juegos"))}</span>${tiempo ? `<span>${tiempo}</span>` : ""}${ultima ? `<span>${esc(ultima)}</span>` : ""}</div></div>
      ${j.estado ? `<span class="chip estado ${j.estado}">${esc(ESTADOS[j.estado])}</span>` : ""}</div>`;
  }
  function construir2() {
    document.body.dataset.vista = modo();
    pintarFiltros();
    if (modo() === "estanteria") { if (el) el.innerHTML = ""; return; }
    if (!el) { el = crear("div", "", ""); el.id = "coleccion"; document.body.insertBefore(el, $("info")); }
    el.className = modo();
    el.innerHTML = (modo() === "lista" ? `<nav class="col-pestanas">${filas.map((fila, f) =>
        `<button data-f="${f}">${esc(fila.etiqueta)}</button>`).join("")}</nav>` : "") +
      `<div class="col-cuerpo">${filas.map((fila, f) => `<section class="col-fila" data-f="${f}">
        <h3>${esc(fila.etiqueta)}<small>${fmtNum(fila.juegos.length)}</small></h3>
        <div class="col-items">${fila.juegos.map((j, i) => tarjeta(j, f, i)).join("")}</div></section>`).join("")}</div>`;
    el.querySelectorAll(".col-j").forEach(c => {
      const pos = () => ({ f: +c.dataset.f, i: +c.dataset.i });
      c.onclick = () => { const p = pos(); if (p.f === sel.f && p.i === sel.i) lanzar(); else { sel = p; colocar(); sonido("elegir"); } };
      c.ondblclick = () => lanzar();
      c.oncontextmenu = e => { e.preventDefault(); sel = pos(); colocar(); UI.menuJuego(e); };
    });
    el.querySelectorAll(".col-pestanas button").forEach(b => b.onclick = () => { sel = { f: +b.dataset.f, i: 0 }; colocar(); sonido("estante"); });
  }
  function actualizar() {
    if (!el || modo() === "estanteria") return;
    el.querySelectorAll(".col-j.sel, .col-fila.on, .col-pestanas .on").forEach(x => x.classList.remove("sel", "on"));
    const fila = el.querySelector(`.col-fila[data-f="${sel.f}"]`);
    if (!fila) return;
    fila.classList.add("on");
    const tab = el.querySelector(`.col-pestanas button[data-f="${sel.f}"]`);
    if (tab) { tab.classList.add("on"); tab.scrollIntoView({ block: "nearest", inline: "center" }); }
    const c = fila.querySelector(`.col-j[data-i="${sel.i}"]`);
    if (!c) return;
    c.classList.add("sel");
    const suave = !ajustes.menos_movimiento && !document.body.classList.contains("ligero");
    c.scrollIntoView({ block: modo() === "lista" ? "nearest" : "center", inline: "center", behavior: suave ? "smooth" : "auto" });
  }
  return { modo, construir2, actualizar };
})();

{
  // se envuelven las funciones de la estantería 3D: los datos (filas y selección) son los mismos en las tres vistas
  const construir0 = construir, colocar0 = colocar, mover0 = mover, aplicar0 = aplicarAjustesBase;
  construir = function (mantener) { construir0(mantener); coleccion.construir2(); coleccion.actualizar(); };
  colocar = function (opc) { colocar0(opc); coleccion.actualizar(); };
  // en la lista, arriba y abajo recorren los juegos y los lados cambian de estante
  mover = function (df, di) { return coleccion.modo() === "lista" ? mover0(di, df) : mover0(df, di); };
  aplicarAjustesBase = function (a) {
    const antes = coleccion.modo();
    aplicar0(a);
    if (coleccion.modo() !== antes && todos.length) reconstruir();
  };
}

/* ====================================================================== ficha completa */
function vistaFicha(d) {
  const nombresEst = { "": T("Sin estado"), ...ESTADOS };
  const dato = (t, v) => v ? `<div class="fi-dato"><span>${esc(t)}</span><b>${v}</b></div>` : "";
  const fecha = iso => iso ? esc(fmtFecha(iso)) : "";
  const obtenidos = d.logros.filter(l => l.obtenido).length;
  const botones = [
    ["jugar", d.jugando ? T("Volver al juego") : T("Jugar"), "play", "a"],
    ["fav", d.favorito ? T("Quitar de favoritos") : T("Favorito"), "estrella", "x"],
    ["opciones", T("Opciones"), "ajustes", "y"],
    ["editar", T("Editar"), "editar", ""],
    ["capturas", T("Capturas"), "imagen", ""],
    ["logros", T("Logros"), "trofeo", ""],
  ];
  const html = `<div class="fi-fondo" style="${d.fondo ? `background-image:url('${esc(d.fondo)}')` : ""}"></div>
    <div class="fi">
      <div class="fi-portada">${d.portada ? `<img src="${esc(d.portada)}" alt="">` : `<div class="col-gen">${esc(d.nombre)}</div>`}</div>
      <div class="fi-cuerpo">
        <div class="fi-chips">
          <span class="chip">${esc(T(d.origen || "Mis juegos"))}</span>
          ${d.estado ? `<span class="chip estado ${d.estado}">${esc(nombresEst[d.estado])}</span>` : ""}
          ${d.genero ? `<span class="chip">${esc(d.genero)}</span>` : ""}
          ${d.proton ? `<span class="chip">${esc(NIVEL_PROTON[d.proton] || d.proton)}</span>` : ""}
          ${d.categorias.map(c => `<span class="chip">${esc(c)}</span>`).join("")}
        </div>
        <div class="fi-botones">${botones.map(([id, t, ic, b]) => `<button class="btn ${id === "jugar" ? "primario" : ""}" data-b="${id}">
          ${icono(ic)}<span>${esc(t)}</span>${b ? `<span class="xb ${b}">${b.toUpperCase()}</span>` : ""}</button>`).join("")}</div>
        ${d.descripcion ? `<p class="fi-desc">${esc(d.descripcion)}</p>` : ""}
        ${d.notas ? `<div class="fi-nota">${icono("nota")}<span>${esc(d.notas)}</span></div>` : ""}
        <div class="fi-datos">
          ${dato(T("Tiempo de juego"), fmtTiempo(d.tiempo) || T("Sin jugar"))}
          ${dato(T("Últimos 30 días"), fmtTiempo(d.recientes))}
          ${dato(T("Sesiones"), d.sesiones ? fmtNum(d.sesiones) : "")}
          ${dato(T("Sesión más larga"), d.larga ? fmtTiempo(d.larga.d) : "")}
          ${dato(T("Primera partida"), fecha(d.primera))}
          ${dato(T("Última partida"), d.ultima ? esc(fmtUltima(d.ultima)) : "")}
          ${dato(T("Tiempo para completarlo"), d.horas_estimadas ? esc(d.horas_estimadas) + " h" : "")}
          ${dato(T("Copias de partidas"), d.copias ? fmtNum(d.copias) : "")}
        </div>
        <h3>${T("Logros")} <small>${fmtNum(obtenidos)} / ${fmtNum(d.logros.length)}</small></h3>
        <div class="fi-logros">${d.logros.map(l => `<div class="fi-logro ${l.obtenido ? "on" : ""}" title="${esc(l.texto)}">
          ${icono(l.icono)}<div><b>${esc(l.titulo)}</b><span>${esc(l.texto)}</span></div></div>`).join("")}</div>
        ${d.capturas.length ? `<h3>${T("Capturas")} <small>${fmtNum(d.n_capturas)}</small></h3>
          <div class="fi-capturas">${d.capturas.map(c => `<div class="fi-cap ${c.video ? "video" : ""}"><img loading="lazy" src="${esc(c.url)}" alt=""></div>`).join("")}</div>` : ""}
      </div>
    </div>`;
  const acciones = {
    jugar() { capa.cerrar(); EX.lanzarId ? EX.lanzarId(d.id) : lanzar(); },
    fav() { sonido("fav"); py("favorito", d.id); d.favorito = !d.favorito;
      const b = capa.cuerpo.querySelector('[data-b="fav"] span'); if (b) b.textContent = d.favorito ? T("Quitar de favoritos") : T("Favorito"); },
    opciones() { UI.menuJuego(); },
    editar() { py("editar", d.id, 0); },
    capturas() { py("pedir", "galeria", d.id); },
    logros() { py("pedir", "logros", d.id); },
  };
  const ids = botones.map(b => b[0]);
  let foco = 0;
  const marcar = () => capa.cuerpo.querySelectorAll(".fi-botones .btn").forEach((b, k) => b.classList.toggle("foco", k === foco));
  const capa = vista(d.nombre, "", html, {
    tecla(b) {
      if (b === "izq" || b === "der") { foco = (foco + (b === "der" ? 1 : -1) + ids.length) % ids.length; marcar(); sonido("mover"); return true; }
      if (b === "a") { acciones[ids[foco]](); return true; }
      if (b === "x") { acciones.fav(); return true; }
      if (b === "y") { acciones.opciones(); return true; }
      return false;
    },
  });
  capa.el.classList.add("vista-ficha");
  capa.cuerpo.querySelectorAll(".fi-botones .btn").forEach(b => b.onclick = () => acciones[b.dataset.b]());
  capa.cuerpo.querySelectorAll(".fi-cap").forEach(c => c.onclick = () => acciones.capturas());
  marcar();
}

/* ====================================================================== asistente de bienvenida */
function vistaAsistente(d) {
  let paso = 0;
  try { paso = +sessionStorage.getItem("ex-asistente") || 0; } catch (e) { /* sin almacenamiento */ }
  const pasos = ["idioma", "tema", "texto", "mando", "juegos", "fin"];
  const valores = { idioma: d.idioma, tema: d.tema, tamano_texto: d.textos };
  const cambiar = (clave, v) => { valores[clave] = v; py("ajusteCambiar", "", clave, JSON.stringify(v)); };
  let foco = 0;
  const opcionesPaso = () => {
    switch (pasos[paso]) {
      case "idioma": return d.idiomas.map(([k, t]) => ({ id: k, t, on: valores.idioma === k }));
      case "tema": return d.temas.map(([k, t, cols]) => ({ id: k, t, on: valores.tema === k, cols }));
      case "texto": return [["pequeno", T("Pequeño")], ["normal", T("Normal")], ["grande", T("Grande")], ["muy_grande", T("Muy grande")]]
        .map(([k, t]) => ({ id: k, t, on: valores.tamano_texto === k }));
      case "juegos": return [["steam", "Steam"], ["lutris", "Lutris"], ["heroic", "Heroic"], ["roms", T("Carpeta de ROMs…")], ["anadir", T("Añadir juego…")]]
        .map(([k, t]) => ({ id: k, t }));
      default: return [];
    }
  };
  const textos = {
    idioma: [T("Te damos la bienvenida a Estante X"), T("Elige el idioma de la aplicación. Puedes cambiarlo más tarde en Ajustes.")],
    tema: [T("Elige un tema"), T("Cambia la estantería, los colores y los sonidos. En Ajustes puedes crear tus propios temas.")],
    texto: [T("Tamaño del texto"), T("Elige un tamaño cómodo para leer desde donde juegas.")],
    mando: [T("Usa el mando en todas partes"), T("En el navegador, el stick izquierdo mueve un puntero y A hace clic. El stick derecho desplaza la página y con LT pulsado el puntero va más despacio para apuntar con precisión. Las ventanas y los ajustes también se manejan con el mando.")],
    juegos: [T("Añade tus juegos"), d.juegos ? T("Ya tienes {n} juegos. Puedes importar más ahora o más tarde desde el botón + de la barra.", { n: fmtNum(d.juegos) })
      : T("Importa tu biblioteca o añade un juego a mano. También puedes hacerlo más tarde desde el botón + de la barra.")],
    fin: [T("Todo listo"), T("Pulsa Y sobre un juego para ver su ficha completa y Menú para abrir el menú rápido. Para repetir este asistente, ve a Ajustes, Sistema.")],
  };
  const capa = vista(T("Primeros pasos"), "", `<div class="as"><div class="as-progreso"></div><h2 class="as-tit"></h2><p class="as-txt"></p>
      <div class="as-ops"></div><div class="as-extra"></div><div class="as-nav">
      <button class="btn" data-n="-1">${T("Atrás")} <span class="xb b">B</span></button><div class="sp"></div>
      <button class="btn" data-n="saltar">${T("Saltar")}</button>
      <button class="btn primario" data-n="1"><span class="sig"></span> <span class="xb">☰</span></button></div></div>`, {
    tecla(b) {
      const ops = opcionesPaso();
      if ((b === "izq" || b === "arriba") && ops.length) { foco = (foco - 1 + ops.length) % ops.length; pintar(); sonido("mover"); }
      else if ((b === "der" || b === "abajo") && ops.length) { foco = (foco + 1) % ops.length; pintar(); sonido("mover"); }
      else if (b === "a") { if (ops.length) elegir(ops[foco]); else ir(1); }
      else if (b === "menu" || b === "rb") ir(1);
      else if (b === "b" || b === "lb") { if (paso > 0) ir(-1); }
      return true;
    },
    alCerrar() { try { sessionStorage.removeItem("ex-asistente"); } catch (e) { /* nada */ } py("asistenteListo"); },
  });
  capa.el.classList.add("vista-asistente");
  const q = s => capa.cuerpo.querySelector(s);
  function elegir(op) {
    const p = pasos[paso];
    sonido("elegir");
    if (p === "idioma") {
      if (op.id === valores.idioma) return ir(1);
      try { sessionStorage.setItem("ex-asistente", "1"); } catch (e) { /* nada */ }
      cambiar("idioma", op.id);   // la página se recarga en el idioma nuevo y el asistente sigue en el paso siguiente
    } else if (p === "tema") cambiar("tema", op.id);
    else if (p === "texto") cambiar("tamano_texto", op.id);
    else if (p === "juegos") py(op.id === "anadir" ? "anadir" : "importar", ...(op.id === "anadir" ? [] : [op.id]));
    pintar();
  }
  function ir(n) {
    if (paso + n >= pasos.length) { capa.cerrar(); return; }
    paso = Math.max(0, paso + n);
    try { sessionStorage.setItem("ex-asistente", String(paso)); } catch (e) { /* nada */ }
    const ops = opcionesPaso();
    foco = Math.max(0, ops.findIndex(o => o.on));
    sonido("estante");
    pintar();
  }
  function pintar() {
    const p = pasos[paso], ops = opcionesPaso();
    q(".as-progreso").innerHTML = pasos.map((_, k) => `<i class="${k < paso ? "hecho" : k === paso ? "on" : ""}"></i>`).join("");
    q(".as-tit").textContent = textos[p][0];
    q(".as-txt").textContent = textos[p][1];
    const ops$ = q(".as-ops");
    ops$.className = "as-ops " + p;
    ops$.innerHTML = ops.map((o, k) => `<button class="as-op ${o.on ? "on" : ""} ${k === foco ? "foco" : ""}" data-k="${k}">
      ${o.cols ? `<span class="as-muestra">${o.cols.map(c => `<i style="background:${esc(c || "#000")}"></i>`).join("")}</span>` : ""}
      <span>${esc(o.t)}</span></button>`).join("");
    ops$.querySelectorAll(".as-op").forEach(b => b.onclick = () => { foco = +b.dataset.k; elegir(ops[foco]); });
    const f = ops$.querySelector(".foco");
    if (f) f.scrollIntoView({ block: "nearest" });
    q(".as-extra").innerHTML = p === "mando" ? `<div class="as-mando ${d.mando ? "on" : ""}">${icono("mando")}<span>${d.mando ? esc(d.mando) : T("No hay ningún mando conectado")}</span></div>
      <div class="as-esquema"><span><b class="xb">LS</b>${T("Mover el puntero")}</span><span><b class="xb a">A</b>${T("Clic")}</span>
      <span><b class="xb">RS</b>${T("Desplazar")}</span><span><b class="xb">LT</b>${T("Precisión")}</span>
      <span><b class="xb b">B</b>${T("Atrás")}</span><span><b class="xb">⧉</b>${T("Biblioteca o navegador")}</span></div>` : "";
    q('[data-n="-1"]').style.visibility = paso ? "" : "hidden";
    q('[data-n="saltar"]').style.display = p === "fin" ? "none" : "";
    q(".sig").textContent = p === "fin" ? T("Empezar") : T("Siguiente");
  }
  capa.cuerpo.querySelectorAll(".as-nav [data-n]").forEach(b => b.onclick = () =>
    b.dataset.n === "saltar" ? capa.cerrar() : ir(+b.dataset.n));
  foco = Math.max(0, opcionesPaso().findIndex(o => o.on));
  pintar();
}

/* ====================================================================== historial de notificaciones */
const historial = (() => {
  let lista = [];
  try { lista = JSON.parse(localStorage.getItem("ex-notificaciones") || "[]"); } catch (e) { lista = []; }
  const guardar = () => { try { localStorage.setItem("ex-notificaciones", JSON.stringify(lista.slice(0, 60))); } catch (e) { /* nada */ } };
  return {
    poner(t) {
      if (!t || !t.t1) return;
      lista.unshift({ t1: t.t1, t2: t.t2 || "", icono: t.subida ? "corona" : t.icono || "trofeo", f: Date.now() });
      lista = lista.slice(0, 60);
      guardar();
    },
    ver() {
      const html = lista.length ? `<div class="notis">${lista.map(n => `<div class="noti">${icono(n.icono)}
          <div><b>${esc(n.t1)}</b><span>${esc(n.t2)}</span></div><small>${esc(fmtUltima(new Date(n.f).toISOString()) || "")}</small></div>`).join("")}</div>`
        : `<div class="vacia">${T("No hay notificaciones.")}</div>`;
      const capa = vista(T("Notificaciones"), "", html + (lista.length ? `<div class="notis-pie"><button class="btn">${T("Borrar todo")} <span class="xb x">X</span></button></div>` : ""), {
        tecla(b) { if (b === "x" && lista.length) { lista = []; guardar(); capa.cerrar(); return true; } return false; },
      });
      const b = capa.cuerpo.querySelector(".notis-pie .btn");
      if (b) b.onclick = () => { lista = []; guardar(); capa.cerrar(); };
    },
  };
})();
{
  const toast0 = toast;
  toast = function (t) { historial.poner(t); toast0(t); };
}

/* ====================================================================== sonidos del tema arcade */
{
  const sonido0 = sonido;
  sonido = function (tipo) {
    if (ajustes.tema !== "arcade" || !ajustes.sonidos) return sonido0(tipo);
    audioInit();
    if (ctx.state === "suspended") ctx.resume();
    // chiptune: ondas cuadradas cortas como las de las recreativas de 8 bits
    if (tipo === "mover") tono1(1568, .04, "square", .035);
    else if (tipo === "estante") { tono1(523, .05, "square", .04); tono1(784, .06, "square", .04, sfxBus, .05); }
    else if (tipo === "elegir") { tono1(988, .05, "square", .04); tono1(1319, .08, "square", .04, sfxBus, .05); }
    else if (tipo === "fav") [1319, 1568, 2093].forEach((f, k) => tono1(f, .07, "square", .035, sfxBus, k * .06));
    else if (tipo === "jugar") [262, 330, 392, 523, 659, 784, 1047].forEach((f, k) => tono1(f, .12, "square", .04, sfxBus, k * .06));
    else sonido0(tipo);
  };
}

{
  const vistaAnterior = EX.vista;
  Object.assign(EX, {
    vista(tipo, d) {
      if (tipo === "ficha") return vistaFicha(d);
      if (tipo === "asistente") return vistaAsistente(d);
      return vistaAnterior(tipo, d);
    },
  });
}
