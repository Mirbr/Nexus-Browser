# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec-bestand voor Nexus Browser.

PyInstaller heeft OFFICIËLE, door de maintainers onderhouden hooks voor
PySide6.QtWebEngineCore en PySide6.QtWebEngineWidgets. Die regelen automatisch:
- Het QtWebEngineProcess-subproces (verplicht voor Chromium)
- resources/*.pak bestanden (fonts, DevTools-frontend, ICU-data)
- Taalbestanden (locales)

Dit spec-bestand vertrouwt daarop in plaats van paden handmatig te reconstrueren,
wat op elk platform (Windows/macOS/Linux) betrouwbaarder is.

Gebruik:
    pyinstaller nexus_browser.spec

Resultaat:
    dist/NexusBrowser/NexusBrowser.exe   (+ alle benodigde DLL's/resources ernaast)
"""

block_cipher = None

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        "PySide6.QtWebEngineCore",
        "PySide6.QtWebEngineWidgets",
        "PySide6.QtNetwork",
        "PySide6.QtPrintSupport",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="NexusBrowser",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=None,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="NexusBrowser",
)
