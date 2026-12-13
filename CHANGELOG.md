# Cambios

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
