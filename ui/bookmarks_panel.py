"""
Bladwijzer-venster: toont alle opgeslagen bookmarks, dubbelklikken opent de URL.
"""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QPushButton,
    QHBoxLayout, QLabel
)

from core.storage import StorageManager


class BookmarksDialog(QDialog):
    urlSelected = Signal(str)

    def __init__(self, storage: StorageManager, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.setWindowTitle("Bladwijzers")
        self.resize(500, 500)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Jouw bladwijzers — dubbelklik om te openen"))

        self.list_widget = QListWidget()
        self.list_widget.itemDoubleClicked.connect(self._on_item_activated)
        layout.addWidget(self.list_widget)

        btn_row = QHBoxLayout()
        remove_btn = QPushButton("Verwijder geselecteerde")
        remove_btn.clicked.connect(self._remove_selected)
        btn_row.addWidget(remove_btn)
        close_btn = QPushButton("Sluiten")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

        self._populate()

    def _populate(self):
        self.list_widget.clear()
        for bm in self.storage.get_bookmarks():
            item = QListWidgetItem(f"{bm['title']}\n{bm['url']}")
            item.setData(1000, bm["url"])
            self.list_widget.addItem(item)

    def _on_item_activated(self, item: QListWidgetItem):
        url = item.data(1000)
        self.urlSelected.emit(url)
        self.accept()

    def _remove_selected(self):
        item = self.list_widget.currentItem()
        if item:
            self.storage.remove_bookmark(item.data(1000))
            self._populate()
