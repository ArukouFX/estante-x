"use strict";
/* Pantalla de ajustes manejable con el mando. Sirve para los ajustes generales, el editor de cada juego y
   el editor de temas: Python manda las secciones y opciones, y cada cambio se envía al momento.

   Mando: arriba/abajo recorren, izquierda/derecha cambian el valor (o vuelven a las secciones), A activa,
   X elige un archivo o carpeta, LB/RB cambian de sección, B vuelve o cierra. */

let pantallaAjustes = null;

function vistaAjustes(d) {
  const ctx = d.contexto || "";
  let secs = d.secciones, s = Math.max(0, secs.findIndex(x => x.id === d.seccion)), i = 0, zona = "items";
  const capa = vista(d.titulo, "", `<div class="aj"><nav class="aj-secs"></nav><div class="aj-panel">
      <div class="aj-items"></div><div class="aj-ayuda"></div></div></div>
    <div class="aj-pie"></div>`, {
    tecla, claro: d.modo === "tema", alCerrar() { pantallaAjustes = null; if (ctx) py("editorCerrado", ctx); },
  });
  capa.el.classList.add("vista-ajustes");
  // el editor de un tema queda a un lado para ver la estantería mientras se cambian los colores
  if (d.modo === "tema") capa.el.classList.add("aj-lateral");
  const $s = capa.cuerpo.querySelector(".aj-secs"), $i = capa.cuerpo.querySelector(".aj-items"),
    $ay = capa.cuerpo.querySelector(".aj-ayuda"), $pie = capa.cuerpo.querySelector(".aj-pie");

  // las opciones de «varios» se muestran como una casilla por opción
  const filas = () => {
    const res = [];
    for (const it of secs[s].items) {
      if (it.t === "varios") {
        res.push({ t: "titulo", titulo: it.titulo });
        for (const [k, txt] of it.opciones) res.push({ t: "varios1", padre: it, k, titulo: txt });
      } else res.push(it);
    }
    return res;
  };
  const navegable = it => it.t !== "info" && it.t !== "titulo";

  function valorTxt(it) {
    const v = it.t === "varios1" ? it.padre.valor.includes(it.k) : it.valor;
    switch (it.t) {
      case "bool": case "varios1":
        return `<span class="aj-sw ${v ? "on" : ""}"><i></i></span>`;
      case "opcion": {
        const o = it.opciones.find(o => o[0] === v);
        return `<span class="aj-op">‹ ${esc(o ? o[1] : String(v ?? ""))} ›</span>`;
      }
      case "numero":
        return `<span class="aj-op">‹ ${esc(it.especial && it.especial[v] != null ? it.especial[v] : fmtNum(v) + (it.sufijo ? " " + it.sufijo : ""))} ›</span>`;
      case "texto": {
        const txt = it.secreto && v ? "••••••••" : v || "";
        return `<span class="aj-txt ${txt ? "" : "vacio"}">${esc(txt || it.vacio || T("vacío"))}</span>` +
          (it.elegir ? `<button class="btn aj-elegir">${T("Elegir…")} <span class="xb x">X</span></button>` : "");
      }
      case "color":
        return `<span class="aj-color"><i style="background:${esc(v || "#000")}"></i>${esc(v || "")}</span>`;
      case "accion":
        return (it.colores ? `<span class="aj-color">${it.colores.map(c => `<i style="background:${esc(c || "#000")}"></i>`).join("")}</span>` : "")
          + `<span class="aj-flecha">›</span>`;
      default: return "";
    }
  }

  function pintarSecciones() {
    $s.innerHTML = secs.map((x, k) => `<button class="aj-sec ${k === s ? "on" : ""} ${zona === "secs" && k === s ? "sel" : ""}" data-k="${k}">
      ${icono(x.icono || "ajustes")}<span>${esc(x.titulo)}</span></button>`).join("");
    $s.style.display = secs.length > 1 ? "" : "none";
    $s.querySelectorAll(".aj-sec").forEach(b => b.onclick = () => { s = +b.dataset.k; i = primera(); zona = "items"; pintar(); });
  }
  function primera() { const fs = filas(); return Math.max(0, fs.findIndex(navegable)); }
  function pintarItems() {
    const fs = filas();
    $i.innerHTML = fs.map((it, k) => {
      if (it.t === "info") return `<div class="aj-info">${esc(it.texto)}</div>`;
      if (it.t === "titulo") return `<div class="aj-tit">${esc(it.titulo)}</div>`;
      return `<div class="aj-item ${it.t === "varios1" ? "sub" : ""} ${zona === "items" && k === i ? "sel" : ""}" data-k="${k}">
        <div class="aj-nom">${esc(it.titulo)}</div><div class="aj-val">${valorTxt(it)}</div></div>`;
    }).join("");
    $i.querySelectorAll(".aj-item").forEach(el => {
      const k = +el.dataset.k;
      el.onclick = e => {
        i = k; zona = "items";
        if (e.target.closest(".aj-elegir")) elegir(fs[k]);
        else if (e.target.closest(".aj-op")) cambiar(fs[k], e.offsetX < e.target.closest(".aj-op").offsetWidth / 2 ? -1 : 1);
        else activar(fs[k]);
        pintar();
      };
    });
    const sel = $i.querySelector(".aj-item.sel");
    if (sel) sel.scrollIntoView({ block: "nearest", behavior: "smooth" });
    const it = fs[i];
    $ay.textContent = zona === "items" && it && it.ayuda ? it.ayuda : "";
    $ay.style.display = $ay.textContent ? "" : "none";
  }
  function pintarPie() {
    const it = filas()[i];
    const partes = [];
    if (zona === "secs") partes.push(["A", T("Entrar")], ["B", T("Cerrar")]);
    else {
      if (it && ["bool", "varios1", "accion", "texto", "color"].includes(it.t))
        partes.push(["A", it.t === "texto" || it.t === "color" ? T("Escribir") : it.t === "accion" ? T("Abrir") : T("Cambiar")]);
      if (it && ["opcion", "numero", "color"].includes(it.t)) partes.push(["↔", T("Cambiar")]);
      if (it && it.elegir) partes.push(["X", T("Elegir…")]);
      partes.push(["B", secs.length > 1 ? T("Secciones") : T("Cerrar")]);
    }
    if (secs.length > 1) partes.push(["LB RB", T("Sección")]);
    $pie.innerHTML = partes.map(([b, t]) => `<span><b class="xb ${b.length === 1 ? b.toLowerCase() : ""}">${esc(b)}</b>${esc(t)}</span>`).join("");
  }
  function pintar() { pintarSecciones(); pintarItems(); pintarPie(); }

  function enviar(it, valor) {
    if (it.t === "varios1") {
      const lista = it.padre.valor.includes(it.k) ? it.padre.valor.filter(x => x !== it.k) : [...it.padre.valor, it.k];
      it.padre.valor = lista;
      py("ajusteCambiar", ctx, it.padre.clave, JSON.stringify(lista));
    } else {
      it.valor = valor;
      py("ajusteCambiar", ctx, it.clave, JSON.stringify(valor));
    }
    sonido("mover");
  }
  function cambiar(it, dir) {
    if (!it) return false;
    if (it.t === "bool" || it.t === "varios1") { enviar(it, !it.valor); return true; }
    if (it.t === "opcion") {
      const k = it.opciones.findIndex(o => o[0] === it.valor);
      enviar(it, it.opciones[(k + dir + it.opciones.length) % it.opciones.length][0]); return true;
    }
    if (it.t === "numero") {
      const v = Math.min(it.max, Math.max(it.min, (+it.valor || 0) + dir * it.paso));
      if (v !== it.valor) enviar(it, v);
      return true;
    }
    if (it.t === "color") {
      const p = it.paleta, k = p.indexOf((it.valor || "").toLowerCase());
      enviar(it, p[(k + dir + p.length) % p.length]); return true;
    }
    return false;
  }
  function activar(it) {
    if (!it) return;
    if (it.t === "accion") { sonido("elegir"); py("ajusteAccion", ctx, it.id); return; }
    if (it.t === "texto") {
      teclado.abrir("ajuste", it.secreto ? "" : it.valor || "", "", t => { enviar(it, t); pintar(); }, it.titulo);
      return;
    }
    if (it.t === "color") {
      teclado.abrir("ajuste", it.valor || "#", "", t => {
        const c = t.trim().startsWith("#") ? t.trim() : "#" + t.trim();
        if (/^#[0-9a-fA-F]{6}$/.test(c)) { enviar(it, c.toLowerCase()); pintar(); }
      }, it.titulo);
      return;
    }
    if (it.t === "opcion" || it.t === "numero") { cambiar(it, 1); return; }
    cambiar(it, 1);
  }
  function elegir(it) { if (it && it.elegir) py("ajusteElegir", ctx, it.clave); }

  function moverItem(dir) {
    const fs = filas();
    let k = i;
    do { k += dir; } while (k >= 0 && k < fs.length && !navegable(fs[k]));
    if (k >= 0 && k < fs.length) { i = k; sonido("mover"); }
  }
  function tecla(b) {
    const fs = filas(), it = fs[i];
    if (b === "lb" || b === "rb") {
      s = (s + (b === "rb" ? 1 : -1) + secs.length) % secs.length; i = primera(); zona = "items"; sonido("estante");
    } else if (zona === "secs") {
      if (b === "arriba" || b === "abajo") { s = (s + (b === "abajo" ? 1 : -1) + secs.length) % secs.length; i = primera(); sonido("mover"); }
      else if (b === "a" || b === "der") { zona = "items"; i = primera(); }
      else if (b === "b") { capa.cerrar(); return true; }
      else return true;
    } else {
      if (b === "arriba") moverItem(-1);
      else if (b === "abajo") moverItem(1);
      else if (b === "izq") { if (!["opcion", "numero", "color"].includes(it && it.t) || !cambiar(it, -1)) { if (secs.length > 1) zona = "secs"; } }
      else if (b === "der") cambiar(it, 1);
      else if (b === "a") activar(it);
      else if (b === "x") elegir(it);
      else if (b === "b") { if (secs.length > 1) zona = "secs"; else { capa.cerrar(); return true; } }
      else return true;
    }
    pintar();
    return true;
  }

  pantallaAjustes = {
    ctx,
    valor(clave, v) {
      for (const sec of secs) for (const it of sec.items) if (it.clave === clave) it.valor = v;
      pintar();
    },
  };
  i = primera();
  pintar();
}

{
  const vistaAnterior = EX.vista;
  Object.assign(EX, {
    vista(tipo, d) { return tipo === "ajustes" ? vistaAjustes(d) : vistaAnterior(tipo, d); },
    ajusteValor(clave, v) { if (pantallaAjustes) pantallaAjustes.valor(clave, v); },
  });
}
