"""Navegador integrado: pestanas sin barra propia (la dibuja la barra de Estante X)."""

import json
import re
from pathlib import Path

from PyQt6.QtCore import QUrl, pyqtSignal
from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile, QWebEngineScript
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import QStackedWidget

from .rutas import DATA_DIR
from .idiomas import tr

MARCA_FOCO = "__ESTANTEX_CAMPO__"

# avisa cuando el usuario entra en un campo de texto, para ofrecer el teclado en pantalla
SCRIPT_FOCO = """
document.addEventListener('focusin', e => {
  const el = e.target;
  const tipos = ['text','search','email','url','password','tel','number', ''];
  if (el.isContentEditable || el.tagName === 'TEXTAREA' ||
      (el.tagName === 'INPUT' && tipos.includes((el.type || '').toLowerCase())))
    console.info('%s');
}, true);
""" % MARCA_FOCO

INSERTAR = """
(function(t, enviar){
  const el = document.activeElement;
  if (!el) return false;
  if (el.isContentEditable) { document.execCommand('insertText', false, t); }
  else if ('value' in el) {
    const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    const set = Object.getOwnPropertyDescriptor(proto, 'value').set;
    const a = el.selectionStart ?? el.value.length, b = el.selectionEnd ?? a;
    set.call(el, el.value.slice(0, a) + t + el.value.slice(b));
    el.dispatchEvent(new Event('input', {bubbles: true}));
    el.dispatchEvent(new Event('change', {bubbles: true}));
  }
  if (enviar) {
    const o = {key:'Enter', code:'Enter', keyCode:13, which:13, bubbles:true};
    el.dispatchEvent(new KeyboardEvent('keydown', o));
    el.dispatchEvent(new KeyboardEvent('keyup', o));
    if (el.form) { el.form.requestSubmit ? el.form.requestSubmit() : el.form.submit(); }
  }
  return true;
})(%s, %s)
"""


class WebPage(QWebEnginePage):
    def __init__(self, profile, browser):
        super().__init__(profile, browser)
        self.browser = browser

    def createWindow(self, _type):
        return self.browser.new_tab().page()

    def chooseFiles(self, mode, old, mimes):
        # al subir un clip a YouTube, el selector de archivos devuelve el clip directamente
        if self.browser.subida:
            ruta, self.browser.subida = self.browser.subida, None
            return [ruta]
        return super().chooseFiles(mode, old, mimes)

    def javaScriptConsoleMessage(self, level, message, line, source):
        if message == MARCA_FOCO:
            self.browser.campo_texto.emit()


class Browser(QStackedWidget):
    estado = pyqtSignal(dict)          # url, titulos de pestanas, atras/adelante
    campo_texto = pyqtSignal()

    def __init__(self, home_getter):
        super().__init__()
        self.home_getter = home_getter
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.profile = QWebEngineProfile("estante-x", self)
        self.profile.setPersistentStoragePath(str(DATA_DIR / "web"))
        self.profile.setCachePath(str(DATA_DIR / "cache"))
        self.profile.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
        self.profile.downloadRequested.connect(self.on_download)
        # sin la marca QtWebEngine algunos sitios (como el inicio de sesión de Google) funcionan mejor
        ua = re.sub(r"\s*QtWebEngine/\S+", "", self.profile.httpUserAgent())
        self.profile.setHttpUserAgent(ua)
        self.subida = None
        s = QWebEngineScript()
        s.setName("estante-x-foco")
        s.setSourceCode(SCRIPT_FOCO)
        s.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
        s.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld)
        s.setRunsOnSubFrames(True)
        self.profile.scripts().insert(s)
        self.currentChanged.connect(lambda _i: self.emitir())

    def view(self):
        return self.currentWidget()

    def new_tab(self, url=None):
        v = QWebEngineView()
        v.setPage(WebPage(self.profile, self))
        self.addWidget(v)
        self.setCurrentWidget(v)
        v.titleChanged.connect(lambda _t: self.emitir())
        v.urlChanged.connect(lambda _u: self.emitir())
        v.loadStarted.connect(lambda: self.emitir(cargando=True))
        v.loadFinished.connect(lambda _ok: self.emitir())
        if url:
            v.setUrl(QUrl(url))
        self.emitir()
        return v

    def close_tab(self, i=None):
        i = self.currentIndex() if i is None else i
        w = self.widget(i)
        if not w:
            return
        self.removeWidget(w)
        w.page().deleteLater()
        w.deleteLater()
        if self.count() == 0:
            self.new_tab(self.home_getter())
        self.emitir()

    def select_tab(self, i):
        if 0 <= i < self.count():
            self.setCurrentIndex(i)

    def ensure_tab(self):
        if self.count() == 0:
            self.new_tab(self.home_getter())

    def load(self, text):
        text = text.strip()
        if not text:
            return
        if " " in text or "." not in text:
            url = "https://duckduckgo.com/?q=" + QUrl.toPercentEncoding(text).data().decode()
        elif "://" not in text:
            url = "https://" + text
        else:
            url = text
        self.ensure_tab()
        self.view().setUrl(QUrl(url))
        self.view().setFocus()

    def accion(self, a):
        v = self.view()
        if not v:
            return
        if a == "atras":
            v.back()
        elif a == "adelante":
            v.forward()
        elif a == "recargar":
            v.reload()
        elif a == "inicio":
            v.setUrl(QUrl(self.home_getter()))

    def emitir(self, cargando=False):
        v = self.view()
        tabs = []
        for i in range(self.count()):
            w = self.widget(i)
            t = w.title() or w.url().host() or tr("Pestaña nueva")
            tabs.append({"titulo": t[:40], "activa": i == self.currentIndex()})
        self.estado.emit({
            "url": v.url().toString() if v else "",
            "atras": bool(v and v.history().canGoBack()),
            "adelante": bool(v and v.history().canGoForward()),
            "cargando": cargando, "pestanas": tabs})

    def insertar(self, texto, enviar=False):
        if self.view():
            self.view().page().runJavaScript(INSERTAR % (json.dumps(texto), "true" if enviar else "false"))

    def scroll(self, dy):
        if self.view():
            self.view().page().runJavaScript(f"window.scrollBy({{top:{dy},behavior:'smooth'}})")

    def on_download(self, item):
        d = Path.home() / "Descargas"
        if not d.is_dir():
            d = Path.home() / "Downloads"
        d.mkdir(exist_ok=True)
        item.setDownloadDirectory(str(d))
        item.accept()

    def liberar(self):
        while self.count():
            w = self.widget(0)
            self.removeWidget(w)
            w.page().deleteLater()
            w.deleteLater()
