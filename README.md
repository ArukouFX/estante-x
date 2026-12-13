# Estante X

Launcher de juegos para Linux con tu biblioteca en una estantería 3D. Reúne juegos de Steam, Lutris, Heroic (Epic, GOG, Amazon), emuladores y ejecutables propios; sigue tus partidas, te premia con logros, guarda capturas con el mando y se controla desde el móvil.

Hecho para Arch Linux con KDE Plasma, aunque funciona en cualquier escritorio con Python y Qt 6.

## Instalación

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./instalar.sh                  # con inicio automático al entrar a la sesión
./instalar.sh --sin-autoinicio
```

El instalador pide `python-pyqt6` y `python-pyqt6-webengine`, y ofrece los opcionales: `python-evdev`, `spectacle`, `gamemode`, `mangohud` y `gamescope`. Estante X se ejecuta desde la carpeta del repositorio, así que el botón **Buscar actualizaciones** solo hace `git pull`.

También hay un `PKGBUILD` (`estante-x-git`) para instalarlo como paquete con `makepkg -si`.

Si venías de **mi-launcher**, el primer arranque copia tu catálogo, ajustes, arte descargado y sesión del navegador a las carpetas nuevas. La carpeta vieja queda intacta; puedes borrarla cuando compruebes que todo está bien.

## Qué hace

### Estantería
- Estantes: Favoritos, Jugados recientemente, En curso, Pendientes, tus categorías, un estante por sistema de emulador y Todos.
- El juego elegido sale del estante y gira para mostrar su portada; el fondo toma su arte.
- Temas madera, neón y minimalista, con ambiente según la hora del día.
- Música ambiente generada o desde tu carpeta, y efectos de sonido.

### Barra superior
Barra flotante que se oculta sola en la estantería y reaparece al acercar el ratón o usar el mando. Cambia entre **Biblioteca** y **Navegador**; en modo navegador se transforma en barra de direcciones con pestañas. Incluye buscador, nivel y experiencia, estadísticas, teclado en pantalla, estado del mando, red, reloj, ajustes y menú de energía.

### Al jugar
1. Pantalla de carga con el arte del juego.
2. Estante X sigue el proceso: Steam por su número de juego, Lutris por `lutris-wrapper`, Heroic por la carpeta de instalación y los demás por su grupo de procesos (Wine incluido).
3. Se oculta cuando la ventana del juego toma el foco y vuelve sola al cerrarlo.
4. Registra la sesión, suma el tiempo y revisa los logros.

### Rendimiento por juego
GameMode, MangoHud, Gamescope (con sus opciones), variables de entorno y argumentos. En los juegos propios y de emuladores se aplican directamente. Steam aplica sus propias opciones de lanzamiento: el diálogo genera la línea para copiarla en Steam. Lutris y Heroic tienen su propia configuración.

### Estados, logros y niveles
Cada juego puede estar pendiente, en curso, completado o abandonado. Al jugar uno pendiente pasa solo a «en curso».

- **9 logros por juego**: primer paso, 1, 10 y 50 horas, el regreso (volver tras 14 días), constancia (3 días seguidos), misión cumplida (completarlo), rescate del olvido (completar uno que estaba pendiente o abandonado) y fotógrafo (5 capturas).
- **14 logros generales**: colección, juegos distintos, rachas de 7 y 30 días, completados, maratón, noctámbulo, madrugador, capturas y 100 horas.
- Cada logro da experiencia; la experiencia sube el nivel que ves en la barra.

### Estadísticas
Tiempo total, últimos 7 días, rachas, completados, gráfico de los últimos 14 días, juegos más jugados y reparto por estado.

### Capturas
Con `python-evdev`, Estante X lee el mando aunque el juego esté abierto. La combinación (botón Compartir, Vista + RB, Vista + LB o Guía + A) toma una captura con Spectacle y la guarda en la galería de ese juego. La galería las muestra enmarcadas según el tema, junto con las capturas de Steam, y cualquiera puede usarse como fondo del juego.

### Teclado en pantalla
Para buscar, escribir direcciones y rellenar campos de páginas web con el mando. Se abre solo cuando entras con el mando en un campo de texto del navegador.

### Control remoto
Actívalo en Ajustes > Control remoto. Desde el navegador del móvil o la laptop (misma red de casa) puedes ver tu biblioteca, abrir juegos y tomar capturas. Lo protege un PIN de 6 dígitos que se bloquea un minuto tras 5 intentos fallidos. Es un servidor HTTP mínimo de la biblioteca estándar: solo envía la lista de juegos cuando cambia y miniaturas de las portadas en caché.

### Copias de seguridad
Botón + > Copia de seguridad: crea un `.zip` en tu carpeta personal con catálogo, ajustes, progreso y capturas, y permite restaurarlo.

## Controles

| Teclado | Mando (Xbox) | Acción |
|---|---|---|
| ← → | Cruceta o palanca | Recorrer el estante |
| ↑ ↓, Re Pág / Av Pág | LB / RB | Cambiar de estante |
| Enter | A | Jugar |
| Esc | B | Volver, cancelar la carga |
| F | X | Favorito |
| Menú, O, clic derecho | Y | Opciones del juego |
| C | | Capturas del juego |
| Tab | Vista | Biblioteca o navegador |
| | Menú o Guía | Menú rápido |
| | L3 | Teclado en pantalla |
| M | | Música sí/no |
| F1 / F2 | | Biblioteca / navegador |
| Ctrl F / Ctrl L | | Buscar juego / barra de direcciones |
| Ctrl T / Ctrl W / F5 | | Pestañas y recargar |
| F11 / Ctrl Q | | Pantalla completa / cerrar |

En el navegador, el mando desplaza la página (arriba y abajo), recorre los enlaces (izquierda y derecha), abre con A, vuelve con B y cambia de pestaña con LB y RB.

## Archivos

| Qué | Dónde |
|---|---|
| Catálogo | `~/.config/estante-x/juegos.json` |
| Ajustes | `~/.config/estante-x/config.json` |
| Sesiones y logros | `~/.config/estante-x/progreso.json` |
| Capturas | `~/.local/share/estante-x/capturas/<juego>/` |
| Arte descargado | `~/.local/share/estante-x/arte/` |
| Sesión del navegador | `~/.local/share/estante-x/web/` |

## Estructura del código

```
estante_x/
  app.py            punto de entrada
  ventana.py        ventana principal: une todo
  rutas.py          rutas, ajustes por defecto y migración
  importadores.py   Steam, Lutris, Heroic y ROMs
  arte.py           descargas en segundo plano
  partidas.py       lanzar juegos y seguir sus procesos
  progreso.py       sesiones, logros, niveles y estadísticas
  mando.py          mando por evdev y capturas
  remoto.py         servidor del control remoto
  navegador.py      navegador integrado
  dialogos.py       diálogos de Qt
  web/              interfaz (estantería, barra, vistas, teclado y página del móvil)
```

Para ver los mensajes de la interfaz: `ESTANTEX_DEBUG=1 estante-x --ventana`.

## Desinstalar

```bash
rm -f ~/.local/bin/estante-x ~/.local/share/applications/estante-x.desktop ~/.config/autostart/estante-x.desktop
rm -rf ~/.config/estante-x ~/.local/share/estante-x      # borra también tu catálogo y capturas
```
