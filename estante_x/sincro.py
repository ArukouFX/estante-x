"""Sincronización entre equipos de la casa (por ejemplo la PC y la laptop).

Se comparten los perfiles (nombre, color, PIN), sus ajustes de apariencia, los favoritos, estados y
notas, las sesiones de juego (con ellas el tiempo jugado), los logros y la experiencia. El catálogo
no se comparte, porque cada equipo tiene instalados juegos distintos: los juegos se reconocen por su
id de Steam o por su nombre.

Reglas: en favoritos, estados, notas y ajustes gana el cambio más reciente; las sesiones, los logros
y los eventos se suman sin repetirse. Los equipos se encuentran por la misma búsqueda en la red que
usa el control remoto y se identifican con un código compartido, que también firma cada intercambio."""

import hashlib
import hmac
import json
import shutil
import urllib.request
from datetime import datetime, timedelta

from . import perfiles
from .externos import normalizar
from .partidas import steam_appid
from .rutas import load_json, save_json

CAMPOS = ("favorito", "estado", "notas")
BASE = "2000-01-01T00:00:00"          # fecha de los datos que existían antes de sincronizar
NO_SINCRONIZAR = ("escala", "_m")     # la escala depende de la pantalla de cada equipo


def ahora():
    return datetime.now().isoformat(timespec="seconds")


def clave(g):
    aid = steam_appid(g)
    return f"steam-{aid}" if aid else "n-" + (normalizar(g.get("nombre", "")) or g["id"])


def grupo(codigo):
    return hashlib.sha256(("estante-x-sync:" + codigo.strip()).encode()).hexdigest()[:12]


def firmar(codigo, cuerpo):
    return hmac.new(codigo.strip().encode(), cuerpo, hashlib.sha256).hexdigest()


def nuevo_codigo():
    import secrets
    abc = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    t = "".join(secrets.choice(abc) for _ in range(12))
    return f"{t[:4]}-{t[4:8]}-{t[8:]}"


# ---------------------------------------------------------------- marcas de cambio locales

def marcar_juegos(nuevo, viejo, cuando=None):
    """Pone la fecha de cambio a los campos de juego que difieren de lo guardado (personal.json)."""
    cuando = cuando or ahora()
    for gid in set(nuevo) | set(viejo):
        n, v = nuevo.get(gid, {}), viejo.get(gid, {})
        m = dict(v.get("_m") or {})
        m.update(n.get("_m") or {})
        cambio = False
        for c in CAMPOS:
            if n.get(c) != v.get(c):
                m[c] = cuando
                cambio = True
        if cambio or m:
            nuevo.setdefault(gid, {})["_m"] = m
    return nuevo


def config_cambiada(nueva, vieja):
    claves = (set(nueva) | set(vieja)) - set(NO_SINCRONIZAR)
    return any(nueva.get(k) != vieja.get(k) for k in claves)


# ---------------------------------------------------------------- exportar

def _clave_sesion(j, claves):
    if j in claves:
        return claves[j]
    return j[1:] if isinstance(j, str) and j.startswith("@") else None


def _clave_logro(lid, claves):
    if not lid.startswith("j:"):
        return lid
    _, gid, tipo = lid.split(":", 2)
    k = _clave_sesion(gid, claves)
    return f"j:{k}:{tipo}" if k else None


def exportar(equipo, catalogo):
    data = perfiles.cargar()
    claves = {g["id"]: clave(g) for g in catalogo}
    out = {"equipo": equipo, "perfiles": [], "borrados": data.get("borrados", {}), "fecha": ahora()}
    for p in data["lista"]:
        d = perfiles.carpeta(p["id"])
        personal = load_json(d / "personal.json", {})
        juegos = {k: dict(v) for k, v in load_json(d / "sync.json", {}).get("juegos", {}).items()}
        for gid, campos in personal.items():
            k = claves.get(gid)
            if not k:
                continue
            j = {c: campos[c] for c in CAMPOS if campos.get(c) not in (None, "", False)}
            m = dict(campos.get("_m") or {})
            for c in j:
                m.setdefault(c, BASE)
            j["_m"] = m
            juegos[k] = j
        prog = load_json(d / "progreso.json", {})
        sesiones = []
        for s in prog.get("sesiones", []):
            k = _clave_sesion(s["j"], claves)
            if k:
                sesiones.append({"j": k, "i": s["i"], "d": s["d"], "eq": s.get("eq") or equipo})
        logros = {}
        for lid, f in prog.get("logros", {}).items():
            k = _clave_logro(lid, claves)
            if k:
                logros[k] = f
        eventos = []
        for e in prog.get("eventos", []):
            k = _clave_sesion(e.get("j"), claves)
            if k:
                eventos.append({**e, "j": k})
        xp = dict(prog.get("xp_equipos", {}))
        xp[equipo] = prog.get("xp_retos", 0)
        cfg = load_json(d / "config.json", {})
        config = {k: v for k, v in cfg.items() if k not in NO_SINCRONIZAR}
        meta = {k: p.get(k, "") for k in ("id", "nombre", "color", "pin", "sal")}
        meta["m"] = p.get("m") or BASE
        out["perfiles"].append({"meta": meta, "juegos": juegos, "sesiones": sesiones, "logros": logros,
                                "eventos": eventos, "xp": xp, "config": config, "config_m": cfg.get("_m") or BASE})
    return out


# ---------------------------------------------------------------- fusionar

def renombrar_perfil(data, viejo, nuevo):
    origen, destino = perfiles.carpeta(viejo), perfiles.carpeta(nuevo)
    if origen.exists():
        if destino.exists():
            shutil.rmtree(destino)
        shutil.move(str(origen), str(destino))
    for p in data["lista"]:
        if p["id"] == viejo:
            p["id"] = nuevo
    if data.get("ultimo") == viejo:
        data["ultimo"] = nuevo


def _fusionar_perfil(pid, rp, equipo, gid_de):
    d = perfiles.carpeta(pid)
    d.mkdir(parents=True, exist_ok=True)
    cambios = 0
    personal = load_json(d / "personal.json", {})
    sync = load_json(d / "sync.json", {})
    huerfanos = sync.setdefault("juegos", {})
    for k, rj in rp.get("juegos", {}).items():
        gid = gid_de.get(k)
        destino = personal.setdefault(gid, {}) if gid else huerfanos.setdefault(k, {})
        m = destino.setdefault("_m", {})
        for c in CAMPOS:
            rm = (rj.get("_m") or {}).get(c, "")
            if rm and rm > m.get(c, ""):
                v = rj.get(c)
                if v in (None, "", False):
                    destino.pop(c, None)
                else:
                    destino[c] = v
                m[c] = rm
                cambios += 1

    prog = load_json(d / "progreso.json", {})
    sesiones = prog.setdefault("sesiones", [])
    vistas = {(s.get("eq") or equipo, s["i"]) for s in sesiones}
    for s in rp.get("sesiones", []):
        if s["eq"] == equipo or (s["eq"], s["i"]) in vistas:
            continue
        vistas.add((s["eq"], s["i"]))
        gid = gid_de.get(s["j"])
        sesiones.append({"j": gid or "@" + s["j"], "i": s["i"], "d": int(s["d"]), "eq": s["eq"]})
        cambios += 1
        if gid:
            g = personal.setdefault(gid, {})
            g["tiempo"] = int(g.get("tiempo", 0) + s["d"])
            fin = (datetime.fromisoformat(s["i"]) + timedelta(seconds=s["d"])).isoformat(timespec="seconds")
            if fin > g.get("ultima", ""):
                g["ultima"] = fin
            if not g.get("estado"):
                g["estado"] = "jugando"
    sesiones.sort(key=lambda s: s["i"])

    logros = prog.setdefault("logros", {})
    for lid, f in rp.get("logros", {}).items():
        if lid.startswith("j:"):
            _, k, tipo = lid.split(":", 2)
            gid = gid_de.get(k)
            lid = f"j:{gid}:{tipo}" if gid else f"j:@{k}:{tipo}"
        if lid not in logros or f < logros[lid]:
            if lid not in logros:
                cambios += 1
            logros[lid] = f

    eventos = prog.setdefault("eventos", [])
    vistos = {(e.get("t"), e.get("j"), e.get("f")) for e in eventos}
    for e in rp.get("eventos", []):
        gid = gid_de.get(e.get("j"))
        e = {**e, "j": gid or "@" + str(e.get("j"))}
        if (e.get("t"), e["j"], e.get("f")) not in vistos:
            vistos.add((e.get("t"), e["j"], e.get("f")))
            eventos.append(e)
            cambios += 1
    eventos.sort(key=lambda e: e.get("f", ""))

    xp = prog.setdefault("xp_equipos", {})
    for eq, v in rp.get("xp", {}).items():
        if eq != equipo and v > xp.get(eq, 0):
            xp[eq] = v
            cambios += 1

    cfg = load_json(d / "config.json", {})
    if rp.get("config_m", "") > (cfg.get("_m") or BASE):
        nueva = {k: v for k, v in rp.get("config", {}).items() if k not in NO_SINCRONIZAR}
        if "escala" in cfg:
            nueva["escala"] = cfg["escala"]
        nueva["_m"] = rp["config_m"]
        save_json(d / "config.json", nueva)
        cambios += 1

    save_json(d / "personal.json", {k: v for k, v in personal.items() if k})
    save_json(d / "sync.json", sync)
    save_json(d / "progreso.json", prog)
    return cambios


def fusionar(remoto, equipo, catalogo):
    """Aplica en disco lo recibido de otro equipo. Devuelve {"cambios", "renombrados", "nuevos", "borrados"}."""
    data = perfiles.cargar()
    gid_de = {}
    for g in catalogo:
        gid_de.setdefault(clave(g), g["id"])
    res = {"cambios": 0, "renombrados": {}, "nuevos": [], "borrados": []}

    borrados = data.setdefault("borrados", {})
    for pid, f in (remoto.get("borrados") or {}).items():
        if f > borrados.get(pid, ""):
            borrados[pid] = f
    ids_remotos = {rp["meta"]["id"] for rp in remoto.get("perfiles", [])}

    for rp in remoto.get("perfiles", []):
        meta = rp["meta"]
        rid = meta["id"]
        if borrados.get(rid, "") >= meta.get("m", BASE):
            continue
        local = perfiles.buscar(data, rid)
        if not local:
            # el mismo nombre en los dos equipos es la misma persona: ambos se quedan con el id menor
            igual = next((p for p in data["lista"] if p["nombre"].casefold() == meta["nombre"].casefold()
                          and p["id"] not in ids_remotos), None)
            if igual and rid < igual["id"]:
                res["renombrados"][igual["id"]] = rid
                renombrar_perfil(data, igual["id"], rid)
                local = igual
            elif igual:
                local = igual                 # el otro equipo adoptará nuestro id; los datos se unen ya
            else:
                local = {k: meta.get(k, "") for k in ("id", "nombre", "color", "pin", "sal")}
                local["m"] = meta.get("m", BASE)
                data["lista"].append(local)
                perfiles.carpeta(rid).mkdir(parents=True, exist_ok=True)
                res["nuevos"].append(rid)
        if meta.get("m", BASE) > local.get("m", BASE):
            for k in ("nombre", "color", "pin", "sal", "m"):
                local[k] = meta.get(k, local.get(k, ""))
            res["cambios"] += 1
        res["cambios"] += _fusionar_perfil(local["id"], rp, equipo, gid_de)

    # perfiles borrados en el otro equipo (nunca se deja el equipo sin perfiles)
    for p in list(data["lista"]):
        f = borrados.get(p["id"])
        if f and f >= p.get("m", BASE) and len(data["lista"]) > 1:
            data["lista"].remove(p)
            shutil.rmtree(perfiles.carpeta(p["id"]), ignore_errors=True)
            res["borrados"].append(p["id"])
            if data.get("ultimo") == p["id"]:
                data["ultimo"] = None
    perfiles.guardar(data)
    return res


# ---------------------------------------------------------------- red

def pedir(ip, puerto, codigo, carga, timeout=30):
    """Envía nuestro estado a otro equipo y devuelve el suyo (verificando la firma)."""
    cuerpo = json.dumps(carga, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(f"http://{ip}:{puerto}/sync", data=cuerpo, method="POST",
                                 headers={"Content-Type": "application/json",
                                          "X-Estante-Firma": firmar(codigo, cuerpo)})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        resp = r.read()
        if not hmac.compare_digest(r.headers.get("X-Estante-Firma", ""), firmar(codigo, resp)):
            raise ValueError("firma incorrecta")
    return json.loads(resp.decode("utf-8"))
