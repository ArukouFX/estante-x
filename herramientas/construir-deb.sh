#!/usr/bin/env bash
# Construye el paquete .deb de Estante X para Debian, Ubuntu, KDE neon y derivadas.
# Incluye Estante X y la aplicación Estante X Remoto (estante-x --remoto).
# Uso: ./herramientas/construir-deb.sh      -> dist/estante-x_<versión>_all.deb
# Instalar: sudo apt install ./dist/estante-x_<versión>_all.deb
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION="$(python3 -c 'import re;print(re.search(r"VERSION = \"(.+?)\"", open("estante_x/rutas.py").read()).group(1))')"
RAIZ="$(mktemp -d)"
PKG="$RAIZ/estante-x_${VERSION}_all"
trap 'rm -rf "$RAIZ"' EXIT

install -d "$PKG/DEBIAN" "$PKG/usr/share/estante-x" "$PKG/usr/bin" \
    "$PKG/usr/share/applications" "$PKG/usr/share/icons/hicolor/scalable/apps" \
    "$PKG/usr/share/doc/estante-x"
cp -r estante_x "$PKG/usr/share/estante-x/"
find "$PKG" -name __pycache__ -prune -exec rm -rf {} +
install -m755 estante-x "$PKG/usr/share/estante-x/estante-x"
ln -s ../share/estante-x/estante-x "$PKG/usr/bin/estante-x"
install -m644 estante-x.desktop estante-x-remoto.desktop "$PKG/usr/share/applications/"
install -m644 estante_x/web/icono.svg "$PKG/usr/share/icons/hicolor/scalable/apps/estante-x.svg"
install -m644 LICENSE "$PKG/usr/share/doc/estante-x/copyright"
install -m644 README.md "$PKG/usr/share/doc/estante-x/README.md"

TAM="$(du -sk "$PKG/usr" | cut -f1)"
cat > "$PKG/DEBIAN/control" <<FIN
Package: estante-x
Version: ${VERSION}
Section: games
Priority: optional
Architecture: all
Installed-Size: ${TAM}
Maintainer: Luis Felipe Carballo Lovato <ArukouFX@users.noreply.github.com>
Depends: python3 (>= 3.10), python3-pyqt6, python3-pyqt6.qtwebengine, python3-pyqt6.qtwebchannel, python3-pyqt6.qtsvg
Recommends: python3-evdev, python3-yaml, ffmpeg, kde-spectacle | gnome-screenshot, fonts-noto-core, fonts-noto-cjk
Suggests: yt-dlp, gamemode, mangohud, gamescope, retroarch, flatpak, lutris
Homepage: https://github.com/ArukouFX/estante-x
Description: Launcher de juegos con tu biblioteca en una estantería 3D
 Reúne juegos de Steam, Lutris, Heroic, emuladores y ejecutables propios; sigue
 tus partidas, da logros y retos semanales, guarda capturas y clips con el mando,
 se controla desde el móvil y tiene perfiles e interfaz en 9 idiomas.
 Incluye Estante X Remoto, para manejarlo desde otro equipo de la casa.
FIN

cat > "$PKG/DEBIAN/postinst" <<'FIN'
#!/bin/sh
set -e
command -v gtk-update-icon-cache >/dev/null && gtk-update-icon-cache -q /usr/share/icons/hicolor || true
command -v update-desktop-database >/dev/null && update-desktop-database -q /usr/share/applications || true
FIN
chmod 755 "$PKG/DEBIAN/postinst"

mkdir -p dist
dpkg-deb --root-owner-group --build "$PKG" "dist/estante-x_${VERSION}_all.deb" >/dev/null
echo "Listo: dist/estante-x_${VERSION}_all.deb"
