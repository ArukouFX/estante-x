#!/usr/bin/env bash
# Instala Estante X para el usuario actual, ejecutándolo desde esta copia del repositorio.
# Uso: ./instalar.sh                  instala y activa el inicio automático
#      ./instalar.sh --sin-autoinicio
# Arch usa pacman, Debian y Ubuntu usan apt; en otras distribuciones se crea un entorno
# virtual .venv con pip.
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
BIN="$HOME/.local/bin"
APPS="$HOME/.local/share/applications"
AUTO="$HOME/.config/autostart"

preguntar() { read -r -p "$1 [S/n] " r; [[ ! "$r" =~ ^[nN]$ ]]; }

if command -v pacman >/dev/null; then
    echo "==> Dependencias (pacman)"
    sudo pacman -S --needed python-pyqt6 python-pyqt6-webengine qt6-svg python-yaml
    echo "Opcionales: python-evdev (mando), spectacle (capturas), gamemode, mangohud, gamescope, ffmpeg y yt-dlp (videos de fondo), noto-fonts y noto-fonts-cjk (chino, japonés, hindi y árabe)."
    if preguntar "¿Instalar los opcionales?"; then
        sudo pacman -S --needed python-evdev spectacle gamemode mangohud gamescope ffmpeg yt-dlp noto-fonts noto-fonts-cjk
    fi
elif command -v apt >/dev/null; then
    echo "==> Dependencias (apt)"
    sudo apt install -y python3-pyqt6 python3-pyqt6.qtwebengine python3-pyqt6.qtwebchannel python3-pyqt6.qtsvg python3-yaml
    echo "Opcionales: python3-evdev (mando), gamemode, mangohud, ffmpeg y yt-dlp (videos de fondo)."
    if preguntar "¿Instalar los opcionales?"; then
        sudo apt install -y python3-evdev gamemode mangohud ffmpeg yt-dlp fonts-noto-core fonts-noto-cjk || true
    fi
else
    echo "==> Entorno virtual en $DIR/.venv (pip)"
    python3 -m venv "$DIR/.venv"
    "$DIR/.venv/bin/pip" install --upgrade pip
    "$DIR/.venv/bin/pip" install PyQt6 PyQt6-WebEngine evdev pyyaml
fi

echo "==> Icono"
install -Dm644 "$DIR/estante_x/web/icono.svg" "$HOME/.local/share/icons/hicolor/scalable/apps/estante-x.svg"
command -v gtk-update-icon-cache >/dev/null && gtk-update-icon-cache -q "$HOME/.local/share/icons/hicolor" 2>/dev/null || true

echo "==> Lanzador en $BIN/estante-x"
mkdir -p "$BIN" "$APPS"
chmod +x "$DIR/estante-x"
ln -sf "$DIR/estante-x" "$BIN/estante-x"

# ruta completa del icono: KDE lo muestra aunque el tema de iconos no lo tenga en caché
ENTRADA="$(sed -e "s|^Exec=.*|Exec=$DIR/estante-x|" -e "s|^Icon=.*|Icon=$DIR/estante_x/web/icono.svg|" "$DIR/estante-x.desktop")"
echo "$ENTRADA" > "$APPS/estante-x.desktop"
# la aplicación del control remoto, para usar este equipo como mando de otra PC
sed -e "s|^Exec=.*|Exec=$DIR/estante-x --remoto|" -e "s|^Icon=.*|Icon=$DIR/estante_x/web/icono.svg|" \
    "$DIR/estante-x-remoto.desktop" > "$APPS/estante-x-remoto.desktop"

# la version anterior se llamaba mi-launcher: se quitan sus accesos (sus datos se migran solos)
rm -f "$APPS/mi-launcher.desktop" "$AUTO/mi-launcher.desktop"

if [[ "${1:-}" != "--sin-autoinicio" ]]; then
    mkdir -p "$AUTO"
    printf '%s\nX-KDE-autostart-phase=2\n' "$ENTRADA" > "$AUTO/estante-x.desktop"
    echo "==> Inicio automático activado"
fi

# refrescar el menú de aplicaciones de KDE
command -v kbuildsycoca6 >/dev/null && kbuildsycoca6 >/dev/null 2>&1 || true

echo
echo "Listo. Abre Estante X desde el menú de aplicaciones o con: estante-x"
echo "Para probarlo en una ventana: estante-x --ventana"
echo "Para actualizar: botón + > Buscar actualizaciones (hace git pull en $DIR)."
