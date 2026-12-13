"""Lectura del mando a nivel del sistema (evdev) y capturas de pantalla.

Leer el mando desde aqui, y no solo desde la pagina, permite usar la combinacion de captura
mientras el juego esta abierto y manejar el navegador con el mando."""

import os
import select
import shutil
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QObject, pyqtSignal

from .idiomas import N_

try:
    import evdev
    from evdev import ecodes as E
except ImportError:          # python-evdev es opcional
    evdev = None

COMBOS = {
    "compartir": N_("Botón Compartir (mandos Xbox Series)"),
    "vista_rb": N_("Vista + RB"),
    "vista_lb": N_("Vista + LB"),
    "guia_a": N_("Guía + A"),
}


class Mando(QObject):
    boton = pyqtSignal(str)          # a b x y lb rb vista menu guia l3 r3 arriba abajo izq der captura
    conectado = pyqtSignal(str)      # nombre del mando, o "" si no hay ninguno

    REPETIR = 0.17
    INICIO_REPETIR = 0.35

    def __init__(self, parent, combo="compartir", combo_clip="vista_lb"):
        super().__init__(parent)
        self.combo = combo
        self.combo_clip = combo_clip
        self._ultimo_clip = 0
        self.disponible = evdev is not None
        self._devs = {}
        self._held = set()
        self._dir = {}            # direccion -> (inicio, ultima emision)
        self._ultima_captura = 0
        if self.disponible:
            threading.Thread(target=self._run, daemon=True).start()

    # ----- dispositivos
    def _buscar(self):
        vistos = set()
        for path in evdev.list_devices():
            vistos.add(path)
            if path in self._devs:
                continue
            try:
                d = evdev.InputDevice(path)
                keys = d.capabilities().get(E.EV_KEY, [])
                if E.BTN_SOUTH in keys or E.BTN_GAMEPAD in keys:
                    self._devs[path] = d
                else:
                    d.close()
            except OSError:
                pass
        for path in list(self._devs):
            if path not in vistos:
                self._devs.pop(path).close()
        # si hay un mando fisico, se ignoran los virtuales (Steam Input) para no duplicar
        fisicos = [d for d in self._devs.values() if "virtual" not in d.name.lower()]
        self._activos = fisicos or list(self._devs.values())
        self.conectado.emit(self._activos[0].name if self._activos else "")

    def _norm(self, dev, code, value):
        try:
            info = dev.absinfo(code)
        except OSError:
            return 0.0
        mid = (info.max + info.min) / 2
        rng = (info.max - info.min) / 2 or 1
        return (value - mid) / rng

    def _run(self):
        self._activos = []
        ultimo_scan = 0
        nombre_previo = None
        while True:
            if time.time() - ultimo_scan > 3:
                self._buscar()
                ultimo_scan = time.time()
            nombre = self._activos[0].name if self._activos else ""
            if nombre != nombre_previo:
                nombre_previo = nombre
            fds = {d.fd: d for d in self._activos}
            if not fds:
                time.sleep(1)
                continue
            try:
                r, _, _ = select.select(list(fds), [], [], 0.05)
            except (OSError, ValueError):
                ultimo_scan = 0
                continue
            for fd in r:
                dev = fds[fd]
                try:
                    for ev in dev.read():
                        self._evento(dev, ev)
                except OSError:
                    ultimo_scan = 0
            self._repetir()

    # ----- eventos
    def _evento(self, dev, ev):
        if ev.type == E.EV_KEY:
            nombres = {E.BTN_SOUTH: "a", E.BTN_EAST: "b", E.BTN_NORTH: "x", E.BTN_WEST: "y",
                       E.BTN_TL: "lb", E.BTN_TR: "rb", E.BTN_SELECT: "vista",
                       E.BTN_START: "menu", E.BTN_MODE: "guia", E.BTN_THUMBL: "l3",
                       E.BTN_THUMBR: "r3", E.KEY_RECORD: "compartir",
                       E.BTN_DPAD_UP: "arriba", E.BTN_DPAD_DOWN: "abajo",
                       E.BTN_DPAD_LEFT: "izq", E.BTN_DPAD_RIGHT: "der"}
            b = nombres.get(ev.code)
            if not b:
                return
            if ev.value == 0:
                self._held.discard(b)
                self._dir.pop(b, None)
                return
            if ev.value != 1:
                return
            self._held.add(b)
            if self._es_captura(b):
                return
            if b in ("arriba", "abajo", "izq", "der"):
                self._dir[b] = [time.time(), time.time()]
            if b != "compartir":
                self.boton.emit(b)
        elif ev.type == E.EV_ABS:
            if ev.code in (E.ABS_HAT0X, E.ABS_HAT0Y):
                neg, pos = ("izq", "der") if ev.code == E.ABS_HAT0X else ("arriba", "abajo")
                self._set_dir(neg, ev.value < 0)
                self._set_dir(pos, ev.value > 0)
            elif ev.code in (E.ABS_X, E.ABS_Y):
                v = self._norm(dev, ev.code, ev.value)
                neg, pos = ("izq", "der") if ev.code == E.ABS_X else ("arriba", "abajo")
                self._set_dir(neg, v < -0.6, stick=True)
                self._set_dir(pos, v > 0.6, stick=True)

    def _set_dir(self, d, activo, stick=False):
        key = d + ("_s" if stick else "")
        if activo and key not in self._dir:
            self._dir[key] = [time.time(), time.time()]
            self.boton.emit(d)
        elif not activo:
            self._dir.pop(key, None)

    def _repetir(self):
        ahora = time.time()
        for key, t in list(self._dir.items()):
            if ahora - t[0] > self.INICIO_REPETIR and ahora - t[1] > self.REPETIR:
                t[1] = ahora
                self.boton.emit(key.replace("_s", ""))

    def _coincide(self, combo, b):
        h = self._held
        return ((combo == "compartir" and b == "compartir") or
                (combo == "vista_rb" and b == "rb" and "vista" in h) or
                (combo == "vista_lb" and b == "lb" and "vista" in h) or
                (combo == "guia_a" and b == "a" and "guia" in h))

    def _es_captura(self, b):
        """Detecta las combinaciones de captura y de clip (y evita que cuenten como botón normal)."""
        if self._coincide(self.combo_clip, b):
            if time.time() - self._ultimo_clip > 3:
                self._ultimo_clip = time.time()
                self.boton.emit("clip")
            return True
        if self._coincide(self.combo, b):
            if time.time() - self._ultima_captura > 1.5:
                self._ultima_captura = time.time()
                self.boton.emit("captura")
            return True
        return False


# ---------------------------------------------------------------- capturas

def tomar_captura(destino: Path):
    """Captura la pantalla completa. Devuelve la ruta o None."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    opciones = []
    if shutil.which("spectacle"):
        opciones.append(["spectacle", "-b", "-n", "-m", "-o", str(destino)])
    if shutil.which("grim"):
        opciones.append(["grim", str(destino)])
    if shutil.which("gnome-screenshot"):
        opciones.append(["gnome-screenshot", "-f", str(destino)])
    if shutil.which("import"):
        opciones.append(["import", "-window", "root", str(destino)])
    for cmd in opciones:
        try:
            subprocess.run(cmd, timeout=15, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError):
            continue
        if destino.exists() and destino.stat().st_size > 0:
            return destino
    return None


def aviso_captura():
    """Sonido corto de obturador, si el sistema tiene uno."""
    for f in ("/usr/share/sounds/freedesktop/stereo/camera-shutter.oga",
              "/usr/share/sounds/ocean/stereo/screen-capture.oga"):
        if os.path.exists(f) and shutil.which("paplay"):
            subprocess.Popen(["paplay", f], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return


def nombre_captura():
    return datetime.now().strftime("%Y%m%d-%H%M%S") + ".png"
