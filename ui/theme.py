"""
Visuele stijl van Nexus Browser - een strak, donker, modern thema
(vergelijkbaar met de esthetiek van moderne Chromium-browsers).
"""

STYLESHEET = """
QMainWindow {
    background-color: #1e1f22;
}

QToolBar {
    background-color: #2b2d31;
    border: none;
    padding: 6px;
    spacing: 6px;
}

QToolBar QToolButton {
    background-color: transparent;
    border-radius: 6px;
    padding: 6px;
    color: #e3e5e8;
}

QToolBar QToolButton:hover {
    background-color: #3a3d42;
}

QToolBar QToolButton:pressed {
    background-color: #4752c4;
}

QLineEdit {
    background-color: #1e1f22;
    border: 1px solid #3a3d42;
    border-radius: 8px;
    padding: 6px 12px;
    color: #f2f3f5;
    font-size: 13px;
    selection-background-color: #5865f2;
}

QLineEdit:focus {
    border: 1px solid #5865f2;
}

QLabel {
    color: #b5bac1;
    font-size: 12px;
}

QTabWidget::pane {
    border: none;
    background-color: #1e1f22;
}

QTabBar::tab {
    background-color: #232428;
    color: #b5bac1;
    padding: 8px 16px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 2px;
    min-width: 120px;
    max-width: 220px;
}

QTabBar::tab:selected {
    background-color: #1e1f22;
    color: #ffffff;
    border-bottom: 2px solid #5865f2;
}

QTabBar::tab:hover:!selected {
    background-color: #2b2d31;
}

QTabBar::close-button {
    subcontrol-position: right;
}

QStatusBar {
    background-color: #2b2d31;
    color: #949ba4;
    border-top: 1px solid #1e1f22;
}

QDialog {
    background-color: #232428;
    color: #f2f3f5;
}

QListWidget {
    background-color: #1e1f22;
    border: 1px solid #3a3d42;
    border-radius: 6px;
    color: #f2f3f5;
    padding: 4px;
}

QListWidget::item {
    padding: 8px;
    border-radius: 4px;
}

QListWidget::item:selected {
    background-color: #5865f2;
}

QListWidget::item:hover:!selected {
    background-color: #3a3d42;
}

QPushButton {
    background-color: #5865f2;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #4752c4;
}

QPushButton:disabled {
    background-color: #3a3d42;
    color: #6d6f78;
}

QTextEdit, QPlainTextEdit {
    background-color: #1e1f22;
    border: 1px solid #3a3d42;
    border-radius: 6px;
    color: #f2f3f5;
    font-family: 'Consolas', 'Courier New', monospace;
    padding: 6px;
}

QCheckBox {
    color: #f2f3f5;
    padding: 4px;
}

QScrollBar:vertical {
    background: #1e1f22;
    width: 10px;
}

QScrollBar::handle:vertical {
    background: #4a4d52;
    border-radius: 5px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover {
    background: #5865f2;
}
"""

# Extra rode/paarse accent-overlay wanneer incognito actief is,
# zodat visueel volstrekt duidelijk is dat je in incognito zit.
INCOGNITO_OVERRIDE = """
QToolBar {
    background-color: #2d1f33;
    border-bottom: 2px solid #8e44ad;
}
QLineEdit {
    background-color: #1a1220;
    border: 1px solid #8e44ad;
}
"""
