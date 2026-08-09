"""Statistik-Widget für FlightCheck"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox
)
from ...database.models import Aircraft, Flight
from ...database.repository import DatabaseRepository
from ...logic.flight_statistics import FlightStatistics


class StatisticsWidget(QWidget):
    """Widget zur Anzeige von Flugstatistiken"""

    def __init__(self, repository: DatabaseRepository, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.statistics = FlightStatistics(repository)
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Titel
        title = QLabel("Statistik & Übersicht")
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
        group = QGroupBox("Gesamtstatistik")
        layout = QHBoxLayout(group)
        layout.setSpacing(24)

        # Gesamtflüge
        flights_layout = QVBoxLayout()
        flights_layout.setSpacing(4)
        self.lbl_total_flights_label = QLabel("Gesamtflüge")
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
        self.lbl_total_time_label = QLabel("Gesamtflugzeit")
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
        self.lbl_avg_label = QLabel("Ø Flugzeit")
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
        group = QGroupBox("Statistik pro Flugzeug")
        layout = QVBoxLayout(group)

        # Flugzeug-Auswahl
        select_layout = QHBoxLayout()
        select_layout.addWidget(QLabel("Flugzeug:"))
        self.cmb_aircraft = QComboBox()
        self.cmb_aircraft.currentIndexChanged.connect(self._on_aircraft_changed)
        select_layout.addWidget(self.cmb_aircraft)
        select_layout.addStretch()
        layout.addLayout(select_layout)

        # Tabelle
        self.table_aircraft = QTableWidget()
        self.table_aircraft.setColumnCount(4)
        self.table_aircraft.setHorizontalHeaderLabels(["Flugzeug", "Flüge", "Gesamtzeit", "Ø Zeit"])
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
        group = QGroupBox("Letzte Flüge")
        layout = QVBoxLayout(group)

        self.table_recent = QTableWidget()
        self.table_recent.setColumnCount(6)
        self.table_recent.setHorizontalHeaderLabels(["Datum", "Flugzeug", "Dauer", "Ort", "Wetter", "Akku"])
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

        parent_layout.addWidget(group)

    def refresh(self):
        """Aktualisiert alle Statistiken"""
        self._update_overall_stats()
        self._update_aircraft_stats()
        self._update_recent_flights()

    def _update_overall_stats(self):
        """Aktualisiert die Gesamtstatistik"""
        total_flights = self.statistics.get_total_flights()
        total_time = self.statistics.get_total_flight_time()
        avg_time = self.statistics.get_average_flight_time()

        self.lbl_total_flights.setText(str(total_flights))
        self.lbl_total_time.setText(self.statistics._format_seconds(total_time))
        self.lbl_avg_time.setText(self.statistics._format_seconds(avg_time))

    def _update_aircraft_stats(self):
        """Aktualisiert die Flugzeug-Statistik"""
        aircraft_list = self.repository.get_all_aircraft()

        # ComboBox aktualisieren
        current_id = self.cmb_aircraft.currentData()
        self.cmb_aircraft.blockSignals(True)
        self.cmb_aircraft.clear()
        self.cmb_aircraft.addItem("Alle Flugzeuge", None)
        for ac in aircraft_list:
            self.cmb_aircraft.addItem(ac.name, ac.id)
        # Auswahl wiederherstellen
        if current_id:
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
        # Die Tabelle zeigt immer alle Flugzeuge, die ComboBox filtert nur die Detail-Anzeige
        # Hier könnte man eine Detail-Anzeige für das ausgewählte Flugzeug hinzufügen
        pass

    def _update_recent_flights(self):
        """Aktualisiert die letzten Flüge"""
        flights = self.statistics.get_recent_flights(20)
        aircraft_map = {ac.id: ac.name for ac in self.repository.get_all_aircraft()}

        self.table_recent.setRowCount(len(flights))

        for row, flight in enumerate(flights):
            # Datum
            date_str = flight.flight_date.strftime("%d.%m.%Y") if flight.flight_date else "-"
            self.table_recent.setItem(row, 0, QTableWidgetItem(date_str))

            # Flugzeug
            ac_name = aircraft_map.get(flight.aircraft_id, "Unbekannt")
            self.table_recent.setItem(row, 1, QTableWidgetItem(ac_name))

            # Dauer
            self.table_recent.setItem(row, 2, QTableWidgetItem(flight.format_flight_time()))

            # Ort
            self.table_recent.setItem(row, 3, QTableWidgetItem(flight.location or "-"))

            # Wetter
            self.table_recent.setItem(row, 4, QTableWidgetItem(flight.weather or "-"))

            # Akku
            self.table_recent.setItem(row, 5, QTableWidgetItem(flight.battery_used or "-"))