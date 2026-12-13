"""Dialogos de edicion: juego (con rendimiento), ajustes y carpeta de ROMs."""

import shlex
import subprocess
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox,
                             QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
                             QMessageBox, QPlainTextEdit, QPushButton, QSlider, QSpinBox,
                             QTabWidget, QVBoxLayout, QWidget)

from .importadores import SISTEMAS, plantilla_sistema
from .mando import COMBOS, evdev
from .partidas import herramientas, opciones_steam, tipo_juego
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


def _botones(dlg, ok="Guardar"):
    btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Save |
                            QDialogButtonBox.StandardButton.Cancel)
    btns.button(QDialogButtonBox.StandardButton.Save).setText(ok)
    btns.button(QDialogButtonBox.StandardButton.Cancel).setText("Cancelar")
    btns.rejected.connect(dlg.reject)
    return btns


def _fila(edit, handler, texto="Buscar…"):
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    b = QPushButton(texto)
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
        self.setWindowTitle("Editar juego" if game else "Añadir juego")
        self.setMinimumWidth(660)
        game = game or {}
        self.tipo = tipo_juego(game) if game.get("comando") else "propio"

        # --- general
        self.nombre = QLineEdit(game.get("nombre", ""))
        self.comando = QLineEdit(game.get("comando", ""))
        self.comando.setPlaceholderText("/ruta/al/juego.x86_64  o  wine ~/Juegos/juego.exe")
        self.carpeta = QLineEdit(game.get("carpeta", ""))
        self.carpeta.setPlaceholderText("Opcional: carpeta desde la que se ejecuta")
        self.portada = QLineEdit(game.get("portada", ""))
        self.portada.setPlaceholderText("Opcional: imagen vertical (jpg o png)")
        self.fondo = QLineEdit(game.get("fondo", ""))
        self.fondo.setPlaceholderText("Opcional: imagen horizontal para el fondo")
        self.genero = QLineEdit(game.get("genero", ""))
        self.genero.setPlaceholderText("Acción, Plataformas")
        self.categorias = QLineEdit(", ".join(game.get("categorias", [])))
        hint = ", ".join(categorias)
        self.categorias.setPlaceholderText(f"Separadas por comas. Existentes: {hint}" if hint
                                           else "Separadas por comas: Con amigos, Plataformas")
        self.estado = QComboBox()
        for k, v in ESTADOS.items():
            self.estado.addItem(v, k)
        self.estado.setCurrentIndex(max(0, list(ESTADOS).index(game.get("estado", ""))
                                        if game.get("estado", "") in ESTADOS else 0))
        self.video = QLineEdit(game.get("video", ""))
        self.video.setPlaceholderText("Archivo de video o enlace (YouTube y otros se descargan con yt-dlp)")
        self.horas = QLineEdit(game.get("horas_estimadas", ""))
        self.horas.setPlaceholderText("Horas para completarlo, por ejemplo 25 o 25-60")
        self.descripcion = QPlainTextEdit(game.get("descripcion", ""))
        self.descripcion.setFixedHeight(80)
        self.favorito = QCheckBox("Favorito")
        self.favorito.setChecked(bool(game.get("favorito")))

        general = QWidget()
        form = QFormLayout(general)
        form.addRow("Nombre", self.nombre)
        form.addRow("Comando", _fila(self.comando, self.pick_exec))
        form.addRow("Carpeta", _fila(self.carpeta, self.pick_dir))
        form.addRow("Portada", _fila(self.portada, lambda: self.pick_img(self.portada)))
        form.addRow("Fondo", _fila(self.fondo, lambda: self.pick_img(self.fondo)))
        form.addRow("Video de fondo", _fila(self.video, self.pick_video))
        form.addRow("Duración", self.horas)
        form.addRow("Género", self.genero)
        form.addRow("Categorías", self.categorias)
        form.addRow("Estado", self.estado)
        form.addRow("Descripción", self.descripcion)
        form.addRow("", self.favorito)

        # --- rendimiento
        r = game.get("rendimiento") or {}
        tools = herramientas()
        self.gamemode = QCheckBox("GameMode (prioridad de CPU y gobernador de rendimiento)")
        self.mangohud = QCheckBox("MangoHud (FPS, temperaturas y uso de GPU en pantalla)")
        self.gamescope = QCheckBox("Gamescope (compositor dedicado, pantalla completa)")
        for chk, key in ((self.gamemode, "gamemode"), (self.mangohud, "mangohud"),
                         (self.gamescope, "gamescope")):
            chk.setChecked(bool(r.get(key)))
            if not tools[key]:
                chk.setText(chk.text() + "  · no instalado")
                chk.setToolTip(f"Instálalo con: sudo pacman -S {key}")
        self.gs_args = QLineEdit(r.get("gamescope_args", ""))
        self.gs_args.setPlaceholderText("Opcional: -W 2560 -H 1440 -r 144")
        self.entorno = QPlainTextEdit(r.get("entorno", ""))
        self.entorno.setPlaceholderText("Una por línea, por ejemplo:\nPROTON_ENABLE_WAYLAND=1\n"
                                        "RADV_PERFTEST=gpl")
        self.entorno.setFixedHeight(90)
        self.argumentos = QLineEdit(r.get("argumentos", ""))
        self.argumentos.setPlaceholderText("Argumentos extra para el juego: -novid -high")

        rend = QWidget()
        rf = QFormLayout(rend)
        rf.addRow(self.gamemode)
        rf.addRow(self.mangohud)
        rf.addRow(self.gamescope)
        rf.addRow("Opciones de Gamescope", self.gs_args)
        rf.addRow("Variables de entorno", self.entorno)
        rf.addRow("Argumentos", self.argumentos)
        self.nota = _ayuda("")
        rf.addRow(self.nota)
        self.copiar = QPushButton("Copiar línea para Steam")
        self.copiar.clicked.connect(self.copy_steam)
        rf.addRow(self.copiar)
        for w in (self.gamemode, self.mangohud, self.gamescope):
            w.toggled.connect(self.update_note)
        for w in (self.gs_args, self.argumentos):
            w.textChanged.connect(self.update_note)
        self.entorno.textChanged.connect(self.update_note)
        self.update_note()

        tabs = QTabWidget()
        tabs.addTab(general, "General")
        tabs.addTab(rend, "Rendimiento")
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
                "Steam aplica estas opciones desde el propio Steam. Copia la línea de abajo en "
                "Propiedades del juego > Opciones de lanzamiento"
                + (f":\n{linea}" if linea else ". Ahora mismo no hay nada que copiar.")
                + "\nLos argumentos sí se envían desde Estante X.")
        elif self.tipo in ("lutris", "heroic"):
            app = "Lutris" if self.tipo == "lutris" else "Heroic"
            self.nota.setText(f"Este juego se abre con {app}, que tiene su propia configuración "
                              f"de GameMode, MangoHud, Gamescope y variables. Actívalas allí.")
        else:
            self.nota.setText("Estas opciones se aplican al abrir el juego desde Estante X.")

    def copy_steam(self):
        QApplication.clipboard().setText(opciones_steam(self._rend()))

    def pick_exec(self):
        path, _ = QFileDialog.getOpenFileName(self, "Elegir ejecutable", str(Path.home()))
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
        d = QFileDialog.getExistingDirectory(self, "Elegir carpeta", str(Path.home()))
        if d:
            self.carpeta.setText(d)

    def pick_video(self):
        path, _ = QFileDialog.getOpenFileName(self, "Elegir video", str(Path.home()),
                                              "Videos (*.mp4 *.webm *.mkv *.mov)")
        if path:
            self.video.setText(path)

    def pick_img(self, edit):
        path, _ = QFileDialog.getOpenFileName(self, "Elegir imagen", str(Path.home()),
                                              "Imágenes (*.png *.jpg *.jpeg *.webp)")
        if path:
            edit.setText(path)

    def check(self):
        if not self.nombre.text().strip() or not self.comando.text().strip():
            QMessageBox.warning(self, "Faltan datos", "El nombre y el comando son obligatorios.")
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
                "rendimiento": self._rend()}


class PerfilDialog(QDialog):
    def __init__(self, parent, perfil=None):
        super().__init__(parent)
        from .perfiles import COLORES
        self.setWindowTitle("Editar perfil" if perfil else "Nuevo perfil")
        self.setMinimumWidth(460)
        self.nombre = QLineEdit(perfil["nombre"] if perfil else "")
        self.nombre.setPlaceholderText("Nombre del perfil")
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
        self.pin.setPlaceholderText("Opcional: de 4 a 6 números" if not (perfil and perfil.get("pin"))
                                    else "Déjalo vacío para conservar el PIN actual")
        self.quitar = QCheckBox("Quitar el PIN")
        self.quitar.setVisible(bool(perfil and perfil.get("pin")))
        form = QFormLayout()
        form.addRow("Nombre", self.nombre)
        form.addRow("Color", self.color)
        form.addRow("PIN", self.pin)
        form.addRow("", self.quitar)
        form.addRow(_ayuda("El PIN se pide al elegir el perfil y al arrancar Estante X con ese perfil."))
        btns = _botones(self)
        btns.accepted.connect(self.check)
        lay = QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

    def check(self):
        pin = self.pin.text().strip()
        if not self.nombre.text().strip():
            QMessageBox.warning(self, "Falta el nombre", "Escribe un nombre para el perfil.")
            return
        if pin and (not pin.isdigit() or not 4 <= len(pin) <= 6):
            QMessageBox.warning(self, "PIN no válido", "El PIN debe tener de 4 a 6 números.")
            return
        self.accept()

    def valores(self):
        return (self.nombre.text().strip(), self.color.currentData(), self.pin.text().strip(),
                self.quitar.isChecked())


class RomsDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Agregar carpeta de ROMs")
        self.setMinimumWidth(620)
        self.sistema = QComboBox()
        self.sistema.addItems(list(SISTEMAS))
        self.carpeta = QLineEdit()
        self.carpeta.setPlaceholderText("Carpeta con los juegos de ese sistema")
        self.plantilla = QLineEdit()
        self.exts = _ayuda("")
        self.sistema.currentTextChanged.connect(self.update)
        form = QFormLayout()
        form.addRow("Sistema", self.sistema)
        form.addRow("Carpeta", _fila(self.carpeta, self.pick))
        form.addRow("Comando", self.plantilla)
        form.addRow(self.exts)
        form.addRow(_ayuda("{rom} se reemplaza por cada archivo. Cada sistema tiene su propio "
                           "estante y las carátulas se buscan en internet por el nombre del archivo."))
        btns = _botones(self, "Importar")
        btns.accepted.connect(self.check)
        lay = QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)
        self.update(self.sistema.currentText())

    def update(self, s):
        self.plantilla.setText(plantilla_sistema(s))
        self.exts.setText("Archivos que se buscan: " + ", ".join(SISTEMAS[s][0]))

    def pick(self):
        d = QFileDialog.getExistingDirectory(self, "Carpeta de ROMs", str(Path.home()))
        if d:
            self.carpeta.setText(d)

    def check(self):
        if not Path(self.carpeta.text()).expanduser().is_dir() or "{rom}" not in self.plantilla.text():
            QMessageBox.warning(self, "Revisa los datos",
                                "Elige una carpeta existente y deja {rom} en el comando.")
            return
        self.accept()


class SettingsDialog(QDialog):
    TEMAS = [("madera", "Biblioteca de madera"), ("neon", "Neón"), ("minimal", "Minimalista")]
    AMBIENTES = [("auto", "Según la hora del día"), ("dia", "Día"),
                 ("tarde", "Atardecer"), ("noche", "Noche")]

    def __init__(self, parent, config, remoto_url):
        super().__init__(parent)
        self.setWindowTitle("Ajustes de Estante X")
        self.setMinimumWidth(640)
        self.config = config

        def combo(opts, value):
            c = QComboBox()
            for key, label in opts:
                c.addItem(label, key)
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
        f.addRow("Tema", self.tema)
        f.addRow("Ambiente", self.ambiente)
        f.addRow("Escala de la interfaz", escala_row)
        f.addRow(_ayuda("Usa una escala mayor si conectas la PC a un televisor."))
        self.temporadas = QCheckBox("Decoración de temporada (Navidad, Carnaval, Halloween, primavera)")
        self.temporadas.setChecked(config["temporadas"])
        self.animacion = QCheckBox("Animación de arranque con el logo")
        self.animacion.setChecked(config["animacion_inicio"])
        self.videos = QCheckBox("Videos de fondo del juego elegido (sin sonido)")
        self.videos.setChecked(config["videos_fondo"])
        for w in (self.temporadas, self.animacion, self.videos):
            f.addRow(w)

        # sonido
        self.sonidos = QCheckBox("Efectos de sonido al moverse y al jugar")
        self.sonidos.setChecked(config["sonidos"])
        self.musica = QCheckBox("Música ambiente (tecla M para silenciar)")
        self.musica.setChecked(config["musica"])
        self.volumen = QSlider(Qt.Orientation.Horizontal)
        self.volumen.setRange(0, 100)
        self.volumen.setValue(int(config["volumen"]))
        self.carpeta = QLineEdit(config["carpeta_musica"])
        self.carpeta.setPlaceholderText("Vacío: música generada por Estante X")
        so = QWidget()
        f = QFormLayout(so)
        f.addRow(self.sonidos)
        f.addRow(self.musica)
        f.addRow("Volumen de la música", self.volumen)
        f.addRow("Carpeta de música", _fila(self.carpeta, self.pick_music))

        # mando
        self.ayudas = QCheckBox("Mostrar las ayudas del mando")
        self.ayudas.setChecked(config["ayudas_mando"])
        self.combo = combo(list(COMBOS.items()), config["combo_captura"])
        ma = QWidget()
        f = QFormLayout(ma)
        f.addRow(self.ayudas)
        f.addRow("Captura de pantalla", self.combo)
        self.combo_clip = combo(list(COMBOS.items()), config["combo_clip"])
        f.addRow("Guardar clip", self.combo_clip)
        f.addRow(_ayuda("La captura funciona también con el juego abierto y se guarda en la "
                        "galería de ese juego." + ("" if evdev else
                        "\nPara usarla instala python-evdev: sudo pacman -S python-evdev")))

        # clips
        from . import clips as _clips
        self.clips = QCheckBox("Grabar en segundo plano mientras juegas para guardar clips")
        self.clips.setChecked(config["clips"])
        self.clips_seg = QSpinBox()
        self.clips_seg.setRange(10, 300)
        self.clips_seg.setSuffix(" s")
        self.clips_seg.setValue(int(config["clips_segundos"]))
        self.clips_dias = QSpinBox()
        self.clips_dias.setRange(0, 365)
        self.clips_dias.setSpecialValueText("nunca")
        self.clips_dias.setSuffix(" días")
        self.clips_dias.setValue(int(config["clips_dias"]))
        self.clips_gb = QSpinBox()
        self.clips_gb.setRange(0, 500)
        self.clips_gb.setSpecialValueText("sin límite")
        self.clips_gb.setSuffix(" GB")
        self.clips_gb.setValue(int(config["clips_limite_gb"]))
        cl = QWidget()
        f = QFormLayout(cl)
        f.addRow(self.clips)
        f.addRow("Duración del clip", self.clips_seg)
        f.addRow("Borrar clips después de", self.clips_dias)
        f.addRow("Espacio máximo para clips", self.clips_gb)
        uso = _clips.uso() / 1024 ** 3
        f.addRow(_ayuda(
            f"Ahora ocupan {uso:.1f} GB. Los clips marcados como favoritos nunca se borran solos. "
            "Desde la galería puedes subir un clip a YouTube con tu cuenta y borrar la copia local."
            + ("" if _clips.comando_gsr() else
               "\nPara grabar clips instala gpu-screen-recorder: yay -S gpu-screen-recorder")))

        # streaming
        from . import streaming as _st
        est = _st.estado()
        wol = _st.datos_wol()
        self.sunshine_auto = QCheckBox("Enviar la biblioteca a Sunshine cada vez que cambie")
        self.sunshine_auto.setChecked(config["sunshine_auto"])
        self.pedir_sync = False
        b_sync = QPushButton("Enviar biblioteca a Sunshine ahora")
        b_sync.clicked.connect(lambda: (setattr(self, "pedir_sync", True), self.accept()))
        b_web = QPushButton("Abrir el panel de Sunshine")
        b_web.clicked.connect(lambda: subprocess.Popen(["xdg-open", est["web"]]))
        st = QWidget()
        f = QFormLayout(st)
        f.addRow("Sunshine", QLabel("instalado y en marcha" if est["activo"] else
                                    "instalado, detenido" if est["instalado"] else "no instalado"))
        f.addRow(self.sunshine_auto)
        f.addRow(b_sync)
        f.addRow(b_web)
        f.addRow(_ayuda(
            "Sunshine transmite la PC y Moonlight la recibe en la laptop o el móvil. En Moonlight "
            "verás Estante X y cada juego con su portada; al elegir uno se abre aquí y se transmite.\n"
            "Instalación guiada: herramientas/instalar-streaming.sh en esta PC y "
            "herramientas/instalar-moonlight-debian.sh en la laptop."))
        f.addRow("Encender a distancia", QLabel(
            f"{wol['mac']} ({wol['interfaz']}{', cable' if wol['cableada'] else ', inalámbrica'})"
            if wol["mac"] else "sin red detectada"))
        f.addRow(_ayuda(
            f"Desde la laptop: {wol['comando']}  (paquete wakeonlan). La PC debe estar conectada "
            "por cable y tener Wake-on-LAN activado; el script de instalación lo activa."
            if wol["mac"] else ""))

        # cuentas para logros y duración
        self.steam_key = QLineEdit(config["steam_api_key"])
        self.steam_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.steam_key.setPlaceholderText("Clave de la API web de Steam")
        self.steam_id = QLineEdit(config["steam_id"])
        self.steam_id.setPlaceholderText("Se detecta solo desde Steam si lo dejas vacío")
        self.ra_user = QLineEdit(config["ra_usuario"])
        self.ra_key = QLineEdit(config["ra_clave"])
        self.ra_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.igdb_id = QLineEdit(config["igdb_id"])
        self.igdb_sec = QLineEdit(config["igdb_secreto"])
        self.igdb_sec.setEchoMode(QLineEdit.EchoMode.Password)
        cu = QWidget()
        f = QFormLayout(cu)
        f.addRow(_ayuda("Steam: crea tu clave en steamcommunity.com/dev/apikey. Tu perfil de Steam "
                        "debe mostrar los detalles de juego como públicos."))
        f.addRow("Clave de Steam", self.steam_key)
        f.addRow("SteamID", self.steam_id)
        f.addRow(_ayuda("RetroAchievements: tu clave está en retroachievements.org > Configuración > "
                        "Clave de la API web."))
        f.addRow("Usuario RA", self.ra_user)
        f.addRow("Clave RA", self.ra_key)
        f.addRow(_ayuda("Tiempo para completar (opcional): IGDB usa credenciales gratuitas de "
                        "dev.twitch.tv (Client ID y Client Secret). Sin ellas puedes anotar las horas "
                        "a mano o consultarlas en HowLongToBeat desde el menú del juego."))
        f.addRow("IGDB Client ID", self.igdb_id)
        f.addRow("IGDB Client Secret", self.igdb_sec)

        # control remoto
        self.remoto = QCheckBox("Permitir abrir juegos desde el móvil o la laptop (red de casa)")
        self.remoto.setChecked(config["remoto"])
        self.puerto = QSpinBox()
        self.puerto.setRange(1024, 65535)
        self.puerto.setValue(int(config["remoto_puerto"]))
        self.pin_lbl = QLabel(config["remoto_pin"] or "se genera al activar")
        self.nuevo_pin = False
        b_pin = QPushButton("Cambiar PIN")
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
        f.addRow("Puerto", self.puerto)
        f.addRow("PIN", pin_row)
        f.addRow(_ayuda(f"Dirección: {remoto_url}" if remoto_url else
                        "La dirección aparece aquí y en la barra cuando está activo."))

        # sistema
        self.inicio = QLineEdit(config["pagina_inicio"])
        self.ocultar = QCheckBox("Ocultar Estante X mientras juegas y volver al cerrar el juego")
        self.ocultar.setChecked(config["minimizar_al_jugar"])
        self.completa = QCheckBox("Abrir en pantalla completa")
        self.completa.setChecked(config["pantalla_completa"])
        self.autoinicio = QCheckBox("Iniciar al encender la PC (al entrar a la sesión)")
        self.autoinicio.setChecked(autostart_enabled())
        si = QWidget()
        f = QFormLayout(si)
        f.addRow("Página de inicio del navegador", self.inicio)
        f.addRow(self.ocultar)
        f.addRow(self.completa)
        f.addRow(self.autoinicio)
        self.detectar = QCheckBox("Buscar juegos nuevos al iniciar y cada media hora (tú decides si se agregan)")
        self.detectar.setChecked(config["detectar_nuevos"])
        f.addRow(self.detectar)

        tabs = QTabWidget()
        for w, t in ((ap, "Apariencia"), (so, "Sonido"), (ma, "Mando"), (cl, "Clips"), (cu, "Cuentas"),
                     (st, "Streaming"), (re_, "Control remoto"), (si, "Sistema")):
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
        d = QFileDialog.getExistingDirectory(self, "Carpeta de música", str(Path.home()))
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
            igdb_id=self.igdb_id.text().strip(), igdb_secreto=self.igdb_sec.text().strip())

    def accept(self):
        if self.combo.currentData() == self.combo_clip.currentData():
            QMessageBox.warning(self, "Combinaciones repetidas",
                                "La captura y el clip necesitan combinaciones distintas (pestaña Mando).")
            return
        super().accept()
