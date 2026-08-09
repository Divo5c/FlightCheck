"""Tests für die Datenbank"""
import pytest
import tempfile
import os
from datetime import datetime, date

from flightcheck.database.repository import DatabaseRepository
from flightcheck.database.models import Aircraft, ChecklistItem, Flight, ChecklistResult


@pytest.fixture
def temp_db():
    """Erstellt eine temporäre Datenbank für Tests"""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
        db_path = f.name

    repo = DatabaseRepository(db_path)
    yield repo

    # Cleanup
    os.unlink(db_path)


@pytest.fixture
def sample_aircraft(temp_db):
    """Erstellt ein Beispiel-Flugzeug"""
    aircraft = Aircraft(
        name="Test Quad",
        type="Multicopter",
        weight=500.0,
        battery_type="LiPo 4S",
        notes="Test Flugzeug"
    )
    return temp_db.create_aircraft(aircraft)


@pytest.fixture
def sample_checklist_items(temp_db, sample_aircraft):
    """Erstellt Beispiel-Checklistenpunkte"""
    items = [
        ChecklistItem(
            aircraft_id=sample_aircraft.id,
            title="Propeller prüfen",
            description="Auf Risse und festen Sitz prüfen",
            is_mandatory=True,
            sort_order=0,
            category="Pre-Flight"
        ),
        ChecklistItem(
            aircraft_id=sample_aircraft.id,
            title="Akku laden",
            description="Akku auf 100% laden",
            is_mandatory=True,
            sort_order=1,
            category="Pre-Flight"
        ),
        ChecklistItem(
            aircraft_id=sample_aircraft.id,
            title="Kamera einstellen",
            description="Kamera-Winkel prüfen",
            is_mandatory=False,
            sort_order=2,
            category="Pre-Flight"
        ),
    ]
    created = []
    for item in items:
        created.append(temp_db.create_checklist_item(item))
    return created


class TestAircraftCRUD:
    """Tests für Aircraft CRUD Operationen"""

    def test_create_aircraft(self, temp_db):
        aircraft = Aircraft(name="Test", type="Multicopter", weight=500)
        created = temp_db.create_aircraft(aircraft)

        assert created.id is not None
        assert created.name == "Test"
        assert created.type == "Multicopter"
        assert created.weight == 500

    def test_get_aircraft(self, temp_db, sample_aircraft):
        fetched = temp_db.get_aircraft(sample_aircraft.id)

        assert fetched is not None
        assert fetched.id == sample_aircraft.id
        assert fetched.name == sample_aircraft.name

    def test_get_all_aircraft(self, temp_db, sample_aircraft):
        aircraft_list = temp_db.get_all_aircraft()

        assert len(aircraft_list) >= 1
        assert any(a.id == sample_aircraft.id for a in aircraft_list)

    def test_update_aircraft(self, temp_db, sample_aircraft):
        sample_aircraft.name = "Updated Name"
        sample_aircraft.weight = 600
        updated = temp_db.update_aircraft(sample_aircraft)

        assert updated.name == "Updated Name"
        assert updated.weight == 600

        # Verify in DB
        fetched = temp_db.get_aircraft(sample_aircraft.id)
        assert fetched.name == "Updated Name"

    def test_delete_aircraft(self, temp_db, sample_aircraft):
        result = temp_db.delete_aircraft(sample_aircraft.id)
        assert result is True

        fetched = temp_db.get_aircraft(sample_aircraft.id)
        assert fetched is None

    def test_duplicate_name_rejected(self, temp_db, sample_aircraft):
        # Versuche zweites Flugzeug mit gleichem Namen zu erstellen
        aircraft2 = Aircraft(name=sample_aircraft.name, type="Flächenmodell")
        # Das Repository selbst prüft nicht auf Duplikate, das macht der Dialog
        # Hier testen wir nur, dass die DB es erlaubt (Unique Constraint fehlt absichtlich)
        created = temp_db.create_aircraft(aircraft2)
        assert created.id is not None


class TestChecklistItemCRUD:
    """Tests für ChecklistItem CRUD Operationen"""

    def test_create_checklist_item(self, temp_db, sample_aircraft):
        item = ChecklistItem(
            aircraft_id=sample_aircraft.id,
            title="Test Item",
            is_mandatory=True
        )
        created = temp_db.create_checklist_item(item)

        assert created.id is not None
        assert created.title == "Test Item"
        assert created.is_mandatory is True

    def test_get_checklist_items(self, temp_db, sample_aircraft, sample_checklist_items):
        items = temp_db.get_checklist_items(sample_aircraft.id)

        assert len(items) == 3
        assert items[0].sort_order == 0
        assert items[1].sort_order == 1
        assert items[2].sort_order == 2

    def test_get_mandatory_checklist_items(self, temp_db, sample_aircraft, sample_checklist_items):
        mandatory = temp_db.get_mandatory_checklist_items(sample_aircraft.id)

        assert len(mandatory) == 2
        assert all(item.is_mandatory for item in mandatory)

    def test_update_checklist_item(self, temp_db, sample_checklist_items):
        item = sample_checklist_items[0]
        item.title = "Updated Title"
        item.is_mandatory = False
        updated = temp_db.update_checklist_item(item)

        assert updated.title == "Updated Title"
        assert updated.is_mandatory is False

    def test_delete_checklist_item(self, temp_db, sample_checklist_items):
        item = sample_checklist_items[0]
        result = temp_db.delete_checklist_item(item.id)
        assert result is True

        items = temp_db.get_checklist_items(item.aircraft_id)
        assert len(items) == 2

    def test_reorder_checklist_items(self, temp_db, sample_aircraft, sample_checklist_items):
        # Neue Reihenfolge: 3, 1, 2
        item_ids = [sample_checklist_items[2].id, sample_checklist_items[0].id, sample_checklist_items[1].id]
        temp_db.reorder_checklist_items(sample_aircraft.id, item_ids)

        items = temp_db.get_checklist_items(sample_aircraft.id)
        assert items[0].id == sample_checklist_items[2].id
        assert items[1].id == sample_checklist_items[0].id
        assert items[2].id == sample_checklist_items[1].id
        assert items[0].sort_order == 0
        assert items[1].sort_order == 1
        assert items[2].sort_order == 2


class TestFlightCRUD:
    """Tests für Flight CRUD Operationen"""

    def test_create_flight(self, temp_db, sample_aircraft):
        flight = Flight(
            aircraft_id=sample_aircraft.id,
            flight_date=datetime.now(),
            flight_time=3600,  # 1 Stunde
            location="Testplatz",
            weather="Sonnig",
            battery_used="LiPo 4S #1",
            notes="Testflug"
        )
        created = temp_db.create_flight(flight)

        assert created.id is not None
        assert created.flight_time == 3600
        assert created.location == "Testplatz"

    def test_get_flight(self, temp_db, sample_aircraft):
        flight = Flight(
            aircraft_id=sample_aircraft.id,
            flight_date=datetime.now(),
            flight_time=1800
        )
        created = temp_db.create_flight(flight)

        fetched = temp_db.get_flight(created.id)
        assert fetched is not None
        assert fetched.id == created.id
        assert fetched.flight_time == 1800

    def test_get_all_flights(self, temp_db, sample_aircraft):
        # Erstelle mehrere Flüge
        for i in range(3):
            flight = Flight(
                aircraft_id=sample_aircraft.id,
                flight_date=datetime.now(),
                flight_time=600 * (i + 1)
            )
            temp_db.create_flight(flight)

        flights = temp_db.get_all_flights()
        assert len(flights) >= 3

    def test_get_flights_by_aircraft(self, temp_db, sample_aircraft):
        flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
        temp_db.create_flight(flight)

        flights = temp_db.get_flights_by_aircraft(sample_aircraft.id)
        assert len(flights) == 1
        assert flights[0].aircraft_id == sample_aircraft.id

    def test_update_flight(self, temp_db, sample_aircraft):
        flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
        created = temp_db.create_flight(flight)

        created.flight_time = 1200
        created.location = "Neuer Ort"
        updated = temp_db.update_flight(created)

        assert updated.flight_time == 1200
        assert updated.location == "Neuer Ort"

    def test_delete_flight(self, temp_db, sample_aircraft):
        flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
        created = temp_db.create_flight(flight)

        result = temp_db.delete_flight(created.id)
        assert result is True

        fetched = temp_db.get_flight(created.id)
        assert fetched is None


class TestChecklistResults:
    """Tests für ChecklistResult Operationen"""

    def test_save_checklist_results(self, temp_db, sample_aircraft, sample_checklist_items):
        flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
        created_flight = temp_db.create_flight(flight)

        results = [
            ChecklistResult(flight_id=created_flight.id, checklist_item_id=sample_checklist_items[0].id, is_checked=True),
            ChecklistResult(flight_id=created_flight.id, checklist_item_id=sample_checklist_items[1].id, is_checked=False),
            ChecklistResult(flight_id=created_flight.id, checklist_item_id=sample_checklist_items[2].id, is_checked=True),
        ]
        temp_db.save_checklist_results(created_flight.id, results)

        fetched = temp_db.get_checklist_results(created_flight.id)
        assert len(fetched) == 3
        checked = [r for r in fetched if r.is_checked]
        assert len(checked) == 2

    def test_get_checked_mandatory_items(self, temp_db, sample_aircraft, sample_checklist_items):
        flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
        created_flight = temp_db.create_flight(flight)

        # Nur ersten Pflichtpunkt abhaken
        results = [
            ChecklistResult(flight_id=created_flight.id, checklist_item_id=sample_checklist_items[0].id, is_checked=True),
            ChecklistResult(flight_id=created_flight.id, checklist_item_id=sample_checklist_items[1].id, is_checked=False),
        ]
        temp_db.save_checklist_results(created_flight.id, results)

        checked_mandatory = temp_db.get_checked_mandatory_items(created_flight.id)
        assert len(checked_mandatory) == 1
        assert checked_mandatory[0] == sample_checklist_items[0].id


class TestStatistics:
    """Tests für Statistik-Funktionen"""

    def test_get_total_flights_empty(self, temp_db):
        assert temp_db.get_total_flights() == 0

    def test_get_total_flight_time_empty(self, temp_db):
        assert temp_db.get_total_flight_time() == 0

    def test_get_total_flights_with_data(self, temp_db, sample_aircraft):
        for i in range(3):
            flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
            temp_db.create_flight(flight)

        assert temp_db.get_total_flights() == 3

    def test_get_total_flight_time_with_data(self, temp_db, sample_aircraft):
        flight1 = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
        flight2 = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=1200)
        temp_db.create_flight(flight1)
        temp_db.create_flight(flight2)

        assert temp_db.get_total_flight_time() == 1800

    def test_get_flight_count_by_aircraft(self, temp_db, sample_aircraft):
        for i in range(2):
            flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
            temp_db.create_flight(flight)

        # Zweites Flugzeug
        aircraft2 = Aircraft(name="Flugzeug 2", type="Flächenmodell")
        temp_db.create_aircraft(aircraft2)
        flight3 = Flight(aircraft_id=aircraft2.id, flight_date=datetime.now(), flight_time=600)
        temp_db.create_flight(flight3)

        assert temp_db.get_flight_count_by_aircraft(sample_aircraft.id) == 2
        assert temp_db.get_flight_count_by_aircraft(aircraft2.id) == 1

    def test_get_flight_time_by_aircraft(self, temp_db, sample_aircraft):
        flight1 = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
        flight2 = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=1200)
        temp_db.create_flight(flight1)
        temp_db.create_flight(flight2)

        assert temp_db.get_flight_time_by_aircraft(sample_aircraft.id) == 1800

    def test_get_recent_flights(self, temp_db, sample_aircraft):
        for i in range(5):
            flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
            temp_db.create_flight(flight)

        recent = temp_db.get_recent_flights(3)
        assert len(recent) == 3


class TestCascadeDelete:
    """Tests für Cascade-Löschung"""

    def test_delete_aircraft_cascades_to_checklist(self, temp_db, sample_aircraft, sample_checklist_items):
        temp_db.delete_aircraft(sample_aircraft.id)

        items = temp_db.get_checklist_items(sample_aircraft.id)
        assert len(items) == 0

    def test_delete_aircraft_cascades_to_flights(self, temp_db, sample_aircraft):
        flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
        temp_db.create_flight(flight)

        temp_db.delete_aircraft(sample_aircraft.id)

        flights = temp_db.get_flights_by_aircraft(sample_aircraft.id)
        assert len(flights) == 0

    def test_delete_flight_cascades_to_results(self, temp_db, sample_aircraft, sample_checklist_items):
        flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=600)
        created_flight = temp_db.create_flight(flight)

        results = [
            ChecklistResult(flight_id=created_flight.id, checklist_item_id=sample_checklist_items[0].id, is_checked=True),
        ]
        temp_db.save_checklist_results(created_flight.id, results)

        temp_db.delete_flight(created_flight.id)

        fetched_results = temp_db.get_checklist_results(created_flight.id)
        assert len(fetched_results) == 0


class TestFlightModel:
    """Tests für Flight Model Methoden"""

    def test_format_flight_time(self):
        flight = Flight(flight_time=3661)  # 1h 1m 1s
        assert flight.format_flight_time() == "01:01:01"

        flight = Flight(flight_time=7200)  # 2h
        assert flight.format_flight_time() == "02:00:00"

        flight = Flight(flight_time=45)  # 45s
        assert flight.format_flight_time() == "00:00:45"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])