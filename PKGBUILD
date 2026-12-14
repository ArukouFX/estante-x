# Maintainer: Luis Felipe Carballo Lovato
pkgname=estante-x-git
_pkgname=estante-x
pkgver=1.0.0
pkgrel=1
pkgdesc="Launcher de juegos con estantería 3D, logros, capturas, navegador y control remoto"
arch=('any')
url="https://github.com/ArukouFX/estante-x"
license=('MIT')
depends=('python' 'python-pyqt6' 'python-pyqt6-webengine' 'qt6-svg')
optdepends=('python-evdev: captura y navegador con el mando'
            'spectacle: capturas de pantalla en KDE Plasma'
            'gamemode: opción GameMode por juego'
            'mangohud: opción MangoHud por juego'
            'gamescope: opción Gamescope por juego'
            'retroarch: juegos de emuladores'
            'steam: juegos de Steam'
            'lutris: juegos de Lutris'
            'ffmpeg: tráileres de Steam como video de fondo y miniaturas de clips'
            'yt-dlp: videos de fondo desde YouTube y otros sitios'
            'gpu-screen-recorder: clips de los últimos segundos'
            'noto-fonts: interfaz en hindi y árabe'
            'noto-fonts-cjk: interfaz en chino y japonés'
            'python-yaml: respaldo de partidas guardadas (lista de juegos de Ludusavi)')
makedepends=('git')
provides=("$_pkgname")
conflicts=("$_pkgname")
source=("git+$url.git")
sha256sums=('SKIP')

pkgver() {
    cd "$_pkgname"
    printf "%s.r%s.%s" "$(python -c 'import re;print(re.search(r"VERSION = \"(.+?)\"", open("estante_x/rutas.py").read()).group(1))')" \
        "$(git rev-list --count HEAD)" "$(git rev-parse --short HEAD)"
}

package() {
    cd "$_pkgname"
    install -d "$pkgdir/usr/share/$_pkgname"
    cp -r estante_x "$pkgdir/usr/share/$_pkgname/"
    install -Dm755 estante-x "$pkgdir/usr/bin/estante-x"
    install -Dm644 estante_x/web/icono.svg "$pkgdir/usr/share/icons/hicolor/scalable/apps/estante-x.svg"
    install -Dm644 estante-x.desktop "$pkgdir/usr/share/applications/estante-x.desktop"
    install -Dm644 estante-x-remoto.desktop "$pkgdir/usr/share/applications/estante-x-remoto.desktop"
    install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$_pkgname/LICENSE"
    install -Dm644 README.md "$pkgdir/usr/share/doc/$_pkgname/README.md"
}
