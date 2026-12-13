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

from estante_x import (clips, externos, importadores, nuevos, partidas, perfiles, progreso, qr,  # noqa: E402
                       remoto, rutas, streaming)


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


class PruebaGrabadorSegmentos(unittest.TestCase):
    """Grabador de Windows (ffmpeg por tramos); se prueba con una imagen sintética."""

    @unittest.skipUnless(__import__("shutil").which("ffmpeg"), "sin ffmpeg")
    def test_guardar(self):
        g = clips.GrabadorSegmentos(entrada=["-f", "lavfi", "-i", "testsrc=size=320x180:rate=30"])
        g.TRAMO = 1
        self.assertTrue(g.iniciar("prueba", 3))
        try:
            time.sleep(4)
            ruta = g.guardar()
        finally:
            g.detener()
        self.assertTrue(ruta and Path(ruta).exists() and Path(ruta).stat().st_size > 0)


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
            # la aplicación de control remoto encuentra el equipo sola
            puertos = [e["puerto"] for e in remoto.buscar(1.0)]
            self.assertIn(18799, puertos)
            # textos del móvil: catálogo del idioma activo y la función T()
            cod, cuerpo = pedir("/catalogo.js")
            self.assertEqual(cod, 200)
            self.assertIn(b"window.IDIOMA", cuerpo)
            self.assertIn(b"function T(", pedir("/idioma.js")[1])
            self.assertEqual(pedir("/api/jugar/a1", b"")[0], 200)
            APP.processEvents()
            self.assertEqual(lanzados, ["a1"])
        finally:
            r.detener()


if __name__ == "__main__":
    unittest.main()


class PruebaPerfiles(unittest.TestCase):
    def test_migracion_y_pin(self):
        rutas.save_json(rutas.GAMES_FILE, [{"id": "a", "nombre": "A", "comando": "a", "favorito": True,
                                            "tiempo": 120, "notas": "hola"}])
        perfiles.PERFILES_FILE.unlink(missing_ok=True)
        data = perfiles.cargar()
        self.assertIsNone(data["ultimo"])
        pid = data["lista"][0]["id"]
        cat = rutas.load_json(rutas.GAMES_FILE, [])
        self.assertNotIn("favorito", cat[0])
        personal = rutas.load_json(perfiles.carpeta(pid) / "personal.json", {})
        self.assertEqual(personal["a"]["tiempo"], 120)
        self.assertEqual(perfiles.unir(cat, personal)[0]["notas"], "hola")
        otro = perfiles.crear(data, "Ana", "", "4321")
        self.assertTrue(perfiles.verificar(otro, "4321"))
        self.assertFalse(perfiles.verificar(otro, "1111"))
        self.assertNotIn("sal", perfiles.publico(otro))
        self.assertTrue(perfiles.verificar(data["lista"][0], ""))

    def test_separar(self):
        cat, per = perfiles.separar([{"id": "x", "nombre": "X", "estado": "jugando", "ultima": "hoy"}])
        self.assertEqual(cat, [{"id": "x", "nombre": "X"}])
        self.assertEqual(per, {"x": {"estado": "jugando", "ultima": "hoy"}})


class PruebaExternos(unittest.TestCase):
    def test_horas(self):
        self.assertEqual(externos.horas_estimadas("25-60"), (25, 60))
        self.assertEqual(externos.horas_estimadas("12,5 h"), (12.5, None))
        self.assertEqual(externos.horas_estimadas(""), (None, None))

    def test_normalizar(self):
        self.assertEqual(externos.normalizar("Pokémon: Edición ~Hack~ Roja"), externos.normalizar("pokemon edicion roja"))

    def test_steamid(self):
        cfg = Path(HOME) / ".local/share/Steam/config"
        cfg.mkdir(parents=True, exist_ok=True)
        (Path(HOME) / ".local/share/Steam/steamapps").mkdir(parents=True, exist_ok=True)
        (cfg / "loginusers.vdf").write_text('''"users"
{
	"76561190000000001"
	{
		"AccountName"		"otro"
		"MostRecent"		"0"
	}
	"76561190000000002"
	{
		"AccountName"		"yo"
		"MostRecent"		"1"
	}
}
''')
        self.assertEqual(externos.steamid_local(), "76561190000000002")


class PruebaNuevos(unittest.TestCase):
    def test_detectar(self):
        d = Path(HOME) / "roms-nuevos"
        d.mkdir(exist_ok=True)
        (d / "Uno.sfc").write_text("x")
        (d / "Dos.sfc").write_text("x")
        cfg = {"carpetas_roms": [{"carpeta": str(d), "sistema": "SNES", "plantilla": "retroarch {rom}"}], "ignorados": []}
        hallados = nuevos.detectar([], cfg)
        roms = [g for g in hallados if g["origen"] == "SNES"]
        self.assertEqual(len(roms), 2)
        cfg["ignorados"] = [roms[0]["comando"]]
        ya = [{"comando": roms[1]["comando"]}]
        self.assertFalse([g for g in nuevos.detectar(ya, cfg) if g["origen"] == "SNES"])


class PruebaIdiomas(unittest.TestCase):
    def test_tabla_completa(self):
        """Todos los textos del código están traducidos a todos los idiomas, con las mismas llaves."""
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "herramientas"))
        import textos
        problemas = textos.revisar(textos.leer(), textos.textos_del_codigo())
        self.assertEqual(problemas, [], "\n".join(problemas[:20]))

    def test_tr(self):
        from estante_x import idiomas
        idiomas.poner("en")
        self.assertEqual(idiomas.tr("Jugar"), "Play")
        self.assertEqual(idiomas.tr("Nivel {n}", n=3), "Level 3")
        self.assertEqual(idiomas.tr("Texto que no existe"), "Texto que no existe")
        self.assertEqual(idiomas.tr("Vuelve a {nombre}", nombre="Un {raro}"), "Return to Un {raro}")
        self.assertTrue(idiomas.catalogo("ar")["rtl"])
        idiomas.poner("es")
        self.assertEqual(idiomas.tr("Nivel {n}", n=3), "Nivel 3")
