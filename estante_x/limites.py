"""Límites de tiempo de juego por perfil: minutos por día (entre semana y fin de semana), un horario
permitido y qué hacer al terminar el tiempo (avisar o cerrar el juego). Los cambia quien conoce el
PIN de control, que es distinto del PIN de cada perfil."""

from datetime import datetime, time as dtime, timedelta

from . import perfiles

PREDETERMINADOS = {"activo": False, "semana": 120, "finde": 180, "desde": "", "hasta": "", "accion": "avisar"}


def de(p):
    return {**PREDETERMINADOS, **(p.get("limites") or {})}


def hay_control(data):
    return bool((data.get("control") or {}).get("pin"))


def poner_control(data, pin):
    c = {}
    perfiles.poner_pin(c, pin)
    data["control"] = c
    perfiles.guardar(data)


def verificar_control(data, pin):
    c = data.get("control") or {}
    return bool(c.get("pin")) and perfiles.verificar(c, pin)


def _hora(txt):
    try:
        h, m = (int(x) for x in txt.split(":"))
        return dtime(h, m)
    except (ValueError, AttributeError):
        return None


def jugado_hoy(progreso, ahora=None):
    hoy = (ahora or datetime.now()).date()
    total = 0
    for s in progreso.sesiones:
        ini = datetime.fromisoformat(s["i"])
        fin = ini + timedelta(seconds=s["d"])
        # una sesión que empezó ayer cuenta solo desde la medianoche
        desde = max(ini, datetime.combine(hoy, dtime(0)))
        if fin.date() >= hoy and fin > desde:
            total += (fin - desde).total_seconds()
    return int(total)


def extra_hoy(p, ahora=None):
    e = (p.get("limites") or {}).get("extra") or {}
    return int(e.get("seg", 0)) if e.get("fecha") == (ahora or datetime.now()).date().isoformat() else 0


def dar_extra(data, p, segundos, ahora=None):
    hoy = (ahora or datetime.now()).date().isoformat()
    lim = p.setdefault("limites", {})
    previo = lim.get("extra") or {}
    lim["extra"] = {"fecha": hoy, "seg": (previo.get("seg", 0) if previo.get("fecha") == hoy else 0) + segundos}
    perfiles.guardar(data)


def estado(p, progreso, en_curso=0, ahora=None):
    """None si el perfil no tiene límites; si no, {"bloqueo": None | "tiempo" | "horario",
    "restante": segundos hasta tener que parar (tiempo diario u hora de fin), "cupo": minutos del día}."""
    lim = de(p)
    if not lim["activo"]:
        return None
    ahora = ahora or datetime.now()
    cupo = int(lim["finde"] if ahora.weekday() >= 5 else lim["semana"])
    extra = extra_hoy(p, ahora)
    restante = cupo * 60 + extra - jugado_hoy(progreso, ahora) - int(en_curso)
    desde, hasta = _hora(lim["desde"]), _hora(lim["hasta"])
    bloqueo = None
    if desde and hasta and desde != hasta:
        t = ahora.time()
        dentro = desde <= t < hasta if desde < hasta else (t >= desde or t < hasta)
        if not dentro and not extra:
            bloqueo = "horario"
        else:
            fin = datetime.combine(ahora.date(), hasta)
            if fin <= ahora:
                fin += timedelta(days=1)
            restante = min(restante, int((fin - ahora).total_seconds()) + extra)
    if bloqueo is None and restante <= 0:
        bloqueo = "tiempo"
    return {"bloqueo": bloqueo, "restante": max(0, restante), "cupo": cupo, "accion": lim["accion"],
            "desde": lim["desde"], "hasta": lim["hasta"]}
