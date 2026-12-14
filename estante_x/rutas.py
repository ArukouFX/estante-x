"""Rutas, ajustes por defecto, lectura y escritura de datos, y migracion desde mi-launcher."""

import json
import shlex
import shutil
import sys
from pathlib import Path

from . import plataforma
from .idiomas import N_

APP = "estante-x"
NOMBRE = "Estante X"
VERSION = "1.0.0"
# Control remoto, sincronización y streaming: ocultos en la 1.0 hasta que vuelvan en una versión futura.
# El código se conserva; poner True los vuelve a mostrar.
CONECTIVIDAD = False

HOME = Path.home()
CONF_DIR = plataforma.dir_config(APP)
DATA_DIR = plataforma.dir_datos(APP)
GAMES_FILE = CONF_DIR / "juegos.json"
CONFIG_FILE = CONF_DIR / "config.json"
PROGRESO_FILE = CONF_DIR / "progreso.json"
ART_DIR = DATA_DIR / "arte"
CAPTURAS_DIR = DATA_DIR / "capturas"
CLIPS_DIR = DATA_DIR / "clips"
MINIATURAS_DIR = DATA_DIR / "miniaturas"
AUTOSTART_FILE = HOME / ".config" / "autostart" / f"{APP}.desktop"
WEB_DIR = Path(__file__).resolve().parent / "web"
ICONO = WEB_DIR / "icono.svg"
PROYECTO_DIR = Path(__file__).resolve().parent.parent

OLD_CONF = HOME / ".config" / "mi-launcher"
OLD_DATA = HOME / ".local" / "share" / "mi-launcher"
OLD_AUTOSTART = HOME / ".config" / "autostart" / "mi-launcher.desktop"

HOME_PAGE_DEFAULT = "https://duckduckgo.com"

DEFAULT_CONFIG = {
    "pagina_inicio": HOME_PAGE_DEFAULT,
    "minimizar_al_jugar": True,
    "pantalla_completa": True,
    "tema": "madera",
    "ambiente": "auto",
    "sonidos": True,
    "musica": True,
    "volumen": 50,
    "carpeta_musica": "",
    "ayudas_mando": True,
    "escala": 100,
    "combo_captura": "compartir",
    "remoto": False,
    "remoto_puerto": 8765,
    "remoto_pin": "",
    "clips": True,
    "clips_segundos": 30,
    "clips_dias": 30,
    "clips_limite_gb": 10,
    "combo_clip": "vista_lb",
    "sunshine_auto": True,
    "temporadas": True,
    "animacion_inicio": True,
    "videos_fondo": True,
    "detectar_nuevos": True,
    "carpetas_roms": [],
    "ignorados": [],
    "steam_api_key": "",
    "steam_id": "",
    "ra_usuario": "",
    "ra_clave": "",
    "igdb_id": "",
    "igdb_secreto": "",
    "idioma": "",
    "estantes_auto": ["casi", "corto", "sin_abrir", "olvidados", "linux"],
    "resumen_visto": 0,
    "protondb": True,
    "discord": False,
    "discord_id": "",
    "guardados": True,
    "guardados_copias": 10,
    "guardados_limite_mb": 500,
    "sincro": False,
    "sincro_codigo": "",
    "equipo_id": "",
    "modo_ligero": "auto",
    "puntero_velocidad": 5,
    "puntero_zona": 15,
    "puntero_invertir": False,
    "puntero_iman": True,
    "vibracion": True,
    "vista": "estanteria",
    "tamano_texto": "normal",
    "contraste": False,
    "menos_movimiento": False,
    "acento_portada": False,
    "asistente_visto": False,
    "forzar_gpu": True,
}

ESTADOS = {"": N_("Sin estado"), "pendiente": N_("Pendiente"), "jugando": N_("En curso"),
           "completado": N_("Completado"), "abandonado": N_("Abandonado")}


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    tmp.replace(path)


def migrar_desde_mi_launcher():
    """Copia catalogo, ajustes, arte y sesion del navegador de la version anterior.
    No borra nada de mi-launcher. Devuelve True si migro algo."""
    if CONF_DIR.exists() or not OLD_CONF.exists():
        return False
    shutil.copytree(OLD_CONF, CONF_DIR)
    for sub in ("arte", "web"):
        src = OLD_DATA / sub
        if src.exists() and not (DATA_DIR / sub).exists():
            shutil.copytree(src, DATA_DIR / sub, ignore_dangling_symlinks=True)
    # las rutas de arte descargado apuntaban a la carpeta vieja
    games = load_json(GAMES_FILE, [])
    old, new = str(OLD_DATA), str(DATA_DIR)
    for g in games:
        for k in ("portada", "fondo"):
            if isinstance(g.get(k), str) and g[k].startswith(old):
                g[k] = new + g[k][len(old):]
    save_json(GAMES_FILE, games)
    if OLD_AUTOSTART.exists():
        OLD_AUTOSTART.unlink()
        set_autostart(True)
    return True


def icono_app():
    """Icono de Estante X; si Qt no puede leer SVG, el icono genérico de juegos del tema."""
    from PyQt6.QtGui import QIcon
    ic = QIcon(str(ICONO))
    return QIcon.fromTheme("applications-games") if ic.pixmap(32).isNull() else ic


def comando_lanzar():
    """Comando con el que se arranca Estante X (para el inicio automatico)."""
    if plataforma.EMPAQUETADO:
        return f'"{sys.executable}"'
    if plataforma.WINDOWS:
        pyw = Path(sys.executable).with_name("pythonw.exe")
        return f'"{pyw if pyw.exists() else sys.executable}" -m estante_x'
    if plataforma.FLATPAK:
        return "flatpak run io.github.ArukouFX.EstanteX"
    local = PROYECTO_DIR / APP
    if local.is_file():
        return shlex.quote(str(local))
    exe = shutil.which(APP)
    if exe:
        return shlex.quote(exe)
    return f"{shlex.quote(sys.executable)} -m estante_x"


def autostart_enabled():
    if plataforma.WINDOWS:
        return plataforma.autostart_windows_activo(NOMBRE)
    return AUTOSTART_FILE.exists()


def set_autostart(enabled):
    if plataforma.WINDOWS:
        cmd = comando_lanzar()
        if " -m " in cmd and not plataforma.EMPAQUETADO:
            cmd = f'cmd /c "set PYTHONPATH={PROYECTO_DIR}&& {cmd}"'
        plataforma.autostart_windows(enabled, NOMBRE, cmd)
        return
    if enabled:
        AUTOSTART_FILE.parent.mkdir(parents=True, exist_ok=True)
        cmd = comando_lanzar()
        if " -m " in cmd:
            cmd = f"env PYTHONPATH={shlex.quote(str(PROYECTO_DIR))} {cmd}"
        AUTOSTART_FILE.write_text(
            "[Desktop Entry]\nType=Application\nName=Estante X\n"
            f"Exec={cmd}\nIcon={ICONO}\nX-KDE-autostart-phase=2\n",
            encoding="utf-8")
    elif AUTOSTART_FILE.exists():
        AUTOSTART_FILE.unlink()
