# Cambios

## 1.0.0 · Mando en todas partes, temas y nueva interfaz
- Puntero del mando: en el navegador y en las ventanas de Estante X, el stick izquierdo mueve un puntero, A hace clic (mantenido, arrastra), el stick derecho desplaza y LT da precisión. El puntero se acerca solo a enlaces y botones, y en Wayland se dibuja dentro de la ventana. Velocidad, zona muerta, dirección del desplazamiento, acercamiento y vibración en Ajustes > Mando.
- Las ventanas de aviso y de confirmación también se manejan con el mando (A acepta, B cancela, la cruceta cambia de botón).
- Vibración del mando al abrir un juego y al ganar logros.
- Ajustes rehechos dentro de Estante X: se recorren con la cruceta, los valores cambian con izquierda y derecha y todo se aplica al momento. El editor de juegos (añadir y editar) usa la misma pantalla. Ya no se abren ventanas de escritorio.
- Temas: Consola moderna, Retro arcade (con líneas de televisor y sonidos de 8 bits) y Claro, además de Madera, Neón y Minimalista. Editor de temas propios (estantería, dos colores de acento, fondo y tipografía) con vista previa al momento; se guardan como archivos `.json` que se pueden compartir. Opción para tomar el color de acento de la portada del juego elegido.
- Vistas de la biblioteca: estantería 3D, cuadrícula de portadas y lista con todos los datos.
- Ficha completa del juego con Y: tiempo total y de los últimos 30 días, sesiones, sesión más larga, logros del juego, capturas y copias de partidas guardadas.
- Búsqueda sin tildes, con palabras en cualquier orden e iniciales (`gtav`), y filtros por plataforma, estado, categoría, favoritos y compatibilidad con Linux.
- Asistente de bienvenida: idioma, tema, tamaño del texto, uso del mando e importación de juegos.
- Accesibilidad: tamaño del texto, alto contraste y reducir animaciones.
- Historial de notificaciones en el menú rápido.
- Flatpak (`flatpak/io.github.ArukouFX.EstanteX.yml`): los juegos y programas del sistema se ejecutan en el equipo con `flatpak-spawn --host`. Cada versión publicada incluye el archivo `.flatpak`.
- El control remoto, el streaming con Sunshine y Moonlight y la sincronización entre equipos quedan ocultos hasta una actualización futura; su código se conserva. La aplicación de Android no se publica mientras tanto.
- Nuevas pruebas de ajustes, temas, puntero, búsqueda y ejecución dentro de Flatpak.
- Corrección: con el texto grande, el menú de energía (suspender, reiniciar, apagar, salir al escritorio) y otros menús quedaban fuera de la pantalla; los menús largos ahora tienen barra de desplazamiento y siguen la selección del mando. Los tamaños de texto «Pequeño» y «Muy grande» no tenían efecto.

## 0.9.0 · Fluidez, partidas guardadas, sincronización y más
- Fluidez: la estantería dibuja solo las cajas cercanas a la cámara; las capas de luz ya no usan el modo de mezcla «screen» (que obligaba a recomponer toda la escena 3D en cada cuadro), el brillo de la caja elegida suena una sola vez y la guirnalda de Navidad parpadea sin recalcular su sombra. Sin tarjeta gráfica, el peor cuadro habitual pasó de 4,5 s a 0,5 s en las pruebas.
- Diagnóstico de rendimiento con F3 (cuadros por segundo, peor cuadro, cajas dibujadas y si Chromium usa la tarjeta gráfica), con informe en `diagnostico.txt`. Modo ligero automático cuando no hay aceleración gráfica, o a mano en Ajustes > Sistema. Chromium ignora por defecto su lista de bloqueo de tarjetas gráficas.
- Estantes automáticos: Casi terminados, Para una tarde, Sin estrenar, Hace mucho que no juegas y Funcionan bien en Linux.
- Compatibilidad con Linux de los juegos de Steam: versión nativa o calificación de ProtonDB en la ficha, con aviso si cambia.
- Resumen del año: horas, juegos, meses, días de la semana, franja favorita, récords, logros y comparación con el año anterior.
- Partidas guardadas: copia antes y después de jugar (si algo cambió), las últimas copias por juego y restauración desde el menú del juego. Usa la lista de Ludusavi; funciona con juegos nativos y con Proton, Wine y Heroic.
- Límites de tiempo por perfil: minutos entre semana y el fin de semana, horario permitido, avisos y cierre opcional del juego; se cambian con un PIN de control.
- Lista de deseos con precios de Steam (en la moneda de tu región) y de CheapShark, y aviso cuando bajan.
- Estado en Discord con el juego abierto desde Estante X.
- Control remoto: galería de capturas y clips con descarga, y avisos de la PC; las aplicaciones de Android y de escritorio los muestran como notificaciones.
- Modo consola: `herramientas/sesion-consola.sh` agrega una sesión que arranca directo en Estante X con gamescope o KWin.
- Sincronización entre equipos de la casa: perfiles, apariencia, favoritos, estados, notas, tiempo jugado, logros y nivel, con un código compartido que firma cada intercambio.
- Corrección para Windows: el nombre del primer perfil ya no depende de un módulo que solo existe en Linux.
- La plataforma de las ROMs tiene su propio texto (en chino, la pestaña Sistema decía «plataforma»).

## 0.8.0 · Windows, Debian y aplicaciones del control remoto
- Debian, Ubuntu y KDE neon: paquete `.deb` (`herramientas/construir-deb.sh`) con las dependencias de Qt del sistema, y el instalador y el script de streaming reconocen apt. Los comandos de instalación que sugiere Estante X se adaptan al sistema (pacman, apt, flatpak o winget).
- Windows, preparado pero sin probar en un equipo real: mando por XInput (con el botón central), seguimiento de juegos con psutil y el registro de Steam, capturas propias, clips con ffmpeg por tramos de 5 segundos, inicio automático por el registro, carpetas en `%APPDATA%` y `%LOCALAPPDATA%`, e instalador hecho con PyInstaller e Inno Setup.
- Nueva capa `plataforma.py` que reúne lo que cambia entre sistemas: carpetas, procesos, apertura de archivos y enlaces, apagado y suspensión, y comandos de instalación.
- Aplicación Estante X Remoto para Linux y Windows (`estante-x --remoto`, con su entrada en el menú) y aplicación para Android (`EstanteX-Remoto.apk`): encuentran solas la PC con el control remoto activo, recuerdan la última y piden el PIN una sola vez.
- El control remoto responde a la búsqueda en la red por el puerto 8764/UDP.
- RetroArch se busca también en las rutas de Debian y de Windows.
- Al subir una etiqueta, GitHub publica también el paquete de Debian, el instalador de Windows y el APK de Android; las pruebas comprueban además que todo se importe en Windows.
- Nuevas pruebas de la capa de sistema, de la búsqueda del control remoto y del grabador de Windows.

## 0.7.0 · Idiomas
- Interfaz completa en 9 idiomas: español, inglés, chino mandarín, hindi, árabe, francés, portugués de Brasil, japonés y ruso. Se elige en Ajustes > Apariencia > Idioma, es de cada perfil y, si no se elige, sigue el idioma del sistema.
- Árabe de derecha a izquierda, en la interfaz y en los diálogos de Qt; los botones estándar de Qt usan sus propias traducciones.
- Fechas, horas, duraciones y números con el formato de cada idioma; las descripciones de Steam y sus logros se piden en ese idioma cuando Steam lo ofrece.
- Teclado en pantalla con alfabeto cirílico (ruso) y árabe, además del latino.
- El control remoto del móvil usa el idioma del perfil activo.
- Todos los textos en una tabla (`estante_x/idiomas/textos.tsv`) con la herramienta `herramientas/textos.py` y una prueba que comprueba que no falte ninguna traducción.
- Manual completo traducido a los 8 idiomas en `docs/`, con aviso para que hablantes nativos corrijan.
- El instalador ofrece las fuentes Noto para chino, japonés, hindi y árabe.

## 0.6.0
- Perfiles: «¿Quién juega?» con avatares grandes en el primer arranque, después el último perfil usado; PIN opcional por perfil (cifrado con PBKDF2) y cambio desde la barra o el menú rápido. Cada perfil tiene sus favoritos, estados, tiempo, logros, retos, notas y apariencia; el catálogo y las capturas son compartidos. Los datos anteriores pasan al primer perfil.
- Vista de vitrina: la caja se abre y muestra el disco girando junto al librillo del juego.
- Notas por juego.
- Tiempo para completar: horas a mano, consulta en IGDB (credenciales opcionales) o búsqueda en HowLongToBeat; la ficha muestra el porcentaje que llevas.
- Logros de Steam (API web) y RetroAchievements en la vista de logros del juego.
- Detección de juegos nuevos en Steam, Lutris, Heroic y carpetas de ROMs conocidas: tú decides si se agregan o se ignoran.
- Videos de fondo: tráiler de Steam guardado con ffmpeg, enlaces con yt-dlp o archivos propios.
- Animación de arranque con el logo y decoración de temporada (Navidad, Año nuevo, Carnaval, Halloween, primavera).
- Nueva pestaña Cuentas en Ajustes.

## 0.5.0
- Streaming con Sunshine y Moonlight: la biblioteca se envía a Sunshine con portadas; cada juego se abre en Estante X. Scripts de instalación para la PC (Arch) y la laptop (Debian, Ubuntu, KDE neon) con Wake-on-LAN.
- Clips de los últimos segundos con gpu-screen-recorder y combinación del mando; galería con videos, borrado automático por antigüedad y por espacio, clips protegidos y subida a YouTube por el navegador integrado.
- Retos semanales con experiencia extra, elegidos según la biblioteca.
- Ruleta para elegir un juego al azar entre los pendientes.
- Control remoto con código QR, guardar clip, cerrar el juego, mostrar Estante X, suspender y apagar la PC; manifiesto para añadirlo a la pantalla de inicio.
- Una sola instancia: `estante-x --jugar ID` y `estante-x --mostrar` se entregan a la ventana abierta.
- Cerrar el juego en curso desde la bandeja del sistema o el móvil.
- Generador propio de códigos QR, sin dependencias.
- Pruebas automáticas y publicación de versiones con GitHub Actions.

## 0.4.2
- Nuevo logo con un mando: barra superior, icono de la aplicación, bandeja del sistema, menú de aplicaciones y página del control remoto.

## 0.4.1
- Licencia MIT.
- Manual completo en el README: instalación, uso, guía para modificar el código y solución de problemas.
- Capturas de la interfaz en docs/capturas.
- El instalador también funciona con apt (Debian, Ubuntu) y, en otras distribuciones, con un entorno virtual.
- Casillas visibles en los diálogos y reflejo más sutil de la caja elegida.

## 0.4.0 · Estante X
- Nuevo nombre: Estante X. Migración automática de los datos de mi-launcher.
- Barra superior integrada en la interfaz, que se oculta sola y se transforma en modo navegador.
- Menús de juego, añadir, energía y menú rápido, manejables con el mando.
- Opciones de rendimiento por juego: GameMode, MangoHud, Gamescope, variables y argumentos.
- Importar desde Heroic (Epic, GOG, Amazon y juegos propios de Heroic) y carpetas de ROMs con carátulas de libretro.
- Estados de juego, 23 logros, experiencia y niveles.
- Vista de estadísticas.
- Capturas con el mando durante el juego y galería enmarcada; capturas de Steam incluidas.
- Teclado en pantalla para la estantería y el navegador.
- Control remoto desde el móvil por la red local, con PIN.
- Escala de la interfaz, copias de seguridad, botón de actualización y PKGBUILD.
- Proyecto organizado en módulos.

## 0.3.0
- Seguimiento del juego hasta que se cierra, tiempo jugado y vuelta automática.
- Temas, ambiente según la hora, sonido, datos de Steam, favoritos, recientes y categorías.

## 0.2.0
- Estantería 3D animada.

## 0.1.0
- Primer launcher con catálogo, navegador integrado e inicio automático.
