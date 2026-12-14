"""Funciones de la 0.9 que se suman a la ventana principal: compatibilidad con Linux, resumen del año,
partidas guardadas, límites de tiempo, lista de deseos, estado en Discord, galería y avisos del
control remoto, modo consola y sincronización entre equipos."""

import json
import os
import sys
import threading
import time
import uuid
from datetime import date, datetime

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QInputDialog, QLineEdit, QMessageBox, QSystemTrayIcon

from . import compat, deseos, discord, guardados, limites, perfiles, plataforma, remoto, resumen, sincro
from .dialogos import LimitesDialog
from .idiomas import N_, tr
from .partidas import steam_appid
from . import rutas
from .rutas import CAPTURAS_DIR, CLIPS_DIR, load_json, save_json

NIVELES_PROTON = {"nativo": N_("Nativo de Linux"), "platinum": N_("Platino"), "gold": N_("Oro"),
                  "silver": N_("Plata"), "bronze": N_("Bronce"), "borked": N_("No funciona"),
                  "pending": N_("Sin datos")}


def _fecha_archivo(p):
    try:
        return datetime.strptime(p.stem[:15], "%Y%m%d-%H%M%S")
    except ValueError:
        return datetime.fromtimestamp(p.stat().st_mtime)


class Complementos:
    """Se mezcla con la clase Ventana (usa sus datos, avisos y la interfaz web)."""

    def iniciar_complementos(self):
        if not self.config.get("equipo_id"):
            self.config["equipo_id"] = uuid.uuid4().hex[:10]
            self.save_config()
        self.consola = "--consola" in sys.argv or os.environ.get("ESTANTEX_CONSOLA") == "1"
        self.presencia = discord.Presencia()
        self.lock_guardados = threading.Lock()
        self.remoto.galeria = self.items_galeria
        self.sincronizando = False
        self.sin_gpu = False
        self.renderer = ""
        self._relojes = []
        self._cada(30_000, 24 * 3600_000, self.revisar_compat)
        self._cada(60_000, 6 * 3600_000, self.revisar_precios)
        self._cada(90_000, 24 * 3600_000, self.actualizar_indice_guardados)
        self._cada(45_000, 5 * 60_000, self.sincronizar)
        self._cada(20_000, 15 * 60_000, self.calcular_colores)
        QTimer.singleShot(9000, self.aviso_resumen)

    def _cada(self, primero, intervalo, fn):
        t = QTimer(self)
        t.timeout.connect(fn)
        t.start(intervalo)
        self._relojes.append(t)
        QTimer.singleShot(primero, fn)

    def en_fondo_silencioso(self, fn, al_listo, al_fallar=None):
        """Como en_fondo, pero sin avisar de errores (tareas automáticas que se reintentan solas)."""
        def correr():
            try:
                r = fn()
            except Exception:                  # noqa: BLE001  (red, archivos o servicios externos)
                if al_fallar:
                    self.en_principal.emit(al_fallar)
                return
            self.en_principal.emit(lambda: al_listo(r))
        threading.Thread(target=correr, daemon=True).start()

    def notificar(self, titulo, texto, icono="check"):
        """Aviso que llega aunque Estante X esté oculto (por ejemplo, con un juego abierto)."""
        if self.isVisible() and not self.oculto_por_juego:
            self.aviso(titulo, texto, icono)
            return
        if self.tray:
            self.tray.showMessage(titulo, texto, QSystemTrayIcon.MessageIcon.Information, 6000)
        self.remoto.evento(titulo, texto, icono)

    # ================================================================ rendimiento
    def modo_ligero(self):
        m = self.config["modo_ligero"]
        return m == "si" or (m == "auto" and self.sin_gpu)

    def informe_grafico(self, renderer, gpu):
        antes = self.modo_ligero()
        self.renderer, self.sin_gpu = renderer, not gpu
        if not gpu:
            print(f"Estante X: Chromium dibuja sin tarjeta gráfica ({renderer or '?'})", file=sys.stderr)
        if self.modo_ligero() != antes:
            self.push_config()
            self.aviso(tr("Rendimiento"), tr("No se detectó aceleración gráfica: se activó el modo ligero. "
                                             "Pulsa F3 para ver el diagnóstico."), "rayo")

    def informe_rendimiento(self, datos):
        """Guarda lo medido con F3 junto con los datos del sistema, para poder comparar o compartirlo."""
        from PyQt6.QtCore import QT_VERSION_STR, PYQT_VERSION_STR
        from .rutas import DATA_DIR, VERSION
        try:
            from PyQt6.QtWebEngineCore import qWebEngineChromiumVersion
            chromium = qWebEngineChromiumVersion()
        except ImportError:
            chromium = "?"
        d = json.loads(datos)
        lineas = [f"Informe de rendimiento de Estante X {VERSION} · {datetime.now():%Y-%m-%d %H:%M}",
                  f"Sistema: {plataforma.distro()} · sesión {os.environ.get('XDG_SESSION_TYPE', '?')} · "
                  f"QT_QPA_PLATFORM={os.environ.get('QT_QPA_PLATFORM', '')}",
                  f"Qt {QT_VERSION_STR} · PyQt {PYQT_VERSION_STR} · Chromium {chromium}",
                  f"Opciones de Chromium: {os.environ.get('QTWEBENGINE_CHROMIUM_FLAGS', '')}",
                  f"Gráficos: {d.get('renderer') or '?'} ({'con' if d.get('gpu') else 'SIN'} aceleración)",
                  f"Cuadros por segundo (media): {d.get('fps_media')} · peor cuadro: {d.get('peor_ms')} ms "
                  f"· medido {d.get('segundos')} s",
                  f"Cajas dibujadas: {d.get('cajas')} de {d.get('cajas_total')} · juegos: {d.get('juegos')}",
                  f"Pantalla (px CSS): {d.get('pantalla')} · escala {self.config['escala']} % · "
                  f"modo ligero: {'sí' if d.get('ligero') else 'no'} · tema {self.config['tema']}", ""]
        dest = DATA_DIR / "diagnostico.txt"
        dest.parent.mkdir(parents=True, exist_ok=True)
        previo = dest.read_text(encoding="utf-8") if dest.exists() else ""
        dest.write_text("\n".join(lineas) + "\n" + previo[:20000], encoding="utf-8")
        self.aviso(tr("Diagnóstico guardado"), str(dest), "rayo")

    # ================================================================ compatibilidad con Linux
    def revisar_compat(self):
        if not compat.disponible() or not self.config["protondb"]:
            return
        lista = [(g["id"], steam_appid(g)) for g in self.games if steam_appid(g)]
        if not lista:
            return

        def listo(res):
            cambios, hubo = [], False
            for gid, nivel in res.items():
                g = self.find(gid)
                if not g or g.get("proton") == nivel:
                    continue
                previo, g["proton"], hubo = g.get("proton"), nivel, True
                if previo and "pending" not in (previo, nivel):
                    cambios.append((g, previo, nivel))
            if hubo:
                self.save()
                self.push_games()
            for g, a, b in cambios[:3]:
                self.notificar(tr("Compatibilidad con Linux"),
                               tr("{nombre}: de {antes} a {ahora} en ProtonDB", nombre=g["nombre"],
                                  antes=tr(NIVELES_PROTON[a]), ahora=tr(NIVELES_PROTON[b])), "rayo")
        self.en_fondo_silencioso(lambda: compat.revisar(lista), listo)

    # ================================================================ resumen del año
    def vista_resumen(self, anio=None):
        fechas = []
        for base, pat in ((CAPTURAS_DIR, "*/*.png"), (CLIPS_DIR, "*/*.mp4")):
            if base.exists():
                fechas += [_fecha_archivo(p) for p in base.glob(pat)]
        d = resumen.resumen(self.progreso, self.games, int(anio) if anio else None, fechas)
        from .ventana import file_url
        for t in d["top"]:
            g = self.find(t["id"])
            t["portada"] = file_url(g.get("portada")) if g else ""
        p = self.perfil_actual()
        d["perfil"] = p["nombre"] if p else ""
        self.shelf.js("EX.cerrarVistas()")
        self.shelf.js(f"EX.vista('resumen', {json.dumps(d)})")

    def aviso_resumen(self):
        hoy = date.today()
        anio = hoy.year if (hoy.month == 12 and hoy.day >= 15) else hoy.year - 1 if hoy.month == 1 else None
        if not anio or int(self.config.get("resumen_visto") or 0) >= anio:
            return
        if anio not in resumen.anios(self.progreso):
            return
        self.config["resumen_visto"] = anio
        self.save_config()
        self.aviso(tr("Tu resumen de {anio} está listo", anio=anio), tr("Menú rápido > Resumen del año"), "grafico")

    # ================================================================ partidas guardadas
    def actualizar_indice_guardados(self, forzar=False):
        if not self.config["guardados"] or not guardados.yaml_disponible():
            return
        titulo = tr("Partidas guardadas")
        if forzar:
            self.aviso(titulo, tr("Descargando la lista de juegos conocidos…"), "respaldo")
            self.en_fondo(lambda: guardados.actualizar_indice(True),
                          lambda n: self.aviso(titulo, tr("Juegos conocidos: {n}", n=n), "respaldo"), titulo)
        else:
            self.en_fondo_silencioso(guardados.actualizar_indice, lambda n: None)

    def respaldar(self, g, motivo, avisar=False):
        if not (self.config["guardados"] or avisar):
            return
        copia = dict(g)
        cfg = self.config

        def trabajo():
            with self.lock_guardados:
                return guardados.respaldar(copia, motivo, cfg["guardados_copias"], cfg["guardados_limite_mb"])

        def listo(r):
            titulo = tr("Partidas guardadas")
            if r == "grande":
                self.notificar(titulo, tr("{nombre}: las partidas superan el tamaño máximo y no se copiaron",
                                          nombre=g["nombre"]), "respaldo")
            elif avisar:
                msg = {"nada": tr("No se encontraron partidas guardadas de este juego"),
                       "igual": tr("No hay cambios desde la última copia")}.get(r, tr("Copia creada"))
                self.aviso(titulo, msg, "respaldo")
                self.vista_guardados(g["id"])
        if avisar:
            self.en_fondo(trabajo, listo, tr("Partidas guardadas"))
        else:
            self.en_fondo_silencioso(trabajo, listo)

    def vista_guardados(self, gid):
        g = self.find(gid)
        if not g:
            return
        copia = dict(g)

        def trabajo():
            pats, conocido = guardados.rutas_del_juego(copia)
            lista = guardados.archivos(pats)
            return {"gid": gid, "nombre": copia["nombre"], "conocido": conocido or "",
                    "manual": copia.get("guardados", ""), "archivos": len(lista),
                    "bytes": sum(f.stat().st_size for f in lista if f.exists()),
                    "copias": guardados.copias(gid), "activo": self.config["guardados"],
                    "lista_ok": guardados.estado_indice()["juegos"] > 0, "yaml": guardados.yaml_disponible()}

        def listo(d):
            self.shelf.js("EX.cerrarVistas()")
            self.shelf.js(f"EX.vista('guardados', {json.dumps(d)})")
        self.en_fondo(trabajo, listo, tr("Partidas guardadas"))

    def accion_guardados(self, accion, gid, ruta):
        g = self.find(gid)
        if not g:
            return
        titulo = tr("Partidas guardadas")
        if accion == "ahora":
            self.respaldar(g, "manual", avisar=True)
        elif accion == "restaurar":
            if self.partida and self.partida.game["id"] == gid:
                self.aviso(titulo, tr("Cierra el juego antes de restaurar una partida"), "x")
                return

            def trabajo():
                with self.lock_guardados:
                    return guardados.restaurar(ruta, dict(g), self.config["guardados_copias"])

            def listo(n):
                self.aviso(titulo, tr("Partida restaurada: {n} archivos", n=n), "respaldo")
                self.vista_guardados(gid)
            self.en_fondo(trabajo, listo, titulo)
        elif accion == "carpeta":
            d = guardados.carpeta(gid)
            d.mkdir(parents=True, exist_ok=True)
            plataforma.abrir(str(d))
        elif accion == "editar":
            self.shelf.js("EX.cerrarVistas()")
            self.edit_game(gid, 0)

    # ================================================================ límites de tiempo
    def perfil_actual(self):
        return perfiles.buscar(self.perfiles, self.pid)

    def pedir_pin_control(self):
        texto, ok = QInputDialog.getText(self, tr("PIN de control"), tr("Escribe el PIN de control"),
                                         QLineEdit.EchoMode.Password)
        if not ok:
            return False
        if limites.verificar_control(self.perfiles, texto.strip()):
            return True
        QMessageBox.warning(self, tr("PIN de control"), tr("PIN incorrecto."))
        return False

    def crear_pin_control(self, padre):
        texto, ok = QInputDialog.getText(
            padre, tr("PIN de control"),
            tr("Crea el PIN de control (de 4 a 6 números). Se pedirá para cambiar los límites o dar tiempo extra; "
               "no lo compartas con quien tenga límites."), QLineEdit.EchoMode.Password)
        texto = texto.strip()
        if not ok:
            return False
        if not texto.isdigit() or not 4 <= len(texto) <= 6:
            QMessageBox.warning(padre, tr("PIN no válido"), tr("El PIN debe tener de 4 a 6 números."))
            return False
        otra, ok = QInputDialog.getText(padre, tr("PIN de control"), tr("Escríbelo otra vez"),
                                        QLineEdit.EchoMode.Password)
        if not ok or otra.strip() != texto:
            QMessageBox.warning(padre, tr("PIN de control"), tr("Los PIN no coinciden."))
            return False
        limites.poner_control(self.perfiles, texto)
        return True

    def editar_limites(self, padre, pid):
        p = perfiles.buscar(self.perfiles, pid)
        if not p:
            return
        if limites.hay_control(self.perfiles):
            if not self.pedir_pin_control():
                return
        elif not self.crear_pin_control(padre):
            return
        d = LimitesDialog(padre, p["nombre"], limites.de(p))
        if d.exec():
            p["limites"] = {**(p.get("limites") or {}), **d.valores()}
            p["m"] = perfiles.ahora()
            perfiles.guardar(self.perfiles)

    def puede_jugar(self):
        p = self.perfil_actual()
        st = limites.estado(p, self.progreso) if p else None
        if not st or not st["bloqueo"]:
            return True
        msg = (tr("Hoy ya no queda tiempo de juego para {nombre}.", nombre=p["nombre"]) if st["bloqueo"] == "tiempo"
               else tr("{nombre} puede jugar de {desde} a {hasta}.", nombre=p["nombre"], desde=st["desde"],
                       hasta=st["hasta"]))
        if not limites.hay_control(self.perfiles):
            self.carga("fallo", msg)
            return False
        r = QMessageBox.question(self, tr("Límite de tiempo"),
                                 msg + "\n\n" + tr("¿Dar 30 minutos más con el PIN de control?"))
        if r != QMessageBox.StandardButton.Yes or not self.pedir_pin_control():
            return False
        limites.dar_extra(self.perfiles, p, 1800)
        return True

    def vigilar_limite(self, part):
        """Se llama cada segundo mientras se juega; revisa el límite cada 15 segundos."""
        ahora = time.time()
        if ahora - getattr(part, "lim_t", 0) < 15:
            return
        part.lim_t = ahora
        p = self.perfil_actual()
        st = limites.estado(p, self.progreso, en_curso=ahora - (part.t_det or ahora)) if p else None
        if not st:
            return
        avisos = part.__dict__.setdefault("lim_avisos", set())
        r = st["restante"]
        titulo = tr("Tiempo de juego")
        for umbral in (600, 60):
            if 0 < r <= umbral and umbral not in avisos:
                avisos.update(u for u in (600, 60) if u >= umbral)
                self.notificar(titulo, tr("Quedan {n} minutos de juego", n=max(1, round(r / 60))), "reloj")
        if r > 0 and not st["bloqueo"]:
            return
        if st["accion"] == "cerrar":
            if not getattr(part, "lim_cierre", False):
                part.lim_cierre = True
                self.notificar(titulo, tr("Se acabó el tiempo. El juego se cerrará en 1 minuto."), "reloj")
                QTimer.singleShot(60_000, lambda: self.partida is part and self.cerrar_juego())
        elif ahora - getattr(part, "lim_ult", 0) > 600:
            part.lim_ult = ahora
            self.notificar(titulo, tr("Se acabó el tiempo de juego de hoy."), "reloj")

    # ================================================================ lista de deseos
    def archivo_deseos(self, pid=None):
        return perfiles.carpeta(pid or self.pid) / "deseos.json"

    def deseos(self):
        return load_json(self.archivo_deseos(), [])

    def vista_deseos(self):
        d = {"lista": self.deseos(), "region": deseos.region().upper()}
        self.shelf.js("EX.cerrarVistas()")
        self.shelf.js(f"EX.vista('deseos', {json.dumps(d)})")

    def deseo_buscar(self, texto):
        texto = texto.strip()
        if not texto:
            return
        self.en_fondo(lambda: deseos.buscar(texto),
                      lambda r: self.shelf.js(f"EX.vista('deseos_buscar', {json.dumps({'texto': texto, 'resultados': r})})"),
                      tr("Lista de deseos"))

    def deseo_agregar(self, datos):
        r = json.loads(datos)
        lista = self.deseos()
        if any((r.get("steam") and it.get("steam") == r["steam"]) or
               (r.get("cheapshark") and it.get("cheapshark") == r["cheapshark"]) for it in lista):
            self.aviso(tr("Lista de deseos"), tr("{nombre} ya está en la lista", nombre=r["nombre"]), "estrella")
            return
        it = deseos.nuevo(r)
        lista.append(it)
        save_json(self.archivo_deseos(), lista)
        self.vista_deseos()
        self.revisar_precios(solo=it["id"])

    def deseo_accion(self, accion, did):
        lista = self.deseos()
        it = next((x for x in lista if x["id"] == did), None)
        if not it:
            return
        if accion in ("quitar", "tengo"):
            lista.remove(it)
            save_json(self.archivo_deseos(), lista)
            if accion == "tengo":
                self.aviso(tr("Lista de deseos"), tr("{nombre}: que lo disfrutes. Puedes importarlo desde el botón +",
                                                     nombre=it["nombre"]), "estrella")
            self.shelf.js(f"EX.deseosActualizar({json.dumps(lista)})")
        elif accion == "tienda":
            url = it.get("url") or (f"https://store.steampowered.com/app/{it['steam']}/" if it.get("steam") else "")
            if url:
                self.shelf.js("EX.cerrarVistas()")
                self.set_modo("navegador")
                self.browser.new_tab(url)

    def revisar_precios(self, solo=None):
        pid = self.pid
        lista = load_json(self.archivo_deseos(pid), [])
        objetivo = [it for it in lista if not solo or it["id"] == solo]
        if not objetivo:
            return
        copia = json.loads(json.dumps(objetivo))

        def listo(bajadas):
            actual = load_json(self.archivo_deseos(pid), [])
            nuevos = {it["id"]: it for it in copia}
            actual = [nuevos.get(it["id"], it) for it in actual]
            save_json(self.archivo_deseos(pid), actual)
            if pid == self.pid:
                self.shelf.js(f"window.EX && EX.deseosActualizar && EX.deseosActualizar({json.dumps(actual)})")
            for it, antes, ahora in bajadas:
                self.notificar(tr("Bajó de precio"), tr("{nombre}: {precio} ({descuento} % menos)", nombre=it["nombre"],
                                                        precio=it.get("precio_txt", ""), descuento=it.get("descuento", 0)),
                               "estrella")
        self.en_fondo_silencioso(lambda: deseos.actualizar(copia), listo)

    # ================================================================ Discord
    def discord_jugando(self, g, inicio):
        if not (self.config["discord"] and self.config["discord_id"]):
            return
        aid = steam_appid(g)
        img = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{aid}/header.jpg" if aid else ""
        self.presencia.poner(self.config["discord_id"], g["nombre"], inicio, img, tr("Con Estante X"))

    def discord_fin(self):
        if self.config["discord"]:
            self.presencia.quitar()

    # ================================================================ galería del control remoto
    def items_galeria(self):
        nombres = {g["id"]: g["nombre"] for g in list(self.games)}
        items = []
        for base, pat, video in ((CAPTURAS_DIR, "*/*.png", False), (CLIPS_DIR, "*/*.mp4", True)):
            if not base.exists():
                continue
            for p in base.glob(pat):
                gid = p.parent.name
                f = _fecha_archivo(p)
                items.append({"ruta": str(p), "gid": gid, "juego": nombres.get(gid, ""),
                              "fecha": f.isoformat(timespec="minutes"), "video": video,
                              "poster": str(p.with_suffix(".jpg")) if video else None})
        items.sort(key=lambda x: x["fecha"], reverse=True)
        return items[:150]

    # ================================================================ sincronización
    def config_sincro(self):
        if not rutas.CONECTIVIDAD or not self.config["sincro"] or len(self.config["sincro_codigo"]) < 8:
            return None
        return {"codigo": self.config["sincro_codigo"], "fn": self.sincro_servidor}

    def catalogo_actual(self):
        return [{"id": g["id"], "nombre": g["nombre"], "comando": g.get("comando", "")} for g in self.games]

    def sincro_servidor(self, carga):
        """Llega desde el hilo del servidor: el trabajo se hace en el hilo de la interfaz."""
        if carga.get("equipo") == self.config["equipo_id"]:
            return None
        hecho, caja = threading.Event(), {}

        def tarea():
            try:
                caja["r"] = self.sincro_intercambio(carga)
            finally:
                hecho.set()
        self.en_principal.emit(tarea)
        hecho.wait(40)
        return caja.get("r")

    def sincro_intercambio(self, carga):
        if self.partida or self.sincronizando:
            return None
        eq = self.config["equipo_id"]
        self.save()
        self.save_progress()
        propia = sincro.exportar(eq, self.catalogo_actual())
        self.tras_sincronizar(sincro.fusionar(carga, eq, self.catalogo_actual()))
        return propia

    def sincronizar(self, avisar=False):
        cfg = self.config_sincro()
        titulo = tr("Sincronización")
        if not cfg or self.partida or self.sincronizando:
            if avisar and not cfg:
                self.aviso(titulo, tr("Actívala en Ajustes > Sincronización"), "actualizar")
            return
        self.sincronizando = True
        self.save()
        self.save_progress()
        eq = self.config["equipo_id"]
        carga = sincro.exportar(eq, self.catalogo_actual())
        grupo = sincro.grupo(cfg["codigo"])

        def trabajo():
            res = []
            for e in remoto.buscar(1.5):
                if e.get("grupo") != grupo or e.get("equipo") in ("", eq):
                    continue
                try:
                    res.append(sincro.pedir(e["ip"], e["puerto"], cfg["codigo"], carga))
                except (OSError, ValueError):
                    continue
            return res

        def listo(respuestas):
            self.sincronizando = False
            if self.partida:
                return
            for r in respuestas:
                self.save()
                self.save_progress()
                self.tras_sincronizar(sincro.fusionar(r, eq, self.catalogo_actual()))
            if avisar:
                self.aviso(titulo, tr("Sincronizado con {n} equipos", n=len(respuestas)) if respuestas
                           else tr("No se encontró otro equipo con el mismo código"), "actualizar")

        def fallo():
            self.sincronizando = False
        self.en_fondo_silencioso(trabajo, listo, fallo)

    def tras_sincronizar(self, res):
        nuevo = res["renombrados"].get(self.pid)
        if nuevo:
            self.pid = nuevo
        self.perfiles = perfiles.cargar()
        if not perfiles.buscar(self.perfiles, self.pid):
            self.pid = self.perfiles["lista"][0]["id"]
        if not (res["cambios"] or res["renombrados"] or res["nuevos"] or res["borrados"]):
            return
        self.load_config()
        self.load_data()
        self.push_config()
        self.push_games()
        self.push_progreso()
        self.push_retos()
        self.push_perfil()
