"""Ajustes y editor de juegos dentro de Estante X.

Python describe las secciones y opciones (un esquema) y la interfaz web las dibuja: se recorren con la
cruceta, se cambian con izquierda y derecha o con A, y cada cambio se aplica al momento. Así todo se
puede manejar con el mando, sin ventanas de escritorio."""

from . import clips, guardados, plataforma
from .idiomas import CODIGOS, NOMBRES, N_, tr
from .mando import COMBOS, MANDO_SISTEMA
from .partidas import herramientas, opciones_steam, tipo_juego

TEMAS_BASE = [("madera", N_("Biblioteca de madera")), ("neon", N_("Neón")), ("minimal", N_("Minimalista")),
              ("consola", N_("Consola moderna")), ("arcade", N_("Retro arcade")), ("claro", N_("Claro"))]
AMBIENTES = [("auto", N_("Según la hora del día")), ("dia", N_("Día")), ("tarde", N_("Atardecer")), ("noche", N_("Noche"))]
ESTANTES_AUTO = [("casi", N_("Casi terminados")), ("corto", N_("Para una tarde (menos de 5 horas)")),
                 ("sin_abrir", N_("Sin estrenar")), ("olvidados", N_("Hace mucho que no juegas")),
                 ("linux", N_("Funcionan bien en Linux"))]
VISTAS = [("estanteria", N_("Estantería 3D")), ("cuadricula", N_("Cuadrícula de portadas")), ("lista", N_("Lista"))]


# ---------------------------------------------------------------- constructores de opciones

def _op(lista):
    return [[k, tr(t)] for k, t in lista]


def si_no(clave, titulo, ayuda=""):
    return {"t": "bool", "clave": clave, "titulo": titulo, "ayuda": ayuda}


def opcion(clave, titulo, opciones, ayuda=""):
    return {"t": "opcion", "clave": clave, "titulo": titulo, "opciones": opciones, "ayuda": ayuda}


def numero(clave, titulo, minimo, maximo, paso=1, sufijo="", especial=None, ayuda=""):
    return {"t": "numero", "clave": clave, "titulo": titulo, "min": minimo, "max": maximo, "paso": paso,
            "sufijo": sufijo, "especial": especial or {}, "ayuda": ayuda}


def texto(clave, titulo, ayuda="", secreto=False, vacio="", elegir=None, largo=False):
    """elegir: "carpeta", "archivo", "imagen" o "video": abre el selector de archivos."""
    return {"t": "texto", "clave": clave, "titulo": titulo, "ayuda": ayuda, "secreto": secreto,
            "vacio": vacio, "elegir": elegir, "largo": largo}


def varios(clave, titulo, opciones):
    return {"t": "varios", "clave": clave, "titulo": titulo, "opciones": opciones}


def accion(ident, titulo, ayuda=""):
    return {"t": "accion", "id": ident, "titulo": titulo, "ayuda": ayuda}


def info(txt):
    return {"t": "info", "texto": txt}


# ---------------------------------------------------------------- ajustes generales

def temas_disponibles(propios):
    return _op(TEMAS_BASE) + [[t["id"], t["nombre"]] for t in propios]


def esquema(config, autoinicio, temas_propios=()):
    idiomas = [["", tr("Automático (idioma del sistema)")]] + [[c, NOMBRES[c]] for c in CODIGOS]
    combos = [[k, tr(v)] for k, v in COMBOS.items()]
    uso_clips = clips.uso() / 1024 ** 3
    ei = guardados.estado_indice()
    ayuda_mando = tr("La captura funciona también con el juego abierto y se guarda en la galería de ese juego.")
    if not (MANDO_SISTEMA or plataforma.WINDOWS):
        ayuda_mando += " " + tr("Para usarla instala python-evdev: {comando}",
                                comando=plataforma.comando_instalar("python-evdev"))
    secciones = [
        {"id": "apariencia", "titulo": tr("Apariencia"), "icono": "pincel", "items": [
            opcion("idioma", tr("Idioma"), idiomas, tr("Las traducciones son automáticas y pueden tener errores. "
                                                         "Si hablas alguno de estos idiomas, tus correcciones son "
                                                         "bienvenidas en GitHub.")),
            opcion("tema", tr("Tema"), temas_disponibles(temas_propios)),
            accion("temas", tr("Crear o editar temas…"), tr("Colores, fondo, material de la estantería y tipografía.")),
            si_no("acento_portada", tr("Color de acento tomado de la portada del juego elegido")),
            opcion("ambiente", tr("Ambiente"), _op(AMBIENTES)),
            opcion("vista", tr("Vista de la biblioteca"), _op(VISTAS)),
            numero("escala", tr("Escala de la interfaz"), 70, 160, 5, "%",
                   ayuda=tr("Usa una escala mayor si conectas la PC a un televisor.")),
            si_no("temporadas", tr("Decoración de temporada (Navidad, Carnaval, Halloween, primavera)")),
            si_no("animacion_inicio", tr("Animación de arranque con el logo")),
            si_no("videos_fondo", tr("Videos de fondo del juego elegido (sin sonido)")),
            varios("estantes_auto", tr("Estantes automáticos"), _op(ESTANTES_AUTO)),
        ]},
        {"id": "accesibilidad", "titulo": tr("Accesibilidad"), "icono": "ojo", "items": [
            opcion("tamano_texto", tr("Tamaño del texto"), [["normal", tr("Normal")], ["grande", tr("Grande")],
                                                    ["enorme", tr("Muy grande")]]),
            si_no("contraste", tr("Alto contraste"), tr("Textos más claros, fondos más oscuros y bordes marcados.")),
            si_no("menos_movimiento", tr("Reducir animaciones"),
                  tr("Quita los giros de las cajas, el polvo y las transiciones largas.")),
        ]},
        {"id": "sonido", "titulo": tr("Sonido"), "icono": "musica", "items": [
            si_no("sonidos", tr("Efectos de sonido al moverse y al jugar")),
            si_no("musica", tr("Música ambiente (tecla M para silenciar)")),
            numero("volumen", tr("Volumen de la música"), 0, 100, 5, "%"),
            texto("carpeta_musica", tr("Carpeta de música"), vacio=tr("Vacío: música generada por Estante X"),
                  elegir="carpeta"),
        ]},
        {"id": "mando", "titulo": tr("Mando"), "icono": "mando", "items": [
            si_no("ayudas_mando", tr("Mostrar las ayudas del mando")),
            opcion("combo_captura", tr("Captura de pantalla"), combos, ayuda_mando),
            opcion("combo_clip", tr("Guardar clip"), combos),
            numero("puntero_velocidad", tr("Velocidad del puntero"), 1, 10, 1,
                   ayuda=tr("En el navegador y en las ventanas de Estante X, el stick izquierdo mueve el puntero, "
                            "A hace clic (mantenido, arrastra), el stick derecho desplaza y el gatillo izquierdo "
                            "da precisión.")),
            numero("puntero_zona", tr("Zona muerta de los sticks"), 5, 40, 5, "%",
                   ayuda=tr("Súbela si el puntero se mueve solo.")),
            si_no("puntero_invertir", tr("Invertir el desplazamiento del stick derecho")),
            si_no("puntero_iman", tr("Acercar el puntero a enlaces y botones")),
            si_no("vibracion", tr("Vibración al abrir un juego y al ganar logros")),
            accion("vibrar", tr("Probar la vibración")),
        ]},
        {"id": "clips", "titulo": tr("Clips"), "icono": "video", "items": [
            si_no("clips", tr("Grabar en segundo plano mientras juegas para guardar clips")),
            numero("clips_segundos", tr("Duración del clip"), 10, 300, 10, "s"),
            numero("clips_dias", tr("Borrar clips después de"), 0, 365, 5, tr("días"), {0: tr("nunca")}),
            numero("clips_limite_gb", tr("Espacio máximo para clips"), 0, 500, 5, "GB", {0: tr("sin límite")}),
            info(tr("Ahora ocupan {gb} GB. Los clips marcados como favoritos nunca se borran solos. Desde la galería "
                    "puedes subir un clip a YouTube con tu cuenta y borrar la copia local.", gb=f"{uso_clips:.1f}")
                 + ("" if clips.comando_gsr() else " " + tr("Para grabar clips instala gpu-screen-recorder: {comando}",
                    comando=plataforma.comando_instalar("gpu-screen-recorder")))),
        ]},
        {"id": "guardados", "titulo": tr("Guardados"), "icono": "respaldo", "items": [
            si_no("guardados", tr("Copiar las partidas guardadas antes y después de jugar")),
            numero("guardados_copias", tr("Copias por juego"), 1, 100, 1),
            numero("guardados_limite_mb", tr("Tamaño máximo de una copia"), 0, 20000, 100, "MB", {0: tr("sin límite")}),
            info(tr("Juegos conocidos") + ": " + (tr("{n} (actualizado el {fecha})", n=ei["juegos"], fecha=ei["fecha"][:10])
                                                  if ei["juegos"] else tr("todavía no se descargó la lista"))),
            accion("indice", tr("Actualizar ahora la lista de juegos conocidos")),
            info(tr("Dónde guarda cada juego sale de la lista pública de Ludusavi, que se descarga una vez por semana. "
                    "Si un juego no aparece, indica su carpeta en Editar > Partidas guardadas. Las copias están en el "
                    "menú de cada juego > Partidas guardadas.")
                 + ("" if guardados.yaml_disponible() else " " + tr(
                     "Para leer la lista hace falta PyYAML: {comando}",
                     comando=plataforma.comando_instalar("python-yaml") or "pip install pyyaml"))),
        ]},
        {"id": "cuentas", "titulo": tr("Cuentas"), "icono": "trofeo", "items": [
            texto("steam_api_key", tr("Clave de Steam"), secreto=True,
                  ayuda=tr("Steam: crea tu clave en steamcommunity.com/dev/apikey. Tu perfil de Steam debe mostrar "
                           "los detalles de juego como públicos.")),
            texto("steam_id", "SteamID64", vacio=tr("Se detecta solo desde Steam si lo dejas vacío")),
            texto("ra_usuario", tr("Usuario RA")),
            texto("ra_clave", tr("Clave RA"), secreto=True,
                  ayuda=tr("RetroAchievements: tu clave está en retroachievements.org > Configuración > Clave de la "
                           "API web.")),
            texto("igdb_id", "IGDB Client ID"),
            texto("igdb_secreto", "IGDB Client Secret", secreto=True,
                  ayuda=tr("Tiempo para completar (opcional): IGDB usa credenciales gratuitas de dev.twitch.tv "
                           "(Client ID y Client Secret). Sin ellas puedes anotar las horas a mano o consultarlas en "
                           "HowLongToBeat desde el menú del juego.")),
            si_no("discord", tr("Mostrar en Discord a qué juego estás jugando")),
            texto("discord_id", tr("ID de aplicación de Discord"),
                  ayuda=tr("Crea una aplicación en discord.com/developers/applications con el nombre que quieras ver "
                           "en tu estado (por ejemplo, Estante X) y copia aquí su «Application ID». Discord debe "
                           "estar abierto en este equipo.")),
        ]},
        {"id": "sistema", "titulo": tr("Sistema"), "icono": "ajustes", "items": [
            texto("pagina_inicio", tr("Página de inicio del navegador")),
            si_no("minimizar_al_jugar", tr("Ocultar Estante X mientras juegas y volver al cerrar el juego")),
            si_no("pantalla_completa", tr("Abrir en pantalla completa")),
            {**si_no("_autoinicio", tr("Iniciar al encender la PC (al entrar a la sesión)")), "valor": autoinicio},
            si_no("detectar_nuevos", tr("Buscar juegos nuevos al iniciar y cada media hora (tú decides si se agregan)")),
            *([] if plataforma.WINDOWS else [
                si_no("protondb", tr("Mostrar la compatibilidad con Linux de los juegos de Steam (ProtonDB)"))]),
            opcion("modo_ligero", tr("Modo ligero"), [["auto", tr("Automático (si no hay aceleración gráfica)")],
                                                     ["si", tr("Siempre")], ["no", tr("Nunca")]]),
            si_no("forzar_gpu", tr("Usar la tarjeta gráfica aunque Chromium la tenga en su lista de bloqueo "
                                   "(se aplica al reiniciar)")),
            accion("diagnostico", tr("Medir el rendimiento (F3)"),
                   tr("El modo ligero quita desenfoques, brillos, sombras y videos de fondo. La medición muestra los "
                      "cuadros por segundo y si se usa la tarjeta gráfica; al cerrarla con F3 se guarda un informe en "
                      "la carpeta de datos (diagnostico.txt).")),
            accion("asistente", tr("Volver a ver el asistente de bienvenida")),
            *([] if plataforma.WINDOWS else [info(tr(
                "Modo consola: para arrancar el equipo directo en Estante X, sin escritorio, ejecuta "
                "herramientas/sesion-consola.sh y elige «Estante X» en la pantalla de inicio de sesión."))]),
        ]},
    ]
    for s in secciones:
        for it in s["items"]:
            if "clave" in it and "valor" not in it:
                it["valor"] = config.get(it["clave"])
    return secciones


def validar(item, valor):
    """Convierte y comprueba un valor recibido de la interfaz. Devuelve (ok, valor)."""
    t = item["t"]
    if t == "bool":
        return True, bool(valor)
    if t == "opcion":
        claves = [o[0] for o in item["opciones"]]
        return (valor in claves), valor
    if t == "numero":
        try:
            v = int(valor)
        except (TypeError, ValueError):
            return False, None
        return item["min"] <= v <= item["max"], v
    if t == "texto":
        return isinstance(valor, str), (valor or "").strip()
    if t == "varios":
        claves = {o[0] for o in item["opciones"]}
        return isinstance(valor, list) and set(valor) <= claves, [v for v in valor if v in claves]
    return False, None


def buscar_item(secciones, clave):
    for s in secciones:
        for it in s["items"]:
            if it.get("clave") == clave:
                return it
    return None


# ---------------------------------------------------------------- editor de juego

ESTADOS = [("", N_("Sin estado")), ("jugando", N_("Jugando")), ("pendiente", N_("Pendiente")),
           ("completado", N_("Completado")), ("abandonado", N_("Abandonado"))]


def esquema_juego(g):
    herr = herramientas()
    r = g.get("rendimiento") or {}

    def falta(nombre):
        return "" if herr.get(nombre) else tr("No está instalado: {comando}", comando=plataforma.comando_instalar(nombre))
    secciones = [
        {"id": "general", "titulo": tr("General"), "icono": "editar", "items": [
            texto("nombre", tr("Nombre")),
            texto("comando", tr("Comando"), elegir="archivo",
                  ayuda=tr("Lo que se ejecuta al jugar. Puedes elegir el ejecutable con A sobre «Elegir…».")),
            texto("carpeta", tr("Carpeta"), elegir="carpeta"),
            opcion("estado", tr("Estado"), _op(ESTADOS)),
            si_no("favorito", tr("Favorito")),
            texto("horas_estimadas", tr("Duración"), vacio=tr("Horas para completarlo (ej. 25 o 25-60)")),
            texto("genero", tr("Género")),
            texto("categorias_txt", tr("Categorías"), vacio=tr("Separadas por comas")),
            texto("descripcion", tr("Descripción"), largo=True),
        ]},
        {"id": "imagenes", "titulo": tr("Imágenes y video"), "icono": "imagen", "items": [
            texto("portada", tr("Portada"), elegir="imagen"),
            texto("fondo", tr("Fondo"), elegir="imagen"),
            texto("video", tr("Video de fondo"), elegir="video",
                  ayuda=tr("Un archivo de video o un enlace (YouTube y otros) para descargarlo.")),
        ]},
        {"id": "rendimiento", "titulo": tr("Rendimiento"), "icono": "rayo", "items": [
            si_no("r_gamemode", tr("GameMode (prioridad de CPU y gobernador de rendimiento)"), falta("gamemode")),
            si_no("r_mangohud", tr("MangoHud (FPS, temperaturas y uso de GPU en pantalla)"), falta("mangohud")),
            si_no("r_gamescope", tr("Gamescope (compositor dedicado, pantalla completa)"), falta("gamescope")),
            texto("r_gamescope_args", tr("Opciones de Gamescope")),
            texto("r_entorno", tr("Variables de entorno"), vacio="DXVK_HUD=fps PROTON_ENABLE_NVAPI=1"),
            texto("r_argumentos", tr("Argumentos")),
            info(nota_rendimiento(g)),
        ]},
        {"id": "guardados", "titulo": tr("Partidas guardadas"), "icono": "respaldo", "items": [
            texto("guardados", tr("Carpeta de partidas guardadas"), elegir="carpeta",
                  vacio=tr("Opcional: carpeta de partidas guardadas (si no se detecta sola)")),
        ]},
        {"id": "quitar", "titulo": tr("Quitar"), "icono": "basura", "items": [
            accion("quitar", tr("Quitar de la biblioteca"),
                   tr("Solo se quita de Estante X; el juego sigue instalado.")),
        ]},
    ]
    valores = dict(g)
    valores["categorias_txt"] = ", ".join(g.get("categorias", []))
    for k in ("gamemode", "mangohud", "gamescope"):
        valores[f"r_{k}"] = bool(r.get(k))
    for k in ("gamescope_args", "entorno", "argumentos"):
        valores[f"r_{k}"] = r.get(k, "")
    for s in secciones:
        for it in s["items"]:
            if "clave" in it:
                it["valor"] = valores.get(it["clave"], False if it["t"] == "bool" else "")
    return secciones


def nota_rendimiento(g):
    tipo = tipo_juego(g)
    if tipo == "steam":
        linea = opciones_steam(g.get("rendimiento") or {})
        return ((tr("Steam aplica estas opciones desde el propio Steam. Copia esta línea en Propiedades del juego > "
                    "Opciones de lanzamiento:") + " " + linea) if linea else
                tr("Steam aplica estas opciones desde el propio Steam, en Propiedades del juego > Opciones de "
                   "lanzamiento. Ahora mismo no hay nada que copiar.")) + " " + tr("Los argumentos sí se envían desde Estante X.")
    if tipo in ("lutris", "heroic"):
        return tr("Este juego se abre con {app}, que tiene su propia configuración de GameMode, MangoHud, Gamescope "
                  "y variables. Actívalas allí.", app="Lutris" if tipo == "lutris" else "Heroic")
    return tr("Estas opciones se aplican al abrir el juego desde Estante X.")


def aplicar_juego(g, clave, valor):
    """Guarda un campo del editor en el juego (algunas claves se reparten en otras)."""
    if clave == "categorias_txt":
        g["categorias"] = [c.strip() for c in valor.split(",") if c.strip()]
    elif clave.startswith("r_"):
        g.setdefault("rendimiento", {})[clave[2:]] = valor
    else:
        g[clave] = valor
