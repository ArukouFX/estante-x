"""Servicios externos con API pública: logros de Steam y de RetroAchievements, tiempo para completar
(IGDB) y videos de fondo (tráileres de Steam con ffmpeg, enlaces con yt-dlp)."""

import json
import re
import subprocess
import time
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

from . import plataforma
from .importadores import steam_root
from .rutas import DATA_DIR, load_json, save_json
from .idiomas import STEAM, actual, tr

CACHE = DATA_DIR / "cache"
VIDEOS_DIR = DATA_DIR / "videos"
UA = {"User-Agent": "Mozilla/5.0 estante-x"}


def _get(url, data=None, headers=None, timeout=20):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _cache(nombre, horas, fn):
    """Guarda respuestas para no consultar las APIs en cada visita."""
    f = CACHE / f"{nombre}.json"
    c = load_json(f, None)
    if c and time.time() - c.get("t", 0) < horas * 3600:
        return c["v"]
    v = fn()
    save_json(f, {"t": time.time(), "v": v})
    return v


def normalizar(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"~[^~]*~", "", t)                       # etiquetas de RA como ~Hack~
    return re.sub(r"[^a-z0-9]", "", t)


# ---------------------------------------------------------------- Steam

def steamid_local():
    """SteamID64 del último usuario que inició sesión en Steam en esta PC."""
    root = steam_root()
    if not root:
        return ""
    try:
        txt = (root / "config" / "loginusers.vdf").read_text(errors="ignore")
    except OSError:
        return ""
    bloques = re.findall(r'"(\d{17})"\s*\{([^}]*)\}', txt)
    for sid, cuerpo in bloques:
        if re.search(r'"MostRecent"\s*"1"', cuerpo):
            return sid
    return bloques[0][0] if bloques else ""


def logros_steam(appid, clave, steamid, forzar=False):
    def pedir():
        base = "https://api.steampowered.com/ISteamUserStats"
        esquema = _get(f"{base}/GetSchemaForGame/v2/?key={clave}&appid={appid}&l={STEAM[actual()]}")
        defs = {a["name"]: a for a in esquema.get("game", {}).get("availableGameStats", {})
                .get("achievements", [])}
        jugador = _get(f"{base}/GetPlayerAchievements/v1/?appid={appid}&key={clave}"
                       f"&steamid={steamid}&l={STEAM[actual()]}").get("playerstats", {})
        lista = []
        for a in jugador.get("achievements", []):
            d = defs.get(a["apiname"], {})
            hecho = a.get("achieved") == 1
            lista.append({"titulo": a.get("name") or d.get("displayName", a["apiname"]),
                          "desc": a.get("description") or d.get("description", ""),
                          "icono": d.get("icon" if hecho else "icongray", ""),
                          "obtenido": datetime.fromtimestamp(a["unlocktime"]).isoformat()
                          if hecho and a.get("unlocktime") else None})
        lista.sort(key=lambda x: (x["obtenido"] is None, x["obtenido"] or ""), reverse=False)
        return lista
    if forzar:
        (CACHE / f"steam_{appid}.json").unlink(missing_ok=True)
    return _cache(f"steam_{appid}", 6, pedir)


# ---------------------------------------------------------------- RetroAchievements

RA = "https://retroachievements.org/API"


def ra_juegos(usuario, clave):
    def pedir():
        q = urllib.parse.urlencode({"u": usuario, "y": clave, "c": 500})
        return _get(f"{RA}/API_GetUserCompletionProgress.php?{q}").get("Results", [])
    return _cache(f"ra_juegos_{normalizar(usuario)}", 6, pedir)


def ra_buscar(nombre, usuario, clave):
    n = normalizar(nombre)
    for g in ra_juegos(usuario, clave):
        if normalizar(g.get("Title", "")) == n:
            return g
    return None


def logros_ra(game_id, usuario, clave, forzar=False):
    def pedir():
        q = urllib.parse.urlencode({"g": game_id, "u": usuario, "y": clave})
        d = _get(f"{RA}/API_GetGameInfoAndUserProgress.php?{q}")
        lista = []
        for a in (d.get("Achievements") or {}).values():
            fecha = a.get("DateEarnedHardcore") or a.get("DateEarned")
            badge = a.get("BadgeName", "")
            lista.append({"titulo": a.get("Title", ""), "desc": a.get("Description", ""),
                          "icono": f"https://media.retroachievements.org/Badge/{badge}"
                                   f"{'' if fecha else '_lock'}.png" if badge else "",
                          "obtenido": fecha.replace(" ", "T") if fecha else None})
        return lista
    if forzar:
        (CACHE / f"ra_{game_id}.json").unlink(missing_ok=True)
    return _cache(f"ra_{game_id}", 6, pedir)


# ---------------------------------------------------------------- IGDB (tiempo para completar)

def _igdb_token(cid, secreto):
    def pedir():
        q = urllib.parse.urlencode({"client_id": cid, "client_secret": secreto,
                                    "grant_type": "client_credentials"})
        return _get(f"https://id.twitch.tv/oauth2/token?{q}", data=b"")["access_token"]
    return _cache("igdb_token", 24 * 20, pedir)


def duracion_igdb(nombre, cid, secreto):
    """Horas «normal-completo» según IGDB, o "" si no hay datos."""
    tok = _igdb_token(cid, secreto)
    h = {"Client-ID": cid, "Authorization": f"Bearer {tok}"}
    seguro = nombre.replace('"', "")
    juegos = _get("https://api.igdb.com/v4/games", data=f'search "{seguro}"; fields id,name; limit 5;'.encode(),
                  headers=h)
    if not juegos:
        return ""
    n = normalizar(nombre)
    g = next((x for x in juegos if normalizar(x["name"]) == n), juegos[0])
    t = _get("https://api.igdb.com/v4/game_time_to_beats",
             data=f"fields hastily,normally,completely; where game_id = {g['id']};".encode(), headers=h)
    if not t:
        return ""
    t = t[0]
    normal = round((t.get("normally") or t.get("hastily") or 0) / 3600)
    completo = round((t.get("completely") or 0) / 3600)
    if not normal:
        return ""
    return f"{normal}-{completo}" if completo > normal else str(normal)


def horas_estimadas(texto):
    """'25' -> (25, None); '25-60' -> (25, 60)."""
    nums = [float(x) for x in re.findall(r"\d+(?:[.,]\d+)?", (texto or "").replace(",", "."))]
    if not nums:
        return None, None
    return nums[0], (nums[1] if len(nums) > 1 else None)


# ---------------------------------------------------------------- videos de fondo

def video_steam(appid, gid, segundos=90):
    """Descarga el tráiler principal de Steam como archivo local (Steam ya solo lo ofrece por
    transmisión DASH/HLS, que el navegador interno no reproduce directamente)."""
    if not plataforma.which("ffmpeg"):
        raise OSError(tr("Hace falta ffmpeg para guardar el tráiler de Steam"))
    d = _get(f"https://store.steampowered.com/api/appdetails?appids={appid}")
    pelis = d.get(str(appid), {}).get("data", {}).get("movies", [])
    if not pelis:
        raise OSError(tr("Este juego no tiene tráiler en Steam"))
    p = next((m for m in pelis if m.get("highlight")), pelis[0])
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    intentos = []
    if p.get("dash_av1"):
        intentos.append((p["dash_av1"], VIDEOS_DIR / f"{gid}.webm"))
    if p.get("hls_h264"):
        intentos.append((p["hls_h264"], VIDEOS_DIR / f"{gid}.mp4"))
    for k in ("webm", "mp4"):           # formato anterior de la API
        u = p.get(k, {}).get("max") or p.get(k, {}).get("480")
        if u:
            intentos.append((u, VIDEOS_DIR / f"{gid}.{k}"))
    for url, dest in intentos:
        r = subprocess.run(plataforma.anfitrion(["ffmpeg", "-y", "-loglevel", "error", "-t", str(segundos), "-i", url,
                            "-map", "0:v:0", "-an", "-c", "copy", str(dest)]),
                           capture_output=True, timeout=300)
        if r.returncode == 0 and dest.exists() and dest.stat().st_size > 50_000:
            return str(dest)
        dest.unlink(missing_ok=True)
    raise OSError(tr("No se pudo descargar el tráiler"))


def video_url(url, gid, segundos=120):
    """Un video de internet: enlace directo, o cualquier sitio que entienda yt-dlp."""
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    limpio = url.split("?")[0].lower()
    if limpio.endswith((".mp4", ".webm")):
        dest = VIDEOS_DIR / f"{gid}{Path(limpio).suffix}"
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
            leido = 0
            while chunk := r.read(1 << 16):
                leido += len(chunk)
                if leido > 300 * 1024 ** 2:
                    raise OSError(tr("El video pesa más de 300 MB"))
                f.write(chunk)
        return str(dest)
    if not plataforma.which("yt-dlp"):
        raise OSError(tr("Para enlaces de YouTube y otros sitios instala yt-dlp: {comando}", comando=plataforma.comando_instalar("yt-dlp")))
    for viejo in VIDEOS_DIR.glob(f"{gid}.*"):
        viejo.unlink()
    r = subprocess.run(plataforma.anfitrion(["yt-dlp", "-q", "--no-playlist", "-f", "bv*[height<=1080][vcodec^=av01]/bv*[height<=1080]",
                        "--download-sections", f"*0-{segundos}", "-o", str(VIDEOS_DIR / f"{gid}.%(ext)s"), url]),
                       capture_output=True, text=True, timeout=600)
    hechos = list(VIDEOS_DIR.glob(f"{gid}.*"))
    if r.returncode != 0 or not hechos:
        raise OSError((r.stderr or tr("yt-dlp no pudo descargar el video")).strip()[-200:])
    return str(hechos[0])
