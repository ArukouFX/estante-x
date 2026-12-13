#!/usr/bin/env python3
"""Mantiene la tabla de traducciones estante_x/idiomas/textos.tsv.

    python herramientas/textos.py            agrega a la tabla los textos nuevos del código y
                                             avisa de los que faltan por traducir
    python herramientas/textos.py --revisar  solo informa, sin escribir (lo usan las pruebas)

Los textos salen de tr("...") y N_("...") en Python, de T("...") en JavaScript y de los
elementos con data-t y los atributos placeholder, title y aria-label del HTML.
"""

import ast
import csv
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PAQ = RAIZ / "estante_x"
sys.path.insert(0, str(RAIZ))
from estante_x.idiomas import CODIGOS, TABLA  # noqa: E402

# textos que llegan a T() o tr() desde variables (nombres de origen, teclas, filtros)
EXTRA = ["Mis juegos", "Todos", "Favoritos", "En curso", "Borrar todo", "Aceptar", "Enviar"]


def de_python():
    out = []
    for f in sorted(PAQ.glob("*.py")):
        arbol = ast.parse(f.read_text(encoding="utf-8"))
        for n in ast.walk(arbol):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("tr", "N_") \
                    and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                out.append(n.args[0].value)
    return out


JS_T = re.compile(r'\bT\("((?:[^"\\]|\\.)*)"')
DATA_T = re.compile(r"<[a-z0-9]+[^>]*\sdata-t[^>]*>([^<]+)<")
ATRIB = re.compile(r'\s(?:placeholder|title|aria-label)="([^"$]+)"')


def de_web():
    out = []
    for f in sorted((PAQ / "web").glob("*")):
        if f.suffix not in (".js", ".html"):
            continue
        s = f.read_text(encoding="utf-8")
        out += [m.replace('\\"', '"').replace("\\n", "\n") for m in JS_T.findall(s)]
        if f.suffix == ".html":
            out += [m.strip() for m in DATA_T.findall(s)]
            out += [m for m in ATRIB.findall(s) if re.search(r"[a-zá-ú]{2}", m)]
    return out


def textos_del_codigo():
    vistos, res = set(), []
    for t in de_python() + de_web() + EXTRA:
        if t and t not in vistos and re.search(r"[A-Za-zÁ-úñ]", t):
            vistos.add(t)
            res.append(t)
    return res


def _esc(t):
    return t.replace("\n", "\\n").replace("\t", "\\t")


def leer():
    filas = {}
    if TABLA.exists():
        with open(TABLA, encoding="utf-8", newline="") as f:
            r = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
            cab = next(r)
            for fila in r:
                if fila and fila[0] and not fila[0].startswith("#"):
                    es = fila[0].replace("\\n", "\n").replace("\\t", "\t")
                    filas[es] = dict(zip(cab[1:], [c.replace("\\n", "\n") for c in fila[1:]]))
    return filas


def escribir(filas, orden):
    TABLA.parent.mkdir(exist_ok=True)
    with open(TABLA, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar=None, lineterminator="\n")
        w.writerow(["es"] + CODIGOS[1:])
        for es in orden:
            fila = filas.get(es, {})
            w.writerow([_esc(es)] + [_esc(fila.get(c, "")) for c in CODIGOS[1:]])


def llaves(t):
    return sorted(set(re.findall(r"\{(\w+)\}", t)))


def revisar(filas, codigo):
    """Problemas de la tabla: textos sin traducir, sobrantes y llaves que no coinciden."""
    problemas = []
    usados = set(codigo)
    for es in codigo:
        fila = filas.get(es, {})
        for c in CODIGOS[1:]:
            v = fila.get(c, "")
            if not v:
                problemas.append(f"sin traducir [{c}]: {es[:70]}")
            elif llaves(v) != llaves(es):
                problemas.append(f"llaves distintas [{c}]: {es[:50]} -> {v[:50]}")
    for es in filas:
        if es not in usados:
            problemas.append(f"ya no se usa: {es[:70]}")
    return problemas


def main():
    codigo = textos_del_codigo()
    filas = leer()
    if "--revisar" not in sys.argv:
        # se conservan las traducciones existentes; los textos que ya no se usan se quitan
        escribir(filas, codigo)
        filas = leer()
    p = revisar(filas, codigo)
    print(f"{len(codigo)} textos; {len(p)} avisos")
    for x in p[:60]:
        print("  " + x)
    return 1 if p else 0


if __name__ == "__main__":
    sys.exit(main())
