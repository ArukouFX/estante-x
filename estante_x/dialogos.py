"""Dialogos de edicion: juego (con rendimiento), ajustes y carpeta de ROMs."""

import shlex
from pathlib import Path

from PyQt6.QtCore import Qt, QTime
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox,
                             QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
                             QMessageBox, QPlainTextEdit, QPushButton, QSlider, QSpinBox,
                             QTabWidget, QTimeEdit, QVBoxLayout, QWidget)

from .importadores import SISTEMAS, plantilla_sistema
from . import plataforma
from .mando import COMBOS, MANDO_SISTEMA
from .partidas import herramientas, opciones_steam, tipo_juego
from .idiomas import CODIGOS, NOMBRES, N_, tr
from .rutas import ESTADOS, autostart_enabled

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


class GameDialog(QDialog):
    def __init__(self, parent, game=None, categorias=(), pestana=0):
        super().__init__(parent)
        self.setWindowTitle(tr("Editar juego") if game else tr("Añadir juego"))
        self.setMinimumWidth(660)
        game = game or {}
        self.tipo = tipo_juego(game) if game.get("comando") else "propio"

        # --- general
        self.nombre = QLineEdit(game.get("nombre", ""))
        self.comando = QLineEdit(game.get("comando", ""))
        self.comando.setPlaceholderText(tr("/ruta/al/juego.x86_64  o  wine ~/Juegos/juego.exe"))
        self.carpeta = QLineEdit(game.get("carpeta", ""))
        self.carpeta.setPlaceholderText(tr("Opcional: carpeta desde la que se ejecuta"))
        self.portada = QLineEdit(game.get("portada", ""))
        self.portada.setPlaceholderText(tr("Opcional: imagen vertical (jpg o png)"))
        self.fondo = QLineEdit(game.get("fondo", ""))
        self.fondo.setPlaceholderText(tr("Opcional: imagen horizontal para el fondo"))
        self.genero = QLineEdit(game.get("genero", ""))
        self.genero.setPlaceholderText(tr("Acción, Plataformas"))
        self.categorias = QLineEdit(", ".join(game.get("categorias", [])))
        hint = ", ".join(categorias)
        self.categorias.setPlaceholderText(tr("Separadas por comas. Existentes: {lista}", lista=hint) if hint
                                           else tr("Separadas por comas: Con amigos, Plataformas"))
        self.estado = QComboBox()
        for k, v in ESTADOS.items():
            self.estado.addItem(tr(v), k)
        self.estado.setCurrentIndex(max(0, list(ESTADOS).index(game.get("estado", ""))
                                        if game.get("estado", "") in ESTADOS else 0))
        self.video = QLineEdit(game.get("video", ""))
        self.video.setPlaceholderText(tr("Archivo de video o enlace (YouTube y otros se descargan con yt-dlp)"))
        self.horas = QLineEdit(game.get("horas_estimadas", ""))
        self.horas.setPlaceholderText(tr("Horas para completarlo, por ejemplo 25 o 25-60"))
        self.descripcion = QPlainTextEdit(game.get("descripcion", ""))
        self.descripcion.setFixedHeight(80)
        self.favorito = QCheckBox(tr("Favorito"))
        self.favorito.setChecked(bool(game.get("favorito")))
        self.guardados = QLineEdit(game.get("guardados", ""))
        self.guardados.setPlaceholderText(tr("Opcional: carpeta de partidas guardadas (si no se detecta sola)"))

        general = QWidget()
        form = QFormLayout(general)
        form.addRow(tr("Nombre"), self.nombre)
        form.addRow(tr("Comando"), _fila(self.comando, self.pick_exec))
        form.addRow(tr("Carpeta"), _fila(self.carpeta, self.pick_dir))
        form.addRow(tr("Portada"), _fila(self.portada, lambda: self.pick_img(self.portada)))
        form.addRow(tr("Fondo"), _fila(self.fondo, lambda: self.pick_img(self.fondo)))
        form.addRow(tr("Video de fondo"), _fila(self.video, self.pick_video))
        form.addRow(tr("Duración"), self.horas)
        form.addRow(tr("Género"), self.genero)
        form.addRow(tr("Categorías"), self.categorias)
        form.addRow(tr("Estado"), self.estado)
        form.addRow(tr("Descripción"), self.descripcion)
        form.addRow(tr("Partidas guardadas"), _fila(self.guardados, self.pick_saves))
        form.addRow("", self.favorito)

        # --- rendimiento
        r = game.get("rendimiento") or {}
        tools = herramientas()
        self.gamemode = QCheckBox(tr("GameMode (prioridad de CPU y gobernador de rendimiento)"))
        self.mangohud = QCheckBox(tr("MangoHud (FPS, temperaturas y uso de GPU en pantalla)"))
        self.gamescope = QCheckBox(tr("Gamescope (compositor dedicado, pantalla completa)"))
        for chk, key in ((self.gamemode, "gamemode"), (self.mangohud, "mangohud"),
                         (self.gamescope, "gamescope")):
            chk.setChecked(bool(r.get(key)))
            if not tools[key]:
                chk.setText(chk.text() + "  · " + tr("no instalado"))
                if plataforma.comando_instalar(key):
                    chk.setToolTip(tr("Instálalo con: {comando}", comando=plataforma.comando_instalar(key)))
        self.gs_args = QLineEdit(r.get("gamescope_args", ""))
        self.gs_args.setPlaceholderText(tr("Opcional: -W 2560 -H 1440 -r 144"))
        self.entorno = QPlainTextEdit(r.get("entorno", ""))
        self.entorno.setPlaceholderText(tr("Una por línea, por ejemplo:\nPROTON_ENABLE_WAYLAND=1\n"
                                        "RADV_PERFTEST=gpl"))
        self.entorno.setFixedHeight(90)
        self.argumentos = QLineEdit(r.get("argumentos", ""))
        self.argumentos.setPlaceholderText(tr("Argumentos extra para el juego: -novid -high"))

        rend = QWidget()
        rf = QFormLayout(rend)
        rf.addRow(self.gamemode)
        rf.addRow(self.mangohud)
        rf.addRow(self.gamescope)
        rf.addRow(tr("Opciones de Gamescope"), self.gs_args)
        rf.addRow(tr("Variables de entorno"), self.entorno)
        rf.addRow(tr("Argumentos"), self.argumentos)
        self.nota = _ayuda("")
        rf.addRow(self.nota)
        self.copiar = QPushButton(tr("Copiar línea para Steam"))
        self.copiar.clicked.connect(self.copy_steam)
        rf.addRow(self.copiar)
        for w in (self.gamemode, self.mangohud, self.gamescope):
            w.toggled.connect(self.update_note)
        for w in (self.gs_args, self.argumentos):
            w.textChanged.connect(self.update_note)
        self.entorno.textChanged.connect(self.update_note)
        self.update_note()

        tabs = QTabWidget()
        tabs.addTab(general, tr("General"))
        tabs.addTab(rend, tr("Rendimiento"))
        tabs.setCurrentIndex(pestana)
        btns = _botones(self)
        btns.accepted.connect(self.check)
        lay = QVBoxLayout(self)
        lay.addWidget(tabs)
        lay.addWidget(btns)

    def _rend(self):
        return {"gamemode": self.gamemode.isChecked(), "mangohud": self.mangohud.isChecked(),
                "gamescope": self.gamescope.isChecked(), "gamescope_args": self.gs_args.text().strip(),
                "entorno": self.entorno.toPlainText().strip(),
                "argumentos": self.argumentos.text().strip()}

    def update_note(self):
        self.copiar.setVisible(self.tipo == "steam")
        if self.tipo == "steam":
            linea = opciones_steam(self._rend())
            self.nota.setText(
                (tr("Steam aplica estas opciones desde el propio Steam. Copia esta línea en "
                    "Propiedades del juego > Opciones de lanzamiento:") + "\n" + linea if linea else
                 tr("Steam aplica estas opciones desde el propio Steam, en Propiedades del juego > "
                    "Opciones de lanzamiento. Ahora mismo no hay nada que copiar."))
                + "\n" + tr("Los argumentos sí se envían desde Estante X."))
        elif self.tipo in ("lutris", "heroic"):
            app = "Lutris" if self.tipo == "lutris" else "Heroic"
            self.nota.setText(tr("Este juego se abre con {app}, que tiene su propia configuración "
                                 "de GameMode, MangoHud, Gamescope y variables. Actívalas allí.", app=app))
        else:
            self.nota.setText(tr("Estas opciones se aplican al abrir el juego desde Estante X."))

    def copy_steam(self):
        QApplication.clipboard().setText(opciones_steam(self._rend()))

    def pick_exec(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("Elegir ejecutable"), str(Path.home()))
        if not path:
            return
        cmd = shlex.quote(path)
        if path.lower().endswith((".exe", ".msi")):
            cmd = "wine " + cmd
        elif path.lower().endswith(".sh"):
            cmd = "bash " + cmd
        self.comando.setText(cmd)
        if not self.carpeta.text():
            self.carpeta.setText(str(Path(path).parent))
        if not self.nombre.text():
            self.nombre.setText(Path(path).stem.replace("_", " ").replace("-", " "))

    def pick_dir(self):
        d = QFileDialog.getExistingDirectory(self, tr("Elegir carpeta"), str(Path.home()))
        if d:
            self.carpeta.setText(d)

    def pick_saves(self):
        d = QFileDialog.getExistingDirectory(self, tr("Carpeta de partidas guardadas"), str(Path.home()))
        if d:
            actual = [x for x in self.guardados.text().split(";") if x.strip()]
            self.guardados.setText(";".join(actual + [d]))

    def pick_video(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("Elegir video"), str(Path.home()),
                                              tr("Videos (*.mp4 *.webm *.mkv *.mov)"))
        if path:
            self.video.setText(path)

    def pick_img(self, edit):
        path, _ = QFileDialog.getOpenFileName(self, tr("Elegir imagen"), str(Path.home()),
                                              tr("Imágenes (*.png *.jpg *.jpeg *.webp)"))
        if path:
            edit.setText(path)

    def check(self):
        if not self.nombre.text().strip() or not self.comando.text().strip():
            QMessageBox.warning(self, tr("Faltan datos"), tr("El nombre y el comando son obligatorios."))
            return
        self.accept()

    def data(self):
        cats = []
        for c in self.categorias.text().split(","):
            c = c.strip()
            if c and c.lower() not in (x.lower() for x in cats):
                cats.append(c)
        return {"nombre": self.nombre.text().strip(), "comando": self.comando.text().strip(),
                "carpeta": self.carpeta.text().strip(), "portada": self.portada.text().strip(),
                "fondo": self.fondo.text().strip(), "genero": self.genero.text().strip(),
                "categorias": cats, "descripcion": self.descripcion.toPlainText().strip(),
                "favorito": self.favorito.isChecked(), "estado": self.estado.currentData(),
                "video": self.video.text().strip(), "horas_estimadas": self.horas.text().strip(),
                "guardados": self.guardados.text().strip(), "rendimiento": self._rend()}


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


ESTANTES_AUTO = [("casi", N_("Casi terminados")), ("corto", N_("Para una tarde (menos de 5 horas)")),
                 ("sin_abrir", N_("Sin estrenar")), ("olvidados", N_("Hace mucho que no juegas")),
                 ("linux", N_("Funcionan bien en Linux"))]
ESTANTES_AUTO_DEFECTO = [k for k, _ in ESTANTES_AUTO]


class SettingsDialog(QDialog):
    TEMAS = [("madera", N_("Biblioteca de madera")), ("neon", N_("Neón")), ("minimal", N_("Minimalista"))]
    AMBIENTES = [("auto", N_("Según la hora del día")), ("dia", N_("Día")),
                 ("tarde", N_("Atardecer")), ("noche", N_("Noche"))]

    def __init__(self, parent, config, remoto_url):
        super().__init__(parent)
        self.setWindowTitle(tr("Ajustes de Estante X"))
        self.setMinimumWidth(640)
        self.config = config

        def combo(opts, value):
            c = QComboBox()
            for key, label in opts:
                c.addItem(tr(label), key)
            keys = [k for k, _ in opts]
            c.setCurrentIndex(keys.index(value) if value in keys else 0)
            return c

        # apariencia
        self.tema = combo(self.TEMAS, config["tema"])
        self.ambiente = combo(self.AMBIENTES, config["ambiente"])
        self.escala = QSlider(Qt.Orientation.Horizontal)
        self.escala.setRange(70, 160)
        self.escala.setSingleStep(5)
        self.escala.setPageStep(10)
        self.escala.setValue(int(config["escala"]))
        self.escala_lbl = QLabel(f"{config['escala']} %")
        self.escala.valueChanged.connect(lambda v: self.escala_lbl.setText(f"{v} %"))
        escala_row = QWidget()
        h = QHBoxLayout(escala_row)
        h.setContentsMargins(0, 0, 0, 0)
        h.addWidget(self.escala)
        h.addWidget(self.escala_lbl)
        ap = QWidget()
        f = QFormLayout(ap)
        self.idioma = QComboBox()
        self.idioma.addItem(tr("Automático (idioma del sistema)"), "")
        for c in CODIGOS:
            self.idioma.addItem(NOMBRES[c], c)
        self.idioma.setCurrentIndex(max(0, self.idioma.findData(config.get("idioma", ""))))
        f.addRow(tr("Idioma"), self.idioma)
        f.addRow(_ayuda(tr("Las traducciones son automáticas y pueden tener errores. Si hablas "
                           "alguno de estos idiomas, tus correcciones son bienvenidas en GitHub.")))
        f.addRow(tr("Tema"), self.tema)
        f.addRow(tr("Ambiente"), self.ambiente)
        f.addRow(tr("Escala de la interfaz"), escala_row)
        f.addRow(_ayuda(tr("Usa una escala mayor si conectas la PC a un televisor.")))
        self.temporadas = QCheckBox(tr("Decoración de temporada (Navidad, Carnaval, Halloween, primavera)"))
        self.temporadas.setChecked(config["temporadas"])
        self.animacion = QCheckBox(tr("Animación de arranque con el logo"))
        self.animacion.setChecked(config["animacion_inicio"])
        self.videos = QCheckBox(tr("Videos de fondo del juego elegido (sin sonido)"))
        self.videos.setChecked(config["videos_fondo"])
        for w in (self.temporadas, self.animacion, self.videos):
            f.addRow(w)
        f.addRow(QLabel("<b>" + tr("Estantes automáticos") + "</b>"))
        self.estantes = {}
        activos = config.get("estantes_auto", ESTANTES_AUTO_DEFECTO)
        for clave, texto in ESTANTES_AUTO:
            chk = QCheckBox(tr(texto))
            chk.setChecked(clave in activos)
            self.estantes[clave] = chk
            f.addRow(chk)

        # sonido
        self.sonidos = QCheckBox(tr("Efectos de sonido al moverse y al jugar"))
        self.sonidos.setChecked(config["sonidos"])
        self.musica = QCheckBox(tr("Música ambiente (tecla M para silenciar)"))
        self.musica.setChecked(config["musica"])
        self.volumen = QSlider(Qt.Orientation.Horizontal)
        self.volumen.setRange(0, 100)
        self.volumen.setValue(int(config["volumen"]))
        self.carpeta = QLineEdit(config["carpeta_musica"])
        self.carpeta.setPlaceholderText(tr("Vacío: música generada por Estante X"))
        so = QWidget()
        f = QFormLayout(so)
        f.addRow(self.sonidos)
        f.addRow(self.musica)
        f.addRow(tr("Volumen de la música"), self.volumen)
        f.addRow(tr("Carpeta de música"), _fila(self.carpeta, self.pick_music))

        # mando
        self.ayudas = QCheckBox(tr("Mostrar las ayudas del mando"))
        self.ayudas.setChecked(config["ayudas_mando"])
        self.combo = combo(list(COMBOS.items()), config["combo_captura"])
        ma = QWidget()
        f = QFormLayout(ma)
        f.addRow(self.ayudas)
        f.addRow(tr("Captura de pantalla"), self.combo)
        self.combo_clip = combo(list(COMBOS.items()), config["combo_clip"])
        f.addRow(tr("Guardar clip"), self.combo_clip)
        f.addRow(_ayuda(tr("La captura funciona también con el juego abierto y se guarda en la "
                        "galería de ese juego.") + ("" if MANDO_SISTEMA or plataforma.WINDOWS else
                        "\n" + tr("Para usarla instala python-evdev: {comando}",
                                  comando=plataforma.comando_instalar("python-evdev")))))

        # clips
        from . import clips as _clips
        self.clips = QCheckBox(tr("Grabar en segundo plano mientras juegas para guardar clips"))
        self.clips.setChecked(config["clips"])
        self.clips_seg = QSpinBox()
        self.clips_seg.setRange(10, 300)
        self.clips_seg.setSuffix(" s")
        self.clips_seg.setValue(int(config["clips_segundos"]))
        self.clips_dias = QSpinBox()
        self.clips_dias.setRange(0, 365)
        self.clips_dias.setSpecialValueText(tr("nunca"))
        self.clips_dias.setSuffix(" " + tr("días"))
        self.clips_dias.setValue(int(config["clips_dias"]))
        self.clips_gb = QSpinBox()
        self.clips_gb.setRange(0, 500)
        self.clips_gb.setSpecialValueText(tr("sin límite"))
        self.clips_gb.setSuffix(" GB")
        self.clips_gb.setValue(int(config["clips_limite_gb"]))
        cl = QWidget()
        f = QFormLayout(cl)
        f.addRow(self.clips)
        f.addRow(tr("Duración del clip"), self.clips_seg)
        f.addRow(tr("Borrar clips después de"), self.clips_dias)
        f.addRow(tr("Espacio máximo para clips"), self.clips_gb)
        uso = _clips.uso() / 1024 ** 3
        f.addRow(_ayuda(
            tr("Ahora ocupan {gb} GB. Los clips marcados como favoritos nunca se borran solos. "
               "Desde la galería puedes subir un clip a YouTube con tu cuenta y borrar la copia local.",
               gb=f"{uso:.1f}")
            + ("" if _clips.comando_gsr() else
               "\n" + tr("Para grabar clips instala gpu-screen-recorder: {comando}",
                          comando=plataforma.comando_instalar("gpu-screen-recorder")))))

        # streaming
        from . import streaming as _st
        est = _st.estado()
        wol = _st.datos_wol()
        self.sunshine_auto = QCheckBox(tr("Enviar la biblioteca a Sunshine cada vez que cambie"))
        self.sunshine_auto.setChecked(config["sunshine_auto"])
        self.pedir_sync = False
        b_sync = QPushButton(tr("Enviar biblioteca a Sunshine ahora"))
        b_sync.clicked.connect(lambda: (setattr(self, "pedir_sync", True), self.accept()))
        b_web = QPushButton(tr("Abrir el panel de Sunshine"))
        b_web.clicked.connect(lambda: plataforma.abrir(est["web"]))
        st = QWidget()
        f = QFormLayout(st)
        f.addRow("Sunshine", QLabel(tr("instalado y en marcha") if est["activo"] else
                                    tr("instalado, detenido") if est["instalado"] else tr("no instalado")))
        f.addRow(self.sunshine_auto)
        f.addRow(b_sync)
        f.addRow(b_web)
        f.addRow(_ayuda(
            tr("Sunshine transmite la PC y Moonlight la recibe en la laptop o el móvil. En Moonlight "
            "verás Estante X y cada juego con su portada; al elegir uno se abre aquí y se transmite.\n"
            "Instalación guiada: herramientas/instalar-streaming.sh en esta PC y "
            "herramientas/instalar-moonlight-debian.sh en la laptop.")))
        f.addRow(tr("Encender a distancia"), QLabel(
            f"{wol['mac']} ({wol['interfaz']}, {tr('cable') if wol['cableada'] else tr('inalámbrica')})"
            if wol["mac"] else tr("sin red detectada")))
        f.addRow(_ayuda(
            tr("Desde la laptop: {comando}  (paquete wakeonlan). La PC debe estar conectada "
               "por cable y tener Wake-on-LAN activado; el script de instalación lo activa.",
               comando=wol["comando"])
            if wol["mac"] else ""))

        # cuentas para logros y duración
        self.steam_key = QLineEdit(config["steam_api_key"])
        self.steam_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.steam_key.setPlaceholderText(tr("Clave de la API web de Steam"))
        self.steam_id = QLineEdit(config["steam_id"])
        self.steam_id.setPlaceholderText(tr("Se detecta solo desde Steam si lo dejas vacío"))
        self.ra_user = QLineEdit(config["ra_usuario"])
        self.ra_key = QLineEdit(config["ra_clave"])
        self.ra_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.igdb_id = QLineEdit(config["igdb_id"])
        self.igdb_sec = QLineEdit(config["igdb_secreto"])
        self.igdb_sec.setEchoMode(QLineEdit.EchoMode.Password)
        cu = QWidget()
        f = QFormLayout(cu)
        f.addRow(_ayuda(tr("Steam: crea tu clave en steamcommunity.com/dev/apikey. Tu perfil de Steam "
                        "debe mostrar los detalles de juego como públicos.")))
        f.addRow(tr("Clave de Steam"), self.steam_key)
        f.addRow("SteamID", self.steam_id)
        f.addRow(_ayuda(tr("RetroAchievements: tu clave está en retroachievements.org > Configuración > "
                        "Clave de la API web.")))
        f.addRow(tr("Usuario RA"), self.ra_user)
        f.addRow(tr("Clave RA"), self.ra_key)
        f.addRow(_ayuda(tr("Tiempo para completar (opcional): IGDB usa credenciales gratuitas de "
                        "dev.twitch.tv (Client ID y Client Secret). Sin ellas puedes anotar las horas "
                        "a mano o consultarlas en HowLongToBeat desde el menú del juego.")))
        f.addRow("IGDB Client ID", self.igdb_id)
        f.addRow("IGDB Client Secret", self.igdb_sec)
        self.discord = QCheckBox(tr("Mostrar en Discord a qué juego estás jugando"))
        self.discord.setChecked(config["discord"])
        self.discord_id = QLineEdit(config["discord_id"])
        self.discord_id.setPlaceholderText(tr("ID de aplicación de Discord"))
        f.addRow(self.discord)
        f.addRow(tr("ID de aplicación"), self.discord_id)
        f.addRow(_ayuda(tr("Crea una aplicación en discord.com/developers/applications con el nombre que "
                        "quieras ver en tu estado (por ejemplo, Estante X) y copia aquí su «Application ID». "
                        "Discord debe estar abierto en este equipo.")))

        # control remoto
        self.remoto = QCheckBox(tr("Permitir abrir juegos desde el móvil o la laptop (red de casa)"))
        self.remoto.setChecked(config["remoto"])
        self.puerto = QSpinBox()
        self.puerto.setRange(1024, 65535)
        self.puerto.setValue(int(config["remoto_puerto"]))
        self.pin_lbl = QLabel(config["remoto_pin"] or tr("se genera al activar"))
        self.nuevo_pin = False
        b_pin = QPushButton(tr("Cambiar PIN"))
        b_pin.clicked.connect(self.cambiar_pin)
        pin_row = QWidget()
        h = QHBoxLayout(pin_row)
        h.setContentsMargins(0, 0, 0, 0)
        h.addWidget(self.pin_lbl)
        h.addStretch(1)
        h.addWidget(b_pin)
        re_ = QWidget()
        f = QFormLayout(re_)
        f.addRow(self.remoto)
        f.addRow(tr("Puerto"), self.puerto)
        f.addRow(tr("PIN"), pin_row)
        f.addRow(_ayuda(tr("Dirección: {url}", url=remoto_url) if remoto_url else
                        tr("La dirección aparece aquí y en la barra cuando está activo.")))

        # partidas guardadas
        from . import guardados as _gu
        ei = _gu.estado_indice()
        self.guardados = QCheckBox(tr("Copiar las partidas guardadas antes y después de jugar"))
        self.guardados.setChecked(config["guardados"])
        self.guardados_copias = QSpinBox()
        self.guardados_copias.setRange(1, 100)
        self.guardados_copias.setValue(int(config["guardados_copias"]))
        self.guardados_mb = QSpinBox()
        self.guardados_mb.setRange(0, 20000)
        self.guardados_mb.setSingleStep(100)
        self.guardados_mb.setSpecialValueText(tr("sin límite"))
        self.guardados_mb.setSuffix(" MB")
        self.guardados_mb.setValue(int(config["guardados_limite_mb"]))
        self.pedir_indice = False
        b_ind = QPushButton(tr("Actualizar ahora la lista de juegos conocidos"))
        b_ind.clicked.connect(lambda: (setattr(self, "pedir_indice", True),
                                       b_ind.setText(tr("Se actualizará al guardar los ajustes"))))
        gu = QWidget()
        f = QFormLayout(gu)
        f.addRow(self.guardados)
        f.addRow(tr("Copias por juego"), self.guardados_copias)
        f.addRow(tr("Tamaño máximo de una copia"), self.guardados_mb)
        f.addRow(tr("Juegos conocidos"), QLabel(
            tr("{n} (actualizado el {fecha})", n=ei["juegos"], fecha=ei["fecha"][:10]) if ei["juegos"]
            else tr("todavía no se descargó la lista")))
        f.addRow(b_ind)
        f.addRow(_ayuda(
            tr("Dónde guarda cada juego sale de la lista pública de Ludusavi, que se descarga una vez por "
               "semana. Si un juego no aparece, indica su carpeta en Editar > Partidas guardadas. Las copias "
               "están en el menú de cada juego > Partidas guardadas.")
            + ("" if _gu.yaml_disponible() else "\n" + tr(
                "Para leer la lista hace falta PyYAML: {comando}",
                comando=plataforma.comando_instalar("python-yaml") or "pip install pyyaml"))))

        # sincronización
        from . import sincro as _si
        self.sincro = QCheckBox(tr("Sincronizar perfiles y progreso con los otros equipos de la casa"))
        self.sincro.setChecked(config["sincro"])
        self.sincro_codigo = QLineEdit(config["sincro_codigo"])
        self.sincro_codigo.setPlaceholderText(tr("El mismo código en todos los equipos"))
        b_cod = QPushButton(tr("Generar"))
        b_cod.clicked.connect(lambda: self.sincro_codigo.setText(_si.nuevo_codigo()))
        cod = QWidget()
        h = QHBoxLayout(cod)
        h.setContentsMargins(0, 0, 0, 0)
        h.addWidget(self.sincro_codigo, 1)
        h.addWidget(b_cod)
        self.pedir_sincro = False
        b_sy = QPushButton(tr("Sincronizar ahora"))
        b_sy.clicked.connect(lambda: (setattr(self, "pedir_sincro", True), self.accept()))
        sy = QWidget()
        f = QFormLayout(sy)
        f.addRow(self.sincro)
        f.addRow(tr("Código"), cod)
        f.addRow(b_sy)
        f.addRow(_ayuda(tr("Se comparten los perfiles, sus ajustes de apariencia, favoritos, estados, notas, "
                           "tiempo jugado, logros y nivel. Cada equipo conserva su propio catálogo: los juegos "
                           "se reconocen por su id de Steam o por su nombre. Usa el mismo código en cada "
                           "equipo; se sincroniza al iniciar, al cerrar un juego y cada 5 minutos. Usa el "
                           "puerto del control remoto ({puerto}/TCP) y el 8764/UDP para encontrarse.",
                           puerto=config["remoto_puerto"])))

        # sistema
        self.inicio = QLineEdit(config["pagina_inicio"])
        self.ocultar = QCheckBox(tr("Ocultar Estante X mientras juegas y volver al cerrar el juego"))
        self.ocultar.setChecked(config["minimizar_al_jugar"])
        self.completa = QCheckBox(tr("Abrir en pantalla completa"))
        self.completa.setChecked(config["pantalla_completa"])
        self.autoinicio = QCheckBox(tr("Iniciar al encender la PC (al entrar a la sesión)"))
        self.autoinicio.setChecked(autostart_enabled())
        si = QWidget()
        f = QFormLayout(si)
        f.addRow(tr("Página de inicio del navegador"), self.inicio)
        f.addRow(self.ocultar)
        f.addRow(self.completa)
        f.addRow(self.autoinicio)
        self.detectar = QCheckBox(tr("Buscar juegos nuevos al iniciar y cada media hora (tú decides si se agregan)"))
        self.detectar.setChecked(config["detectar_nuevos"])
        f.addRow(self.detectar)
        self.ligero = QComboBox()
        for k, t in (("auto", tr("Automático (si no hay aceleración gráfica)")), ("si", tr("Siempre")),
                     ("no", tr("Nunca"))):
            self.ligero.addItem(t, k)
        self.ligero.setCurrentIndex(max(0, self.ligero.findData(config["modo_ligero"])))
        f.addRow(tr("Modo ligero"), self.ligero)
        self.forzar_gpu = QCheckBox(tr("Usar la tarjeta gráfica aunque Chromium la tenga en su lista de bloqueo "
                                       "(se aplica al reiniciar)"))
        self.forzar_gpu.setChecked(config["forzar_gpu"])
        f.addRow(self.forzar_gpu)
        self.pedir_diag = False
        b_diag = QPushButton(tr("Medir el rendimiento (F3)"))
        b_diag.clicked.connect(lambda: (setattr(self, "pedir_diag", True), self.accept()))
        f.addRow(b_diag)
        f.addRow(_ayuda(tr("El modo ligero quita desenfoques, brillos, sombras y videos de fondo. La medición "
                           "muestra los cuadros por segundo y si se usa la tarjeta gráfica; al cerrarla con F3 se "
                           "guarda un informe en la carpeta de datos (diagnostico.txt).")))
        self.protondb = QCheckBox(tr("Mostrar la compatibilidad con Linux de los juegos de Steam (ProtonDB)"))
        self.protondb.setChecked(config["protondb"])
        self.protondb.setVisible(not plataforma.WINDOWS)
        f.addRow(self.protondb)
        if not plataforma.WINDOWS:
            f.addRow(_ayuda(tr("Modo consola: para arrancar el equipo directo en Estante X, sin escritorio, "
                               "ejecuta herramientas/sesion-consola.sh y elige «Estante X» en la pantalla de "
                               "inicio de sesión.")))

        tabs = QTabWidget()
        for w, t in ((ap, tr("Apariencia")), (so, tr("Sonido")), (ma, tr("Mando")), (cl, tr("Clips")),
                     (gu, tr("Guardados")), (cu, tr("Cuentas")), (st, tr("Streaming")),
                     (re_, tr("Control remoto")), (sy, tr("Sincronización")), (si, tr("Sistema"))):
            tabs.addTab(w, t)
        btns = _botones(self)
        btns.accepted.connect(self.accept)
        lay = QVBoxLayout(self)
        lay.addWidget(tabs)
        lay.addWidget(btns)

    def cambiar_pin(self):
        from .remoto import nuevo_pin
        self.pin_lbl.setText(nuevo_pin())
        self.nuevo_pin = True

    def pick_music(self):
        d = QFileDialog.getExistingDirectory(self, tr("Carpeta de música"), str(Path.home()))
        if d:
            self.carpeta.setText(d)

    def valores(self):
        url = self.inicio.text().strip() or "https://duckduckgo.com"
        if "://" not in url:
            url = "https://" + url
        pin = self.pin_lbl.text() if self.pin_lbl.text().isdigit() else self.config["remoto_pin"]
        return dict(
            pagina_inicio=url, minimizar_al_jugar=self.ocultar.isChecked(),
            pantalla_completa=self.completa.isChecked(), tema=self.tema.currentData(),
            ambiente=self.ambiente.currentData(), sonidos=self.sonidos.isChecked(),
            musica=self.musica.isChecked(), volumen=self.volumen.value(),
            carpeta_musica=self.carpeta.text().strip(), ayudas_mando=self.ayudas.isChecked(),
            escala=self.escala.value(), combo_captura=self.combo.currentData(),
            remoto=self.remoto.isChecked(), remoto_puerto=self.puerto.value(), remoto_pin=pin,
            combo_clip=self.combo_clip.currentData(), clips=self.clips.isChecked(),
            clips_segundos=self.clips_seg.value(), clips_dias=self.clips_dias.value(),
            clips_limite_gb=self.clips_gb.value(), sunshine_auto=self.sunshine_auto.isChecked(),
            temporadas=self.temporadas.isChecked(), animacion_inicio=self.animacion.isChecked(),
            videos_fondo=self.videos.isChecked(), detectar_nuevos=self.detectar.isChecked(),
            steam_api_key=self.steam_key.text().strip(), steam_id=self.steam_id.text().strip(),
            ra_usuario=self.ra_user.text().strip(), ra_clave=self.ra_key.text().strip(),
            igdb_id=self.igdb_id.text().strip(), igdb_secreto=self.igdb_sec.text().strip(),
            idioma=self.idioma.currentData(),
            estantes_auto=[k for k, chk in self.estantes.items() if chk.isChecked()],
            discord=self.discord.isChecked(), discord_id=self.discord_id.text().strip(),
            guardados=self.guardados.isChecked(), guardados_copias=self.guardados_copias.value(),
            guardados_limite_mb=self.guardados_mb.value(), sincro=self.sincro.isChecked(),
            sincro_codigo=self.sincro_codigo.text().strip(), protondb=self.protondb.isChecked(),
            modo_ligero=self.ligero.currentData(), forzar_gpu=self.forzar_gpu.isChecked())

    def accept(self):
        if self.sincro.isChecked() and len(self.sincro_codigo.text().strip()) < 8:
            QMessageBox.warning(self, tr("Sincronización"),
                                tr("El código debe tener al menos 8 caracteres. Pulsa «Generar» y escribe el "
                                   "mismo código en los otros equipos."))
            return
        if self.combo.currentData() == self.combo_clip.currentData():
            QMessageBox.warning(self, tr("Combinaciones repetidas"),
                                tr("La captura y el clip necesitan combinaciones distintas (pestaña Mando)."))
            return
        super().accept()
