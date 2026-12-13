"use strict";
/* Diagnóstico de rendimiento: F3 (o Ajustes > Sistema) muestra los cuadros por segundo, el peor cuadro,
   cuántas cajas se están dibujando y si Chromium usa la tarjeta gráfica. Al cerrarlo, Python guarda un
   informe en la carpeta de datos (diagnostico.txt). */

const diagnostico = (() => {
  let el = null, activo = false, marcas = [], ultimo = 0, peores = [], muestras = [];

  function grafica() {
    try {
      const c = document.createElement("canvas");
      const gl = c.getContext("webgl") || c.getContext("experimental-webgl");
      if (!gl) return { renderer: "", gpu: false };
      const ext = gl.getExtension("WEBGL_debug_renderer_info");
      const r = String(ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
      // SwiftShader, llvmpipe y similares son dibujo por software (sin tarjeta gráfica)
      return { renderer: r, gpu: !/swiftshader|llvmpipe|softpipe|software|basic render/i.test(r) };
    } catch (e) { return { renderer: "", gpu: false }; }
  }

  function cajasVisibles() {
    let n = 0, total = 0;
    for (const f of filas) for (const c of f.cajas) { total++; if (c.style.display !== "none" && f.el.style.display !== "none") n++; }
    return { n, total };
  }

  function cuadro(t) {
    if (!activo) return;
    if (ultimo) {
      const dt = t - ultimo;
      marcas.push(t); peores.push(dt);
    }
    ultimo = t;
    while (marcas.length && t - marcas[0] > 1000) marcas.shift();
    if (peores.length > 120) peores.shift();
    requestAnimationFrame(cuadro);
  }

  function pintar() {
    if (!activo) return;
    const fps = marcas.length, peor = Math.max(0, ...peores);
    muestras.push({ fps, peor });
    const g = grafica.cache || (grafica.cache = grafica());
    const cj = cajasVisibles();
    el.innerHTML = `<b>${fps}</b> FPS · ${T("peor cuadro")}: ${peor.toFixed(0)} ms<br>
      ${T("Cajas dibujadas")}: ${cj.n} / ${cj.total}<br>
      ${T("Tarjeta gráfica")}: ${g.gpu ? T("sí") : `<span class="mal">${T("no (dibujo por software)")}</span>`}<br>
      <small>${esc(g.renderer || "?")}</small><br>
      ${T("Modo ligero")}: ${document.body.classList.contains("ligero") ? T("sí") : T("no")}<br>
      <small>${T("F3 para cerrar")}</small>`;
    setTimeout(pintar, 500);
  }

  function abrir() {
    if (activo) return;
    activo = true; marcas = []; peores = []; muestras = []; ultimo = 0;
    el = document.createElement("div");
    el.id = "diagnostico";
    document.body.appendChild(el);
    requestAnimationFrame(cuadro);
    pintar();
  }

  function cerrar() {
    if (!activo) return;
    activo = false;
    el.remove();
    const g = grafica.cache || grafica();
    const validas = muestras.slice(2);
    const media = validas.length ? validas.reduce((a, m) => a + m.fps, 0) / validas.length : 0;
    const peor = validas.length ? Math.max(...validas.map(m => m.peor)) : 0;
    const cj = cajasVisibles();
    py("informeRendimiento", JSON.stringify({ renderer: g.renderer, gpu: g.gpu, fps_media: Math.round(media),
      peor_ms: Math.round(peor), segundos: validas.length / 2, cajas: cj.n, cajas_total: cj.total,
      ligero: document.body.classList.contains("ligero"), juegos: todos.length,
      pantalla: `${innerWidth}x${innerHeight}@${devicePixelRatio}` }));
  }

  addEventListener("keydown", e => { if (e.key === "F3") { e.preventDefault(); activo ? cerrar() : abrir(); } }, true);
  // al arrancar se avisa a Python si no hay tarjeta gráfica (para sugerir el modo ligero)
  setTimeout(() => { const g = grafica(); grafica.cache = g; py("informeGrafico", g.renderer, g.gpu); }, 2500);
  return { abrir, cerrar, alternar: () => (activo ? cerrar() : abrir()), grafica };
})();

/* modo ligero: lo decide Python (Ajustes > Sistema, o automático si no hay tarjeta gráfica) */
{
  const ajustesPrevios = EX.ajustes;
  EX.ajustes = a => { ajustesPrevios(a); document.body.classList.toggle("ligero", !!a.ligero); };
  EX.diagnostico = () => diagnostico.alternar();
}
