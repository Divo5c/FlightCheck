"""Datenbank-Repository für FlightCheck - CRUD Operationen"""
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .models import Aircraft, ChecklistItem, Flight, ChecklistResult


class DatabaseRepository:
    """Zentrale Klasse für alle Datenbankoperationen"""

    def __init__(self, db_path: str = "flightcheck.db"):
        self.db_path = Path(db_path)
        self._init_database()

    def _init_database(self):
        """Initialisiert die Datenbank mit dem Schema"""
        with self._get_connection() as conn:
            schema_path = Path(__file__).parent / "schema.sql"
            with open(schema_path, "r", encoding="utf-8") as f:
                schema = f.read()
            conn.executescript(schema)
            conn.commit()

    @contextmanager
    def _get_connection(self):
        """Context Manager für Datenbankverbindungen"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        # Foreign Keys aktivieren für Cascade Delete
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
        finally:
            conn.close()

    # ==================== Aircraft CRUD ====================

    def create_aircraft(self, aircraft: Aircraft) -> Aircraft:
        """Erstellt ein neues Flugzeugprofil"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO aircraft (name, type, weight, battery_type, notes)
                   VALUES (?, ?, ?, ?, ?)""",
                (aircraft.name, aircraft.type, aircraft.weight,
                 aircraft.battery_type, aircraft.notes)
            )
            aircraft.id = cursor.lastrowid
            conn.commit()
        return aircraft

    def get_aircraft(self, aircraft_id: int) -> Optional[Aircraft]:
        """Holt ein Flugzeugprofil by ID"""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM aircraft WHERE id = ?", (aircraft_id,)
            ).fetchone()
        return Aircraft.from_row(row) if row else None

    def get_all_aircraft(self) -> List[Aircraft]:
        """Holt alle Flugzeugprofile"""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM aircraft ORDER BY name"
            ).fetchall()
        return [Aircraft.from_row(row) for row in rows]

    def update_aircraft(self, aircraft: Aircraft) -> Aircraft:
        """Aktualisiert ein Flugzeugprofil"""
        with self._get_connection() as conn:
            conn.execute(
                """UPDATE aircraft SET name=?, type=?, weight=?, battery_type=?, notes=?
                   WHERE id=?""",
                (aircraft.name, aircraft.type, aircraft.weight,
                 aircraft.battery_type, aircraft.notes, aircraft.id)
            )
            conn.commit()
        return aircraft

    def delete_aircraft(self, aircraft_id: int) -> bool:
        """Löscht ein Flugzeugprofil (CASCADE löscht auch Checklisten und Flüge)"""
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM aircraft WHERE id = ?", (aircraft_id,))
            conn.commit()
        return cursor.rowcount > 0

    # ==================== ChecklistItem CRUD ====================

    def create_checklist_item(self, item: ChecklistItem) -> ChecklistItem:
        """Erstellt einen neuen Checklistenpunkt"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO checklist_items (aircraft_id, title, description,
                   is_mandatory, sort_order, category)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (item.aircraft_id, item.title, item.description,
                 item.is_mandatory, item.sort_order, item.category)
            )
            item.id = cursor.lastrowid
            conn.commit()
        return item

    def get_checklist_item(self, item_id: int) -> Optional[ChecklistItem]:
        """Holt einen Checklistenpunkt by ID"""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM checklist_items WHERE id = ?", (item_id,)
            ).fetchone()
        return ChecklistItem.from_row(row) if row else None

    def get_checklist_items(self, aircraft_id: int) -> List[ChecklistItem]:
        """Holt alle Checklistenpunkte für ein Flugzeug, sortiert nach sort_order"""
        with self._get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM checklist_items
                   WHERE aircraft_id = ?
                   ORDER BY sort_order, id""",
                (aircraft_id,)
            ).fetchall()
        return [ChecklistItem.from_row(row) for row in rows]

    def get_mandatory_checklist_items(self, aircraft_id: int) -> List[ChecklistItem]:
        """Holt nur die Pflicht-Checklistenpunkte für ein Flugzeug"""
        with self._get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM checklist_items
                   WHERE aircraft_id = ? AND is_mandatory = 1
                   ORDER BY sort_order, id""",
                (aircraft_id,)
            ).fetchall()
        return [ChecklistItem.from_row(row) for row in rows]

    def update_checklist_item(self, item: ChecklistItem) -> ChecklistItem:
        """Aktualisiert einen Checklistenpunkt"""
        with self._get_connection() as conn:
            conn.execute(
                """UPDATE checklist_items
                   SET title=?, description=?, is_mandatory=?, sort_order=?, category=?
                   WHERE id=?""",
                (item.title, item.description, item.is_mandatory,
                 item.sort_order, item.category, item.id)
            )
            conn.commit()
        return item

    def delete_checklist_item(self, item_id: int) -> bool:
        """Löscht einen Checklistenpunkt"""
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM checklist_items WHERE id = ?", (item_id,))
            conn.commit()
        return cursor.rowcount > 0

    def reorder_checklist_items(self, aircraft_id: int, item_ids: List[int]) -> bool:
        """Aktualisiert die Sortierreihenfolge von Checklistenpunkten"""
        with self._get_connection() as conn:
            for index, item_id in enumerate(item_ids):
                conn.execute(
                    "UPDATE checklist_items SET sort_order = ? WHERE id = ? AND aircraft_id = ?",
                    (index, item_id, aircraft_id)
                )
            conn.commit()
        return True

    # ==================== Flight CRUD ====================

    def create_flight(self, flight: Flight) -> Flight:
        """Erstellt ein neues Flugprotokoll"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                """INSERT INTO flights (aircraft_id, flight_date, flight_time,
                   location, weather, battery_used, notes)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (flight.aircraft_id, flight.flight_date.date().isoformat() if flight.flight_date else None,
                 flight.flight_time, flight.location, flight.weather,
                 flight.battery_used, flight.notes)
            )
            flight.id = cursor.lastrowid
            conn.commit()
        return flight

    def get_flight(self, flight_id: int) -> Optional[Flight]:
        """Holt ein Flugprotokoll by ID"""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM flights WHERE id = ?", (flight_id,)
            ).fetchone()
        return Flight.from_row(row) if row else None

    def get_all_flights(self) -> List[Flight]:
        """Holt alle Flugprotokolle, neueste zuerst"""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM flights ORDER BY flight_date DESC, created_at DESC"
            ).fetchall()
        return [Flight.from_row(row) for row in rows]

    def get_flights_by_aircraft(self, aircraft_id: int) -> List[Flight]:
        """Holt alle Flüge für ein bestimmtes Flugzeug"""
        with self._get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM flights
                   WHERE aircraft_id = ?
                   ORDER BY flight_date DESC, created_at DESC""",
                (aircraft_id,)
            ).fetchall()
        return [Flight.from_row(row) for row in rows]

    def update_flight(self, flight: Flight) -> Flight:
        """Aktualisiert ein Flugprotokoll"""
        with self._get_connection() as conn:
            conn.execute(
                """UPDATE flights
                   SET flight_date=?, flight_time=?, location=?, weather=?, battery_used=?, notes=?
                   WHERE id=?""",
                (flight.flight_date.date().isoformat() if flight.flight_date else None,
                 flight.flight_time, flight.location, flight.weather,
                 flight.battery_used, flight.notes, flight.id)
            )
            conn.commit()
        return flight

    def delete_flight(self, flight_id: int) -> bool:
        """Löscht ein Flugprotokoll (CASCADE löscht auch Checklisten-Ergebnisse)"""
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM flights WHERE id = ?", (flight_id,))
            conn.commit()
        return cursor.rowcount > 0

    # ==================== ChecklistResult CRUD ====================

    def save_checklist_results(self, flight_id: int, results: List[ChecklistResult]) -> bool:
        """Speichert die Checklisten-Ergebnisse für einen Flug"""
        with self._get_connection() as conn:
            # Lösche alte Ergebnisse für diesen Flug
            conn.execute("DELETE FROM checklist_results WHERE flight_id = ?", (flight_id,))
            # Füge neue Ergebnisse ein
            for result in results:
                checked_at = result.checked_at.isoformat() if result.checked_at else None
                conn.execute(
                    """INSERT INTO checklist_results (flight_id, checklist_item_id, is_checked, checked_at)
                       VALUES (?, ?, ?, ?)""",
                    (flight_id, result.checklist_item_id, result.is_checked, checked_at)
                )
            conn.commit()
        return True

    def get_checklist_results(self, flight_id: int) -> List[ChecklistResult]:
        """Holt die Checklisten-Ergebnisse für einen Flug"""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM checklist_results WHERE flight_id = ?", (flight_id,)
            ).fetchall()
        return [ChecklistResult.from_row(row) for row in rows]

    def get_checked_mandatory_items(self, flight_id: int) -> List[int]:
        """Gibt IDs der abgehakten Pflichtpunkte für einen Flug zurück"""
        with self._get_connection() as conn:
            rows = conn.execute(
                """SELECT cr.checklist_item_id
                   FROM checklist_results cr
                   JOIN checklist_items ci ON cr.checklist_item_id = ci.id
                   WHERE cr.flight_id = ? AND cr.is_checked = 1 AND ci.is_mandatory = 1""",
                (flight_id,)
            ).fetchall()
        return [row[0] for row in rows]

    # ==================== Statistics ====================

    def get_total_flights(self) -> int:
        """Gesamtanzahl aller Flüge"""
        with self._get_connection() as conn:
            row = conn.execute("SELECT COUNT(*) FROM flights").fetchone()
        return row[0] if row else 0

    def get_total_flight_time(self) -> int:
        """Gesamte Flugzeit in Sekunden"""
        with self._get_connection() as conn:
            row = conn.execute("SELECT COALESCE(SUM(flight_time), 0) FROM flights").fetchone()
        return row[0] if row else 0

    def get_flight_count_by_aircraft(self, aircraft_id: int) -> int:
        """Anzahl Flüge für ein Flugzeug"""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM flights WHERE aircraft_id = ?", (aircraft_id,)
            ).fetchone()
        return row[0] if row else 0

    def get_flight_time_by_aircraft(self, aircraft_id: int) -> int:
        """Gesamte Flugzeit für ein Flugzeug in Sekunden"""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(flight_time), 0) FROM flights WHERE aircraft_id = ?", (aircraft_id,)
            ).fetchone()
        return row[0] if row else 0

    def get_recent_flights(self, limit: int = 10) -> List[Flight]:
        """Neueste Flüge"""
        with self._get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM flights
                   ORDER BY flight_date DESC, created_at DESC
                   LIMIT ?""",
                (limit,)
            ).fetchall()
        return [Flight.from_row(row) for row in rows]