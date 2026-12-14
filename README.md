<p align="center"><img src="estante_x/web/icono.svg" width="110" alt="Logo de Estante X"></p>

<h1 align="center">Estante X</h1>

<p align="center"><b>Español</b> · <a href="docs/README.en.md">English</a> · <a href="docs/README.zh.md">中文</a> · <a href="docs/README.hi.md">हिन्दी</a> · <a href="docs/README.ar.md">العربية</a> · <a href="docs/README.fr.md">Français</a> · <a href="docs/README.pt.md">Português (Brasil)</a> · <a href="docs/README.ja.md">日本語</a> · <a href="docs/README.ru.md">Русский</a></p>

Launcher de juegos para Linux y Windows con tu biblioteca en una estantería 3D. Reúne juegos de Steam, Lutris, Heroic (Epic, GOG, Amazon), emuladores y ejecutables propios; sigue tus partidas, te premia con logros y retos semanales, guarda capturas y clips con el mando, se controla desde el móvil y te deja jugar desde otro equipo con Moonlight. Cada persona de la casa tiene su perfil, con su progreso, sus notas y su idioma: la interfaz está en español, inglés, chino mandarín, hindi, árabe, francés, portugués de Brasil, japonés y ruso.

Está pensado para Arch Linux con KDE Plasma y funciona en cualquier distribución con Python 3.10 o superior y Qt 6; para Debian y Ubuntu hay paquete `.deb`. La versión para Windows está preparada, pero todavía no se ha probado en un equipo real. El control remoto tiene aplicación para Android, Linux y Windows.

> **Versión 1.0:** el control remoto, el streaming con Sunshine y Moonlight y la sincronización entre equipos quedan ocultos en esta versión y volverán en una actualización futura. A cambio, todo se maneja con el mando: los ajustes, el editor de juegos y un puntero para el navegador.

![Estantería](docs/capturas/estanteria.jpg)

> Las capturas usan juegos ficticios con portadas generadas para la demostración.

## Índice

1. [Capturas](#capturas)
2. [Instalación](#instalación)
3. [Primeros pasos](#primeros-pasos)
4. [Manual de uso](#manual-de-uso)
5. [Controles](#controles)
6. [Dónde se guardan tus datos](#dónde-se-guardan-tus-datos)
7. [Cómo modificar Estante X](#cómo-modificar-estante-x)
8. [Solución de problemas](#solución-de-problemas)
9. [Licencia](#licencia)

## Capturas

| | |
|---|---|
| ![Interfaz en inglés](docs/capturas/idioma-en.jpg) Interfaz en inglés | ![Interfaz en árabe](docs/capturas/idioma-ar.jpg) Árabe, de derecha a izquierda |
| ![Interfaz en japonés](docs/capturas/idioma-ja.jpg) Japonés | ![Teclado cirílico](docs/capturas/idioma-ru.jpg) Ruso, con el teclado en pantalla cirílico |
| ![Tema neón](docs/capturas/tema-neon.jpg) Tema neón | ![Tema minimalista de día](docs/capturas/tema-minimalista.jpg) Tema minimalista, ambiente de día |
| ![Madera al atardecer](docs/capturas/tema-madera-atardecer.jpg) Madera al atardecer | ![Menú del juego](docs/capturas/menu-juego.jpg) Menú del juego, manejable con el mando |
| ![Logros](docs/capturas/logros.jpg) Logros y niveles | ![Estadísticas](docs/capturas/estadisticas.jpg) Estadísticas |
| ![Galería](docs/capturas/galeria.jpg) Galería de capturas enmarcadas | ![Captura enmarcada](docs/capturas/captura-enmarcada.jpg) Visor de una captura |
| ![Pantalla de carga](docs/capturas/pantalla-de-carga.jpg) Pantalla de carga | ![Aviso de logro](docs/capturas/aviso-logro.jpg) Aviso de logro desbloqueado |
| ![Teclado en pantalla](docs/capturas/teclado.jpg) Teclado en pantalla | ![Menú rápido](docs/capturas/menu-rapido.jpg) Menú rápido del mando |
| ![Navegador integrado](docs/capturas/navegador.jpg) Navegador integrado con pestañas | ![Ajustes](docs/capturas/ajustes.png) Ajustes |
| ![Retos de la semana](docs/capturas/retos.jpg) Retos de la semana | ![Ruleta](docs/capturas/ruleta.jpg) Ruleta: ¿a qué juego? |
| ![Clips en la galería](docs/capturas/galeria-clips.jpg) Clips y capturas en la galería | ![Código QR del control remoto](docs/capturas/codigo-qr.jpg) Código QR del control remoto |
| ![Elegir perfil](docs/capturas/perfiles.jpg) Elegir perfil al arrancar | ![PIN del perfil](docs/capturas/pin.jpg) PIN opcional por perfil |
| ![Vitrina](docs/capturas/vitrina.jpg) Vista de vitrina: la caja abierta con el disco | ![Nota y duración](docs/capturas/nota-y-duracion.jpg) Nota del juego y tiempo para completarlo |
| ![Juegos nuevos](docs/capturas/nuevos.jpg) Juegos nuevos encontrados, a tu elección | ![Decoración de temporada](docs/capturas/temporada.jpg) Decoración de temporada (Halloween) |
| ![Animación de arranque](docs/capturas/arranque.jpg) Animación de arranque | <img src="docs/capturas/remoto-escritorio.png" width="260" alt="Estante X Remoto"> Estante X Remoto: elegir la PC desde otro equipo |
| ![Resumen del año](docs/capturas/resumen-del-anio.jpg) Resumen del año | ![Lista de deseos](docs/capturas/lista-de-deseos.jpg) Lista de deseos con precios |
| ![Partidas guardadas](docs/capturas/partidas-guardadas.jpg) Copias de las partidas guardadas | ![Diagnóstico de rendimiento](docs/capturas/diagnostico.jpg) Diagnóstico de rendimiento (F3) |
| ![Rendimiento por juego](docs/capturas/rendimiento.png) Rendimiento por juego | <img src="docs/capturas/control-remoto.png" width="260" alt="Control remoto desde el móvil"> Control remoto desde el móvil |

## Instalación

### Requisitos

| Necesario | Para qué |
|---|---|
| Python 3.10 o superior | Ejecutar Estante X |
| PyQt6 y PyQt6-WebEngine | Ventana, estantería y navegador |
| psutil y Pillow (solo Windows, incluidos en el instalador) | Seguir los juegos abiertos y tomar capturas |

| Opcional | Para qué |
|---|---|
| python-evdev | Usar el mando con el juego abierto (capturas) y en el navegador |
| spectacle | Tomar capturas en KDE Plasma (también sirven grim, gnome-screenshot o ImageMagick) |
| gpu-screen-recorder y ffmpeg | Clips de los últimos segundos y sus miniaturas; ffmpeg también guarda los tráileres de Steam |
| yt-dlp | Videos de fondo desde YouTube y otros sitios |
| python-yaml (PyYAML) | Respaldo de partidas guardadas (lee la lista de juegos de Ludusavi) |
| noto-fonts y noto-fonts-cjk | Ver la interfaz en chino, japonés, hindi y árabe |
| Sunshine | Jugar desde otro equipo con Moonlight |
| gamemode, mangohud, gamescope | Opciones de rendimiento por juego |
| retroarch y sus núcleos | Juegos de emuladores |
| Steam, Lutris, Heroic | Importar sus bibliotecas |

### Con el instalador (recomendado)

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./instalar.sh                  # con inicio automático al entrar a la sesión
./instalar.sh --sin-autoinicio # sin inicio automático
```

El instalador detecta tu sistema:

- **Arch y derivadas** (pacman): instala `python-pyqt6` y `python-pyqt6-webengine`, y ofrece los opcionales.
- **Debian, Ubuntu y derivadas** (apt): instala `python3-pyqt6` y `python3-pyqt6.qtwebengine`, y ofrece `python3-evdev`, `gamemode` y `mangohud`.
- **Otras distribuciones**: crea un entorno virtual `.venv` dentro del repositorio e instala las dependencias con pip.

Luego crea el comando `estante-x` en `~/.local/bin`, la entrada en el menú de aplicaciones y, si no usas `--sin-autoinicio`, el inicio automático.

Estante X se ejecuta desde la carpeta del repositorio: no muevas ni borres esa carpeta después de instalar. Para actualizar basta con `git pull`, o el botón **+ > Buscar actualizaciones**.

### Como paquete de Arch

El repositorio incluye un `PKGBUILD` (`estante-x-git`) que instala Estante X en `/usr/share/estante-x`:

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
makepkg -si
```

En este caso se actualiza volviendo a ejecutar `makepkg -si` o con tu ayudante de AUR.

### Paquete .deb (Debian, Ubuntu, KDE neon)

Descarga `estante-x_<versión>_all.deb` de la [página de versiones](https://github.com/ArukouFX/estante-x/releases) e instálalo:

```bash
sudo apt install ./estante-x_0.8.0_all.deb
```

Instala las dependencias de Qt del sistema y agrega al menú **Estante X** y **Estante X Remoto**. Para actualizar, instala el `.deb` de la versión nueva. Para construirlo tú mismo: `./herramientas/construir-deb.sh` (queda en `dist/`).

### Flatpak

```bash
flatpak install flathub org.kde.Sdk//6.9 com.riverbankcomputing.PyQt.BaseApp//6.9
flatpak-builder --user --install --force-clean compilado flatpak/io.github.ArukouFX.EstanteX.yml
flatpak run io.github.ArukouFX.EstanteX
```

Cada versión publicada en GitHub incluye también el archivo `EstanteX-<versión>.flatpak`, que se instala con `flatpak install --user EstanteX-<versión>.flatpak`. Dentro de Flatpak, los juegos, Steam, Lutris, Heroic, ffmpeg y las herramientas de captura se ejecutan en el sistema con `flatpak-spawn --host`, así que tienen que estar instalados en el equipo. El tiempo de juego de los títulos que se separan de su lanzador (algunos de Wine) puede medirse con menos precisión que con el paquete normal.

### Windows (sin probar)

> La versión para Windows está preparada, pero todavía no se ha probado en un equipo real. Si la pruebas, cuenta en un issue qué funciona y qué no.

Descarga `EstanteX-<versión>-Windows.exe` de la [página de versiones](https://github.com/ArukouFX/estante-x/releases) y ejecútalo. El instalador agrega **Estante X** y **Estante X Remoto** al menú Inicio y, si lo marcas, abre Estante X al iniciar sesión.

Diferencias con Linux:

- El mando se lee con XInput (mandos de Xbox y compatibles); las combinaciones con el botón central funcionan igual.
- Las capturas las toma Estante X. Los clips necesitan ffmpeg (`winget install ffmpeg`), que graba la pantalla en tramos de 5 segundos.
- Steam, Heroic y RetroArch se buscan en sus carpetas de Windows. Lutris, GameMode, MangoHud y gamescope no existen en Windows.
- Desde el código: instala Python 3.12, ejecuta `pip install PyQt6 PyQt6-WebEngine psutil Pillow` y luego `python -m estante_x --ventana`. El instalador se construye con `pyinstaller herramientas/windows/estante-x.spec` y después Inno Setup con `herramientas/windows/estante-x.iss`.

### Sin instalar

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./estante-x --ventana
```

### Desinstalar

```bash
rm -f ~/.local/bin/estante-x ~/.local/share/applications/estante-x.desktop ~/.local/share/applications/estante-x-remoto.desktop ~/.config/autostart/estante-x.desktop
rm -rf ~/.config/estante-x ~/.local/share/estante-x   # esto borra también tu catálogo, progreso y capturas
```

Con el paquete `.deb`: `sudo apt remove estante-x`. En Windows: **Configuración > Aplicaciones > Estante X > Desinstalar**.

## Primeros pasos

La primera vez se abre el **asistente de bienvenida**: idioma, tema, tamaño del texto, cómo se usa el mando e importación de juegos. Se puede repetir desde **Ajustes > Sistema**.

1. Abre Estante X. La primera vez aparece **¿Quién juega?**: elige el perfil creado con tu nombre de usuario o crea otros. Desde entonces arranca con el último perfil usado.
2. Si la estantería está vacía, pulsa **+** en la barra superior.
3. Elige **Importar > Desde Steam**, **Desde Lutris** o **Desde Heroic**. Las portadas, descripciones y géneros se descargan en segundo plano.
4. Para un juego que no está en ninguna tienda, usa **Añadir juego…**: elige el ejecutable (si es un `.exe`, el comando se completa con `wine`), una portada vertical y, si quieres, un fondo horizontal.
5. Para emuladores, usa **Importar > Carpeta de ROMs…**, elige el sistema y la carpeta. Cada sistema tiene su propio estante.
6. Elige un juego con las flechas o el mando y pulsa **Enter** o **A** para jugar.

## Manual de uso

### La estantería

Los juegos están de canto, como libros. El elegido sale del estante, gira para mostrar su portada y el fondo de la pantalla toma su arte. Los estantes aparecen en este orden, y un juego puede estar en varios:

1. **Favoritos**
2. **Jugados recientemente**
3. **En curso**
4. **Pendientes**
5. Tus **categorías** (incluye un estante por sistema de emulador)
6. **Todos**

Debajo aparece la ficha del juego: estado, origen, géneros, logros obtenidos, descripción, tu nota, tiempo jugado, última vez que lo abriste y, si lo anotaste, cuánto se tarda en completarlo y qué porcentaje llevas.

### Vistas: estantería, cuadrícula y lista

La biblioteca se puede ver de tres formas, desde **Ajustes > Apariencia > Vista de la biblioteca** o **Menú rápido > Vista**:

- **Estantería 3D**: la vista de siempre, con los juegos de canto.
- **Cuadrícula**: una fila de portadas por estante, como en las consolas. Arriba y abajo cambian de estante.
- **Lista**: los estantes como pestañas y cada juego en una fila con origen, tiempo jugado, última partida y estado. Arriba y abajo recorren los juegos; izquierda y derecha cambian de estante.

La vista es de cada perfil.

### Ficha del juego

Pulsa **Y** sobre un juego (o **Opciones > Ficha del juego**) para ver todo junto: portada, estado, géneros y categorías, descripción, tu nota, tiempo total y de los últimos 30 días, número de sesiones, sesión más larga, primera y última partida, logros del juego, capturas y copias de partidas guardadas. Desde la ficha se juega (**A**), se marca como favorito (**X**), se abren las opciones (**Y**), el editor, las capturas y los logros.

### Búsqueda y filtros

La búsqueda no distingue mayúsculas ni tildes, acepta las palabras en cualquier orden y reconoce iniciales: `gtav` encuentra *Grand Theft Auto V*. El botón de filtros de la barra (o **Menú rápido > Filtros**) limita la biblioteca por plataforma, estado, categoría, favoritos o juegos que funcionan bien en Linux. Los filtros activos se muestran arriba a la izquierda, con un botón para quitarlos.

### Ajustes y editor de juegos

**Ajustes** se abre dentro de Estante X y se maneja con el mando: arriba y abajo recorren las opciones, izquierda y derecha cambian el valor, **A** activa o abre el teclado en pantalla, **X** elige un archivo o una carpeta, **LB/RB** cambian de sección y **B** vuelve. Los cambios se aplican al momento. Las secciones son Apariencia, Accesibilidad, Sonido, Mando, Clips, Guardados, Cuentas y Sistema.

**Añadir juego…** y **Editar…** usan la misma pantalla, con las secciones General, Imágenes y video, Rendimiento, Partidas guardadas y Quitar.

### Temas

Hay seis temas incluidos: **Biblioteca de madera**, **Neón**, **Minimalista**, **Consola moderna**, **Retro arcade** (con líneas de televisor y sonidos de 8 bits) y **Claro**. En **Ajustes > Apariencia > Crear o editar temas…** se crea un tema propio a partir del que está en uso: se eligen la estantería, el color de acento, el segundo color, el color de fondo y la tipografía. El editor se abre a un lado para ver los cambios en la estantería al momento. Los temas propios se guardan como archivos `.json` en `~/.config/estante-x/temas/` y se pueden copiar a otro equipo.

Con **Color de acento tomado de la portada del juego elegido**, el acento cambia según la portada de cada juego.

### Accesibilidad

En **Ajustes > Accesibilidad**: tamaño del texto (pequeño, normal, grande o muy grande), alto contraste y reducir animaciones (sin giros de las cajas, polvo ni transiciones largas).

### Puntero del mando

En el navegador y en las ventanas de Estante X, el mando maneja un puntero:

| Mando | Acción |
|---|---|
| Stick izquierdo | Mover el puntero |
| A | Clic (mantenido, arrastra) |
| Stick derecho | Desplazar la página |
| LT mantenido | Puntero lento, para apuntar con precisión |
| B | Atrás o cerrar la ventana |

El puntero se acerca solo a los enlaces y botones cercanos. La velocidad, la zona muerta de los sticks, la dirección del desplazamiento, el acercamiento y la vibración se cambian en **Ajustes > Mando**. La cruceta sigue recorriendo los enlaces como antes.

### Notificaciones

Los avisos y logros quedan guardados en **Menú rápido > Notificaciones**, por si se pasaron mientras no mirabas.

### Perfiles

Cada perfil tiene sus favoritos, estados, tiempo jugado, logros, niveles, retos, notas, apariencia (tema, ambiente, sonido, escala) e idioma. El catálogo de juegos y las capturas son compartidos.

- **La primera vez** que abres esta versión aparece **¿Quién juega?** con avatares grandes. Tus datos anteriores pasan al primer perfil, con tu nombre de usuario.
- **Después** arranca directamente con el último perfil usado. Si ese perfil tiene PIN, lo pide al arrancar.
- **Cambiar de perfil**: el avatar de la barra superior o **Menú rápido > Cambiar de perfil**.
- **Crear, editar o borrar**: en **¿Quién juega?**, la tarjeta **Nuevo perfil**; con **Y** (o clic derecho) sobre un perfil se edita su nombre, color y PIN, o se borra.
- **PIN**: opcional, de 4 a 6 números, se escribe con el mando en el teclado numérico o con el teclado físico. Se guarda cifrado (PBKDF2), nunca en texto plano.

### Vitrina

Pulsa **V**, **R3** o **Opciones > Ver en vitrina**. El juego sale de la estantería en grande, la caja se abre y el disco, con la portada impresa, gira junto al librillo con tu tiempo, logros, duración estimada y nota. **←/→** cambia de juego sin salir, **X** abre o cierra la caja, **A** juega y **B** vuelve.

### Notas, duración y videos de fondo

En **Opciones** del juego:

- **Añadir nota**: un recordatorio corto, como dónde te quedaste. Se escribe con el teclado en pantalla o el físico. Es personal de cada perfil.
- **Tiempo para completarlo**: escribe las horas (por ejemplo `25` o `25-60`), consúltalas en **IGDB** si cargaste credenciales en Ajustes > Cuentas, o abre la búsqueda de **HowLongToBeat** en el navegador integrado.
- **Video de fondo**: tras unos segundos en un juego, su video se reproduce sin sonido detrás de la estantería. Puede ser el **tráiler de Steam** (se guarda una copia local de 90 segundos con ffmpeg), un **enlace** (archivo directo, o YouTube y otros sitios con yt-dlp) o un **archivo** de tu equipo. Se desactiva en Ajustes > Apariencia. Los videos descargados van a `~/.local/share/estante-x/videos/`.

### Juegos nuevos

Al iniciar y cada media hora, Estante X revisa Steam, Lutris, Heroic y las carpetas de ROMs que importaste antes. Si encuentra juegos instalados que no están en la estantería, el botón **+** muestra cuántos y aparece **Juegos nuevos encontrados**: cada uno se **agrega** o se **ignora** (no vuelve a aparecer), o se agregan todos. Nada se agrega sin tu confirmación. Se desactiva en Ajustes > Sistema.

### La barra superior

Flota sobre la estantería y se oculta sola tras unos segundos. Reaparece al acercar el ratón al borde superior o al usar el mando. De izquierda a derecha:

- **Biblioteca / Navegador**: cambia entre la estantería y el navegador integrado.
- **Buscar juego**: filtra la estantería mientras escribes.
- **+**: añadir juego, importar, copia de seguridad y buscar actualizaciones.
- **Nivel**: tu nivel y la experiencia hacia el siguiente. Abre los logros.
- **Estadísticas**, **teclado en pantalla**, estado del **mando**, **control remoto** (si está activo) y **red**.
- **Reloj**, **perfil**, **Ajustes** y **Energía** (suspender, reiniciar, apagar, salir al escritorio). Reiniciar y apagar piden una segunda pulsación para confirmar.

En modo navegador, la misma barra muestra atrás, adelante, recargar, la dirección y las pestañas.

### Al jugar

1. La caja sale volando hacia la pantalla y aparece una pantalla de carga con el arte del juego.
2. Estante X sigue el proceso del juego:
   - Steam: por su número de juego.
   - Lutris: por `lutris-wrapper`.
   - Heroic: por la carpeta de instalación.
   - Los demás: por el grupo de procesos que crean, Wine incluido.
3. Cuando la ventana del juego toma el foco, Estante X se oculta. Si nada toma el foco, se oculta igual a los 45 segundos.
4. Al cerrar el juego, Estante X vuelve solo, registra la sesión, suma el tiempo y revisa los logros.

Si el juego no aparece en 3 minutos, la carga se cancela y Estante X queda visible. Puedes cancelar la espera con **Esc** o **B**. Mientras está oculto, el icono de la bandeja del sistema permite volver a mostrarlo.

### Estados, logros y niveles

Cada juego puede estar **pendiente**, **en curso**, **completado** o **abandonado** (menú del juego > Estado). Un juego sin estado o pendiente pasa solo a «en curso» la primera vez que lo juegas.

**Logros por juego (9 en cada uno)**

| Logro | Cómo se consigue | XP |
|---|---|---|
| Primer paso | Jugarlo por primera vez desde Estante X | 10 |
| Calentando motores | 1 hora de juego | 15 |
| Dedicación | 10 horas | 40 |
| Veterano | 50 horas | 100 |
| El regreso | Volver tras 14 días o más sin jugarlo | 25 |
| Constancia | Jugarlo 3 días seguidos | 30 |
| Misión cumplida | Marcarlo como completado | 100 |
| Rescate del olvido | Completar un juego que estaba pendiente o abandonado | 50 |
| Fotógrafo | 5 capturas del juego | 15 |

**Logros generales (14)**

| Logro | Cómo se consigue | XP |
|---|---|---|
| Coleccionista, Gran colección, Biblioteca viviente | 10, 25 y 50 juegos en la estantería | 20, 40, 80 |
| Explorador, Trotamundos | Jugar 5 y 15 juegos distintos | 30, 80 |
| Semana perfecta, Imparable | Jugar 7 y 30 días seguidos | 70, 250 |
| Cazador de finales, Completista | Completar 3 y 10 juegos | 80, 200 |
| Maratón | Una sesión de 3 horas seguidas | 40 |
| Noctámbulo | Terminar una sesión entre las 2 y las 5 | 15 |
| Madrugador | Empezar a jugar entre las 6 y las 8 | 15 |
| Museo personal | 25 capturas en total | 40 |
| Cien horas | 100 horas entre todos los juegos | 120 |

La experiencia sube tu nivel: el nivel 2 pide 100 XP, el 3 pide 250 y cada nivel siguiente pide un poco más.

### Logros de Steam y RetroAchievements

En **Ajustes > Cuentas**:

- **Steam**: tu clave de la API web (se crea en steamcommunity.com/dev/apikey) y tu SteamID; si lo dejas vacío se toma del último usuario que inició sesión en Steam en la PC. Tu perfil de Steam debe tener los detalles de juego como públicos.
- **RetroAchievements**: tu usuario y la clave de la API web (en retroachievements.org, en la configuración de tu cuenta). Se buscan por el nombre del juego de las ROMs importadas.

Con eso, **Logros del juego** muestra también los logros reales de la tienda, con icono y fecha. Las respuestas se guardan seis horas para no consultar las APIs en cada visita.

### Retos semanales

Cada lunes aparecen tres retos nuevos con experiencia extra, elegidos según tu biblioteca: jugar a tus pendientes, volver a un juego olvidado, una sesión larga en uno en curso, completar un juego, jugar varios juegos o varios días, o guardar capturas y clips. El botón con la bandera en la barra muestra cuántos llevas.

### Ruleta

¿No sabes a qué jugar? El botón del dado (o la tecla **R**) hace girar la estantería de pendientes, o la de todos si no tienes pendientes, y se detiene en un juego al azar. Puedes jugarlo o girar otra vez.

### Estadísticas

Tiempo total, últimos 7 días, racha actual y mejor racha, juegos completados, gráfico de los últimos 14 días, los cinco juegos más jugados y el reparto por estado. Solo cuentan las sesiones jugadas desde Estante X.

### Capturas

Con `python-evdev` instalado, Estante X lee el mando aunque el juego esté abierto. Elige la combinación en **Ajustes > Mando**:

- Botón Compartir (mandos Xbox Series)
- Vista + RB
- Vista + LB
- Guía + A

La captura se toma con Spectacle (o la herramienta que haya), suena un obturador y se guarda en la galería del juego que está abierto. La galería (botón **Capturas** de la ficha o tecla **C**) muestra tus capturas y las de Steam enmarcadas según el tema. Desde el visor puedes:

- **Usar como fondo** (X): pone esa captura como fondo del juego.
- **Abrir carpeta**: abre la carpeta de las capturas.
- **Eliminar** (Y): pide una segunda pulsación para confirmar.

### Clips

Con `gpu-screen-recorder` instalado, mientras juegas se guardan en memoria los últimos 30 segundos (la duración se cambia en Ajustes > Clips). Al pulsar la combinación de clip (por defecto Vista + LB) ese tramo se guarda como video en la galería del juego. La grabación usa la tarjeta de video y casi no afecta al rendimiento.

Para no llenar el disco:

- Los clips se borran solos a los 30 días.
- Si los clips superan 10 GB en total, se borran primero los más antiguos.
- Ambos valores se cambian en Ajustes > Clips. Los clips marcados con **Conservar siempre** nunca se borran.
- **Subir a YouTube** abre la página de subida de YouTube en el navegador integrado con tu cuenta; al pulsar «Seleccionar archivos» el clip se adjunta solo. Después, **Ya lo subí: borrar copia** libera el espacio.

La subida se hace por el navegador y no por la API de YouTube porque Google bloquea como privados, sin posibilidad de apelar, los videos que se suben con proyectos de API no auditados.

### Jugar desde otro equipo (streaming)

> No disponible en la versión 1.0: vuelve en una actualización futura.

Estante X se integra con **Sunshine**, que transmite la PC, y **Moonlight**, que la recibe en una laptop, un móvil o un televisor:

1. En la PC: `./herramientas/instalar-streaming.sh`. Instala Sunshine desde el AUR, le da el permiso de captura, lo deja como servicio, activa el descubrimiento en la red y el encendido a distancia (Wake-on-LAN), y ofrece gpu-screen-recorder para los clips.
2. Abre `https://localhost:47990` y crea el usuario de Sunshine. El script también abre los puertos en el cortafuegos (ufw o firewalld) y muestra la IP de la PC.
3. En Estante X: Ajustes > Streaming > **Enviar biblioteca a Sunshine ahora**. Si dejas activada la opción automática, la lista se actualiza sola cuando cambia tu catálogo.
4. En la laptop con Debian, Ubuntu o KDE neon: `./herramientas/instalar-moonlight-debian.sh AA:BB:CC:DD:EE:FF`, con la MAC que muestra Ajustes > Streaming. Instala Moonlight y un acceso directo para encender la PC.
5. Abre Moonlight, elige la PC y escribe en Sunshine el PIN que te muestra.

En Moonlight aparecen **Estante X** y cada juego con su portada. Al elegir un juego, Estante X lo abre en la PC (con seguimiento de tiempo, logros y clips) y Sunshine lo transmite. Sin monitor conectado, la captura necesita una salida de video activa: usa un adaptador HDMI «dummy» o una pantalla virtual.

### Rendimiento por juego

Menú del juego > **Rendimiento…**:

- GameMode
- MangoHud
- Gamescope, con sus opciones (por ejemplo `-W 2560 -H 1440 -r 144`)
- Variables de entorno, una por línea
- Argumentos extra

Dónde se aplican depende del origen del juego:

- **Juegos propios y emuladores**: se aplican al lanzarlos.
- **Steam**: los argumentos se envían desde Estante X, pero el resto lo aplica Steam. El diálogo genera la línea para pegar en Propiedades > Opciones de lanzamiento.
- **Lutris y Heroic**: tienen su propia configuración; actívalas allí.

### Navegador integrado

Pestañas, historial y sesiones guardadas (seguirás conectado a tus sitios). Las descargas van a `~/Descargas`. Con el mando:

- Arriba y abajo desplazan la página.
- Izquierda y derecha recorren los enlaces.
- A abre el enlace elegido y B vuelve atrás.
- LB y RB cambian de pestaña.
- Y abre el teclado en pantalla.

### Teclado en pantalla

Sirve para buscar juegos, escribir direcciones y rellenar campos de páginas web. Se abre:

- Con el botón de teclado de la barra o con **L3**.
- Solo, cuando entras con el mando en un campo de texto de una página.

Controles:

- A escribe la tecla marcada, B borra, X pone un espacio e Y activa las mayúsculas.
- La tecla ´ acentúa la vocal siguiente.
- Menú acepta y Vista cierra.
- En ruso y árabe, una tecla cambia entre ese alfabeto y el latino.

También puedes escribir con el teclado físico.

### Control remoto

> No disponible en la versión 1.0: vuelve en una actualización futura.

1. Actívalo en **Ajustes > Control remoto**. Se genera un PIN de 6 dígitos.
2. En el móvil o la laptop, conectados a la misma red, abre la dirección que aparece allí (por ejemplo `http://<IP de tu PC>:8765`).
3. Escribe el PIN.

También puedes escanear el **código QR** que aparece en menú rápido > Control remoto.

Desde allí puedes:

- Buscar y filtrar tu biblioteca y abrir juegos.
- Tomar capturas y clips del juego en curso, o cerrarlo.
- Mostrar Estante X, y suspender o apagar la PC.

Las acciones delicadas piden una segunda pulsación. Con «Añadir a pantalla de inicio» en el navegador del móvil queda como una aplicación. Tras 5 intentos fallidos, el PIN se bloquea un minuto. **Cambiar PIN** desconecta los dispositivos que ya habían entrado. Pensado solo para la red de casa: no lo expongas a internet.

#### Aplicaciones del control remoto

Además del navegador, hay aplicaciones que encuentran solas las PC de la casa con el control remoto activo:

- **Android**: instala `EstanteX-Remoto.apk` de la [página de versiones](https://github.com/ArukouFX/estante-x/releases) (Android 7 o superior; hay que permitir la instalación de aplicaciones de origen desconocido).
- **Linux y Windows**: **Estante X Remoto** viene con Estante X, en el menú de aplicaciones o con `estante-x --remoto`. Sirve, por ejemplo, para manejar la PC del salón desde la laptop.

Si encuentra una sola PC, se conecta directamente; si hay varias, eliges de la lista o escribes la dirección. La próxima vez vuelve a la última usada. El PIN se pide una sola vez por dispositivo. **Esc** (o Atrás en Android) vuelve a la lista. Para encontrar la PC se usa el puerto **8764/UDP**: si no aparece, permítelo en el cortafuegos de la PC.

#### Galería y avisos en el móvil

La página del control remoto y sus aplicaciones tienen una pestaña **Galería** con las últimas capturas y clips de todos los juegos: se ven en el móvil y se pueden descargar. Además, el móvil recibe los avisos de la PC (logros, bajadas de precio, tiempo de juego, descargas terminadas). Las aplicaciones de Android y de escritorio los muestran como notificaciones del sistema mientras están abiertas.

### Estantes automáticos

Además de Favoritos, En curso, Pendientes y tus categorías, Estante X arma estantes que se llenan solos:

- **Casi terminados**: llevas al menos el 70 % del tiempo estimado para completarlos.
- **Para una tarde**: se terminan en menos de 5 horas.
- **Sin estrenar**: nunca los abriste desde Estante X.
- **Hace mucho que no juegas**: en curso, pero sin jugar desde hace más de 60 días.
- **Funcionan bien en Linux**: nativos o con calificación Oro o Platino en ProtonDB.

Un estante aparece cuando tiene al menos dos juegos. Se eligen en **Ajustes > Apariencia > Estantes automáticos**.

### Compatibilidad con Linux (ProtonDB)

En Linux, la ficha de cada juego de Steam muestra si tiene versión nativa o su calificación en ProtonDB (Platino, Oro, Plata, Bronce o No funciona), según los informes de la comunidad. Se revisa una vez al día y, si la calificación cambia, recibes un aviso. Se desactiva en **Ajustes > Sistema**.

### Resumen del año

**Menú rápido > Resumen del año** muestra tus horas, días con partidas, juegos distintos y nuevos, lo más jugado, el tiempo mes a mes y por día de la semana, tu franja horaria favorita, la sesión más larga, la mejor racha, logros, juegos completados y capturas, con la comparación con el año anterior. Con las flechas o los botones de arriba se cambia de año. Desde mediados de diciembre aparece un aviso cuando el resumen está listo.

### Partidas guardadas

Antes y después de cada partida, Estante X copia las partidas guardadas del juego en un archivo `.zip`, solo si algo cambió, y conserva las últimas 10 copias (se cambia en **Ajustes > Guardados**). Desde el menú del juego, **Partidas guardadas** muestra las copias, permite hacer una al momento y restaurar cualquiera; al restaurar, primero se copia el estado actual.

Dónde guarda cada juego sale de la lista pública de [Ludusavi](https://github.com/mtkennerly/ludusavi-manifest), que se descarga una vez por semana y necesita PyYAML (`python-yaml`). Funciona con juegos nativos y con juegos de Windows dentro de Proton, Wine o Heroic. Si un juego no aparece, indica su carpeta en **Editar > Partidas guardadas**.

### Límites de tiempo

Cada perfil puede tener un límite de minutos por día (distinto entre semana y el fin de semana) y un horario permitido. Se configura al editar el perfil, en **Límites de tiempo…**, y pide un **PIN de control** que se crea la primera vez y es distinto del PIN de los perfiles.

Estante X avisa 10 minutos y 1 minuto antes. Al terminar el tiempo, según lo elegido, solo avisa o cierra el juego un minuto después. Con el tiempo agotado no se abren juegos desde Estante X, salvo que alguien escriba el PIN de control para dar 30 minutos más. Es un límite para la casa, no un bloqueo de seguridad: cuenta los juegos abiertos desde Estante X (y desde los equipos sincronizados).

### Lista de deseos

**Menú rápido > Lista de deseos** guarda los juegos que quieres comprar. Con **Añadir juego…** se busca por nombre en Steam (y en CheapShark si no está en Steam). Estante X revisa los precios cada 6 horas y avisa cuando uno baja, también en el móvil. Los precios de Steam están en la moneda de tu región; los de CheapShark, en dólares. **Ver en la tienda** abre la página en el navegador integrado.

### Estado en Discord

Con Discord abierto en la PC, tu estado puede mostrar el juego que abriste desde Estante X y desde cuándo juegas. Hace falta crear una vez una aplicación en [discord.com/developers/applications](https://discord.com/developers/applications) (su nombre es el que aparece en «Jugando a…», por ejemplo Estante X) y copiar su «Application ID» en **Ajustes > Cuentas**.

### Sincronización entre equipos

> No disponible en la versión 1.0: vuelve en una actualización futura.

Con la PC y la laptop, por ejemplo, actívala en **Ajustes > Sincronización** en cada equipo con el mismo código (el botón **Generar** crea uno). Se comparten los perfiles (con su PIN), sus ajustes de apariencia, favoritos, estados, notas, tiempo jugado, logros y nivel; cada equipo conserva su propio catálogo, y los juegos se reconocen por su id de Steam o por su nombre. Se sincroniza al iniciar, al cerrar un juego y cada 5 minutos, o con **+ > Sincronizar ahora**.

Si los dos equipos tienen un perfil con el mismo nombre, se unen en uno. En favoritos, estados, notas y ajustes gana el cambio más reciente; las sesiones y los logros se suman sin repetirse. Usa el puerto del control remoto (8765/TCP por omisión) y el 8764/UDP; cada intercambio va firmado con el código.

### Modo consola

Para que el equipo arranque directo en Estante X, sin escritorio:

```bash
./herramientas/sesion-consola.sh            # agrega la sesión «Estante X (modo consola)»
./herramientas/sesion-consola.sh --quitar   # la quita
```

En la pantalla de inicio de sesión elige **Estante X (modo consola)**. Usa gamescope si está instalado y, si no, KWin. Estante X ocupa toda la pantalla, y Steam y los juegos se abren dentro de la misma sesión. **Energía > Cerrar sesión** vuelve a la pantalla de inicio. Para que arranque solo, activa el inicio de sesión automático con esa sesión en la configuración de la pantalla de inicio de sesión (SDDM en KDE).

### Rendimiento y modo ligero

Si la estantería no se mueve con fluidez:

1. Pulsa **F3** (o **+ > Medir el rendimiento**): se muestran los cuadros por segundo, el peor cuadro, cuántas cajas se dibujan y si Chromium usa la tarjeta gráfica. Muévete un rato por la estantería y vuelve a pulsar F3: se guarda un informe en `~/.local/share/estante-x/diagnostico.txt`.
2. Si dice «Tarjeta gráfica: no», Chromium está dibujando con el procesador. Estante X activa entonces el **modo ligero** (sin desenfoques, brillos, sombras ni videos de fondo). Revisa también que esté marcada **Ajustes > Sistema > Usar la tarjeta gráfica aunque Chromium la tenga en su lista de bloqueo**.
3. El modo ligero también se puede forzar en **Ajustes > Sistema > Modo ligero > Siempre**.

Estante X dibuja solo las cajas cercanas a la cámara, así que el tamaño de la biblioteca casi no influye.

### Idiomas

Estante X usa el idioma del sistema si está entre los disponibles: español, English, 中文（普通话）, हिन्दी, العربية, Français, Português (Brasil), 日本語 y Русский. Se cambia en **Ajustes > Apariencia > Idioma** y es de cada perfil, así que cada persona de la casa puede tener el suyo. Al cambiarlo, la interfaz se recarga al instante.

- En árabe la interfaz se lee de derecha a izquierda.
- El teclado en pantalla tiene alfabeto cirílico en ruso y árabe en árabe, además del latino. Para chino, japonés e hindi usa el teclado físico con tu método de entrada.
- Las fechas, horas y números siguen las convenciones de cada idioma, y las descripciones de Steam se descargan en ese idioma cuando Steam lo ofrece.
- El control remoto del móvil usa el mismo idioma que el perfil activo.
- Para ver bien chino, japonés, hindi y árabe hacen falta sus fuentes; el instalador ofrece `noto-fonts` y `noto-fonts-cjk`.

> Las traducciones son automáticas y pueden tener errores. Si hablas alguno de estos idiomas, tus correcciones son bienvenidas: [cómo traducir](#cómo-traducir).

### Apariencia y sonido

- **Temas**: biblioteca de madera, neón y minimalista.
- **Ambiente**: según la hora (día de 7 a 17, atardecer de 17 a 20 y noche el resto) o fijo.
- **Escala de la interfaz**: de 70 % a 160 %, útil en un televisor.
- **Animación de arranque**: el logo aparece entre dos haces de luz con los colores del tema; se salta con cualquier botón.
- **Decoración de temporada**: Navidad (guirnaldas en los estantes y nieve), Año nuevo (fuegos artificiales), Carnaval (confeti y banderines), Halloween (hojas secas y telarañas) y primavera del hemisferio sur (pétalos). Se activa sola según la fecha.
- **Sonido**: efectos al moverse y al jugar. La música ambiente se genera sola o reproduce una carpeta tuya (mp3, ogg, opus, flac, wav, m4a); la tecla **M** la activa o la silencia.

### Copias de seguridad

**+ > Copia de seguridad > Crear copia** guarda un `.zip` en tu carpeta personal con catálogo, perfiles, ajustes, progreso y capturas. Las copias anteriores a los perfiles se convierten al restaurarlas. **Restaurar copia…** lo recupera; antes guarda lo actual en `~/.config/estante-x/antes-de-restaurar`.

### Si venías de mi-launcher

El primer arranque copia el catálogo, los ajustes, el arte descargado y la sesión del navegador desde `~/.config/mi-launcher` y `~/.local/share/mi-launcher`. Las carpetas viejas quedan intactas; bórralas cuando compruebes que todo está bien.

## Controles

| Teclado | Mando (Xbox) | Acción |
|---|---|---|
| ← → | Cruceta o palanca | Recorrer el estante |
| ↑ ↓, Re Pág / Av Pág | LB / RB | Cambiar de estante |
| Enter | A | Jugar |
| Esc | B | Volver, cancelar la carga |
| F | X | Favorito |
| Menú, O, clic derecho | | Opciones del juego |
| | Y | Ficha del juego |
| C | | Capturas y clips del juego |
| V | R3 | Vitrina |
| R | | Ruleta |
| Tab | Vista | Biblioteca o navegador |
| | Menú o Guía | Menú rápido |
| | L3 | Teclado en pantalla |
| M | | Música sí/no |
| F1 / F2 | | Biblioteca / navegador |
| Ctrl F / Ctrl L | | Buscar juego / barra de direcciones |
| Ctrl T / Ctrl W / F5 | | Pestaña nueva / cerrar pestaña / recargar |
| F11 / Ctrl Q | | Pantalla completa / cerrar |

## Dónde se guardan tus datos

| Qué | Dónde |
|---|---|
| Catálogo compartido | `~/.config/estante-x/juegos.json` |
| Ajustes generales | `~/.config/estante-x/config.json` |
| Lista de perfiles | `~/.config/estante-x/perfiles.json` |
| Temas propios | `~/.config/estante-x/temas/` |
| Datos de cada perfil (favoritos, tiempo, notas, sesiones, logros, apariencia, idioma) | `~/.config/estante-x/perfiles/<id>/` |
| Videos de fondo | `~/.local/share/estante-x/videos/` |
| Traducciones de la interfaz | `estante_x/idiomas/textos.tsv` (en el código) |
| Respuestas guardadas de Steam, RetroAchievements e IGDB | `~/.local/share/estante-x/cache/` |
| Capturas | `~/.local/share/estante-x/capturas/<id del juego>/` |
| Arte descargado | `~/.local/share/estante-x/arte/` |
| Sesión del navegador | `~/.local/share/estante-x/web/` |
| Copias de partidas guardadas | `~/.local/share/estante-x/guardados/<id del juego>/` |
| Lista de deseos de cada perfil | `~/.config/estante-x/perfiles/<id>/deseos.json` |
| Informe de rendimiento (F3) | `~/.local/share/estante-x/diagnostico.txt` |

Todos son archivos JSON legibles; puedes editarlos con Estante X cerrado.

En Windows, `~/.config/estante-x` es `%APPDATA%\estante-x` y `~/.local/share/estante-x` es `%LOCALAPPDATA%\estante-x`.

## Cómo modificar Estante X

### Cómo está hecho

Estante X es una aplicación de **Python con PyQt6**. La interfaz (estantería, barra, menús, vistas y teclado) es una página web local que se dibuja con Qt WebEngine. Python se encarga del sistema: lanzar juegos, seguir procesos, leer el mando, tomar capturas, descargar arte y guardar datos. Ambas partes se comunican con **QWebChannel**.

```
estante_x/
  app.py            punto de entrada (python -m estante_x)
  ventana.py        ventana principal; clase Puente con todo lo que la web puede pedir a Python
  rutas.py          rutas, versión, ajustes por defecto y migración desde mi-launcher
  perfiles.py       perfiles, PIN y datos personales de cada uno
  idiomas.py        idioma elegido, tr() y catálogo para la interfaz web
  idiomas/textos.tsv  tabla de traducciones
  externos.py       logros de Steam y RetroAchievements, IGDB y videos de fondo
  nuevos.py         detección de juegos nuevos
  importadores.py   Steam, Lutris, Heroic y carpetas de ROMs (tabla SISTEMAS)
  arte.py           cola de descargas: datos de Steam, portadas de Heroic y libretro
  partidas.py       comando final con rendimiento, y clase Partida que sigue el proceso
  progreso.py       sesiones, logros (LOGROS_JUEGO y LOGROS_GENERALES), niveles y estadísticas
  mando.py          lectura del mando por evdev (Linux) o XInput (Windows) y capturas de pantalla
  clips.py          clips con gpu-screen-recorder (Linux) o ffmpeg por tramos (Windows), limpieza y límite de espacio
  streaming.py      integración con Sunshine y datos de Wake-on-LAN
  qr.py             generador propio de códigos QR
  remoto.py         servidor HTTP del control remoto
  cliente.py        aplicación Estante X Remoto (estante-x --remoto)
  plataforma.py     diferencias entre sistemas: carpetas, procesos, apertura de archivos y comandos de instalación
  complementos.py   funciones de la 0.9 unidas a la ventana (avisos, límites, deseos, sincronización...)
  guardados.py      respaldo de partidas guardadas con la lista de Ludusavi
  sincro.py         sincronización entre equipos (exportar, fusionar y firmar)
  limites.py        límites de tiempo por perfil y PIN de control
  resumen.py        resumen del año
  deseos.py         lista de deseos: búsqueda y precios (Steam y CheapShark)
  compat.py         compatibilidad con Linux (Steam y ProtonDB)
  discord.py        estado en Discord por su canal local
  navegador.py      navegador integrado sin barra propia
  dialogos.py       diálogos de Qt: juego, ajustes y ROMs
  web/
    estanteria.html estructura de la página
    estanteria.css  estilos, temas y ambiente
    estanteria.js   escena 3D, ficha, sonido y música
    interfaz.js     barra, menús, vistas, teclado, avisos y entrada unificada
    extras.js       perfiles, vitrina, videos de fondo, juegos nuevos, arranque y temporadas
    idioma.js       T(), formatos de fecha y número, y traducción de los textos fijos
    iconos.js       iconos SVG
    complementos.js vistas del resumen, partidas guardadas y lista de deseos
    diagnostico.js  medición de rendimiento (F3) y modo ligero
    remoto.html     página del móvil
herramientas/       streaming, paquete .deb, APK, instalador de Windows (windows/) y textos.py para las traducciones
android/            aplicación del control remoto para Android (Java, sin dependencias)
tests/              pruebas automáticas
.github/workflows/  pruebas en cada cambio y publicación de versiones
```

### Ejecutar en modo desarrollo

```bash
ESTANTEX_DEBUG=1 ./estante-x --ventana
```

- `--ventana` abre en una ventana en lugar de pantalla completa.
- `ESTANTEX_DEBUG=1` muestra en la terminal todos los mensajes de la consola de la interfaz (los errores se muestran siempre).
- Para no tocar tu biblioteca real, usa una carpeta personal de prueba: `HOME=/tmp/prueba ./estante-x --ventana`.
- Los cambios en `web/` se ven al reiniciar Estante X.
- Pruebas: `QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v`. GitHub las ejecuta en cada cambio.
- Versiones: al subir una etiqueta (`git tag v0.8.0 && git push --tags`), GitHub construye los paquetes de Arch y Debian, el instalador de Windows y el APK de Android, y publica la versión con sus notas del CHANGELOG.
- APK de Android sin GitHub: `./herramientas/construir-apk.sh` (necesita Java 17 y el SDK de Android en `ANDROID_HOME`; el script te pide aceptar las licencias del SDK).

### Comunicación entre Python y la interfaz

- **De la web a Python**: `py("nombre", args...)` llama al método del mismo nombre de la clase `Puente` en `ventana.py`. Por ejemplo, `py("jugar", id)` llama a `Puente.jugar`.
- **De Python a la web**: `self.shelf.js("EX.funcion(...)")` llama a funciones del objeto `EX` definido al final de `interfaz.js` (`EX.juegos`, `EX.ajustes`, `EX.vista`, `EX.aviso`, `EX.logros`, etc.).
- **Entrada**: teclado, ratón y mando terminan en `entrada(boton)` de `interfaz.js`. Los menús y vistas abiertos son «capas» y reciben los botones antes que la estantería.

### Recetas

**Agregar un logro.** En `progreso.py`, añade una entrada a `LOGROS_GENERALES` con `(titulo, descripcion, xp, icono, (metrica, meta))`, con los textos marcados con `N_("...")`. Si la métrica es nueva, calcúlala en `Progreso.metricas`. Para un logro por juego, añádelo a `LOGROS_JUEGO` y su condición en `Progreso.evaluar`. Los iconos disponibles están en `ICONOS_LOGRO` de `interfaz.js`. Después ejecuta `python herramientas/textos.py` y traduce los textos nuevos.

**Agregar un tema.**
1. Copia en `estanteria.css` las reglas de `body[data-tema="minimal"]`, cambia el nombre y ajusta colores (`--acento`, `--acento2`, fondo, estantes, placas y marcos de la galería).
2. Añádelo a `SettingsDialog.TEMAS` en `dialogos.py`.
3. Si quieres música propia del tema, ajusta `musica.generar()` en `estanteria.js`.

**Agregar un sistema de emulador.** Añade una entrada a `SISTEMAS` en `importadores.py`: extensiones, núcleos de RetroArch en orden de preferencia, comando de un emulador propio (con `{rom}`) y el nombre del sistema en el repositorio de miniaturas de libretro.

**Agregar un importador.**
1. Escribe en `importadores.py` una función que devuelva una lista de diccionarios con al menos `nombre`, `comando` y `origen`. Opcionalmente añade `portada`, `fondo`, `portada_url`, `fondo_url` y `seguir` (carpeta que identifica el proceso del juego).
2. Regístrala en `Ventana.do_import` (`ventana.py`) y en `menuImportar()` de `interfaz.js`.
3. Si el juego se abre a través de otro launcher, añade su caso en `tipo_juego` y `Partida.vivo` (`partidas.py`) para que Estante X sepa cuándo termina.

**Agregar una acción al menú del juego.** Añade un elemento `{ t, i, accion }` en `UI.menuJuego` (`interfaz.js`), con su texto en `T("...")`. Si necesita Python, crea un método con `@pyqtSlot` en `Puente`.

### Cómo traducir

Todos los textos están en una sola tabla, `estante_x/idiomas/textos.tsv`: una fila por texto, la primera columna en español y una columna por idioma. Se puede editar con cualquier hoja de cálculo (separada por tabuladores) o un editor de texto.

1. Corrige o completa la columna de tu idioma. Respeta las partes entre llaves, como `{nombre}` o `{n}`: se reemplazan por datos.
2. Si cambias textos en el código, ejecuta `python herramientas/textos.py`: agrega a la tabla los textos nuevos y quita los que ya no se usan.
3. Ejecuta las pruebas: comprueban que no falte ninguna traducción y que las llaves coincidan.

En el código, los textos se marcan con `tr("...")` en Python y `T("...")` en la interfaz web; los fijos del HTML llevan el atributo `data-t`. Para agregar un idioma nuevo, súmalo a `CODIGOS`, `NOMBRES` y `LOCALES` en `estante_x/idiomas.py` y agrega su columna a la tabla.

### Estilo y contribuciones

- Código y comentarios en español neutro; los textos de la interfaz pasan por la tabla de traducciones.
- Python con nombres descriptivos y sin dependencias nuevas obligatorias; si algo es opcional, que falle con un aviso claro (como `python-evdev`).
- Antes de proponer cambios, ejecuta `python -m pyflakes estante_x tests`, las pruebas y prueba con `--ventana`.
- Los cambios se proponen con un pull request que explique qué cambia y por qué, con una captura si toca la interfaz.

## Hoja de ruta

- Resolver la imagen en negro del streaming con Sunshine y Moonlight.
- Probar y pulir la versión de Windows en equipos reales.

## Solución de problemas

| Problema | Qué hacer |
|---|---|
| No arranca y menciona `QtWebEngineWidgets` | Instala PyQt6-WebEngine (`python-pyqt6-webengine` en Arch, `python3-pyqt6.qtwebengine` en Debian). |
| La combinación de captura no hace nada | Instala `python-evdev`. Comprueba que tu usuario puede leer `/dev/input/event*`: los mandos suelen estar permitidos para la sesión activa. |
| «No se pudo tomar la captura» | Instala `spectacle` (KDE) o `grim` (wlroots). |
| Estante X no vuelve solo al cerrar un juego | Ocurre cuando no reconoce el proceso del juego. Ábrelo desde la bandeja del sistema y abre un issue indicando el origen del juego. |
| Un juego de Steam no aplica GameMode o MangoHud | Copia la línea que genera el diálogo de Rendimiento en las opciones de lanzamiento de Steam. |
| Moonlight no encuentra la PC | Usa la IP real de la PC (`ip -4 addr`) con el botón + de Moonlight y revisa que el cortafuegos permita los puertos de Sunshine (`instalar-streaming.sh` los abre). |
| Moonlight muestra la imagen en negro | La PC necesita una salida de video activa: conecta un monitor, un adaptador HDMI «dummy» o una pantalla virtual. Revisa también el permiso de captura (`instalar-streaming.sh` lo da). |
| Un clip no se reproduce en la galería | Usa «Ver en el reproductor». Algunas versiones de Qt WebEngine no incluyen el códec H.264. |
| La combinación de clip no hace nada | Los clips se graban solo con un juego abierto desde Estante X y con gpu-screen-recorder instalado. |
| El control remoto no abre desde el móvil | Revisa que ambos estén en la misma red y que el cortafuegos permita el puerto elegido. |
| Olvidé el PIN de un perfil | Con Estante X cerrado, en `~/.config/estante-x/perfiles.json` deja vacíos `"pin"` y `"sal"` de ese perfil. |
| No aparecen los logros de Steam | Revisa la clave y que tu perfil de Steam muestre los detalles de juego como públicos. |
| El video de fondo no se ve | Usa archivos WebM (VP9 o AV1); algunas versiones de Qt WebEngine no incluyen H.264. El tráiler de Steam se guarda en AV1. |
| Los textos en chino, japonés, hindi o árabe se ven como cuadros | Instala `noto-fonts` y `noto-fonts-cjk` (`fonts-noto-core` y `fonts-noto-cjk` en Debian). |
| La aplicación del control remoto no encuentra la PC | Revisa que el control remoto esté activo y permite en el cortafuegos de la PC el puerto 8764/UDP y el del control remoto (8765/TCP por omisión). También puedes escribir la dirección. |
| Windows avisa de que el instalador no es de confianza | El instalador no está firmado. Pulsa **Más información > Ejecutar de todas formas**. |
| En Windows no se graban clips | Instala ffmpeg (`winget install ffmpeg`) y reinicia Estante X. |
| La estantería no se mueve con fluidez | Pulsa F3 para ver si se usa la tarjeta gráfica y sigue los pasos de [Rendimiento y modo ligero](#rendimiento-y-modo-ligero). |
| No se copian las partidas de un juego | Instala PyYAML (`python-yaml`) y, si el juego no está en la lista de Ludusavi, indica su carpeta en Editar > Partidas guardadas. |
| La sincronización no encuentra el otro equipo | Usa el mismo código en ambos y permite en el cortafuegos el puerto del control remoto (8765/TCP) y el 8764/UDP. |
| Discord no muestra el juego | Discord debe estar abierto en la misma PC (también sirve la versión Flatpak) y el ID de aplicación debe ser correcto. |
| La interfaz se ve muy chica o muy grande | Cambia la escala en Ajustes > Apariencia. |

## Licencia

Estante X se distribuye bajo la [licencia MIT](LICENSE). Puedes usarlo, modificarlo y redistribuirlo libremente, manteniendo el aviso de copyright.

El dibujo del mando del logo proviene de [SVG Repo](https://www.svgrepo.com/) («game controller gaming»).
