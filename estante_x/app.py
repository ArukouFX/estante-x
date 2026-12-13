"""Punto de entrada de Estante X."""

import importlib
import os
import sys

from PyQt6.QtWidgets import QApplication

from . import rutas

# Qt WebEngine debe cargarse antes de crear la QApplication
importlib.import_module("PyQt6.QtWebEngineWidgets")


def main():
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--enable-gpu-rasterization")
    if "--version" in sys.argv:
        print(f"{rutas.NOMBRE} {rutas.VERSION}")
        return
    app = QApplication(sys.argv)
    app.setApplicationName(rutas.APP)
    app.setApplicationDisplayName(rutas.NOMBRE)
    app.setDesktopFileName(rutas.APP)
    app.setWindowIcon(rutas.icono_app())
    app.setQuitOnLastWindowClosed(False)      # la ventana se oculta mientras juegas
    from .ventana import Ventana
    w = Ventana()
    if w.config["pantalla_completa"] and "--ventana" not in sys.argv:
        w.showFullScreen()
    else:
        w.resize(1440, 860)
        w.show()
    sys.exit(app.exec())
