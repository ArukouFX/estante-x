"""Control remoto desde el movil o la laptop por la red de casa.

Servidor HTTP minimo (biblioteca estandar), un hilo por peticion, sin dependencias.
Protegido con un PIN de 6 digitos; tras 5 intentos fallidos se bloquea 60 segundos."""

import hashlib
import hmac
import json
import secrets
import socket
import threading
import time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from PyQt6.QtCore import QObject, Qt, pyqtSignal
from PyQt6.QtGui import QImage

from . import idiomas
from .rutas import DATA_DIR, MINIATURAS_DIR, WEB_DIR, load_json, save_json

SESIONES_FILE = DATA_DIR / "remoto_sesiones.json"
# descubrimiento: las aplicaciones del control remoto envían PREGUNTA por difusión UDP a este
# puerto y cada Estante X activo responde con su nombre y el puerto del control remoto
PUERTO_DESCUBRIR = 8764
PREGUNTA = b"ESTANTE-X?"


def ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def nuevo_pin():
    return f"{secrets.randbelow(10**6):06d}"


def miniatura(gid, portada):
    """Portada reducida a 240 px de ancho, guardada en cache."""
    dest = MINIATURAS_DIR / f"{gid}.jpg"
    if dest.exists() and portada and Path(portada).exists() and \
            dest.stat().st_mtime >= Path(portada).stat().st_mtime:
        return dest
    if not portada or not Path(portada).exists():
        return None
    img = QImage(portada)
    if img.isNull():
        return None
    MINIATURAS_DIR.mkdir(parents=True, exist_ok=True)
    img.scaledToWidth(240, Qt.TransformationMode.SmoothTransformation).save(str(dest), "JPG", 82)
    return dest


def miniatura_archivo(it):
    """Miniatura de 480 px de una captura (o la portada ya hecha de un clip)."""
    if it["video"]:
        p = it.get("poster")
        return Path(p) if p and Path(p).exists() else None
    ruta = Path(it["ruta"])
    dest = MINIATURAS_DIR / "galeria" / (hashlib.sha1(str(ruta).encode()).hexdigest()[:16] + ".jpg")
    if dest.exists() and dest.stat().st_mtime >= ruta.stat().st_mtime:
        return dest
    img = QImage(str(ruta))
    if img.isNull():
        return None
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.scaledToWidth(min(480, img.width()), Qt.TransformationMode.SmoothTransformation).save(str(dest), "JPG", 80)
    return dest


class Remoto(QObject):
    jugar = pyqtSignal(str)
    captura = pyqtSignal()
    clip = pyqtSignal()
    cerrar = pyqtSignal()
    energia = pyqtSignal(str)
    mostrar = pyqtSignal()

    def __init__(self, parent, datos):
        """datos: funcion que devuelve (lista de juegos, nombre del juego en curso)."""
        super().__init__(parent)
        self.datos = datos
        self.server = None
        self.faro = None
        self.pin = ""
        self.sesiones = set()
        self.fallos = []
        self.version = 0
        self.control = True
        self.sincro = None            # {"codigo": str, "fn": función(carga) -> respuesta}
        self.equipo = ""
        self.galeria = lambda: []     # [{ruta, gid, juego, fecha, video, poster}]
        self.tokens = {}
        self.eventos = []
        self.n_evento = 0

    def evento(self, titulo, texto="", icono=""):
        """Aviso para los móviles conectados (logros, descargas, precios, tiempo de juego...)."""
        self.n_evento += 1
        self.eventos = (self.eventos + [{"n": self.n_evento, "titulo": titulo, "texto": texto,
                                         "icono": icono, "t": time.time()}])[-50:]

    def lista_galeria(self):
        res = []
        tokens = {}
        for it in self.galeria():
            tok = hashlib.sha1(str(it["ruta"]).encode()).hexdigest()[:16]
            tokens[tok] = it
            res.append({"id": tok, "juego": it["juego"], "gid": it["gid"], "fecha": it["fecha"],
                        "video": it["video"]})
        self.tokens = tokens
        return res

    def activo(self):
        return self.server is not None

    def iniciar(self, puerto, pin, control=True, sincro=None, equipo=""):
        self.detener()
        self.pin = pin
        self.control = control
        self.sincro = sincro
        self.equipo = equipo
        self.sesiones = set(load_json(SESIONES_FILE, []))
        remoto = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code, body=b"", tipo="application/json", extra=None):
                self.send_response(code)
                self.send_header("Content-Type", tipo)
                self.send_header("Content-Length", str(len(body)))
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(body)

            def _json(self, data, code=200):
                self._send(code, json.dumps(data, ensure_ascii=False).encode("utf-8"))

            def _auth(self):
                c = SimpleCookie(self.headers.get("Cookie", ""))
                return "ex" in c and c["ex"].value in remoto.sesiones

            def _archivo(self, ruta, tipo, descarga=False):
                """Envía un archivo por partes (admite Range, para poder adelantar los videos)."""
                tam = ruta.stat().st_size
                ini, fin = 0, tam - 1
                rango = self.headers.get("Range", "")
                if rango.startswith("bytes="):
                    a, _, b = rango[6:].split(",")[0].partition("-")
                    try:
                        ini = int(a) if a else max(0, tam - int(b))
                        fin = int(b) if a and b else tam - 1
                    except ValueError:
                        ini, fin = 0, tam - 1
                    fin = min(fin, tam - 1)
                self.send_response(206 if rango else 200)
                self.send_header("Content-Type", tipo)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(fin - ini + 1))
                if rango:
                    self.send_header("Content-Range", f"bytes {ini}-{fin}/{tam}")
                if descarga:
                    self.send_header("Content-Disposition", f'attachment; filename="{ruta.name}"')
                self.end_headers()
                with open(ruta, "rb") as f:
                    f.seek(ini)
                    quedan = fin - ini + 1
                    while quedan > 0:
                        parte = f.read(min(1 << 16, quedan))
                        if not parte:
                            break
                        try:
                            self.wfile.write(parte)
                        except OSError:
                            return
                        quedan -= len(parte)

            def do_GET(self):
                u = urlparse(self.path)
                if not remoto.control:
                    return self._send(404)
                if u.path == "/":
                    body = (WEB_DIR / "remoto.html").read_bytes()
                    return self._send(200, body, "text/html; charset=utf-8")
                if u.path == "/manifest.webmanifest":
                    body = json.dumps({
                        "name": "Estante X", "short_name": "Estante X", "start_url": "/",
                        "display": "standalone", "background_color": "#14100c", "theme_color": "#14100c",
                        "icons": [{"src": "/icono.svg", "sizes": "any", "type": "image/svg+xml"}]}).encode()
                    return self._send(200, body, "application/manifest+json")
                if u.path == "/catalogo.js":
                    body = ("window.IDIOMA = " + json.dumps(idiomas.catalogo(), ensure_ascii=False) + ";").encode()
                    return self._send(200, body, "text/javascript; charset=utf-8", {"Cache-Control": "no-store"})
                if u.path == "/idioma.js":
                    return self._send(200, (WEB_DIR / "idioma.js").read_bytes(), "text/javascript; charset=utf-8")
                if u.path in ("/logo.svg", "/icono.svg"):
                    body = (WEB_DIR / u.path[1:]).read_bytes()
                    return self._send(200, body, "image/svg+xml", {"Cache-Control": "max-age=86400"})
                if not self._auth():
                    return self._json({"error": "pin"}, 401)
                if u.path == "/api/estado":
                    juegos, jugando = remoto.datos()
                    v = parse_qs(u.query).get("v", [""])[0]
                    res = {"jugando": jugando, "v": remoto.version}
                    if v != str(remoto.version):
                        res["juegos"] = [{"id": g["id"], "nombre": g["nombre"],
                                          "origen": g.get("origen") or "Mis juegos",
                                          "estado": g.get("estado", ""),
                                          "fav": bool(g.get("favorito")),
                                          "tiempo": g.get("tiempo", 0),
                                          "img": bool(g.get("portada"))} for g in juegos]
                    return self._json(res)
                if u.path == "/api/galeria":
                    return self._json(remoto.lista_galeria())
                if u.path == "/api/eventos":
                    try:
                        desde = int(parse_qs(u.query).get("desde", ["-1"])[0])
                    except ValueError:
                        desde = -1
                    nuevos = [e for e in remoto.eventos if e["n"] > desde] if desde >= 0 else []
                    return self._json({"n": remoto.n_evento, "eventos": nuevos})
                if u.path.startswith("/g/"):
                    it = remoto.tokens.get(u.path[3:])
                    if not it or not Path(it["ruta"]).exists():
                        return self._send(404)
                    q = parse_qs(u.query)
                    if q.get("m"):
                        p = miniatura_archivo(it)
                        if not p:
                            return self._send(404)
                        return self._send(200, p.read_bytes(), "image/jpeg", {"Cache-Control": "max-age=86400"})
                    ruta = Path(it["ruta"])
                    tipo = "video/mp4" if it["video"] else "image/png" if ruta.suffix == ".png" else "image/jpeg"
                    return self._archivo(ruta, tipo, bool(q.get("d")))
                if u.path.startswith("/m/"):
                    gid = u.path[3:]
                    juegos, _ = remoto.datos()
                    g = next((x for x in juegos if x["id"] == gid), None)
                    p = miniatura(gid, g.get("portada")) if g else None
                    if not p:
                        return self._send(404)
                    return self._send(200, p.read_bytes(), "image/jpeg",
                                      {"Cache-Control": "max-age=86400"})
                self._send(404)

            def do_POST(self):
                u = urlparse(self.path)
                n = int(self.headers.get("Content-Length") or 0)
                if u.path == "/sync":
                    return self._sincronizar(n)
                if not remoto.control:
                    return self._send(404)
                body = self.rfile.read(min(n, 4096)).decode("utf-8", "ignore")
                if u.path == "/api/login":
                    ahora = time.time()
                    remoto.fallos = [t for t in remoto.fallos if ahora - t < 60]
                    if len(remoto.fallos) >= 5:
                        return self._json({"error": "bloqueado"}, 429)
                    try:
                        pin = json.loads(body).get("pin", "")
                    except ValueError:
                        pin = ""
                    if hmac.compare_digest(str(pin), remoto.pin):
                        tok = secrets.token_urlsafe(24)
                        remoto.sesiones.add(tok)
                        save_json(SESIONES_FILE, sorted(remoto.sesiones))
                        return self._send(200, b'{"ok":true}', extra={
                            "Set-Cookie": f"ex={tok}; Max-Age=2592000; HttpOnly; SameSite=Strict; Path=/"})
                    remoto.fallos.append(ahora)
                    return self._json({"error": "pin"}, 401)
                if not self._auth():
                    return self._json({"error": "pin"}, 401)
                if u.path.startswith("/api/jugar/"):
                    remoto.jugar.emit(u.path.rsplit("/", 1)[1])
                    return self._json({"ok": True})
                if u.path == "/api/captura":
                    remoto.captura.emit()
                    return self._json({"ok": True})
                if u.path == "/api/clip":
                    remoto.clip.emit()
                    return self._json({"ok": True})
                if u.path == "/api/cerrar":
                    remoto.cerrar.emit()
                    return self._json({"ok": True})
                if u.path == "/api/mostrar":
                    remoto.mostrar.emit()
                    return self._json({"ok": True})
                if u.path in ("/api/energia/suspender", "/api/energia/apagar", "/api/energia/reiniciar"):
                    remoto.energia.emit(u.path.rsplit("/", 1)[1])
                    return self._json({"ok": True})
                self._send(404)

            def _sincronizar(self, n):
                s = remoto.sincro
                if not s or n > 64 * 1024 * 1024:
                    return self._send(404)
                cuerpo = self.rfile.read(n)
                firma = hmac.new(s["codigo"].strip().encode(), cuerpo, hashlib.sha256).hexdigest()
                if not hmac.compare_digest(self.headers.get("X-Estante-Firma", ""), firma):
                    return self._send(403)
                try:
                    respuesta = s["fn"](json.loads(cuerpo.decode("utf-8")))
                except ValueError:
                    return self._send(400)
                if respuesta is None:
                    return self._send(503)         # ocupado (por ejemplo, con un juego abierto)
                datos = json.dumps(respuesta, ensure_ascii=False).encode("utf-8")
                firma = hmac.new(s["codigo"].strip().encode(), datos, hashlib.sha256).hexdigest()
                self._send(200, datos, extra={"X-Estante-Firma": firma})

        self.server = ThreadingHTTPServer(("0.0.0.0", int(puerto)), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self._iniciar_faro(int(puerto))

    def _iniciar_faro(self, puerto):
        """Responde a las aplicaciones que buscan Estante X en la red."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(("0.0.0.0", PUERTO_DESCUBRIR))
        except OSError:
            return                     # otro Estante X ya responde en este equipo
        sock.settimeout(1)
        self.faro = sock
        grupo = ""
        if self.sincro:
            grupo = hashlib.sha256(("estante-x-sync:" + self.sincro["codigo"].strip()).encode()).hexdigest()[:12]
        respuesta = json.dumps({"app": "estante-x", "nombre": socket.gethostname(), "puerto": puerto,
                                "control": self.control, "grupo": grupo, "equipo": self.equipo}).encode()

        def bucle():
            while self.faro is sock:
                try:
                    datos, origen = sock.recvfrom(64)
                except socket.timeout:
                    continue
                except OSError:
                    break
                if datos.strip() == PREGUNTA:
                    try:
                        sock.sendto(respuesta, origen)
                    except OSError:
                        pass
            sock.close()
        threading.Thread(target=bucle, daemon=True).start()

    def detener(self):
        self.faro = None
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None

    def olvidar_dispositivos(self):
        """Al cambiar el PIN, los moviles ya conectados deben volver a entrar."""
        self.sesiones.clear()
        save_json(SESIONES_FILE, [])

    def cambio(self):
        """Avisa a los moviles conectados que la lista de juegos cambio."""
        self.version += 1


def buscar(espera=1.5, puerto=PUERTO_DESCUBRIR):
    """Busca equipos con Estante X en la red de casa. Devuelve [{nombre, ip, puerto}]."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.settimeout(0.3)
    encontrados = {}
    try:
        for destino in ("255.255.255.255", "127.0.0.1"):
            try:
                sock.sendto(PREGUNTA, (destino, puerto))
            except OSError:
                pass
        fin = time.time() + espera
        while time.time() < fin:
            try:
                datos, (ip, _) = sock.recvfrom(512)
                d = json.loads(datos)
            except (socket.timeout, ValueError):
                continue
            except OSError:
                break
            if d.get("app") == "estante-x":
                if ip == "127.0.0.1":
                    ip = ip_local()
                encontrados[(ip, d["puerto"])] = {"nombre": d.get("nombre", ip), "ip": ip,
                                                  "puerto": int(d["puerto"]),
                                                  "control": d.get("control", True) is not False,
                                                  "grupo": d.get("grupo", ""), "equipo": d.get("equipo", "")}
    finally:
        sock.close()
    return list(encontrados.values())
