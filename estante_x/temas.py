"""Temas: los incluidos y los propios.

Un tema propio es un archivo JSON en ~/.config/estante-x/temas/ con un material de estantería (uno de los
temas incluidos), colores de acento, color de fondo y tipografía. Se pueden copiar a otro equipo o
compartir: basta con poner el archivo en esa carpeta."""

import re
import uuid

from .idiomas import N_, tr
from .rutas import CONF_DIR, load_json, save_json

DIR = CONF_DIR / "temas"
MATERIALES = [("madera", N_("Biblioteca de madera")), ("neon", N_("Neón")), ("minimal", N_("Minimalista")),
              ("consola", N_("Consola moderna")), ("arcade", N_("Retro arcade")), ("claro", N_("Claro"))]
INCLUIDOS = {k for k, _ in MATERIALES}
# colores de partida de cada material (para crear un tema propio a partir de uno incluido)
COLORES = {"madera": ("#ffcf8a", "#e89b3c", "#1d130c"), "neon": ("#5ef2ff", "#c84bff", "#1a0b2e"),
           "minimal": ("#f2f2f2", "#bdbdbd", "#26282c"), "consola": ("#4cc2ff", "#2a7fff", "#1d2636"),
           "arcade": ("#ffd400", "#ff3d7f", "#2a0b3d"), "claro": ("#c8611d", "#e48a3a", "#fbf6ee")}
PALETA = ["#ffcf8a", "#e89b3c", "#ff6b4a", "#ff3d7f", "#c84bff", "#7c6cff", "#4cc2ff", "#5ef2ff",
          "#3ddc97", "#9be15d", "#ffd400", "#f2f2f2", "#8a96a8", "#1d130c", "#1a0b2e", "#0c1017",
          "#10261c", "#2b1616", "#fbf6ee", "#e7ddcf"]
FUENTES = [("tema", N_("La del tema")), ("sistema", N_("Del sistema")), ("redondeada", N_("Redondeada")),
           ("condensada", N_("Condensada")), ("serif", N_("Con serifa")), ("retro", N_("Retro (monoespaciada)"))]
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def propios():
    res = []
    if DIR.exists():
        for p in sorted(DIR.glob("*.json")):
            t = load_json(p, None)
            if isinstance(t, dict) and t.get("id") and t.get("material") in INCLUIDOS:
                res.append(t)
    return res


def buscar(tid):
    return next((t for t in propios() if t["id"] == tid), None)


def guardar(t):
    DIR.mkdir(parents=True, exist_ok=True)
    save_json(DIR / f"{t['id']}.json", t)


def borrar(tid):
    (DIR / f"{tid}.json").unlink(missing_ok=True)


def nuevo(desde):
    """Tema propio a partir del tema en uso (incluido o propio)."""
    base = buscar(desde)
    if base:
        t = dict(base)
    else:
        material = desde if desde in INCLUIDOS else "madera"
        a1, a2, fondo = COLORES[material]
        t = {"material": material, "acento": a1, "acento2": a2, "fondo": fondo, "fuente": "tema"}
    n = len(propios()) + 1
    t.update(id="propio-" + uuid.uuid4().hex[:8], nombre=tr("Mi tema {n}", n=n))
    guardar(t)
    return t


def definicion(tid):
    """Lo que la interfaz necesita para aplicar el tema: material y, si es propio, colores y tipografía."""
    if tid in INCLUIDOS:
        return {"material": tid, "propio": False}
    t = buscar(tid)
    if not t:
        return {"material": "madera", "propio": False}
    return {"material": t["material"], "propio": True, "acento": t.get("acento"), "acento2": t.get("acento2"),
            "fondo": t.get("fondo"), "fuente": t.get("fuente", "tema")}


def esquema_lista_simple():
    """Temas para elegir en el asistente: id, nombre y colores de muestra."""
    res = [[k, tr(v), list(COLORES[k])] for k, v in MATERIALES]
    res += [[t["id"], t["nombre"], [t.get("acento"), t.get("acento2"), t.get("fondo")]] for t in propios()]
    return res


# ---------------------------------------------------------------- pantallas del editor

def esquema_lista(actual):
    items = [{"t": "accion", "id": "nuevo", "titulo": tr("Crear un tema a partir del actual"),
              "ayuda": tr("Se copia el tema en uso y se abre para cambiar colores, fondo y tipografía.")}]
    for t in propios():
        items.append({"t": "accion", "id": "editar:" + t["id"],
                      "titulo": t["nombre"] + ("  ·  " + tr("en uso") if t["id"] == actual else ""),
                      "colores": [t.get("acento"), t.get("acento2"), t.get("fondo")]})
    if len(items) == 1:
        items.append({"t": "info", "texto": tr("Todavía no has creado ningún tema propio.")})
    items.append({"t": "info", "texto": tr("Los temas propios se guardan en {carpeta}. Para compartir uno, copia su "
                                          "archivo .json en esa carpeta en el otro equipo.", carpeta=str(DIR))})
    return [{"id": "temas", "titulo": tr("Temas propios"), "icono": "paleta", "items": items}]


def esquema_tema(t, en_uso):
    materiales = [[k, tr(v)] for k, v in MATERIALES]
    return [{"id": "tema", "titulo": t["nombre"], "icono": "paleta", "items": [
        {"t": "texto", "clave": "nombre", "titulo": tr("Nombre"), "valor": t["nombre"]},
        {"t": "opcion", "clave": "material", "titulo": tr("Estantería"), "opciones": materiales, "valor": t["material"],
         "ayuda": tr("La forma y el material de los estantes, los sonidos y la música.")},
        {"t": "color", "clave": "acento", "titulo": tr("Color de acento"), "paleta": PALETA, "valor": t.get("acento")},
        {"t": "color", "clave": "acento2", "titulo": tr("Segundo color"), "paleta": PALETA, "valor": t.get("acento2")},
        {"t": "color", "clave": "fondo", "titulo": tr("Color de fondo"), "paleta": PALETA, "valor": t.get("fondo")},
        {"t": "opcion", "clave": "fuente", "titulo": tr("Tipografía"), "opciones": [[k, tr(v)] for k, v in FUENTES],
         "valor": t.get("fuente", "tema")},
        {"t": "accion", "id": "usar", "titulo": tr("Tema en uso") if en_uso else tr("Usar este tema")},
        {"t": "accion", "id": "borrar", "titulo": tr("Borrar este tema")},
        {"t": "info", "texto": tr("Izquierda y derecha recorren la paleta; A permite escribir un color (por ejemplo "
                                  "#4cc2ff). Los cambios se ven al momento.")},
    ]}]


def cambiar(t, clave, valor):
    """Valida y guarda un campo del tema. Devuelve True si cambió."""
    if clave == "nombre":
        valor = str(valor).strip()[:40]
        if not valor:
            return False
    elif clave == "material":
        if valor not in INCLUIDOS:
            return False
    elif clave in ("acento", "acento2", "fondo"):
        if not isinstance(valor, str) or not HEX.match(valor):
            return False
        valor = valor.lower()
    elif clave == "fuente":
        if valor not in {k for k, _ in FUENTES}:
            return False
    else:
        return False
    if t.get(clave) == valor:
        return False
    t[clave] = valor
    guardar(t)
    return True


# ---------------------------------------------------------------- color de la portada

def color_portada(ruta):
    """Color vivo representativo de una portada (para usarlo como acento), en hexadecimal."""
    from PyQt6.QtGui import QColor, QImage
    img = QImage(str(ruta))
    if img.isNull():
        return None
    img = img.scaled(24, 24)
    mejor, puntos = None, -1.0
    cubetas = {}
    for y in range(img.height()):
        for x in range(img.width()):
            c = QColor(img.pixel(x, y))
            h, s, v = c.hsvHueF(), c.hsvSaturationF(), c.valueF()
            if h < 0 or s < .3 or v < .3:
                continue
            k = int(h * 18)
            peso, sh, ss, sv = cubetas.get(k, (0.0, 0.0, 0.0, 0.0))
            w = s * v
            cubetas[k] = (peso + w, sh + h * w, ss + s * w, sv + v * w)
    for peso, sh, ss, sv in cubetas.values():
        if peso > puntos:
            puntos, mejor = peso, (sh / peso, ss / peso, sv / peso)
    if mejor is None:
        return None
    h, s, v = mejor
    # acento legible: saturado y luminoso
    c = QColor.fromHsvF(h, min(1.0, max(.55, s)), max(.85, v))
    return c.name()
