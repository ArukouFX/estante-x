"""Pruebas de la capa de sistema (Linux y Windows). No necesitan Qt."""

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from estante_x import plataforma  # noqa: E402


class PruebaPlataforma(unittest.TestCase):
    def test_carpetas(self):
        conf, datos = plataforma.dir_config("estante-x"), plataforma.dir_datos("estante-x")
        self.assertEqual(conf.name, "estante-x")
        self.assertEqual(datos.name, "estante-x")
        if plataforma.WINDOWS:
            self.assertIn("AppData", str(conf))
        else:
            self.assertTrue(str(conf).endswith(os.path.join(".config", "estante-x")))

    def test_citar_y_dividir(self):
        ruta = os.path.join("C:\\Juegos" if plataforma.WINDOWS else "/tmp", "Mi juego (2024)", "rom.sfc")
        cmd = "retroarch -L core " + plataforma.citar(ruta)
        self.assertEqual(plataforma.dividir(cmd)[-1], ruta)

    def test_comando_instalar(self):
        casos = {"arch": "sudo pacman -S ffmpeg", "debian": "sudo apt install ffmpeg"}
        for d, esperado in casos.items():
            with mock.patch.object(plataforma, "distro", return_value=d):
                self.assertEqual(plataforma.comando_instalar("ffmpeg"), esperado)
        with mock.patch.object(plataforma, "distro", return_value="debian"):
            self.assertIn("flatpak", plataforma.comando_instalar("gpu-screen-recorder"))
        with mock.patch.object(plataforma, "distro", return_value="windows"):
            self.assertTrue(plataforma.comando_instalar("ffmpeg").startswith("winget install"))

    def test_desciende_de(self):
        # (pid, args, padre, nombre): 30 -> 20 -> 10
        procs = [(10, "", 1, "a"), (20, "", 10, "b"), (30, "", 20, "c"), (40, "", 2, "d")]
        self.assertTrue(plataforma.desciende_de(procs, 10))
        self.assertFalse(plataforma.desciende_de(procs, 99))

    def test_procesos_y_lanzar(self):
        hijo = plataforma.lanzar([sys.executable, "-c", "import time; time.sleep(5)"])
        try:
            pids = {p[0] for p in plataforma.procesos()}
            self.assertIn(os.getpid(), pids)
            self.assertIn(hijo.pid, pids)
        finally:
            hijo.kill()
            hijo.wait()

    def test_comando_url(self):
        cmd = plataforma.comando_url("heroic://launch/x")
        self.assertIn("heroic://launch/x", cmd)


if __name__ == "__main__":
    unittest.main()
