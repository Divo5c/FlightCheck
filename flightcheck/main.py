"""FlightCheck - Hauptprogramm"""
import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

# Füge das Projektverzeichnis zum Pfad hinzu
sys.path.insert(0, str(Path(__file__).parent))

from flightcheck.database.repository import DatabaseRepository
from flightcheck.ui import MainWindow, apply_style


def main():
    """Hauptfunktion"""
    app = QApplication(sys.argv)
    app.setApplicationName("FlightCheck")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("FlightCheck")

    # Style anwenden
    apply_style(app, dark_mode=False)

    # Datenbank-Repository initialisieren
    db_path = Path.home() / ".flightcheck" / "flightcheck.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    repository = DatabaseRepository(str(db_path))

    # Hauptfenster erstellen und anzeigen
    window = MainWindow(repository)
    window.show()

    # Event-Loop starten
    sys.exit(app.exec())


if __name__ == "__main__":
    main()