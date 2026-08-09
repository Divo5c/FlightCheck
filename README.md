# FlightCheck

**FlightCheck** ist eine lokale Desktop-App für RC-Piloten zur Verwaltung von Flugzeugprofilen, Checklisten und Flugprotokollen.

![FlightCheck Screenshot](docs/screenshot.png)

## Funktionen

- ✈️ **Flugzeugprofile** erstellen, bearbeiten und löschen
- 📋 **Individuelle Checklisten** pro Flugzeug mit Kategorien und Sortierung
- ⚠️ **Pflichtpunkte** - Flugstart nur möglich wenn alle Pflichtpunkte abgehakt sind
- 📝 **Flugprotokolle** mit Datum, Flugzeit, Ort, Wetter, Akku und Notizen
- 📊 **Statistiken** - Gesamtflüge, Gesamtflugzeit, pro Flugzeug, letzte Flüge
- 💾 **Lokale SQLite-Datenbank** - Keine Cloud, keine API-Keys, volle Datensouveränität
- 🌙 **Dunkelmodus** für angenehmes Arbeiten
- 📤 **Import/Export** der Datenbank für Backups

## Anforderungen

- Python 3.13+
- PyQt6

## Installation

### 1. Repository klonen

```bash
git clone <repository-url>
cd flightcheck
```

### 2. Virtuelle Umgebung erstellen (empfohlen)

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
```

### 3. Abhängigkeiten installieren

```bash
pip install -e ".[dev]"
```

Oder nur für die App:

```bash
pip install -e .
```

## Starten

```bash
python -m flightcheck
```

Oder direkt:

```bash
python flightcheck/main.py
```

## Entwicklung

### Tests ausführen

```bash
# Alle Tests
pytest

# Mit Coverage
pytest --cov=flightcheck

# Spezifische Test-Datei
pytest flightcheck/tests/test_database.py -v
```

### Code-Qualität

```bash
# Linting (falls ruff installiert)
ruff check flightcheck/

# Formatierung
ruff format flightcheck/
```

## Projektstruktur

```
flightcheck/
├── main.py                 # Einstiegspunkt
├── config.py               # Konfiguration
├── database/
│   ├── __init__.py
│   ├── models.py           # Dataclasses (Aircraft, ChecklistItem, Flight, ChecklistResult)
│   ├── repository.py       # CRUD-Operationen & Statistiken
│   └── schema.sql          # SQL-Schema
├── logic/
│   ├── __init__.py
│   ├── checklist_validator.py  # Validierung der Checklisten
│   └── flight_statistics.py    # Flugzeit-Statistiken
├── ui/
│   ├── __init__.py
│   ├── main_window.py      # Hauptfenster
│   ├── aircraft_dialog.py  # Dialog für Flugzeugprofile
│   ├── checklist_dialog.py # Dialog für Checklisten-Verwaltung
│   ├── flight_dialog.py    # Dialog für Flugprotokoll (Pre-Flight + Post-Flight)
│   ├── styles.py           # QSS Styles (Light/Dark)
│   └── widgets/
│       ├── __init__.py
│       ├── aircraft_list.py      # Flugzeugliste links
│       ├── checklist_widget.py   # Checklisten-Anzeige
│       └── statistics_widget.py  # Statistik-Tab
└── tests/
    ├── __init__.py
    ├── test_database.py
    ├── test_checklist_validator.py
    └── test_flight_statistics.py
```

## Datenbank

Die SQLite-Datenbank wird automatisch im Benutzerverzeichnis erstellt:

- **Windows**: `%USERPROFILE%\.flightcheck\flightcheck.db`
- **Linux/macOS**: `~/.flightcheck/flightcheck.db`

### Schema

- **aircraft** - Flugzeugprofile (Name, Typ, Gewicht, Akku, Notizen)
- **checklist_items** - Checklistenpunkte pro Flugzeug (Titel, Beschreibung, Pflicht, Kategorie, Reihenfolge)
- **flights** - Flugprotokolle (Datum, Zeit, Ort, Wetter, Akku, Notizen)
- **checklist_results** - Abgehakte Punkte pro Flug

## Nutzung

### 1. Flugzeug anlegen

- Klicke auf **"Neues Flugzeug"** (Toolbar, Menü oder `Ctrl+N`)
- Name ist Pflichtfeld, Typ, Gewicht, Akku und Notizen sind optional

### 2. Checkliste verwalten

- Wähle ein Flugzeug in der Liste aus
- Klicke auf **"Checkliste verwalten"** (Toolbar, Menü oder `Ctrl+L`)
- Füge Punkte hinzu: Titel, Beschreibung, Kategorie, **Pflichtpunkt-Markierung**, Reihenfolge
- Per Drag-and-Drop Reihenfolge ändern

### 3. Flug durchführen

- Wähle Flugzeug aus
- Klicke **"Neuer Flug"** (Toolbar, Menü oder `Ctrl+F`)
- **Tab "Pre-Flight"**: Alle Checklistenpunkte abhaken
  - ⚠️ **Pflichtpunkte** (rot markiert) **müssen** alle abgehakt sein
  - Button "Flug starten" wird erst aktiv wenn alle Pflichtpunkte ✓
- **Tab "Flugdaten"**: Nach dem Flug Zeit, Ort, Wetter, Akku, Notizen eintragen
- Mit **OK** speichern

### 4. Statistiken ansehen

- Tab **"Statistik"** zeigt:
  - Gesamtflüge, Gesamtflugzeit, Durchschnitt
  - Pro Flugzeug: Anzahl Flüge, Gesamtzeit, Ø Zeit
  - Letzte 20 Flüge mit Details

## Tastenkürzel

| Kürzel   | Aktion               |
| -------- | -------------------- |
| `Ctrl+N` | Neues Flugzeug       |
| `Ctrl+F` | Neuer Flug           |
| `Ctrl+L` | Checkliste verwalten |
| `F5`     | Aktualisieren        |
| `Ctrl+Q` | Beenden              |

## Dark Mode

Menü **Ansicht → Dunkler Modus** oder Toolbar-Button.

## Backup & Restore

- **Export**: Menü _Datei → Datenbank exportieren..._ → `.db` Datei speichern
- **Import**: Menü _Datei → Datenbank importieren..._ → `.db` Datei wählen (überschreibt aktuelle DB!)

## Lizenz

MIT License - Siehe [LICENSE](LICENSE)

## Beitragen

1. Fork das Repository
2. Feature Branch erstellen (`git checkout -b feature/amazing-feature`)
3. Committen (`git commit -m 'Add amazing feature'`)
4. Pushen (`git push origin feature/amazing-feature`)
5. Pull Request öffnen

## Changelog

### v1.0.0 (2024)

- Erste Version
- Flugzeugprofile, Checklisten, Flugprotokolle
- Pflichtpunkt-Validierung
- Statistiken
- Dark Mode
- Import/Export
