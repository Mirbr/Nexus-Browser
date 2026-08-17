"""
DevTools-venster: een volwaardig Chrome DevTools-paneel.

QtWebEngine ondersteunt dit NATIVE: elke QWebEnginePage heeft een
setDevToolsPage() methode. Als je die koppelt aan een tweede QWebEngineView,
render je daarin exact dezelfde DevTools-interface als in echte Chrome/Chromium
(Elements, Console, Network, Sources, etc.) — geen imitatie, het is de
letterlijke Chromium DevTools frontend.
"""
from PySide6.QtWidgets import QMainWindow
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEnginePage


class DevToolsWindow(QMainWindow):
    def __init__(self, inspected_page: QWebEnginePage, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DevTools - Nexus Browser")
        self.resize(1000, 700)

        self.devtools_view = QWebEngineView()
        self.devtools_page = QWebEnginePage(inspected_page.profile(), self)
        self.devtools_view.setPage(self.devtools_page)

        # Dit is de kernregel: koppel de geïnspecteerde pagina aan deze devtools-page.
        # Chromium serveert dan zelf de volledige devtools-frontend (chrome-devtools://).
        inspected_page.setDevToolsPage(self.devtools_page)

        self.setCentralWidget(self.devtools_view)

    def closeEvent(self, event):
        # Ontkoppel bij sluiten zodat de geïnspecteerde pagina niet vastloopt
        # als het devtools-venster weg is.
        self.devtools_page.deleteLater()
        super().closeEvent(event)
