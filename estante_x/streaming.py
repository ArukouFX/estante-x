"""Integración con Sunshine (servidor de streaming) para jugar desde otro equipo con Moonlight,
y datos para Wake-on-LAN."""

import json
import os
import shutil
import subprocess
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage

from . import plataforma
from .rutas import comando_lanzar

HOME = Path.home()
SUNSHINE_DIRS = ([Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Sunshine" / "config"]
                 if plataforma.WINDOWS else
                 [HOME / ".config" / "sunshine", HOME / ".var/app/dev.lizardbyte.app.Sunshine/config/sunshine"])
SERVICIOS = ["sunshine", "app-dev.lizardbyte.app.Sunshine"]
MARCA = "estante-x"           # carpeta de portadas que identifica las entradas propias
WEB_UI = "https://localhost:47990"


def _systemctl(*args):
    if plataforma.WINDOWS:
        return None
    try:
        return subprocess.run(["systemctl", "--user", *args], capture_output=True, text=True,
                              timeout=15)
    except (OSError, subprocess.SubprocessError):
        return None


def carpeta():
    for d in SUNSHINE_DIRS:
        if d.is_dir():
            return d
    return SUNSHINE_DIRS[0]


def instalado():
    if plataforma.WINDOWS:
        return (SUNSHINE_DIRS[0].parent / "sunshine.exe").exists()
    if shutil.which("sunshine"):
        return True
    r = subprocess.run(["flatpak", "info", "dev.lizardbyte.app.Sunshine"], capture_output=True) \
        if shutil.which("flatpak") else None
    return bool(r and r.returncode == 0)


def servicio_activo():
    if plataforma.WINDOWS:                          # pragma: no cover - solo en Windows
        r = subprocess.run(["sc", "query", "SunshineService"], capture_output=True, text=True)
        return "SunshineService" if "RUNNING" in r.stdout else ""
    for s in SERVICIOS:
        r = _systemctl("is-active", s)
        if r and r.stdout.strip() == "active":
            return s
    return ""


def estado():
    return {"instalado": instalado(), "activo": bool(servicio_activo()),
            "apps": str(carpeta() / "apps.json"), "web": WEB_UI}


def _portada_png(g, destino):
    src = g.get("portada")
    if not src or not Path(src).exists():
        return ""
    img = QImage(src)
    if img.isNull():
        return ""
    destino.parent.mkdir(parents=True, exist_ok=True)
    img.scaled(600, 800, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
               Qt.TransformationMode.SmoothTransformation).save(str(destino), "PNG")
    return str(destino)


def sincronizar(games, icono):
    """Escribe en apps.json una entrada para Estante X y otra por juego, conservando las apps
    que el usuario haya creado a mano. Devuelve (cantidad, reiniciado)."""
    base = carpeta()
    apps_file = base / "apps.json"
    covers = base / "covers" / MARCA
    try:
        data = json.loads(apps_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {"env": {}, "apps": [{"name": "Desktop", "image-path": "desktop.png"}]}
    propias = str(covers)
    data["apps"] = [a for a in data.get("apps", [])
                    if not str(a.get("image-path", "")).startswith(propias)]
    cmd = comando_lanzar()
    flatpak = str(base).startswith(str(HOME / ".var/app"))
    pre = "flatpak-spawn --host " if flatpak else ""
    separar = "" if plataforma.WINDOWS else "setsid "

    portada_app = covers / "estante-x.png"
    covers.mkdir(parents=True, exist_ok=True)
    img = QImage(str(icono))
    if not img.isNull():
        img.scaled(600, 800, Qt.AspectRatioMode.KeepAspectRatio,
                   Qt.TransformationMode.SmoothTransformation).save(str(portada_app), "PNG")
    data["apps"].append({"name": "Estante X", "output": "", "detached": [f"{pre}{separar}{cmd} --mostrar"],
                         "image-path": str(portada_app)})
    for g in sorted(games, key=lambda x: x["nombre"].lower()):
        png = _portada_png(g, covers / f"{g['id']}.png") or str(portada_app)
        data["apps"].append({"name": g["nombre"], "output": "",
                             "detached": [f"{pre}{separar}{cmd} --jugar {g['id']}"],
                             "image-path": png})
    base.mkdir(parents=True, exist_ok=True)
    tmp = apps_file.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(apps_file)
    servicio = servicio_activo()
    if servicio and not plataforma.WINDOWS:
        _systemctl("restart", servicio)
    # en Windows Sunshine corre como servicio del sistema: reiniciarlo pide permisos de administrador
    return len(games), bool(servicio) and not plataforma.WINDOWS


# ---------------------------------------------------------------- Wake-on-LAN

def interfaz_por_defecto():
    try:
        for linea in Path("/proc/net/route").read_text().splitlines()[1:]:
            campos = linea.split()
            if campos[1] == "00000000":
                return campos[0]
    except OSError:
        pass
    return ""


def datos_wol():
    if plataforma.WINDOWS:                          # pragma: no cover - solo en Windows
        return _datos_wol_windows()
    iface = interfaz_por_defecto()
    mac = ""
    if iface:
        try:
            mac = (Path("/sys/class/net") / iface / "address").read_text().strip()
        except OSError:
            pass
    cableada = bool(iface) and not (Path("/sys/class/net") / iface / "wireless").exists()
    return {"interfaz": iface, "mac": mac, "cableada": cableada,
            "comando": f"wakeonlan {mac}" if mac else ""}


def _datos_wol_windows():                          # pragma: no cover - solo en Windows
    """MAC de la interfaz con puerta de enlace, según PowerShell."""
    ps = ("Get-NetIPConfiguration | Where-Object {$_.IPv4DefaultGateway} | Select-Object -First 1 | "
          "ForEach-Object { $a = Get-NetAdapter -InterfaceIndex $_.InterfaceIndex; "
          "\"$($a.Name)|$($a.MacAddress)|$($a.PhysicalMediaType)\" }")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True,
                           text=True, timeout=20)
        nombre, mac, medio = (r.stdout.strip().split("|") + ["", "", ""])[:3]
    except (OSError, subprocess.SubprocessError):
        nombre, mac, medio = "", "", ""
    mac = mac.replace("-", ":").lower()
    return {"interfaz": nombre, "mac": mac, "cableada": "802.3" in medio,
            "comando": f"wakeonlan {mac}" if mac else ""}
