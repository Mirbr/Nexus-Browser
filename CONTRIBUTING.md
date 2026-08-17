# Bijdragen aan Nexus Browser

Bedankt voor je interesse om bij te dragen!

## Setup voor development

```bash
git clone https://github.com/JOUW-GEBRUIKERSNAAM/nexus-browser.git
cd nexus-browser
pip install -r requirements.txt
python main.py
```

## Pull requests

1. Fork de repository
2. Maak een branch: `git checkout -b feature/mijn-feature`
3. Commit je wijzigingen met een duidelijke boodschap
4. Zorg dat `python -m py_compile main.py core/*.py ui/*.py` slaagt zonder fouten
5. Open een pull request tegen `main` met een korte uitleg van wat en waarom

## Codestijl

- Volg de bestaande structuur: UI-logica in `ui/`, kernlogica in `core/`
- Nederlandse comments/docstrings zijn prima (huidige conventie in dit project), Engelse variabele-/functienamen
- Houd wijzigingen gefocust — één feature/fix per pull request

## Bug melden

Gebruik het bug report-template onder "Issues" en voeg waar mogelijk de volledige terminal-output toe.
