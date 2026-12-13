"""Descarga en segundo plano de datos y arte: Steam, portadas de Heroic y miniaturas de libretro."""

import html
import json
import queue
import re
import threading
import time
import urllib.request
from urllib.parse import quote

from PyQt6.QtCore import QObject, pyqtSignal

from .importadores import steam_cache_art
from .rutas import ART_DIR
from .idiomas import STEAM, actual

UA = {"User-Agent": "Mozilla/5.0 estante-x"}


def _get(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def download(url, dest):
    data = _get(url)
    if len(data) < 2000:
        raise OSError("imagen vacia")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return str(dest)


def fetch_steam(appid):
    """Descripcion, generos y arte de un juego de Steam (en espanol)."""
    res = {"datos_steam": True}
    info = json.loads(_get(f"https://store.steampowered.com/api/appdetails?appids={appid}&l={STEAM[actual()]}")
                      .decode("utf-8")).get(str(appid), {})
    if info.get("success"):
        d = info["data"]
        desc = html.unescape(re.sub(r"<[^>]+>", " ", d.get("short_description", "")))
        res["descripcion"] = re.sub(r"\s+", " ", desc).strip()
        res["genero"] = ", ".join(g["description"] for g in d.get("genres", []))
    cdn = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}"
    hero = steam_cache_art(appid, "library_hero")
    if not hero:
        try:
            hero = download(f"{cdn}/library_hero.jpg", ART_DIR / f"{appid}_hero.jpg")
        except OSError:
            hero = ""
    if hero:
        res["fondo"] = hero
    try:
        res["portada_descargada"] = download(f"{cdn}/library_600x900_2x.jpg",
                                             ART_DIR / f"{appid}_portada.jpg")
    except OSError:
        pass
    return res


def fetch_urls(gid, portada_url, fondo_url):
    res = {"datos_arte": True}
    for key, url in (("portada_descargada", portada_url), ("fondo", fondo_url)):
        if not url:
            continue
        ext = ".png" if url.lower().split("?")[0].endswith(".png") else ".jpg"
        try:
            res[key] = download(url, ART_DIR / f"{gid}_{key[:6]}{ext}")
        except OSError:
            pass
    return res


def fetch_libretro(gid, sistema, nombre):
    """Caratula desde el repositorio de miniaturas de libretro (por nombre de ROM)."""
    res = {"datos_arte": True}
    limpio = re.sub(r'[&*/:`<>?\\|"]', "_", nombre)
    url = (f"https://thumbnails.libretro.com/{quote(sistema)}/Named_Boxarts/"
           f"{quote(limpio)}.png")
    try:
        res["portada_descargada"] = download(url, ART_DIR / f"{gid}_portada.png")
    except OSError:
        pass
    return res


class Descargas(QObject):
    """Cola de descargas de uno en uno, para no saturar la red ni las APIs."""
    listo = pyqtSignal(str, dict)

    def __init__(self, parent):
        super().__init__(parent)
        self.q = queue.Queue()
        threading.Thread(target=self._run, daemon=True).start()

    def pedir(self, gid, tipo, *args):
        self.q.put((gid, tipo, args))

    def _run(self):
        while True:
            gid, tipo, args = self.q.get()
            try:
                if tipo == "steam":
                    res = fetch_steam(*args)
                elif tipo == "urls":
                    res = fetch_urls(gid, *args)
                else:
                    res = fetch_libretro(gid, *args)
                self.listo.emit(gid, res)
            except (OSError, ValueError, KeyError):
                pass
            time.sleep(1.2)
