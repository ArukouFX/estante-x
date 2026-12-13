#!/usr/bin/env bash
# Instala Estante X para el usuario actual, ejecutándolo desde esta copia del repositorio.
# Uso: ./instalar.sh                 instala y activa el inicio automático
#      ./instalar.sh --sin-autoinicio
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
BIN="$HOME/.local/bin"
APPS="$HOME/.local/share/applications"
AUTO="$HOME/.config/autostart"

echo "==> Dependencias necesarias"
sudo pacman -S --needed python-pyqt6 python-pyqt6-webengine

echo
echo "Opcionales: python-evdev (captura y navegador con el mando), spectacle (capturas),"
echo "gamemode, mangohud y gamescope (opciones de rendimiento por juego)."
read -r -p "¿Instalar los opcionales? [S/n] " r
if [[ ! "$r" =~ ^[nN]$ ]]; then
    sudo pacman -S --needed python-evdev spectacle gamemode mangohud gamescope
fi

echo "==> Lanzador en $BIN/estante-x"
mkdir -p "$BIN" "$APPS"
ln -sf "$DIR/estante-x" "$BIN/estante-x"

ENTRADA="$(sed "s|^Exec=.*|Exec=$DIR/estante-x|" "$DIR/estante-x.desktop")"
echo "$ENTRADA" > "$APPS/estante-x.desktop"

# la version anterior se llamaba mi-launcher: se quitan sus accesos (sus datos se migran solos)
rm -f "$APPS/mi-launcher.desktop" "$AUTO/mi-launcher.desktop"

if [[ "${1:-}" != "--sin-autoinicio" ]]; then
    mkdir -p "$AUTO"
    printf '%s\nX-KDE-autostart-phase=2\n' "$ENTRADA" > "$AUTO/estante-x.desktop"
    echo "==> Inicio automático activado"
fi

echo
echo "Listo. Abre Estante X desde el menú de aplicaciones o con: estante-x"
echo "Para probarlo en una ventana: estante-x --ventana"
echo "Para actualizar más adelante: botón + > Buscar actualizaciones (usa git pull en $DIR)."
