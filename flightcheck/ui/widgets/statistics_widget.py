"""Statistik-Widget für FlightCheck"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox, QPushButton
)
from ...database.models import Aircraft, Flight
from ...database.repository import DatabaseRepository
from ...logic.flight_statistics import FlightStatistics
from flightcheck.i18n import tr, register_observer, unregister_observer


class StatisticsWidget(QWidget):
    """Widget zur Anzeige von Flugstatistiken"""

    def __init__(self, repository: DatabaseRepository, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.statistics = FlightStatistics(repository)
        self._setup_ui()
        # register for i18n updates
        from flightcheck.i18n import register_observer, unregister_observer
        register_observer(self._retranslate_ui)
        self._retranslate_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Titel
        title = QLabel(tr("title.stats_overview"))
        title.setObjectName("titleLabel")
        layout.addWidget(title)

        # Gesamtstatistik
        self._create_overall_stats(layout)

        # Flugzeug-spezifische Statistik
        self._create_aircraft_stats(layout)

        # Letzte Flüge
        self._create_recent_flights(layout)

    def _create_overall_stats(self, parent_layout):
        """Erstellt die Gesamtstatistik-Anzeige"""
        group = QGroupBox(tr("stat.overall"))
        layout = QHBoxLayout(group)
        layout.setSpacing(24)

        # Gesamtflüge
        flights_layout = QVBoxLayout()
        flights_layout.setSpacing(4)
        self.lbl_total_flights_label = QLabel(tr("stat.total_flights"))
        self.lbl_total_flights_label.setObjectName("statLabel")
        self.lbl_total_flights_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        flights_layout.addWidget(self.lbl_total_flights_label)

        self.lbl_total_flights = QLabel("0")
        self.lbl_total_flights.setObjectName("statValue")
        self.lbl_total_flights.setAlignment(Qt.AlignmentFlag.AlignCenter)
        flights_layout.addWidget(self.lbl_total_flights)
        layout.addLayout(flights_layout)

        # Trennlinie
        line1 = QLabel("|")
        line1.setStyleSheet("color: #BDBDBD; font-size: 24px;")
        line1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(line1)

        # Gesamtflugzeit
        time_layout = QVBoxLayout()
        time_layout.setSpacing(4)
        self.lbl_total_time_label = QLabel(tr("stat.total_time"))
        self.lbl_total_time_label.setObjectName("statLabel")
        self.lbl_total_time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        time_layout.addWidget(self.lbl_total_time_label)

        self.lbl_total_time = QLabel("00:00:00")
        self.lbl_total_time.setObjectName("statValue")
        self.lbl_total_time.setAlignment(Qt.AlignmentFlag.AlignCenter)
        time_layout.addWidget(self.lbl_total_time)
        layout.addLayout(time_layout)

        # Trennlinie
        line2 = QLabel("|")
        line2.setStyleSheet("color: #BDBDBD; font-size: 24px;")
        line2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(line2)

        # Durchschnitt
        avg_layout = QVBoxLayout()
        avg_layout.setSpacing(4)
        self.lbl_avg_label = QLabel(tr("stat.avg_time"))
        self.lbl_avg_label.setObjectName("statLabel")
        self.lbl_avg_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avg_layout.addWidget(self.lbl_avg_label)

        self.lbl_avg_time = QLabel("00:00:00")
        self.lbl_avg_time.setObjectName("statValue")
        self.lbl_avg_time.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avg_layout.addWidget(self.lbl_avg_time)
        layout.addLayout(avg_layout)

        layout.addStretch()
        parent_layout.addWidget(group)

    def _create_aircraft_stats(self, parent_layout):
        """Erstellt die Flugzeug-spezifische Statistik"""
        group = QGroupBox(tr("stat.by_aircraft"))
        layout = QVBoxLayout(group)

        # Flugzeug-Auswahl
        select_layout = QHBoxLayout()
        select_layout.addWidget(QLabel(tr("label.aircraft")))
        self.cmb_aircraft = QComboBox()
        self.cmb_aircraft.currentIndexChanged.connect(self._on_aircraft_changed)
        select_layout.addWidget(self.cmb_aircraft)
        select_layout.addStretch()
        layout.addLayout(select_layout)

        # Tabelle
        self.table_aircraft = QTableWidget()
        self.table_aircraft.setColumnCount(4)
        self.table_aircraft.setHorizontalHeaderLabels([
            tr("table.headers.aircraft"),
            tr("table.headers.flights"),
            tr("table.headers.total_time"),
            tr("table.headers.avg")
        ])
        self.table_aircraft.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table_aircraft.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table_aircraft.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table_aircraft.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table_aircraft.setAlternatingRowColors(True)
        self.table_aircraft.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_aircraft.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table_aircraft)

        parent_layout.addWidget(group)

    def _create_recent_flights(self, parent_layout):
        """Erstellt die Liste der letzten Flüge"""
        group = QGroupBox(tr("recent.group"))
        layout = QVBoxLayout(group)

        # Buttons für Bearbeiten / Löschen
        btn_layout = QHBoxLayout()
        self.btn_edit_flight = QPushButton(tr("btn.edit"))
        self.btn_edit_flight.setEnabled(False)
        self.btn_delete_flight = QPushButton(tr("btn.delete"))
        self.btn_delete_flight.setEnabled(False)
        btn_layout.addWidget(self.btn_edit_flight)
        btn_layout.addWidget(self.btn_delete_flight)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.table_recent = QTableWidget()
        self.table_recent.setColumnCount(6)
        self.table_recent.setHorizontalHeaderLabels([
            tr("table.headers.date"),
            tr("table.headers.aircraft"),
            tr("table.headers.duration"),
            tr("table.headers.location"),
            tr("table.headers.weather"),
            tr("table.headers.battery")
        ])
        self.table_recent.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table_recent.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table_recent.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table_recent.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table_recent.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.table_recent.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        self.table_recent.setAlternatingRowColors(True)
        self.table_recent.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_recent.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table_recent)

        # Verbindungen
        self.table_recent.cellDoubleClicked.connect(self._on_edit_flight)
        self.table_recent.itemSelectionChanged.connect(self._on_recent_selection_changed)
        self.btn_edit_flight.clicked.connect(self._on_edit_flight)
        self.btn_delete_flight.clicked.connect(self._on_delete_flight)

        parent_layout.addWidget(group)

    def refresh(self):
        """Aktualisiert alle Statistiken"""
        self._update_aircraft_stats()
        self._update_overall_stats()
        self._update_recent_flights()

    def _update_overall_stats(self):
        """Aktualisiert die Gesamtstatistik"""
        selected_aircraft_id = self._get_selected_aircraft_id()
        total_flights = self.statistics.get_total_flights(selected_aircraft_id)
        total_time = self.statistics.get_total_flight_time(selected_aircraft_id)
        avg_time = self.statistics.get_average_flight_time(selected_aircraft_id)

        self.lbl_total_flights.setText(str(total_flights))
        self.lbl_total_time.setText(self.statistics._format_seconds(total_time))
        self.lbl_avg_time.setText(self.statistics._format_seconds(avg_time))

    def _get_selected_aircraft_id(self) -> int | None:
        """Gibt die aktuell ausgewählte Flugzeug-ID zurück oder None für alle Flugzeuge"""
        return self.cmb_aircraft.currentData()

    def _update_aircraft_stats(self):
        """Aktualisiert die Flugzeug-Statistik"""
        aircraft_list = self.repository.get_all_aircraft()

        # ComboBox aktualisieren
        current_id = self.cmb_aircraft.currentData()
        self.cmb_aircraft.blockSignals(True)
        self.cmb_aircraft.clear()
        self.cmb_aircraft.addItem(tr("menu.all_aircraft"), None)
        for ac in aircraft_list:
            self.cmb_aircraft.addItem(ac.name, ac.id)
        # Auswahl wiederherstellen
        if current_id is not None:
            index = self.cmb_aircraft.findData(current_id)
            if index >= 0:
                self.cmb_aircraft.setCurrentIndex(index)
        self.cmb_aircraft.blockSignals(False)

        # Tabelle füllen
        stats_list = self.statistics.get_all_aircraft_statistics(aircraft_list)
        self.table_aircraft.setRowCount(len(stats_list))

        for row, stats in enumerate(stats_list):
            self.table_aircraft.setItem(row, 0, QTableWidgetItem(stats["aircraft_name"]))
            self.table_aircraft.setItem(row, 1, QTableWidgetItem(str(stats["flight_count"])))
            self.table_aircraft.setItem(row, 2, QTableWidgetItem(stats["total_flight_time_formatted"]))

            # Durchschnitt berechnen
            if stats["flight_count"] > 0:
                avg = stats["total_flight_time"] // stats["flight_count"]
                avg_str = self.statistics._format_seconds(avg)
            else:
                avg_str = "00:00:00"
            self.table_aircraft.setItem(row, 3, QTableWidgetItem(avg_str))

    def _on_aircraft_changed(self):
        """Handler für Flugzeug-Auswahländerung"""
        self._update_overall_stats()
        self._update_recent_flights()

    def _update_recent_flights(self):
        """Aktualisiert die letzten Flüge"""
        selected_aircraft_id = self._get_selected_aircraft_id()
        flights = self.statistics.get_recent_flights(20, selected_aircraft_id)
        aircraft_map = {ac.id: ac.name for ac in self.repository.get_all_aircraft()}

        self.table_recent.setRowCount(len(flights))

        for row, flight in enumerate(flights):
            # Datum
            date_item = QTableWidgetItem(str(flight.flight_date.date() if hasattr(flight.flight_date, 'date') else flight.flight_date))
            self.table_recent.setItem(row, 0, date_item)
            # Flugzeug
            self.table_recent.setItem(row, 1, QTableWidgetItem(aircraft_map.get(flight.aircraft_id, "-")))
            # Dauer
            self.table_recent.setItem(row, 2, QTableWidgetItem(self.statistics._format_seconds(flight.flight_time)))
            # Ort
            self.table_recent.setItem(row, 3, QTableWidgetItem(flight.location or ""))
            # Wetter
            self.table_recent.setItem(row, 4, QTableWidgetItem(flight.weather or ""))
            # Akku
            self.table_recent.setItem(row, 5, QTableWidgetItem(flight.battery_used or ""))

    def _on_recent_selection_changed(self):
        """Handler für Auswahl in der Tabelle der letzten Flüge"""
        selected = len(self.table_recent.selectedItems()) > 0
        self.btn_edit_flight.setEnabled(selected)
        self.btn_delete_flight.setEnabled(selected)

    def _on_edit_flight(self, *args, **kwargs):
        """Placeholder: Edit flight not implemented in this i18n-focused change set."""
        # Intentionally left as a placeholder to avoid continuing the prior edit/delete task.
        return

    def _on_delete_flight(self, *args, **kwargs):
        """Placeholder: Delete flight not implemented in this i18n-focused change set."""
        # Intentionally left as a placeholder to avoid continuing the prior edit/delete task.
        return

    def _retranslate_ui(self):
        try:
            # title
            for w in self.findChildren(QLabel):
                if w.objectName() == "titleLabel":
                    w.setText(tr("title.stats_overview"))
            # overall labels
            try:
                self.lbl_total_flights_label.setText(tr("stat.total_flights"))
                self.lbl_total_time_label.setText(tr("stat.total_time"))
                self.lbl_avg_label.setText(tr("stat.avg_time"))
            except Exception:
                pass
            # aircraft table headers
            try:
                self.table_aircraft.setHorizontalHeaderLabels([
                    tr("table.headers.aircraft"),
                    tr("table.headers.flights"),
                    tr("table.headers.total_time"),
                    tr("table.headers.avg")
                ])
            except Exception:
                pass
            # recent table headers
            try:
                self.table_recent.setHorizontalHeaderLabels([
                    tr("table.headers.date"),
                    tr("table.headers.aircraft"),
                    tr("table.headers.duration"),
                    tr("table.headers.location"),
                    tr("table.headers.weather"),
                    tr("table.headers.battery")
                ])
            except Exception:
                pass
            # buttons
            try:
                self.btn_edit_flight.setText(tr("btn.edit"))
                self.btn_delete_flight.setText(tr("btn.delete"))
            except Exception:
                pass
            # combo
            try:
                # keep selection
                current = self.cmb_aircraft.currentData()
                self.cmb_aircraft.blockSignals(True)
                self.cmb_aircraft.clear()
                self.cmb_aircraft.addItem(tr("menu.all_aircraft"), None)
                for ac in self.repository.get_all_aircraft():
                    self.cmb_aircraft.addItem(ac.name, ac.id)
                if current is not None:
                    idx = self.cmb_aircraft.findData(current)
                    if idx >= 0:
                        self.cmb_aircraft.setCurrentIndex(idx)
                self.cmb_aircraft.blockSignals(False)
            except Exception:
                pass
        except Exception:
            pass

    def closeEvent(self, event):
        try:
            from flightcheck.i18n import unregister_observer
            unregister_observer(self._retranslate_ui)
        except Exception:
            pass
        super().closeEvent(event)
