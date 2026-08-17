"""
BrowserTab: één tabblad/webview binnen de browser.

Wrapt QWebEngineView en regelt:
- navigatie (back/forward/reload/stop)
- traploos zoomen (25% - 500%)
- title/icon/url change signals voor de UI
"""
from PySide6.QtCore import Signal, QUrl
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage
from PySide6.QtWebEngineWidgets import QWebEngineView

from core.constants import ZOOM_MIN, ZOOM_MAX, ZOOM_STEP, ZOOM_DEFAULT, HOME_URL


class BrowserTab(QWebEngineView):
    """Eén enkele webpagina/tab. Draait volledig op de Chromium-engine via QtWebEngine."""

    titleUpdated = Signal(str)
    urlUpdated = Signal(str)

    def __init__(self, profile: QWebEngineProfile, parent=None):
        super().__init__(parent)

        # Elke tab krijgt een eigen QWebEnginePage gebonden aan het gedeelde profiel
        # (zo delen tabs binnen hetzelfde venster cookies/sessies correct, en blijft
        # incognito strikt gescheiden van normale profielen).
        page = QWebEnginePage(profile, self)
        self.setPage(page)

        self._zoom = ZOOM_DEFAULT
        self.setZoomFactor(self._zoom)

        self.titleChanged.connect(lambda t: self.titleUpdated.emit(t))
        self.urlChanged.connect(lambda u: self.urlUpdated.emit(u.toString()))

        self.load(QUrl(HOME_URL))

    # ---------- Navigatie ----------

    def navigate_to(self, text: str):
        """Neemt tekst uit de adresbalk en bepaalt of het een URL of zoekopdracht is."""
        text = text.strip()
        if not text:
            return

        url = QUrl.fromUserInput(text)

        # Als het geen geldige host heeft, behandel het als zoekopdracht via Google
        if not url.isValid() or (
            "." not in text and not text.startswith(("http://", "https://", "file://"))
        ):
            url = QUrl(f"https://www.google.com/search?q={QUrl.toPercentEncoding(text).data().decode()}")

        self.load(url)

    def go_back(self):
        if self.history().canGoBack():
            self.history().back()

    def go_forward(self):
        if self.history().canGoForward():
            self.history().forward()

    def go_home(self):
        self.load(QUrl(HOME_URL))

    # ---------- Traploos zoomen (eis: 25% - 500%) ----------

    def zoom_in(self):
        self.set_zoom(self._zoom + ZOOM_STEP)

    def zoom_out(self):
        self.set_zoom(self._zoom - ZOOM_STEP)

    def zoom_reset(self):
        self.set_zoom(ZOOM_DEFAULT)

    def set_zoom(self, value: float):
        value = max(ZOOM_MIN, min(ZOOM_MAX, value))
        self._zoom = round(value, 2)
        self.setZoomFactor(self._zoom)

    def current_zoom_percent(self) -> int:
        return int(round(self._zoom * 100))
