"""
Profielbeheer: normaal profiel (persistent, met cookies/cache op schijf)
en incognito-profiel (off-the-record, niets wordt bewaard).

QtWebEngine regelt dit via QWebEngineProfile:
- Een profiel MET naam + PersistentCookiesPolicy.ForcePersistentCookies
  schrijft cookies/cache naar schijf -> normaal gedrag.
- Een profiel ZONDER naam (of expliciet off-the-record) bewaart NIETS
  na afsluiten -> incognito.
"""
import os
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings

from core.constants import CUSTOM_USER_AGENT, DATA_DIR_NAME, PROFILE_NORMAL


def _data_dir():
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), DATA_DIR_NAME)
    os.makedirs(base, exist_ok=True)
    return base


def _apply_common_settings(profile: QWebEngineProfile):
    """Past de vereiste User-Agent en algemene webinstellingen toe op een profiel."""
    profile.setHttpUserAgent(CUSTOM_USER_AGENT)

    settings = profile.settings()
    settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
    settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, True)
    settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
    settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, True)
    settings.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
    settings.setAttribute(QWebEngineSettings.WebAttribute.ScreenCaptureEnabled, True)
    settings.setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
    settings.setAttribute(QWebEngineSettings.WebAttribute.AllowRunningInsecureContent, False)
    settings.setAttribute(QWebEngineSettings.WebAttribute.WebRTCPublicInterfacesOnly, False)


_normal_profile = None
_incognito_profile = None


def get_normal_profile() -> QWebEngineProfile:
    """Persistent profiel: cookies, cache en localStorage blijven bewaard op schijf."""
    global _normal_profile
    if _normal_profile is None:
        _normal_profile = QWebEngineProfile(PROFILE_NORMAL)
        storage_path = os.path.join(_data_dir(), "profile_storage")
        cache_path = os.path.join(_data_dir(), "profile_cache")
        os.makedirs(storage_path, exist_ok=True)
        os.makedirs(cache_path, exist_ok=True)

        _normal_profile.setPersistentStoragePath(storage_path)
        _normal_profile.setCachePath(cache_path)
        _normal_profile.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies
        )
        _apply_common_settings(_normal_profile)
    return _normal_profile


def get_incognito_profile() -> QWebEngineProfile:
    """
    Off-the-record profiel: GEEN geschiedenis, GEEN cookies, GEEN cache op schijf.
    Wordt elke keer opnieuw aangemaakt (leeg) bij het openen van een incognito-venster,
    en compleet weggegooid (garbage collected) bij sluiten.
    """
    global _incognito_profile
    # Altijd een verse, naamloze profile -> QtWebEngine behandelt dit automatisch
    # als off-the-record (alles blijft in het geheugen, nooit op schijf).
    _incognito_profile = QWebEngineProfile()  # geen naam = off-the-record
    _incognito_profile.setPersistentCookiesPolicy(
        QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies
    )
    _apply_common_settings(_incognito_profile)
    return _incognito_profile
