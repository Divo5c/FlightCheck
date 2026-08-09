"""Dialog für Flugprotokoll"""
from PyQt6.QtCore import Qt, QDate, QTime
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QFormLayout, QLineEdit, QTextEdit, QComboBox, QSpinBox,
    QDoubleSpinBox, QDateEdit, QTimeEdit, QDialogButtonBox,
    QLabel, QMessageBox, QGroupBox, QCheckBox, QScrollArea,
    QPushButton
)
from ..database.models import Flight, ChecklistItem, ChecklistResult
from ..database.repository import DatabaseRepository
from ..logic.checklist_validator import ChecklistValidator
from datetime import datetime, date


class FlightDialog(QDialog):
    """Dialog für Flugprotokoll - Pre-Flight Checkliste und Post-Flight Daten"""

    def __init__(self, repository: DatabaseRepository, aircraft_id: int,
                 flight: Flight | None = None, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.validator = ChecklistValidator(repository)
        self.aircraft_id = aircraft_id
        self.flight = flight
        self.is_edit_mode = flight is not None
        self.checklist_items: list[ChecklistItem] = []
        self.checklist_checkboxes: dict[int, QCheckBox] = {}

        self.setWindowTitle("Flug bearbeiten" if self.is_edit_mode else "Neuer Flug")
        self.setMinimumSize(700, 600)
        self.setModal(True)

        self._setup_ui()
        self._load_checklist()
        if self.is_edit_mode:
            self._load_flight_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        # Tab Widget
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # Tab 1: Pre-Flight Checkliste
        self._create_preflight_tab()

        # Tab 2: Flugdaten
        self._create_flight_data_tab()

        # Dialog-Buttons
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self._on_accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

        # Button-Status aktualisieren
        self._update_start_button()

    def _create_preflight_tab(self):
        """Erstellt den Pre-Flight Checklisten-Tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(12)

        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Pre-Flight Checkliste")
        title.setObjectName("titleLabel")
        header_layout.addWidget(title)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Info
        self.lbl_checklist_info = QLabel()
        self.lbl_checklist_info.setObjectName("subtitleLabel")
        self.lbl_checklist_info.setWordWrap(True)
        layout.addWidget(self.lbl_checklist_info)

        # Checkliste in ScrollArea
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.checklist_container = QWidget()
        self.checklist_layout = QVBoxLayout(self.checklist_container)
        self.checklist_layout.setSpacing(8)
        self.checklist_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(self.checklist_container)

        layout.addWidget(scroll)

        # Button zum Starten
        self.btn_start_flight = QPushButton("✈ Flug starten")
        self.btn_start_flight.setMinimumHeight(48)
        self.btn_start_flight.setStyleSheet("font-size: 16px; font-weight: 600;")
        self.btn_start_flight.clicked.connect(self._on_start_flight)
        layout.addWidget(self.btn_start_flight)

        self.tabs.addTab(tab, "✓ Pre-Flight")

    def _create_flight_data_tab(self):
        """Erstellt den Flugdaten-Tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(16)

        # Formular
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        form_layout.setSpacing(12)

        # Datum
        self.edit_date = QDateEdit()
        self.edit_date.setCalendarPopup(True)
        self.edit_date.setDate(QDate.currentDate())
        self.edit_date.setDisplayFormat("dd.MM.yyyy")
        form_layout.addRow("Datum *:", self.edit_date)

        # Flugzeit
        time_layout = QHBoxLayout()
        time_layout.setSpacing(8)

        self.edit_hours = QSpinBox()
        self.edit_hours.setRange(0, 24)
        self.edit_hours.setSuffix(" h")
        self.edit_hours.setMinimumWidth(80)
        time_layout.addWidget(self.edit_hours)

        self.edit_minutes = QSpinBox()
        self.edit_minutes.setRange(0, 59)
        self.edit_minutes.setSuffix(" min")
        self.edit_minutes.setMinimumWidth(80)
        time_layout.addWidget(self.edit_minutes)

        self.edit_seconds = QSpinBox()
        self.edit_seconds.setRange(0, 59)
        self.edit_seconds.setSuffix(" s")
        self.edit_seconds.setMinimumWidth(80)
        time_layout.addWidget(self.edit_seconds)

        time_layout.addStretch()
        form_layout.addRow("Flugzeit *:", time_layout)

        # Ort
        self.edit_location = QLineEdit()
        self.edit_location.setPlaceholderText("z.B. Flugplatz Musterstadt, Eigenes Grundstück")
        form_layout.addRow("Ort:", self.edit_location)

        # Wetter
        self.edit_weather = QComboBox()
        self.edit_weather.setEditable(True)
        self.edit_weather.addItems([
            "Sonnig", "Teilweise bewölkt", "Bewölkt", "Leichter Regen",
            "Windig", "Stark windig", "Neblig", "Sonstiges"
        ])
        self.edit_weather.setPlaceholderText("Wetter auswählen oder eingeben")
        form_layout.addRow("Wetter:", self.edit_weather)

        # Verwendeter Akku
        self.edit_battery = QLineEdit()
        self.edit_battery.setPlaceholderText("z.B. LiPo 4S 1500mAh #1")
        form_layout.addRow("Akku:", self.edit_battery)

        # Notizen
        self.edit_notes = QTextEdit()
        self.edit_notes.setMaximumHeight(120)
        self.edit_notes.setPlaceholderText("Notizen zum Flug...")
        form_layout.addRow("Notizen:", self.edit_notes)

        layout.addLayout(form_layout)

        # Hinweis
        hint = QLabel("* Pflichtfeld")
        hint.setObjectName("subtitleLabel")
        layout.addWidget(hint)

        layout.addStretch()
        self.tabs.addTab(tab, "📋 Flugdaten")

        # Tab 2 initial deaktivieren bis Checkliste erfüllt
        self.tabs.setTabEnabled(1, False)

    def _load_checklist(self):
        """Lädt die Checklistenpunkte für das Flugzeug"""
        self.checklist_items = self.repository.get_checklist_items(self.aircraft_id)

        # Container leeren
        while self.checklist_layout.count():
            child = self.checklist_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.checklist_checkboxes.clear()

        if not self.checklist_items:
            label = QLabel("Keine Checklistenpunkte definiert.\nKlicken Sie im Hauptfenster auf 'Checkliste verwalten'.")
            label.setObjectName("subtitleLabel")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setWordWrap(True)
            self.checklist_layout.addWidget(label)
            self.lbl_checklist_info.setText("⚠ Keine Checkliste definiert - Flug kann ohne Prüfung gestartet werden")
            return

        # Checklistenpunkte nach Kategorie gruppieren
        categories = {}
        for item in self.checklist_items:
            cat = item.category or "Pre-Flight"
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(item)

        mandatory_count = sum(1 for item in self.checklist_items if item.is_mandatory)
        self.lbl_checklist_info.setText(
            f"{len(self.checklist_items)} Checklistenpunkte ({mandatory_count} Pflichtpunkte) - "
            "Alle Pflichtpunkte müssen abgehakt sein, um den Flug zu starten."
        )

        # Kategorien anzeigen
        for cat_name, items in categories.items():
            # Kategorie-Header
            cat_label = QLabel(cat_name)
            cat_label.setStyleSheet("font-weight: 600; font-size: 14px; color: #1565C0; margin-top: 8px;")
            self.checklist_layout.addWidget(cat_label)

            for item in items:
                self._add_checklist_item_widget(item)

    def _add_checklist_item_widget(self, item: ChecklistItem):
        """Fügt einen Checklistenpunkt als Widget hinzu"""
        widget = QWidget()
        widget_layout = QHBoxLayout(widget)
        widget_layout.setContentsMargins(8, 8, 8, 8)
        widget_layout.setSpacing(12)

        # Checkbox
        checkbox = QCheckBox()
        checkbox.setProperty("checklist_item_id", item.id)
        checkbox.stateChanged.connect(self._on_checklist_changed)
        self.checklist_checkboxes[item.id] = checkbox
        widget_layout.addWidget(checkbox)

        # Text
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)

        title_label = QLabel(item.title)
        title_label.setStyleSheet("font-weight: 500; font-size: 14px;")
        text_layout.addWidget(title_label)

        if item.description:
            desc_label = QLabel(item.description)
            desc_label.setObjectName("subtitleLabel")
            desc_label.setWordWrap(True)
            text_layout.addWidget(desc_label)

        # Meta-Info
        meta_layout = QHBoxLayout()
        meta_layout.setSpacing(8)

        cat_label = QLabel(f"[{item.category}]")
        cat_label.setObjectName("subtitleLabel")
        meta_layout.addWidget(cat_label)

        if item.is_mandatory:
            mandatory_label = QLabel("⚠ PFLICHT")
            mandatory_label.setStyleSheet("color: #f44336; font-weight: 600; font-size: 11px;")
            meta_layout.addWidget(mandatory_label)

        meta_layout.addStretch()
        text_layout.addLayout(meta_layout)

        widget_layout.addLayout(text_layout)
        widget_layout.addStretch()

        # Styling
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 6px;
            }
            QWidget:hover {
                border-color: #2196F3;
                background-color: #FAFAFA;
            }
        """)

        self.checklist_layout.addWidget(widget)

    def _on_checklist_changed(self):
        """Handler für Checklisten-Änderungen"""
        self._update_start_button()

    def _update_start_button(self):
        """Aktualisiert den Start-Button basierend auf Checklisten-Status"""
        all_mandatory_checked = self._are_all_mandatory_checked()

        if all_mandatory_checked:
            self.btn_start_flight.setText("✈ Flug starten")
            self.btn_start_flight.setEnabled(True)
            self.btn_start_flight.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    font-size: 16px;
                    font-weight: 600;
                    padding: 12px;
                    border-radius: 6px;
                }
                QPushButton:hover {
                    background-color: #43A047;
                }
            """)
            self.tabs.setTabEnabled(1, True)
        else:
            missing = self._get_missing_mandatory_count()
            self.btn_start_flight.setText(f"⛔ {missing} Pflichtpunkt{'e' if missing != 1 else ''} fehlen")
            self.btn_start_flight.setEnabled(False)
            self.btn_start_flight.setStyleSheet("""
                QPushButton {
                    background-color: #BDBDBD;
                    color: #757575;
                    font-size: 16px;
                    font-weight: 600;
                    padding: 12px;
                    border-radius: 6px;
                }
            """)
            self.tabs.setTabEnabled(1, False)

    def _are_all_mandatory_checked(self) -> bool:
        """Prüft ob alle Pflichtpunkte abgehakt sind"""
        for item in self.checklist_items:
            if item.is_mandatory:
                checkbox = self.checklist_checkboxes.get(item.id)
                if not checkbox or not checkbox.isChecked():
                    return False
        return True

    def _get_missing_mandatory_count(self) -> int:
        """Gibt Anzahl fehlender Pflichtpunkte zurück"""
        count = 0
        for item in self.checklist_items:
            if item.is_mandatory:
                checkbox = self.checklist_checkboxes.get(item.id)
                if not checkbox or not checkbox.isChecked():
                    count += 1
        return count

    def _on_start_flight(self):
        """Wechselt zum Flugdaten-Tab"""
        self.tabs.setCurrentIndex(1)
        self.edit_date.setFocus()

    def _load_flight_data(self):
        """Lädt Flugdaten in das Formular (Bearbeitungsmodus)"""
        if not self.flight:
            return

        if self.flight.flight_date:
            self.edit_date.setDate(QDate(self.flight.flight_date))

        # Flugzeit aufteilen
        hours = self.flight.flight_time // 3600
        minutes = (self.flight.flight_time % 3600) // 60
        seconds = self.flight.flight_time % 60
        self.edit_hours.setValue(hours)
        self.edit_minutes.setValue(minutes)
        self.edit_seconds.setValue(seconds)

        self.edit_location.setText(self.flight.location or "")
        self.edit_weather.setCurrentText(self.flight.weather or "")
        self.edit_battery.setText(self.flight.battery_used or "")
        self.edit_notes.setPlainText(self.flight.notes or "")

        # Checklisten-Ergebnisse laden
        results = self.repository.get_checklist_results(self.flight.id)
        checked_ids = {r.checklist_item_id for r in results if r.is_checked}
        for item_id, checkbox in self.checklist_checkboxes.items():
            checkbox.setChecked(item_id in checked_ids)

        # Tabs aktivieren
        self.tabs.setTabEnabled(1, True)

    def _on_accept(self):
        """Validiert und speichert den Flug"""
        # Validierung
        if not self.edit_date.date().isValid():
            QMessageBox.warning(self, "Fehler", "Bitte geben Sie ein gültiges Datum ein.")
            self.tabs.setCurrentIndex(1)
            self.edit_date.setFocus()
            return

        flight_time = (self.edit_hours.value() * 3600 +
                       self.edit_minutes.value() * 60 +
                       self.edit_seconds.value())

        if flight_time <= 0:
            QMessageBox.warning(self, "Fehler", "Bitte geben Sie eine Flugzeit > 0 ein.")
            self.tabs.setCurrentIndex(1)
            self.edit_hours.setFocus()
            return

        # Im Neuanlagemodus: Checkliste prüfen
        if not self.is_edit_mode:
            if not self._are_all_mandatory_checked():
                missing = self._get_missing_mandatory_titles()
                QMessageBox.warning(
                    self,
                    "Checkliste unvollständig",
                    "Folgende Pflichtpunkte sind nicht abgehakt:\n\n" + "\n".join(f"• {m}" for m in missing)
                )
                self.tabs.setCurrentIndex(0)
                return

        # Flug-Objekt erstellen/aktualisieren
        if not self.flight:
            self.flight = Flight(aircraft_id=self.aircraft_id)

        self.flight.flight_date = datetime.combine(
            self.edit_date.date().toPyDate(),
            datetime.min.time()
        )
        self.flight.flight_time = flight_time
        self.flight.location = self.edit_location.text().strip()
        self.flight.weather = self.edit_weather.currentText().strip()
        self.flight.battery_used = self.edit_battery.text().strip()
        self.flight.notes = self.edit_notes.toPlainText().strip()

        # Speichern
        if self.is_edit_mode:
            self.repository.update_flight(self.flight)
        else:
            self.repository.create_flight(self.flight)

        # Checklisten-Ergebnisse speichern
        results = []
        for item_id, checkbox in self.checklist_checkboxes.items():
            result = ChecklistResult(
                flight_id=self.flight.id,
                checklist_item_id=item_id,
                is_checked=checkbox.isChecked(),
                checked_at=datetime.now() if checkbox.isChecked() else None
            )
            results.append(result)

        self.repository.save_checklist_results(self.flight.id, results)

        self.accept()

    def _get_missing_mandatory_titles(self) -> list[str]:
        """Gibt Titel der fehlenden Pflichtpunkte zurück"""
        missing = []
        for item in self.checklist_items:
            if item.is_mandatory:
                checkbox = self.checklist_checkboxes.get(item.id)
                if not checkbox or not checkbox.isChecked():
                    missing.append(item.title)
        return missing

    def get_flight(self) -> Flight | None:
        """Gibt das erstellte/bearbeitete Flugprotokoll zurück"""
        return self.flight