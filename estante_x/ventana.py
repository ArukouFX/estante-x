"""Ventana principal de Estante X: une la estanteria (web), el navegador, el mando,
el seguimiento de juegos, los logros, las capturas y el control remoto."""

import json
import os
import shutil
import subprocess
import sys
import threading
import time
import uuid
import zipfile
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import (QBuffer, QByteArray, QEvent, QIODevice, QLibraryInfo, QObject, Qt, QTimer,
                          QTranslator, QUrl, pyqtSignal, pyqtSlot)
from PyQt6.QtGui import QColor, QKeyEvent, QKeySequence, QShortcut
from PyQt6.QtWebChannel import QWebChannel
from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineScript, QWebEngineSettings
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtNetwork import QLocalServer
from PyQt6.QtWidgets import (QApplication, QFileDialog, QInputDialog, QMainWindow, QMenu,
                             QMessageBox, QSystemTrayIcon, QWidget)

from . import clips, externos, idiomas, nuevos, perfiles, plataforma, rutas, sincro, streaming, temas
from .complementos import Complementos
from .pantallas import Pantallas
from .puntero import Puntero
from .arte import Descargas
from .dialogos import STYLE as DIALOG_STYLE
from .dialogos import PerfilDialog, RomsDialog
from .importadores import (import_heroic, import_lutris, import_roms, import_steam,
                           steam_screenshots)
from .mando import COMBOS, Mando, aviso_captura, nombre_captura, tomar_captura
from .idiomas import tr
from .navegador import Browser
from .partidas import Partida, construir, scan_processes, steam_appid
from .progreso import LOGROS_JUEGO, Progreso, nivel, semana_actual
from .qr import svg as qr_svg
from .remoto import Remoto, ip_local, nuevo_pin
from .rutas import (CAPTURAS_DIR, CLIPS_DIR, CONF_DIR, CONFIG_FILE, DEFAULT_CONFIG, GAMES_FILE,
                    PROYECTO_DIR, WEB_DIR, load_json, save_json)

TOP_NAV = 112          # alto de la barra en modo navegador, en pixeles CSS


def file_url(path):
    if path and Path(path).expanduser().exists():
        return QUrl.fromLocalFile(str(Path(path).expanduser())).toString()
    return ""


class Puente(QObject):
    """Acciones que llegan desde la interfaz web."""

    def __init__(self, win):
        super().__init__(win)
        self.w = win

    @pyqtSlot()
    def listo(self):
        self.w.push_config()
        self.w.push_games()
        self.w.push_progreso()
        self.w.push_retos()
        self.w.push_perfil()
        if not self.w.ya_listo and self.w.pin_al_iniciar():
            self.w.elegir_perfil = True
        self.w.ya_listo = True
        if self.w.elegir_perfil:
            self.w.mostrar_perfiles(primera=True)
        self.w.shelf.js(f"EX.mandoConectado({json.dumps(self.w.mando_nombre)})")
        QTimer.singleShot(1500, self.w.evaluate)
        if self.w.reabrir_ajustes == "asistente":
            self.w.reabrir_ajustes = None
            QTimer.singleShot(300, self.w.abrir_asistente)
        elif self.w.reabrir_ajustes:
            seccion, self.w.reabrir_ajustes = self.w.reabrir_ajustes, None
            QTimer.singleShot(300, lambda: self.w.abrir_ajustes(seccion))
        elif not self.w.config.get("asistente_visto") and not self.w.elegir_perfil:
            QTimer.singleShot(1200, self.w.abrir_asistente)

    @pyqtSlot(str)
    def jugar(self, gid): self.w.play(gid)

    @pyqtSlot(str)
    def favorito(self, gid): self.w.toggle_fav(gid)

    @pyqtSlot(str)
    def quitar(self, gid): self.w.delete_game(gid)

    @pyqtSlot(str, str)
    def estado(self, gid, est): self.w.set_estado(gid, est)

    @pyqtSlot(str, str)
    def categoria(self, gid, cat): self.w.toggle_cat(gid, cat)

    @pyqtSlot(str)
    def nuevaCategoria(self, gid): self.w.new_cat(gid)

    @pyqtSlot(str, int)
    def editar(self, gid, pestana): self.w.edit_game(gid, pestana)

    @pyqtSlot(str)
    def actualizarDatos(self, gid): self.w.queue_art(self.w.find(gid), force=True)

    @pyqtSlot()
    def anadir(self): self.w.add_game()

    @pyqtSlot(str)
    def importar(self, origen): self.w.do_import(origen)

    @pyqtSlot()
    def cancelarEspera(self): self.w.cancel_wait()

    @pyqtSlot()
    def alternarMusica(self):
        self.w.config["musica"] = not self.w.config["musica"]
        self.w.save_config()
        self.w.push_config()

    @pyqtSlot(str)
    def modo(self, m): self.w.set_modo(m)

    @pyqtSlot(bool)
    def congelar(self, si): self.w.congelar(si)

    @pyqtSlot(str)
    def navAccion(self, a): self.w.browser.accion(a)

    @pyqtSlot(str)
    def navIr(self, texto):
        self.w.set_modo("navegador")
        self.w.browser.load(texto)

    @pyqtSlot(int)
    def pestana(self, i): self.w.browser.select_tab(i)

    @pyqtSlot(int)
    def cerrarPestana(self, i): self.w.browser.close_tab(i)

    @pyqtSlot()
    def nuevaPestana(self):
        self.w.browser.new_tab(self.w.config["pagina_inicio"])

    @pyqtSlot(str)
    def navMando(self, b): self.w.nav_mando(b)

    @pyqtSlot(str, bool)
    def tecladoTexto(self, texto, enviar):
        self.w.browser.insertar(texto, enviar)
        if self.w.browser.view():
            self.w.browser.view().setFocus()

    @pyqtSlot(str, str)
    def pedir(self, tipo, gid): self.w.pedir(tipo, gid)

    @pyqtSlot(str, str, str)
    def capturaAccion(self, accion, ruta, gid): self.w.captura_accion(accion, ruta, gid)

    @pyqtSlot()
    def tomarCaptura(self): self.w.captura()

    @pyqtSlot()
    def ajustes(self): self.w.open_settings()

    @pyqtSlot(str)
    def energia(self, a): self.w.energia(a)

    @pyqtSlot(str)
    def respaldo(self, a): self.w.respaldo(a)

    @pyqtSlot()
    def actualizar(self): self.w.actualizar()

    @pyqtSlot()
    def cerrarJuego(self): self.w.cerrar_juego()

    @pyqtSlot()
    def perfiles(self): self.w.mostrar_perfiles()

    @pyqtSlot(str, str, str)
    def guardarCampo(self, campo, gid, texto): self.w.guardar_campo(campo, gid, texto)

    @pyqtSlot(str, str)
    def accionJuego(self, accion, gid): self.w.accion_juego(accion, gid)

    @pyqtSlot(str)
    def agregarNuevo(self, comando): self.w.agregar_nuevos([comando])

    @pyqtSlot(str)
    def ignorarNuevo(self, comando): self.w.ignorar_nuevos([comando])

    @pyqtSlot()
    def agregarTodosNuevos(self): self.w.agregar_nuevos([g["comando"] for g in self.w.nuevos])

    @pyqtSlot()
    def verNuevos(self): self.w.ver_nuevos()

    @pyqtSlot(str, str)
    def entrarPerfil(self, pid, pin): self.w.entrar_perfil(pid, pin)

    @pyqtSlot()
    def nuevoPerfil(self): self.w.nuevo_perfil()

    @pyqtSlot(str)
    def editarPerfil(self, pid): self.w.nuevo_perfil(pid)

    @pyqtSlot(str)
    def borrarPerfil(self, pid): self.w.borrar_perfil(pid)

    @pyqtSlot()
    def sunshine(self): self.w.sync_sunshine(avisar=True)

    @pyqtSlot()
    def ruleta(self): self.w.shelf.js("EX.ruleta()")

    @pyqtSlot(str, str, str)
    def ajusteCambiar(self, ctx, clave, valor): self.w.cambiar_ajuste(ctx, clave, valor)

    @pyqtSlot(str, str)
    def ajusteAccion(self, ctx, ident): self.w.accion_ajuste(ctx, ident)

    @pyqtSlot(str, str)
    def ajusteElegir(self, ctx, clave): self.w.elegir_ajuste(ctx, clave)

    @pyqtSlot(str)
    def editorCerrado(self, gid): self.w.cerrar_editor(gid)

    @pyqtSlot()
    def asistenteListo(self): self.w.terminar_asistente()

    @pyqtSlot(str, str, str)
    def guardadosAccion(self, accion, gid, ruta): self.w.accion_guardados(accion, gid, ruta)

    @pyqtSlot(str)
    def deseoBuscar(self, texto): self.w.deseo_buscar(texto)

    @pyqtSlot(str)
    def deseoAgregar(self, datos): self.w.deseo_agregar(datos)

    @pyqtSlot(str, str)
    def deseoAccion(self, accion, did): self.w.deseo_accion(accion, did)

    @pyqtSlot()
    def sincronizar(self): self.w.sincronizar(avisar=True)

    @pyqtSlot(str, bool)
    def informeGrafico(self, renderer, gpu): self.w.informe_grafico(renderer, gpu)

    @pyqtSlot(str)
    def informeRendimiento(self, datos): self.w.informe_rendimiento(datos)

    @pyqtSlot(str, str)
    def notificar(self, titulo, texto):
        if self.w.tray:
            self.w.tray.showMessage(titulo, texto, QSystemTrayIcon.MessageIcon.Information, 3500)


class PaginaShelf(QWebEnginePage):
    """Muestra en la terminal los errores de la interfaz (y todo con ESTANTEX_DEBUG=1)."""

    def javaScriptConsoleMessage(self, level, message, line, source):
        if level == QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel or \
                os.environ.get("ESTANTEX_DEBUG"):
            print(f"[interfaz] {Path(source).name}:{line} {message}", file=sys.stderr)


class Shelf(QWebEngineView):
    def __init__(self, win):
        super().__init__(win)
        self.setPage(PaginaShelf(self))
        page = self.page()
        page.setBackgroundColor(QColor("#0b0806"))
        st = page.settings()
        st.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        st.setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
        st.setAttribute(QWebEngineSettings.WebAttribute.ScrollAnimatorEnabled, False)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.channel = QWebChannel(page)
        self.puente = Puente(win)
        self.channel.registerObject("puente", self.puente)
        page.setWebChannel(self.channel)
        self.setUrl(QUrl.fromLocalFile(str(WEB_DIR / "estanteria.html")))

    def js(self, code):
        self.page().runJavaScript(code)


class Ventana(QMainWindow, Complementos, Pantallas):
    capturada = pyqtSignal(str, str)
    en_principal = pyqtSignal(object)      # funciones que deben correr en el hilo de la interfaz
    clip_guardado = pyqtSignal(str, str)
    actualizado = pyqtSignal(int, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle(rutas.NOMBRE)
        self.setWindowIcon(rutas.icono_app())
        self.migrado = rutas.migrar_desde_mi_launcher()
        self.perfiles = perfiles.cargar()
        ultimo = perfiles.buscar(self.perfiles, self.perfiles.get("ultimo"))
        self.pid = ultimo["id"] if ultimo else self.perfiles["lista"][0]["id"]
        self.elegir_perfil = ultimo is None      # primer arranque: pantalla de selección
        self.load_config()
        self.load_data()
        self.partida = None
        self.oculto_por_juego = False
        self.logros_pendientes = []
        self.modo = "estanteria"
        self.congelado = False
        self.ultimo_mando = 0
        self.mando_nombre = ""

        root = QWidget()
        self.setCentralWidget(root)
        self.shelf = Shelf(self)
        self.shelf.setParent(root)
        self.traductor = None
        self.ya_listo = False
        self.aplicar_idioma(recargar=False)
        self.browser = Browser(lambda: self.config["pagina_inicio"])
        self.browser.setParent(root)
        self.browser.hide()
        self.browser.estado.connect(lambda d: self.shelf.js(f"EX.nav({json.dumps(d)})"))
        self.browser.campo_texto.connect(self.on_text_field)
        self.apply_scale()

        for keys, slot in (("F1", lambda: self.set_modo("estanteria")),
                           ("F2", lambda: self.set_modo("navegador")),
                           ("Ctrl+Q", self.close), ("F11", self.toggle_full),
                           ("Ctrl+F", lambda: (self.set_modo("estanteria"), self.shelf.setFocus(),
                                               self.shelf.js("EX.buscar()"))),
                           ("Ctrl+L", lambda: (self.set_modo("navegador"), self.shelf.setFocus(),
                                               self.shelf.js("EX.url()"))),
                           ("Ctrl+T", lambda: (self.set_modo("navegador"),
                                               self.browser.new_tab(self.config["pagina_inicio"]))),
                           ("Ctrl+W", lambda: self.modo == "navegador" and self.browser.close_tab()),
                           ("F5", lambda: self.modo == "navegador" and self.browser.accion("recargar"))):
            QShortcut(QKeySequence(keys), self, activated=slot)

        self.tray = None
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = QSystemTrayIcon(self.windowIcon(), self)
            self.menu_bandeja()
            self.tray.activated.connect(lambda r: r == QSystemTrayIcon.ActivationReason.Trigger
                                        and self.restore())
            self.tray.setToolTip(rutas.NOMBRE)
            self.tray.show()

        self.descargas = Descargas(self)
        self.descargas.listo.connect(self.on_art)
        for g in self.games:
            self.queue_art(g)

        self.mando = Mando(self, self.config["combo_captura"], self.config["combo_clip"])
        self.mando.boton.connect(self.on_mando)
        self.mando.conectado.connect(self.on_mando_conectado)
        self.mando.soltado.connect(self.on_mando_soltado)
        self.puntero = Puntero(self, self.mando)
        self.puntero.configurar(self.config)
        self.capturada.connect(self.on_captura)
        self.en_principal.connect(lambda f: f())
        self.nuevos = []
        self.nuevos_avisados = set()
        self.clip_guardado.connect(self.on_clip)
        self.grabador = clips.Grabador()
        self.actualizado.connect(self.on_actualizado)

        self.remoto = Remoto(self, lambda: (self.games, self.partida.game["nombre"]
                                            if self.partida and self.partida.estado == "jugando" else None))
        self.remoto.jugar.connect(self.remote_play)
        self.remoto.captura.connect(self.captura)
        self.remoto.clip.connect(self.clip)
        self.remoto.cerrar.connect(self.cerrar_juego)
        self.remoto.energia.connect(self.energia)
        self.remoto.mostrar.connect(self.restore)
        self.iniciar_complementos()
        self.apply_remote()

        # una sola instancia: "estante-x --jugar ID" o "--mostrar" llegan por este canal
        self.servidor = QLocalServer(self)
        QLocalServer.removeServer(rutas.APP)
        self.servidor.listen(rutas.APP)
        self.servidor.newConnection.connect(self.on_instancia)

        # limpieza de clips al iniciar y una vez por hora
        self.limpiar_clips()
        self.limpieza = QTimer(self)
        self.limpieza.timeout.connect(self.limpiar_clips)
        self.limpieza.start(3600 * 1000)

        # sincronizar con Sunshine unos segundos después de cambiar el catálogo
        self.sunshine_timer = QTimer(self)
        self.sunshine_timer.setSingleShot(True)
        self.sunshine_timer.timeout.connect(self.sync_sunshine)

        # juegos nuevos: al iniciar y cada media hora
        self.detector = QTimer(self)
        self.detector.timeout.connect(self.detectar_nuevos)
        self.detector.start(30 * 60 * 1000)
        QTimer.singleShot(20000, self.detectar_nuevos)

        self.watch_timer = QTimer(self)
        self.watch_timer.timeout.connect(self.watch_tick)
        QApplication.instance().applicationStateChanged.connect(self.on_app_state)

    # ================================================================ datos
    def dir_perfil(self):
        return perfiles.carpeta(self.pid)

    # ================================================================ idioma
    def aplicar_idioma(self, recargar=True):
        """Pone el idioma del perfil en Qt, la interfaz web y el control remoto."""
        codigo = idiomas.elegido(self.config.get("idioma", ""))
        if recargar and codigo == idiomas.actual():
            return
        idiomas.poner(codigo)
        app = QApplication.instance()
        if self.traductor:
            app.removeTranslator(self.traductor)
        self.traductor = QTranslator(self)
        carpeta = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
        loc = idiomas.LOCALES[codigo].replace("-", "_")
        if self.traductor.load(f"qtbase_{loc}", carpeta) or self.traductor.load(f"qtbase_{codigo}", carpeta):
            app.installTranslator(self.traductor)
        app.setLayoutDirection(Qt.LayoutDirection.RightToLeft if idiomas.es_rtl()
                               else Qt.LayoutDirection.LeftToRight)
        scripts = self.shelf.page().scripts()
        for viejo in scripts.find("idioma"):
            scripts.remove(viejo)
        sc = QWebEngineScript()
        sc.setName("idioma")
        sc.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentCreation)
        sc.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld)
        datos = {**idiomas.catalogo(), "recarga": recargar}
        sc.setSourceCode(f"window.IDIOMA = {json.dumps(datos, ensure_ascii=False)};")
        scripts.insert(sc)
        if getattr(self, "tray", None):
            self.menu_bandeja()
        if recargar:
            self.shelf.reload()

    def menu_bandeja(self):
        m = QMenu()
        m.addAction(tr("Mostrar Estante X"), self.restore)
        m.addAction(tr("Tomar captura"), self.captura)
        m.addAction(tr("Guardar clip"), self.clip)
        m.addAction(tr("Cerrar el juego"), self.cerrar_juego)
        m.addAction(tr("Cerrar Estante X"), self.close)
        self.tray.setContextMenu(m)
        self._menu_bandeja = m

    def load_config(self):
        self.config = {**DEFAULT_CONFIG, **load_json(CONFIG_FILE, {}),
                       **load_json(self.dir_perfil() / "config.json", {})}

    def save_config(self):
        global_ = {k: v for k, v in self.config.items() if k not in perfiles.CONFIG_PERSONAL}
        personal = {k: self.config[k] for k in perfiles.CONFIG_PERSONAL if k in self.config}
        previa = load_json(self.dir_perfil() / "config.json", {})
        personal["_m"] = perfiles.ahora() if sincro.config_cambiada(personal, previa) else previa.get("_m", "")
        global_.pop("_m", None)
        save_json(CONFIG_FILE, global_)
        save_json(self.dir_perfil() / "config.json", personal)

    def load_data(self):
        catalogo = load_json(GAMES_FILE, [])
        for g in catalogo:
            g.setdefault("id", uuid.uuid4().hex)
            g.setdefault("categorias", [])
        self.games = perfiles.unir(catalogo, load_json(self.dir_perfil() / "personal.json", {}))
        self.progreso = Progreso(load_json(self.dir_perfil() / "progreso.json", {}))

    def save(self):
        catalogo, personal = perfiles.separar(self.games)
        # fechas de cambio de favoritos, estados y notas, para la sincronización entre equipos
        sincro.marcar_juegos(personal, load_json(self.dir_perfil() / "personal.json", {}))
        validos = {g["id"] for g in self.games}
        personal = {gid: v for gid, v in personal.items() if gid in validos}
        for gid, campos in personal.items():
            g = self.find(gid)
            if g and campos.get("_m"):
                g["_m"] = campos["_m"]
        save_json(GAMES_FILE, catalogo)
        save_json(self.dir_perfil() / "personal.json", personal)
        self.remoto.cambio()
        if rutas.CONECTIVIDAD and self.config["sunshine_auto"] and streaming.instalado():
            self.sunshine_timer.start(4000)

    def save_progress(self):
        save_json(self.dir_perfil() / "progreso.json", self.progreso.to_json())

    # ================================================================ perfiles
    def mostrar_perfiles(self, primera=False):
        lista = [perfiles.publico(p) for p in self.perfiles["lista"]]
        self.shelf.js(f"EX.perfiles({json.dumps(lista)}, {json.dumps(self.pid)}, {json.dumps(primera)})")

    def pin_al_iniciar(self):
        """Un perfil con PIN lo pide también al arrancar."""
        p = perfiles.buscar(self.perfiles, self.pid)
        return bool(p and p.get("pin"))

    def push_perfil(self):
        p = perfiles.buscar(self.perfiles, self.pid)
        if p:
            self.shelf.js(f"window.EX && EX.perfil({json.dumps(perfiles.publico(p))})")

    def entrar_perfil(self, pid, pin):
        p = perfiles.buscar(self.perfiles, pid)
        if not p:
            return
        if not perfiles.verificar(p, pin):
            self.shelf.js("EX.pinIncorrecto()")
            return
        if pid != self.pid:
            self.save()
            self.save_progress()
            self.pid = pid
            self.load_config()
            self.load_data()
            self.apply_scale()
            self.push_config()
            self.push_games()
            self.push_progreso()
            self.push_retos()
        self.perfiles["ultimo"] = pid
        perfiles.guardar(self.perfiles)
        self.elegir_perfil = False
        self.push_perfil()
        self.shelf.js("EX.perfilListo()")
        if idiomas.elegido(self.config.get("idioma", "")) != idiomas.actual():
            QTimer.singleShot(1500, self.aplicar_idioma)
        QTimer.singleShot(1200, self.evaluate)

    def nuevo_perfil(self, editar=None):
        p = perfiles.buscar(self.perfiles, editar) if editar else None
        d = PerfilDialog(self, p, al_limites=(lambda dlg: self.editar_limites(dlg, p["id"])) if p else None)
        if not d.exec():
            return
        nombre, color, pin, quitar_pin = d.valores()
        if p:
            p["nombre"], p["color"] = nombre or p["nombre"], color
            if pin or quitar_pin:
                perfiles.poner_pin(p, pin)
            p["m"] = perfiles.ahora()
            perfiles.guardar(self.perfiles)
        else:
            perfiles.crear(self.perfiles, nombre, color, pin)
        self.push_perfil()
        self.mostrar_perfiles(self.elegir_perfil)

    def borrar_perfil(self, pid):
        if pid == self.pid or len(self.perfiles["lista"]) < 2:
            self.aviso(tr("Perfiles"), tr("No puedes borrar el perfil en uso ni el único perfil"), "x")
            return
        p = perfiles.buscar(self.perfiles, pid)
        if p and QMessageBox.question(
                self, tr("Borrar perfil"),
                tr("¿Borrar el perfil «{nombre}»? Se pierden su progreso, logros y notas. "
                   "Los juegos y las capturas no se borran.", nombre=p["nombre"])) == QMessageBox.StandardButton.Yes:
            perfiles.borrar(self.perfiles, pid)
            self.mostrar_perfiles()

    def find(self, gid):
        return next((g for g in self.games if g["id"] == gid), None)

    def capturas_de(self, g):
        out = []
        d = CAPTURAS_DIR / g["id"]
        if d.is_dir():
            for p in sorted(d.glob("*.png"), reverse=True):
                out.append((p, False))
        for p in reversed(steam_screenshots(steam_appid(g))):
            out.append((Path(p), True))
        return out

    def capturas_count(self):
        return {g["id"]: len(self.capturas_de(g)) + len(clips.clips_de(g["id"])) for g in self.games}

    def capturas_semana(self):
        _, lunes = semana_actual()
        corte = datetime.combine(lunes, datetime.min.time()).timestamp()
        n = 0
        for base, pat in ((CAPTURAS_DIR, "*/*.png"), (CLIPS_DIR, "*/*.mp4")):
            if base.exists():
                n += sum(1 for p in base.glob(pat) if p.stat().st_mtime >= corte)
        return n

    def push_games(self, keep_id=None):
        conteo = self.capturas_count()
        data = []
        for g in self.games:
            data.append({
                "id": g["id"], "nombre": g["nombre"], "origen": g.get("origen") or "Mis juegos",
                "portada": file_url(g.get("portada")), "fondo": file_url(g.get("fondo")),
                "favorito": bool(g.get("favorito")), "categorias": g.get("categorias", []),
                "descripcion": g.get("descripcion", ""), "genero": g.get("genero", ""),
                "tiempo": g.get("tiempo", 0), "ultima": g.get("ultima", ""),
                "estado": g.get("estado", ""), "capturas": conteo.get(g["id"], 0),
                "logros": list(self.progreso.logros_de(g["id"])),
                "notas": g.get("notas", ""), "horas_estimadas": g.get("horas_estimadas", ""),
                "video": file_url(g.get("video")) if g.get("video") and Path(g["video"]).exists() else "",
                "steam": bool(steam_appid(g)),
                "color": g.get("color", ""),
                "proton": g.get("proton", "") if self.config["protondb"] and not plataforma.WINDOWS else "",
                "descargable": bool(steam_appid(g) or g.get("portada_url") or g.get("libretro"))})
        self.shelf.js(f"window.EX && EX.juegos({json.dumps(data)}, {json.dumps(keep_id)})")

    def push_config(self):
        pistas = []
        carpeta = self.config["carpeta_musica"]
        folder = Path(carpeta).expanduser() if carpeta else None
        if folder and folder.is_dir():
            exts = (".mp3", ".ogg", ".opus", ".flac", ".wav", ".m4a")
            pistas = [file_url(str(p)) for p in sorted(folder.rglob("*")) if p.suffix.lower() in exts]
        cfg = {k: self.config[k] for k in ("tema", "ambiente", "sonidos", "musica", "ayudas_mando",
                                           "temporadas", "animacion_inicio", "videos_fondo", "vista",
                                           "tamano_texto", "contraste", "menos_movimiento", "acento_portada")}
        # el tema: material de la estantería y, si es propio, sus colores (durante la edición, el que se edita)
        definicion = temas.definicion(self.tema_vista or self.config["tema"])
        cfg["tema"], cfg["tema_def"] = definicion["material"], definicion
        cfg["igdb"] = bool(self.config["igdb_id"] and self.config["igdb_secreto"])
        cfg["volumen"] = self.config["volumen"] / 100
        cfg["pistas"] = pistas
        cfg["mando_nativo"] = self.mando.disponible
        cfg["remoto"] = {"url": self.remote_url(), "pin": self.config["remoto_pin"]} \
            if self.control_remoto_activo() else None
        cfg["estantes_auto"] = self.config["estantes_auto"]
        cfg["ligero"] = self.modo_ligero()
        if cfg["ligero"]:
            cfg["videos_fondo"] = False
        cfg["consola"] = self.consola
        cfg["sincro"] = bool(self.config_sincro())
        cfg["conectividad"] = rutas.CONECTIVIDAD
        self.shelf.js(f"window.EX && EX.ajustes({json.dumps(cfg)})")

    def push_retos(self):
        v = self.progreso.vista_retos(self.games, self.capturas_semana())
        self.shelf.js(f"window.EX && EX.retos({json.dumps(v)})")

    def push_progreso(self):
        self.shelf.js(f"window.EX && EX.progreso({json.dumps(nivel(self.progreso.xp()))})")

    def evaluate(self):
        antes = nivel(self.progreso.xp())["nivel"]
        nuevos = self.progreso.evaluar(self.games, self.capturas_count(), self.capturas_semana())
        self.push_retos()
        if not nuevos:
            return
        self.save_progress()
        despues = nivel(self.progreso.xp())["nivel"]
        subida = despues if despues > antes else 0
        for l in nuevos[:3]:
            self.remoto.evento(tr("Logro desbloqueado"), l["titulo"], "trofeo")
        if nuevos and self.config["vibracion"]:
            self.mando.vibrar(0.35, 90)
        if self.isVisible():
            self.shelf.js(f"EX.logros({json.dumps(nuevos)}, {subida})")
        else:
            self.logros_pendientes.append((nuevos, subida))
        self.push_progreso()
        self.push_games()

    # ================================================================ geometria y modos
    def apply_scale(self):
        esc = self.config["escala"] / 100
        self.shelf.setZoomFactor(esc)
        QApplication.instance().setStyleSheet(
            DIALOG_STYLE.replace("font-size: 14px", f"font-size: {round(14 * esc)}px"))
        self.layout_children()

    def layout_children(self):
        r = self.centralWidget().rect()
        self.shelf.setGeometry(r)
        top = round(TOP_NAV * self.config["escala"] / 100)
        self.browser.setGeometry(0, top, r.width(), max(0, r.height() - top))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.layout_children()

    def set_modo(self, m):
        self.modo = m
        if m == "navegador":
            self.browser.ensure_tab()
            self.browser.show()
            self.browser.raise_()
            self.browser.emitir()
            if self.browser.view():
                self.browser.view().setFocus()
        else:
            self.browser.hide()
            self.congelado = False
            self.shelf.setFocus()
        self.shelf.js(f"EX.modo({json.dumps(m)})")

    def congelar(self, si):
        """Al abrir menus o el teclado sobre el navegador se muestra una imagen fija de la
        pagina debajo, para que los paneles de la barra puedan dibujarse encima."""
        if si and self.modo == "navegador" and self.browser.isVisible():
            img = self.browser.grab().toImage()
            buf = QBuffer()
            buf.open(QIODevice.OpenModeFlag.WriteOnly)
            img.save(buf, "JPG", 72)
            data = bytes(QByteArray(buf.data()).toBase64()).decode()
            self.shelf.js(f"EX.congelar('data:image/jpeg;base64,{data}')")
            self.browser.hide()
            self.congelado = True
            self.shelf.setFocus()
        elif not si and self.congelado:
            self.congelado = False
            if self.modo == "navegador":
                self.browser.show()
                self.browser.raise_()

    def toggle_full(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def restore(self):
        if self.config["pantalla_completa"] or self.consola:
            self.showFullScreen()
        else:
            self.showNormal()
        self.raise_()
        self.activateWindow()
        (self.browser.view() if self.modo == "navegador" and self.browser.view() else self.shelf).setFocus()
        for lista, subida in self.logros_pendientes:
            self.shelf.js(f"EX.logros({json.dumps(lista)}, {subida})")
        self.logros_pendientes.clear()

    # ================================================================ mando
    def on_mando_conectado(self, nombre):
        self.mando_nombre = nombre
        self.shelf.js(f"window.EX && EX.mandoConectado({json.dumps(nombre)})")

    def on_mando(self, b):
        if b == "captura":
            self.captura()
            return
        if b == "clip":
            self.clip()
            return
        self.ultimo_mando = time.time()
        if QApplication.activeModalWidget() is not None:
            self.mando_dialogo(b)
            return
        if not self.isVisible() or QApplication.applicationState() != Qt.ApplicationState.ApplicationActive:
            return
        if self.puntero.activo and b == "a":
            self.puntero.clic(True)
            return
        if self.modo == "navegador" and not self.congelado and b == "guia":
            b = "menu"
        self.shelf.js(f"EX.mando({json.dumps(b)})")

    def on_mando_soltado(self, b):
        if b == "a" and self.puntero.arrastrando:
            self.puntero.clic(False)

    def mando_dialogo(self, b):
        """Con una ventana de diálogo abierta: el puntero hace clic y la cruceta recorre los controles."""
        K = Qt.Key
        if b == "a":
            self.puntero.clic(True)
        elif b == "b":
            self.puntero.tecla(K.Key_Escape)
        elif b == "menu":
            self.puntero.tecla(K.Key_Return)
        elif b in ("abajo", "der"):
            self.puntero.tecla(K.Key_Tab)
        elif b in ("arriba", "izq"):
            self.puntero.tecla(K.Key_Tab, Qt.KeyboardModifier.ShiftModifier)
        elif b == "x":
            self.puntero.tecla(K.Key_Space)

    def nav_mando(self, b):
        v = self.browser.view()
        if not v:
            return
        v.setFocus()
        if b in ("arriba", "abajo"):
            self.browser.scroll(-320 if b == "arriba" else 320)
        elif b in ("izq", "der", "a"):
            key = Qt.Key.Key_Return if b == "a" else Qt.Key.Key_Tab
            mods = Qt.KeyboardModifier.ShiftModifier if b == "izq" else Qt.KeyboardModifier.NoModifier
            target = v.focusProxy() or v
            for t in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
                QApplication.sendEvent(target, QKeyEvent(t, key, mods))
        elif b == "b":
            self.browser.accion("atras")
        elif b == "x":
            self.browser.accion("recargar")
        elif b in ("lb", "rb"):
            n = self.browser.count()
            if n:
                self.browser.select_tab((self.browser.currentIndex() + (1 if b == "rb" else -1)) % n)

    def on_text_field(self):
        if self.modo == "navegador" and time.time() - self.ultimo_mando < 90:
            self.shelf.js("EX.teclado('pagina')")

    # ================================================================ capturas
    def captura(self):
        g = self.partida.game if self.partida else None
        gid = g["id"] if g else "general"
        dest = CAPTURAS_DIR / gid / nombre_captura()

        def trabajo():
            p = tomar_captura(dest)
            self.capturada.emit(gid, str(p) if p else "")
        threading.Thread(target=trabajo, daemon=True).start()

    def on_captura(self, gid, ruta):
        if not ruta:
            msg = tr("No se pudo tomar la captura. Instala spectacle: {comando}", comando=plataforma.comando_instalar("spectacle"))
            if self.isVisible():
                self.aviso(tr("Captura"), msg, "camara")
            elif self.tray:
                self.tray.showMessage(rutas.NOMBRE, msg)
            return
        aviso_captura()
        g = self.find(gid)
        if self.isVisible():
            self.aviso(tr("Captura guardada"), g["nombre"] if g else tr("General"), "camara")
        self.evaluate()
        self.push_games()

    def clip(self):
        if not self.grabador.activo():
            msg = (tr("Los clips se graban solo mientras juegas.") if clips.comando_gsr() else
                   tr("Instala gpu-screen-recorder para grabar clips ({comando}).",
                      comando=plataforma.comando_instalar("gpu-screen-recorder")))
            if self.isVisible():
                self.aviso(tr("Clip"), msg, "video")
            return
        gid = self.grabador.gid

        def trabajo():
            p = self.grabador.guardar()
            self.clip_guardado.emit(gid or "general", str(p) if p else "")
        threading.Thread(target=trabajo, daemon=True).start()

    def on_clip(self, gid, ruta):
        if not ruta:
            return
        aviso_captura()
        self.limpiar_clips()
        if self.isVisible():
            self.aviso(tr("Clip guardado"), tr("Los últimos segundos están en la galería"), "video")
        self.evaluate()
        self.push_games()

    def limpiar_clips(self):
        n, liberado = clips.limpiar(self.config["clips_dias"], self.config["clips_limite_gb"])
        if n and self.isVisible():
            self.aviso(tr("Clips antiguos borrados"),
                       tr("Clips: {n} · {mb} MB liberados", n=n, mb=f"{liberado / 1024 ** 2:.0f}"), "basura")

    def subir_youtube(self, ruta):
        """Abre la página de subida de YouTube en el navegador integrado; al pulsar
        «Seleccionar archivos» el clip se adjunta solo. Así el video puede ser público."""
        self.browser.subida = ruta
        self.shelf.js("EX.cerrarVistas()")
        self.set_modo("navegador")
        self.browser.new_tab("https://www.youtube.com/upload")
        self.aviso(tr("Subir a YouTube"), tr("Pulsa «Seleccionar archivos»: el clip se adjunta solo"), "subir")

    def captura_accion(self, accion, ruta, gid):
        g = self.find(gid)
        p = Path(ruta)
        if accion == "favclip":
            clips.marcar(p, fav=not clips.info(p).get("fav"))
            self.pedir("galeria", gid)
            return
        if accion == "youtube":
            self.subir_youtube(ruta)
            return
        if accion == "subido":
            clips.marcar(p, subido=True)
            clips.borrar(p)
            self.push_games(gid)
            self.pedir("galeria", gid)
            self.aviso(tr("Clip subido"), tr("Se borró la copia local"), "check")
            return
        if accion == "borrar" and CLIPS_DIR in p.parents:
            clips.borrar(p)
            self.push_games(gid)
            self.pedir("galeria", gid)
            return
        if accion == "fondo" and g:
            g["fondo"] = ruta
            self.save()
            self.push_games(gid)
            self.aviso(tr("Fondo cambiado"), tr("La captura es el nuevo fondo del juego"), "imagen")
        elif accion == "reproductor":
            plataforma.abrir(p)
        elif accion == "carpeta":
            plataforma.abrir(p.parent)
        elif accion == "borrar" and CAPTURAS_DIR in p.parents and p.exists():
            p.unlink()
            self.push_games(gid)
            self.pedir("galeria", gid)

    # ================================================================ vistas
    def pedir(self, tipo, gid):
        conteo = self.capturas_count()
        if tipo == "retos":
            self.shelf.js("EX.cerrarVistas()")
            v = self.progreso.vista_retos(self.games, self.capturas_semana())
            self.shelf.js(f"EX.vista('retos', {json.dumps(v)})")
            return
        if tipo == "ajustes":
            self.abrir_ajustes(gid)
            return
        if tipo == "ficha":
            self.vista_ficha(gid)
            return
        if tipo == "asistente":
            self.abrir_asistente()
            return
        if tipo == "resumen":
            self.vista_resumen(gid or None)
            return
        if tipo == "guardados":
            self.vista_guardados(gid)
            return
        if tipo == "deseos":
            self.vista_deseos()
            return
        if tipo == "remoto":
            if not self.control_remoto_activo():
                self.aviso(tr("Control remoto"), tr("Actívalo en Ajustes > Control remoto"), "movil")
                return
            url = self.remote_url()
            d = {"url": url, "pin": self.config["remoto_pin"],
                 "qr": qr_svg(url, color="#1a1208", fondo="#ffffff")}
            self.shelf.js("EX.cerrarVistas()")
            self.shelf.js(f"EX.vista('remoto', {json.dumps(d)})")
            return
        if tipo == "estadisticas":
            d = self.progreso.estadisticas(self.games, conteo)
            for t in d["top"]:
                t["portada"] = file_url(self.find(t["id"]).get("portada"))
            self.shelf.js(f"EX.vista('estadisticas', {json.dumps(d)})")
        elif tipo == "logros":
            d = self.progreso.vista_logros(self.games, conteo, gid or None)
            g = self.find(gid)
            d["juego_nombre"] = g["nombre"] if g else ""
            d["n_juego"] = len(LOGROS_JUEGO)
            self.shelf.js("EX.cerrarVistas()")
            self.shelf.js(f"EX.vista('logros', {json.dumps(d)})")
            if g:
                self.logros_externos(g)
        elif tipo == "galeria":
            g = self.find(gid)
            if not g:
                return
            caps = []
            for p, steam in self.capturas_de(g):
                try:
                    f = datetime.strptime(p.stem[:15], "%Y%m%d-%H%M%S")
                except ValueError:
                    f = datetime.fromtimestamp(p.stat().st_mtime)
                meses = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
                caps.append({"url": file_url(str(p)), "ruta": str(p), "steam": steam,
                             "fecha": f"{f.day} {meses[f.month - 1]} {f.year} · {f:%H:%M}"})
            meses = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
            vids = []
            for p in clips.clips_de(gid):
                f = datetime.fromtimestamp(p.stat().st_mtime)
                inf = clips.info(p)
                thumb = p.with_suffix(".jpg")
                vids.append({"url": file_url(str(p)), "ruta": str(p), "video": True,
                             "poster": file_url(str(thumb)) if thumb.exists() else "",
                             "fav": bool(inf.get("fav")),
                             "fecha": f"{f.day} {meses[f.month - 1]} {f.year} · {f:%H:%M}"})
            caps = vids + caps
            d = {"gid": gid, "nombre": g["nombre"], "capturas": caps, "clips_dias": self.config["clips_dias"],
                 "combo": tr(COMBOS.get(self.config["combo_captura"], "")),
                 "combo_clip": tr(COMBOS.get(self.config["combo_clip"], ""))}
            self.shelf.js("EX.cerrarVistas()")
            self.shelf.js(f"EX.vista('galeria', {json.dumps(d)})")

    # ================================================================ jugar
    def remote_play(self, gid):
        if self.partida or not self.find(gid):
            return
        if not self.isVisible():
            self.restore()
        self.set_modo("estanteria")
        self.shelf.js(f"EX.lanzarId({json.dumps(gid)})")

    def play(self, gid):
        g = self.find(gid)
        if not g:
            return
        if self.partida:
            self.carga("fallo", tr("Ya hay un juego en curso."))
            return
        if not self.puede_jugar():
            return
        self.respaldar(g, "antes de jugar")
        before = {p[0] for p in scan_processes()}
        try:
            args, env = construir(g)
            cwd = os.path.expanduser(g.get("carpeta") or "") or None
            if cwd and not os.path.isdir(cwd):
                cwd = None
            proc = plataforma.lanzar(args, cwd=cwd, env=env)
        except (OSError, ValueError) as e:
            self.carga("fallo", tr("No se pudo abrir: {error}", error=e))
            return
        self.partida = Partida(g, proc, before)
        app = {"steam": "Steam", "lutris": "Lutris", "heroic": "Heroic"}.get(self.partida.tipo)
        self.carga("estado", tr("Esperando a {app}…", app=app) if app else tr("Iniciando…"))
        self.watch_timer.start(1000)

    def on_app_state(self, state):
        p = self.partida
        if p and p.estado == "abriendo" and state != Qt.ApplicationState.ApplicationActive:
            p.foco_perdido = True

    def watch_tick(self):
        p = self.partida
        if not p:
            self.watch_timer.stop()
            return
        now = time.time()
        alive = p.vivo(scan_processes())
        if p.estado == "esperando":
            if alive:
                p.estado = "abriendo"
                p.t_det = now
                p.inicio = datetime.now()
                p.activo_al_detectar = QApplication.applicationState() == \
                    Qt.ApplicationState.ApplicationActive
                self.carga("estado", tr("Esperando a que se abra la ventana del juego…"))
            elif now - p.t0 > 180:
                self.end_game(fallo=tr("No se detectó el juego. Si termina de abrirse, "
                                       "Estante X no volverá solo al cerrarlo."))
            return
        if not alive:
            p.perdidas += 1
            if p.perdidas >= 3:
                if p.estado == "abriendo" and now - p.t_det < 10:
                    self.end_game(fallo=tr("El juego se cerró al iniciar."))
                else:
                    self.end_game()
            return
        p.perdidas = 0
        if p.estado == "abriendo":
            listo = (p.foco_perdido or (not p.activo_al_detectar and now - p.t_det > 8)
                     or now - p.t_det > 45)
            if listo:
                p.estado = "jugando"
                self.remoto.cambio()
                self.discord_jugando(p.game, time.time())
                if self.config["vibracion"]:
                    self.mando.vibrar(0.6, 180)
                if self.config["clips"]:
                    self.grabador.iniciar(p.game["id"], self.config["clips_segundos"])
                self.shelf.js("EX.modoJuego(true)")
                if self.config["minimizar_al_jugar"]:
                    self.oculto_por_juego = True
                    self.hide()
                else:
                    self.carga("estado", tr("Jugando. Estante X vuelve al cerrar el juego."))
        if p.estado == "jugando":
            self.vigilar_limite(p)

    def end_game(self, fallo=None):
        p = self.partida
        self.partida = None
        self.watch_timer.stop()
        self.grabador.detener()
        self.remoto.cambio()
        self.discord_fin()
        if p and not fallo and p.t_det:
            g = self.find(p.game["id"])
            dur = max(0, time.time() - p.t_det - 3)
            if g:
                g["tiempo"] = int(g.get("tiempo", 0) + dur)
                g["ultima"] = datetime.now().isoformat(timespec="seconds")
                if g.get("estado", "") in ("", "pendiente"):
                    if g.get("estado") == "pendiente":
                        self.progreso.estado_previo[g["id"]] = "pendiente"
                    g["estado"] = "jugando"
                self.progreso.registrar(g["id"], p.inicio, dur)
                self.save()
                self.save_progress()
                self.respaldar(g, "después de jugar")
                QTimer.singleShot(5000, self.sincronizar)
        if self.oculto_por_juego:
            self.oculto_por_juego = False
            self.restore()
        if fallo:
            self.carga("fallo", fallo)
        else:
            self.shelf.js("EX.modoJuego(false)")
        if p:
            self.push_games(p.game["id"])
            QTimer.singleShot(900, self.evaluate)

    def cerrar_juego(self):
        """Termina el juego en curso (SIGTERM y, si sigue abierto, SIGKILL a los 6 segundos)."""
        p = self.partida
        if not p:
            return
        procs = scan_processes()
        if p.appid:
            tag = f"AppId={p.appid}"
            pids = [pid for pid, args, _, _ in procs if any(tag in a for a in args)]
        elif p.tipo == "heroic" and p.seguir:
            pids = [pid for pid, args, _, comm in procs
                    if f"/{p.seguir}/" in " ".join(args).replace("\\", "/").lower()]
        elif p.tipo == "lutris":
            pids = [pid for pid, args, _, _ in procs
                    if pid not in p.before and any("lutris-wrapper" in a for a in args[:2])]
        else:
            pids = [pid for pid, _, sid, comm in procs if sid == p.proc.pid]
        hijos = {pid for pid, _, _, _ in procs}

        def senal(sig):
            for pid in pids:
                try:
                    if pid in hijos:
                        os.kill(pid, sig)
                except OSError:
                    pass
        senal(15)
        QTimer.singleShot(6000, lambda: senal(9))

    def cancel_wait(self):
        if self.partida and self.partida.estado != "jugando":
            self.partida = None
            self.watch_timer.stop()
        self.shelf.js("carga.fin()")

    def on_instancia(self):
        con = self.servidor.nextPendingConnection()
        if not con:
            return
        con.waitForReadyRead(1000)
        msg = bytes(con.readAll()).decode("utf-8", "ignore").strip()
        con.disconnectFromServer()
        if msg.startswith("jugar "):
            self.remote_play(msg[6:].strip())
        elif msg == "mostrar":
            self.restore()

    # ================================================================ avisos
    def aviso(self, titulo, texto, icono="check"):
        if getattr(self, "remoto", None):
            self.remoto.evento(titulo, str(texto), icono)
        self.shelf.js(f"EX.aviso({json.dumps(titulo)}, {json.dumps(str(texto))}, {json.dumps(icono)})")

    def carga(self, que, texto):
        self.shelf.js(f"carga.{que}({json.dumps(texto)})")

    # ================================================================ en segundo plano
    def en_fondo(self, fn, al_listo, titulo="Estante X"):
        def correr():
            try:
                r = fn()
                self.en_principal.emit(lambda: al_listo(r))
            except Exception as e:      # noqa: BLE001  (errores de red o de herramientas externas)
                msg = str(e) or e.__class__.__name__
                self.en_principal.emit(lambda: self.aviso(titulo, msg[:180], "x"))
        threading.Thread(target=correr, daemon=True).start()

    # ================================================================ notas, duración y videos
    def guardar_campo(self, campo, gid, texto):
        g = self.find(gid)
        if not g:
            return
        texto = texto.strip()
        if campo == "nota":
            g["notas"] = texto
        elif campo == "horas":
            g["horas_estimadas"] = texto
        elif campo == "video":
            if texto:
                self.bajar_video(g, url=texto)
            return
        self.save()
        self.push_games(gid)

    def bajar_video(self, g, url=None):
        gid = g["id"]
        titulo = tr("Video de fondo")
        self.aviso(titulo, tr("Descargando en segundo plano…"), "video")

        def listo(ruta):
            g["video"] = ruta
            self.save()
            self.push_games(gid)
            self.aviso(titulo, tr("{nombre}: listo", nombre=g["nombre"]), "video")
        if url:
            self.en_fondo(lambda: externos.video_url(url, gid), listo, titulo)
        else:
            self.en_fondo(lambda: externos.video_steam(steam_appid(g), gid), listo, titulo)

    def accion_juego(self, accion, gid):
        g = self.find(gid)
        if not g:
            return
        if accion == "hltb":
            self.set_modo("navegador")
            self.browser.new_tab("https://howlongtobeat.com/?q=" + QUrl.toPercentEncoding(g["nombre"]).data().decode())
        elif accion == "igdb":
            if not (self.config["igdb_id"] and self.config["igdb_secreto"]):
                self.aviso(tr("Duración"), tr("Carga tus credenciales de IGDB en Ajustes > Cuentas"), "reloj")
                return

            def listo(h):
                if not h:
                    self.aviso(tr("Duración"), tr("IGDB no tiene datos de este juego"), "reloj")
                    return
                g["horas_estimadas"] = h
                self.save()
                self.push_games(gid)
                self.aviso(tr("Duración"), tr("{nombre}: {horas} h", nombre=g["nombre"], horas=h), "reloj")
            self.en_fondo(lambda: externos.duracion_igdb(g["nombre"], self.config["igdb_id"],
                                                         self.config["igdb_secreto"]), listo, tr("Duración"))
        elif accion == "trailer":
            self.bajar_video(g)
        elif accion == "video_archivo":
            ruta, _ = QFileDialog.getOpenFileName(self, tr("Elegir video"), str(Path.home()),
                                                  tr("Videos") + " (*.mp4 *.webm *.mkv *.mov)")
            if ruta:
                g["video"] = ruta
                self.save()
                self.push_games(gid)
        elif accion == "video_quitar":
            v = g.pop("video", "")
            if v and externos.VIDEOS_DIR in Path(v).parents:
                Path(v).unlink(missing_ok=True)
            self.save()
            self.push_games(gid)

    def logros_externos(self, g):
        """Completa la vista de logros con los de Steam o RetroAchievements, si hay cuenta."""
        appid = steam_appid(g)
        c = self.config
        if appid and c["steam_api_key"]:
            sid = c["steam_id"] or externos.steamid_local()
            if not sid:
                return
            self.en_fondo(lambda: externos.logros_steam(appid, c["steam_api_key"], sid),
                          lambda l: self.shelf.js(f"EX.logrosExternos('Steam', {json.dumps(l)})"), tr("Logros de Steam"))
        elif g.get("libretro") and c["ra_usuario"] and c["ra_clave"]:
            def pedir():
                r = externos.ra_buscar(g["nombre"], c["ra_usuario"], c["ra_clave"])
                return externos.logros_ra(r["GameID"], c["ra_usuario"], c["ra_clave"]) if r else None
            self.en_fondo(pedir, lambda l: l is not None and self.shelf.js(
                f"EX.logrosExternos('RetroAchievements', {json.dumps(l)})"), "RetroAchievements")

    # ================================================================ juegos nuevos
    def detectar_nuevos(self):
        if not self.config["detectar_nuevos"] or self.partida:
            return

        def listo(lista):
            self.nuevos = lista
            comandos = {g["comando"] for g in lista}
            nuevos_de_verdad = comandos - self.nuevos_avisados
            self.shelf.js(f"window.EX && EX.hayNuevos({len(lista)})")
            if nuevos_de_verdad and self.isVisible():
                n = len(lista)
                self.aviso(tr("Juegos nuevos"), tr("Sin agregar: {n} · míralos en el menú +", n=n), "caja")
            self.nuevos_avisados |= comandos
        self.en_fondo(lambda: nuevos.detectar(self.games, self.config), listo, tr("Juegos nuevos"))

    def ver_nuevos(self):
        lista = [{"comando": g["comando"], "nombre": g["nombre"], "origen": g.get("origen", ""),
                  "portada": file_url(g.get("portada"))} for g in self.nuevos]
        self.shelf.js("EX.cerrarVistas()")
        self.shelf.js(f"EX.vista('nuevos', {json.dumps(lista)})")

    def agregar_nuevos(self, comandos):
        elegidos = [g for g in self.nuevos if g["comando"] in comandos]
        for g in elegidos:
            g["id"] = uuid.uuid4().hex
            g.setdefault("categorias", [])
            self.queue_art(g)
            self.games.append(g)
        self.nuevos = [g for g in self.nuevos if g["comando"] not in comandos]
        self.save()
        self.push_games(elegidos[-1]["id"] if elegidos else None)
        self.shelf.js(f"window.EX && EX.hayNuevos({len(self.nuevos)})")
        self.evaluate()

    def ignorar_nuevos(self, comandos):
        self.config["ignorados"] = sorted(set(self.config["ignorados"]) | set(comandos))
        self.save_config()
        self.nuevos = [g for g in self.nuevos if g["comando"] not in comandos]
        self.shelf.js(f"window.EX && EX.hayNuevos({len(self.nuevos)})")

    # ================================================================ streaming
    def sync_sunshine(self, avisar=False):
        if not rutas.CONECTIVIDAD:
            return
        if not streaming.instalado():
            if avisar:
                self.aviso(tr("Sunshine"), tr("Sunshine no está instalado. Mira Ajustes > Streaming"), "movil")
            return
        try:
            n, reinicio = streaming.sincronizar(self.games, rutas.ICONO)
        except OSError as e:
            if avisar:
                self.aviso(tr("Sunshine"), str(e), "x")
            return
        if avisar:
            extra = tr("Sunshine se reinició para cargarlos.") if reinicio else tr("Inicia Sunshine para verlos en Moonlight.")
            self.aviso(tr("Biblioteca enviada a Sunshine"), tr("Juegos: {n}.", n=n) + " " + extra, "movil")

    # ================================================================ catalogo
    def add_game(self):
        """Crea un juego en blanco y abre el editor; si se sale sin comando, no se guarda."""
        g = {"id": uuid.uuid4().hex, "nombre": tr("Juego nuevo"), "comando": "", "categorias": []}
        self.games.append(g)
        self.juego_nuevo = g["id"]
        self.save()
        self.push_games(g["id"])
        self.abrir_editor(g["id"])

    def edit_game(self, gid, pestana=0):
        secciones = ["general", "rendimiento", "imagenes"]
        self.abrir_editor(gid, secciones[pestana] if isinstance(pestana, int) and 0 <= pestana < 3 else "")

    def _track_state(self, g, nuevo):
        prev = g.get("estado", "")
        if nuevo == "completado" and prev != "completado":
            self.progreso.completado(g["id"])
        if nuevo == "completado" and prev in ("pendiente", "abandonado"):
            self.progreso.estado_previo[g["id"]] = prev

    def set_estado(self, gid, est):
        g = self.find(gid)
        if g:
            self._track_state(g, est)
            g["estado"] = est
            self.save()
            self.save_progress()
            self.push_games(gid)
            self.evaluate()

    def categories(self):
        return sorted({c for g in self.games for c in g.get("categorias", [])}, key=str.lower)

    def delete_game(self, gid):
        g = self.find(gid)
        if g:
            self.games.remove(g)
            self.save()
            self.push_games()

    def toggle_fav(self, gid):
        g = self.find(gid)
        if g:
            g["favorito"] = not g.get("favorito")
            self.save()
            self.push_games(gid)

    def toggle_cat(self, gid, cat):
        g = self.find(gid)
        cats = g.setdefault("categorias", [])
        cats.remove(cat) if cat in cats else cats.append(cat)
        self.save()
        self.push_games(gid)

    def new_cat(self, gid):
        name, ok = QInputDialog.getText(self, tr("Nueva categoría"), tr("Nombre de la categoría:"))
        name = name.strip()
        g = self.find(gid)
        if ok and name and g:
            if name not in g.setdefault("categorias", []):
                g["categorias"].append(name)
            self.save()
            self.push_games(gid)

    def do_import(self, origen):
        if origen == "roms":
            d = RomsDialog(self)
            if not d.exec():
                return
            found = import_roms(d.carpeta.text(), d.sistema.currentText(), d.plantilla.text())
            nombre = d.sistema.currentText()
            carpetas = [c for c in self.config["carpetas_roms"] if c["carpeta"] != d.carpeta.text()]
            carpetas.append({"carpeta": d.carpeta.text(), "sistema": nombre, "plantilla": d.plantilla.text()})
            self.config["carpetas_roms"] = carpetas
            self.save_config()
        else:
            fn = {"steam": import_steam, "lutris": import_lutris, "heroic": import_heroic}[origen]
            nombre = {"steam": "Steam", "lutris": "Lutris", "heroic": "Heroic"}[origen]
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                found = fn()
            finally:
                QApplication.restoreOverrideCursor()
        known = {g["comando"] for g in self.games}
        new = [g for g in found if g["comando"] not in known]
        for g in new:
            g["id"] = uuid.uuid4().hex
            g.setdefault("categorias", [])
            self.queue_art(g)
        self.games.extend(new)
        self.save()
        self.push_games()
        if found:
            extra = " " + tr("Las portadas y descripciones se descargan en segundo plano.") if new else ""
            self.aviso(tr("Importar desde {origen}", origen=nombre),
                       tr("Encontrados: {total} · nuevos: {nuevos}.", total=len(found), nuevos=len(new)) + extra, "caja")
        else:
            self.aviso(tr("Importar desde {origen}", origen=nombre), tr("No se encontraron juegos."), "caja")
        self.evaluate()

    # ================================================================ arte
    def queue_art(self, g, force=False):
        if not g:
            return
        appid = steam_appid(g)
        if appid and (force or not g.get("datos_steam")):
            self.descargas.pedir(g["id"], "steam", appid)
        elif (g.get("portada_url") or g.get("fondo_url")) and (force or not g.get("datos_arte")):
            self.descargas.pedir(g["id"], "urls", g.get("portada_url", ""), g.get("fondo_url", ""))
        elif g.get("libretro") and (force or not g.get("datos_arte")):
            self.descargas.pedir(g["id"], "libretro", *g["libretro"])

    def on_art(self, gid, res):
        g = self.find(gid)
        if not g:
            return
        for k in ("datos_steam", "datos_arte"):
            if k in res:
                g[k] = True
        for k in ("descripcion", "genero", "fondo"):
            if res.get(k) and not g.get(k):
                g[k] = res[k]
        if res.get("portada_descargada") and not (g.get("portada") and Path(g["portada"]).exists()):
            g["portada"] = res["portada_descargada"]
        self.save()
        self.push_games()

    # ================================================================ ajustes y sistema
    def remote_url(self):
        return f"http://{ip_local()}:{self.config['remoto_puerto']}"

    def control_remoto_activo(self):
        return self.remoto.activo() and self.config["remoto"]

    def apply_remote(self):
        if not rutas.CONECTIVIDAD:
            self.remoto.detener()
            return
        sincronia = self.config_sincro()
        if self.config["remoto"] or sincronia:
            if self.config["remoto"] and not self.config["remoto_pin"]:
                self.config["remoto_pin"] = nuevo_pin()
                self.save_config()
            try:
                self.remoto.iniciar(self.config["remoto_puerto"], self.config["remoto_pin"],
                                    control=self.config["remoto"], sincro=sincronia,
                                    equipo=self.config["equipo_id"])
            except OSError as e:
                msg = tr("No se pudo abrir el puerto: {error}", error=e)
                QTimer.singleShot(2500, lambda: self.aviso(tr("Control remoto"), msg, "movil"))
        else:
            self.remoto.detener()

    def open_settings(self):
        self.abrir_ajustes()

    def energia(self, a):
        if a == "salir":
            self.close()
        else:
            plataforma.energia(a)

    def respaldo(self, a):
        if a == "crear":
            dest = Path.home() / f"EstanteX-respaldo-{datetime.now():%Y%m%d-%H%M}.zip"
            with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
                for f in (GAMES_FILE, CONFIG_FILE, perfiles.PERFILES_FILE):
                    if f.exists():
                        z.write(f, f"config/{f.name}")
                if perfiles.PERFILES_DIR.exists():
                    for p in perfiles.PERFILES_DIR.rglob("*.json"):
                        z.write(p, f"config/perfiles/{p.relative_to(perfiles.PERFILES_DIR)}")
                if CAPTURAS_DIR.exists():
                    for p in CAPTURAS_DIR.rglob("*"):
                        if p.is_file():
                            z.write(p, f"capturas/{p.relative_to(CAPTURAS_DIR)}")
            self.aviso(tr("Copia de seguridad creada"), str(dest), "respaldo")
            return
        path, _ = QFileDialog.getOpenFileName(self, tr("Restaurar copia de seguridad"), str(Path.home()),
                                              tr("Copias de Estante X") + " (*.zip)")
        if not path or QMessageBox.question(
                self, tr("Restaurar copia"),
                tr("Se reemplazarán el catálogo, los ajustes y el progreso actuales "
                   "(se guarda una copia de lo actual en ~/.config/estante-x/antes-de-restaurar).\n\n¿Continuar?")
        ) != QMessageBox.StandardButton.Yes:
            return
        previo = CONF_DIR / "antes-de-restaurar"
        previo.mkdir(parents=True, exist_ok=True)
        for f in (GAMES_FILE, CONFIG_FILE, perfiles.PERFILES_FILE):
            if f.exists():
                shutil.copy2(f, previo / f.name)
        if perfiles.PERFILES_DIR.exists():
            shutil.copytree(perfiles.PERFILES_DIR, previo / "perfiles", dirs_exist_ok=True)
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if ".." in n or n.startswith("/"):
                    continue
                if n.startswith("config/") and not n.endswith("/"):
                    dest = CONF_DIR / n.split("/", 1)[1]
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(z.read(n))
                elif n.startswith("capturas/") and not n.endswith("/"):
                    dest = CAPTURAS_DIR / n.split("/", 1)[1]
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(z.read(n))
        self.perfiles = perfiles.cargar()
        if not perfiles.buscar(self.perfiles, self.pid):
            self.pid = self.perfiles["lista"][0]["id"]
        # una copia anterior a los perfiles trae el progreso y los datos personales sueltos:
        # pasan al perfil actual
        viejo = CONF_DIR / "progreso.json"
        if viejo.exists():
            shutil.move(str(viejo), self.dir_perfil() / "progreso.json")
        catalogo, personal = perfiles.separar(load_json(GAMES_FILE, []))
        if personal:
            save_json(GAMES_FILE, catalogo)
            save_json(self.dir_perfil() / "personal.json", personal)
        self.load_config()
        self.load_data()
        self.apply_scale()
        self.push_config()
        self.push_games()
        self.push_progreso()
        self.aviso(tr("Copia restaurada"), tr("Catálogo, ajustes y progreso recuperados"), "respaldo")

    def actualizar(self):
        if not (PROYECTO_DIR / ".git").exists():
            msg = tr("Estante X se instaló como paquete. Actualízalo con el gestor de paquetes de tu "
                     "sistema o con el instalador nuevo de la página de versiones de GitHub.") \
                if str(PROYECTO_DIR).startswith(("/usr", "/app")) or plataforma.EMPAQUETADO \
                else tr("Esta copia no viene de git. Descarga la última versión del repositorio.")
            self.aviso(tr("Actualizar"), msg, "actualizar")
            return
        self.aviso(tr("Actualizar"), tr("Buscando la última versión…"), "actualizar")

        def trabajo():
            try:
                r = subprocess.run(["git", "-C", str(PROYECTO_DIR), "pull", "--ff-only"],
                                   capture_output=True, text=True, timeout=120)
                self.actualizado.emit(r.returncode, (r.stdout + r.stderr).strip())
            except (OSError, subprocess.SubprocessError) as e:
                self.actualizado.emit(1, str(e))
        threading.Thread(target=trabajo, daemon=True).start()

    def on_actualizado(self, code, salida):
        if code != 0:
            self.aviso(tr("No se pudo actualizar"), salida[-160:], "x")
        elif "Already up to date" in salida or "Ya está actualizado" in salida:
            self.aviso(tr("Actualizar"), tr("Ya tienes la última versión."), "check")
        elif QMessageBox.question(self, tr("Estante X actualizado"),
                                  tr("Hay una versión nueva instalada. ¿Reiniciar Estante X ahora?")) \
                == QMessageBox.StandardButton.Yes:
            env = dict(os.environ, PYTHONPATH=str(PROYECTO_DIR))
            plataforma.lanzar([sys.executable, "-m", "estante_x"], env=env)
            self.close()

    def closeEvent(self, event):
        if self.tray:
            self.tray.hide()
        self.remoto.detener()
        self.grabador.detener()
        self.servidor.close()
        self.browser.liberar()
        QApplication.processEvents()
        super().closeEvent(event)
        QApplication.instance().quit()
