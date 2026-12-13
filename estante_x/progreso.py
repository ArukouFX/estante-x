"""Sesiones de juego, logros propios, experiencia, niveles y estadisticas."""

import random
from collections import defaultdict
from datetime import date, datetime, timedelta

from .idiomas import N_, tr

# ---------------------------------------------------------------- logros

# id: (titulo, descripcion, xp, icono)
LOGROS_JUEGO = {
    "primera": (N_("Primer paso"), N_("Jugar por primera vez desde Estante X"), 10, "play"),
    "hora1": (N_("Calentando motores"), N_("Llegar a 1 hora de juego"), 15, "reloj"),
    "hora10": (N_("Dedicación"), N_("Llegar a 10 horas de juego"), 40, "reloj"),
    "hora50": (N_("Veterano"), N_("Llegar a 50 horas de juego"), 100, "corona"),
    "regreso": (N_("El regreso"), N_("Volver tras 14 días o más sin jugarlo"), 25, "regreso"),
    "racha3": (N_("Constancia"), N_("Jugarlo 3 días seguidos"), 30, "llama"),
    "completado": (N_("Misión cumplida"), N_("Marcarlo como completado"), 100, "trofeo"),
    "rescatado": (N_("Rescate del olvido"), N_("Completar un juego que estaba pendiente o abandonado"), 50,
                  "estrella"),
    "fotografo": (N_("Fotógrafo"), N_("Tomar 5 capturas del juego"), 15, "camara"),
}

LOGROS_GENERALES = {
    "coleccion10": (N_("Coleccionista"), N_("Tener 10 juegos en la estantería"), 20, "estante", ("juegos", 10)),
    "coleccion25": (N_("Gran colección"), N_("Tener 25 juegos en la estantería"), 40, "estante", ("juegos", 25)),
    "coleccion50": (N_("Biblioteca viviente"), N_("Tener 50 juegos en la estantería"), 80, "estante",
                    ("juegos", 50)),
    "explorador": (N_("Explorador"), N_("Jugar 5 juegos distintos"), 30, "brujula", ("distintos", 5)),
    "trotamundos": (N_("Trotamundos"), N_("Jugar 15 juegos distintos"), 80, "brujula", ("distintos", 15)),
    "racha7": (N_("Semana perfecta"), N_("Jugar 7 días seguidos"), 70, "llama", ("racha", 7)),
    "racha30": (N_("Imparable"), N_("Jugar 30 días seguidos"), 250, "llama", ("racha", 30)),
    "completista3": (N_("Cazador de finales"), N_("Completar 3 juegos"), 80, "trofeo", ("completados", 3)),
    "completista10": (N_("Completista"), N_("Completar 10 juegos"), 200, "corona", ("completados", 10)),
    "maraton": (N_("Maratón"), N_("Una sesión de 3 horas seguidas"), 40, "reloj", ("sesion_max", 3 * 3600)),
    "noctambulo": (N_("Noctámbulo"), N_("Terminar una sesión entre las 2 y las 5 de la madrugada"), 15,
                   "luna", ("noctambulo", 1)),
    "madrugador": (N_("Madrugador"), N_("Empezar a jugar entre las 6 y las 8 de la mañana"), 15, "sol",
                   ("madrugador", 1)),
    "museo": (N_("Museo personal"), N_("Guardar 25 capturas en total"), 40, "camara", ("capturas", 25)),
    "horas100": (N_("Cien horas"), N_("Sumar 100 horas entre todos los juegos"), 120, "corona",
                 ("horas", 100)),
}


def _textos_reto(r):
    return {"titulo": tr(r["titulo"], nombre=r.get("nombre", "")), "desc": tr(r["desc"])}


def xp_para_nivel(n):
    """Experiencia total necesaria para llegar al nivel n."""
    return 100 * (n - 1) + 25 * (n - 1) * (n - 2)


def nivel(xp):
    n = 1
    while xp >= xp_para_nivel(n + 1):
        n += 1
    base, sig = xp_para_nivel(n), xp_para_nivel(n + 1)
    return {"nivel": n, "xp": xp, "desde": base, "hasta": sig, "frac": (xp - base) / (sig - base)}


def _dia(iso):
    return datetime.fromisoformat(iso).date()


def rachas(dias):
    """(racha actual, mejor racha) a partir de un conjunto de fechas."""
    if not dias:
        return 0, 0
    orden = sorted(dias)
    mejor = act = 1
    for a, b in zip(orden, orden[1:]):
        act = act + 1 if (b - a).days == 1 else 1
        mejor = max(mejor, act)
    hoy = date.today()
    actual = 0
    d = hoy if hoy in dias else hoy - timedelta(days=1)
    while d in dias:
        actual += 1
        d -= timedelta(days=1)
    return actual, mejor


def semana_actual(hoy=None):
    hoy = hoy or date.today()
    a, s, _ = hoy.isocalendar()
    return f"{a}-W{s:02d}", hoy - timedelta(days=hoy.weekday())


class Progreso:
    def __init__(self, data):
        self.sesiones = data.get("sesiones", [])      # {"j": id, "i": iso inicio, "d": segundos}
        self.logros = data.get("logros", {})          # id -> iso
        self.estado_previo = data.get("estado_previo", {})   # juego -> estado antes de completar
        self.retos = data.get("retos", {})            # {"semana", "lista", "hechos"}
        self.xp_retos = data.get("xp_retos", 0)
        self.eventos = data.get("eventos", [])        # {"t": "completado", "j": id, "f": iso}
        self.xp_equipos = data.get("xp_equipos", {})  # experiencia de retos ganada en otros equipos

    def to_json(self):
        return {"sesiones": self.sesiones, "logros": self.logros,
                "estado_previo": self.estado_previo, "retos": self.retos,
                "xp_retos": self.xp_retos, "eventos": self.eventos[-500:], "xp_equipos": self.xp_equipos}

    def completado(self, gid):
        self.eventos.append({"t": "completado", "j": gid,
                             "f": datetime.now().isoformat(timespec="seconds")})

    # ----- retos semanales
    def asegurar_retos(self, games):
        semana, _ = semana_actual()
        if self.retos.get("semana") == semana:
            return
        rnd = random.Random(semana + str(len(games)))
        hace30 = (datetime.now() - timedelta(days=30)).isoformat()
        pend = [g["id"] for g in games if g.get("estado") == "pendiente"]
        curso = [g for g in games if g.get("estado") == "jugando"]
        olvidados = [g for g in games if g.get("estado") == "abandonado" or
                     (g.get("ultima") and g["ultima"] < hace30)]
        opciones = [
            {"tipo": "variedad", "titulo": N_("Explorador de la semana"), "desc": N_("Juega 3 juegos distintos"),
             "meta": 3, "xp": 80},
            {"tipo": "dias", "titulo": N_("Constancia"), "desc": N_("Juega 4 días distintos de la semana"),
             "meta": 4, "xp": 90},
            {"tipo": "fotos", "titulo": N_("Álbum de la semana"), "desc": N_("Guarda 3 capturas o clips"),
             "meta": 3, "xp": 60},
        ]
        if pend:
            opciones.append({"tipo": "pendientes", "titulo": N_("A por los pendientes"),
                             "desc": N_("Juega 2 horas a juegos pendientes"), "meta": 7200, "xp": 120,
                             "juegos": pend})
        if olvidados:
            g = rnd.choice(olvidados)
            opciones.append({"tipo": "regreso", "titulo": N_("Vuelve a {nombre}"), "nombre": g["nombre"],
                             "desc": N_("Juega 30 minutos a un juego que tenías olvidado"),
                             "meta": 1800, "xp": 100, "juego": g["id"]})
        if curso:
            g = rnd.choice(curso)
            opciones.append({"tipo": "larga", "titulo": N_("Sesión larga en {nombre}"), "nombre": g["nombre"],
                             "desc": N_("Una sesión de al menos 1 hora"), "meta": 3600, "xp": 70,
                             "juego": g["id"]})
            opciones.append({"tipo": "completar", "titulo": N_("Cierra un capítulo"),
                             "desc": N_("Completa un juego esta semana"), "meta": 1, "xp": 150})
        # se priorizan los retos ligados a tus juegos y se completa con generales
        especiales = [o for o in opciones if o["tipo"] in ("pendientes", "regreso", "completar", "larga")]
        generales = [o for o in opciones if o not in especiales]
        rnd.shuffle(especiales)
        rnd.shuffle(generales)
        lista = (especiales[:2] + generales)[:3]
        for k, r in enumerate(lista):
            r["id"] = f"{semana}-{k}"
        self.retos = {"semana": semana, "lista": lista, "hechos": {}}

    def _avance(self, r, capturas_semana):
        _, lunes = semana_actual()
        ses = [s for s in self.sesiones if _dia(s["i"]) >= lunes]
        t = r["tipo"]
        if t == "variedad":
            return len({s["j"] for s in ses})
        if t == "dias":
            return len({_dia(s["i"]) for s in ses})
        if t == "fotos":
            return capturas_semana
        if t == "pendientes":
            return sum(s["d"] for s in ses if s["j"] in r.get("juegos", []))
        if t == "regreso":
            return sum(s["d"] for s in ses if s["j"] == r.get("juego"))
        if t == "larga":
            return max((s["d"] for s in ses if s["j"] == r.get("juego")), default=0)
        if t == "completar":
            return sum(1 for e in self.eventos if e["t"] == "completado" and _dia(e["f"]) >= lunes)
        return 0

    def vista_retos(self, games, capturas_semana):
        self.asegurar_retos(games)
        _, lunes = semana_actual()
        quedan = (lunes + timedelta(days=7) - date.today()).days
        lista = []
        for r in self.retos["lista"]:
            av = min(self._avance(r, capturas_semana), r["meta"])
            lista.append({**r, **_textos_reto(r), "avance": av, "hecho": self.retos["hechos"].get(r["id"])})
        return {"lista": lista, "dias": quedan,
                "hechos": sum(1 for r in lista if r["hecho"]), "total": len(lista)}

    def xp(self):
        total = self.xp_retos + sum(self.xp_equipos.values())
        for lid in self.logros:
            if lid.startswith("j:"):
                tipo = lid.split(":")[2]
                total += LOGROS_JUEGO.get(tipo, ("", "", 0))[2]
            else:
                total += LOGROS_GENERALES.get(lid, ("", "", 0))[2]
        return total

    def registrar(self, gid, inicio, segundos):
        self.sesiones.append({"j": gid, "i": inicio.isoformat(timespec="seconds"),
                              "d": int(segundos)})

    # ----- metricas
    def metricas(self, games, capturas):
        por_juego = defaultdict(list)
        for s in self.sesiones:
            por_juego[s["j"]].append(s)
        dias = {_dia(s["i"]) for s in self.sesiones}
        actual, mejor = rachas(dias)
        noct = madr = 0
        for s in self.sesiones:
            ini = datetime.fromisoformat(s["i"])
            fin = ini + timedelta(seconds=s["d"])
            noct |= 2 <= fin.hour < 5
            madr |= 6 <= ini.hour < 8
        return {
            "juegos": len(games),
            "distintos": len(por_juego),
            "racha": mejor, "racha_actual": actual,
            "completados": sum(1 for g in games if g.get("estado") == "completado"),
            "sesion_max": max((s["d"] for s in self.sesiones), default=0),
            "noctambulo": int(noct), "madrugador": int(madr),
            "capturas": sum(capturas.values()),
            "horas": sum(g.get("tiempo", 0) for g in games) / 3600,
            "por_juego": por_juego,
        }

    # ----- evaluacion
    def evaluar(self, games, capturas, capturas_semana=0):
        """Desbloquea logros y retos nuevos. Devuelve la lista para mostrarlos al usuario."""
        m = self.metricas(games, capturas)
        nuevos = []
        ahora = datetime.now().isoformat(timespec="seconds")
        self.asegurar_retos(games)
        for r in self.retos["lista"]:
            if r["id"] not in self.retos["hechos"] and self._avance(r, capturas_semana) >= r["meta"]:
                self.retos["hechos"][r["id"]] = ahora
                self.xp_retos += r["xp"]
                nuevos.append({"id": "reto:" + r["id"], **_textos_reto(r),
                               "xp": r["xp"], "icono": "bandera", "juego": None, "reto": True})

        def dar(lid, titulo, desc, xp, icono, juego=None):
            if lid not in self.logros:
                self.logros[lid] = ahora
                nuevos.append({"id": lid, "titulo": tr(titulo), "desc": tr(desc), "xp": xp,
                               "icono": icono, "juego": juego})

        for lid, (t, d, xp, ic, (clave, meta)) in LOGROS_GENERALES.items():
            if m[clave] >= meta:
                dar(lid, t, d, xp, ic)

        for g in games:
            gid = g["id"]
            ses = m["por_juego"].get(gid, [])
            tiempo = g.get("tiempo", 0)
            cond = {
                "primera": bool(ses),
                "hora1": tiempo >= 3600, "hora10": tiempo >= 36000, "hora50": tiempo >= 180000,
                "regreso": self._regreso(ses),
                "racha3": rachas({_dia(s["i"]) for s in ses})[1] >= 3,
                "completado": g.get("estado") == "completado",
                "rescatado": g.get("estado") == "completado" and
                self.estado_previo.get(gid) in ("pendiente", "abandonado"),
                "fotografo": capturas.get(gid, 0) >= 5,
            }
            for tipo, ok in cond.items():
                if ok:
                    t, d, xp, ic = LOGROS_JUEGO[tipo]
                    dar(f"j:{gid}:{tipo}", t, d, xp, ic, g["nombre"])
        return nuevos

    @staticmethod
    def _regreso(ses):
        fechas = sorted(datetime.fromisoformat(s["i"]) for s in ses)
        return any((b - a).days >= 14 for a, b in zip(fechas, fechas[1:]))

    # ----- datos para la interfaz
    def vista_logros(self, games, capturas, gid=None):
        m = self.metricas(games, capturas)
        gen = []
        for lid, (t, d, xp, ic, (clave, meta)) in LOGROS_GENERALES.items():
            cur = m[clave]
            gen.append({"id": lid, "titulo": tr(t), "desc": tr(d), "xp": xp, "icono": ic,
                        "obtenido": self.logros.get(lid),
                        "progreso": [round(min(cur, meta), 1) if clave == "horas" else
                                     min(int(cur), meta), meta] if clave not in
                        ("noctambulo", "madrugador", "sesion_max") else None})
        juego = []
        if gid:
            for tipo, (t, d, xp, ic) in LOGROS_JUEGO.items():
                juego.append({"id": tipo, "titulo": tr(t), "desc": tr(d), "xp": xp, "icono": ic,
                              "obtenido": self.logros.get(f"j:{gid}:{tipo}")})
        por_juego_total = sum(1 for k in self.logros if k.startswith("j:"))
        return {"nivel": nivel(self.xp()), "generales": gen, "juego": juego,
                "por_juego_total": por_juego_total,
                "total": len(self.logros)}

    def logros_de(self, gid):
        return sum(1 for k in self.logros if k.startswith(f"j:{gid}:")), len(LOGROS_JUEGO)

    def estadisticas(self, games, capturas):
        m = self.metricas(games, capturas)
        hoy = date.today()
        dias = []
        por_dia = defaultdict(int)
        for s in self.sesiones:
            por_dia[_dia(s["i"])] += s["d"]
        for k in range(13, -1, -1):
            d = hoy - timedelta(days=k)
            dias.append({"fecha": d.isoformat(), "seg": por_dia.get(d, 0)})
        semana = sum(v for d, v in por_dia.items() if (hoy - d).days < 7)
        top = sorted(games, key=lambda g: g.get("tiempo", 0), reverse=True)[:5]
        estados = defaultdict(int)
        for g in games:
            estados[g.get("estado") or ""] += 1
        return {
            "total": sum(g.get("tiempo", 0) for g in games),
            "semana": semana,
            "racha": m["racha_actual"], "mejor_racha": m["racha"],
            "completados": m["completados"], "juegos": m["juegos"],
            "sesiones": len(self.sesiones),
            "dias": dias,
            "top": [{"id": g["id"], "nombre": g["nombre"], "tiempo": g.get("tiempo", 0)}
                    for g in top if g.get("tiempo", 0) > 0],
            "estados": estados,
            "nivel": nivel(self.xp()),
        }
