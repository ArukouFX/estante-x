"""Pruebas sin pantalla de la lógica de Estante X. Ejecutar: python -m unittest discover tests"""

import json
import os
import sys
import tempfile
import time
import unittest
import urllib.request
from datetime import datetime, timedelta
from http.cookiejar import CookieJar
from pathlib import Path

# los datos de prueba van a una carpeta personal temporal
HOME = tempfile.mkdtemp(prefix="estante-x-test-")
os.environ["HOME"] = HOME
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PyQt6.QtGui import QGuiApplication, QImage  # noqa: E402

APP = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])

from estante_x import clips, importadores, partidas, progreso, qr, remoto, streaming  # noqa: E402


class PruebaQR(unittest.TestCase):
    def test_tamanos(self):
        for texto, version in (("A", 1), ("http://192.168.1.20:8765", 2), ("x" * 120, 7)):
            m = qr.matriz(texto)
            self.assertEqual(len(m), version * 4 + 17)
            # los tres buscadores: esquinas oscuras
            for y, x in ((0, 0), (0, len(m) - 1), (len(m) - 1, 0)):
                self.assertTrue(m[y][x])

    def test_svg(self):
        self.assertIn("<svg", qr.svg("hola"))

    def test_decodifica(self):
        try:
            import cv2
            import numpy as np
        except ImportError:
            self.skipTest("OpenCV no disponible")
        for t in ("http://10.0.0.5:8765", "https://github.com/ArukouFX/estante-x"):
            m = qr.matriz(t)
            n = len(m)
            img = np.full(((n + 8) * 8, (n + 8) * 8), 255, np.uint8)
            for y in range(n):
                for x in range(n):
                    if m[y][x]:
                        img[(y + 4) * 8:(y + 5) * 8, (x + 4) * 8:(x + 5) * 8] = 0
            self.assertEqual(cv2.QRCodeDetector().detectAndDecode(img)[0], t)


class PruebaProgreso(unittest.TestCase):
    def test_logros_y_retos(self):
        pr = progreso.Progreso({})
        juegos = [{"id": "a", "nombre": "A", "estado": "pendiente"},
                  {"id": "b", "nombre": "B", "estado": "jugando", "tiempo": 4000}]
        ahora = datetime.now()
        pr.registrar("b", ahora - timedelta(days=20), 2000)
        pr.registrar("b", ahora, 2000)
        nuevos = {n["id"] for n in pr.evaluar(juegos, {})}
        self.assertIn("j:b:primera", nuevos)
        self.assertIn("j:b:hora1", nuevos)
        self.assertIn("j:b:regreso", nuevos)
        v = pr.vista_retos(juegos, 0)
        self.assertEqual(v["total"], 3)
        self.assertGreater(pr.xp(), 0)

    def test_niveles(self):
        self.assertEqual(progreso.nivel(0)["nivel"], 1)
        self.assertEqual(progreso.nivel(100)["nivel"], 2)
        self.assertEqual(progreso.nivel(250)["nivel"], 3)


class PruebaPartidas(unittest.TestCase):
    def test_rendimiento(self):
        partidas.herramientas = lambda: {"gamemode": True, "mangohud": True, "gamescope": False}
        g = {"comando": "wine juego.exe", "rendimiento": {"gamemode": True, "mangohud": True,
                                                          "entorno": "A = 1", "argumentos": "-x"}}
        args, env = partidas.construir(g)
        self.assertEqual(args, ["gamemoderun", "mangohud", "wine", "juego.exe", "-x"])
        self.assertEqual(env["A"], "1")
        self.assertEqual(partidas.opciones_steam(g["rendimiento"]),
                         "A=1 gamemoderun mangohud %command% -x")

    def test_steam_con_argumentos(self):
        args, _ = partidas.construir({"comando": "steam steam://rungameid/620",
                                      "rendimiento": {"argumentos": "-novid"}})
        self.assertEqual(args, ["steam", "-applaunch", "620", "-novid"])


class PruebaImportadores(unittest.TestCase):
    def test_roms(self):
        d = Path(HOME) / "roms"
        d.mkdir(exist_ok=True)
        (d / "Juego (USA) [!].sfc").write_text("x")
        (d / "notas.txt").write_text("x")
        r = importadores.import_roms(str(d), "SNES", "retroarch {rom}")
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]["nombre"], "Juego")
        self.assertEqual(r[0]["categorias"], ["SNES"])


class PruebaClips(unittest.TestCase):
    def test_limpieza(self):
        d = clips.CLIPS_DIR / "g1"
        d.mkdir(parents=True, exist_ok=True)
        viejo, fav, nuevo = d / "viejo.mp4", d / "fav.mp4", d / "nuevo.mp4"
        for p in (viejo, fav, nuevo):
            p.write_bytes(b"0" * 1000)
        hace40 = time.time() - 40 * 86400
        for p in (viejo, fav):
            os.utime(p, (hace40, hace40))
        clips.marcar(fav, fav=True)
        borrados, _ = clips.limpiar(dias=30, limite_gb=0)
        self.assertEqual(borrados, 1)
        self.assertFalse(viejo.exists())
        self.assertTrue(fav.exists() and nuevo.exists())


class PruebaStreaming(unittest.TestCase):
    def test_sincronizar(self):
        base = Path(HOME) / ".config" / "sunshine"
        base.mkdir(parents=True, exist_ok=True)
        (base / "apps.json").write_text(json.dumps({"env": {}, "apps": [{"name": "Mi app", "cmd": "x"}]}))
        portada = Path(HOME) / "p.png"
        img = QImage(60, 90, QImage.Format.Format_RGB32)
        img.fill(0x336699)
        img.save(str(portada))
        icono = Path(__file__).resolve().parent.parent / "estante_x" / "web" / "icono.svg"
        streaming.sincronizar([{"id": "g1", "nombre": "Juego", "portada": str(portada)}], icono)
        streaming.sincronizar([{"id": "g1", "nombre": "Juego", "portada": str(portada)}], icono)
        apps = json.loads((base / "apps.json").read_text())["apps"]
        self.assertEqual([a["name"] for a in apps], ["Mi app", "Estante X", "Juego"])
        self.assertIn("--jugar g1", apps[2]["detached"][0])


class PruebaRemoto(unittest.TestCase):
    def test_api(self):
        juegos = [{"id": "a1", "nombre": "Celeste", "origen": "Steam"}]
        r = remoto.Remoto(None, lambda: (juegos, None))
        lanzados = []
        r.jugar.connect(lanzados.append)
        r.iniciar(18799, "123456")
        try:
            op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))

            def pedir(ruta, datos=None):
                req = urllib.request.Request("http://127.0.0.1:18799" + ruta, data=datos,
                                             method="POST" if datos is not None else "GET")
                try:
                    with op.open(req) as x:
                        return x.status, x.read()
                except urllib.error.HTTPError as e:
                    return e.code, b""
            self.assertEqual(pedir("/api/estado")[0], 401)
            self.assertEqual(pedir("/api/login", b'{"pin":"000000"}')[0], 401)
            self.assertEqual(pedir("/api/login", b'{"pin":"123456"}')[0], 200)
            self.assertEqual(json.loads(pedir("/api/estado")[1])["juegos"][0]["nombre"], "Celeste")
            self.assertEqual(pedir("/manifest.webmanifest")[0], 200)
            self.assertEqual(pedir("/api/jugar/a1", b"")[0], 200)
            APP.processEvents()
            self.assertEqual(lanzados, ["a1"])
        finally:
            r.detener()


if __name__ == "__main__":
    unittest.main()
