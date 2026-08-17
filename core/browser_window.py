"""
BrowserWindow: het hoofdvenster van Nexus Browser.

Bevat de volledige UI:
- Tabbladen (QTabWidget) met + knop voor nieuwe tabs
- Bovenbalk (toolbar) met: Terug, Home, Adresbalk, Zoom In/Out, Bookmark,
  History, Incognito-toggle, Extensies, Media/Cast, DevTools
"""
from PySide6.QtCore import Qt, QSize, QUrl
from PySide6.QtGui import QIcon, QAction, QKeySequence
from PySide6.QtWidgets import (
    QMainWindow, QToolBar, QLineEdit, QTabWidget, QWidget, QVBoxLayout,
    QLabel, QToolButton, QMenu, QStyle, QSizePolicy, QMessageBox
)

from core.constants import APP_NAME, HOME_URL, ZOOM_MIN, ZOOM_MAX
from core.browser_tab import BrowserTab
from core.profiles import get_normal_profile, get_incognito_profile
from core.storage import StorageManager
from core.userscripts import UserscriptManager

from ui.bookmarks_panel import BookmarksDialog
from ui.history_panel import HistoryDialog
from ui.media_dialog import MediaDialog
from ui.extensions_dialog import ExtensionsDialog
from ui.devtools_panel import DevToolsWindow
from ui import theme


class BrowserWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1400, 900)
        self.setStyleSheet(theme.STYLESHEET)

        # State
        self.incognito_mode = False
        self.storage = StorageManager(persist=True)
        self.incognito_storage = None  # wordt aangemaakt zodra incognito geactiveerd wordt
        self.userscripts = UserscriptManager()
        self._devtools_windows = []  # houdt referenties vast zodat ze niet garbage-collected worden

        # Pas userscripts direct toe op het normale profiel
        self.userscripts.apply_to_profile(get_normal_profile())

        self._build_tabs()
        self._build_toolbar()
        self._build_statusbar()

        self.add_new_tab(HOME_URL)

    # ---------------------------------------------------------------- Tabs

    def _build_tabs(self):
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.setDocumentMode(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self._on_tab_changed)
        self.setCentralWidget(self.tabs)

        # "+" knop rechtsboven de tabbalk om nieuwe tab te openen
        new_tab_btn = QToolButton()
        new_tab_btn.setText("+")
        new_tab_btn.setToolTip("Nieuw tabblad (Ctrl+T)")
        new_tab_btn.clicked.connect(lambda: self.add_new_tab(HOME_URL))
        self.tabs.setCornerWidget(new_tab_btn, Qt.Corner.TopRightCorner)

    def current_tab(self) -> BrowserTab:
        return self.tabs.currentWidget()

    def add_new_tab(self, url: str):
        profile = get_incognito_profile() if self.incognito_mode else get_normal_profile()
        if self.incognito_mode:
            self.userscripts.apply_to_profile(profile)

        tab = BrowserTab(profile)
        idx = self.tabs.addTab(tab, "Nieuw tabblad")
        self.tabs.setCurrentIndex(idx)

        tab.titleUpdated.connect(lambda t, tab=tab: self._on_title_changed(tab, t))
        tab.urlUpdated.connect(lambda u, tab=tab: self._on_url_changed(tab, u))
        tab.loadFinished.connect(lambda ok, tab=tab: self._on_load_finished(tab, ok))

        tab.navigate_to(url)
        return tab

    def close_tab(self, index: int):
        if self.tabs.count() <= 1:
            self.close()
            return
        widget = self.tabs.widget(index)
        self.tabs.removeTab(index)
        widget.deleteLater()

    def _on_tab_changed(self, index: int):
        if index < 0:
            return
        tab = self.tabs.widget(index)
        self.address_bar.setText(tab.url().toString())
        self._update_zoom_label(tab)
        self._update_bookmark_button()

    def _on_title_changed(self, tab: BrowserTab, title: str):
        idx = self.tabs.indexOf(tab)
        if idx >= 0:
            display = title if title else "Nieuw tabblad"
            self.tabs.setTabText(idx, display[:28] + ("…" if len(display) > 28 else ""))
            self.tabs.setTabToolTip(idx, title)

    def _on_url_changed(self, tab: BrowserTab, url: str):
        if self.tabs.currentWidget() is tab:
            self.address_bar.setText(url)
            self._update_bookmark_button()

    def _on_load_finished(self, tab: BrowserTab, ok: bool):
        idx = self.tabs.indexOf(tab)
        if idx < 0:
            return
        url = tab.url().toString()
        title = tab.title() or url

        # Geschiedenis alleen bijhouden in normale modus
        active_storage = self.incognito_storage if self.incognito_mode else self.storage
        if active_storage and ok:
            active_storage.add_history(title, url)

    # ------------------------------------------------------------- Toolbar

    def _build_toolbar(self):
        toolbar = QToolBar("Hoofdbalk")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(20, 20))
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self.addToolBar(toolbar)

        style = self.style()

        # --- Terug ---
        back_action = QAction(style.standardIcon(QStyle.StandardPixmap.SP_ArrowBack), "Terug", self)
        back_action.setShortcut(QKeySequence.StandardKey.Back)
        back_action.setToolTip("Terug (Alt+Links)")
        back_action.triggered.connect(lambda: self.current_tab().go_back())
        toolbar.addAction(back_action)

        # --- Vooruit ---
        fwd_action = QAction(style.standardIcon(QStyle.StandardPixmap.SP_ArrowForward), "Vooruit", self)
        fwd_action.setShortcut(QKeySequence.StandardKey.Forward)
        fwd_action.triggered.connect(lambda: self.current_tab().go_forward())
        toolbar.addAction(fwd_action)

        # --- Herladen ---
        reload_action = QAction(style.standardIcon(QStyle.StandardPixmap.SP_BrowserReload), "Herladen", self)
        reload_action.setShortcut(QKeySequence.StandardKey.Refresh)
        reload_action.triggered.connect(lambda: self.current_tab().reload())
        toolbar.addAction(reload_action)

        # --- Home ---
        home_action = QAction(style.standardIcon(QStyle.StandardPixmap.SP_DirHomeIcon), "Home", self)
        home_action.setToolTip("Ga naar startpagina")
        home_action.triggered.connect(lambda: self.current_tab().go_home())
        toolbar.addAction(home_action)

        toolbar.addSeparator()

        # --- Adresbalk ---
        self.address_bar = QLineEdit()
        self.address_bar.setPlaceholderText("Voer een URL in of zoek op het web…")
        self.address_bar.setClearButtonEnabled(True)
        self.address_bar.returnPressed.connect(self._on_address_enter)
        self.address_bar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.address_bar.setMinimumHeight(32)
        toolbar.addWidget(self.address_bar)

        toolbar.addSeparator()

        # --- Zoom Out / label / Zoom In ---
        zoom_out_action = QAction("−", self)
        zoom_out_action.setToolTip("Uitzoomen")
        zoom_out_action.triggered.connect(self._zoom_out)
        toolbar.addAction(zoom_out_action)

        self.zoom_label = QLabel("100%")
        self.zoom_label.setFixedWidth(48)
        self.zoom_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        toolbar.addWidget(self.zoom_label)

        zoom_in_action = QAction("+", self)
        zoom_in_action.setToolTip("Inzoomen")
        zoom_in_action.triggered.connect(self._zoom_in)
        toolbar.addAction(zoom_in_action)

        toolbar.addSeparator()

        # --- Bladwijzer toevoegen ---
        self.bookmark_action = QAction(style.standardIcon(QStyle.StandardPixmap.SP_DialogYesButton), "Bladwijzer", self)
        self.bookmark_action.setToolTip("Bladwijzer toevoegen/verwijderen")
        self.bookmark_action.triggered.connect(self._toggle_bookmark)
        toolbar.addAction(self.bookmark_action)

        # --- Geschiedenis ---
        history_action = QAction(style.standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView), "Geschiedenis", self)
        history_action.setToolTip("Geschiedenis bekijken")
        history_action.triggered.connect(self._open_history)
        toolbar.addAction(history_action)

        toolbar.addSeparator()

        # --- Incognito toggle ---
        self.incognito_action = QAction("🕶", self)
        self.incognito_action.setToolTip("Incognitovenster openen (geen geschiedenis/cookies)")
        self.incognito_action.triggered.connect(self._toggle_incognito)
        toolbar.addAction(self.incognito_action)

        # --- Extensies ---
        ext_action = QAction(style.standardIcon(QStyle.StandardPixmap.SP_FileDialogListView), "Extensies", self)
        ext_action.setToolTip("Extensies / Userscripts beheren")
        ext_action.triggered.connect(self._open_extensions)
        toolbar.addAction(ext_action)

        # --- Media / Cast ---
        cast_action = QAction("📺", self)
        cast_action.setToolTip("Streamen naar apparaat (Chromecast/DIAL-detectie)")
        cast_action.triggered.connect(self._open_media)
        toolbar.addAction(cast_action)

        toolbar.addSeparator()

        # --- DevTools ---
        devtools_action = QAction(style.standardIcon(QStyle.StandardPixmap.SP_ComputerIcon), "DevTools", self)
        devtools_action.setToolTip("Ontwikkelaarstools openen (F12)")
        devtools_action.setShortcut("F12")
        devtools_action.triggered.connect(self._open_devtools)
        toolbar.addAction(devtools_action)

        # Ctrl+T sneltoets voor nieuwe tab, Ctrl+W voor sluiten
        new_tab_shortcut = QAction(self)
        new_tab_shortcut.setShortcut(QKeySequence.StandardKey.AddTab)
        new_tab_shortcut.triggered.connect(lambda: self.add_new_tab(HOME_URL))
        self.addAction(new_tab_shortcut)

        close_tab_shortcut = QAction(self)
        close_tab_shortcut.setShortcut(QKeySequence.StandardKey.Close)
        close_tab_shortcut.triggered.connect(lambda: self.close_tab(self.tabs.currentIndex()))
        self.addAction(close_tab_shortcut)

    def _build_statusbar(self):
        self.statusBar().showMessage("Gereed")
        self.mode_label = QLabel("Normale modus")
        self.statusBar().addPermanentWidget(self.mode_label)

    # ------------------------------------------------------------- Acties

    def _on_address_enter(self):
        self.current_tab().navigate_to(self.address_bar.text())

    def _zoom_in(self):
        self.current_tab().zoom_in()
        self._update_zoom_label(self.current_tab())

    def _zoom_out(self):
        self.current_tab().zoom_out()
        self._update_zoom_label(self.current_tab())

    def _update_zoom_label(self, tab: BrowserTab):
        if tab:
            self.zoom_label.setText(f"{tab.current_zoom_percent()}%")

    def _toggle_bookmark(self):
        tab = self.current_tab()
        url = tab.url().toString()
        title = tab.title()
        active_storage = self.incognito_storage if self.incognito_mode else self.storage

        if active_storage.is_bookmarked(url):
            active_storage.remove_bookmark(url)
        else:
            active_storage.add_bookmark(title, url)
        self._update_bookmark_button()

    def _update_bookmark_button(self):
        tab = self.current_tab()
        if not tab:
            return
        active_storage = self.incognito_storage if self.incognito_mode else self.storage
        is_marked = active_storage.is_bookmarked(tab.url().toString())
        self.bookmark_action.setText("★ Bladwijzer" if is_marked else "☆ Bladwijzer")

    def _open_history(self):
        active_storage = self.incognito_storage if self.incognito_mode else self.storage
        if self.incognito_mode:
            QMessageBox.information(
                self, "Incognitomodus",
                "In incognitomodus wordt er geen permanente geschiedenis bijgehouden.\n"
                "Deze sessie-geschiedenis verdwijnt zodra je het incognitovenster sluit."
            )
        dialog = HistoryDialog(active_storage, self)
        dialog.urlSelected.connect(lambda url: self.add_new_tab(url))
        dialog.exec()

    def _toggle_incognito(self):
        self.incognito_mode = not self.incognito_mode

        if self.incognito_mode:
            self.incognito_storage = StorageManager(persist=False)  # nooit naar schijf
            self.mode_label.setText("🕶 INCOGNITO — niets wordt opgeslagen")
            self.setStyleSheet(theme.STYLESHEET + theme.INCOGNITO_OVERRIDE)
        else:
            self.incognito_storage = None  # wordt weggegooid -> alles verdwijnt
            self.mode_label.setText("Normale modus")
            self.setStyleSheet(theme.STYLESHEET)

        # Sluit alle bestaande tabs en open een verse tab in de nieuwe modus,
        # zodat er nooit een normale en incognito-pagina door elkaar lopen.
        while self.tabs.count() > 0:
            widget = self.tabs.widget(0)
            self.tabs.removeTab(0)
            widget.deleteLater()
        self.add_new_tab(HOME_URL)

    def _open_extensions(self):
        dialog = ExtensionsDialog(self.userscripts, self)
        dialog.scriptsChanged.connect(self._reapply_userscripts)
        dialog.exec()

    def _reapply_userscripts(self):
        self.userscripts.apply_to_profile(get_normal_profile())
        if self.incognito_mode and self.current_tab():
            self.userscripts.apply_to_profile(self.current_tab().page().profile())

    def _open_media(self):
        dialog = MediaDialog(self)
        dialog.exec()

    def _open_devtools(self):
        tab = self.current_tab()
        if not tab:
            return
        devtools = DevToolsWindow(tab.page())
        devtools.show()
        self._devtools_windows.append(devtools)
