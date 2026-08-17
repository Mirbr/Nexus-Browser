"""
Media/Cast-venster: zoekt echte DIAL/Chromecast-apparaten op het lokale netwerk
via SSDP-discovery (zie core/media_discovery.py) en toont ze in een lijst.

Draait de netwerk-scan in een QThread zodat de UI niet bevriest tijdens het zoeken.
"""
from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QPushButton,
    QHBoxLayout, QLabel
)

from core.media_discovery import discover_devices, MediaDevice


class DiscoveryWorker(QThread):
    finished_with_results = Signal(list)

    def run(self):
        devices = discover_devices(timeout=3.0)
        self.finished_with_results.emit(devices)


class MediaDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Streamen naar apparaat")
        self.resize(450, 400)

        layout = QVBoxLayout(self)
        self.status_label = QLabel("Zoeken naar Cast-apparaten op je netwerk (SSDP/DIAL)…")
        layout.addWidget(self.status_label)

        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget)

        btn_row = QHBoxLayout()
        self.rescan_btn = QPushButton("Opnieuw zoeken")
        self.rescan_btn.clicked.connect(self._start_scan)
        btn_row.addWidget(self.rescan_btn)
        close_btn = QPushButton("Sluiten")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

        self._worker = None
        self._start_scan()

    def _start_scan(self):
        self.list_widget.clear()
        self.status_label.setText("Zoeken naar Cast-apparaten op je netwerk (SSDP/DIAL)…")
        self.rescan_btn.setEnabled(False)

        self._worker = DiscoveryWorker()
        self._worker.finished_with_results.connect(self._on_results)
        self._worker.start()

    def _on_results(self, devices: list):
        self.rescan_btn.setEnabled(True)
        if not devices:
            self.status_label.setText(
                "Geen Cast-apparaten gevonden. Zorg dat je op hetzelfde "
                "Wi-Fi-netwerk zit als je Chromecast/smart-tv en probeer opnieuw."
            )
            return

        self.status_label.setText(f"{len(devices)} apparaat/apparaten gevonden:")
        for device in devices:
            item = QListWidgetItem(f"{device.friendly_name}\n{device.location}")
            self.list_widget.addItem(item)
