# Especificación de PyInstaller para Windows. Desde la raíz del repositorio:
#   pyinstaller herramientas/windows/estante-x.spec
# Resultado: dist/EstanteX/ (carpeta con EstanteX.exe y todo lo necesario).
import os
import sys

from PyInstaller.utils.hooks import collect_submodules

RAIZ = os.path.abspath(os.path.join(SPECPATH, "..", ".."))
sys.path.insert(0, RAIZ)

a = Analysis(
    [os.path.join(SPECPATH, "lanzador.py")],
    pathex=[RAIZ],
    datas=[(os.path.join(RAIZ, "estante_x", "web"), os.path.join("estante_x", "web")),
           (os.path.join(RAIZ, "estante_x", "idiomas"), os.path.join("estante_x", "idiomas"))],
    hiddenimports=collect_submodules("estante_x") + [
        "PyQt6.QtWebEngineWidgets", "PyQt6.QtWebEngineCore", "PyQt6.QtWebChannel",
        "PyQt6.QtSvg", "PyQt6.QtNetwork", "psutil", "PIL.ImageGrab", "yaml"],
    excludes=["evdev", "tkinter"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="EstanteX",
    icon=os.path.join(SPECPATH, "icono.ico"),
    console=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="EstanteX")
