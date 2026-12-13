#!/usr/bin/env bash
# Modo consola: agrega «Estante X» a la pantalla de inicio de sesión (SDDM, GDM y otras), para que el
# equipo arranque directo en Estante X a pantalla completa, sin escritorio, como una consola.
# Usa gamescope si está instalado y, si no, KWin. Al cerrar Estante X («Cerrar sesión» en Energía)
# se vuelve a la pantalla de inicio de sesión.
#
#   ./herramientas/sesion-consola.sh               instalar
#   ./herramientas/sesion-consola.sh --quitar      desinstalar
set -euo pipefail

SESION=/usr/share/wayland-sessions/estante-x.desktop
LANZADOR=/usr/local/bin/estante-x-sesion

if [[ "${1:-}" == "--quitar" ]]; then
    sudo rm -f "$SESION" "$LANZADOR"
    echo "Modo consola quitado."
    exit 0
fi

if ! command -v estante-x >/dev/null; then
    echo "No encontré el comando estante-x. Instala Estante X primero (./instalar.sh o el paquete)." >&2
    exit 1
fi
if ! command -v gamescope >/dev/null && ! command -v kwin_wayland >/dev/null; then
    echo "Hace falta gamescope o KWin (kwin_wayland). En Arch: sudo pacman -S gamescope" >&2
    exit 1
fi
EX="$(command -v estante-x)"

echo "==> Lanzador en $LANZADOR"
sudo tee "$LANZADOR" >/dev/null <<FIN
#!/bin/sh
# Sesión «Estante X»: generada por herramientas/sesion-consola.sh
export ESTANTEX_CONSOLA=1
export XDG_CURRENT_DESKTOP=EstanteX
if command -v gamescope >/dev/null; then
    # gamescope toma la resolución de la pantalla; Steam y los juegos se abren dentro
    exec gamescope -f --adaptive-sync -- "$EX" --consola
fi
exec kwin_wayland --xwayland --exit-with-session="$EX"
FIN
sudo chmod 755 "$LANZADOR"

echo "==> Sesión en $SESION"
sudo install -Dm644 /dev/stdin "$SESION" <<FIN
[Desktop Entry]
Name=Estante X (modo consola)
Comment=Arranca directo en Estante X, sin escritorio
Exec=$LANZADOR
TryExec=$LANZADOR
Type=Application
DesktopNames=EstanteX
FIN

echo
echo "Listo. Cierra la sesión y, en la pantalla de inicio, elige «Estante X (modo consola)»."
echo "Para volver al escritorio, cierra la sesión desde Estante X (Energía > Cerrar sesión) y elige Plasma."
echo "Si quieres que arranque solo, activa el inicio de sesión automático en Configuración del sistema >"
echo "Pantalla de inicio de sesión (SDDM) con la sesión «Estante X (modo consola)»."
