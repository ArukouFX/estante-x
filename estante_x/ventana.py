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

from PyQt6.QtCore import (QBuffer, QByteArray, QEvent, QIODevice, QObject, Qt, QTimer, QUrl,
                          pyqtSignal, pyqtSlot)
from PyQt6.QtGui import QColor, QIcon, QKeyEvent, QKeySequence, QShortcut
from PyQt6.QtWebChannel import QWebChannel
from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import (QApplication, QFileDialog, QInputDialog, QMainWindow, QMenu,
                             QMessageBox, QSystemTrayIcon, QWidget)

from . import rutas
from .arte import Descargas
from .dialogos import STYLE as DIALOG_STYLE
from .dialogos import GameDialog, RomsDialog, SettingsDialog
from .importadores import (import_heroic, import_lutris, import_roms, import_steam,
                           steam_screenshots)
from .mando import COMBOS, Mando, aviso_captura, nombre_captura, tomar_captura
from .navegador import Browser
from .partidas import Partida, construir, scan_processes, steam_appid
from .progreso import LOGROS_JUEGO, Progreso, nivel
from .remoto import Remoto, ip_local, nuevo_pin
from .rutas import (CAPTURAS_DIR, CONF_DIR, CONFIG_FILE, DEFAULT_CONFIG, GAMES_FILE,
                    PROGRESO_FILE, PROYECTO_DIR, WEB_DIR, load_json, save_json)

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
        self.w.shelf.js(f"EX.mandoConectado({json.dumps(self.w.mando_nombre)})")
        QTimer.singleShot(1500, self.w.evaluate)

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
        save_json(CONFIG_FILE, self.w.config)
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


class Ventana(QMainWindow):
    capturada = pyqtSignal(str, str)
    actualizado = pyqtSignal(int, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle(rutas.NOMBRE)
        self.setWindowIcon(QIcon.fromTheme("applications-games"))
        self.migrado = rutas.migrar_desde_mi_launcher()
        self.config = {**DEFAULT_CONFIG, **load_json(CONFIG_FILE, {})}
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
            m = QMenu()
            m.addAction("Mostrar Estante X", self.restore)
            m.addAction("Tomar captura", self.captura)
            m.addAction("Cerrar Estante X", self.close)
            self.tray.setContextMenu(m)
            self.tray.activated.connect(lambda r: r == QSystemTrayIcon.ActivationReason.Trigger
                                        and self.restore())
            self.tray.setToolTip(rutas.NOMBRE)
            self.tray.show()

        self.descargas = Descargas(self)
        self.descargas.listo.connect(self.on_art)
        for g in self.games:
            self.queue_art(g)

        self.mando = Mando(self, self.config["combo_captura"])
        self.mando.boton.connect(self.on_mando)
        self.mando.conectado.connect(self.on_mando_conectado)
        self.capturada.connect(self.on_captura)
        self.actualizado.connect(self.on_actualizado)

        self.remoto = Remoto(self, lambda: (self.games, self.partida.game["nombre"]
                                            if self.partida and self.partida.estado == "jugando" else None))
        self.remoto.jugar.connect(self.remote_play)
        self.remoto.captura.connect(self.captura)
        self.apply_remote()

        self.watch_timer = QTimer(self)
        self.watch_timer.timeout.connect(self.watch_tick)
        QApplication.instance().applicationStateChanged.connect(self.on_app_state)

    # ================================================================ datos
    def load_data(self):
        self.games = load_json(GAMES_FILE, [])
        for g in self.games:
            g.setdefault("id", uuid.uuid4().hex)
            g.setdefault("categorias", [])
        self.progreso = Progreso(load_json(PROGRESO_FILE, {}))

    def save(self):
        save_json(GAMES_FILE, self.games)
        self.remoto.cambio()

    def save_progress(self):
        save_json(PROGRESO_FILE, self.progreso.to_json())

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
        return {g["id"]: len(self.capturas_de(g)) for g in self.games}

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
                "descargable": bool(steam_appid(g) or g.get("portada_url") or g.get("libretro"))})
        self.shelf.js(f"window.EX && EX.juegos({json.dumps(data)}, {json.dumps(keep_id)})")

    def push_config(self):
        pistas = []
        carpeta = self.config["carpeta_musica"]
        folder = Path(carpeta).expanduser() if carpeta else None
        if folder and folder.is_dir():
            exts = (".mp3", ".ogg", ".opus", ".flac", ".wav", ".m4a")
            pistas = [file_url(str(p)) for p in sorted(folder.rglob("*")) if p.suffix.lower() in exts]
        cfg = {k: self.config[k] for k in ("tema", "ambiente", "sonidos", "musica", "ayudas_mando")}
        cfg["volumen"] = self.config["volumen"] / 100
        cfg["pistas"] = pistas
        cfg["mando_nativo"] = self.mando.disponible
        cfg["remoto"] = {"url": self.remote_url(), "pin": self.config["remoto_pin"]} \
            if self.remoto.activo() else None
        self.shelf.js(f"window.EX && EX.ajustes({json.dumps(cfg)})")

    def push_progreso(self):
        self.shelf.js(f"window.EX && EX.progreso({json.dumps(nivel(self.progreso.xp()))})")

    def evaluate(self):
        antes = nivel(self.progreso.xp())["nivel"]
        nuevos = self.progreso.evaluar(self.games, self.capturas_count())
        if not nuevos:
            return
        self.save_progress()
        despues = nivel(self.progreso.xp())["nivel"]
        subida = despues if despues > antes else 0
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
        if self.config["pantalla_completa"]:
            self.showFullScreen()
        else:
            self.showNormal()
        self.raise_()
        self.activateWindow()
        (self.browser.view() if self.modo == "navegador" and self.browser.view() else self.shelf).setFocus()
        for nuevos, subida in self.logros_pendientes:
            self.shelf.js(f"EX.logros({json.dumps(nuevos)}, {subida})")
        self.logros_pendientes.clear()

    # ================================================================ mando
    def on_mando_conectado(self, nombre):
        self.mando_nombre = nombre
        self.shelf.js(f"window.EX && EX.mandoConectado({json.dumps(nombre)})")

    def on_mando(self, b):
        if b == "captura":
            self.captura()
            return
        self.ultimo_mando = time.time()
        if not self.isVisible() or QApplication.applicationState() != Qt.ApplicationState.ApplicationActive:
            return
        if self.modo == "navegador" and not self.congelado and b == "guia":
            b = "menu"
        self.shelf.js(f"EX.mando({json.dumps(b)})")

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
            msg = "No se pudo tomar la captura. Instala spectacle: sudo pacman -S spectacle"
            if self.isVisible():
                self.shelf.js(f"EX.aviso('Captura', {json.dumps(msg)}, 'camara')")
            elif self.tray:
                self.tray.showMessage(rutas.NOMBRE, msg)
            return
        aviso_captura()
        g = self.find(gid)
        if self.isVisible():
            self.shelf.js(f"EX.aviso('Captura guardada', {json.dumps(g['nombre'] if g else 'General')}, 'camara')")
        self.evaluate()
        self.push_games()

    def captura_accion(self, accion, ruta, gid):
        g = self.find(gid)
        p = Path(ruta)
        if accion == "fondo" and g:
            g["fondo"] = ruta
            self.save()
            self.push_games(gid)
            self.shelf.js("EX.aviso('Fondo cambiado', 'La captura es el nuevo fondo del juego', 'imagen')")
        elif accion == "carpeta":
            subprocess.Popen(["xdg-open", str(p.parent)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif accion == "borrar" and CAPTURAS_DIR in p.parents and p.exists():
            p.unlink()
            self.push_games(gid)
            self.pedir("galeria", gid)

    # ================================================================ vistas
    def pedir(self, tipo, gid):
        conteo = self.capturas_count()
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
            d = {"gid": gid, "nombre": g["nombre"], "capturas": caps,
                 "combo": COMBOS.get(self.config["combo_captura"], "")}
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
            self.shelf.js("carga.fallo('Ya hay un juego en curso.')")
            return
        before = {p[0] for p in scan_processes()}
        try:
            args, env = construir(g)
            cwd = os.path.expanduser(g.get("carpeta") or "") or None
            if cwd and not os.path.isdir(cwd):
                cwd = None
            proc = subprocess.Popen(args, cwd=cwd, env=env, start_new_session=True,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, ValueError) as e:
            self.shelf.js(f"carga.fallo({json.dumps('No se pudo abrir: ' + str(e))})")
            return
        self.partida = Partida(g, proc, before)
        msg = {"steam": "Esperando a Steam…", "lutris": "Esperando a Lutris…",
               "heroic": "Esperando a Heroic…"}.get(self.partida.tipo, "Iniciando…")
        self.shelf.js(f"carga.estado({json.dumps(msg)})")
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
                self.shelf.js("carga.estado('Esperando a que se abra la ventana del juego…')")
            elif now - p.t0 > 180:
                self.end_game(fallo="No se detectó el juego. Si termina de abrirse, "
                                    "Estante X no volverá solo al cerrarlo.")
            return
        if not alive:
            p.perdidas += 1
            if p.perdidas >= 3:
                if p.estado == "abriendo" and now - p.t_det < 10:
                    self.end_game(fallo="El juego se cerró al iniciar.")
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
                self.shelf.js("EX.modoJuego(true)")
                if self.config["minimizar_al_jugar"]:
                    self.oculto_por_juego = True
                    self.hide()
                else:
                    self.shelf.js("carga.estado('Jugando. Estante X vuelve al cerrar el juego.')")

    def end_game(self, fallo=None):
        p = self.partida
        self.partida = None
        self.watch_timer.stop()
        self.remoto.cambio()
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
        if self.oculto_por_juego:
            self.oculto_por_juego = False
            self.restore()
        if fallo:
            self.shelf.js(f"carga.fallo({json.dumps(fallo)})")
        else:
            self.shelf.js("EX.modoJuego(false)")
        if p:
            self.push_games(p.game["id"])
            QTimer.singleShot(900, self.evaluate)

    def cancel_wait(self):
        if self.partida and self.partida.estado != "jugando":
            self.partida = None
            self.watch_timer.stop()
        self.shelf.js("carga.fin()")

    # ================================================================ catalogo
    def add_game(self):
        d = GameDialog(self, categorias=self.categories())
        if d.exec():
            g = {"id": uuid.uuid4().hex, **d.data()}
            self.games.append(g)
            self.save()
            self.push_games(g["id"])
            self.evaluate()

    def edit_game(self, gid, pestana=0):
        g = self.find(gid)
        if not g:
            return
        d = GameDialog(self, g, self.categories(), pestana)
        if d.exec():
            nuevo = d.data()
            self._track_state(g, nuevo.get("estado", ""))
            g.update(nuevo)
            self.save()
            self.save_progress()
            self.push_games(gid)
            self.evaluate()

    def _track_state(self, g, nuevo):
        prev = g.get("estado", "")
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
        name, ok = QInputDialog.getText(self, "Nueva categoría", "Nombre de la categoría:")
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
            extra = " Las portadas y descripciones se descargan en segundo plano." if new else ""
            self.shelf.js(f"EX.aviso('Importar desde {nombre}', "
                          f"{json.dumps(f'{len(new)} nuevos de {len(found)} encontrados.' + extra)}, 'caja')")
        else:
            self.shelf.js(f"EX.aviso('Importar desde {nombre}', 'No se encontraron juegos.', 'caja')")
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

    def apply_remote(self):
        if self.config["remoto"]:
            if not self.config["remoto_pin"]:
                self.config["remoto_pin"] = nuevo_pin()
                save_json(CONFIG_FILE, self.config)
            try:
                self.remoto.iniciar(self.config["remoto_puerto"], self.config["remoto_pin"])
            except OSError as e:
                msg = json.dumps(f"No se pudo abrir el puerto: {e}")
                QTimer.singleShot(2500, lambda: self.shelf.js(f"EX.aviso('Control remoto', {msg}, 'movil')"))
        else:
            self.remoto.detener()

    def open_settings(self):
        d = SettingsDialog(self, self.config, self.remote_url() if self.remoto.activo() else "")
        if not d.exec():
            return
        prev = dict(self.config)
        self.config.update(d.valores())
        if d.nuevo_pin:
            self.remoto.olvidar_dispositivos()
        save_json(CONFIG_FILE, self.config)
        rutas.set_autostart(d.autoinicio.isChecked())
        self.mando.combo = self.config["combo_captura"]
        if prev["escala"] != self.config["escala"]:
            self.apply_scale()
        if any(prev[k] != self.config[k] for k in ("remoto", "remoto_puerto", "remoto_pin")):
            self.apply_remote()
        self.push_config()

    def energia(self, a):
        cmds = {"suspender": ["systemctl", "suspend"], "reiniciar": ["systemctl", "reboot"],
                "apagar": ["systemctl", "poweroff"]}
        if a == "salir":
            self.close()
        elif a in cmds:
            subprocess.Popen(cmds[a])

    def respaldo(self, a):
        if a == "crear":
            dest = Path.home() / f"EstanteX-respaldo-{datetime.now():%Y%m%d-%H%M}.zip"
            with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
                for f in (GAMES_FILE, CONFIG_FILE, PROGRESO_FILE):
                    if f.exists():
                        z.write(f, f"config/{f.name}")
                if CAPTURAS_DIR.exists():
                    for p in CAPTURAS_DIR.rglob("*"):
                        if p.is_file():
                            z.write(p, f"capturas/{p.relative_to(CAPTURAS_DIR)}")
            self.shelf.js(f"EX.aviso('Copia de seguridad creada', {json.dumps(str(dest))}, 'respaldo')")
            return
        path, _ = QFileDialog.getOpenFileName(self, "Restaurar copia de seguridad", str(Path.home()),
                                              "Copias de Estante X (*.zip)")
        if not path or QMessageBox.question(
                self, "Restaurar copia",
                "Se reemplazarán el catálogo, los ajustes y el progreso actuales "
                "(se guarda una copia de lo actual en ~/.config/estante-x/antes-de-restaurar).\n\n¿Continuar?"
        ) != QMessageBox.StandardButton.Yes:
            return
        previo = CONF_DIR / "antes-de-restaurar"
        previo.mkdir(parents=True, exist_ok=True)
        for f in (GAMES_FILE, CONFIG_FILE, PROGRESO_FILE):
            if f.exists():
                shutil.copy2(f, previo / f.name)
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if ".." in n or n.startswith("/"):
                    continue
                if n.startswith("config/") and n.count("/") == 1:
                    (CONF_DIR / n.split("/", 1)[1]).write_bytes(z.read(n))
                elif n.startswith("capturas/") and not n.endswith("/"):
                    dest = CAPTURAS_DIR / n.split("/", 1)[1]
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(z.read(n))
        self.config = {**DEFAULT_CONFIG, **load_json(CONFIG_FILE, {})}
        self.load_data()
        self.apply_scale()
        self.push_config()
        self.push_games()
        self.push_progreso()
        self.shelf.js("EX.aviso('Copia restaurada', 'Catálogo, ajustes y progreso recuperados', 'respaldo')")

    def actualizar(self):
        if not (PROYECTO_DIR / ".git").exists():
            msg = ("Estante X se instaló como paquete. Actualiza con makepkg o con tu ayudante de AUR "
                   "(por ejemplo: yay -Syu estante-x-git).") if str(PROYECTO_DIR).startswith("/usr") \
                else "Esta copia no viene de git. Descarga la última versión del repositorio."
            self.shelf.js(f"EX.aviso('Actualizar', {json.dumps(msg)}, 'actualizar')")
            return
        self.shelf.js("EX.aviso('Actualizar', 'Buscando la última versión…', 'actualizar')")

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
            self.shelf.js(f"EX.aviso('No se pudo actualizar', {json.dumps(salida[-160:])}, 'x')")
        elif "Already up to date" in salida or "Ya está actualizado" in salida:
            self.shelf.js("EX.aviso('Actualizar', 'Ya tienes la última versión.', 'check')")
        elif QMessageBox.question(self, "Estante X actualizado",
                                  "Hay una versión nueva instalada. ¿Reiniciar Estante X ahora?") \
                == QMessageBox.StandardButton.Yes:
            env = dict(os.environ, PYTHONPATH=str(PROYECTO_DIR))
            subprocess.Popen([sys.executable, "-m", "estante_x"], env=env, start_new_session=True)
            self.close()

    def closeEvent(self, event):
        if self.tray:
            self.tray.hide()
        self.remoto.detener()
        self.browser.liberar()
        QApplication.processEvents()
        super().closeEvent(event)
        QApplication.instance().quit()
