"""Perfiles: cada persona tiene sus favoritos, estados, tiempo jugado, notas, logros, retos y
apariencia. El catálogo de juegos (y su arte) es compartido."""

import hashlib
import getpass
import os
import secrets
import shutil
import uuid
from datetime import datetime

from .rutas import CONF_DIR, GAMES_FILE, PROGRESO_FILE, load_json, save_json
from .idiomas import tr

PERFILES_FILE = CONF_DIR / "perfiles.json"
PERFILES_DIR = CONF_DIR / "perfiles"

# datos del juego que son de cada perfil
PERSONALES = ("favorito", "estado", "tiempo", "ultima", "notas", "_m")   # _m: fechas de cambio (sincronización)
# ajustes que son de cada perfil (el resto es del equipo)
CONFIG_PERSONAL = ("tema", "ambiente", "sonidos", "musica", "volumen", "carpeta_musica", "escala",
                   "ayudas_mando", "temporadas", "animacion_inicio", "videos_fondo", "idioma",
                   "estantes_auto", "resumen_visto", "vista", "tamano_texto", "contraste",
                   "menos_movimiento", "acento_portada")
COLORES = ["#e8a24a", "#5ec8f2", "#c86bff", "#6fd3a0", "#ff6b81", "#f2d45e", "#8aa1ff", "#ff9f5e"]


def ahora():
    return datetime.now().isoformat(timespec="seconds")


def carpeta(pid):
    return PERFILES_DIR / pid


def _nombre_usuario():
    try:
        if os.name == "nt":
            return getpass.getuser().capitalize()
        import pwd
        g = pwd.getpwuid(os.getuid())
        nombre = (g.pw_gecos or "").split(",")[0].strip()
        return (nombre.split()[0] if nombre else g.pw_name).capitalize()
    except (KeyError, IndexError, OSError, ImportError):
        return tr("Jugador")


def hash_pin(pin, sal):
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), bytes.fromhex(sal), 120_000).hex()


def cargar():
    """Lee los perfiles. La primera vez convierte los datos existentes en el primer perfil."""
    data = load_json(PERFILES_FILE, None)
    if data and data.get("lista"):
        return data
    pid = uuid.uuid4().hex[:8]
    d = carpeta(pid)
    d.mkdir(parents=True, exist_ok=True)
    # mover lo personal del catálogo al perfil
    juegos = load_json(GAMES_FILE, [])
    personal = {}
    for g in juegos:
        p = {k: g.pop(k) for k in PERSONALES if k in g}
        if p:
            personal[g["id"]] = p
    save_json(d / "personal.json", personal)
    if juegos:
        save_json(GAMES_FILE, juegos)
    if PROGRESO_FILE.exists():
        shutil.move(str(PROGRESO_FILE), d / "progreso.json")
    cfg = load_json(CONF_DIR / "config.json", {})
    save_json(d / "config.json", {k: cfg[k] for k in CONFIG_PERSONAL if k in cfg})
    data = {"ultimo": None, "lista": [{"id": pid, "nombre": _nombre_usuario(), "color": COLORES[0],
                                       "pin": "", "sal": ""}]}
    save_json(PERFILES_FILE, data)
    return data


def guardar(data):
    save_json(PERFILES_FILE, data)


def crear(data, nombre, color, pin=""):
    pid = uuid.uuid4().hex[:8]
    p = {"id": pid, "nombre": nombre.strip() or tr("Jugador"), "color": color or COLORES[len(data["lista"]) % len(COLORES)],
         "pin": "", "sal": "", "m": ahora()}
    poner_pin(p, pin)
    data["lista"].append(p)
    carpeta(pid).mkdir(parents=True, exist_ok=True)
    guardar(data)
    return p


def poner_pin(p, pin):
    if pin:
        p["sal"] = secrets.token_hex(16)
        p["pin"] = hash_pin(pin, p["sal"])
    else:
        p["pin"] = p["sal"] = ""


def verificar(p, pin):
    if not p.get("pin"):
        return True
    return secrets.compare_digest(hash_pin(pin or "", p["sal"]), p["pin"])


def borrar(data, pid):
    data["lista"] = [p for p in data["lista"] if p["id"] != pid]
    data.setdefault("borrados", {})[pid] = ahora()     # para que la sincronización lo borre en los demás equipos
    shutil.rmtree(carpeta(pid), ignore_errors=True)
    if data.get("ultimo") == pid:
        data["ultimo"] = None
    guardar(data)


def buscar(data, pid):
    return next((p for p in data["lista"] if p["id"] == pid), None)


def publico(p):
    """Lo que la interfaz puede ver de un perfil (nunca el PIN)."""
    return {"id": p["id"], "nombre": p["nombre"], "color": p["color"], "pin": bool(p.get("pin"))}


# ---------------------------------------------------------------- datos de cada perfil

def separar(games):
    """Divide los juegos en catálogo compartido y datos personales."""
    catalogo, personal = [], {}
    for g in games:
        catalogo.append({k: v for k, v in g.items() if k not in PERSONALES})
        p = {k: g[k] for k in PERSONALES if g.get(k) not in (None, "", 0, False)}
        if p:
            personal[g["id"]] = p
    return catalogo, personal


def unir(catalogo, personal):
    for g in catalogo:
        for k in PERSONALES:
            g.pop(k, None)
        g.update(personal.get(g["id"], {}))
    return catalogo
