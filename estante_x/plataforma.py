"""Diferencias entre sistemas: Linux (Arch, Debian y derivadas) y Windows.

El resto del código pregunta aquí dónde guardar datos, cómo abrir un archivo, cómo apagar la PC,
qué procesos hay o cómo instalar algo, y no necesita saber en qué sistema corre."""

import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

WINDOWS = sys.platform == "win32"
EMPAQUETADO = getattr(sys, "frozen", False)      # ejecutable de PyInstaller (Windows)
HOME = Path.home()

if WINDOWS:                                      # pragma: no cover - solo en Windows
    import winreg
else:
    winreg = None


# ---------------------------------------------------------------- carpetas

def dir_config(app):
    if WINDOWS:
        return Path(os.environ.get("APPDATA", HOME / "AppData" / "Roaming")) / app
    return HOME / ".config" / app


def dir_datos(app):
    if WINDOWS:
        return Path(os.environ.get("LOCALAPPDATA", HOME / "AppData" / "Local")) / app
    return HOME / ".local" / "share" / app


def dir_descargas():
    for nombre in ("Descargas", "Downloads"):
        d = HOME / nombre
        if d.is_dir():
            return d
    return HOME


# ---------------------------------------------------------------- distribución

def distro():
    """'windows', 'arch', 'debian' u 'otra'."""
    if WINDOWS:
        return "windows"
    try:
        datos = dict(l.split("=", 1) for l in Path("/etc/os-release").read_text().splitlines() if "=" in l)
    except OSError:
        return "otra"
    ids = (datos.get("ID", "") + " " + datos.get("ID_LIKE", "")).replace('"', "").split()
    if any(i in ("arch", "cachyos", "manjaro", "endeavouros") for i in ids):
        return "arch"
    if any(i in ("debian", "ubuntu", "neon") for i in ids):
        return "debian"
    return "otra"


# nombre del paquete en cada sistema; None si no existe ahí
PAQUETES = {
    "spectacle": {"arch": "spectacle", "debian": "kde-spectacle"},
    "python-evdev": {"arch": "python-evdev", "debian": "python3-evdev"},
    "gpu-screen-recorder": {"arch": "gpu-screen-recorder", "debian": None},
    "yt-dlp": {"arch": "yt-dlp", "debian": "yt-dlp", "windows": "yt-dlp.yt-dlp"},
    "ffmpeg": {"arch": "ffmpeg", "debian": "ffmpeg", "windows": "Gyan.FFmpeg"},
    "gamemode": {"arch": "gamemode", "debian": "gamemode"},
    "mangohud": {"arch": "mangohud", "debian": "mangohud"},
    "gamescope": {"arch": "gamescope", "debian": "gamescope"},
    "python-yaml": {"arch": "python-yaml", "debian": "python3-yaml"},
}


def comando_instalar(paquete):
    """Comando sugerido para instalar algo en este sistema ('' si no aplica)."""
    d = distro()
    nombres = PAQUETES.get(paquete, {})
    nombre = nombres.get(d, paquete if d in ("arch", "debian") else None)
    if paquete == "gpu-screen-recorder" and d == "debian":
        return "flatpak install flathub com.dec05eba.gpu_screen_recorder"
    if paquete == "gpu-screen-recorder" and d == "arch":
        return "yay -S gpu-screen-recorder"
    if not nombre:
        return ""
    if d == "arch":
        return f"sudo pacman -S {nombre}"
    if d == "debian":
        return f"sudo apt install {nombre}"
    if d == "windows":
        return f"winget install {nombre}"
    return nombre


# ---------------------------------------------------------------- abrir, energía

def abrir(objetivo):
    """Abre un archivo, carpeta o dirección con la aplicación predeterminada."""
    objetivo = str(objetivo)
    if WINDOWS:
        os.startfile(objetivo)                   # noqa: S606  (pragma: no cover)
    else:
        subprocess.Popen(["xdg-open", objetivo], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def comando_url(url):
    """Comando de texto que abre una dirección (steam://, heroic://) con su aplicación."""
    if WINDOWS:
        return f'cmd /c start "" "{url}"'
    return f"xdg-open {shlex.quote(url)}"


def energia(accion):
    if WINDOWS:
        cmds = {"suspender": ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"],
                "reiniciar": ["shutdown", "/r", "/t", "0"], "apagar": ["shutdown", "/s", "/t", "0"]}
    else:
        cmds = {"suspender": ["systemctl", "suspend"], "reiniciar": ["systemctl", "reboot"],
                "apagar": ["systemctl", "poweroff"]}
    if accion in cmds:
        subprocess.Popen(cmds[accion])


# ---------------------------------------------------------------- comandos y procesos

def dividir(comando):
    """Separa un comando en argumentos. En Windows respeta las barras invertidas de las rutas."""
    if not WINDOWS:
        return shlex.split(os.path.expanduser(comando))
    partes = shlex.split(os.path.expandvars(comando), posix=False)
    return [p[1:-1] if len(p) > 1 and p[0] == p[-1] == '"' else p for p in partes]


def citar(texto):
    """Pone un argumento entre comillas si hace falta, según el sistema."""
    texto = str(texto)
    if WINDOWS:
        return f'"{texto}"' if " " in texto or not texto else texto
    return shlex.quote(texto)


def lanzar(args, cwd=None, env=None):
    """Abre un proceso separado de Estante X (en Linux, en su propia sesión)."""
    extra = {}
    if WINDOWS:
        extra["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP   # pragma: no cover
    else:
        extra["start_new_session"] = True
    return subprocess.Popen(args, cwd=cwd, env=env, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, **extra)


def procesos():
    """(pid, argumentos, grupo, nombre) de cada proceso.

    En Linux, grupo es la sesión (el juego se lanza en una sesión propia). En Windows, donde no
    hay sesiones, grupo es el proceso padre y Partida recorre la cadena de padres."""
    if WINDOWS:
        return _procesos_windows()
    out = []
    for d in os.scandir("/proc"):
        if not d.name.isdigit():
            continue
        try:
            with open(f"/proc/{d.name}/cmdline", "rb") as f:
                args = [a.decode(errors="ignore") for a in f.read().split(b"\0") if a]
            with open(f"/proc/{d.name}/stat", encoding="utf-8", errors="ignore") as f:
                stat = f.read()
            comm = stat[stat.index("(") + 1:stat.rindex(")")]
            sid = int(stat[stat.rindex(")") + 2:].split()[3])
        except (OSError, ValueError, IndexError):
            continue
        out.append((int(d.name), args, sid, comm))
    return out


def _procesos_windows():                          # pragma: no cover - solo en Windows
    try:
        import psutil
    except ImportError:
        return []
    out = []
    for p in psutil.process_iter(["pid", "ppid", "name", "cmdline"]):
        i = p.info
        out.append((i["pid"], i.get("cmdline") or [], i.get("ppid") or 0, i.get("name") or ""))
    return out


def desciende_de(procs, raiz):
    """True si algún proceso vivo es descendiente de raiz (Windows: por la cadena de padres)."""
    padre = {pid: grupo for pid, _, grupo, _ in procs}
    for pid in padre:
        visto, actual = 0, pid
        while actual in padre and visto < 64:
            actual = padre[actual]
            if actual == raiz:
                return True
            visto += 1
    return False


def steam_juego_activo():                         # pragma: no cover - solo en Windows
    """AppId del juego de Steam en curso según el registro de Windows (0 si ninguno)."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
            return int(winreg.QueryValueEx(k, "RunningAppID")[0])
    except OSError:
        return 0


def steam_ruta_windows():                         # pragma: no cover - solo en Windows
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
            return Path(winreg.QueryValueEx(k, "SteamPath")[0])
    except OSError:
        return Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Steam"


# ---------------------------------------------------------------- inicio automático

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def autostart_windows(activar, nombre, comando):  # pragma: no cover - solo en Windows
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
        if activar:
            winreg.SetValueEx(k, nombre, 0, winreg.REG_SZ, comando)
        else:
            try:
                winreg.DeleteValue(k, nombre)
            except OSError:
                pass


def autostart_windows_activo(nombre):             # pragma: no cover - solo en Windows
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, nombre)
            return True
    except OSError:
        return False


# ---------------------------------------------------------------- capturas y sonidos

def captura_pantalla(destino: Path):
    """Captura la pantalla completa en destino (PNG). Devuelve la ruta o None."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    if WINDOWS:
        try:                                      # pragma: no cover - solo en Windows
            from PIL import ImageGrab
            ImageGrab.grab(all_screens=False).save(destino)
            return destino
        except (ImportError, OSError):
            return None
    opciones = []
    if shutil.which("spectacle"):
        opciones.append(["spectacle", "-b", "-n", "-m", "-o", str(destino)])
    if shutil.which("grim"):
        opciones.append(["grim", str(destino)])
    if shutil.which("gnome-screenshot"):
        opciones.append(["gnome-screenshot", "-f", str(destino)])
    if shutil.which("import"):
        opciones.append(["import", "-window", "root", str(destino)])
    for cmd in opciones:
        try:
            subprocess.run(cmd, timeout=15, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError):
            continue
        if destino.exists() and destino.stat().st_size > 0:
            return destino
    return None


def sonido_obturador():
    if WINDOWS:
        try:                                      # pragma: no cover - solo en Windows
            import winsound
            winsound.MessageBeep(winsound.MB_OK)
        except (ImportError, RuntimeError):
            pass
        return
    for f in ("/usr/share/sounds/freedesktop/stereo/camera-shutter.oga",
              "/usr/share/sounds/ocean/stereo/screen-capture.oga"):
        if os.path.exists(f) and shutil.which("paplay"):
            subprocess.Popen(["paplay", f], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
