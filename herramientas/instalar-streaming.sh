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
    echo "yay o paru te mostrarán los archivos del paquete: pulsa q para cerrar el visor y continuar."
    "$AUR" -S --needed sunshine-bin
else
    echo "No encontré yay ni paru. Instala Sunshine desde el AUR (paquete sunshine-bin) y vuelve a ejecutar este script."
    exit 1
fi

echo "==> Permiso de captura de pantalla (KMS) para Sunshine"
BIN_SUNSHINE="$(readlink -f "$(command -v sunshine)")"
if getcap "$BIN_SUNSHINE" 2>/dev/null | grep -q cap_sys_admin; then
    echo "El paquete ya le dio el permiso: $(getcap "$BIN_SUNSHINE")"
else
    sudo setcap cap_sys_admin,cap_sys_nice+p "$BIN_SUNSHINE"
fi

echo "==> Descubrimiento automático en la red (Avahi)"
sudo pacman -S --needed avahi nss-mdns
sudo systemctl enable --now avahi-daemon

echo "==> Sunshine como servicio de tu sesión"
# según la versión del paquete, el servicio se llama de una u otra forma
systemctl --user daemon-reload
SERV=""
for s in app-dev.lizardbyte.app.Sunshine sunshine; do
    if systemctl --user cat "$s.service" >/dev/null 2>&1; then SERV="$s"; break; fi
done
if [[ -n "$SERV" ]]; then
    systemctl --user enable --now "$SERV.service"
    systemctl --user restart "$SERV.service"
    echo "Servicio $SERV en marcha."
else
    echo "No encontré el servicio de Sunshine. Puedes abrirlo a mano con: sunshine"
fi

echo "==> Encendido a distancia (Wake-on-LAN)"
CON="$(nmcli -t -f NAME,TYPE connection show --active 2>/dev/null | awk -F: '$2 ~ /ethernet/ {print $1; exit}')"
if [[ -n "$CON" ]]; then
    sudo nmcli connection modify "$CON" 802-3-ethernet.wake-on-lan magic
    echo "Activado en la conexión «$CON». Revisa también que esté habilitado en la BIOS (Wake on LAN o Power On by PCI-E)."
else
    echo "No hay una conexión por cable activa con NetworkManager; Wake-on-LAN necesita cable."
fi

echo "==> Cortafuegos"
if command -v ufw >/dev/null && sudo ufw status | grep -q "Status: active"; then
    sudo ufw allow 47984,47989,47990,48010/tcp
    sudo ufw allow 47998:48000/udp
    sudo ufw allow 48002,48010/udp
    sudo ufw allow 5353/udp
    echo "Puertos de Sunshine y de descubrimiento (mDNS) abiertos en ufw."
elif command -v firewall-cmd >/dev/null && sudo firewall-cmd --state >/dev/null 2>&1; then
    for pto in 47984/tcp 47989/tcp 47990/tcp 48010/tcp 47998-48000/udp 48002/udp 48010/udp 5353/udp; do
        sudo firewall-cmd --permanent --add-port="$pto" >/dev/null
    done
    sudo firewall-cmd --reload >/dev/null
    echo "Puertos de Sunshine y de descubrimiento (mDNS) abiertos en firewalld."
else
    echo "No hay un cortafuegos activo."
fi

read -r -p "¿Instalar también gpu-screen-recorder para los clips? [S/n] " r
if [[ ! "$r" =~ ^[nN]$ ]]; then
    # un fallo aquí no debe detener el resto: los clips son opcionales
    if [[ -n "$AUR" ]]; then
        "$AUR" -S --needed gpu-screen-recorder ||
            echo "No se pudo instalar gpu-screen-recorder. Actualiza con «sudo pacman -Syu» y reintenta."
    fi
    sudo pacman -S --needed ffmpeg || true
fi


IP="$(ip -4 -o addr show scope global | awk '{print $4}' | cut -d/ -f1 | head -1)"
echo
echo "La IP de esta PC es: ${IP:-desconocida} (escríbela en Moonlight si no aparece sola)."

cat <<'FIN'

Listo. Pasos finales:
 1. Abre https://localhost:47990 (el navegador avisará del certificado propio de Sunshine:
    acepta continuar) y crea el usuario y la contraseña.
 2. En Estante X: Ajustes > Streaming > «Enviar biblioteca a Sunshine ahora».
 3. En la laptop, abre Moonlight, elige esta PC y escribe en Sunshine (pestaña PIN) el código que muestra Moonlight.

Sin monitor conectado, la captura necesita una salida de video activa: usa un adaptador HDMI
«dummy» o una pantalla virtual; si no, Moonlight puede mostrar la imagen en negro.
FIN
