#!/usr/bin/env bash
# Prepara la PC para jugar a distancia con Sunshine y Moonlight, y para grabar clips.
# Funciona en Arch y derivadas (pacman + AUR) y en Debian, Ubuntu, KDE neon y derivadas (apt).
# Uso: ./herramientas/instalar-streaming.sh
set -euo pipefail

if command -v pacman >/dev/null; then SISTEMA=arch
elif command -v apt-get >/dev/null; then SISTEMA=debian
else echo "Este script es para Arch o Debian y derivadas."; exit 1; fi

instalar() {   # instalar paquete...
    if [[ $SISTEMA == arch ]]; then sudo pacman -S --needed --noconfirm "$@"
    else sudo apt-get install -y "$@"; fi
}

AUR=""
for h in yay paru; do command -v "$h" >/dev/null && AUR="$h" && break; done

echo "==> Sunshine (servidor de streaming)"
if command -v sunshine >/dev/null; then
    echo "Sunshine ya está instalado."
elif [[ $SISTEMA == arch && -n "$AUR" ]]; then
    echo "yay o paru te mostrarán los archivos del paquete: pulsa q para cerrar el visor y continuar."
    "$AUR" -S --needed sunshine-bin
elif [[ $SISTEMA == arch ]]; then
    echo "No encontré yay ni paru. Instala Sunshine desde el AUR (paquete sunshine-bin) y vuelve a ejecutar este script."
    exit 1
else
    # paquete oficial de LizardByte para la versión de Debian o Ubuntu en uso
    . /etc/os-release
    if [[ -n "${UBUNTU_CODENAME:-}" ]]; then BASE="ubuntu-$VERSION_ID"   # Ubuntu, KDE neon, Mint...
    else BASE="debian-${VERSION_CODENAME:-bookworm}"; fi
    URL="https://github.com/LizardByte/Sunshine/releases/latest/download/sunshine-${BASE}-amd64.deb"
    echo "Descargando $URL"
    TMP="$(mktemp --suffix=.deb)"
    if curl -fL "$URL" -o "$TMP"; then
        sudo apt-get install -y "$TMP"
    else
        echo "No hay paquete de Sunshine para $BASE. Descárgalo a mano desde https://github.com/LizardByte/Sunshine/releases"
        exit 1
    fi
fi

echo "==> Permiso de captura de pantalla (KMS) para Sunshine"
BIN_SUNSHINE="$(readlink -f "$(command -v sunshine)")"
if getcap "$BIN_SUNSHINE" 2>/dev/null | grep -q cap_sys_admin; then
    echo "El paquete ya le dio el permiso: $(getcap "$BIN_SUNSHINE")"
else
    sudo setcap cap_sys_admin,cap_sys_nice+p "$BIN_SUNSHINE"
fi

echo "==> Descubrimiento automático en la red (Avahi)"
if [[ $SISTEMA == arch ]]; then instalar avahi nss-mdns; else instalar avahi-daemon libnss-mdns; fi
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
    if [[ $SISTEMA == arch && -n "$AUR" ]]; then
        "$AUR" -S --needed gpu-screen-recorder ||
            echo "No se pudo instalar gpu-screen-recorder. Actualiza con «sudo pacman -Syu» y reintenta."
    elif [[ $SISTEMA == debian ]]; then
        # Debian y Ubuntu no lo traen: se usa la versión de Flathub
        instalar flatpak || true
        sudo flatpak remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo || true
        sudo flatpak install -y flathub com.dec05eba.gpu_screen_recorder ||
            echo "No se pudo instalar gpu-screen-recorder desde Flathub."
    fi
    instalar ffmpeg || true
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
