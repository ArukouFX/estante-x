"""Clips de los últimos segundos con gpu-screen-recorder, y limpieza para no llenar el disco.

Mientras juegas, gpu-screen-recorder guarda en memoria los últimos N segundos (modo repetición).
Al pulsar la combinación del mando se le envía SIGUSR1 y escribe ese tramo en un archivo."""

import json
import os
import shutil
import signal
import subprocess
import time
from datetime import datetime, timedelta
from pathlib import Path

from . import plataforma
from .rutas import CLIPS_DIR, load_json, save_json

META_FILE = CLIPS_DIR / "meta.json"
TMP_DIR = CLIPS_DIR / ".buffer"
EXTS = (".mp4", ".mkv", ".webm")


def comando_gsr():
    if plataforma.WINDOWS:
        return ["ffmpeg"] if plataforma.which("ffmpeg") else None
    if plataforma.which("gpu-screen-recorder"):
        return ["gpu-screen-recorder"]
    if plataforma.which("flatpak"):
        r = subprocess.run(plataforma.anfitrion(["flatpak", "info", "com.dec05eba.gpu_screen_recorder"]), capture_output=True)
        if r.returncode == 0:
            return ["flatpak", "run", "--command=gpu-screen-recorder", "com.dec05eba.gpu_screen_recorder"]
    return None


class GrabadorGSR:
    """Mantiene gpu-screen-recorder en modo repetición mientras dura una partida."""

    def __init__(self):
        self.proc = None
        self.gid = None

    def disponible(self):
        return comando_gsr() is not None

    def iniciar(self, gid, segundos=30):
        self.detener()
        cmd = comando_gsr()
        if not cmd:
            return False
        TMP_DIR.mkdir(parents=True, exist_ok=True)
        self.gid = gid
        try:
            self.proc = subprocess.Popen(plataforma.anfitrion(
                cmd + ["-w", "screen", "-f", "60", "-a", "default_output", "-c", "mp4",
                       "-r", str(int(segundos)), "-o", str(TMP_DIR)]),
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        except OSError:
            self.proc = None
            return False
        return True

    def activo(self):
        return self.proc is not None and self.proc.poll() is None

    def guardar(self, timeout=12):
        """Pide el clip y espera el archivo. Devuelve la ruta final o None."""
        if not self.activo():
            return None
        antes = set(TMP_DIR.glob("*"))
        os.kill(self.proc.pid, signal.SIGUSR1)
        fin = time.time() + timeout
        while time.time() < fin:
            time.sleep(0.5)
            nuevos = [p for p in TMP_DIR.glob("*") if p not in antes and p.suffix in EXTS]
            if nuevos:
                p = nuevos[0]
                # esperar a que termine de escribirse
                tam = -1
                while tam != p.stat().st_size and time.time() < fin + 10:
                    tam = p.stat().st_size
                    time.sleep(0.7)
                destino = CLIPS_DIR / (self.gid or "general") / (datetime.now().strftime("%Y%m%d-%H%M%S") + p.suffix)
                destino.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(p), destino)
                miniatura(destino)
                return destino
        return None

    def detener(self):
        if self.activo():
            try:
                os.killpg(self.proc.pid, signal.SIGINT)
                self.proc.wait(timeout=5)
            except (OSError, subprocess.SubprocessError):
                try:
                    os.killpg(self.proc.pid, signal.SIGKILL)
                except OSError:
                    pass
        self.proc = None
        self.gid = None


class GrabadorSegmentos:
    """Repetición con ffmpeg, para Windows: graba la pantalla en tramos cortos que se van
    reemplazando y, al pedir un clip, une los últimos tramos. Sin sonido."""

    TRAMO = 5

    def __init__(self, entrada=None):
        self.proc = None
        self.gid = None
        self.segundos = 30
        # pantalla de Windows; las pruebas usan una fuente sintética
        self.entrada = entrada or ["-f", "gdigrab", "-framerate", "30", "-i", "desktop"]

    def disponible(self):
        return bool(plataforma.which("ffmpeg"))

    @staticmethod
    def _codificador():
        try:
            enc = subprocess.run(plataforma.anfitrion(["ffmpeg", "-hide_banner", "-encoders"]), capture_output=True,
                                 text=True, timeout=10).stdout
        except (OSError, subprocess.SubprocessError):
            enc = ""
        for c in ("h264_nvenc", "h264_amf", "h264_qsv", "h264_mf"):
            # que esté en la lista no basta: tiene que haber una tarjeta que lo soporte
            if f" {c} " in enc and subprocess.run(
                    ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                     "nullsrc=s=256x256", "-frames:v", "1", "-c:v", c, "-f", "null", "-"],
                    capture_output=True, timeout=20).returncode == 0:
                return ["-c:v", c]
        return ["-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency", "-crf", "26"]

    def iniciar(self, gid, segundos=30):
        self.detener()
        if not self.disponible():
            return False
        shutil.rmtree(TMP_DIR, ignore_errors=True)
        TMP_DIR.mkdir(parents=True, exist_ok=True)
        self.gid, self.segundos = gid, int(segundos)
        tramos = self.segundos // self.TRAMO + 2
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", *self.entrada, *self._codificador(),
               "-pix_fmt", "yuv420p", "-force_key_frames", f"expr:gte(t,n_forced*{self.TRAMO})",
               "-f", "segment",
               "-segment_time", str(self.TRAMO), "-segment_wrap", str(tramos),
               "-reset_timestamps", "1", str(TMP_DIR / "tramo%03d.ts")]
        try:
            self.proc = plataforma.lanzar(cmd)
        except OSError:
            self.proc = None
            return False
        return True

    def activo(self):
        return self.proc is not None and self.proc.poll() is None

    def guardar(self, timeout=12):
        if not self.activo():
            return None
        # el tramo que se está escribiendo se deja fuera: los demás están completos
        tramos = sorted(TMP_DIR.glob("tramo*.ts"), key=lambda p: p.stat().st_mtime)[:-1]
        tramos = tramos[-(self.segundos // self.TRAMO + 1):]
        if not tramos:
            return None
        destino = CLIPS_DIR / (self.gid or "general") / (datetime.now().strftime("%Y%m%d-%H%M%S") + ".mp4")
        destino.parent.mkdir(parents=True, exist_ok=True)
        lista = TMP_DIR / "lista.txt"
        lista.write_text("".join(f"file '{p.as_posix()}'\n" for p in tramos), encoding="utf-8")
        try:
            subprocess.run(plataforma.anfitrion(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                            "-i", str(lista), "-c", "copy", "-movflags", "+faststart", str(destino)]),
                           capture_output=True, timeout=timeout + 30)
        except (OSError, subprocess.SubprocessError):
            return None
        if not destino.exists():
            return None
        miniatura(destino)
        return destino

    def detener(self):
        if self.activo():
            try:
                self.proc.terminate()
                self.proc.wait(timeout=5)
            except (OSError, subprocess.SubprocessError):
                self.proc.kill()
        self.proc = None
        self.gid = None


# en Windows no hay gpu-screen-recorder: se graba con ffmpeg
Grabador = GrabadorSegmentos if plataforma.WINDOWS else GrabadorGSR


def miniatura(video):
    """Imagen de portada del clip (necesita ffmpeg; si no está, la galería usa el video)."""
    if not plataforma.which("ffmpeg"):
        return None
    dest = video.with_suffix(".jpg")
    subprocess.run(plataforma.anfitrion(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", str(video),
                    "-frames:v", "1", "-vf", "scale=640:-2", str(dest)]),
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    return dest if dest.exists() else None


# ---------------------------------------------------------------- datos de los clips

def meta():
    return load_json(META_FILE, {})


def guardar_meta(m):
    save_json(META_FILE, m)


def clips_de(gid):
    d = CLIPS_DIR / gid
    if not d.is_dir():
        return []
    return sorted((p for p in d.iterdir() if p.suffix in EXTS), reverse=True)


def todos():
    if not CLIPS_DIR.is_dir():
        return []
    return [p for p in CLIPS_DIR.glob("*/*") if p.suffix in EXTS and p.parent != TMP_DIR]


def borrar(p):
    p = Path(p)
    for f in (p, p.with_suffix(".jpg")):
        if f.exists() and CLIPS_DIR in f.parents:
            f.unlink()
    m = meta()
    if m.pop(str(p), None) is not None:
        guardar_meta(m)


def limpiar(dias=30, limite_gb=10):
    """Borra clips viejos y, si se supera el límite, los más antiguos. Los favoritos se conservan.
    Devuelve (cantidad borrada, bytes liberados)."""
    m = meta()
    lista = sorted(todos(), key=lambda p: p.stat().st_mtime)
    borrados, liberado = 0, 0
    if dias and dias > 0:
        corte = time.time() - timedelta(days=dias).total_seconds()
        for p in list(lista):
            if p.stat().st_mtime < corte and not m.get(str(p), {}).get("fav"):
                liberado += p.stat().st_size
                borrar(p)
                lista.remove(p)
                borrados += 1
    if limite_gb and limite_gb > 0:
        limite = limite_gb * 1024 ** 3
        total = sum(p.stat().st_size for p in lista)
        for p in list(lista):
            if total <= limite:
                break
            if m.get(str(p), {}).get("fav"):
                continue
            tam = p.stat().st_size
            borrar(p)
            total -= tam
            liberado += tam
            borrados += 1
    if TMP_DIR.exists():
        for p in TMP_DIR.iterdir():
            if time.time() - p.stat().st_mtime > 3600:
                p.unlink()
    return borrados, liberado


def uso():
    return sum(p.stat().st_size for p in todos())


def marcar(p, **campos):
    m = meta()
    m.setdefault(str(p), {}).update(campos)
    guardar_meta(m)
    return m[str(p)]


def info(p):
    return meta().get(str(p), {})


def json_dumps(x):
    return json.dumps(x, ensure_ascii=False)
