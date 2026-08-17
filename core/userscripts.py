"""
Userscript Manager - het "Extensies"-systeem van Nexus Browser.

BELANGRIJKE TOELICHTING:
QtWebEngine (en dus geen enkele PySide6/PyQt6-browser) kan native Chrome-
extensies (.crx, Manifest V3) laden - dat is een Chrome-only, closed-source
API die Google niet aan Chromium Embedded blootstelt. Elke tool die anders
beweert liegt.

Wat WEL volledig werkt: QWebEngineScript injectie. Dit is exact het mechanisme
waarmee tools als Tampermonkey/Greasemonkey userscripts draaien. Je kunt
hiermee elk stukje JavaScript automatisch laten draaien op elke pagina (of
op specifieke domeinen), wat 90% van wat mensen "extensies" noemen dekt:
ad-blocking regels, dark-mode-injectie, custom UI-aanpassingen, auto-fill
scripts, etc.

Scripts worden opgeslagen als losse .js bestanden in nexus_data/userscripts/.
"""
import os
import json
from dataclasses import dataclass, asdict
from typing import List

from PySide6.QtWebEngineCore import QWebEngineScript, QWebEngineProfile

from core.constants import DATA_DIR_NAME, USERSCRIPTS_DIR


def _scripts_dir():
    base = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        DATA_DIR_NAME,
        USERSCRIPTS_DIR,
    )
    os.makedirs(base, exist_ok=True)
    return base


def _meta_path():
    return os.path.join(_scripts_dir(), "_meta.json")


@dataclass
class UserscriptMeta:
    filename: str
    name: str
    enabled: bool


class UserscriptManager:
    def __init__(self):
        self._meta: List[UserscriptMeta] = []
        self._load_meta()

    def _load_meta(self):
        path = _meta_path()
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                self._meta = [UserscriptMeta(**m) for m in raw]
            except (json.JSONDecodeError, OSError, TypeError):
                self._meta = []

    def _save_meta(self):
        with open(_meta_path(), "w", encoding="utf-8") as f:
            json.dump([asdict(m) for m in self._meta], f, indent=2, ensure_ascii=False)

    def list_scripts(self) -> List[UserscriptMeta]:
        return list(self._meta)

    def add_script(self, name: str, code: str) -> UserscriptMeta:
        filename = f"{name.replace(' ', '_').lower()}.js"
        path = os.path.join(_scripts_dir(), filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)
        meta = UserscriptMeta(filename=filename, name=name, enabled=True)
        self._meta = [m for m in self._meta if m.filename != filename]
        self._meta.append(meta)
        self._save_meta()
        return meta

    def remove_script(self, filename: str):
        path = os.path.join(_scripts_dir(), filename)
        if os.path.exists(path):
            os.remove(path)
        self._meta = [m for m in self._meta if m.filename != filename]
        self._save_meta()

    def set_enabled(self, filename: str, enabled: bool):
        for m in self._meta:
            if m.filename == filename:
                m.enabled = enabled
        self._save_meta()

    def apply_to_profile(self, profile: QWebEngineProfile):
        """Injecteert alle ingeschakelde userscripts in het gegeven profiel."""
        script_collection = profile.scripts()
        # Verwijder oude Nexus-userscripts voordat we opnieuw injecteren (voorkomt duplicaten)
        for existing in list(script_collection.find("nexus-userscript")):
            script_collection.remove(existing)

        for meta in self._meta:
            if not meta.enabled:
                continue
            path = os.path.join(_scripts_dir(), meta.filename)
            if not os.path.exists(path):
                continue
            with open(path, "r", encoding="utf-8") as f:
                code = f.read()

            script = QWebEngineScript()
            script.setName("nexus-userscript")
            script.setSourceCode(code)
            script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
            script.setWorldId(QWebEngineScript.ScriptWorldId.ApplicationWorld)
            script.setRunsOnSubFrames(False)
            script_collection.insert(script)
