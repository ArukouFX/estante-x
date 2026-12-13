#!/usr/bin/env bash
# Prepara una laptop con Debian, Ubuntu o KDE neon para jugar a distancia con Moonlight.
# Uso: ./herramientas/instalar-moonlight-debian.sh [MAC-de-la-PC]
#   La MAC aparece en Estante X > Ajustes > Streaming.
set -euo pipefail
MAC="${1:-}"

echo "==> Flatpak, Flathub y Wake-on-LAN"
sudo apt install -y flatpak wakeonlan
flatpak remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo

echo "==> Moonlight"
flatpak install -y flathub com.moonlight_stream.Moonlight

if [[ -n "$MAC" ]]; then
    echo "==> Acceso directo para encender la PC"
    mkdir -p "$HOME/.local/share/applications"
    cat > "$HOME/.local/share/applications/encender-pc-juegos.desktop" <<FIN
[Desktop Entry]
Type=Application
Name=Encender PC de juegos
Comment=Envía la señal Wake-on-LAN a la PC con Estante X
Exec=wakeonlan $MAC
Icon=system-shutdown
Categories=Game;Network;
FIN
fi

echo
echo "Listo. Abre Moonlight desde el menú; la PC aparece sola si está en la misma red."
[[ -n "$MAC" ]] && echo "«Encender PC de juegos» en el menú la despierta si está suspendida o apagada."
