"""Dialog für Flugzeugprofile"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QTextEdit, QComboBox, QDoubleSpinBox, QDialogButtonBox,
    QLabel, QMessageBox
)
from ..database.models import Aircraft
from ..database.repository import DatabaseRepository


class AircraftDialog(QDialog):
    """Dialog zum Erstellen/Bearbeiten von Flugzeugprofilen"""

    def __init__(self, repository: DatabaseRepository, aircraft: Aircraft | None = None, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.aircraft = aircraft
        self.is_edit_mode = aircraft is not None

        self.setWindowTitle("Flugzeug bearbeiten" if self.is_edit_mode else "Neues Flugzeug")
        self.setMinimumWidth(450)
        self.setModal(True)

        self._setup_ui()
        if self.is_edit_mode:
            self._load_aircraft_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # Formular
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        form_layout.setSpacing(12)

        # Name (Pflichtfeld)
        self.edit_name = QLineEdit()
        self.edit_name.setPlaceholderText("z.B. DJI Mavic 3, Eigenbau Quad, etc.")
        form_layout.addRow("Name *:", self.edit_name)

        # Typ
        self.edit_type = QComboBox()
        self.edit_type.setEditable(True)
        self.edit_type.addItems([
            "Multicopter", "Flächenmodell", "Hubschrauber",
            "VTOL", "FPV Racer", "Sonstiges"
        ])
        self.edit_type.setPlaceholderText("Typ auswählen oder eingeben")
        form_layout.addRow("Typ:", self.edit_type)

        # Gewicht
        self.edit_weight = QDoubleSpinBox()
        self.edit_weight.setRange(0, 100000)
        self.edit_weight.setSuffix(" g")
        self.edit_weight.setDecimals(1)
        self.edit_weight.setSingleStep(10)
        form_layout.addRow("Gewicht:", self.edit_weight)

        # Akku-Typ
        self.edit_battery = QComboBox()
        self.edit_battery.setEditable(True)
        self.edit_battery.addItems([
            "LiPo 1S", "LiPo 2S", "LiPo 3S", "LiPo 4S", "LiPo 5S", "LiPo 6S",
            "LiIon 1S", "LiIon 2S", "LiIon 3S", "LiIon 4S", "LiIon 6S",
            "LiFe 1S", "LiFe 2S", "LiFe 3S", "LiFe 4S",
            "NiMH", "Sonstiges"
        ])
        self.edit_battery.setPlaceholderText("z.B. LiPo 4S 1500mAh")
        form_layout.addRow("Akku-Typ:", self.edit_battery)

        # Notizen
        self.edit_notes = QTextEdit()
        self.edit_notes.setMaximumHeight(100)
        self.edit_notes.setPlaceholderText("Zusätzliche Notizen...")
        form_layout.addRow("Notizen:", self.edit_notes)

        layout.addLayout(form_layout)

        # Hinweis
        hint = QLabel("* Pflichtfeld")
        hint.setObjectName("subtitleLabel")
        layout.addWidget(hint)

        # Buttons
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self._on_accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

    def _load_aircraft_data(self):
        """Lädt Flugzeugdaten in das Formular"""
        if not self.aircraft:
            return

        self.edit_name.setText(self.aircraft.name)
        self.edit_type.setCurrentText(self.aircraft.type)
        self.edit_weight.setValue(self.aircraft.weight)
        self.edit_battery.setCurrentText(self.aircraft.battery_type)
        self.edit_notes.setPlainText(self.aircraft.notes)

    def _on_accept(self):
        """Validiert und speichert das Flugzeug"""
        name = self.edit_name.text().strip()

        if not name:
            QMessageBox.warning(self, "Fehler", "Bitte geben Sie einen Namen ein.")
            self.edit_name.setFocus()
            return

        # Prüfen ob Name bereits existiert (außer bei Bearbeitung desselben)
        existing = self.repository.get_all_aircraft()
        for ac in existing:
            if ac.name.lower() == name.lower() and (not self.is_edit_mode or ac.id != self.aircraft.id):
                QMessageBox.warning(self, "Fehler", f"Ein Flugzeug mit dem Namen '{name}' existiert bereits.")
                self.edit_name.setFocus()
                return

        if not self.aircraft:
            self.aircraft = Aircraft()

        self.aircraft.name = name
        self.aircraft.type = self.edit_type.currentText().strip()
        self.aircraft.weight = self.edit_weight.value()
        self.aircraft.battery_type = self.edit_battery.currentText().strip()
        self.aircraft.notes = self.edit_notes.toPlainText().strip()

        if self.is_edit_mode:
            self.repository.update_aircraft(self.aircraft)
        else:
            self.repository.create_aircraft(self.aircraft)

        self.accept()

    def get_aircraft(self) -> Aircraft | None:
        """Gibt das erstellte/bearbeitete Flugzeug zurück"""
        return self.aircraft