"""Importacion de juegos: Steam, Lutris, Heroic (Epic, GOG, Amazon, propios) y carpetas de ROMs."""

import glob
import os
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote

from . import plataforma

HOME = Path.home()


# ---------------------------------------------------------------- Steam

def steam_root():
    if plataforma.WINDOWS:
        p = plataforma.steam_ruta_windows()
        return p if (p / "steamapps").is_dir() else None
    for p in ("~/.local/share/Steam", "~/.steam/steam",
              "~/.var/app/com.valvesoftware.Steam/.local/share/Steam"):
        p = Path(p).expanduser()
        if (p / "steamapps").is_dir():
            return p
    return None


def steam_cache_art(appid, name):
    root = steam_root()
    if not root:
        return ""
    cache = root / "appcache" / "librarycache"
    for pattern in (f"{appid}/{name}.jpg", f"{appid}_{name}.jpg", f"{appid}/**/{name}*.jpg"):
        found = glob.glob(str(cache / pattern), recursive=True)
        if found:
            return found[0]
    return ""


def import_steam():
    root = steam_root()
    if not root:
        return []
    libs = {root}
    vdf = root / "steamapps" / "libraryfolders.vdf"
    if vdf.exists():
        for m in re.finditer(r'"path"\s+"([^"]+)"', vdf.read_text(errors="ignore")):
            libs.add(Path(m.group(1).replace("\\\\", "\\")))
    skip = ("proton", "steam linux runtime", "steamworks common", "steamvr")
    games = []
    for lib in libs:
        for acf in glob.glob(str(lib / "steamapps" / "appmanifest_*.acf")):
            text = Path(acf).read_text(errors="ignore")
            appid = re.search(r'"appid"\s+"(\d+)"', text)
            name = re.search(r'"name"\s+"([^"]+)"', text)
            if not appid or not name or any(s in name.group(1).lower() for s in skip):
                continue
            aid = appid.group(1)
            games.append({"nombre": name.group(1), "comando": f"steam steam://rungameid/{aid}",
                          "portada": steam_cache_art(aid, "library_600x900"),
                          "fondo": steam_cache_art(aid, "library_hero"), "origen": "Steam"})
    return games


def steam_screenshots(appid):
    """Capturas tomadas con Steam para un juego."""
    root = steam_root()
    if not root or not appid:
        return []
    return sorted(glob.glob(str(root / "userdata" / "*" / "760" / "remote" / str(appid)
                                / "screenshots" / "*.jpg")))


# ---------------------------------------------------------------- Lutris

def import_lutris():
    if not plataforma.which("lutris"):
        return []
    try:
        out = subprocess.run(plataforma.anfitrion(["lutris", "-l", "-j"]), capture_output=True,
                             text=True, timeout=60).stdout
        data = json.loads(out[out.index("["):])
    except (subprocess.SubprocessError, ValueError, OSError):
        return []
    games = []
    for g in data:
        slug = g.get("slug")
        if not slug or g.get("runner") == "steam":
            continue
        cover = ""
        for d in ("~/.local/share/lutris/coverart", "~/.cache/lutris/coverart"):
            for ext in ("jpg", "png"):
                p = Path(d).expanduser() / f"{slug}.{ext}"
                if p.exists():
                    cover = str(p)
        games.append({"nombre": g.get("name", slug), "comando": f"lutris lutris:rungame/{slug}",
                      "portada": cover, "origen": "Lutris"})
    return games


# ---------------------------------------------------------------- Heroic

def heroic_dirs():
    if plataforma.WINDOWS:
        p = Path(os.environ.get("APPDATA", HOME)) / "heroic"
        return [p] if p.is_dir() else []
    return [p for p in (HOME / ".config" / "heroic",
                        HOME / ".var/app/com.heroicgameslauncher.hgl/config/heroic") if p.is_dir()]


def _load(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _heroic_cmd(app_name, runner):
    url = f"heroic://launch?appName={quote(app_name)}&runner={runner}"
    return plataforma.comando_url(url)


def import_heroic():
    games = []
    for base in heroic_dirs():
        # Epic (legendary)
        leg = base / "legendaryConfig" / "legendary"
        for app, info in _load(leg / "installed.json", {}).items():
            meta = _load(leg / "metadata" / f"{app}.json", {}).get("metadata", {})
            imgs = {i.get("type"): i.get("url") for i in meta.get("keyImages", [])}
            games.append({"nombre": info.get("title", app), "comando": _heroic_cmd(app, "legendary"),
                          "origen": "Epic", "seguir": info.get("install_path", ""),
                          "portada_url": imgs.get("DieselGameBoxTall") or "",
                          "fondo_url": imgs.get("DieselGameBox") or ""})
        # GOG
        lib = {g.get("app_name"): g for g in
               _load(base / "store_cache" / "gog_library.json", {}).get("games", [])}
        for inst in _load(base / "gog_store" / "installed.json", {}).get("installed", []):
            app = inst.get("appName")
            info = lib.get(app, {})
            games.append({"nombre": info.get("title", app), "comando": _heroic_cmd(app, "gog"),
                          "origen": "GOG", "seguir": inst.get("install_path", ""),
                          "portada_url": info.get("art_cover") or "",
                          "fondo_url": info.get("art_background") or ""})
        # Amazon (nile)
        lib = {g.get("app_name"): g for g in
               _load(base / "store_cache" / "nile_library.json", {}).get("library", [])}
        installed = _load(base / "nile_config" / "nile" / "installed.json", [])
        for inst in installed if isinstance(installed, list) else []:
            app = inst.get("id")
            info = lib.get(app, {})
            games.append({"nombre": info.get("title", app), "comando": _heroic_cmd(app, "nile"),
                          "origen": "Amazon", "seguir": inst.get("path", ""),
                          "portada_url": info.get("art_cover") or "",
                          "fondo_url": info.get("art_background") or ""})
        # juegos agregados a mano en Heroic
        for g in _load(base / "sideload_apps" / "library.json", {}).get("games", []):
            app = g.get("app_name")
            if not app:
                continue
            exe = (g.get("install") or {}).get("executable", "")
            games.append({"nombre": g.get("title", app), "comando": _heroic_cmd(app, "sideload"),
                          "origen": "Heroic", "seguir": str(Path(exe).parent) if exe else "",
                          "portada_url": g.get("art_cover") or "", "fondo_url": ""})
    return [g for g in games if g["nombre"]]


# ---------------------------------------------------------------- ROMs y emuladores

# nombre: (extensiones, nucleos de RetroArch en orden de preferencia, emulador propio, sistema libretro)
SISTEMAS = {
    "NES": ([".nes"], ["mesen", "nestopia", "fceumm"], None,
            "Nintendo - Nintendo Entertainment System"),
    "SNES": ([".sfc", ".smc"], ["snes9x", "bsnes"], None,
             "Nintendo - Super Nintendo Entertainment System"),
    "Game Boy": ([".gb", ".gbc"], ["gambatte", "sameboy", "mgba"], None, "Nintendo - Game Boy"),
    "Game Boy Advance": ([".gba"], ["mgba", "vba_next"], None, "Nintendo - Game Boy Advance"),
    "Nintendo 64": ([".n64", ".z64", ".v64"], ["mupen64plus_next", "parallel_n64"], None,
                    "Nintendo - Nintendo 64"),
    "Nintendo DS": ([".nds"], ["melonds", "desmume"], "melonDS {rom}", "Nintendo - Nintendo DS"),
    "Mega Drive": ([".md", ".gen", ".smd"], ["genesis_plus_gx", "picodrive"], None,
                   "Sega - Mega Drive - Genesis"),
    "PlayStation": ([".cue", ".chd", ".pbp", ".m3u"], ["swanstation", "mednafen_psx_hw",
                                                       "pcsx_rearmed"], "duckstation-qt -fullscreen {rom}",
                    "Sony - PlayStation"),
    "PlayStation 2": ([".iso", ".chd"], [], "pcsx2-qt -fullscreen -batch {rom}",
                      "Sony - PlayStation 2"),
    "PSP": ([".iso", ".cso", ".chd"], ["ppsspp"], "PPSSPPSDL --fullscreen {rom}",
            "Sony - PlayStation Portable"),
    "GameCube / Wii": ([".iso", ".rvz", ".gcz", ".wbfs"], ["dolphin"], "dolphin-emu -b -e {rom}",
                       "Nintendo - GameCube"),
}

CORE_DIRS = ["/usr/lib/libretro", "/usr/lib/x86_64-linux-gnu/libretro",
             str(HOME / ".config/retroarch/cores"),
             str(HOME / ".var/app/org.libretro.RetroArch/config/retroarch/cores")]
RETROARCH_WIN = [Path(os.environ.get("APPDATA", HOME)) / "RetroArch", Path(r"C:\RetroArch-Win64"),
                 Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "RetroArch"]


def retroarch():
    """Ejecutable de RetroArch y carpetas de núcleos de este sistema."""
    if plataforma.WINDOWS:
        for d in RETROARCH_WIN:
            if (d / "retroarch.exe").exists():
                return str(d / "retroarch.exe"), [str(d / "cores")]
        return plataforma.which("retroarch"), []
    return plataforma.which("retroarch"), CORE_DIRS


def find_core(cores):
    ext = "dll" if plataforma.WINDOWS else "so"
    for c in cores:
        for d in retroarch()[1]:
            p = Path(d) / f"{c}_libretro.{ext}"
            if p.exists():
                return str(p)
    return ""


def plantilla_sistema(sistema):
    """Comando sugerido para un sistema: {rom} se reemplaza por el archivo."""
    exts, cores, propio, _ = SISTEMAS[sistema]
    core = find_core(cores)
    ra = retroarch()[0]
    if core and ra:
        ra = plataforma.citar(ra) if plataforma.WINDOWS else "retroarch"
        return f"{ra} -f -L {plataforma.citar(core)} {{rom}}"
    if propio and plataforma.which(propio.split()[0]):
        return propio
    if cores:
        return f"retroarch -f -L /usr/lib/libretro/{cores[0]}_libretro.so {{rom}}"
    return propio or "retroarch {rom}"


def nombre_rom(path):
    """Nombre legible: quita extension y etiquetas como (USA) o [!]."""
    n = Path(path).stem
    limpio = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", n).strip()
    return limpio or n


def import_roms(carpeta, sistema, plantilla):
    exts = tuple(SISTEMAS[sistema][0])
    libretro = SISTEMAS[sistema][3]
    games = []
    archivos = sorted(p for p in Path(carpeta).expanduser().rglob("*")
                      if p.is_file() and p.suffix.lower() in exts)
    # en PlayStation, si hay .m3u se omiten los .cue que ya incluye
    if any(p.suffix.lower() == ".m3u" for p in archivos):
        archivos = [p for p in archivos if p.suffix.lower() != ".cue"]
    for p in archivos:
        cmd = plantilla.replace("{rom}", plataforma.citar(p))
        sysname = libretro
        if sistema == "Game Boy" and p.suffix.lower() == ".gbc":
            sysname = "Nintendo - Game Boy Color"
        games.append({"nombre": nombre_rom(p), "comando": cmd, "origen": sistema,
                      "categorias": [sistema], "libretro": [sysname, p.stem]})
    return games
