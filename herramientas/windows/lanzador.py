"""Punto de entrada del ejecutable de Windows (PyInstaller).

EstanteX.exe abre Estante X; EstanteX.exe --remoto abre Estante X Remoto."""
import sys

from estante_x.app import main

if __name__ == "__main__":
    sys.exit(main())
