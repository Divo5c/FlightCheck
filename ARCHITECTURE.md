# FlightCheck - Architekturplan

## Übersicht

FlightCheck ist eine lokale Desktop-App für RC-Piloten zur Verwaltung von Flugzeugprofilen, Checklisten und Flugprotokollen.

## Technologie-Stack

- **Python 3.13+**
- **PyQt6** für die GUI
- **SQLite** für lokale Datenspeicherung
- **pytest** für Tests

## Modulstruktur

```
flightcheck/
├── __init__.py
├── main.py                 # Einstiegspunkt
├── config.py               # Konfiguration
├── database/
│   ├── __init__.py
│   ├── models.py           # SQLAlchemy Models / Dataclasses
│   ├── repository.py       # Datenbank-Operationen (CRUD)
│   └── schema.sql          # SQL-Schema
├── ui/
│   ├── __init__.py
│   ├── main_window.py      # Hauptfenster
│   ├── aircraft_dialog.py  # Dialog für Flugzeugprofile
│   ├── checklist_dialog.py # Dialog für Checklisten
│   ├── flight_dialog.py    # Dialog für Flugprotokoll
│   ├── widgets/
│   │   ├── __init__.py
│   │   ├── aircraft_list.py
│   │   ├── checklist_widget.py
│   │   └── statistics_widget.py
│   └── styles.py           # QSS Styles
├── logic/
│   ├── __init__.py
│   ├── checklist_validator.py  # Validierung der Checklisten
│   └── flight_statistics.py    # Flugzeit-Statistiken
└── tests/
    ├── __init__.py
    ├── test_database.py
    ├── test_checklist_validator.py
    └── test_flight_statistics.py
```

## Datenbankschema

### aircraft (Flugzeugprofile)

- id (INTEGER PRIMARY KEY)
- name (TEXT NOT NULL)
- type (TEXT) - z.B. "Multicopter", "Flächenmodell", "Hubschrauber"
- weight (REAL) - Gewicht in Gramm
- battery_type (TEXT) - z.B. "LiPo 4S", "LiIon 6S"
- notes (TEXT)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)

### checklist_items (Checklistenpunkte)

- id (INTEGER PRIMARY KEY)
- aircraft_id (INTEGER, FOREIGN KEY)
- title (TEXT NOT NULL)
- description (TEXT)
- is_mandatory (BOOLEAN DEFAULT 0) - Pflichtpunkt
- sort_order (INTEGER DEFAULT 0)
- category (TEXT) - z.B. "Pre-Flight", "Post-Flight"
- created_at (TIMESTAMP)

### flights (Flugprotokolle)

- id (INTEGER PRIMARY KEY)
- aircraft_id (INTEGER, FOREIGN KEY)
- flight_date (DATE NOT NULL)
- flight_time (INTEGER) - Flugzeit in Sekunden
- location (TEXT)
- weather (TEXT)
- battery_used (TEXT)
- notes (TEXT)
- created_at (TIMESTAMP)

### checklist_results (Ergebnisse der Checklisten pro Flug)

- id (INTEGER PRIMARY KEY)
- flight_id (INTEGER, FOREIGN KEY)
- checklist_item_id (INTEGER, FOREIGN KEY)
- is_checked (BOOLEAN DEFAULT 0)
- checked_at (TIMESTAMP)

## UI-Flow

1. **Hauptfenster** (MainWindow)
   - Linke Seite: Flugzeugliste mit Buttons (Neu, Bearbeiten, Löschen)
   - Rechte Seite: Tabs für "Checkliste", "Flug starten", "Statistik"
2. **Flugzeug-Dialog** (AircraftDialog)
   - Formular für Name, Typ, Gewicht, Akku-Typ, Notizen

3. **Checklisten-Dialog** (ChecklistDialog)
   - Liste der Checklistenpunkte mit Drag-and-Drop für Reihenfolge
   - Hinzufügen/Bearbeiten/Löschen von Punkten
   - Pflichtpunkt-Markierung

4. **Flug-Dialog** (FlightDialog)
   - Vor dem Flug: Checkliste anzeigen, Punkte abhaken
   - "Flug starten" Button nur aktiv wenn alle Pflichtpunkte abgehakt
   - Nach dem Flug: Flugzeit, Ort, Wetter, Akku, Notizen eingeben

5. **Statistik-Widget** (StatisticsWidget)
   - Anzahl Flüge gesamt
   - Gesamte Flugzeit
   - Pro Flugzeug: Anzahl Flüge, Flugzeit
   - Letzte Flüge Liste

## Validierungslogik

### Checklistenvalidierung

- `can_start_flight(aircraft_id)` → bool
  - Prüft ob alle Pflichtpunkte (is_mandatory=1) für das Flugzeug abgehakt sind
  - Gibt True zurück wenn Flug gestartet werden darf

### Flugzeitstatistik

- `get_total_flights()` → int
- `get_total_flight_time()` → int (Sekunden)
- `get_flights_by_aircraft(aircraft_id)` → List[Flight]
- `get_flight_time_by_aircraft(aircraft_id)` → int

## Test-Strategie

1. **Datenbank-Tests** (test_database.py)
   - CRUD für Aircraft
   - CRUD für ChecklistItems
   - CRUD für Flights
   - Foreign Key Constraints
   - Transaktionen

2. **Checklistenvalidierung** (test_checklist_validator.py)
   - Keine Pflichtpunkte → Flug erlaubt
   - Alle Pflichtpunkte abgehakt → Flug erlaubt
   - Mindestens ein Pflichtpunkt nicht abgehakt → Flug verboten
   - Nur optionale Punkte abgehakt → Flug verboten wenn Pflichtpunkte existieren

3. **Flugzeitstatistik** (test_flight_statistics.py)
   - Leere DB → 0 Flüge, 0 Zeit
   - Ein Flug → korrekte Werte
   - Mehrere Flüge → Summe korrekt
   - Filter nach Flugzeug → korrekte Werte
