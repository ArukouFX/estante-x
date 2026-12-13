"""Idiomas de Estante X.

Todos los textos se escriben en español en el código y se marcan con tr("...") en Python o T("...")
en la interfaz web. Las traducciones viven en una sola tabla, idiomas/textos.tsv: una fila por texto,
una columna por idioma. Si falta una traducción se muestra el texto en español.

Los textos con partes variables usan llaves: tr("Vuelve a {nombre}", nombre=...).
"""

import csv
import locale
import os
from pathlib import Path

CODIGOS = ["es", "en", "zh", "hi", "ar", "fr", "pt", "ja", "ru"]
NOMBRES = {"es": "Español", "en": "English", "zh": "中文（普通话）", "hi": "हिन्दी", "ar": "العربية",
           "fr": "Français", "pt": "Português (Brasil)", "ja": "日本語", "ru": "Русский"}
# etiqueta BCP 47 para fechas, números y fuentes
LOCALES = {"es": "es", "en": "en", "zh": "zh-CN", "hi": "hi-IN", "ar": "ar", "fr": "fr",
           "pt": "pt-BR", "ja": "ja", "ru": "ru"}
# idioma de los datos de la tienda de Steam
STEAM = {"es": "spanish", "en": "english", "zh": "schinese", "hi": "english", "ar": "arabic",
         "fr": "french", "pt": "brazilian", "ja": "japanese", "ru": "russian"}
RTL = {"ar"}
TABLA = Path(__file__).resolve().parent / "idiomas" / "textos.tsv"

_tabla = None
_actual = "es"
_cat = {}


def _escape(t):
    return t.replace("\\n", "\n").replace("\\t", "\t")


def tabla():
    """{texto en español: {código: traducción}}"""
    global _tabla
    if _tabla is None:
        _tabla = {}
        try:
            with open(TABLA, encoding="utf-8", newline="") as f:
                filas = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
                cab = next(filas)
                for fila in filas:
                    if not fila or not fila[0] or fila[0].startswith("#"):
                        continue
                    es = _escape(fila[0])
                    _tabla[es] = {c: _escape(v) for c, v in zip(cab[1:], fila[1:]) if v}
        except (OSError, StopIteration):
            pass
    return _tabla


def detectar():
    """Idioma del sistema, si está entre los disponibles."""
    for var in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
        v = os.environ.get(var, "")
        if v and v not in ("C", "POSIX", "C.UTF-8"):
            c = v.split(":")[0].split("_")[0].split(".")[0].lower()
            if c in CODIGOS:
                return c
    try:
        c = (locale.getlocale()[0] or "").split("_")[0].lower()
        if c in CODIGOS:
            return c
    except ValueError:
        pass
    return "es"


def elegido(config_idioma):
    return config_idioma if config_idioma in CODIGOS else detectar()


def poner(codigo):
    global _actual, _cat
    _actual = codigo if codigo in CODIGOS else "es"
    _cat = {} if _actual == "es" else {k: v[_actual] for k, v in tabla().items() if _actual in v}


def actual():
    return _actual


def es_rtl():
    return _actual in RTL


def tr(texto, **kw):
    t = _cat.get(texto, texto)
    if kw:
        for plantilla in (t, texto):
            try:
                return plantilla.format(**kw)
            except (KeyError, IndexError, ValueError):
                pass
    return t


def N_(texto):
    """Marca un texto para traducir sin traducirlo todavía (se traduce al mostrarlo)."""
    return texto


def catalogo(codigo=None):
    """Lo que la interfaz web necesita: traducciones del idioma y datos de formato."""
    c = codigo or _actual
    textos = {} if c == "es" else {k: v[c] for k, v in tabla().items() if c in v}
    return {"codigo": c, "locale": LOCALES[c], "rtl": c in RTL, "textos": textos}
