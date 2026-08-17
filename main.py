"""
Nexus Browser
==============
Een op maat gemaakte Chromium-gebaseerde webbrowser, gebouwd met PySide6 / QtWebEngine.

Entry point. Start de applicatie via:  python main.py

Auteur: gebouwd samen met Claude voor Michal
"""
import sys
import os

# Zorgt ervoor dat relative imports werken ongeacht vanuit welke map je start
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtCore import Qt, QCoreApplication
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineCore import QWebEngineSettings

from core.browser_window import BrowserWindow
from core.constants import APP_NAME, ORG_NAME, CUSTOM_USER_AGENT


def configure_chromium_flags():
    """
    Stelt Chromium-commandline-flags in VOORDAT QApplication wordt aangemaakt.
    Dit is vereist door QtWebEngine: flags moeten via environment variable
    QTWEBENGINE_CHROMIUM_FLAGS gezet worden vóór de eerste import/init van het
    webengine-process.
    """
    flags = [
        "--enable-features=NetworkServiceInProcess",
        "--disable-features=OutOfBlinkCors",
        # mDNS/DIAL-achtige detectie op het lokale netwerk werkt beter met dit aan:
        "--enable-features=WebRTCLocalIPPermissionCheck",
    ]
    os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = " ".join(flags)


def main():
    configure_chromium_flags()

    # High-DPI scaling - modern en scherp op elk scherm
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QCoreApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORG_NAME)

    window = BrowserWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
