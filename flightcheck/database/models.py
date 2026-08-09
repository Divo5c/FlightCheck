"""Datenbank-Modelle für FlightCheck"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Aircraft:
    """Flugzeugprofil"""
    id: Optional[int] = None
    name: str = ""
    type: str = ""
    weight: float = 0.0
    battery_type: str = ""
    notes: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "weight": self.weight,
            "battery_type": self.battery_type,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    def from_row(cls, row: tuple) -> "Aircraft":
        return cls(
            id=row[0],
            name=row[1],
            type=row[2] or "",
            weight=row[3] or 0.0,
            battery_type=row[4] or "",
            notes=row[5] or "",
            created_at=datetime.fromisoformat(row[6]) if row[6] else None,
            updated_at=datetime.fromisoformat(row[7]) if row[7] else None,
        )


@dataclass
class ChecklistItem:
    """Checklistenpunkt"""
    id: Optional[int] = None
    aircraft_id: int = 0
    title: str = ""
    description: str = ""
    is_mandatory: bool = False
    sort_order: int = 0
    category: str = "Pre-Flight"
    created_at: Optional[datetime] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "aircraft_id": self.aircraft_id,
            "title": self.title,
            "description": self.description,
            "is_mandatory": self.is_mandatory,
            "sort_order": self.sort_order,
            "category": self.category,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_row(cls, row: tuple) -> "ChecklistItem":
        return cls(
            id=row[0],
            aircraft_id=row[1],
            title=row[2],
            description=row[3] or "",
            is_mandatory=bool(row[4]),
            sort_order=row[5] or 0,
            category=row[6] or "Pre-Flight",
            created_at=datetime.fromisoformat(row[7]) if row[7] else None,
        )


@dataclass
class Flight:
    """Flugprotokoll"""
    id: Optional[int] = None
    aircraft_id: int = 0
    flight_date: Optional[datetime] = None
    flight_time: int = 0  # Sekunden
    location: str = ""
    weather: str = ""
    battery_used: str = ""
    notes: str = ""
    created_at: Optional[datetime] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "aircraft_id": self.aircraft_id,
            "flight_date": self.flight_date.isoformat() if self.flight_date else None,
            "flight_time": self.flight_time,
            "location": self.location,
            "weather": self.weather,
            "battery_used": self.battery_used,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_row(cls, row: tuple) -> "Flight":
        return cls(
            id=row[0],
            aircraft_id=row[1],
            flight_date=datetime.fromisoformat(row[2]) if row[2] else None,
            flight_time=row[3] or 0,
            location=row[4] or "",
            weather=row[5] or "",
            battery_used=row[6] or "",
            notes=row[7] or "",
            created_at=datetime.fromisoformat(row[8]) if row[8] else None,
        )

    def format_flight_time(self) -> str:
        """Formatiert Flugzeit als HH:MM:SS"""
        hours = self.flight_time // 3600
        minutes = (self.flight_time % 3600) // 60
        seconds = self.flight_time % 60
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


@dataclass
class ChecklistResult:
    """Ergebnis eines Checklistenpunkts für einen Flug"""
    id: Optional[int] = None
    flight_id: int = 0
    checklist_item_id: int = 0
    is_checked: bool = False
    checked_at: Optional[datetime] = None

    @classmethod
    def from_row(cls, row: tuple) -> "ChecklistResult":
        return cls(
            id=row[0],
            flight_id=row[1],
            checklist_item_id=row[2],
            is_checked=bool(row[3]),
            checked_at=datetime.fromisoformat(row[4]) if row[4] else None,
        )