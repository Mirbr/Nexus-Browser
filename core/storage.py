"""
Opslag voor bladwijzers (bookmarks) en geschiedenis (history).

Belangrijk gedrag:
- In normale modus: alles wordt weggeschreven naar JSON-bestanden op schijf.
- In incognito-modus: een StorageManager-instantie wordt gebruikt die NOOIT
  naar schijf schrijft (alleen in-memory lists), en die bij het sluiten van
  het incognito-venster simpelweg wordt weggegooid.
"""
import json
import os
from datetime import datetime
from typing import List, Dict

from core.constants import DATA_DIR_NAME, BOOKMARKS_FILE, HISTORY_FILE


def _data_dir():
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), DATA_DIR_NAME)
    os.makedirs(base, exist_ok=True)
    return base


class StorageManager:
    """
    persist=True  -> schrijft naar JSON op schijf (normale modus)
    persist=False -> houdt alles alleen in het geheugen (incognito modus)
    """

    def __init__(self, persist: bool = True):
        self.persist = persist
        self._bookmarks: List[Dict] = []
        self._history: List[Dict] = []

        if self.persist:
            self._load()

    # ---------- Bestanden lezen/schrijven ----------

    def _bookmarks_path(self):
        return os.path.join(_data_dir(), BOOKMARKS_FILE)

    def _history_path(self):
        return os.path.join(_data_dir(), HISTORY_FILE)

    def _load(self):
        try:
            if os.path.exists(self._bookmarks_path()):
                with open(self._bookmarks_path(), "r", encoding="utf-8") as f:
                    self._bookmarks = json.load(f)
        except (json.JSONDecodeError, OSError):
            self._bookmarks = []

        try:
            if os.path.exists(self._history_path()):
                with open(self._history_path(), "r", encoding="utf-8") as f:
                    self._history = json.load(f)
        except (json.JSONDecodeError, OSError):
            self._history = []

    def _save_bookmarks(self):
        if not self.persist:
            return
        with open(self._bookmarks_path(), "w", encoding="utf-8") as f:
            json.dump(self._bookmarks, f, indent=2, ensure_ascii=False)

    def _save_history(self):
        if not self.persist:
            return
        with open(self._history_path(), "w", encoding="utf-8") as f:
            json.dump(self._history, f, indent=2, ensure_ascii=False)

    # ---------- Bookmarks API ----------

    def add_bookmark(self, title: str, url: str):
        if any(b["url"] == url for b in self._bookmarks):
            return  # geen duplicaten
        self._bookmarks.append({
            "title": title or url,
            "url": url,
            "added": datetime.now().isoformat(timespec="seconds"),
        })
        self._save_bookmarks()

    def remove_bookmark(self, url: str):
        self._bookmarks = [b for b in self._bookmarks if b["url"] != url]
        self._save_bookmarks()

    def is_bookmarked(self, url: str) -> bool:
        return any(b["url"] == url for b in self._bookmarks)

    def get_bookmarks(self) -> List[Dict]:
        return list(reversed(self._bookmarks))

    # ---------- History API ----------

    def add_history(self, title: str, url: str):
        if url.startswith(("about:", "chrome:", "data:")):
            return
        self._history.append({
            "title": title or url,
            "url": url,
            "visited": datetime.now().isoformat(timespec="seconds"),
        })
        # Beperk geschiedenis tot laatste 2000 items om bestand niet oneindig te laten groeien
        if len(self._history) > 2000:
            self._history = self._history[-2000:]
        self._save_history()

    def get_history(self) -> List[Dict]:
        return list(reversed(self._history))

    def clear_history(self):
        self._history = []
        self._save_history()
