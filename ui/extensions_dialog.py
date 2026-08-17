"""
Extensies-venster - beheert userscripts (het werkende alternatief voor
Chrome-extensies binnen QtWebEngine, zie core/userscripts.py voor toelichting).
"""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QCheckBox, QWidget, QPlainTextEdit,
    QInputDialog, QMessageBox
)

from core.userscripts import UserscriptManager


class ExtensionsDialog(QDialog):
    scriptsChanged = Signal()

    def __init__(self, manager: UserscriptManager, parent=None):
        super().__init__(parent)
        self.manager = manager
        self.setWindowTitle("Extensies (Userscripts)")
        self.resize(600, 500)

        layout = QVBoxLayout(self)

        info = QLabel(
            "Chrome-extensies (.crx) kunnen niet native geladen worden in QtWebEngine "
            "— dit is een beperking van elke Chromium-embedding, niet alleen deze browser.\n\n"
            "In plaats daarvan gebruikt Nexus Browser Userscripts: eigen JavaScript dat "
            "automatisch op elke pagina draait. Hiermee kun je bijvoorbeeld ad-blocking, "
            "dark mode, of custom UI-aanpassingen bouwen — hetzelfde onderliggende "
            "mechanisme als Tampermonkey."
        )
        info.setWordWrap(True)
        layout.addWidget(info)

        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget)

        btn_row = QHBoxLayout()
        add_btn = QPushButton("Nieuw script")
        add_btn.clicked.connect(self._add_script)
        btn_row.addWidget(add_btn)

        remove_btn = QPushButton("Verwijderen")
        remove_btn.clicked.connect(self._remove_script)
        btn_row.addWidget(remove_btn)

        close_btn = QPushButton("Sluiten")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

        self._populate()

    def _populate(self):
        self.list_widget.clear()
        for meta in self.manager.list_scripts():
            item = QListWidgetItem()
            widget = self._make_row_widget(meta)
            item.setSizeHint(widget.sizeHint())
            self.list_widget.addItem(item)
            self.list_widget.setItemWidget(item, widget)
            item.setData(1000, meta.filename)

    def _make_row_widget(self, meta) -> QWidget:
        row = QWidget()
        h = QHBoxLayout(row)
        h.setContentsMargins(4, 4, 4, 4)

        checkbox = QCheckBox(meta.name)
        checkbox.setChecked(meta.enabled)
        checkbox.stateChanged.connect(
            lambda state, fn=meta.filename: self._toggle(fn, state)
        )
        h.addWidget(checkbox)
        h.addStretch()
        return row

    def _toggle(self, filename: str, state: int):
        self.manager.set_enabled(filename, bool(state))
        self.scriptsChanged.emit()

    def _add_script(self):
        name, ok = QInputDialog.getText(self, "Nieuw userscript", "Naam van het script:")
        if not ok or not name.strip():
            return

        editor_dialog = ScriptEditorDialog(self)
        if editor_dialog.exec():
            code = editor_dialog.get_code()
            self.manager.add_script(name.strip(), code)
            self._populate()
            self.scriptsChanged.emit()

    def _remove_script(self):
        item = self.list_widget.currentItem()
        if not item:
            return
        filename = item.data(1000)
        confirm = QMessageBox.question(self, "Verwijderen", "Weet je zeker dat je dit script wilt verwijderen?")
        if confirm == QMessageBox.StandardButton.Yes:
            self.manager.remove_script(filename)
            self._populate()
            self.scriptsChanged.emit()


class ScriptEditorDialog(QDialog):
    """Simpele code-editor om JavaScript userscript-code in te voeren."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Script-inhoud (JavaScript)")
        self.resize(600, 400)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Plak of typ hier je JavaScript-code (draait op elke pagina):"))

        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText(
            "// Voorbeeld:\n"
            "document.body.style.filter = 'invert(1) hue-rotate(180deg)';"
        )
        layout.addWidget(self.editor)

        btn_row = QHBoxLayout()
        save_btn = QPushButton("Opslaan")
        save_btn.clicked.connect(self.accept)
        btn_row.addWidget(save_btn)
        cancel_btn = QPushButton("Annuleren")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

    def get_code(self) -> str:
        return self.editor.toPlainText()
