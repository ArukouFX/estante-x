"""Generador de códigos QR propio (modo byte, corrección M, versiones 1 a 10).

Suficiente para direcciones como http://192.168.1.20:8765 sin depender de bibliotecas externas.
Basado en el estándar ISO/IEC 18004; devuelve la matriz o un SVG."""

# versión: (bytes de corrección por bloque, [(bloques, bytes de datos por bloque), ...]) para nivel M
TABLA_M = {
    1: (10, [(1, 16)]), 2: (16, [(1, 28)]), 3: (26, [(1, 44)]), 4: (18, [(2, 32)]),
    5: (24, [(2, 43)]), 6: (16, [(4, 27)]), 7: (18, [(4, 31)]), 8: (22, [(2, 38), (2, 39)]),
    9: (22, [(3, 36), (2, 37)]), 10: (26, [(4, 43), (1, 44)]),
}
ALINEACION = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34],
              7: [6, 22, 38], 8: [6, 24, 42], 9: [6, 26, 46], 10: [6, 28, 50]}


def _mul(x, y):
    """Producto en GF(2^8) con el polinomio 0x11D."""
    z = 0
    for i in range(7, -1, -1):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z


def _divisor(grado):
    res = [0] * (grado - 1) + [1]
    raiz = 1
    for _ in range(grado):
        for j in range(grado):
            res[j] = _mul(res[j], raiz)
            if j + 1 < grado:
                res[j] ^= res[j + 1]
        raiz = _mul(raiz, 0x02)
    return res


def _resto(datos, div):
    res = [0] * len(div)
    for b in datos:
        factor = b ^ res.pop(0)
        res.append(0)
        for i, coef in enumerate(div):
            res[i] ^= _mul(coef, factor)
    return res


def _codewords(texto):
    data = texto.encode("utf-8")
    for version in range(1, 11):
        ec, grupos = TABLA_M[version]
        capacidad = sum(n * d for n, d in grupos)
        bits_cuenta = 8 if version < 10 else 16
        if 4 + bits_cuenta + 8 * len(data) <= capacidad * 8:
            break
    else:
        raise ValueError("Texto demasiado largo para el código QR")
    bits = [0, 1, 0, 0]
    bits += [(len(data) >> i) & 1 for i in range(bits_cuenta - 1, -1, -1)]
    for b in data:
        bits += [(b >> i) & 1 for i in range(7, -1, -1)]
    bits += [0] * min(4, capacidad * 8 - len(bits))
    bits += [0] * (-len(bits) % 8)
    cw = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    k = 0
    while len(cw) < capacidad:
        cw.append(0xEC if k % 2 == 0 else 0x11)
        k += 1
    # bloques y corrección
    div = _divisor(ec)
    bloques, k = [], 0
    for n, d in grupos:
        for _ in range(n):
            bloques.append(cw[k:k + d])
            k += d
    ecs = [_resto(b, div) for b in bloques]
    final = []
    for i in range(max(len(b) for b in bloques)):
        final += [b[i] for b in bloques if i < len(b)]
    for i in range(ec):
        final += [e[i] for e in ecs]
    return version, final


def _bits_formato(mascara):
    datos = (0 << 3) | mascara          # nivel M = 00
    rem = datos
    for _ in range(10):
        rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    return ((datos << 10) | rem) ^ 0x5412


def matriz(texto):
    version, datos = _codewords(texto)
    n = version * 4 + 17
    mod = [[False] * n for _ in range(n)]
    fun = [[False] * n for _ in range(n)]

    def poner(x, y, v):
        mod[y][x] = bool(v)
        fun[y][x] = True

    # patrones de sincronización
    for i in range(n):
        poner(6, i, i % 2 == 0)
        poner(i, 6, i % 2 == 0)
    # buscadores con separador
    for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                x, y = cx + dx, cy + dy
                if 0 <= x < n and 0 <= y < n:
                    d = max(abs(dx), abs(dy))
                    poner(x, y, d not in (2, 4))
    # alineación
    pos = ALINEACION[version]
    for i, a in enumerate(pos):
        for j, b in enumerate(pos):
            if (i == 0 and j == 0) or (i == 0 and j == len(pos) - 1) or (i == len(pos) - 1 and j == 0):
                continue
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    poner(a + dx, b + dy, max(abs(dx), abs(dy)) != 1)
    # áreas de formato reservadas (se escriben después) y módulo oscuro
    for i in range(9):
        fun[8][i] = fun[i][8] = True
    for i in range(8):
        fun[8][n - 1 - i] = fun[n - 1 - i][8] = True
    poner(8, n - 8, 1)
    # información de versión
    if version >= 7:
        rem = version
        for _ in range(12):
            rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
        bits = (version << 12) | rem
        for i in range(18):
            b = (bits >> i) & 1
            a, c = n - 11 + i % 3, i // 3
            poner(a, c, b)
            poner(c, a, b)
    # datos en zigzag
    i = 0
    total = len(datos) * 8
    derecha = n - 1
    while derecha >= 1:
        if derecha == 6:
            derecha = 5
        for vert in range(n):
            for j in range(2):
                x = derecha - j
                sube = ((derecha + 1) & 2) == 0
                y = n - 1 - vert if sube else vert
                if not fun[y][x]:
                    if i < total:
                        mod[y][x] = bool((datos[i >> 3] >> (7 - (i & 7))) & 1)
                    i += 1
        derecha -= 2

    def con_mascara(m):
        res = [fila[:] for fila in mod]
        for y in range(n):
            for x in range(n):
                if fun[y][x]:
                    continue
                inv = [(x + y) % 2 == 0, y % 2 == 0, x % 3 == 0, (x + y) % 3 == 0,
                       (x // 3 + y // 2) % 2 == 0, (x * y) % 2 + (x * y) % 3 == 0,
                       ((x * y) % 2 + (x * y) % 3) % 2 == 0, ((x + y) % 2 + (x * y) % 3) % 2 == 0][m]
                res[y][x] ^= inv
        f = _bits_formato(m)
        b = lambda k: bool((f >> k) & 1)  # noqa: E731
        for k in range(6):
            res[k][8] = b(k)
        res[7][8] = b(6)
        res[8][8] = b(7)
        res[8][7] = b(8)
        for k in range(9, 15):
            res[8][14 - k] = b(k)
        for k in range(8):
            res[8][n - 1 - k] = b(k)
        for k in range(8, 15):
            res[n - 15 + k][8] = b(k)
        res[n - 8][8] = True
        return res

    def penalizacion(m):
        p = 0
        for filas in (m, list(map(list, zip(*m)))):
            for fila in filas:
                racha = 1
                for a, b in zip(fila, fila[1:]):
                    if a == b:
                        racha += 1
                    else:
                        p += racha - 2 if racha >= 5 else 0
                        racha = 1
                p += racha - 2 if racha >= 5 else 0
        for y in range(n - 1):
            for x in range(n - 1):
                if m[y][x] == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                    p += 3
        oscuros = sum(map(sum, m))
        p += abs(oscuros * 20 - n * n * 10) // (n * n) * 10
        return p

    return min((con_mascara(k) for k in range(8)), key=penalizacion)


def svg(texto, color="#000", fondo="#fff", borde=4):
    m = matriz(texto)
    n = len(m) + borde * 2
    camino = "".join(f"M{x + borde},{y + borde}h1v1h-1z"
                     for y, fila in enumerate(m) for x, v in enumerate(fila) if v)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" shape-rendering="crispEdges">'
            f'<rect width="{n}" height="{n}" fill="{fondo}"/><path d="{camino}" fill="{color}"/></svg>')
