# Nexus Browser

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)

Een op maat gemaakte Chromium-gebaseerde webbrowser, gebouwd met **PySide6** en **QtWebEngine**.

> **Let op**: dit is een persoonlijk/leerproject, geen productie-browser voor dagelijks gebruik
> als hoofdbrowser. Beveiligingsupdates, sandboxing-hardening en dergelijke zijn niet op het
> niveau van Chrome/Firefox zelf.

---

## Waarom PySide6 in plaats van PowerShell/WinForms

WinForms gebruikt de verouderde Trident/EdgeHTML- of losse WebView2-rendering, wat leidt tot
precies de problemen die je tegenkwam: DLL-conflicten, rechtenfouten, en haperende JS/CSS-layouts.

**PySide6 + QtWebEngine** bundelt een volledige, moderne **Chromium-engine** (dezelfde
onderliggende technologie als Google Chrome) rechtstreeks in het Python-package. Geen losse
DLL's om te downloaden, geen registratie-gedoe met Windows — `pip install` en het werkt.

---

## Installatie

### 1. Vereisten
- **Python 3.10, 3.11 of 3.12** (64-bit) — download via [python.org](https://www.python.org/downloads/)
  - Vink tijdens installatie **"Add Python to PATH"** aan.

### 2. Dependency installeren

Open PowerShell of CMD in de projectmap en voer uit:

```bash
pip install -r requirements.txt
```

Dit installeert **PySide6** (± 200-300 MB, bevat de volledige Chromium-engine). Dit duurt de
eerste keer een paar minuten — dat is normaal, er wordt een complete browser-runtime gedownload.

Als je liever handmatig installeert:
```bash
pip install PySide6
```

### 3. Starten

```bash
python main.py
```

Dat is alles. Geen extra DLL's, geen WebView2 runtime nodig, geen rechtenproblemen — QtWebEngine
brengt zijn eigen Chromium-binaries mee in de pip-package.

---

## Projectstructuur

```
browser_project/
├── main.py                     # Entry point - start hier
├── requirements.txt             # Dependencies (PySide6)
├── core/
│   ├── constants.py             # Config: User-Agent, zoom-grenzen, paden
│   ├── profiles.py               # Normaal vs incognito profielbeheer
│   ├── storage.py                # Bookmarks & geschiedenis (JSON-opslag)
│   ├── browser_tab.py            # Eén tabblad/webview (navigatie, zoom)
│   ├── browser_window.py         # Hoofdvenster met volledige toolbar-UI
│   ├── media_discovery.py        # Echte SSDP/DIAL Cast-apparaat detectie
│   └── userscripts.py            # Userscript-manager (extensie-alternatief)
├── ui/
│   ├── theme.py                  # Professioneel donker thema (QSS)
│   ├── bookmarks_panel.py        # Bladwijzer-venster
│   ├── history_panel.py          # Geschiedenis-venster
│   ├── media_dialog.py           # Cast-apparaat zoekvenster
│   ├── extensions_dialog.py      # Userscript-beheer venster
│   └── devtools_panel.py         # Echte Chrome DevTools-inspector
└── nexus_data/                   # Aangemaakt bij eerste run: bookmarks, geschiedenis, userscripts
                                   # (staat in .gitignore — puur lokaal, wordt nooit gecommit)
```

---

## Functie-overzicht (koppeling naar jouw eisen)

| Eis | Implementatie |
|---|---|
| Volledige Chromium-engine | QtWebEngine (echte Chromium, geen emulatie) |
| Specifieke User-Agent | Ingesteld op profiel-niveau in `core/profiles.py` |
| Terug-knop | `BrowserTab.go_back()` via `QWebEngineHistory` |
| Home-knop | `BrowserTab.go_home()` |
| Adresbalk | `QLineEdit` + Enter-detectie, herkent URL's vs zoekopdrachten |
| Zoom 25%-500% traploos | `QWebEngineView.setZoomFactor()`, stappen van 10% |
| Bladwijzer toevoegen | `StorageManager` + JSON-opslag, ster-icoon toont status |
| Geschiedenis | `StorageManager` + venster met dubbelklik-navigatie |
| Incognito-modus | Apart off-the-record `QWebEngineProfile`, geen schijf-writes |
| Extensies-beheer | Userscript-manager (zie toelichting hieronder) |
| mDNS/Media-knop | **Echte** SSDP M-SEARCH discovery naar DIAL/Chromecast-apparaten |
| DevTools | Native Chromium DevTools via `setDevToolsPage()` |

### Belangrijke technische toelichting: "Extensies"

QtWebEngine (en dus élke Python/Node.js-browser die er niet zelf een volledige Chromium-fork
met extensie-API bovenop bouwt) kan geen native `.crx`-Chrome-extensies laden — dat is een
gesloten, Chrome-only API die Google bewust niet aan Chromium Embedded blootstelt. Elke tool die
het tegendeel claimt overdrijft.

Wat ik wél heb gebouwd is een **volledig werkend Userscript-systeem** — exact het mechanisme
waarmee Tampermonkey/Greasemonkey werken. Via `QWebEngineScript`-injectie kun je JavaScript
automatisch laten draaien op elke pagina: ad-blocking, dark mode, custom UI-aanpassingen, etc.
Dit dekt het overgrote deel van praktische extensie-use-cases. Te vinden via de "Extensies"-knop.

### mDNS/Media-knop

Dit stuurt een echt SSDP `M-SEARCH`-multicast-pakket over je lokale netwerk (UDP 239.255.255.250:1900)
met het DIAL service-type — exact hetzelfde protocol dat Chrome zelf gebruikt om Chromecasts en
smart-tv's te vinden. Werkt zolang je op hetzelfde Wi-Fi/LAN-segment zit als het apparaat en je
firewall multicast niet blokkeert.

---

## Bouwen naar een echte .exe

Je kunt Nexus Browser omzetten naar een standalone `.exe` die je (of anderen) zonder
Python-installatie kunnen draaien, met **PyInstaller**.

### 1. PyInstaller installeren

Als je `requirements.txt` opnieuw hebt geïnstalleerd zit dit er al bij. Los installeren kan met:

```powershell
pip install pyinstaller
```

### 2. Bouwen

Er zit een kant-en-klaar `nexus_browser.spec`-bestand in de projectmap. Dit bestand is bewust
NIET een generieke `pyinstaller main.py` — QtWebEngine heeft losse resource-bestanden nodig
(het `QtWebEngineProcess`-subproces, `.pak`-bestanden met fonts/DevTools, taalbestanden) die
zonder specifieke configuratie soms gemist worden. Het spec-bestand gebruikt PyInstaller's
officiële, door de maintainers onderhouden PySide6-hooks om dit automatisch correct te regelen.

Draai vanuit de projectmap:

```powershell
pyinstaller nexus_browser.spec
```

Dit duurt 1-3 minuten. Na afloop vind je:

```
dist/NexusBrowser/NexusBrowser.exe      <- dit is je opstartbare .exe
dist/NexusBrowser/_internal/            <- alle benodigde DLL's en resources (moet ernaast blijven staan)
```

### 3. Draaien

Dubbelklik op `dist/NexusBrowser/NexusBrowser.exe`, of vanaf de command line:

```powershell
dist\NexusBrowser\NexusBrowser.exe
```

**Belangrijk**: de `.exe` werkt alleen als de hele `dist/NexusBrowser/`-map bij elkaar blijft —
de `_internal`-map bevat de Chromium-engine en mag niet los van de `.exe` gekopieerd worden.
Wil je het uitdelen aan iemand anders, zip dan de **hele map** `dist/NexusBrowser/`.

### Eigen icoon toevoegen (optioneel)

Zet een `.ico`-bestand (bijv. `icon.ico`) in de projectmap en pas in `nexus_browser.spec` de regel
`icon=None` aan naar `icon="icon.ico"`, dan opnieuw bouwen.

### Veelvoorkomende build-issues

**"Failed to execute script" bij het starten van de .exe**
→ Bouw eerst met `console=True` in het spec-bestand (tijdelijk) zodat je de foutmelding in een
terminal-venster ziet, in plaats van dat de app stil crasht.

**Antivirus blokkeert de gebouwde .exe of scant 'm heel lang**
→ Onbekende PyInstaller-executables triggeren vaak Windows Defender heuristics (false positive,
komt door hoe PyInstaller executables packaget). Voeg de `dist`-map toe aan uitzonderingen.

**De .exe is heel groot (500+ MB)**
→ Dat is normaal: je bundelt een volledige Chromium-engine. Dit is vergelijkbaar met de
installatiegrootte van Chrome/Edge zelf.

---

## Sneltoetsen

| Actie | Sneltoets |
|---|---|
| Nieuw tabblad | Ctrl+T |
| Tabblad sluiten | Ctrl+W |
| Terug / Vooruit | Alt+Links / Alt+Rechts |
| Herladen | Ctrl+R / F5 |
| DevTools | F12 |

---

## Bekende beperkingen

- **Extensies**: zoals hierboven toegelicht — geen native `.crx`-ondersteuning, wel userscripts.
- **mDNS-scan**: werkt alleen binnen hetzelfde netwerksegment; bedrijfsnetwerken met client-isolatie
  blokkeren dit soms.
- **Eerste opstart**: PySide6/QtWebEngine downloadt/initialiseert de Chromium-binaries; de allereerste
  keer starten kan 5-10 seconden langzamer zijn dan daarna.

---

## Troubleshooting

**"ModuleNotFoundError: No module named 'PySide6'"**
→ Je hebt `pip install -r requirements.txt` nog niet (succesvol) gedraaid. Check met `pip show PySide6`.

**Applicatie start niet / crasht direct**
→ Controleer of je 64-bit Python gebruikt (`python -c "import platform; print(platform.architecture())"`).
QtWebEngine ondersteunt geen 32-bit Python.

**Antivirus/Windows Defender blokkeert het**
→ Soms vlaggen antivirusscanners onbekende Python-executables. Dit is een false positive; voeg de
projectmap toe aan uitzonderingen indien nodig.

---

## Bijdragen

Pull requests zijn welkom. Zie [CONTRIBUTING.md](CONTRIBUTING.md) voor de setup en richtlijnen.

## Licentie

Dit project is gelicenseerd onder de MIT-licentie — zie [LICENSE](LICENSE) voor de volledige tekst.
#   N e x u s - B r o w s e r  
 #   G r o t e - f n  
 