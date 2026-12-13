"""Compatibilidad de los juegos de Steam con Linux: si tienen versión nativa (tienda de Steam) y,
si no, la calificación de ProtonDB (cómo funcionan con Proton según los informes de la comunidad)."""

import time

from . import externos, plataforma

# orden de mejor a peor; «nativo» significa que hay versión para Linux
NIVELES = ("nativo", "platinum", "gold", "silver", "bronze", "borked", "pending")
BUENOS = ("nativo", "platinum", "gold")


def disponible():
    return not plataforma.WINDOWS


def nativo_linux(appid):
    def pedir():
        d = externos._get(f"https://store.steampowered.com/api/appdetails?appids={appid}&filters=platforms")
        info = d.get(str(appid), {})
        if not info.get("success"):
            return None
        return bool(info["data"].get("platforms", {}).get("linux"))
    return externos._cache(f"plataformas_{appid}", 24 * 30, pedir)


def protondb(appid):
    def pedir():
        try:
            d = externos._get(f"https://www.protondb.com/api/v1/reports/summaries/{appid}.json")
        except OSError as e:
            if getattr(e, "code", 0) == 404:        # sin informes todavía
                return "pending"
            raise
        return d.get("tier") or "pending"
    return externos._cache(f"protondb_{appid}", 24 * 3, pedir)


def nivel(appid):
    """«nativo», un nivel de ProtonDB o None si no se pudo consultar."""
    if nativo_linux(appid):
        return "nativo"
    t = protondb(appid)
    return t if t in NIVELES else "pending"


def revisar(juegos_steam, pausa=0.6):
    """[(gid, appid)] -> {gid: nivel}. Se usa en segundo plano; los errores de red se saltan."""
    res = {}
    for gid, appid in juegos_steam:
        try:
            n = nivel(appid)
        except (OSError, ValueError, KeyError):
            continue
        if n:
            res[gid] = n
        time.sleep(pausa)
    return res
