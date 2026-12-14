"""Diálogos que siguen siendo ventanas: perfil, límites de tiempo y carpeta de ROMs. Los ajustes y el
editor de juegos son pantallas de Estante X (ver ajustes.py y pantallas.py)."""

from pathlib import Path

from PyQt6.QtCore import Qt, QTime
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
                             QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QSpinBox,
                             QTimeEdit, QVBoxLayout, QWidget)

from .importadores import SISTEMAS, plantilla_sistema
from .idiomas import tr

STYLE = """
QWidget { background: #14110e; color: #ece4da; font-size: 14px; }
QDialog { background: #14110e; }
QLabel#ayuda { color: #a99d90; font-size: 12px; }
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox {
    background: #1e1a16; border: 1px solid #3a322a; border-radius: 8px; padding: 6px 9px;
}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus { border-color: #e7a64f; }
QPushButton { background: #2a241e; border: 1px solid #3a322a; border-radius: 8px; padding: 7px 14px; }
QPushButton:hover { background: #352d25; }
QTabWidget::pane { border: 1px solid #2f2822; border-radius: 10px; top: -1px; }
QTabBar::tab { background: transparent; color: #a99d90; padding: 8px 16px; }
QTabBar::tab:selected { color: #ffffff; border-bottom: 2px solid #e7a64f; }
QCheckBox { spacing: 10px; }
QCheckBox::indicator { width: 16px; height: 16px; border: 1px solid #7a6a5a; border-radius: 4px; background: #1e1a16; }
QCheckBox::indicator:hover { border-color: #e7a64f; }
QCheckBox::indicator:checked { background: #e7a64f; border-color: #e7a64f; }
QSlider::groove:horizontal { height: 4px; background: #3a322a; border-radius: 2px; }
QSlider::handle:horizontal { background: #e7a64f; width: 16px; margin: -6px 0; border-radius: 8px; }
QMenu { background: #1e1a16; border: 1px solid #3a322a; }
QMenu::item:selected { background: #3a2e22; }
"""


def _botones(dlg, ok=None):
    btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Save |
                            QDialogButtonBox.StandardButton.Cancel)
    btns.button(QDialogButtonBox.StandardButton.Save).setText(ok or tr("Guardar"))
    btns.button(QDialogButtonBox.StandardButton.Cancel).setText(tr("Cancelar"))
    btns.rejected.connect(dlg.reject)
    return btns


def _fila(edit, handler, texto=None):
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    b = QPushButton(texto or tr("Buscar…"))
    b.clicked.connect(handler)
    h.addWidget(edit)
    h.addWidget(b)
    return w


def _ayuda(texto):
    lbl = QLabel(texto, objectName="ayuda")
    lbl.setWordWrap(True)
    return lbl


class PerfilDialog(QDialog):
    def __init__(self, parent, perfil=None, al_limites=None):
        super().__init__(parent)
        from .perfiles import COLORES
        self.setWindowTitle(tr("Editar perfil") if perfil else tr("Nuevo perfil"))
        self.setMinimumWidth(460)
        self.nombre = QLineEdit(perfil["nombre"] if perfil else "")
        self.nombre.setPlaceholderText(tr("Nombre del perfil"))
        self.color = QComboBox()
        colores = list(COLORES)
        if perfil and perfil["color"] not in colores:
            colores.insert(0, perfil["color"])
        for c in colores:
            self.color.addItem("■ " + c, c)
            self.color.setItemData(self.color.count() - 1, QColor(c), Qt.ItemDataRole.ForegroundRole)
        if perfil:
            self.color.setCurrentIndex(colores.index(perfil["color"]))
        self.pin = QLineEdit()
        self.pin.setEchoMode(QLineEdit.EchoMode.Password)
        self.pin.setMaxLength(6)
        self.pin.setPlaceholderText(tr("Opcional: de 4 a 6 números") if not (perfil and perfil.get("pin"))
                                    else tr("Déjalo vacío para conservar el PIN actual"))
        self.quitar = QCheckBox(tr("Quitar el PIN"))
        self.quitar.setVisible(bool(perfil and perfil.get("pin")))
        form = QFormLayout()
        form.addRow(tr("Nombre"), self.nombre)
        form.addRow(tr("Color"), self.color)
        form.addRow("PIN", self.pin)
        form.addRow("", self.quitar)
        form.addRow(_ayuda(tr("El PIN se pide al elegir el perfil y al arrancar Estante X con ese perfil.")))
        if perfil and al_limites:
            b = QPushButton(tr("Límites de tiempo…"))
            b.clicked.connect(lambda: al_limites(self))
            form.addRow(b)
        btns = _botones(self)
        btns.accepted.connect(self.check)
        lay = QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

    def check(self):
        pin = self.pin.text().strip()
        if not self.nombre.text().strip():
            QMessageBox.warning(self, tr("Falta el nombre"), tr("Escribe un nombre para el perfil."))
            return
        if pin and (not pin.isdigit() or not 4 <= len(pin) <= 6):
            QMessageBox.warning(self, tr("PIN no válido"), tr("El PIN debe tener de 4 a 6 números."))
            return
        self.accept()

    def valores(self):
        return (self.nombre.text().strip(), self.color.currentData(), self.pin.text().strip(),
                self.quitar.isChecked())


class LimitesDialog(QDialog):
    """Límites de tiempo de un perfil. Solo se abre tras escribir el PIN de control."""

    def __init__(self, parent, nombre, lim):
        super().__init__(parent)
        self.setWindowTitle(tr("Límites de tiempo de {nombre}", nombre=nombre))
        self.setMinimumWidth(520)
        self.activo = QCheckBox(tr("Limitar el tiempo de juego de este perfil"))
        self.activo.setChecked(bool(lim["activo"]))

        def minutos(v):
            sp = QSpinBox()
            sp.setRange(0, 24 * 60)
            sp.setSingleStep(15)
            sp.setSuffix(" " + tr("min"))
            sp.setValue(int(v))
            return sp
        self.semana = minutos(lim["semana"])
        self.finde = minutos(lim["finde"])
        self.horario = QCheckBox(tr("Solo dentro de un horario"))
        self.horario.setChecked(bool(lim["desde"] and lim["hasta"]))
        self.desde = QTimeEdit(QTime.fromString(lim["desde"] or "09:00", "HH:mm"))
        self.hasta = QTimeEdit(QTime.fromString(lim["hasta"] or "21:00", "HH:mm"))
        for t in (self.desde, self.hasta):
            t.setDisplayFormat("HH:mm")
        self.accion = QComboBox()
        self.accion.addItem(tr("Avisar"), "avisar")
        self.accion.addItem(tr("Avisar y cerrar el juego un minuto después"), "cerrar")
        self.accion.setCurrentIndex(max(0, self.accion.findData(lim["accion"])))
        form = QFormLayout()
        form.addRow(self.activo)
        form.addRow(tr("De lunes a viernes"), self.semana)
        form.addRow(tr("Sábado y domingo"), self.finde)
        form.addRow(self.horario)
        horas = QWidget()
        h = QHBoxLayout(horas)
        h.setContentsMargins(0, 0, 0, 0)
        h.addWidget(self.desde)
        h.addWidget(QLabel("–"))
        h.addWidget(self.hasta)
        h.addStretch(1)
        form.addRow(tr("Horario"), horas)
        form.addRow(tr("Al terminar el tiempo"), self.accion)
        form.addRow(_ayuda(tr("Se avisa 10 minutos y 1 minuto antes. Con el tiempo agotado no se pueden abrir "
                              "juegos desde Estante X, salvo que alguien escriba el PIN de control para dar "
                              "30 minutos más. Cuenta el tiempo de los juegos abiertos desde Estante X (y de "
                              "los equipos sincronizados); no impide abrir juegos por otros medios.")))
        btns = _botones(self)
        btns.accepted.connect(self.accept)
        lay = QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

    def valores(self):
        con = self.horario.isChecked()
        return {"activo": self.activo.isChecked(), "semana": self.semana.value(), "finde": self.finde.value(),
                "desde": self.desde.time().toString("HH:mm") if con else "",
                "hasta": self.hasta.time().toString("HH:mm") if con else "",
                "accion": self.accion.currentData()}


class RomsDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle(tr("Agregar carpeta de ROMs"))
        self.setMinimumWidth(620)
        self.sistema = QComboBox()
        self.sistema.addItems(list(SISTEMAS))
        self.carpeta = QLineEdit()
        self.carpeta.setPlaceholderText(tr("Carpeta con los juegos de ese sistema"))
        self.plantilla = QLineEdit()
        self.exts = _ayuda("")
        self.sistema.currentTextChanged.connect(self.update)
        form = QFormLayout()
        form.addRow(tr("Plataforma"), self.sistema)
        form.addRow(tr("Carpeta"), _fila(self.carpeta, self.pick))
        form.addRow(tr("Comando"), self.plantilla)
        form.addRow(self.exts)
        form.addRow(_ayuda(tr("{rom} se reemplaza por cada archivo. Cada sistema tiene su propio "
                           "estante y las carátulas se buscan en internet por el nombre del archivo.")))
        btns = _botones(self, tr("Importar"))
        btns.accepted.connect(self.check)
        lay = QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)
        self.update(self.sistema.currentText())

    def update(self, s):
        self.plantilla.setText(plantilla_sistema(s))
        self.exts.setText(tr("Archivos que se buscan: {lista}", lista=", ".join(SISTEMAS[s][0])))

    def pick(self):
        d = QFileDialog.getExistingDirectory(self, tr("Carpeta de ROMs"), str(Path.home()))
        if d:
            self.carpeta.setText(d)

    def check(self):
        if not Path(self.carpeta.text()).expanduser().is_dir() or "{rom}" not in self.plantilla.text():
            QMessageBox.warning(self, tr("Revisa los datos"),
                                tr("Elige una carpeta existente y deja {rom} en el comando."))
            return
        self.accept()


