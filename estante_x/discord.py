"""Estado en Discord (Rich Presence) por el canal local de Discord, sin bibliotecas externas.

Hace falta el «ID de aplicación» de una aplicación de Discord (discord.com/developers/applications);
su nombre es lo que Discord muestra como «Jugando a …». Si Discord no está abierto, no pasa nada."""

import json
import os
import queue
import socket
import struct
import threading
import time
import uuid
from pathlib import Path

from . import plataforma


def _rutas_socket():
    if plataforma.WINDOWS:
        return [rf"\\.\pipe\discord-ipc-{i}" for i in range(10)]
    bases = [os.environ.get(k) for k in ("XDG_RUNTIME_DIR", "TMPDIR", "TMP", "TEMP")] + ["/tmp"]
    sub = ["", "app/com.discordapp.Discord", "app/com.discordapp.DiscordCanary", "snap.discord",
           ".flatpak/dev.vencord.Vesktop/xdg-run", "app/dev.vencord.Vesktop"]
    rutas = []
    for b in filter(None, bases):
        for s in sub:
            for i in range(10):
                rutas.append(str(Path(b) / s / f"discord-ipc-{i}"))
    return rutas


class _Canal:
    def __init__(self, ruta):
        self.ruta = ruta
        if plataforma.WINDOWS:
            self.f = open(ruta, "r+b", buffering=0)
            self.sock = None
        else:
            self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.sock.settimeout(3)
            self.sock.connect(ruta)

    def enviar(self, op, datos):
        cuerpo = json.dumps(datos).encode()
        paquete = struct.pack("<II", op, len(cuerpo)) + cuerpo
        if self.sock:
            self.sock.sendall(paquete)
        else:
            self.f.write(paquete)

    def recibir(self):
        cab = self._leer(8)
        op, n = struct.unpack("<II", cab)
        return op, json.loads(self._leer(n) or b"{}")

    def _leer(self, n):
        datos = b""
        while len(datos) < n:
            parte = self.sock.recv(n - len(datos)) if self.sock else self.f.read(n - len(datos))
            if not parte:
                raise OSError("canal cerrado")
            datos += parte
        return datos

    def cerrar(self):
        try:
            if self.sock:
                self.sock.close()
            else:
                self.f.close()
        except OSError:
            pass


def conectar(client_id):
    for ruta in _rutas_socket():
        if not plataforma.WINDOWS and not os.path.exists(ruta):
            continue
        try:
            c = _Canal(ruta)
            c.enviar(0, {"v": 1, "client_id": str(client_id)})
            op, r = c.recibir()
            if r.get("evt") == "READY":
                return c
            c.cerrar()
        except OSError:
            continue
    return None


def actividad(nombre, inicio, imagen="", estado=""):
    act = {"details": nombre[:128], "timestamps": {"start": int(inicio)},
           "assets": {"large_image": imagen or "estante-x", "large_text": nombre[:128]}}
    if estado:
        act["state"] = estado[:128]
    return act


class Presencia:
    """Envía el estado desde un hilo propio para no frenar la interfaz."""

    def __init__(self):
        self.cola = queue.Queue()
        self.client_id = ""
        threading.Thread(target=self._bucle, daemon=True).start()

    def poner(self, client_id, nombre, inicio=None, imagen="", estado=""):
        self.client_id = client_id
        self.cola.put(("poner", actividad(nombre, inicio or time.time(), imagen, estado)))

    def quitar(self):
        self.cola.put(("quitar", None))

    def _bucle(self):
        canal = None
        while True:
            accion, act = self.cola.get()
            for _ in range(2):              # un reintento si Discord se reinició
                try:
                    if canal is None:
                        if not self.client_id:
                            break
                        canal = conectar(self.client_id)
                        if canal is None:
                            break
                    canal.enviar(1, {"cmd": "SET_ACTIVITY", "nonce": uuid.uuid4().hex,
                                     "args": {"pid": os.getpid(), "activity": act if accion == "poner" else None}})
                    canal.recibir()
                    break
                except (OSError, ValueError, struct.error):
                    if canal:
                        canal.cerrar()
                    canal = None
