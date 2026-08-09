"""Tests für die Checklisten-Validierung"""
import pytest
import tempfile
import os
from datetime import datetime

from flightcheck.database.repository import DatabaseRepository
from flightcheck.database.models import Aircraft, ChecklistItem
from flightcheck.logic.checklist_validator import ChecklistValidator


@pytest.fixture
def temp_db():
    """Erstellt eine temporäre Datenbank für Tests"""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
        db_path = f.name

    repo = DatabaseRepository(db_path)
    yield repo

    os.unlink(db_path)


@pytest.fixture
def aircraft_with_mandatory_items(temp_db):
    """Erstellt ein Flugzeug mit Pflicht- und optionalen Punkten"""
    aircraft = Aircraft(name="Test Quad", type="Multicopter")
    aircraft = temp_db.create_aircraft(aircraft)

    items = [
        ChecklistItem(aircraft_id=aircraft.id, title="Propeller prüfen", is_mandatory=True, sort_order=0),
        ChecklistItem(aircraft_id=aircraft.id, title="Akku laden", is_mandatory=True, sort_order=1),
        ChecklistItem(aircraft_id=aircraft.id, title="Kamera einstellen", is_mandatory=False, sort_order=2),
        ChecklistItem(aircraft_id=aircraft.id, title="Firmware prüfen", is_mandatory=False, sort_order=3),
    ]
    for item in items:
        temp_db.create_checklist_item(item)

    return aircraft


@pytest.fixture
def aircraft_without_mandatory_items(temp_db):
    """Erstellt ein Flugzeug nur mit optionalen Punkten"""
    aircraft = Aircraft(name="Simple Plane", type="Flächenmodell")
    aircraft = temp_db.create_aircraft(aircraft)

    items = [
        ChecklistItem(aircraft_id=aircraft.id, title="Flügel prüfen", is_mandatory=False, sort_order=0),
        ChecklistItem(aircraft_id=aircraft.id, title="Ruder testen", is_mandatory=False, sort_order=1),
    ]
    for item in items:
        temp_db.create_checklist_item(item)

    return aircraft


@pytest.fixture
def aircraft_with_no_checklist(temp_db):
    """Erstellt ein Flugzeug ohne Checkliste"""
    aircraft = Aircraft(name="Empty Plane", type="Hubschrauber")
    return temp_db.create_aircraft(aircraft)


class TestChecklistValidator:
    """Tests für ChecklistValidator"""

    def test_no_mandatory_items_allows_flight(self, temp_db, aircraft_without_mandatory_items):
        """Keine Pflichtpunkte -> Flug erlaubt"""
        validator = ChecklistValidator(temp_db)

        # Leere Checkliste (nichts abgehakt) sollte erlaubt sein
        is_valid, missing = validator.validate_checklist_for_flight(
            aircraft_without_mandatory_items.id, []
        )
        assert is_valid is True
        assert missing == []

        # Mit abgehakten optionalen Punkten auch erlaubt
        items = temp_db.get_checklist_items(aircraft_without_mandatory_items.id)
        checked_ids = [items[0].id]
        is_valid, missing = validator.validate_checklist_for_flight(
            aircraft_without_mandatory_items.id, checked_ids
        )
        assert is_valid is True

    def test_all_mandatory_checked_allows_flight(self, temp_db, aircraft_with_mandatory_items):
        """Alle Pflichtpunkte abgehakt -> Flug erlaubt"""
        validator = ChecklistValidator(temp_db)

        items = temp_db.get_checklist_items(aircraft_with_mandatory_items.id)
        mandatory_ids = [item.id for item in items if item.is_mandatory]

        is_valid, missing = validator.validate_checklist_for_flight(
            aircraft_with_mandatory_items.id, mandatory_ids
        )
        assert is_valid is True
        assert missing == []

    def test_missing_mandatory_blocks_flight(self, temp_db, aircraft_with_mandatory_items):
        """Fehlende Pflichtpunkte -> Flug blockiert"""
        validator = ChecklistValidator(temp_db)

        items = temp_db.get_checklist_items(aircraft_with_mandatory_items.id)
        mandatory_ids = [item.id for item in items if item.is_mandatory]

        # Nur ersten Pflichtpunkt abhaken
        checked_ids = [mandatory_ids[0]]
        is_valid, missing = validator.validate_checklist_for_flight(
            aircraft_with_mandatory_items.id, checked_ids
        )
        assert is_valid is False
        assert len(missing) == 1
        assert missing[0] == "Akku laden"  # Der zweite Pflichtpunkt

    def test_no_items_checked_blocks_flight(self, temp_db, aircraft_with_mandatory_items):
        """Nichts abgehakt -> Flug blockiert"""
        validator = ChecklistValidator(temp_db)

        is_valid, missing = validator.validate_checklist_for_flight(
            aircraft_with_mandatory_items.id, []
        )
        assert is_valid is False
        assert len(missing) == 2
        assert "Propeller prüfen" in missing
        assert "Akku laden" in missing

    def test_only_optional_checked_blocks_flight(self, temp_db, aircraft_with_mandatory_items):
        """Nur optionale Punkte abgehakt -> Flug blockiert"""
        validator = ChecklistValidator(temp_db)

        items = temp_db.get_checklist_items(aircraft_with_mandatory_items.id)
        optional_ids = [item.id for item in items if not item.is_mandatory]

        is_valid, missing = validator.validate_checklist_for_flight(
            aircraft_with_mandatory_items.id, optional_ids
        )
        assert is_valid is False
        assert len(missing) == 2

    def test_empty_checklist_allows_flight(self, temp_db, aircraft_with_no_checklist):
        """Leere Checkliste -> Flug erlaubt"""
        validator = ChecklistValidator(temp_db)

        is_valid, missing = validator.validate_checklist_for_flight(
            aircraft_with_no_checklist.id, []
        )
        assert is_valid is True
        assert missing == []

    def test_are_all_mandatory_checked(self, temp_db, aircraft_with_mandatory_items):
        """Test are_all_mandatory_checked Methode"""
        validator = ChecklistValidator(temp_db)

        items = temp_db.get_checklist_items(aircraft_with_mandatory_items.id)
        mandatory_ids = [item.id for item in items if item.is_mandatory]

        # Keine abgehakt
        assert validator.are_all_mandatory_checked(aircraft_with_mandatory_items.id, []) is False

        # Einer abgehakt
        assert validator.are_all_mandatory_checked(aircraft_with_mandatory_items.id, [mandatory_ids[0]]) is False

        # Alle abgehakt
        assert validator.are_all_mandatory_checked(aircraft_with_mandatory_items.id, mandatory_ids) is True

        # Alle + optionale
        all_ids = [item.id for item in items]
        assert validator.are_all_mandatory_checked(aircraft_with_mandatory_items.id, all_ids) is True

    def test_get_missing_mandatory_items(self, temp_db, aircraft_with_mandatory_items):
        """Test get_missing_mandatory_items Methode"""
        validator = ChecklistValidator(temp_db)

        items = temp_db.get_checklist_items(aircraft_with_mandatory_items.id)
        mandatory_ids = [item.id for item in items if item.is_mandatory]

        # Keine abgehakt -> beide fehlen
        missing = validator.get_missing_mandatory_items(aircraft_with_mandatory_items.id, [])
        assert len(missing) == 2

        # Einer abgehakt -> einer fehlt
        missing = validator.get_missing_mandatory_items(aircraft_with_mandatory_items.id, [mandatory_ids[0]])
        assert len(missing) == 1
        assert missing[0].title == "Akku laden"

        # Alle abgehakt -> keine fehlen
        missing = validator.get_missing_mandatory_items(aircraft_with_mandatory_items.id, mandatory_ids)
        assert len(missing) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])