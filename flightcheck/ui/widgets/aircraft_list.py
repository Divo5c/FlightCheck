"""Flugzeuglisten-Widget für FlightCheck"""
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QMessageBox, QInputDialog
)
from ...database.models import Aircraft
from ...database.repository import DatabaseRepository
from flightcheck.i18n import tr, register_observer, unregister_observer


class AircraftListWidget(QWidget):
    """Widget zur Anzeige und Verwaltung der Flugzeugliste"""

    aircraft_selected = pyqtSignal(Aircraft)
    aircraft_changed = pyqtSignal()  # Signal wenn Liste sich ändert

    def __init__(self, repository: DatabaseRepository, parent=None):
        super().__init__(parent)
        self.repository = repository
        self._setup_ui()
        register_observer(self._retranslate_ui)
        self._retranslate_ui()
        self._load_aircraft()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Header
        header_layout = QHBoxLayout()
        title = QLabel(tr("title.aircrafts"))
        title.setObjectName("titleLabel")
        header_layout.addWidget(title)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Liste
        self.list_widget = QListWidget()
        self.list_widget.setAlternatingRowColors(True)
        self.list_widget.currentItemChanged.connect(self._on_selection_changed)
        self.list_widget.itemDoubleClicked.connect(self._on_edit_aircraft)
        layout.addWidget(self.list_widget)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)

        self.btn_new = QPushButton(tr("btn.new"))
        self.btn_new.clicked.connect(self._on_new_aircraft)
        button_layout.addWidget(self.btn_new)

        self.btn_edit = QPushButton(tr("btn.edit"))
        self.btn_edit.setObjectName("secondaryButton")
        self.btn_edit.clicked.connect(self._on_edit_aircraft)
        self.btn_edit.setEnabled(False)
        button_layout.addWidget(self.btn_edit)

        self.btn_delete = QPushButton(tr("btn.delete"))
        self.btn_delete.setObjectName("dangerButton")
        self.btn_delete.clicked.connect(self._on_delete_aircraft)
        self.btn_delete.setEnabled(False)
        button_layout.addWidget(self.btn_delete)

        layout.addLayout(button_layout)

    def _load_aircraft(self):
        """Lädt alle Flugzeuge in die Liste"""
        self.list_widget.clear()
        aircraft_list = self.repository.get_all_aircraft()

        for aircraft in aircraft_list:
            item = QListWidgetItem(aircraft.name)
            item.setData(Qt.ItemDataRole.UserRole, aircraft)
            # Tooltip mit Details
            details = []
            if aircraft.type:
                details.append(f"{tr('label.type')} {aircraft.type}")
            if aircraft.weight:
                details.append(f"{tr('label.weight')} {aircraft.weight:.0f}g")
            if aircraft.battery_type:
                details.append(f"{tr('label.battery')} {aircraft.battery_type}")
            item.setToolTip("\n".join(details) if details else tr('msg.no_details'))
            self.list_widget.addItem(item)

        # Ersten Eintrag auswählen
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)

    def _on_selection_changed(self, current, previous):
        """Handler für Selektionsänderung"""
        has_selection = current is not None
        self.btn_edit.setEnabled(has_selection)
        self.btn_delete.setEnabled(has_selection)

        if has_selection:
            aircraft = current.data(Qt.ItemDataRole.UserRole)
            self.aircraft_selected.emit(aircraft)

    def _on_new_aircraft(self):
        """Öffnet Dialog für neues Flugzeug"""
        from ..aircraft_dialog import AircraftDialog
        dialog = AircraftDialog(self.repository, parent=self)
        if dialog.exec() == AircraftDialog.DialogCode.Accepted:
            self._load_aircraft()
            self.aircraft_changed.emit()

    def _on_edit_aircraft(self):
        """Öffnet Dialog zum Bearbeiten des ausgewählten Flugzeugs"""
        current = self.list_widget.currentItem()
        if not current:
            return

        aircraft = current.data(Qt.ItemDataRole.UserRole)
        from ..aircraft_dialog import AircraftDialog
        dialog = AircraftDialog(self.repository, aircraft, parent=self)
        if dialog.exec() == AircraftDialog.DialogCode.Accepted:
            self._load_aircraft()
            self.aircraft_changed.emit()

    def _on_delete_aircraft(self):
        """Löscht das ausgewählte Flugzeug"""
        current = self.list_widget.currentItem()
        if not current:
            return

        aircraft = current.data(Qt.ItemDataRole.UserRole)

        reply = QMessageBox.question(
            self,
            tr("title.delete_aircraft") if tr("title.delete_aircraft") else tr("menu.new_aircraft"),
            tr("msg.delete_aircraft_confirm", name=aircraft.name),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.repository.delete_aircraft(aircraft.id)
            self._load_aircraft()
            self.aircraft_changed.emit()

    def get_selected_aircraft(self) -> Aircraft | None:
        """Gibt das aktuell ausgewählte Flugzeug zurück"""
        current = self.list_widget.currentItem()
        if current:
            return current.data(Qt.ItemDataRole.UserRole)
        return None

    def refresh(self):
        """Aktualisiert die Liste"""
        current_aircraft = self.get_selected_aircraft()
        self._load_aircraft()

        # Versuche vorherige Auswahl wiederherzustellen
        if current_aircraft:
            for i in range(self.list_widget.count()):
                item = self.list_widget.item(i)
                ac = item.data(Qt.ItemDataRole.UserRole)
                if ac.id == current_aircraft.id:
                    self.list_widget.setCurrentItem(item)
                    break

    def _retranslate_ui(self):
        try:
            # header
            for w in self.findChildren(QLabel):
                if w.objectName() == "titleLabel":
                    w.setText(tr("title.aircrafts"))
            # buttons
            try:
                self.btn_new.setText(tr("btn.new"))
                self.btn_edit.setText(tr("btn.edit"))
                self.btn_delete.setText(tr("btn.delete"))
            except Exception:
                pass
        except Exception:
            pass

    def closeEvent(self, event):
        try:
            unregister_observer(self._retranslate_ui)
        except Exception:
            pass
        super().closeEvent(event)
