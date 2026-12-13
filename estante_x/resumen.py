"""Resumen del año: horas, juegos, rachas, logros y comparación con el año anterior."""

from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

from .progreso import LOGROS_GENERALES, LOGROS_JUEGO, rachas


def _ini(s):
    return datetime.fromisoformat(s["i"])


def anios(progreso):
    """Años con sesiones registradas, del más reciente al más antiguo."""
    return sorted({_ini(s).year for s in progreso.sesiones}, reverse=True)


def _xp_logro(lid):
    if lid.startswith("j:"):
        return LOGROS_JUEGO.get(lid.split(":")[2], ("", "", 0))[2]
    return LOGROS_GENERALES.get(lid, ("", "", 0, "", None))[2]


def _basico(sesiones):
    total = sum(s["d"] for s in sesiones)
    return {"segundos": total, "sesiones": len(sesiones), "juegos": len({s["j"] for s in sesiones}),
            "dias": len({_ini(s).date() for s in sesiones})}


def _cambio(a, b):
    """Variación porcentual de b (año anterior) a a; None si no hay base para comparar."""
    if not b:
        return None
    return round((a - b) / b * 100)


def _dia_top(ses):
    por_dia = Counter()
    for s in ses:
        por_dia[_ini(s).date()] += s["d"]
    if not por_dia:
        return None
    d, seg = por_dia.most_common(1)[0]
    return {"fecha": d.isoformat(), "segundos": seg}


def resumen(progreso, games, anio=None, archivos=()):
    """archivos: fechas (datetime) de capturas y clips, para contarlos por año."""
    anio = anio or date.today().year
    nombres = {g["id"]: g for g in games}
    ses = [s for s in progreso.sesiones if _ini(s).year == anio]
    prev = [s for s in progreso.sesiones if _ini(s).year == anio - 1]
    base, base_prev = _basico(ses), _basico(prev)

    por_juego = defaultdict(int)
    for s in ses:
        por_juego[s["j"]] += s["d"]
    top = []
    for gid, seg in sorted(por_juego.items(), key=lambda x: -x[1])[:5]:
        g = nombres.get(gid)
        top.append({"id": gid, "nombre": g["nombre"] if g else "?", "segundos": seg})

    meses = [0] * 12
    semana = [0] * 7
    horas = [0] * 24
    for s in ses:
        i = _ini(s)
        meses[i.month - 1] += s["d"]
        semana[i.weekday()] += s["d"]
        # el tiempo se reparte por las horas que abarca la sesión
        t, fin = i, i + timedelta(seconds=s["d"])
        while t < fin:
            corte = min(fin, t.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1))
            horas[t.hour] += (corte - t).total_seconds()
            t = corte
    franja = None
    if any(horas):
        bloques = [sum(horas[(h + k) % 24] for k in range(3)) for h in range(24)]
        h = max(range(24), key=lambda k: bloques[k])
        while not horas[h]:                       # la franja empieza en la primera hora con juego
            h = (h + 1) % 24
        franja = [h, (h + 3) % 24]

    larga = max(ses, key=lambda s: s["d"], default=None)
    _, mejor_racha = rachas({_ini(s).date() for s in ses})

    primera = {}
    for s in progreso.sesiones:
        primera[s["j"]] = min(primera.get(s["j"], s["i"]), s["i"])
    estrenados = sum(1 for gid, iso in primera.items() if iso[:4] == str(anio))

    logros = [lid for lid, f in progreso.logros.items() if f[:4] == str(anio)]
    completados = [e for e in progreso.eventos if e["t"] == "completado" and e["f"][:4] == str(anio)]
    comp_nombres = []
    for e in completados:
        g = nombres.get(e["j"])
        if g and g["nombre"] not in comp_nombres:
            comp_nombres.append(g["nombre"])

    return {
        "anio": anio,
        "anios": anios(progreso),
        **base,
        "anterior": {**base_prev, "cambio_horas": _cambio(base["segundos"], base_prev["segundos"]),
                     "cambio_juegos": _cambio(base["juegos"], base_prev["juegos"])},
        "top": top,
        "meses": meses,
        "semana": semana,
        "franja": franja,
        "mes_top": max(range(12), key=lambda m: meses[m]) if any(meses) else None,
        "larga": {"nombre": nombres[larga["j"]]["nombre"] if larga and larga["j"] in nombres else "",
                  "segundos": larga["d"], "fecha": larga["i"][:10]} if larga else None,
        "racha": mejor_racha,
        "estrenados": estrenados,
        "logros": len(logros),
        "xp": sum(_xp_logro(lid) for lid in logros),
        "completados": comp_nombres,
        "capturas": sum(1 for f in archivos if f.year == anio),
        "dia_top": _dia_top(ses),
    }
