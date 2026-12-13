"""Detección de juegos nuevos: revisa las mismas fuentes que el importador y devuelve los juegos que
todavía no están en la estantería. Nunca agrega nada: el usuario decide."""

from pathlib import Path

from .importadores import import_heroic, import_lutris, import_roms, import_steam


def detectar(games, config):
    conocidos = {g["comando"] for g in games}
    ignorados = set(config.get("ignorados", []))
    encontrados = []
    for fuente in (import_steam, import_lutris, import_heroic):
        try:
            encontrados += fuente()
        except (OSError, ValueError):
            pass
    for c in config.get("carpetas_roms", []):
        if Path(c.get("carpeta", "")).expanduser().is_dir():
            try:
                encontrados += import_roms(c["carpeta"], c["sistema"], c["plantilla"])
            except (OSError, KeyError):
                pass
    vistos, nuevos = set(), []
    for g in encontrados:
        if g["comando"] in conocidos or g["comando"] in ignorados or g["comando"] in vistos:
            continue
        vistos.add(g["comando"])
        nuevos.append(g)
    return nuevos
