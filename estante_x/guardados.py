"""Respaldo de partidas guardadas.

Dónde guarda cada juego sale del manifiesto público de Ludusavi (github.com/mtkennerly/ludusavi-manifest),
que se descarga una vez por semana y se reduce a un índice propio. También se puede indicar a mano la
carpeta de guardado de un juego. Antes y después de jugar se hace una copia en un .zip si algo cambió;
se conservan las últimas N copias de cada juego y cualquiera se puede restaurar."""

import glob
import hashlib
import importlib.util
import json
import os
import re
import time
import urllib.error
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path

from . import plataforma
from .externos import normalizar
from .importadores import heroic_dirs, steam_root
from .partidas import steam_appid
from .rutas import DATA_DIR, load_json, save_json

DIR = DATA_DIR / "guardados"
INDICE = DIR / "indice.json"
MANIFIESTO_URL = "https://raw.githubusercontent.com/mtkennerly/ludusavi-manifest/master/data/manifest.yaml"
UA = {"User-Agent": "Mozilla/5.0 estante-x"}
HOME = Path.home()


def yaml_disponible():
    return importlib.util.find_spec("yaml") is not None


# ---------------------------------------------------------------- índice del manifiesto

def reducir(manifiesto):
    """Del manifiesto completo de Ludusavi a lo que hace falta: rutas de guardado por juego,
    sus condiciones (sistema y tienda) y los ids de Steam."""
    juegos, steam, nombres = {}, {}, {}
    for nombre, d in (manifiesto or {}).items():
        if not isinstance(d, dict):
            continue
        rutas = []
        for ruta, info in (d.get("files") or {}).items():
            info = info or {}
            if "save" not in (info.get("tags") or []):
                continue
            cond = [{k: c[k] for k in ("os", "store") if c.get(k)} for c in (info.get("when") or [])]
            rutas.append([ruta, cond])
        if not rutas:
            continue
        juegos[nombre] = rutas
        nombres[normalizar(nombre)] = nombre
        sid = (d.get("steam") or {}).get("id")
        if sid:
            steam[str(sid)] = nombre
    return {"juegos": juegos, "steam": steam, "nombres": nombres}


def actualizar_indice(forzar=False):
    """Descarga el manifiesto si cambió (como mucho una vez por semana) y rehace el índice.
    Devuelve el número de juegos conocidos."""
    import yaml
    estado = load_json(DIR / "manifiesto.json", {})
    if not forzar and INDICE.exists() and time.time() - estado.get("t", 0) < 7 * 86400:
        return len(load_json(INDICE, {}).get("juegos", {}))
    cab = dict(UA)
    if estado.get("etag") and INDICE.exists() and not forzar:
        cab["If-None-Match"] = estado["etag"]
    req = urllib.request.Request(MANIFIESTO_URL, headers=cab)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            datos = r.read()
            etag = r.headers.get("ETag", "")
    except urllib.error.HTTPError as e:
        if e.code == 304:
            estado["t"] = time.time()
            save_json(DIR / "manifiesto.json", estado)
            return len(load_json(INDICE, {}).get("juegos", {}))
        raise
    cargador = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    indice = reducir(yaml.load(datos, Loader=cargador))
    save_json(INDICE, indice)
    save_json(DIR / "manifiesto.json", {"t": time.time(), "etag": etag,
                                       "fecha": datetime.now().isoformat(timespec="seconds")})
    return len(indice["juegos"])


def estado_indice():
    e = load_json(DIR / "manifiesto.json", {})
    return {"fecha": e.get("fecha", ""), "juegos": len(load_json(INDICE, {}).get("juegos", {})) if INDICE.exists() else 0}


# ---------------------------------------------------------------- dónde está el juego

def _bibliotecas_steam():
    root = steam_root()
    if not root:
        return []
    libs = [root]
    vdf = root / "steamapps" / "libraryfolders.vdf"
    if vdf.exists():
        for m in re.finditer(r'"path"\s+"([^"]+)"', vdf.read_text(errors="ignore")):
            p = Path(m.group(1).replace("\\\\", "\\"))
            if p not in libs:
                libs.append(p)
    return libs


def _usuario_prefijo(pfx):
    usuarios = pfx / "drive_c" / "users"
    if usuarios.is_dir():
        for u in sorted(usuarios.iterdir()):
            if u.is_dir() and u.name.lower() not in ("public", "default"):
                return u
    return usuarios / "steamuser"


def _prefijo_de(ruta):
    """Busca hacia arriba una carpeta de Wine (la que contiene drive_c)."""
    p = Path(ruta).expanduser()
    for d in [p, *p.parents]:
        if (d / "drive_c").is_dir():
            return d
    return None


def _heroic_prefijo(app):
    for base in heroic_dirs():
        cfg = load_json(base / "GamesConfig" / f"{app}.json", {})
        pfx = (cfg.get(app) or {}).get("winePrefix")
        if pfx and Path(pfx).expanduser().is_dir():
            return Path(pfx).expanduser()
    return None


def contexto(g):
    """Valores de los marcadores de Ludusavi (<base>, <home>, <winAppData>...) para un juego."""
    ctx = {"store": "", "base": None, "root": None, "game": None, "id": "", "prefijo": None}
    appid = steam_appid(g)
    if appid:
        ctx["store"], ctx["id"] = "steam", appid
        for lib in _bibliotecas_steam():
            acf = lib / "steamapps" / f"appmanifest_{appid}.acf"
            if acf.exists():
                m = re.search(r'"installdir"\s+"([^"]+)"', acf.read_text(errors="ignore"))
                if m:
                    ctx["root"], ctx["game"] = lib / "steamapps" / "common", m.group(1)
                    ctx["base"] = ctx["root"] / m.group(1)
                pfx = lib / "steamapps" / "compatdata" / appid / "pfx"
                if pfx.is_dir():
                    ctx["prefijo"] = pfx
                break
    else:
        cmd = g.get("comando", "")
        m = re.search(r"appName=([^&\s\"']+)", cmd)
        if m:
            ctx["store"] = {"legendary": "epic", "gog": "gog"}.get(
                (re.search(r"runner=(\w+)", cmd) or [None, ""])[1], "")
            ctx["prefijo"] = _heroic_prefijo(m.group(1))
        carpeta = g.get("seguir") or g.get("carpeta") or ""
        if carpeta and Path(carpeta).expanduser().is_dir():
            ctx["base"] = Path(carpeta).expanduser()
            ctx["root"], ctx["game"] = ctx["base"].parent, ctx["base"].name
            ctx["prefijo"] = ctx["prefijo"] or _prefijo_de(ctx["base"])
        if not ctx["prefijo"] and not plataforma.WINDOWS and re.match(r"\s*(\S*/)?wine\b", cmd):
            p = Path(os.environ.get("WINEPREFIX", HOME / ".wine"))
            ctx["prefijo"] = p if p.is_dir() else None
    return ctx


def _marcadores(ctx, windows):
    """Tabla de marcadores para rutas de Linux (windows=False) o de Windows (con prefijo de Wine
    en Linux, o las carpetas reales en Windows)."""
    m = {"<base>": ctx["base"], "<root>": ctx["root"], "<game>": ctx["game"],
         "<storeGameId>": ctx["id"] or "*", "<storeUserId>": "*", "<osUserName>": os.environ.get("USER") or
         os.environ.get("USERNAME") or "*"}
    if not windows:
        xdg_d = os.environ.get("XDG_DATA_HOME") or str(HOME / ".local" / "share")
        xdg_c = os.environ.get("XDG_CONFIG_HOME") or str(HOME / ".config")
        m.update({"<home>": HOME, "<xdgData>": xdg_d, "<xdgConfig>": xdg_c})
        return m
    if plataforma.WINDOWS:
        ev = os.environ.get
        casa = Path(ev("USERPROFILE", str(HOME)))
        m.update({"<home>": casa, "<winAppData>": ev("APPDATA", ""), "<winLocalAppData>": ev("LOCALAPPDATA", ""),
                  "<winLocalAppDataLow>": casa / "AppData" / "LocalLow", "<winDocuments>": casa / "Documents",
                  "<winPublic>": ev("PUBLIC", ""), "<winProgramData>": ev("PROGRAMDATA", ""),
                  "<winDir>": ev("WINDIR", "")})
        return m
    pfx = ctx["prefijo"]
    if not pfx:
        return None
    casa = _usuario_prefijo(pfx)
    drive = pfx / "drive_c"
    m.update({"<home>": casa, "<winAppData>": casa / "AppData" / "Roaming",
              "<winLocalAppData>": casa / "AppData" / "Local", "<winLocalAppDataLow>": casa / "AppData" / "LocalLow",
              "<winDocuments>": casa / "Documents", "<winPublic>": drive / "users" / "Public",
              "<winProgramData>": drive / "ProgramData", "<winDir>": drive / "windows"})
    return m


def _expandir(ruta, tabla):
    for k in set(re.findall(r"<[A-Za-z]+>", ruta)):
        v = tabla.get(k)
        if v in (None, ""):
            return None
        ruta = ruta.replace(k, "*" if v == "*" else glob.escape(str(v)))
    return ruta


def _aplica(cond, windows, ctx):
    if not cond:
        return True
    so = "windows" if windows else "linux"
    for c in cond:
        if c.get("os") and c["os"] != so:
            continue
        if c.get("store") and c["store"] != ctx["store"]:
            continue
        return True
    return False


def rutas_del_juego(g, indice=None):
    """Patrones de búsqueda (glob) de los guardados de un juego."""
    patrones = []
    for manual in filter(None, (g.get("guardados") or "").split(";")):
        p = Path(manual.strip()).expanduser()
        patrones.append(glob.escape(str(p)))
    indice = indice if indice is not None else load_json(INDICE, {})
    nombre = None
    appid = steam_appid(g)
    if appid:
        nombre = indice.get("steam", {}).get(appid)
    nombre = nombre or indice.get("nombres", {}).get(normalizar(g.get("nombre", "")))
    if not nombre:
        return patrones, None
    ctx = contexto(g)
    for windows in (False, True):
        if windows is False and plataforma.WINDOWS:
            continue
        tabla = _marcadores(ctx, windows)
        if tabla is None:
            continue
        for ruta, cond in indice["juegos"].get(nombre, []):
            if not _aplica(cond, windows, ctx):
                continue
            # las rutas de Windows del manifiesto usan «/»; en Linux también valen dentro del prefijo
            exp = _expandir(ruta.replace("\\", "/"), tabla)
            if exp and exp not in patrones:
                patrones.append(exp)
    return patrones, nombre


def archivos(patrones):
    vistos, res = set(), []
    for pat in patrones:
        for p in glob.glob(pat, recursive=True):
            pp = Path(p)
            candidatos = [pp] if pp.is_file() else [x for x in pp.rglob("*") if x.is_file()] if pp.is_dir() else []
            for f in candidatos:
                k = str(f)
                if k not in vistos:
                    vistos.add(k)
                    res.append(f)
    return sorted(res)


# ---------------------------------------------------------------- copias

def carpeta(gid):
    return DIR / gid


def _firma(lista):
    h = hashlib.sha1()
    for f in lista:
        try:
            st = f.stat()
        except OSError:
            continue
        h.update(f"{f}|{st.st_size}|{int(st.st_mtime)}\n".encode())
    return h.hexdigest()


def respaldar(g, motivo="", maximo=10, limite_mb=500, indice=None):
    """Crea una copia si los archivos cambiaron. Devuelve la ruta del .zip, "igual" si no hubo
    cambios, "nada" si no se encontraron guardados o "grande" si superan el límite."""
    patrones, _ = rutas_del_juego(g, indice)
    lista = archivos(patrones)
    if not lista:
        return "nada"
    total = sum(f.stat().st_size for f in lista if f.exists())
    if limite_mb and total > limite_mb * 1024 * 1024:
        return "grande"
    d = carpeta(g["id"])
    d.mkdir(parents=True, exist_ok=True)
    estado = load_json(d / "estado.json", {})
    firma = _firma(lista)
    if firma == estado.get("firma") and motivo != "manual":
        return "igual"
    destino = d / f"{datetime.now():%Y%m%d-%H%M%S}.zip"
    mapa = []
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for i, f in enumerate(lista):
            nombre = f"archivos/{i:05d}_{f.name}"
            try:
                z.write(f, nombre)
            except OSError:
                continue
            mapa.append({"zip": nombre, "ruta": str(f)})
        z.writestr("estante-x.json", json.dumps({"juego": g.get("nombre", ""), "motivo": motivo,
                                                 "fecha": datetime.now().isoformat(timespec="seconds"),
                                                 "archivos": mapa}, ensure_ascii=False, indent=1))
    save_json(d / "estado.json", {"firma": firma})
    podar(g["id"], maximo)
    return destino


def podar(gid, maximo):
    copias = sorted(carpeta(gid).glob("*.zip"))
    for z in copias[:-maximo] if maximo else []:
        z.unlink(missing_ok=True)


def copias(gid):
    res = []
    for z in sorted(carpeta(gid).glob("*.zip"), reverse=True):
        try:
            with zipfile.ZipFile(z) as zf:
                info = json.loads(zf.read("estante-x.json"))
        except (OSError, KeyError, ValueError, zipfile.BadZipFile):
            continue
        res.append({"ruta": str(z), "fecha": info.get("fecha", ""), "motivo": info.get("motivo", ""),
                    "archivos": len(info.get("archivos", [])), "bytes": z.stat().st_size})
    return res


def restaurar(ruta_zip, g, maximo=10):
    """Vuelve a poner los archivos de una copia. Antes guarda el estado actual como otra copia."""
    ruta_zip = Path(ruta_zip)
    if carpeta(g["id"]) not in ruta_zip.parents:
        raise ValueError("copia ajena")
    respaldar(g, "antes de restaurar", maximo=maximo + 1, limite_mb=0)
    with zipfile.ZipFile(ruta_zip) as z:
        info = json.loads(z.read("estante-x.json"))
        for a in info.get("archivos", []):
            dest = Path(a["ruta"])
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(a["zip"]))
    # la firma vieja ya no vale: la próxima copia se hará aunque el contenido coincida
    save_json(carpeta(g["id"]) / "estado.json", {})
    return len(info.get("archivos", []))
