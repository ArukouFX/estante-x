"""Lista de deseos con precios. Los juegos de Steam usan el precio de la tienda de Steam en la moneda
de tu región; el resto, el mejor precio de CheapShark (en dólares). Ninguna de las dos necesita cuenta."""

import urllib.parse
import uuid
from datetime import datetime

from . import idiomas
from .externos import _get

CHEAPSHARK = "https://www.cheapshark.com/api/1.0"


def region():
    """Código de país para los precios de Steam (por ejemplo «uy» o «br»)."""
    try:
        from PyQt6.QtCore import QLocale
        nombre = QLocale.system().name()             # es_UY
        if "_" in nombre:
            return nombre.split("_")[1].lower()
    except ImportError:
        pass
    return "us"


def buscar(texto, cc=None):
    """Resultados de Steam y, si no hay, de CheapShark: [{nombre, steam|cheapshark, imagen, precio_txt}]."""
    cc = cc or region()
    q = urllib.parse.quote(texto)
    res = []
    try:
        d = _get(f"https://store.steampowered.com/api/storesearch/?term={q}&l={idiomas.STEAM[idiomas.actual()]}&cc={cc}")
        for it in d.get("items", [])[:12]:
            p = it.get("price") or {}
            res.append({"nombre": it["name"], "steam": str(it["id"]), "imagen": it.get("tiny_image", ""),
                        "precio_txt": _formato(p.get("final", 0) / 100, p.get("currency", "")) if p else ""})
    except (OSError, ValueError, KeyError):
        pass
    if not res:
        for it in _get(f"{CHEAPSHARK}/games?title={q}&limit=12"):
            res.append({"nombre": it.get("external", ""), "cheapshark": str(it.get("gameID")),
                        "imagen": it.get("thumb", ""), "precio_txt": _formato(float(it.get("cheapest") or 0), "USD")})
    return res


def _formato(valor, moneda):
    if moneda in ("USD", ""):
        return f"US$ {valor:.2f}"
    return f"{valor:,.2f} {moneda}"


def precio(item, cc=None):
    """Precio actual: {precio, base, descuento, moneda, precio_txt, minimo, url} o None."""
    cc = cc or region()
    if item.get("steam"):
        aid = item["steam"]
        d = _get(f"https://store.steampowered.com/api/appdetails?appids={aid}&cc={cc}&filters=price_overview,basic")
        info = d.get(aid, {})
        if not info.get("success"):
            return None
        data = info.get("data") or {}
        url = f"https://store.steampowered.com/app/{aid}/"
        if data.get("is_free"):
            return {"precio": 0.0, "base": 0.0, "descuento": 0, "moneda": "", "precio_txt": "", "gratis": True, "url": url}
        p = data.get("price_overview")
        if not p:
            return {"precio": None, "base": None, "descuento": 0, "moneda": "", "precio_txt": "", "url": url}
        return {"precio": p["final"] / 100, "base": p["initial"] / 100, "descuento": p.get("discount_percent", 0),
                "moneda": p.get("currency", ""), "precio_txt": p.get("final_formatted") or _formato(p["final"] / 100, p.get("currency", "")),
                "url": url}
    d = _get(f"{CHEAPSHARK}/games?id={item['cheapshark']}")
    ofertas = d.get("deals") or []
    if not ofertas:
        return None
    mejor = min(ofertas, key=lambda o: float(o["price"]))
    actual, base = float(mejor["price"]), float(mejor.get("retailPrice") or mejor["price"])
    return {"precio": actual, "base": base, "descuento": round(float(mejor.get("savings") or 0)),
            "moneda": "USD", "precio_txt": _formato(actual, "USD"),
            "minimo": float((d.get("cheapestPriceEver") or {}).get("price") or 0) or None,
            "url": f"https://www.cheapshark.com/redirect?dealID={urllib.parse.quote(mejor['dealID'])}"}


def nuevo(resultado):
    return {"id": uuid.uuid4().hex[:10], "nombre": resultado["nombre"], "steam": resultado.get("steam", ""),
            "cheapshark": resultado.get("cheapshark", ""), "imagen": resultado.get("imagen", ""),
            "agregado": datetime.now().isoformat(timespec="seconds")}


def actualizar(lista, cc=None):
    """Consulta los precios. Devuelve [(item, antes, ahora)] de los que bajaron de precio."""
    bajadas = []
    for it in lista:
        try:
            p = precio(it, cc)
        except (OSError, ValueError, KeyError):
            continue
        if not p:
            continue
        antes = it.get("precio")
        if p.get("precio") is not None and antes is not None and p["precio"] < antes - 0.005:
            bajadas.append((it, antes, p["precio"]))
        minimo = it.get("minimo")
        if p.get("precio") is not None:
            minimo = p["precio"] if minimo is None else min(minimo, p["precio"])
        if p.get("minimo"):
            minimo = min(minimo or p["minimo"], p["minimo"])
        it.update({k: v for k, v in p.items() if k != "minimo"})
        it["minimo"] = minimo
        it["revisado"] = datetime.now().isoformat(timespec="seconds")
    return bajadas
