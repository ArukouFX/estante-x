"use strict";
/* Idioma de la interfaz. Python inyecta window.IDIOMA antes de cargar la página:
   { codigo, locale, rtl, textos: { "texto en español": "traducción" } }.
   T(texto) traduce; T(texto, { nombre }) rellena las partes variables escritas entre llaves. */

const IDIOMA = window.IDIOMA || { codigo: "es", locale: "es", rtl: false, textos: {} };
const LOC = IDIOMA.locale;

function T(s, v) {
  let t = IDIOMA.textos[s] || s;
  if (v) t = t.replace(/\{(\w+)\}/g, (m, k) => (v[k] != null ? v[k] : m));
  return t;
}

const fmtNum = n => new Intl.NumberFormat(LOC).format(n);
const fmtFecha = (d, opc = { day: "numeric", month: "long", year: "numeric" }) => new Date(d).toLocaleDateString(LOC, opc);
const unidad = (n, u) => new Intl.NumberFormat(LOC, { style: "unit", unit: u, unitDisplay: "narrow" }).format(n);
const relativo = (n, u) => new Intl.RelativeTimeFormat(LOC, { numeric: "auto" }).format(n, u);
const comparar = (a, b) => a.localeCompare(b, LOC);

/* textos fijos del HTML: elementos con data-t, y atributos placeholder, title y aria-label */
function traducirDOM(raiz = document) {
  if (IDIOMA.codigo === "es") return;
  raiz.querySelectorAll("[data-t]").forEach(el => {
    for (const n of el.childNodes) {
      if (n.nodeType === 3 && n.textContent.trim()) {
        const orig = n.textContent.trim();
        n.textContent = n.textContent.replace(orig, T(orig));
      }
    }
  });
  for (const a of ["placeholder", "title", "aria-label"])
    raiz.querySelectorAll(`[${a}]`).forEach(el => el.setAttribute(a, T(el.getAttribute(a))));
}

document.documentElement.lang = LOC;
if (IDIOMA.rtl) document.documentElement.dir = "rtl";
document.addEventListener("DOMContentLoaded", () => traducirDOM());
