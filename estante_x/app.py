"""Punto de entrada de Estante X."""

import importlib
import os
import sys

from PyQt6.QtWidgets import QApplication

from . import plataforma, rutas

# Qt WebEngine debe cargarse antes de crear la QApplication
importlib.import_module("PyQt6.QtWebEngineWidgets")


def banderas_chromium():
    """Opciones de Chromium (Qt WebEngine). La lista de bloqueo de GPU de Chromium deja sin aceleración a
    muchas tarjetas que funcionan bien en Linux; por defecto se ignora (Ajustes > Sistema)."""
    cfg = rutas.load_json(rutas.CONFIG_FILE, {})
    flags = ["--enable-gpu-rasterization", "--enable-zero-copy"]
    if cfg.get("forzar_gpu", True):
        flags.append("--ignore-gpu-blocklist")
    return " ".join(flags)


def main():
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", banderas_chromium())
    if "--version" in sys.argv:
        print(f"{rutas.NOMBRE} {rutas.VERSION}")
        return
    if "--remoto" in sys.argv:            # aplicación del control remoto para otro equipo
        from .cliente import main as cliente
        sys.exit(cliente())
    # si ya hay una ventana abierta, se le pasa la orden y se termina
    orden = "mostrar"
    if "--jugar" in sys.argv:
        i = sys.argv.index("--jugar")
        if i + 1 < len(sys.argv):
            orden = "jugar " + sys.argv[i + 1]
    from PyQt6.QtCore import QCoreApplication
    from PyQt6.QtNetwork import QLocalSocket
    _app = QCoreApplication.instance() or QCoreApplication(sys.argv[:1])
    sock = QLocalSocket()
    sock.connectToServer(rutas.APP)
    if sock.waitForConnected(400):
        sock.write(orden.encode())
        sock.flush()
        sock.waitForBytesWritten(1000)
        sock.disconnectFromServer()
        return
    del sock, _app
    app = QApplication(sys.argv)
    app.setApplicationName(rutas.APP)
    app.setApplicationDisplayName(rutas.NOMBRE)
    app.setDesktopFileName("io.github.ArukouFX.EstanteX" if plataforma.FLATPAK else rutas.APP)
    app.setWindowIcon(rutas.icono_app())
    app.setQuitOnLastWindowClosed(False)      # la ventana se oculta mientras juegas
    from .ventana import Ventana
    w = Ventana()
    if orden.startswith("jugar "):
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(4000, lambda: w.remote_play(orden[6:]))
    if w.consola or (w.config["pantalla_completa"] and "--ventana" not in sys.argv):
        w.showFullScreen()
    else:
        w.resize(1440, 860)
        w.show()
    sys.exit(app.exec())
