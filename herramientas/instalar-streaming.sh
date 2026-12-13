#!/usr/bin/env bash
# Prepara la PC (Arch) para jugar a distancia con Sunshine y Moonlight, y para grabar clips.
# Uso: ./herramientas/instalar-streaming.sh
set -euo pipefail

AUR=""
for h in yay paru; do command -v "$h" >/dev/null && AUR="$h" && break; done

echo "==> Sunshine (servidor de streaming)"
if command -v sunshine >/dev/null; then
    echo "Sunshine ya está instalado."
elif [[ -n "$AUR" ]]; then
    "$AUR" -S --needed sunshine-bin
else
    echo "No encontré yay ni paru. Instala Sunshine desde el AUR (paquete sunshine-bin) y vuelve a ejecutar este script."
    exit 1
fi

echo "==> Permiso de captura de pantalla (KMS) para Sunshine"
sudo setcap cap_sys_admin+p "$(readlink -f "$(command -v sunshine)")"

echo "==> Descubrimiento automático en la red (Avahi)"
sudo pacman -S --needed avahi nss-mdns
sudo systemctl enable --now avahi-daemon

echo "==> Sunshine como servicio de tu sesión"
systemctl --user enable --now sunshine

echo "==> Encendido a distancia (Wake-on-LAN)"
CON="$(nmcli -t -f NAME,TYPE connection show --active 2>/dev/null | awk -F: '$2 ~ /ethernet/ {print $1; exit}')"
if [[ -n "$CON" ]]; then
    sudo nmcli connection modify "$CON" 802-3-ethernet.wake-on-lan magic
    echo "Activado en la conexión «$CON». Revisa también que esté habilitado en la BIOS (Wake on LAN o Power On by PCI-E)."
else
    echo "No hay una conexión por cable activa con NetworkManager; Wake-on-LAN necesita cable."
fi

read -r -p "¿Instalar también gpu-screen-recorder para los clips? [S/n] " r
if [[ ! "$r" =~ ^[nN]$ ]]; then
    if [[ -n "$AUR" ]]; then "$AUR" -S --needed gpu-screen-recorder; fi
    sudo pacman -S --needed ffmpeg
fi

if command -v ufw >/dev/null || command -v firewall-cmd >/dev/null; then
    echo
    echo "Tienes un cortafuegos: abre TCP 47984, 47989, 47990, 48010 y UDP 47998-48000, 48002, 48010."
fi

cat <<'FIN'

Listo. Pasos finales:
 1. Abre https://localhost:47990 y crea el usuario y la contraseña de Sunshine.
 2. En Estante X: Ajustes > Streaming > «Enviar biblioteca a Sunshine ahora».
 3. En la laptop, abre Moonlight, elige esta PC y escribe en Sunshine (pestaña PIN) el código que muestra Moonlight.

Sin monitor conectado, la captura necesita una salida de video activa: usa un adaptador HDMI
«dummy» o una pantalla virtual; si no, Moonlight puede mostrar la imagen en negro.
FIN
