"""Pruebas de la 0.9: partidas guardadas, sincronización, límites, resumen del año, lista de deseos,
Discord, compatibilidad con Linux y el servidor del control remoto (galería, avisos y sincronización)."""

import json
import os
import socket
import struct
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
import zipfile
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

if "estante_x.rutas" not in sys.modules:
    os.environ["HOME"] = tempfile.mkdtemp(prefix="estante-x-test-")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PyQt6.QtGui import QGuiApplication  # noqa: E402

APP = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])

from estante_x import (compat, deseos, discord, guardados, limites, perfiles, plataforma,  # noqa: E402
                       remoto, resumen, sincro)
from estante_x.progreso import Progreso  # noqa: E402
from estante_x.rutas import load_json, save_json  # noqa: E402


# ---------------------------------------------------------------- partidas guardadas

class PruebaGuardados(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.indice = guardados.reducir({
            "Juego Nativo": {"files": {"<home>/.local/share/juegonativo/<storeUserId>/*.sav": {
                "tags": ["save"], "when": [{"os": "linux"}]}, "<home>/.config/juegonativo/opciones.ini": {"tags": ["config"]}}},
            "Juego Windows": {"steam": {"id": 777}, "files": {
                "<winAppData>/Estudio/JuegoW": {"tags": ["save"], "when": [{"os": "windows"}]}}},
            "Sin Guardados": {"files": {"<base>/x.cfg": {"tags": ["config"]}}},
        })

    def test_indice(self):
        self.assertEqual(set(self.indice["juegos"]), {"Juego Nativo", "Juego Windows"})
        self.assertEqual(self.indice["steam"]["777"], "Juego Windows")
        self.assertEqual(self.indice["nombres"]["juegonativo"], "Juego Nativo")

    @unittest.skipIf(plataforma.WINDOWS, "rutas de Linux")
    def test_linux_y_proton(self):
        casa = self.tmp / "casa"
        (casa / ".local/share/juegonativo/123").mkdir(parents=True)
        (casa / ".local/share/juegonativo/123/a.sav").write_text("uno")
        lib = self.tmp / "lib"
        pfx = lib / "steamapps/compatdata/777/pfx"
        datos = pfx / "drive_c/users/steamuser/AppData/Roaming/Estudio/JuegoW"
        datos.mkdir(parents=True)
        (datos / "slot1.dat").write_text("w")
        (lib / "steamapps/appmanifest_777.acf").write_text('"AppState" { "appid" "777" "installdir" "JuegoW" }')
        with mock.patch.object(guardados, "HOME", casa), mock.patch.object(guardados, "_bibliotecas_steam", lambda: [lib]), \
                mock.patch.dict(os.environ, {"XDG_DATA_HOME": str(casa / ".local/share")}):
            pats, nombre = guardados.rutas_del_juego({"id": "n", "nombre": "Juego nativo!", "comando": "juego"}, self.indice)
            self.assertEqual(nombre, "Juego Nativo")
            self.assertEqual([f.name for f in guardados.archivos(pats)], ["a.sav"])
            g = {"id": "w", "nombre": "Otro nombre", "comando": "steam steam://rungameid/777"}
            pats, nombre = guardados.rutas_del_juego(g, self.indice)
            self.assertEqual(nombre, "Juego Windows")
            self.assertEqual([f.name for f in guardados.archivos(pats)], ["slot1.dat"])

    def test_copias_y_restaurar(self):
        carpeta = self.tmp / "partidas"
        carpeta.mkdir()
        f = carpeta / "partida.sav"
        f.write_text("nivel 1")
        g = {"id": "gcopias", "nombre": "Manual", "comando": "x", "guardados": str(carpeta)}
        primera = guardados.respaldar(g, "antes de jugar", indice={})
        self.assertTrue(Path(primera).exists())
        self.assertEqual(guardados.respaldar(g, "después de jugar", indice={}), "igual")
        f.write_text("nivel 2")
        os.utime(f, (time.time() + 5, time.time() + 5))
        time.sleep(1.1)                    # los nombres de las copias llevan segundos
        segunda = guardados.respaldar(g, "después de jugar", indice={})
        self.assertNotEqual(primera, segunda)
        self.assertEqual(len(guardados.copias("gcopias")), 2)
        n = guardados.restaurar(primera, g)
        self.assertEqual(n, 1)
        self.assertEqual(f.read_text(), "nivel 1")
        with self.assertRaises(ValueError):
            guardados.restaurar(self.tmp / "ajeno.zip", g)
        with zipfile.ZipFile(primera) as z:
            self.assertIn("estante-x.json", z.namelist())

    def test_limite_y_poda(self):
        carpeta = self.tmp / "grande"
        carpeta.mkdir()
        (carpeta / "x.bin").write_bytes(b"0" * (2 * 1024 * 1024))
        g = {"id": "ggrande", "nombre": "G", "comando": "x", "guardados": str(carpeta)}
        self.assertEqual(guardados.respaldar(g, "", limite_mb=1, indice={}), "grande")
        self.assertEqual(guardados.respaldar({"id": "nada", "nombre": "N", "comando": "x"}, "", indice={}), "nada")
        d = guardados.carpeta("gpoda")
        d.mkdir(parents=True, exist_ok=True)
        for k in range(5):
            (d / f"2026010{k}-000000.zip").write_bytes(b"")
        guardados.podar("gpoda", 2)
        self.assertEqual(len(list(d.glob("*.zip"))), 2)


# ---------------------------------------------------------------- sincronización

@contextmanager
def equipo(base):
    """Simula otro equipo: cambia la carpeta de los perfiles."""
    with mock.patch.object(perfiles, "PERFILES_FILE", base / "perfiles.json"), \
            mock.patch.object(perfiles, "PERFILES_DIR", base / "perfiles"):
        yield


class PruebaSincro(unittest.TestCase):
    def preparar(self, base, nombre, pid, juegos, personal, sesiones):
        with equipo(base):
            perfiles.carpeta(pid).mkdir(parents=True, exist_ok=True)
            perfiles.guardar({"ultimo": pid, "lista": [{"id": pid, "nombre": nombre, "color": "#fff", "pin": "", "sal": ""}]})
            save_json(perfiles.carpeta(pid) / "personal.json", personal)
            save_json(perfiles.carpeta(pid) / "progreso.json", {"sesiones": sesiones, "logros": {}, "xp_retos": 10})
            save_json(perfiles.carpeta(pid) / "config.json", {"tema": "madera", "escala": 100})
        return juegos

    def test_dos_equipos(self):
        a, b = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
        cat_a = self.preparar(a, "Luis", "bbbb", [{"id": "a1", "nombre": "Celeste", "comando": "steam steam://rungameid/504230"},
                                                   {"id": "a2", "nombre": "Hades", "comando": "x"}],
                              {"a1": {"favorito": True, "tiempo": 3600}},
                              [{"j": "a1", "i": "2026-12-01T10:00:00", "d": 3600}])
        cat_b = self.preparar(b, "luis", "aaaa", [{"id": "b9", "nombre": "Celeste", "comando": "steam steam://rungameid/504230"}],
                              {"b9": {"estado": "completado", "tiempo": 600, "_m": {"estado": "2026-12-05T10:00:00"}}},
                              [{"j": "b9", "i": "2026-12-02T20:00:00", "d": 600}])
        with equipo(a):
            carga_a = sincro.exportar("PC", cat_a)
        with equipo(b):
            carga_b = sincro.exportar("LAPTOP", cat_b)
            res_b = sincro.fusionar(carga_a, "LAPTOP", cat_b)
        with equipo(a):
            res_a = sincro.fusionar(carga_b, "PC", cat_a)
        # mismo nombre: los dos se quedan con el id menor
        self.assertEqual(res_a["renombrados"], {"bbbb": "aaaa"})
        self.assertEqual(res_b["renombrados"], {})
        for base, gid, eq in ((a, "a1", "PC"), (b, "b9", "LAPTOP")):
            with equipo(base):
                d = perfiles.carpeta("aaaa")
                personal = load_json(d / "personal.json", {})
                prog = load_json(d / "progreso.json", {})
                self.assertTrue(personal[gid].get("favorito"), base)
                self.assertEqual(personal[gid]["estado"], "completado")
                self.assertEqual(personal[gid]["tiempo"], 4200)
                self.assertEqual(len(prog["sesiones"]), 2)
                self.assertEqual(Progreso(prog).xp(), 20)
        # una segunda vuelta no duplica nada
        with equipo(a):
            carga_a = sincro.exportar("PC", cat_a)
        with equipo(b):
            sincro.fusionar(carga_a, "LAPTOP", cat_b)
            self.assertEqual(len(load_json(perfiles.carpeta("aaaa") / "progreso.json", {})["sesiones"]), 2)
            self.assertEqual(load_json(perfiles.carpeta("aaaa") / "personal.json", {})["b9"]["tiempo"], 4200)
        # Hades no está en la laptop: sus datos esperan en sync.json
        with equipo(a):
            perfiles_a = perfiles.cargar()
            self.assertEqual(perfiles_a["lista"][0]["id"], "aaaa")

    def test_marcas_y_borrado(self):
        viejo = {"g": {"favorito": True}}
        nuevo = {}
        sincro.marcar_juegos(nuevo, viejo, "2026-12-10T00:00:00")
        self.assertEqual(nuevo["g"]["_m"]["favorito"], "2026-12-10T00:00:00")
        self.assertTrue(sincro.config_cambiada({"tema": "neon", "escala": 90}, {"tema": "madera", "escala": 90}))
        self.assertFalse(sincro.config_cambiada({"tema": "neon", "escala": 120}, {"tema": "neon", "escala": 90}))
        base = Path(tempfile.mkdtemp())
        with equipo(base):
            data = {"ultimo": "p1", "lista": [{"id": "p1", "nombre": "A", "color": "", "pin": "", "sal": "", "m": "2026-01-01T00:00:00"},
                                             {"id": "p2", "nombre": "B", "color": "", "pin": "", "sal": "", "m": "2026-01-01T00:00:00"}]}
            perfiles.guardar(data)
            res = sincro.fusionar({"perfiles": [], "borrados": {"p2": "2026-06-01T00:00:00"}}, "X", [])
            self.assertEqual(res["borrados"], ["p2"])
            self.assertEqual([p["id"] for p in perfiles.cargar()["lista"]], ["p1"])

    def test_firma(self):
        self.assertEqual(sincro.grupo("ABCD-EFGH-JKLM"), sincro.grupo(" ABCD-EFGH-JKLM "))
        self.assertNotEqual(sincro.firmar("a" * 8, b"x"), sincro.firmar("b" * 8, b"x"))
        self.assertRegex(sincro.nuevo_codigo(), r"^[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}$")


# ---------------------------------------------------------------- límites de tiempo

class PruebaLimites(unittest.TestCase):
    def test_estado(self):
        ahora = datetime(2026, 12, 9, 20, 0)          # miércoles
        prog = Progreso({"sesiones": [
            {"j": "x", "i": "2026-12-09T18:00:00", "d": 3600},
            {"j": "x", "i": "2026-12-08T23:30:00", "d": 3600},       # 30 minutos cuentan hoy
            {"j": "x", "i": "2026-12-07T10:00:00", "d": 9999}]})
        self.assertEqual(limites.jugado_hoy(prog, ahora), 5400)
        p = {"limites": {"activo": True, "semana": 120, "finde": 240, "accion": "cerrar"}}
        st = limites.estado(p, prog, ahora=ahora)
        self.assertEqual((st["bloqueo"], st["restante"], st["cupo"]), (None, 1800, 120))
        self.assertEqual(limites.estado(p, prog, en_curso=1800, ahora=ahora)["bloqueo"], "tiempo")
        self.assertEqual(limites.estado(p, prog, ahora=datetime(2026, 12, 12, 20, 0))["cupo"], 240)
        p["limites"].update(desde="09:00", hasta="20:30")
        self.assertEqual(limites.estado(p, prog, ahora=ahora)["restante"], 1800)
        self.assertEqual(limites.estado(p, prog, ahora=datetime(2026, 12, 9, 21, 0))["bloqueo"], "horario")
        self.assertIsNone(limites.estado({}, prog, ahora=ahora))

    def test_control_y_extra(self):
        base = Path(tempfile.mkdtemp())
        with equipo(base):
            data = {"ultimo": None, "lista": [{"id": "p", "nombre": "N", "color": "", "pin": "", "sal": ""}]}
            limites.poner_control(data, "4321")
            self.assertTrue(limites.verificar_control(data, "4321"))
            self.assertFalse(limites.verificar_control(data, "1111"))
            p = data["lista"][0]
            ahora = datetime(2026, 12, 9, 12, 0)
            limites.dar_extra(data, p, 1800, ahora)
            limites.dar_extra(data, p, 600, ahora)
            self.assertEqual(limites.extra_hoy(p, ahora), 2400)
            self.assertEqual(limites.extra_hoy(p, ahora + timedelta(days=1)), 0)


# ---------------------------------------------------------------- resumen del año

class PruebaResumen(unittest.TestCase):
    def test_resumen(self):
        prog = Progreso({"sesiones": [
            {"j": "a", "i": "2025-03-01T10:00:00", "d": 3600},
            {"j": "a", "i": "2026-01-10T22:00:00", "d": 7200},
            {"j": "b", "i": "2026-01-11T22:30:00", "d": 1800},
            {"j": "b", "i": "2026-06-01T09:00:00", "d": 600}],
            "logros": {"explorador": "2026-02-01T00:00:00", "j:a:hora1": "2026-01-10T23:00:00", "racha7": "2025-01-01T00:00:00"},
            "eventos": [{"t": "completado", "j": "b", "f": "2026-06-01T10:00:00"}]})
        games = [{"id": "a", "nombre": "Alfa"}, {"id": "b", "nombre": "Beta"}]
        d = resumen.resumen(prog, games, 2026, [datetime(2026, 5, 1), datetime(2025, 5, 1)])
        self.assertEqual((d["segundos"], d["sesiones"], d["juegos"], d["dias"]), (9600, 3, 2, 3))
        self.assertEqual(d["top"][0]["nombre"], "Alfa")
        self.assertEqual(d["racha"], 2)
        self.assertEqual(d["estrenados"], 1)           # Beta se jugó por primera vez en 2026
        self.assertEqual((d["logros"], d["xp"]), (2, 45))
        self.assertEqual(d["completados"], ["Beta"])
        self.assertEqual(d["capturas"], 1)
        self.assertEqual(d["anterior"]["cambio_horas"], 167)
        self.assertEqual(d["franja"][0], 22)
        self.assertEqual(d["larga"]["nombre"], "Alfa")
        self.assertEqual(d["dia_top"]["fecha"], "2026-01-10")
        self.assertEqual(resumen.anios(prog), [2026, 2025])
        self.assertEqual(sum(d["meses"]), 9600)


# ---------------------------------------------------------------- lista de deseos y ProtonDB

class PruebaDeseos(unittest.TestCase):
    def test_bajada(self):
        it = deseos.nuevo({"nombre": "Hollow Knight", "steam": "367520"})
        it["precio"] = 15.0
        respuesta = {"367520": {"success": True, "data": {"price_overview": {
            "final": 750, "initial": 1500, "discount_percent": 50, "currency": "USD", "final_formatted": "US$ 7,50"}}}}
        with mock.patch.object(deseos, "_get", return_value=respuesta):
            bajadas = deseos.actualizar([it], "uy")
        self.assertEqual(len(bajadas), 1)
        self.assertEqual((it["precio"], it["descuento"], it["minimo"], it["precio_txt"]), (7.5, 50, 7.5, "US$ 7,50"))
        with mock.patch.object(deseos, "_get", return_value=respuesta):
            self.assertEqual(deseos.actualizar([it], "uy"), [])

    def test_cheapshark(self):
        it = {"id": "1", "nombre": "X", "cheapshark": "99"}
        resp = {"cheapestPriceEver": {"price": "2.00"}, "deals": [
            {"dealID": "a", "price": "5.00", "retailPrice": "10.00", "savings": "50.0"},
            {"dealID": "b", "price": "4.00", "retailPrice": "10.00", "savings": "60.0"}]}
        with mock.patch.object(deseos, "_get", return_value=resp):
            p = deseos.precio(it)
        self.assertEqual((p["precio"], p["descuento"], p["minimo"]), (4.0, 60, 2.0))
        self.assertIn("dealID=b", p["url"])


class PruebaCompat(unittest.TestCase):
    def test_nivel(self):
        with mock.patch.object(compat, "nativo_linux", return_value=True):
            self.assertEqual(compat.nivel("1"), "nativo")
        with mock.patch.object(compat, "nativo_linux", return_value=False), \
                mock.patch.object(compat, "protondb", return_value="gold"):
            self.assertEqual(compat.revisar([("g", "1")], pausa=0), {"g": "gold"})


# ---------------------------------------------------------------- Discord

@unittest.skipIf(plataforma.WINDOWS, "socket de Unix")
class PruebaDiscord(unittest.TestCase):
    def test_actividad(self):
        carpeta = Path(tempfile.mkdtemp())
        ruta = carpeta / "discord-ipc-0"
        srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        srv.bind(str(ruta))
        srv.listen(1)
        recibido = []

        def servidor():
            c, _ = srv.accept()

            def leer():
                op, n = struct.unpack("<II", c.recv(8))
                return op, json.loads(c.recv(n))

            def enviar(d):
                b = json.dumps(d).encode()
                c.sendall(struct.pack("<II", 1, len(b)) + b)
            recibido.append(leer())
            enviar({"evt": "READY"})
            recibido.append(leer())
            enviar({"evt": None})
            c.close()
        threading.Thread(target=servidor, daemon=True).start()
        with mock.patch.dict(os.environ, {"XDG_RUNTIME_DIR": str(carpeta)}):
            canal = discord.conectar("123")
            self.assertIsNotNone(canal)
            canal.enviar(1, {"cmd": "SET_ACTIVITY", "args": {"activity": discord.actividad("Celeste", 1000)}})
            canal.recibir()
            canal.cerrar()
        self.assertEqual(recibido[0], (0, {"v": 1, "client_id": "123"}))
        self.assertEqual(recibido[1][1]["args"]["activity"]["details"], "Celeste")
        srv.close()


# ---------------------------------------------------------------- servidor: galería, avisos y sincronización

class PruebaServidor(unittest.TestCase):
    def test_galeria_eventos_y_sync(self):
        foto = Path(tempfile.mkdtemp()) / "20261201-100000.png"
        from PyQt6.QtGui import QImage
        img = QImage(800, 450, QImage.Format.Format_RGB32)
        img.fill(0x336699)
        img.save(str(foto))
        r = remoto.Remoto(None, lambda: ([], None))
        r.galeria = lambda: [{"ruta": str(foto), "gid": "g", "juego": "Celeste", "fecha": "2026-12-01T10:00",
                              "video": False, "poster": None}]
        recibidas = []
        r.iniciar(18798, "123456", control=True, equipo="EQ1",
                  sincro={"codigo": "CODIGO-DE-PRUEBA", "fn": lambda c: (recibidas.append(c), {"equipo": "EQ1"})[1]})
        try:
            from http.cookiejar import CookieJar
            op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
            base = "http://127.0.0.1:18798"
            op.open(urllib.request.Request(base + "/api/login", data=b'{"pin":"123456"}', method="POST")).read()
            lista = json.loads(op.open(base + "/api/galeria").read())
            self.assertEqual(lista[0]["juego"], "Celeste")
            mini = op.open(f"{base}/g/{lista[0]['id']}?m=1").read()
            self.assertEqual(mini[:2], b"\xff\xd8")
            req = urllib.request.Request(f"{base}/g/{lista[0]['id']}", headers={"Range": "bytes=0-9"})
            with op.open(req) as x:
                self.assertEqual((x.status, len(x.read())), (206, 10))
            n = json.loads(op.open(base + "/api/eventos?desde=-1").read())["n"]
            r.evento("Logro desbloqueado", "Explorador")
            ev = json.loads(op.open(f"{base}/api/eventos?desde={n}").read())["eventos"]
            self.assertEqual(ev[0]["texto"], "Explorador")
            # sincronización firmada
            resp = sincro.pedir("127.0.0.1", 18798, "CODIGO-DE-PRUEBA", {"equipo": "EQ2"})
            self.assertEqual((resp, recibidas[0]["equipo"]), ({"equipo": "EQ1"}, "EQ2"))
            with self.assertRaises(OSError):
                sincro.pedir("127.0.0.1", 18798, "OTRO-CODIGO-MALO", {"equipo": "EQ2"})
            # descubrimiento: grupo y equipo en la respuesta
            e = [x for x in remoto.buscar(1.0) if x["puerto"] == 18798][0]
            self.assertEqual((e["grupo"], e["equipo"], e["control"]), (sincro.grupo("CODIGO-DE-PRUEBA"), "EQ1", True))
        finally:
            r.detener()

    def test_solo_sincronizacion(self):
        r = remoto.Remoto(None, lambda: ([], None))
        r.iniciar(18796, "", control=False, sincro={"codigo": "CODIGO-DE-PRUEBA", "fn": lambda c: {}})
        try:
            with self.assertRaises(urllib.error.HTTPError) as e:
                urllib.request.urlopen("http://127.0.0.1:18796/")
            self.assertEqual(e.exception.code, 404)
        finally:
            r.detener()


if __name__ == "__main__":
    unittest.main()
