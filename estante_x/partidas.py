"""Lanzar juegos con opciones de rendimiento y seguir su proceso hasta que se cierran."""

import os
import re
import shlex
import shutil
import time
from pathlib import Path

from . import plataforma

WINE_HELPERS = {"wineserver", "services.exe", "winedevice.exe", "plugplay.exe",
                "explorer.exe", "svchost.exe", "rpcss.exe", "conhost.exe", "start.exe",
                "tabtip.exe", "steam.exe"}
LAUNCHERS = ("heroic", "legendary", "gogdl", "nile", "xdg-open", "electron")


def scan_processes():
    """(pid, argumentos, grupo, nombre) de cada proceso del sistema."""
    return plataforma.procesos()


def steam_appid(g):
    m = re.search(r"steam://rungameid/(\d+)", g.get("comando", ""))
    return m.group(1) if m else None


def tipo_juego(g):
    c = g.get("comando", "")
    if steam_appid(g):
        return "steam"
    if "lutris:rungame" in c:
        return "lutris"
    if "heroic://" in c:
        return "heroic"
    return "propio"


def herramientas():
    if plataforma.WINDOWS:
        return {"gamemode": False, "mangohud": False, "gamescope": False}
    return {t: bool(shutil.which(b)) for t, b in
            (("gamemode", "gamemoderun"), ("mangohud", "mangohud"), ("gamescope", "gamescope"))}


def opciones_steam(r):
    """Linea para Propiedades > Opciones de lanzamiento de Steam."""
    pre = []
    entorno = ["=".join(x.strip() for x in l.split("=", 1)) for l in (r.get("entorno") or "").splitlines()
               if "=" in l and l.split("=", 1)[0].strip()]
    pre += entorno
    if r.get("gamemode"):
        pre.append("gamemoderun")
    if r.get("gamescope"):
        pre += ["gamescope", "-f", *(r.get("gamescope_args") or "").split(), "--"]
    if r.get("mangohud"):
        pre.append("mangohud")
    linea = " ".join(pre + ["%command%"] + ([r["argumentos"]] if r.get("argumentos") else []))
    return linea if pre or r.get("argumentos") else ""


def construir(g):
    """Argumentos y entorno para lanzar el juego segun sus opciones de rendimiento."""
    r = g.get("rendimiento") or {}
    env = os.environ.copy()
    for line in (r.get("entorno") or "").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            if k.strip():
                env[k.strip()] = os.path.expandvars(v.strip())
    extra = shlex.split(r.get("argumentos") or "")
    tipo = tipo_juego(g)
    if tipo == "steam":
        appid = steam_appid(g)
        steam = str(plataforma.steam_ruta_windows() / "steam.exe") if plataforma.WINDOWS else "steam"
        args = [steam, "-applaunch", appid, *extra] if extra else [steam, f"steam://rungameid/{appid}"]
        return args, env
    if plataforma.WINDOWS:
        extra = plataforma.dividir(r.get("argumentos") or "")
    args = plataforma.dividir(g["comando"])
    if tipo in ("lutris", "heroic"):
        return args, env      # esos launchers tienen su propia configuracion
    tools = herramientas()
    pre = []
    if r.get("gamemode") and tools["gamemode"]:
        pre.append("gamemoderun")
    if r.get("gamescope") and tools["gamescope"]:
        pre += ["gamescope", "-f", *shlex.split(r.get("gamescope_args") or ""), "--"]
    if r.get("mangohud") and tools["mangohud"]:
        pre.append("mangohud")
    return pre + args + extra, env


class Partida:
    """Sigue un juego lanzado: Steam por AppId, Lutris por su lutris-wrapper, Heroic por la
    carpeta de instalacion, y los demas por la sesion de procesos que crean."""

    def __init__(self, game, proc, before):
        self.game = game
        self.proc = proc
        self.before = before
        self.appid = steam_appid(game)
        self.tipo = tipo_juego(game)
        seguir = (game.get("seguir") or "").rstrip("/\\")
        self.seguir = Path(seguir).name.lower() if seguir else ""
        self.estado = "esperando"          # esperando -> abriendo -> jugando
        self.t0 = time.time()
        self.t_det = None
        self.inicio = None
        self.perdidas = 0
        self.foco_perdido = False
        self.activo_al_detectar = True

    def vivo(self, procs):
        if plataforma.WINDOWS:
            return self._vivo_windows(procs)
        if self.appid:
            tag = f"AppId={self.appid}"
            return any(tag in a for _, args, _, _ in procs for a in args)
        if self.tipo == "lutris":
            return any(pid not in self.before and any("lutris-wrapper" in a for a in args[:2])
                       for pid, args, _, _ in procs)
        if self.tipo == "heroic":
            if not self.seguir:
                return False
            for pid, args, _, comm in procs:
                if comm.lower().startswith(LAUNCHERS):
                    continue
                joined = " ".join(args).replace("\\", "/").lower()
                if f"/{self.seguir}/" in joined:
                    return True
            return False
        if self.proc.poll() is None:
            return True
        sid = self.proc.pid
        return any(s == sid and comm.lower() not in WINE_HELPERS for _, _, s, comm in procs)

    def _vivo_windows(self, procs):                # pragma: no cover - solo en Windows
        if self.appid:
            return str(plataforma.steam_juego_activo()) == str(self.appid)
        if self.tipo == "heroic" and self.seguir:
            return any(f"\\{self.seguir}\\" in " ".join(args).lower() for _, args, _, _ in procs)
        if self.proc.poll() is None:
            return True
        return plataforma.desciende_de(procs, self.proc.pid)
