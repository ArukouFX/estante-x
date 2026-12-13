"use strict";
/* Vistas de la 0.9: resumen del año, partidas guardadas y lista de deseos. */

const tamano = b => b >= 1e9 ? unidad(+(b / 1e9).toFixed(1), "gigabyte") : b >= 1e6 ? unidad(+(b / 1e6).toFixed(1), "megabyte")
  : unidad(Math.max(1, Math.round(b / 1e3)), "kilobyte");
const horasTxt = s => s >= 3600 ? unidad(+(s / 3600).toFixed(1), "hour") : unidad(Math.round(s / 60), "minute");

/* lista navegable con el mando: arriba/abajo marcan una fila */
function filasNavegables(capa, selector, alMarcar) {
  let i = 0;
  const filasEl = () => [...capa.cuerpo.querySelectorAll(selector)];
  function marcar(n) {
    const fs = filasEl();
    if (!fs.length) return;
    i = Math.max(0, Math.min(fs.length - 1, n));
    fs.forEach((f, k) => f.classList.toggle("sel", k === i));
    fs[i].scrollIntoView({ block: "nearest", behavior: "smooth" });
    if (alMarcar) alMarcar(i);
  }
  return { marcar, actual: () => filasEl()[i], indice: () => i, filas: filasEl };
}

/* botón que pide una segunda pulsación */
function armar(boton, texto, accion) {
  if (boton.classList.contains("armado")) { accion(); return; }
  const original = boton.innerHTML;
  boton.classList.add("armado"); boton.textContent = texto;
  setTimeout(() => { if (boton.isConnected) { boton.classList.remove("armado"); boton.innerHTML = original; } }, 3500);
}

/* ====================================================================== resumen del año */
function vistaResumen(d) {
  const anios = d.anios.length ? d.anios : [d.anio];
  const selector = anios.length > 1 ? `<div class="anios">${anios.map(a =>
    `<button class="btn ${a === d.anio ? "primario" : ""}" data-anio="${a}">${a}</button>`).join("")}</div>` : "";
  if (!d.sesiones) {
    const capa = vista(T("Resumen de {anio}", { anio: d.anio }), esc(d.perfil), selector +
      `<div class="vacia"><b>${T("Todavía no hay partidas registradas este año")}</b>${T("Juega desde Estante X y aquí verás tus horas, tus juegos favoritos y tus récords.")}</div>`);
    enlazarAnios(capa, d);
    return;
  }
  const cambio = (v, txt) => v == null ? "" : `<small class="cambio ${v >= 0 ? "sube" : "baja"}">${v >= 0 ? "+" : ""}${v} % ${txt}</small>`;
  const topMax = Math.max(1, ...d.top.map(t => t.segundos));
  const top = d.top.map((t, k) => `<div class="top-fila"><b class="pos">${k + 1}</b><div class="mini" style="${t.portada ? `background-image:url('${t.portada}')` : ""}"></div>
    <div class="nom">${esc(t.nombre)}</div><div class="pista"><div style="width:${t.segundos / topMax * 100}%"></div></div>
    <div class="hrs">${horasTxt(t.segundos)}</div></div>`).join("");
  const barras = (vals, etiqueta) => {
    const max = Math.max(1, ...vals);
    return `<div class="barras">${vals.map((v, k) => `<div class="barra-dia ${v ? "" : "cero"}" title="${horasTxt(v)}">
      <div style="height:${Math.max(2, v / max * 100)}%"></div><span>${etiqueta(k)}</span></div>`).join("")}</div>`;
  };
  const mes = k => fmtFecha(new Date(d.anio, k, 1), { month: "short" });
  const diaSem = k => fmtFecha(new Date(2024, 0, 1 + k), { weekday: "short" });     // 1/1/2024 fue lunes
  const datos = [];
  if (d.franja) datos.push([icono("reloj"), T("Tu franja favorita"), T("de {a} a {b} h", { a: d.franja[0], b: d.franja[1] })]);
  if (d.larga) datos.push([icono("llama"), T("Sesión más larga"), `${horasTxt(d.larga.segundos)} · ${esc(d.larga.nombre)} · ${fmtFecha(d.larga.fecha + "T12:00")}`]);
  if (d.racha > 1) datos.push([icono("calendario"), T("Mejor racha"), unidad(d.racha, "day")]);
  if (d.dia_top) datos.push([icono("estrella"), T("Tu día más jugado"), `${fmtFecha(d.dia_top.fecha + "T12:00")} · ${horasTxt(d.dia_top.segundos)}`]);
  if (d.mes_top != null) datos.push([icono("grafico"), T("Tu mes más jugado"), fmtFecha(new Date(d.anio, d.mes_top, 1), { month: "long" })]);
  datos.push([icono("trofeo"), T("Logros"), `${fmtNum(d.logros)} · +${fmtNum(d.xp)} XP`]);
  if (d.capturas) datos.push([icono("camara"), T("Capturas y clips"), fmtNum(d.capturas)]);
  if (d.completados.length) datos.push([icono("corona"), T("Completados"), d.completados.map(esc).join(", ")]);
  const capa = vista(T("Resumen de {anio}", { anio: d.anio }), esc(d.perfil), `${selector}
    <div class="tarjetas">
      <div class="tarjeta"><div class="k">${T("Tiempo jugado")}</div><div class="v">${horas(d.segundos)}</div>${cambio(d.anterior.cambio_horas, T("que el año anterior"))}</div>
      <div class="tarjeta"><div class="k">${T("Días con partidas")}</div><div class="v">${fmtNum(d.dias)}</div></div>
      <div class="tarjeta"><div class="k">${T("Juegos distintos")}</div><div class="v">${fmtNum(d.juegos)}<small> · ${T("{n} nuevos", { n: d.estrenados })}</small></div>${cambio(d.anterior.cambio_juegos, T("que el año anterior"))}</div>
      <div class="tarjeta"><div class="k">${T("Sesiones")}</div><div class="v">${fmtNum(d.sesiones)}</div></div>
    </div>
    <div class="h3">${T("Lo más jugado")}</div>${top}
    <div class="h3">${T("Mes a mes")}</div>${barras(d.meses, mes)}
    <div class="h3">${T("Por día de la semana")}</div>${barras(d.semana, diaSem)}
    <div class="h3">${T("Récords y datos")}</div>
    <div class="datos-resumen">${datos.map(([ic, k, v]) => `<div class="dato"><div class="medalla">${ic}</div><div><div class="k">${k}</div><div class="v">${v}</div></div></div>`).join("")}</div>`,
  { tecla(b) {
    const k = anios.indexOf(d.anio);
    if (b === "izq" && k < anios.length - 1) { py("pedir", "resumen", String(anios[k + 1])); return true; }
    if (b === "der" && k > 0) { py("pedir", "resumen", String(anios[k - 1])); return true; }
    return false;
  } });
  enlazarAnios(capa, d);
}
function enlazarAnios(capa, d) {
  capa.cuerpo.querySelectorAll("[data-anio]").forEach(b => b.onclick = () => py("pedir", "resumen", b.dataset.anio));
}

/* ====================================================================== partidas guardadas */
const MOTIVOS = { "antes de jugar": T("antes de jugar"), "después de jugar": T("después de jugar"),
  manual: T("a mano"), "antes de restaurar": T("antes de restaurar") };
function vistaGuardados(d) {
  let sub;
  if (d.archivos) sub = T("Archivos de guardado encontrados: {n} ({tam})", { n: fmtNum(d.archivos), tam: tamano(d.bytes) });
  else if (!d.yaml && !d.manual) sub = T("Falta PyYAML para leer la lista de juegos conocidos (ver Ajustes > Guardados)");
  else if (!d.conocido && !d.manual) sub = T("Este juego no está en la lista de juegos conocidos: indica su carpeta en Editar");
  else sub = T("No se encontraron partidas guardadas de este juego");
  if (!d.activo) sub += " · " + T("las copias automáticas están desactivadas");
  const filas = d.copias.map((c, k) => `<div class="nuevo-f copia" data-k="${k}">
      <div class="medalla">${icono("respaldo")}</div>
      <div class="nt"><b>${fmtFecha(c.fecha, { day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit" })}</b>
      <small>${esc(MOTIVOS[c.motivo] || c.motivo)} · ${T("{n} archivos", { n: c.archivos })} · ${tamano(c.bytes)}</small></div>
      <button class="btn" data-a="restaurar">${T("Restaurar")}</button></div>`).join("");
  const capa = vista(`${T("Partidas guardadas")} · ${d.nombre}`, sub, `
    <div class="nuevos-top">
      <button class="btn primario" data-a="ahora">${T("Copiar ahora")} <span class="xb x">X</span></button>
      <button class="btn" data-a="editar">${T("Indicar carpeta")}</button>
      <button class="btn" data-a="carpeta">${T("Abrir carpeta de copias")} <span class="xb y">Y</span></button></div>
    ${d.copias.length ? `<div class="nuevos-lista">${filas}</div>` : `<div class="vacia"><b>${T("Todavía no hay copias")}</b>${T("Se hace una copia antes y después de cada partida, solo si algo cambió. Restaurar una copia guarda antes el estado actual, por si acaso.")}</div>`}`,
  { tecla(b) {
    if (b === "x") { accion("ahora"); return true; }
    if (b === "y") { accion("carpeta"); return true; }
    if (!d.copias.length) return false;
    if (b === "abajo") { nav.marcar(nav.indice() + 1); sonido("mover"); return true; }
    if (b === "arriba") { nav.marcar(nav.indice() - 1); sonido("mover"); return true; }
    if (b === "a") { restaurar(nav.actual()); return true; }
    return false;
  } });
  const nav = filasNavegables(capa, ".copia");
  function accion(a, ruta = "") { py("guardadosAccion", a, d.gid, ruta); }
  function restaurar(fila) {
    const c = d.copias[+fila.dataset.k];
    armar(fila.querySelector("button"), T("Pulsa otra vez para restaurar"), () => accion("restaurar", c.ruta));
  }
  capa.cuerpo.querySelectorAll(".nuevos-top [data-a]").forEach(b => b.onclick = () => accion(b.dataset.a));
  capa.cuerpo.querySelectorAll(".copia").forEach(f => f.querySelector("button").onclick = () => restaurar(f));
  nav.marcar(0);
}

/* ====================================================================== lista de deseos */
let capaDeseos = null;
function tarjetaDeseo(it) {
  const precio = it.gratis ? T("Gratis") : it.precio_txt || T("Sin precio todavía");
  const desc = it.descuento > 0 ? `<span class="desc">-${it.descuento} %</span>` : "";
  const minimo = it.minimo != null && it.precio != null && it.minimo < it.precio - 0.005
    ? `<small>${T("Mínimo visto: {precio}", { precio: it.moneda && it.moneda !== "USD" ? `${fmtNum(it.minimo)} ${esc(it.moneda)}` : `US$ ${it.minimo.toFixed(2)}` })}</small>` : "";
  return `<div class="deseo" data-id="${esc(it.id)}">
    <div class="dimg" style='${it.imagen ? `background-image:url("${esc(it.imagen)}")` : ""}'></div>
    <div class="dt"><b>${esc(it.nombre)}</b><div class="precio">${desc}<span>${esc(precio)}</span></div>${minimo}
      <small>${it.steam ? "Steam" : "CheapShark"}</small></div>
    <div class="dacc"><button class="btn primario" data-a="tienda">${T("Ver en la tienda")}</button>
      <button class="btn" data-a="tengo">${T("Ya lo tengo")}</button><button class="btn" data-a="quitar">${T("Quitar")}</button></div></div>`;
}
function vistaDeseos(d) {
  let lista = d.lista;
  const html = () => lista.length ? `<div class="deseos">${lista.map(tarjetaDeseo).join("")}</div>`
    : `<div class="vacia"><b>${T("La lista de deseos está vacía")}</b>${T("Añade juegos que quieras comprar: Estante X revisa sus precios cada 6 horas y te avisa cuando bajan.")}</div>`;
  const capa = vista(T("Lista de deseos"), T("Precios de Steam en tu región ({region}); el resto, de CheapShark en dólares", { region: esc(d.region) }),
    `<div class="nuevos-top"><button class="btn primario" id="ds-anadir">${icono("mas", 'style="width:14px;height:14px;vertical-align:-2px"')} ${T("Añadir juego…")}</button></div><div id="ds-lista">${html()}</div>`,
  { tecla(b) {
    if (b === "menu") { anadir(); return true; }
    const fs = nav.filas();
    if (!fs.length) return false;
    if (b === "abajo" || b === "der") { nav.marcar(nav.indice() + 1); sonido("mover"); return true; }
    if (b === "arriba" || b === "izq") { nav.marcar(nav.indice() - 1); sonido("mover"); return true; }
    const f = nav.actual();
    if (b === "a") { accion(f, "tienda"); return true; }
    if (b === "x") { accion(f, "tengo"); return true; }
    if (b === "y") { accion(f, "quitar"); return true; }
    return false;
  }, alCerrar() { capaDeseos = null; } });
  const nav = filasNavegables(capa, ".deseo");
  function anadir() { teclado.abrir("deseo", ""); }
  function accion(f, a) {
    const b = f.querySelector(`[data-a="${a}"]`);
    if (a === "quitar") armar(b, T("Pulsa otra vez para quitarlo"), () => py("deseoAccion", a, f.dataset.id));
    else py("deseoAccion", a, f.dataset.id);
  }
  function enlazar() {
    capa.cuerpo.querySelectorAll(".deseo").forEach(f => f.querySelectorAll("[data-a]").forEach(b => b.onclick = () => accion(f, b.dataset.a)));
    nav.marcar(Math.min(nav.indice(), nav.filas().length - 1));
  }
  capa.cuerpo.querySelector("#ds-anadir").onclick = anadir;
  capaDeseos = { capa, poner(l) { lista = l; capa.cuerpo.querySelector("#ds-lista").innerHTML = html(); enlazar(); } };
  enlazar();
}
function vistaDeseosBuscar(d) {
  const filas = d.resultados.map((r, k) => `<div class="nuevo-f resultado" data-k="${k}">
      <div class="np ancho" style='${r.imagen ? `background-image:url("${esc(r.imagen)}")` : ""}'></div>
      <div class="nt"><b>${esc(r.nombre)}</b><small>${r.steam ? "Steam" : "CheapShark"}${r.precio_txt ? " · " + esc(r.precio_txt) : ""}</small></div>
      <button class="btn primario">${T("Agregar")}</button></div>`).join("");
  const capa = vista(T("Resultados para «{texto}»", { texto: d.texto }), T("Elige el juego que quieres añadir a la lista"),
    d.resultados.length ? `<div class="nuevos-lista">${filas}</div>`
      : `<div class="vacia"><b>${T("Sin resultados")}</b>${T("Prueba con otro nombre o con menos palabras.")}</div>`,
  { tecla(b) {
    if (!d.resultados.length) return false;
    if (b === "abajo") { nav.marcar(nav.indice() + 1); sonido("mover"); return true; }
    if (b === "arriba") { nav.marcar(nav.indice() - 1); sonido("mover"); return true; }
    if (b === "a") { elegir(nav.indice()); return true; }
    return false;
  } });
  const nav = filasNavegables(capa, ".resultado");
  function elegir(k) { capa.cerrar(); sonido("fav"); py("deseoAgregar", JSON.stringify(d.resultados[k])); }
  capa.cuerpo.querySelectorAll(".resultado").forEach(f => f.querySelector("button").onclick = () => elegir(+f.dataset.k));
  nav.marcar(0);
}

/* ====================================================================== enganches */
const vistaPrevia = EX.vista;
Object.assign(EX, {
  vista(tipo, d) {
    if (tipo === "resumen") return vistaResumen(d);
    if (tipo === "guardados") return vistaGuardados(d);
    if (tipo === "deseos") return vistaDeseos(d);
    if (tipo === "deseos_buscar") return vistaDeseosBuscar(d);
    return vistaPrevia(tipo, d);
  },
  deseosActualizar(lista) { if (capaDeseos && capaDeseos.capa.el.isConnected) capaDeseos.poner(lista); },
});
