"""Pruebas de la 1.0: ajustes dentro de la aplicación, temas y editor de temas, puntero del mando,
búsqueda tolerante de la biblioteca y ejecución en el sistema anfitrión dentro de Flatpak."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

if "estante_x.rutas" not in sys.modules:
    os.environ["HOME"] = tempfile.mkdtemp(prefix="estante-x-test-")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PyQt6.QtGui import QColor, QGuiApplication, QImage  # noqa: E402

APP = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])

from estante_x import ajustes, plataforma, rutas, temas  # noqa: E402

WEB = Path(__file__).resolve().parent.parent / "estante_x" / "web"


class PruebaAjustes(unittest.TestCase):
    def setUp(self):
        self.secs = ajustes.esquema(dict(rutas.DEFAULT_CONFIG), False)

    def test_esquema_completo(self):
        ids = [s["id"] for s in self.secs]
        for s in ("apariencia", "accesibilidad", "sonido", "mando", "sistema"):
            self.assertIn(s, ids)
        claves = {it.get("clave") for s in self.secs for it in s["items"]}
        for c in ("tema", "vista", "tamano_texto", "contraste", "menos_movimiento", "puntero_velocidad", "vibracion"):
            self.assertIn(c, claves)
        # cada opción tiene un valor actual que es una de sus opciones
        for s in self.secs:
            for it in s["items"]:
                if it["t"] == "opcion":
                    self.assertIn(it["valor"], [o[0] for o in it["opciones"]], it["clave"])

    def test_sin_conectividad(self):
        claves = {it.get("clave") for s in self.secs for it in s["items"]}
        self.assertFalse(rutas.CONECTIVIDAD)
        self.assertNotIn("remoto", claves)
        self.assertNotIn("sunshine_auto", claves)

    def test_validar(self):
        vista = ajustes.buscar_item(self.secs, "vista")
        self.assertEqual(ajustes.validar(vista, "lista"), (True, "lista"))
        self.assertFalse(ajustes.validar(vista, "otra")[0])
        vel = ajustes.buscar_item(self.secs, "puntero_velocidad")
        self.assertEqual(ajustes.validar(vel, "7"), (True, 7))
        self.assertFalse(ajustes.validar(vel, 99)[0])
        self.assertFalse(ajustes.validar(vel, "rapido")[0])
        self.assertEqual(ajustes.validar({"t": "texto"}, "  hola "), (True, "hola"))
        self.assertEqual(ajustes.validar({"t": "bool"}, 1), (True, True))
        ok, v = ajustes.validar({"t": "varios", "opciones": [["a", "A"], ["b", "B"]]}, ["a", "zz"])
        self.assertFalse(ok)
        self.assertEqual(v, ["a"])

    def test_editor_de_juego(self):
        g = {"id": "x", "nombre": "Prueba", "comando": "true", "categorias": ["Acción"]}
        secs = ajustes.esquema_juego(g)
        self.assertEqual(ajustes.buscar_item(secs, "nombre")["valor"], "Prueba")
        ajustes.aplicar_juego(g, "categorias_txt", "Acción, Plataformas ,")
        self.assertEqual(g["categorias"], ["Acción", "Plataformas"])
        ajustes.aplicar_juego(g, "r_mangohud", True)
        self.assertTrue(g["rendimiento"]["mangohud"])


class PruebaTemas(unittest.TestCase):
    def tearDown(self):
        shutil.rmtree(temas.DIR, ignore_errors=True)

    def test_incluidos(self):
        for k, _ in temas.MATERIALES:
            self.assertEqual(temas.definicion(k), {"material": k, "propio": False})
        self.assertEqual(temas.definicion("no-existe")["material"], "madera")

    def test_tema_propio(self):
        t = temas.nuevo("arcade")
        self.assertEqual(t["material"], "arcade")
        self.assertTrue((temas.DIR / f"{t['id']}.json").exists())
        self.assertTrue(temas.cambiar(t, "acento", "#4CC2FF"))
        self.assertFalse(temas.cambiar(t, "acento", "azul"))
        self.assertFalse(temas.cambiar(t, "material", "otro"))
        self.assertFalse(temas.cambiar(t, "nombre", "   "))
        d = temas.definicion(t["id"])
        self.assertTrue(d["propio"])
        self.assertEqual(d["acento"], "#4cc2ff")
        copia = temas.nuevo(t["id"])           # a partir de un tema propio se copian sus colores
        self.assertEqual(copia["acento"], "#4cc2ff")
        self.assertNotEqual(copia["id"], t["id"])
        temas.borrar(t["id"])
        self.assertIsNone(temas.buscar(t["id"]))

    def test_color_de_portada(self):
        img = QImage(40, 60, QImage.Format.Format_RGB32)
        img.fill(QColor("#1060d0"))
        ruta = Path(tempfile.mkdtemp()) / "p.png"
        img.save(str(ruta))
        c = QColor(temas.color_portada(ruta))
        self.assertAlmostEqual(c.hsvHueF(), QColor("#1060d0").hsvHueF(), delta=.05)
        self.assertGreaterEqual(c.valueF(), .84)
        gris = Path(tempfile.mkdtemp()) / "g.png"
        img.fill(QColor("#808080"))
        img.save(str(gris))
        self.assertIsNone(temas.color_portada(gris))


class PruebaPuntero(unittest.TestCase):
    def test_curva(self):
        from estante_x.puntero import Puntero
        p = Puntero.__new__(Puntero)            # solo la cuenta, sin ventana ni mando
        p.zona = .15
        self.assertEqual(p._curva(.05, .05), (0, 0))       # dentro de la zona muerta
        lento, rapido = p._curva(.5, 0)[0], p._curva(1.0, 0)[0]
        self.assertGreater(rapido, lento)
        self.assertAlmostEqual(p._curva(-1.0, 0)[0], -rapido)
        self.assertAlmostEqual(rapido, 1.0)


class PruebaFlatpak(unittest.TestCase):
    def test_fuera_de_flatpak_no_cambia(self):
        with mock.patch.object(plataforma, "FLATPAK", False):
            self.assertEqual(plataforma.anfitrion(["steam", "-x"]), ["steam", "-x"])

    def test_dentro_de_flatpak(self):
        with mock.patch.object(plataforma, "FLATPAK", True):
            env = dict(os.environ, MANGOHUD="1")
            cmd = plataforma.anfitrion(["juego"], cwd="/juegos", env=env)
            self.assertEqual(cmd[:2], ["flatpak-spawn", "--host"])
            self.assertIn("--directory=/juegos", cmd)
            self.assertIn("--env=MANGOHUD=1", cmd)
            self.assertEqual(cmd[-1], "juego")
            # solo se pasan las variables que cambian
            self.assertFalse(any(a.startswith("--env=PATH=") for a in cmd))

    def test_procesos_del_anfitrion(self):
        salida = "    1     1 /sbin/init splash\n 4242  4242 /home/u/.steam/steam/ubuntu12_32/reaper SteamLaunch AppId=620 --\n"
        r = subprocess.CompletedProcess([], 0, stdout=salida, stderr="")
        with mock.patch.object(plataforma.subprocess, "run", return_value=r):
            procs = plataforma._procesos_anfitrion()
        self.assertEqual(procs[1][0], 4242)
        self.assertIn("AppId=620", procs[1][1])
        self.assertEqual(procs[1][3], "reaper")


@unittest.skipUnless(shutil.which("node"), "sin node")
class PruebaBusqueda(unittest.TestCase):
    """La búsqueda de la biblioteca (coleccion.js) se prueba con node, sin navegador."""

    def buscar(self, nombres, q):
        js = (WEB / "coleccion.js").read_text(encoding="utf-8")
        inicio, fin = js.index("const normalizar"), js.index("const filtros")
        prog = js[inicio:fin] + f"console.log(JSON.stringify({json.dumps(nombres)}.filter(n => coincideTexto(n, {json.dumps(q)}))));"
        r = subprocess.run(["node", "-e", prog], capture_output=True, text=True, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_busqueda(self):
        nombres = ["Grand Theft Auto V", "Hollow Knight", "Pokémon Rojo", "Hades", "Half-Life 2"]
        self.assertEqual(self.buscar(nombres, "pokemon"), ["Pokémon Rojo"])      # sin tildes
        self.assertEqual(self.buscar(nombres, "gtav"), ["Grand Theft Auto V"])  # iniciales
        self.assertEqual(self.buscar(nombres, "knight hollow"), ["Hollow Knight"])
        self.assertEqual(self.buscar(nombres, "half life"), ["Half-Life 2"])
        self.assertEqual(self.buscar(nombres, ""), nombres)
        self.assertEqual(self.buscar(nombres, "zzz"), [])


if __name__ == "__main__":
    unittest.main()
