"""
Geschiedenis-venster: toont bezochte URL's met tijdstip, dubbelklikken opent de URL.
"""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QPushButton,
    QHBoxLayout, QLabel
)

from core.storage import StorageManager


class HistoryDialog(QDialog):
    urlSelected = Signal(str)

    def __init__(self, storage: StorageManager, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.setWindowTitle("Geschiedenis")
        self.resize(550, 550)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Bezochte pagina's — dubbelklik om opnieuw te openen"))

        self.list_widget = QListWidget()
        self.list_widget.itemDoubleClicked.connect(self._on_item_activated)
        layout.addWidget(self.list_widget)

        btn_row = QHBoxLayout()
        clear_btn = QPushButton("Wis geschiedenis")
        clear_btn.clicked.connect(self._clear)
        btn_row.addWidget(clear_btn)
        close_btn = QPushButton("Sluiten")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

        self._populate()

    def _populate(self):
        self.list_widget.clear()
        for h in self.storage.get_history():
            ts = h["visited"].replace("T", " ")
            item = QListWidgetItem(f"{h['title']}\n{h['url']}  ·  {ts}")
            item.setData(1000, h["url"])
            self.list_widget.addItem(item)

    def _on_item_activated(self, item: QListWidgetItem):
        url = item.data(1000)
        self.urlSelected.emit(url)
        self.accept()

    def _clear(self):
        self.storage.clear_history()
        self._populate()
