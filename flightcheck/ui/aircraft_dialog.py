"""Dialog für Flugzeugprofile"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QTextEdit, QComboBox, QDoubleSpinBox, QDialogButtonBox,
    QLabel, QMessageBox
)
from ..database.models import Aircraft
from ..database.repository import DatabaseRepository
from flightcheck.i18n import tr, register_observer, unregister_observer


class AircraftDialog(QDialog):
    """Dialog zum Erstellen/Bearbeiten von Flugzeugprofilen"""

    def __init__(self, repository: DatabaseRepository, aircraft: Aircraft | None = None, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.aircraft = aircraft
        self.is_edit_mode = aircraft is not None

        self.setMinimumWidth(450)
        self.setModal(True)

        self._setup_ui()
        register_observer(self._retranslate_ui)
        self._retranslate_ui()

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
        self.edit_name.setPlaceholderText(tr("ph.aircraft_name_example"))
        form_layout.addRow(tr("label.name"), self.edit_name)

        # Typ
        self.edit_type = QComboBox()
        self.edit_type.setEditable(True)
        self._populate_type_options()
        self.edit_type.setPlaceholderText(tr("ph.type_placeholder"))
        form_layout.addRow(tr("label.type"), self.edit_type)

        # Gewicht
        self.edit_weight = QDoubleSpinBox()
        self.edit_weight.setRange(0, 100000)
        self.edit_weight.setSuffix(" g")
        self.edit_weight.setDecimals(1)
        self.edit_weight.setSingleStep(10)
        form_layout.addRow(tr("label.weight"), self.edit_weight)

        # Akku-Typ
        self.edit_battery = QComboBox()
        self.edit_battery.setEditable(True)
        self._populate_battery_options()
        self.edit_battery.setPlaceholderText(tr("ph.battery_example"))
        form_layout.addRow(tr("label.battery"), self.edit_battery)

        # Notizen
        self.edit_notes = QTextEdit()
        self.edit_notes.setMaximumHeight(100)
        self.edit_notes.setPlaceholderText(tr("ph.notes_aircraft"))
        form_layout.addRow(tr("label.notes"), self.edit_notes)

        layout.addLayout(form_layout)

        # Hinweis
        hint = QLabel(tr("hint.required"))
        hint.setObjectName("subtitleLabel")
        layout.addWidget(hint)

        # Buttons
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self._on_accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

    def _populate_type_options(self):
        current_text = self.edit_type.currentText()
        self.edit_type.blockSignals(True)
        self.edit_type.clear()
        self.edit_type.addItems([
            tr("type.fixed_wing"), tr("type.helicopter"),
            tr("type.vtol"), tr("type.fpv"), tr("type.other")
        ])
        if current_text:
            idx = self.edit_type.findText(current_text)
            if idx >= 0:
                self.edit_type.setCurrentIndex(idx)
            else:
                self.edit_type.setCurrentText(current_text)
        self.edit_type.blockSignals(False)

    def _populate_battery_options(self):
        current_text = self.edit_battery.currentText()
        self.edit_battery.blockSignals(True)
        self.edit_battery.clear()
        self.edit_battery.addItems([
            "LiPo 1S", "LiPo 2S", "LiPo 3S", "LiPo 4S", "LiPo 5S", "LiPo 6S",
            "LiIon 1S", "LiIon 2S", "LiIon 3S", "LiIon 4S", "LiIon 6S",
            "LiFe 1S", "LiFe 2S", "LiFe 3S", "LiFe 4S",
            "NiMH", tr("option.battery.other")
        ])
        if current_text:
            idx = self.edit_battery.findText(current_text)
            if idx >= 0:
                self.edit_battery.setCurrentIndex(idx)
            else:
                self.edit_battery.setCurrentText(current_text)
        self.edit_battery.blockSignals(False)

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
            QMessageBox.warning(self, tr("title.edit_aircraft"), tr("msg.name_required"))
            self.edit_name.setFocus()
            return

        # Prüfen ob Name bereits existiert (außer bei Bearbeitung desselben)
        existing = self.repository.get_all_aircraft()
        for ac in existing:
            if ac.name.lower() == name.lower() and (not self.is_edit_mode or ac.id != self.aircraft.id):
                QMessageBox.warning(self, tr("title.edit_aircraft"), tr("msg.name_exists", name=name))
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

    def _retranslate_ui(self):
        """Aktualisiert sichtbare Texte bei Sprachwechsel"""
        self.setWindowTitle(tr("title.edit_aircraft") if self.is_edit_mode else tr("title.new_aircraft"))
        self.edit_name.setPlaceholderText(tr("ph.aircraft_name_example"))
        self.edit_type.setPlaceholderText(tr("ph.type_placeholder"))
        self.edit_battery.setPlaceholderText(tr("ph.battery_example"))
        self.edit_notes.setPlaceholderText(tr("ph.notes_aircraft"))
        self._populate_type_options()
        self._populate_battery_options()
        self._update_button_box_texts()
        # Update hint label
        for w in self.findChildren(QLabel):
            if w.objectName() == "subtitleLabel":
                w.setText(tr("hint.required"))
                break

    def _update_button_box_texts(self):
        ok_button = self.button_box.button(QDialogButtonBox.StandardButton.Ok)
        cancel_button = self.button_box.button(QDialogButtonBox.StandardButton.Cancel)
        if ok_button:
            ok_button.setText(tr("btn.ok"))
        if cancel_button:
            cancel_button.setText(tr("btn.cancel"))

    def closeEvent(self, event):
        try:
            unregister_observer(self._retranslate_ui)
        except Exception:
            pass
        super().closeEvent(event)
