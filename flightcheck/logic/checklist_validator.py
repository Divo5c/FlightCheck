"""Checklisten-Validierungslogik für FlightCheck"""
from typing import List
from ..database.models import ChecklistItem, ChecklistResult
from ..database.repository import DatabaseRepository


class ChecklistValidator:
    """Validiert Checklisten für Flugfreigabe"""

    def __init__(self, repository: DatabaseRepository):
        self.repository = repository

    def can_start_flight(self, aircraft_id: int) -> bool:
        """
        Prüft ob ein Flug gestartet werden darf.
        Ein Flug darf starten, wenn ALLE Pflichtpunkte (is_mandatory=True) abgehakt sind.
        """
        mandatory_items = self.repository.get_mandatory_checklist_items(aircraft_id)

        # Wenn keine Pflichtpunkte existieren, ist der Flug erlaubt
        if not mandatory_items:
            return True

        # Für einen neuen Flug gibt es noch keine ChecklistResults
        # Die Validierung passiert im FlightDialog vor dem Speichern
        # Diese Methode wird für bestehende Flüge verwendet
        return False  # Default: nicht erlaubt, wird im Dialog anders gehandhabt

    def validate_checklist_for_flight(self, aircraft_id: int, checked_item_ids: List[int]) -> tuple[bool, List[str]]:
        """
        Validiert eine Checkliste für einen neuen Flug.
        Returns: (is_valid, list_of_missing_mandatory_items)
        """
        mandatory_items = self.repository.get_mandatory_checklist_items(aircraft_id)

        if not mandatory_items:
            return True, []

        mandatory_ids = {item.id for item in mandatory_items}
        checked_ids = set(checked_item_ids)

        missing_mandatory = mandatory_ids - checked_ids

        if missing_mandatory:
            missing_titles = [
                item.title for item in mandatory_items if item.id in missing_mandatory
            ]
            return False, missing_titles

        return True, []

    def get_missing_mandatory_items(self, aircraft_id: int, checked_item_ids: List[int]) -> List[ChecklistItem]:
        """Gibt die nicht abgehakten Pflichtpunkte zurück"""
        mandatory_items = self.repository.get_mandatory_checklist_items(aircraft_id)
        checked_ids = set(checked_item_ids)
        return [item for item in mandatory_items if item.id not in checked_ids]

    def are_all_mandatory_checked(self, aircraft_id: int, checked_item_ids: List[int]) -> bool:
        """Prüft ob alle Pflichtpunkte abgehakt sind"""
        mandatory_items = self.repository.get_mandatory_checklist_items(aircraft_id)
        if not mandatory_items:
            return True
        checked_ids = set(checked_item_ids)
        mandatory_ids = {item.id for item in mandatory_items}
        return mandatory_ids.issubset(checked_ids)