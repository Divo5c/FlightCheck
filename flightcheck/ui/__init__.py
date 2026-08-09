"""UI package for FlightCheck"""
from .main_window import MainWindow
from .aircraft_dialog import AircraftDialog
from .checklist_dialog import ChecklistDialog, ChecklistItemDialog
from .flight_dialog import FlightDialog
from .styles import apply_style, MAIN_STYLE, DARK_STYLE

__all__ = [
    "MainWindow",
    "AircraftDialog",
    "ChecklistDialog",
    "ChecklistItemDialog",
    "FlightDialog",
    "apply_style",
    "MAIN_STYLE",
    "DARK_STYLE",
]