"""Ajustes y editor de juegos como pantallas de Estante X (manejables con el mando)."""

import json
import shlex
from pathlib import Path

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QFileDialog

from . import ajustes, rutas, temas
from .idiomas import tr

FILTROS = {"imagen": "Imágenes (*.png *.jpg *.jpeg *.webp)", "video": "Videos (*.mp4 *.webm *.mkv *.mov)"}


class Pantallas:
    """Se mezcla con la clase Ventana."""

    reabrir_ajustes = None
    juego_nuevo = None
    tema_vista = None           # tema propio que se está editando (se ve al momento)

    # ------------------------------------------------------------ ajustes generales
    def esquema_ajustes(self):
        return ajustes.esquema(self.config, rutas.autostart_enabled(), temas.propios())

    def abrir_ajustes(self, seccion=""):
        d = {"modo": "ajustes", "titulo": tr("Ajustes"), "contexto": "", "seccion": seccion or "",
             "secciones": self.esquema_ajustes()}
        self.shelf.js("EX.cerrarVistas()")
        self.shelf.js(f"EX.vista('ajustes', {json.dumps(d)})")

    def cambiar_ajuste(self, ctx, clave, valor_json):
        try:
            valor = json.loads(valor_json)
        except ValueError:
            return
        if ctx.startswith("tema:"):
            return self.cambiar_campo_tema(ctx[5:], clave, valor)
        if ctx:
            return self.cambiar_campo_juego(ctx, clave, valor)
        it = ajustes.buscar_item(self.esquema_ajustes(), clave)
        if not it:
            return
        ok, v = ajustes.validar(it, valor)
        if not ok:
            self.shelf.js(f"EX.ajusteValor({json.dumps(clave)}, {json.dumps(it.get('valor'))})")
            return
        if clave == "_autoinicio":
            rutas.set_autostart(v)
            return
        previo = self.config.get(clave)
        if previo == v:
            return
        self.config[clave] = v
        self.save_config()
        if clave == "idioma":
            # cambia el idioma de toda la página: se recarga y se vuelve a abrir la pantalla en la que estaba
            self.reabrir_ajustes = "asistente" if not self.config.get("asistente_visto") else "apariencia"
            self.aplicar_idioma()
            return
        if clave == "escala":
            self.apply_scale()
        elif clave in ("combo_captura", "combo_clip"):
            self.mando.combo, self.mando.combo_clip = self.config["combo_captura"], self.config["combo_clip"]
        elif clave.startswith("clips_"):
            self.limpiar_clips()
        elif clave.startswith("puntero_"):
            self.puntero.configurar(self.config)
        elif clave == "discord" and not v:
            self.presencia.quitar()
        elif clave == "protondb" and v:
            self.revisar_compat()
        elif clave == "acento_portada" and v:
            self.calcular_colores()
        elif clave == "forzar_gpu":
            self.aviso(tr("Rendimiento"), tr("El cambio de aceleración gráfica se aplica al reiniciar Estante X"), "rayo")
        self.push_config()
        if clave in ("estantes_auto", "protondb", "vista"):
            self.push_games()

    def accion_ajuste(self, ctx, ident):
        if ctx == "temas" or ctx.startswith("tema:"):
            return self.accion_tema(ctx, ident)
        if ctx:
            return self.accion_juego_editor(ctx, ident)
        if ident == "temas":
            self.abrir_editor_temas()
        elif ident == "vibrar":
            self.mando.vibrar(0.7, 250)
            if not self.mando_nombre:
                self.aviso(tr("Mando"), tr("No hay ningún mando conectado"), "mando")
        elif ident == "indice":
            self.actualizar_indice_guardados(forzar=True)
        elif ident == "diagnostico":
            self.shelf.js("EX.cerrarVistas()")
            QTimer.singleShot(300, lambda: self.shelf.js("EX.diagnostico()"))
        elif ident == "asistente":
            self.abrir_asistente()

    def elegir_ajuste(self, ctx, clave):
        """Abre el selector de archivos (se maneja con el puntero del mando)."""
        if ctx:
            g = self.find(ctx)
            it = next((i for s in ajustes.esquema_juego(g) for i in s["items"] if i.get("clave") == clave), None) if g else None
        else:
            it = ajustes.buscar_item(self.esquema_ajustes(), clave)
        if not it or not it.get("elegir"):
            return
        inicio = str(Path.home())
        tipo = it["elegir"]
        if tipo == "carpeta":
            ruta = QFileDialog.getExistingDirectory(self, it["titulo"], inicio)
        else:
            ruta, _ = QFileDialog.getOpenFileName(self, it["titulo"], inicio, tr(FILTROS[tipo]) if tipo in FILTROS else "")
        if not ruta:
            return
        valor = ruta
        if ctx and clave == "comando":
            valor = shlex.quote(ruta)
            if ruta.lower().endswith((".exe", ".msi")):
                valor = "wine " + valor
            elif ruta.lower().endswith(".sh"):
                valor = "bash " + valor
            g = self.find(ctx)
            if g and not g.get("carpeta"):
                self.cambiar_campo_juego(ctx, "carpeta", str(Path(ruta).parent))
            if g and self.juego_nuevo == ctx:
                self.cambiar_campo_juego(ctx, "nombre", Path(ruta).stem.replace("_", " ").replace("-", " "))
        elif ctx and clave == "guardados":
            actual = [x for x in (self.find(ctx) or {}).get("guardados", "").split(";") if x.strip()]
            valor = ";".join(actual + [ruta])
        self.cambiar_ajuste(ctx, clave, json.dumps(valor))
        self.shelf.js(f"EX.ajusteValor({json.dumps(clave)}, {json.dumps(valor)})")

    # ------------------------------------------------------------ editor de juego
    def abrir_editor(self, gid, seccion=""):
        g = self.find(gid)
        if not g:
            return
        d = {"modo": "juego", "titulo": g.get("nombre") or tr("Juego nuevo"), "contexto": gid,
             "seccion": seccion, "secciones": ajustes.esquema_juego(g)}
        self.shelf.js("EX.cerrarVistas()")
        self.shelf.js(f"EX.vista('ajustes', {json.dumps(d)})")

    def cambiar_campo_juego(self, gid, clave, valor):
        g = self.find(gid)
        if not g:
            return
        it = next((i for s in ajustes.esquema_juego(g) for i in s["items"] if i.get("clave") == clave), None)
        if not it:
            return
        ok, v = ajustes.validar(it, valor)
        if not ok:
            return
        if clave == "nombre" and not v:
            self.shelf.js(f"EX.ajusteValor('nombre', {json.dumps(g.get('nombre', ''))})")
            return
        if clave == "estado":
            self._track_state(g, v)
        if clave == "video" and v.startswith(("http://", "https://")):
            self.bajar_video(g, url=v)
            return
        ajustes.aplicar_juego(g, clave, v)
        if clave == "portada":
            g.pop("color", None)
            QTimer.singleShot(500, self.calcular_colores)
        self.save()
        self.save_progress()
        self.push_games(gid)
        if clave in ("estado", "favorito"):
            self.evaluate()

    def accion_juego_editor(self, gid, ident):
        if ident == "quitar":
            self.shelf.js("EX.cerrarVistas()")
            self.delete_game(gid)

    def cerrar_editor(self, gid):
        """Al salir del editor: un juego nuevo sin comando no se guarda."""
        if gid.startswith("tema:"):
            self.tema_vista = None
            self.push_config()
            return
        g = self.find(gid)
        if g and self.juego_nuevo == gid:
            self.juego_nuevo = None
            if not g.get("comando", "").strip():
                self.games.remove(g)
                self.save()
                self.push_games()
                self.aviso(tr("Juego nuevo"), tr("No se agregó: falta el comando para abrirlo"), "x")
            else:
                self.aviso(tr("Juego nuevo"), tr("{nombre}: listo", nombre=g["nombre"]), "check")

    # ------------------------------------------------------------ temas
    def abrir_editor_temas(self):
        d = {"modo": "temas", "titulo": tr("Temas"), "contexto": "temas",
             "secciones": temas.esquema_lista(self.config["tema"])}
        self.shelf.js("EX.cerrarVistas()")
        self.shelf.js(f"EX.vista('ajustes', {json.dumps(d)})")

    def abrir_tema(self, tid):
        t = temas.buscar(tid)
        if not t:
            return self.abrir_editor_temas()
        self.tema_vista = tid
        self.push_config()
        d = {"modo": "tema", "titulo": t["nombre"], "contexto": "tema:" + tid,
             "secciones": temas.esquema_tema(t, self.config["tema"] == tid)}
        self.shelf.js("EX.cerrarVistas()")
        self.shelf.js(f"EX.vista('ajustes', {json.dumps(d)})")

    def cambiar_campo_tema(self, tid, clave, valor):
        t = temas.buscar(tid)
        if t and temas.cambiar(t, clave, valor):
            self.push_config()
        elif t:
            self.shelf.js(f"EX.ajusteValor({json.dumps(clave)}, {json.dumps(t.get(clave))})")

    def accion_tema(self, ctx, ident):
        if ident == "nuevo":
            self.abrir_tema(temas.nuevo(self.config["tema"])["id"])
        elif ident.startswith("editar:"):
            self.abrir_tema(ident[7:])
        elif ctx.startswith("tema:"):
            tid = ctx[5:]
            t = temas.buscar(tid)
            if not t:
                return
            if ident == "usar":
                self.config["tema"] = tid
                self.save_config()
                self.push_config()
                self.aviso(tr("Temas"), tr("{nombre} está en uso", nombre=t["nombre"]), "paleta")
                self.abrir_tema(tid)
            elif ident == "borrar":
                if self.config["tema"] == tid:
                    self.config["tema"] = t["material"]
                    self.save_config()
                temas.borrar(tid)
                self.tema_vista = None
                self.push_config()
                self.abrir_editor_temas()

    # ------------------------------------------------------------ color de las portadas
    def calcular_colores(self):
        """Color de acento de cada portada (una sola vez por portada), en segundo plano."""
        pendientes = [(g["id"], g["portada"]) for g in self.games
                      if g.get("portada") and not g.get("color") and Path(g["portada"]).exists()][:400]
        if not pendientes:
            return

        def trabajo():
            return {gid: temas.color_portada(ruta) for gid, ruta in pendientes}

        def listo(colores):
            cambio = False
            for gid, c in colores.items():
                g = self.find(gid)
                if g and c:
                    g["color"] = c
                    cambio = True
            if cambio:
                self.save()
                self.push_games()
        self.en_fondo_silencioso(trabajo, listo)

    # ------------------------------------------------------------ ficha completa del juego
    def vista_ficha(self, gid):
        from datetime import datetime
        from .progreso import LOGROS_JUEGO
        from .ventana import file_url
        from . import clips, guardados
        g = self.find(gid)
        if not g:
            return
        ses = [s for s in self.progreso.sesiones if s["j"] == gid]
        hace30 = datetime.now().timestamp() - 30 * 86400
        recientes = sum(s["d"] for s in ses if datetime.fromisoformat(s["i"]).timestamp() > hace30)
        larga = max(ses, key=lambda s: s["d"], default=None)
        logros = [{"titulo": tr(t), "texto": tr(d), "xp": xp, "icono": ic, "obtenido": self.progreso.logros.get(f"j:{gid}:{k}")}
                  for k, (t, d, xp, ic) in LOGROS_JUEGO.items()]
        capturas = []
        for p, _steam in list(self.capturas_de(g))[:8]:
            capturas.append({"url": file_url(str(p)), "video": False})
        for p in clips.clips_de(gid)[:4]:
            poster = p.with_suffix(".jpg")
            if poster.exists():
                capturas.append({"url": file_url(str(poster)), "video": True})
        d = {"id": gid, "nombre": g["nombre"], "portada": file_url(g.get("portada")), "fondo": file_url(g.get("fondo") or g.get("portada")),
             "descripcion": g.get("descripcion", ""), "genero": g.get("genero", ""), "categorias": g.get("categorias", []),
             "estado": g.get("estado", ""), "favorito": bool(g.get("favorito")), "tiempo": int(g.get("tiempo", 0)),
             "ultima": g.get("ultima", ""), "horas_estimadas": g.get("horas_estimadas", ""), "proton": g.get("proton", ""),
             "notas": g.get("notas", ""), "origen": g.get("origen", ""),
             "sesiones": len(ses), "primera": ses[0]["i"] if ses else "", "recientes": recientes,
             "larga": {"d": larga["d"], "i": larga["i"]} if larga else None,
             "logros": logros, "capturas": capturas[:10], "n_capturas": len(list(self.capturas_de(g))),
             "copias": len(guardados.copias(gid)), "jugando": bool(self.partida and self.partida.game["id"] == gid)}
        self.shelf.js("EX.cerrarVistas()")
        self.shelf.js(f"EX.vista('ficha', {json.dumps(d)})")

    # ------------------------------------------------------------ asistente de bienvenida
    def abrir_asistente(self):
        from .idiomas import CODIGOS, NOMBRES
        d = {"idiomas": [["", tr("Automático (idioma del sistema)")]] + [[c, NOMBRES[c]] for c in CODIGOS],
             "idioma": self.config.get("idioma", ""), "temas": temas.esquema_lista_simple(),
             "tema": self.config["tema"], "escala": self.config["escala"], "mando": self.mando_nombre,
             "puntero": self.mando.disponible, "juegos": len(self.games),
             "textos": self.config.get("tamano_texto", "normal")}
        self.shelf.js("EX.cerrarVistas()")
        self.shelf.js(f"EX.vista('asistente', {json.dumps(d)})")

    def terminar_asistente(self):
        self.config["asistente_visto"] = True
        self.save_config()
