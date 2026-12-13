"""Estante X Remoto: aplicación de escritorio (Linux y Windows) para manejar Estante X desde otro
equipo de la casa. Busca sola las PC con el control remoto activo y abre su página."""

import json
import sys
import threading

from PyQt6.QtCore import QObject, QUrl, pyqtSignal
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile, QWebEngineScript
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                             QListWidgetItem, QMainWindow, QPushButton, QStackedWidget,
                             QSystemTrayIcon, QVBoxLayout, QWidget)

from . import idiomas, remoto, rutas
from .dialogos import STYLE
from .idiomas import tr

PREFS = rutas.CONF_DIR / "cliente.json"


MARCA = "ESTANTEX-AVISO\t"
# la página llama a EstanteXApp.notificar(); aquí llega como un mensaje de consola marcado
PUENTE_JS = ("window.EstanteXApp = { notificar: (t, x) => console.log(" + repr(MARCA)
             + " + JSON.stringify([String(t), String(x || '')])) };")


class Buscador(QObject):
    listo = pyqtSignal(list)

    def buscar(self):
        # los equipos que solo sincronizan (sin control remoto) no se muestran
        threading.Thread(target=lambda: self.listo.emit([e for e in remoto.buscar() if e.get("control", True)]),
                         daemon=True).start()


class Pagina(QWebEnginePage):
    def __init__(self, perfil, padre, al_aviso):
        super().__init__(perfil, padre)
        self.al_aviso = al_aviso

    def javaScriptConsoleMessage(self, nivel, mensaje, linea, origen):
        if mensaje.startswith(MARCA):
            try:
                titulo, texto = json.loads(mensaje[len(MARCA):])
            except ValueError:
                return
            self.al_aviso(titulo, texto)


class Cliente(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(tr("Estante X Remoto"))
        self.setWindowIcon(rutas.icono_app())
        self.resize(440, 860)
        self.prefs = rutas.load_json(PREFS, {})
        self.pila = QStackedWidget()
        self.setCentralWidget(self.pila)

        # --- elegir PC
        inicio = QWidget()
        lay = QVBoxLayout(inicio)
        lay.setContentsMargins(24, 28, 24, 24)
        titulo = QLabel(f"<h2>Estante <span style='color:#e7a64f'>X</span></h2>"
                        f"<p>{tr('Elige la PC con Estante X. Debe tener el control remoto activo en Ajustes.')}</p>")
        titulo.setWordWrap(True)
        lay.addWidget(titulo)
        self.lista = QListWidget()
        self.lista.itemActivated.connect(lambda it: self.conectar(it.data(256)))
        lay.addWidget(self.lista, 1)
        self.estado = QLabel()
        self.estado.setObjectName("ayuda")
        self.estado.setWordWrap(True)
        lay.addWidget(self.estado)
        fila = QHBoxLayout()
        self.direccion = QLineEdit(self.prefs.get("ultima", ""))
        self.direccion.setPlaceholderText(tr("O escribe la dirección, por ejemplo 192.168.1.20:8765"))
        self.direccion.returnPressed.connect(lambda: self.conectar(self.direccion.text()))
        b_ir = QPushButton(tr("Conectar"))
        b_ir.clicked.connect(lambda: self.conectar(self.direccion.text()))
        fila.addWidget(self.direccion, 1)
        fila.addWidget(b_ir)
        lay.addLayout(fila)
        b_buscar = QPushButton(tr("Buscar otra vez"))
        b_buscar.clicked.connect(self.buscar)
        lay.addWidget(b_buscar)
        self.pila.addWidget(inicio)

        # --- página del control remoto (la sesión se guarda: el PIN se pide una sola vez)
        perfil = QWebEngineProfile("estante-x-remoto", self)
        perfil.setPersistentStoragePath(str(rutas.DATA_DIR / "cliente"))
        perfil.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
        sc = QWebEngineScript()
        sc.setName("puente")
        sc.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentCreation)
        sc.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld)
        sc.setSourceCode(PUENTE_JS)
        perfil.scripts().insert(sc)
        self.bandeja = QSystemTrayIcon(rutas.icono_app(), self) if QSystemTrayIcon.isSystemTrayAvailable() else None
        if self.bandeja:
            self.bandeja.setToolTip(tr("Estante X Remoto"))
            self.bandeja.show()
        self.web = QWebEngineView()
        self.web.setPage(Pagina(perfil, self.web, self.avisar))
        self.pila.addWidget(self.web)
        QShortcut(QKeySequence("Escape"), self, activated=lambda: self.pila.setCurrentIndex(0))

        self.buscador = Buscador()
        self.buscador.listo.connect(self.mostrar)
        self.buscar()

    def avisar(self, titulo, texto):
        if self.bandeja:
            self.bandeja.showMessage(titulo, texto, QSystemTrayIcon.MessageIcon.Information, 6000)

    def buscar(self):
        self.estado.setText(tr("Buscando en la red…"))
        self.lista.clear()
        self.buscador.buscar()

    def mostrar(self, equipos):
        self.lista.clear()
        for e in equipos:
            dir_ = f"{e['ip']}:{e['puerto']}"
            it = QListWidgetItem(f"{e['nombre']}\n{dir_}")
            it.setData(256, dir_)
            self.lista.addItem(it)
        self.estado.setText(tr("Equipos encontrados: {n}. Doble clic o Enter para conectar.", n=len(equipos))
                            if equipos else
                            tr("No encontré ninguna PC. Revisa que el control remoto esté activo y que "
                               "ambos equipos estén en la misma red, o escribe la dirección."))
        ultima = self.prefs.get("ultima")
        # si solo hay una, o está la última usada, se conecta sola
        if len(equipos) == 1 and not ultima:
            self.conectar(f"{equipos[0]['ip']}:{equipos[0]['puerto']}")
        elif any(f"{e['ip']}:{e['puerto']}" == ultima for e in equipos):
            self.conectar(ultima)

    def conectar(self, direccion):
        direccion = (direccion or "").strip().removeprefix("http://").rstrip("/")
        if not direccion:
            return
        if ":" not in direccion:
            direccion += ":8765"
        self.prefs["ultima"] = direccion
        rutas.save_json(PREFS, self.prefs)
        self.direccion.setText(direccion)
        self.web.setUrl(QUrl(f"http://{direccion}/"))
        self.pila.setCurrentIndex(1)


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("estante-x-remoto")
    app.setApplicationDisplayName(tr("Estante X Remoto"))
    app.setDesktopFileName("estante-x-remoto")
    app.setStyleSheet(STYLE + "QListWidget { background: #1e1a16; border: 1px solid #3a322a; "
                      "border-radius: 10px; padding: 6px; } QListWidget::item { padding: 10px; border-radius: 8px; border: 1px solid transparent; } "
                      "QListWidget::item:selected { background: #4a3a24; color: #f3e6d3; border: 1px solid #e7a64f; }")
    config = rutas.load_json(rutas.CONFIG_FILE, {})
    idiomas.poner(idiomas.elegido(config.get("idioma", "")))
    w = Cliente()
    w.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())

