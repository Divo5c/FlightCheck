from pathlib import Path
import json
import os
from typing import Callable

# Support overriding config dir (useful for tests)
_CONFIG_DIR_ENV = "FLIGHTCHECK_CONFIG_DIR"

_OBSERVERS: list[Callable[[], None]] = []

_TRANSLATIONS = {
    "de": {
        # Menus
        "menu.file": "&Datei",
        "menu.edit": "&Bearbeiten",
        "menu.view": "&Ansicht",
        "menu.help": "&Hilfe",
        "menu.language": "Sprache",
        "app.title": "FlightCheck - RC Pilot Checklisten & Flugprotokoll",
        "toolbar.main": "Haupt-Toolbar",
        "status.ready": "Bereit",
        "status.current_aircraft": "Aktuell: {name}",
        "msg.aircraft_selected": "Flugzeug '{name}' ausgewählt",
        "msg.flight_saved": "Flug erfolgreich gespeichert",
        "msg.checklist_updated": "Checkliste aktualisiert",
        "status.refreshed": "Aktualisiert",
        # File menu
        "menu.new_aircraft": "Neues Flugzeug",
        "menu.new_flight": "Neuer Flug",
        "menu.export_db": "Datenbank exportieren...",
        "menu.import_db": "Datenbank importieren...",
        "menu.exit": "Beenden",
        # Edit
        "menu.manage_checklist": "Checkliste verwalten",
        # View
        "menu.refresh": "Aktualisieren",
        "menu.dark_mode": "Dunkler Modus",
        # Help
        "menu.about": "Über FlightCheck",
        # Language options
        "lang.de": "Deutsch",
        "lang.en": "English",
        # Buttons / Toolbar
        "btn.new": "Neu",
        "btn.edit": "Bearbeiten",
        "btn.delete": "Löschen",
        "btn.new_flight": "✈ Neuer Flug",
        "btn.start_flight": "✈ Flug starten",
        "btn.manage_checklist": "Checkliste verwalten",
        "btn.export": "Export",
        "btn.delete_flight": "Löschen",
        "btn.edit_flight": "Bearbeiten",
        # Dialog titles and labels
        "title.new_aircraft": "Neues Flugzeug",
        "title.edit_aircraft": "Flugzeug bearbeiten",
        "title.new_flight": "Neuer Flug",
        "title.edit_flight": "Flug bearbeiten",
        "title.checklist_manage": "Checkliste verwalten",
        "title.checklist_item_new": "Neuer Checklistenpunkt",
        "title.checklist_item_edit": "Checklistenpunkt bearbeiten",
        "label.name": "Name *:",
        "label.type": "Typ:",
        "label.weight": "Gewicht:",
        "label.battery": "Akku-Typ:",
        "label.notes": "Notizen:",
        "label.date": "Datum *:",
        "label.flight_time": "Flugzeit *:",
        "label.location": "Ort:",
        "label.weather": "Wetter:",
        "label.battery_used": "Akku:",
        "label.notes_short": "Notizen:",
        "hint.required": "* Pflichtfeld",
        # Generic UI
        "title.error": "Fehler",
        "btn.ok": "OK",
        "btn.cancel": "Abbrechen",
        "tab.preflight": "✓ Pre-Flight",
        "tab.flight_data": "📋 Flugdaten",
        "title.preflight": "Pre-Flight",
        "title.flight_data": "Flugdaten",
        "label.date_required": "Datum *:",
        "label.flight_time_required": "Flugzeit *:",
        "ph.location_example": "z.B. Flugplatz Musterstadt, Eigenes Grundstück",
        "ph.weather": "Wegen auswählen oder eingeben",
        "ph.battery_example": "z.B. LiPo 4S 1500mAh #1",
        "ph.notes": "Notizen zum Flug...",
        "msg.no_checklist_defined": "Keine Checklistenpunkte definiert.\nKlicken Sie im Hauptfenster auf 'Checkliste verwalten'.",
        "msg.no_checklist_info": "⚠ Keine Checkliste definiert - Flug kann ohne Prüfung gestartet werden",
        "msg.checklist_summary": "{count} Checklistenpunkte ({mandatory_count} Pflichtpunkte) - Alle Pflichtpunkte müssen abgehakt sein, um den Flug zu starten.",
        "label.mandatory_marker": "⚠ PFLICHT",
        "label.mandatory_item": "Pflichtpunkt",
        "label.order": "Reihenfolge:",
        "ph.checklist_title": "z.B. Propeller prüfen, Akku laden, etc.",
        "ph.checklist_description": "Optionale Beschreibung...",
        "option.category.preflight": "Pre-Flight",
        "option.category.postflight": "Post-Flight",
        "option.category.maintenance": "Wartung",
        "option.category.other": "Sonstiges",
        "option.weather.sunny": "Sonnig",
        "option.weather.partly_cloudy": "Teilweise bewölkt",
        "option.weather.cloudy": "Bewölkt",
        "option.weather.light_rain": "Leichter Regen",
        "option.weather.windy": "Windig",
        "option.weather.strong_windy": "Stark windig",
        "option.weather.foggy": "Neblig",
        "option.weather.other": "Sonstiges",
        "option.battery.other": "Sonstiges",
        "file.filter.sqlite": "SQLite-Datenbank (*.db *.sqlite);;Alle Dateien (*)",
        "list.tooltip.required": "Pflicht: Ja",
        "list.tooltip.optional": "Pflicht: Nein",
        "list.tooltip.category": "Kategorie: {category}",
        "list.tooltip.order": "Reihenfolge: {order}",
        "title.flight_dialog_new": "Neuer Flug",
        "title.flight_dialog_edit": "Flug bearbeiten",
        "title.checklist_incomplete": "Checkliste unvollständig",
        "msg.missing_mandatory": "⛔ {count} Pflichtpunkt(e) fehlen",
        "fmt.date_format": "dd.MM.yyyy",
        # Messages
        "msg.name_required": "Bitte geben Sie einen Namen ein.",
        "msg.name_exists": "Ein Flugzeug mit dem Namen '{name}' existiert bereits.",
        "msg.invalid_date": "Bitte geben Sie ein gültiges Datum ein.",
        "msg.invalid_time": "Bitte geben Sie eine Flugzeit > 0 ein.",
        "msg.checklist_incomplete": "Folgende Pflichtpunkte sind nicht abgehakt:\n\n{items}",
        "msg.export_success": "Datenbank erfolgreich exportiert nach:\n{path}",
        "msg.export_failed": "Export fehlgeschlagen:\n{error}",
        "msg.import_success": "Datenbank erfolgreich importiert",
        "msg.import_failed": "Import fehlgeschlagen:\n{error}",
        "msg.import_warning": "Dies überschreibt die aktuelle Datenbank. Alle aktuellen Daten gehen verloren!\n\nFortfahren?",
        "msg.delete_aircraft_confirm": "Möchten Sie das Flugzeug '{name}' wirklich löschen?\n\nAlle zugehörigen Checklisten und Flugprotokolle werden ebenfalls gelöscht!",
        "msg.dark_mode_enabled": "Dunkler Modus aktiviert",
        "msg.light_mode_enabled": "Heller Modus aktiviert",
        "about.html": "<h3>FlightCheck v1.0.0</h3><p>RC-Pilot Checklisten und Flugprotokoll App</p><p>Entwickelt mit Python und PyQt6</p><p>Lokale SQLite-Datenbank - Keine Cloud, keine API-Keys</p><br><p><b>Funktionen:</b></p><ul><li>Flugzeugprofile verwalten</li><li>Individuelle Checklisten pro Flugzeug</li><li>Pflichtpunkte für sichere Flüge</li><li>Flugprotokolle mit Zeit, Ort, Wetter, Akku</li><li>Statistiken und Übersichten</li></ul>",
        # Statistics
        "stat.overall": "Gesamtstatistik",
        "stat.total_flights": "Gesamtflüge",
        "stat.total_time": "Gesamtflugzeit",
        "stat.avg_time": "Ø Flugzeit",
        "stat.by_aircraft": "Statistik pro Flugzeug",
        "recent.group": "Letzte Flüge",
        "table.headers.aircraft": "Flugzeug",
        "table.headers.flights": "Flüge",
        "table.headers.total_time": "Gesamtzeit",
        "table.headers.avg": "Ø Zeit",
        "table.headers.date": "Datum",
        "table.headers.duration": "Dauer",
        "table.headers.location": "Ort",
        "table.headers.weather": "Wetter",
        "table.headers.battery": "Akku",
    "menu.all_aircraft": "Alle Flugzeuge",
    "title.aircrafts": "Flugzeuge",
    "title.delete_aircraft": "Flugzeug löschen",
    "msg.no_details": "Keine Details verfügbar",
    "title.stats_overview": "Statistikübersicht",
    "ph.aircraft_name_example": "z.B. DJI Mavic 3, Eigenbau Quad, etc.",
    "ph.type_placeholder": "Typ auswählen oder eingeben",
    "type.fixed_wing": "Flächenmodell",
    "type.helicopter": "Hubschrauber",
    "type.vtol": "VTOL",
    "type.fpv": "FPV Racer",
    "type.other": "Sonstiges",
    "ph.notes_aircraft": "Zusätzliche Notizen...",
    },
    "en": {
        # Menus
        "menu.file": "&File",
        "menu.edit": "&Edit",
        "menu.view": "&View",
        "menu.help": "&Help",
        "menu.language": "Language",
        "app.title": "FlightCheck - RC pilot checklists & flight log",
        "toolbar.main": "Main toolbar",
        "status.ready": "Ready",
        "status.current_aircraft": "Current: {name}",
        "msg.aircraft_selected": "Aircraft '{name}' selected",
        "msg.flight_saved": "Flight saved successfully",
        "msg.checklist_updated": "Checklist updated",
        "status.refreshed": "Refreshed",
        # File menu
        "menu.new_aircraft": "New Aircraft",
        "menu.new_flight": "New Flight",
        "menu.export_db": "Export Database...",
        "menu.import_db": "Import Database...",
        "menu.exit": "Exit",
        # Edit
        "menu.manage_checklist": "Manage Checklist",
        # View
        "menu.refresh": "Refresh",
        "menu.dark_mode": "Dark Mode",
        # Help
        "menu.about": "About FlightCheck",
        # Language options
        "lang.de": "Deutsch",
        "lang.en": "English",
        # Buttons / Toolbar
        "btn.new": "New",
        "btn.edit": "Edit",
        "btn.delete": "Delete",
        "btn.new_flight": "✈ New Flight",
        "btn.start_flight": "✈ Start Flight",
        "btn.manage_checklist": "Manage Checklist",
        "btn.export": "Export",
        "btn.delete_flight": "Delete",
        "btn.edit_flight": "Edit",
        # Dialog titles and labels
        "title.new_aircraft": "New Aircraft",
        "title.edit_aircraft": "Edit Aircraft",
        "title.new_flight": "New Flight",
        "title.edit_flight": "Edit Flight",
        "title.checklist_manage": "Manage Checklist",
        "title.checklist_item_new": "New checklist item",
        "title.checklist_item_edit": "Edit checklist item",
        "label.name": "Name *:",
        "label.type": "Type:",
        "label.weight": "Weight:",
        "label.battery": "Battery Type:",
        "label.notes": "Notes:",
        "label.date": "Date *:",
        "label.flight_time": "Flight time *:",
        "label.location": "Location:",
        "label.weather": "Weather:",
        "label.battery_used": "Battery:",
        "label.notes_short": "Notes:",
        "hint.required": "* required",
        # Generic UI
        "title.error": "Error",
        "btn.ok": "OK",
        "btn.cancel": "Cancel",
        "tab.preflight": "✓ Pre-Flight",
        "tab.flight_data": "📋 Flight Data",
        "title.preflight": "Pre-Flight",
        "title.flight_data": "Flight data",
        "label.date_required": "Date *:",
        "label.flight_time_required": "Flight time *:",
        "ph.location_example": "e.g. Musterstadt Airfield, Private Property",
        "ph.weather": "Select or type weather",
        "ph.battery_example": "e.g. LiPo 4S 1500mAh #1",
        "ph.notes": "Notes about the flight...",
        "msg.no_checklist_defined": "No checklist items defined.\nClick 'Manage Checklist' in the main window.",
        "msg.no_checklist_info": "⚠ No checklist defined - Flight may be started without checks",
        "msg.checklist_summary": "{count} checklist items ({mandatory_count} mandatory) - All mandatory items must be checked before the flight can be started.",
        "label.mandatory_marker": "⚠ MANDATORY",
        "label.mandatory_item": "Mandatory item",
        "label.order": "Order:",
        "ph.checklist_title": "e.g. Check propeller, charge battery, etc.",
        "ph.checklist_description": "Optional description...",
        "option.category.preflight": "Pre-Flight",
        "option.category.postflight": "Post-Flight",
        "option.category.maintenance": "Maintenance",
        "option.category.other": "Other",
        "option.weather.sunny": "Sunny",
        "option.weather.partly_cloudy": "Partly cloudy",
        "option.weather.cloudy": "Cloudy",
        "option.weather.light_rain": "Light rain",
        "option.weather.windy": "Windy",
        "option.weather.strong_windy": "Very windy",
        "option.weather.foggy": "Foggy",
        "option.weather.other": "Other",
        "option.battery.other": "Other",
        "file.filter.sqlite": "SQLite database (*.db *.sqlite);;All files (*)",
        "list.tooltip.required": "Mandatory: Yes",
        "list.tooltip.optional": "Mandatory: No",
        "list.tooltip.category": "Category: {category}",
        "list.tooltip.order": "Order: {order}",
        "title.flight_dialog_new": "New Flight",
        "title.flight_dialog_edit": "Edit Flight",
        "title.checklist_incomplete": "Checklist incomplete",
        "msg.missing_mandatory": "⛔ {count} mandatory item(s) missing",
        "fmt.date_format": "dd.MM.yyyy",
        # Messages
        "msg.name_required": "Please enter a name.",
        "msg.name_exists": "An aircraft named '{name}' already exists.",
        "msg.invalid_date": "Please enter a valid date.",
        "msg.invalid_time": "Please enter a flight time > 0.",
        "msg.title_required": "Please enter a title.",
        "msg.delete_checklist_item_confirm": "Do you really want to delete checklist item '{name}'?",
        "msg.checklist_incomplete": "The following mandatory items are not checked:\n\n{items}",
        "msg.export_success": "Database exported successfully to:\n{path}",
        "msg.export_failed": "Export failed:\n{error}",
        "msg.import_success": "Database imported successfully",
        "msg.import_failed": "Import failed:\n{error}",
        "msg.import_warning": "This will overwrite the current database. All current data will be lost!\n\nContinue?",
        "msg.delete_aircraft_confirm": "Do you really want to delete aircraft '{name}'?\n\nAll related checklists and flights will also be deleted!",
        "msg.dark_mode_enabled": "Dark mode enabled",
        "msg.light_mode_enabled": "Light mode enabled",
        "about.html": "<h3>FlightCheck v1.0.0</h3><p>RC pilot checklists and flight log app</p><p>Built with Python and PyQt6</p><p>Local SQLite database - No cloud, no API keys</p><br><p><b>Features:</b></p><ul><li>Manage aircraft profiles</li><li>Per-aircraft checklists</li><li>Mandatory items for safe flights</li><li>Flight logs with time, location, weather, battery</li><li>Statistics and overviews</li></ul>",
        # Statistics
        "stat.overall": "Overall statistics",
        "stat.total_flights": "Total flights",
        "stat.total_time": "Total flight time",
        "stat.avg_time": "Avg flight time",
        "stat.by_aircraft": "Statistics by aircraft",
        "recent.group": "Recent flights",
        "table.headers.aircraft": "Aircraft",
        "table.headers.flights": "Flights",
        "table.headers.total_time": "Total time",
        "table.headers.avg": "Avg",
        "table.headers.date": "Date",
        "table.headers.duration": "Duration",
        "table.headers.location": "Location",
        "table.headers.weather": "Weather",
        "table.headers.battery": "Battery",
    "menu.all_aircraft": "All aircraft",
    "title.aircrafts": "Aircraft",
    "title.delete_aircraft": "Delete aircraft",
    "msg.no_details": "No details available",
    "title.stats_overview": "Statistics overview",
    "ph.aircraft_name_example": "e.g. DJI Mavic 3, homebuilt quad, etc.",
    "ph.type_placeholder": "Select or type a type",
    "type.fixed_wing": "Fixed-wing",
    "type.helicopter": "Helicopter",
    "type.vtol": "VTOL",
    "type.fpv": "FPV Racer",
    "type.other": "Other",
    "ph.notes_aircraft": "Additional notes...",
    },
}

_current_language = None


def _get_config_dir() -> Path:
    env = os.environ.get(_CONFIG_DIR_ENV)
    if env:
        return Path(env)
    return Path.home() / ".flightcheck"


def _config_path() -> Path:
    d = _get_config_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d / "config.json"


def get_language() -> str:
    global _current_language
    if _current_language is None:
        _load()
    return _current_language


def _load():
    global _current_language
    cfg = _config_path()
    if cfg.exists():
        try:
            with open(cfg, "r", encoding="utf-8") as f:
                data = json.load(f)
                lang = data.get("language", "de")
                if lang not in _TRANSLATIONS:
                    lang = "de"
                _current_language = lang
                return
        except Exception:
            pass
    _current_language = "de"


def set_language(lang: str):
    global _current_language
    if lang not in _TRANSLATIONS:
        raise ValueError("Unsupported language")
    _current_language = lang
    # persist
    cfg = _config_path()
    with open(cfg, "w", encoding="utf-8") as f:
        json.dump({"language": lang}, f)
    _notify_observers()


def tr(key: str, **kwargs) -> str:
    lang = get_language()
    text = _TRANSLATIONS.get(lang, {}).get(key)
    if text is None:
        # fallback to key
        text = key
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


def register_observer(fn: Callable[[], None]):
    if fn not in _OBSERVERS:
        _OBSERVERS.append(fn)


def unregister_observer(fn: Callable[[], None]):
    if fn in _OBSERVERS:
        _OBSERVERS.remove(fn)


def _notify_observers():
    for fn in list(_OBSERVERS):
        try:
            fn()
        except Exception:
            pass


# Expose a reload function (useful for tests)
def load_from_disk():
    _load()
    _notify_observers()
