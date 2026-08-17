"""
Centrale configuratie en constanten voor Nexus Browser.
"""

APP_NAME = "Nexus Browser"
ORG_NAME = "Nexus"
APP_VERSION = "1.0.0"

# Vereiste User-Agent string (eis #2)
CUSTOM_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

HOME_URL = "https://www.google.com"

# Zoomgrenzen (eis #3 - traploos van 25% tot 500%)
ZOOM_MIN = 0.25
ZOOM_MAX = 5.0
ZOOM_STEP = 0.10
ZOOM_DEFAULT = 1.0

# Opslagpaden (relatief aan de map waarin main.py staat)
DATA_DIR_NAME = "nexus_data"
BOOKMARKS_FILE = "bookmarks.json"
HISTORY_FILE = "history.json"
USERSCRIPTS_DIR = "userscripts"

# Profielnamen (gescheiden persistente opslag voor normaal vs incognito)
PROFILE_NORMAL = "nexus_normal_profile"
# Incognito gebruikt QWebEngineProfile zonder naam -> automatisch off-the-record,
# niets wordt op schijf geschreven (zie core/profiles.py)
