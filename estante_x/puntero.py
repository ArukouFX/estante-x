"""Puntero manejado con el mando dentro de Estante X.

El stick izquierdo mueve un puntero dibujado por Estante X (en Wayland no se puede mover el cursor del
sistema) y los clics, el movimiento y la rueda se envían como eventos al widget que está debajo: el
navegador o cualquier ventana de diálogo. El stick derecho desplaza, el gatillo izquierdo da precisión
y, en páginas web, el puntero se acerca solo al enlace o botón más cercano cuando el stick se suelta."""

import math
import time

from PyQt6.QtCore import QEvent, QPoint, QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QMouseEvent, QPainter, QPainterPath, QPen, QWheelEvent
from PyQt6.QtWidgets import QApplication, QWidget

try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView
except ImportError:                       # pragma: no cover
    QWebEngineView = ()

FPS = 90
# elementos a los que se acerca el puntero (en páginas web)
JS_IMAN = """(() => {
  const x = %f, y = %f, R = %f;
  const sel = 'a[href],button,input,select,textarea,summary,label[for],[role=button],[role=link],[role=tab],' +
              '[role=menuitem],[role=checkbox],[onclick],[tabindex]:not([tabindex="-1"])';
  let mejor = null, dist = R;
  for (const el of document.querySelectorAll(sel)) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height || r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue;
    const dx = Math.max(r.left - x, 0, x - r.right), dy = Math.max(r.top - y, 0, y - r.bottom);
    const d = Math.hypot(dx, dy);
    if (d === 0) return null;                       // ya está encima de algo clicable
    if (d < dist) { dist = d; mejor = r; }
  }
  if (!mejor) return null;
  return [Math.min(Math.max(x, mejor.left + 4), mejor.right - 4), Math.min(Math.max(y, mejor.top + 4), mejor.bottom - 4)];
})()"""


class Flecha(QWidget):
    """El puntero visible: una flecha clara con borde oscuro y un anillo al pulsar."""

    def __init__(self, padre):
        super().__init__(padre)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(60, 60)
        self.pulsando = False
        self.acento = QColor("#e7a64f")

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.scale(1.4, 1.4)                     # visible desde el sillón
        if self.pulsando:
            p.setPen(QPen(self.acento, 3))
            p.drawEllipse(QRectF(2, 2, 26, 26))
        ruta = QPainterPath()
        for i, (x, y) in enumerate(((4, 3), (4, 27), (10.5, 21), (15, 31), (19.5, 29), (15, 19.5), (24, 19.5))):
            (ruta.moveTo if i == 0 else ruta.lineTo)(x, y)
        ruta.closeSubpath()
        p.setPen(QPen(QColor(20, 14, 8, 230), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                      Qt.PenJoinStyle.RoundJoin))
        p.setBrush(QColor(255, 250, 240))
        p.drawPath(ruta)


class Puntero:
    """Lee los ejes del mando y mueve el puntero sobre la ventana activa de Estante X."""

    def __init__(self, ventana, mando):
        self.w = ventana
        self.mando = mando
        self.velocidad = 5          # 1 a 10
        self.zona = 0.15            # zona muerta de los sticks
        self.invertir = False       # invertir el desplazamiento del stick derecho
        self.iman = True
        self.activo = False
        self.ventana = None         # ventana sobre la que está el puntero
        self.pos = QPointF(0, 0)    # en coordenadas de esa ventana
        self.flecha = None
        self.ultimo_mov = 0.0
        self.arrastrando = False
        self.t = time.monotonic()
        self._iman_t = 0.0
        self._iman_dest = None
        self._scroll_resto = QPointF(0, 0)
        self.reloj = QTimer(ventana)
        self.reloj.timeout.connect(self._paso)
        self.reloj.start(int(1000 / FPS))

    # ------------------------------------------------------------ cuándo hay puntero
    def objetivo(self):
        """Ventana donde debe estar el puntero, o None: un diálogo abierto o el navegador."""
        modal = QApplication.activeModalWidget()
        if modal is not None and modal.isVisible():
            return modal
        if self.w.modo == "navegador" and not self.w.congelado and self.w.isActiveWindow() \
                and self.w.browser.view() is not None:
            return self.w
        return None

    def configurar(self, cfg):
        self.velocidad = int(cfg.get("puntero_velocidad", 5))
        self.zona = max(0.05, min(0.5, int(cfg.get("puntero_zona", 15)) / 100))
        self.invertir = bool(cfg.get("puntero_invertir", False))
        self.iman = bool(cfg.get("puntero_iman", True))

    def _poner_ventana(self, v):
        if v is self.ventana:
            return
        if self.flecha is not None:
            self.flecha.deleteLater()
            self.flecha = None
        self.ventana = v
        if v is not None:
            self.flecha = Flecha(v)
            # el puntero aparece en el centro de la zona útil
            r = v.rect()
            if v is self.w:
                vista = self.w.browser
                c = vista.mapTo(v, vista.rect().center())
                self.pos = QPointF(c)
            else:
                self.pos = QPointF(r.center())
            self.flecha.hide()

    # ------------------------------------------------------------ bucle
    def _curva(self, x, y):
        m = math.hypot(x, y)
        if m < self.zona:
            return 0.0, 0.0
        f = ((min(m, 1.0) - self.zona) / (1 - self.zona)) ** 2 / m
        return x * f, y * f

    def _paso(self):
        ahora = time.monotonic()
        dt, self.t = min(0.05, ahora - self.t), ahora
        obj = self.objetivo() if self.mando.disponible else None
        self.activo = obj is not None
        self.mando.puntero_activo = self.activo
        self._poner_ventana(obj)
        if obj is None:
            return
        e = self.mando.ejes
        vx, vy = self._curva(e["lx"], e["ly"])
        preciso = e["lt"] > 0.5
        rapidez = (350 + 160 * self.velocidad) * (0.3 if preciso else 1.0)
        movido = vx or vy
        if movido:
            self._iman_dest = None
            self.pos += QPointF(vx * rapidez * dt, vy * rapidez * dt)
        elif self._iman_dest is not None:
            # se acerca suave al elemento elegido por el imán
            d = self._iman_dest - self.pos
            if math.hypot(d.x(), d.y()) < 1:
                self._iman_dest = None
            else:
                self.pos += d * min(1.0, dt * 14)
                movido = True
        r = obj.rect()
        self.pos = QPointF(min(max(self.pos.x(), 0), r.width() - 2), min(max(self.pos.y(), 0), r.height() - 2))
        if movido:
            self.ultimo_mov = ahora
            self._mover()
        elif self.iman and obj is self.w and ahora - self.ultimo_mov > 0.12 and ahora - self._iman_t > 0.25 \
                and ahora - self.ultimo_mov < 1.5:
            self._iman_t = ahora
            self._pedir_iman()
        # stick derecho: desplazamiento suave (también horizontal)
        sx, sy = self._curva(e["rx"], e["ry"])
        if sx or sy:
            signo = -1 if self.invertir else 1
            self._scroll_resto += QPointF(-sx * 1600 * dt, -sy * 1600 * dt * signo)
            px, py = int(self._scroll_resto.x()), int(self._scroll_resto.y())
            if px or py:
                self._scroll_resto -= QPointF(px, py)
                self._rueda(px, py)
            self.ultimo_mov = ahora
        # visible mientras se usa; se oculta tras 4 segundos quieto
        visible = ahora - self.ultimo_mov < 4 or self.arrastrando
        if self.flecha is not None:
            if visible:
                self.flecha.move(int(self.pos.x()) - 3, int(self.pos.y()) - 2)
                if not self.flecha.isVisible():
                    self.flecha.show()
                self.flecha.raise_()
            elif self.flecha.isVisible():
                self.flecha.hide()

    # ------------------------------------------------------------ eventos sintéticos
    def _destino(self):
        """Widget bajo el puntero y la posición local en él."""
        v = self.ventana
        p = self.pos.toPoint()
        hijo = v.childAt(p)
        while hijo is not None and hijo is self.flecha:
            hijo = None
        w = hijo or v
        # en una página web los eventos van al widget interno que la dibuja
        actual = w
        while actual is not None and actual is not v:
            if isinstance(actual, QWebEngineView):
                w = actual.focusProxy() or actual
                break
            actual = actual.parentWidget()
        local = w.mapFrom(v, p) if w is not v else p
        return w, QPointF(local), QPointF(v.mapToGlobal(p))

    def _mover(self):
        w, local, glob = self._destino()
        botones = Qt.MouseButton.LeftButton if self.arrastrando else Qt.MouseButton.NoButton
        QApplication.sendEvent(w, QMouseEvent(QEvent.Type.MouseMove, local, glob, Qt.MouseButton.NoButton,
                                              botones, Qt.KeyboardModifier.NoModifier))

    def _rueda(self, dx, dy):
        w, local, glob = self._destino()
        ev = QWheelEvent(local, glob, QPoint(dx, dy), QPoint(dx * 2, dy * 2), Qt.MouseButton.NoButton,
                         Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
        QApplication.sendEvent(w, ev)

    def clic(self, pulsar, boton=Qt.MouseButton.LeftButton):
        """pulsar=True envía la pulsación; False, la liberación (permite arrastrar)."""
        if self.ventana is None:
            return
        w, local, glob = self._destino()
        if pulsar:
            w.setFocus(Qt.FocusReason.MouseFocusReason)
        tipo = QEvent.Type.MouseButtonPress if pulsar else QEvent.Type.MouseButtonRelease
        botones = boton if pulsar else Qt.MouseButton.NoButton
        QApplication.sendEvent(w, QMouseEvent(tipo, local, glob, boton, botones, Qt.KeyboardModifier.NoModifier))
        if boton == Qt.MouseButton.LeftButton:
            self.arrastrando = pulsar
        if self.flecha is not None:
            self.flecha.pulsando = pulsar
            self.flecha.update()
        self.ultimo_mov = time.monotonic()

    def tecla(self, key, mods=Qt.KeyboardModifier.NoModifier):
        w = QApplication.focusWidget() or self.ventana
        if w is None:
            return
        from PyQt6.QtGui import QKeyEvent
        for t in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
            QApplication.sendEvent(w, QKeyEvent(t, key, mods))

    # ------------------------------------------------------------ imán
    def _pedir_iman(self):
        vista = self.w.browser.view()
        if vista is None or self.ventana is not self.w:
            return
        local = vista.mapFrom(self.w, self.pos.toPoint())
        if not vista.rect().contains(local):
            return
        z = vista.zoomFactor() or 1.0
        codigo = JS_IMAN % (local.x() / z, local.y() / z, 70.0)
        origen = QPointF(self.pos)

        def listo(r):
            if not r or self.pos != origen:
                return
            destino = vista.mapTo(self.w, QPoint(int(r[0] * z), int(r[1] * z)))
            self._iman_dest = QPointF(destino)
        vista.page().runJavaScript(codigo, listo)
