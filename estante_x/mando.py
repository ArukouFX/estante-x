"""Lectura del mando a nivel del sistema (evdev) y capturas de pantalla.

Leer el mando desde aqui, y no solo desde la pagina, permite usar la combinacion de captura
mientras el juego esta abierto y manejar el navegador con el mando."""

import select
import threading
import time
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QObject, pyqtSignal

from . import plataforma
from .idiomas import N_

try:
    import evdev
    from evdev import ecodes as E
except ImportError:          # python-evdev es opcional (y no existe en Windows)
    evdev = None

try:                         # Windows: XInput, el sistema de mandos de Xbox
    import ctypes
    _xinput = None
    if plataforma.WINDOWS:   # pragma: no cover - solo en Windows
        for _dll in ("xinput1_4", "xinput1_3", "xinput9_1_0"):
            try:
                _xinput = ctypes.WinDLL(_dll)
                break
            except OSError:
                continue
except ImportError:
    _xinput = None

# hay lectura del mando a nivel del sistema (también con el juego abierto)
MANDO_SISTEMA = (_xinput is not None) if plataforma.WINDOWS else evdev is not None

COMBOS = {
    "compartir": N_("Botón Compartir (mandos Xbox Series)"),
    "vista_rb": N_("Vista + RB"),
    "vista_lb": N_("Vista + LB"),
    "guia_a": N_("Guía + A"),
}


class Mando(QObject):
    boton = pyqtSignal(str)          # a b x y lb rb vista menu guia l3 r3 arriba abajo izq der captura
    soltado = pyqtSignal(str)        # al soltar un botón (para arrastrar con el puntero)
    conectado = pyqtSignal(str)      # nombre del mando, o "" si no hay ninguno

    REPETIR = 0.17
    INICIO_REPETIR = 0.35

    def __init__(self, parent, combo="compartir", combo_clip="vista_lb"):
        super().__init__(parent)
        self.combo = combo
        self.combo_clip = combo_clip
        self._ultimo_clip = 0
        self.disponible = (_xinput is not None) if plataforma.WINDOWS else evdev is not None
        self._devs = {}
        self._held = set()
        self._dir = {}            # direccion -> (inicio, ultima emision)
        self._ultima_captura = 0
        # ejes analógicos: sticks de -1 a 1 (y hacia abajo positivo) y gatillos de 0 a 1
        self.ejes = {"lx": 0.0, "ly": 0.0, "rx": 0.0, "ry": 0.0, "lt": 0.0, "rt": 0.0}
        # con el puntero activo, el stick izquierdo mueve el puntero y no emite direcciones
        self.puntero_activo = False
        self._vibrar = None
        if self.disponible:
            objetivo = self._run_xinput if plataforma.WINDOWS else self._run
            threading.Thread(target=objetivo, daemon=True).start()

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
                self._soltar(b)
            elif ev.value == 1:
                self._pulsar(b)
        elif ev.type == E.EV_ABS:
            if ev.code in (E.ABS_HAT0X, E.ABS_HAT0Y):
                neg, pos = ("izq", "der") if ev.code == E.ABS_HAT0X else ("arriba", "abajo")
                self._set_dir(neg, ev.value < 0)
                self._set_dir(pos, ev.value > 0)
            elif ev.code in (E.ABS_X, E.ABS_Y):
                v = self._norm(dev, ev.code, ev.value)
                self.ejes["lx" if ev.code == E.ABS_X else "ly"] = v
                neg, pos = ("izq", "der") if ev.code == E.ABS_X else ("arriba", "abajo")
                self._set_dir(neg, v < -0.6, stick=True)
                self._set_dir(pos, v > 0.6, stick=True)
            elif ev.code in (E.ABS_RX, E.ABS_RY):
                self.ejes["rx" if ev.code == E.ABS_RX else "ry"] = self._norm(dev, ev.code, ev.value)
            elif ev.code in (E.ABS_Z, E.ABS_RZ, E.ABS_BRAKE, E.ABS_GAS):
                try:
                    info = dev.absinfo(ev.code)
                    v = (ev.value - info.min) / ((info.max - info.min) or 1)
                except OSError:
                    v = 0.0
                self.ejes["lt" if ev.code in (E.ABS_Z, E.ABS_BRAKE) else "rt"] = max(0.0, min(1.0, v))

    def _pulsar(self, b):
        self._held.add(b)
        if self._es_captura(b):
            return
        if b in ("arriba", "abajo", "izq", "der"):
            self._dir[b] = [time.time(), time.time()]
        if b != "compartir":
            self.boton.emit(b)

    def _soltar(self, b):
        self._held.discard(b)
        self._dir.pop(b, None)
        self.soltado.emit(b)

    def pulsado(self, b):
        return b in self._held

    # ----- vibración
    def vibrar(self, fuerza=0.5, ms=120):
        """Vibración breve; si el mando o el sistema no la admiten, no hace nada."""
        if plataforma.WINDOWS:                     # pragma: no cover - solo en Windows
            if _xinput is None:
                return

            class Vib(ctypes.Structure):
                _fields_ = [("izq", ctypes.c_ushort), ("der", ctypes.c_ushort)]
            v = int(65535 * max(0.0, min(1.0, fuerza)))

            def correr():
                for i in range(4):
                    _xinput.XInputSetState(i, ctypes.byref(Vib(v, v)))
                time.sleep(ms / 1000)
                for i in range(4):
                    _xinput.XInputSetState(i, ctypes.byref(Vib(0, 0)))
            threading.Thread(target=correr, daemon=True).start()
            return
        dev = next((d for d in getattr(self, "_activos", []) if E.EV_FF in d.capabilities()), None)
        if dev is None:
            return
        try:
            fuerte = int(0xFFFF * max(0.0, min(1.0, fuerza)))
            efecto = evdev.ff.Effect(E.FF_RUMBLE, -1, 0, evdev.ff.Trigger(0, 0),
                                     evdev.ff.Replay(ms, 0),
                                     evdev.ff.EffectType(ff_rumble_effect=evdev.ff.Rumble(
                                         strong_magnitude=fuerte, weak_magnitude=fuerte)))
            if self._vibrar is not None:
                try:
                    dev.erase_effect(self._vibrar)
                except OSError:
                    pass
            self._vibrar = dev.upload_effect(efecto)
            dev.write(E.EV_FF, self._vibrar, 1)
        except (OSError, AttributeError, TypeError):
            pass

    # ----- Windows (XInput)
    XINPUT = {0x0001: "arriba", 0x0002: "abajo", 0x0004: "izq", 0x0008: "der", 0x0010: "menu",
              0x0020: "vista", 0x0040: "l3", 0x0080: "r3", 0x0100: "lb", 0x0200: "rb",
              0x0400: "guia", 0x1000: "a", 0x2000: "b", 0x4000: "x", 0x8000: "y"}

    def _run_xinput(self):                         # pragma: no cover - solo en Windows
        class Gamepad(ctypes.Structure):
            _fields_ = [("wButtons", ctypes.c_ushort), ("bLeftTrigger", ctypes.c_ubyte),
                        ("bRightTrigger", ctypes.c_ubyte), ("sThumbLX", ctypes.c_short),
                        ("sThumbLY", ctypes.c_short), ("sThumbRX", ctypes.c_short),
                        ("sThumbRY", ctypes.c_short)]

        class Estado(ctypes.Structure):
            _fields_ = [("dwPacketNumber", ctypes.c_uint), ("Gamepad", Gamepad)]
        # la función sin nombre 100 (XInputGetStateEx) también informa el botón Guía
        try:
            leer = _xinput[100]
        except (AttributeError, OSError):
            leer = _xinput.XInputGetState
        previo, conectado = 0, None
        while True:
            st = Estado()
            indice = next((i for i in range(4) if leer(i, ctypes.byref(st)) == 0), None)
            nombre = "Xbox" if indice is not None else ""
            if nombre != conectado:
                conectado = nombre
                self.conectado.emit(nombre)
            if indice is None:
                time.sleep(1)
                continue
            botones = st.Gamepad.wButtons
            for bit, b in self.XINPUT.items():
                if botones & bit and not previo & bit:
                    self._pulsar(b)
                elif previo & bit and not botones & bit:
                    self._soltar(b)
            previo = botones
            x, y = st.Gamepad.sThumbLX / 32768, -st.Gamepad.sThumbLY / 32768
            self.ejes.update(lx=x, ly=y, rx=st.Gamepad.sThumbRX / 32768, ry=-st.Gamepad.sThumbRY / 32768,
                             lt=st.Gamepad.bLeftTrigger / 255, rt=st.Gamepad.bRightTrigger / 255)
            self._set_dir("izq", x < -0.6, stick=True)
            self._set_dir("der", x > 0.6, stick=True)
            self._set_dir("arriba", y < -0.6, stick=True)
            self._set_dir("abajo", y > 0.6, stick=True)
            self._repetir()
            time.sleep(1 / 60)

    def _set_dir(self, d, activo, stick=False):
        key = d + ("_s" if stick else "")
        if stick and self.puntero_activo:
            activo = False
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
    return plataforma.captura_pantalla(destino)


def aviso_captura():
    """Sonido corto de obturador, si el sistema tiene uno."""
    plataforma.sonido_obturador()


def nombre_captura():
    return datetime.now().strftime("%Y%m%d-%H%M%S") + ".png"
