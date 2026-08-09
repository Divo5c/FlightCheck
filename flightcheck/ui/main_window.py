"""Hauptfenster für FlightCheck"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter,
    QTabWidget, QMenuBar, QStatusBar, QMessageBox, QFileDialog,
    QLabel, QPushButton, QToolBar
)
from PyQt6.QtGui import QAction, QIcon

from ..database.repository import DatabaseRepository
from ..database.models import Aircraft
from .widgets import AircraftListWidget, ChecklistWidget, StatisticsWidget
from .aircraft_dialog import AircraftDialog
from .flight_dialog import FlightDialog


class MainWindow(QMainWindow):
    """Hauptfenster der FlightCheck Applikation"""

    def __init__(self, repository: DatabaseRepository):
        super().__init__()
        self.repository = repository
        self.current_aircraft: Aircraft | None = None

        self.setWindowTitle("FlightCheck - RC Pilot Checklisten & Flugprotokoll")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)

        self._setup_ui()
        self._setup_menu()
        self._setup_toolbar()
        self._setup_statusbar()

        # Signale verbinden
        self.aircraft_list.aircraft_selected.connect(self._on_aircraft_selected)
        self.aircraft_list.aircraft_changed.connect(self._on_aircraft_list_changed)
        self.checklist_widget.checklist_changed.connect(self._on_checklist_changed)

    def _setup_ui(self):
        """Erstellt die Haupt-UI"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(8)

        # Splitter für linke/rechte Seite
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        # Linke Seite: Flugzeugliste
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        self.aircraft_list = AircraftListWidget(self.repository)
        left_layout.addWidget(self.aircraft_list)

        # Neuer Flug Button
        self.btn_new_flight = QPushButton("✈ Neuer Flug")
        self.btn_new_flight.setMinimumHeight(48)
        self.btn_new_flight.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 16px;
                font-weight: 600;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #43A047;
            }
            QPushButton:disabled {
                background-color: #BDBDBD;
                color: #757575;
            }
        """)
        self.btn_new_flight.clicked.connect(self._on_new_flight)
        self.btn_new_flight.setEnabled(False)
        left_layout.addWidget(self.btn_new_flight)

        splitter.addWidget(left_widget)

        # Rechte Seite: Tabs
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        self.tabs = QTabWidget()
        right_layout.addWidget(self.tabs)

        # Tab 1: Checkliste
        self.checklist_widget = ChecklistWidget(self.repository)
        self.tabs.addTab(self.checklist_widget, "✓ Checkliste")

        # Tab 2: Statistik
        self.statistics_widget = StatisticsWidget(self.repository)
        self.tabs.addTab(self.statistics_widget, "📊 Statistik")

        splitter.addWidget(right_widget)

        # Splitter-Größen setzen (30% links, 70% rechts)
        splitter.setSizes([350, 1050])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

    def _setup_menu(self):
        """Erstellt die Menüleiste"""
        menubar = self.menuBar()

        # Datei-Menü
        file_menu = menubar.addMenu("&Datei")

        act_new_aircraft = QAction("Neues Flugzeug", self)
        act_new_aircraft.setShortcut("Ctrl+N")
        act_new_aircraft.triggered.connect(self._on_new_aircraft)
        file_menu.addAction(act_new_aircraft)

        act_new_flight = QAction("Neuer Flug", self)
        act_new_flight.setShortcut("Ctrl+F")
        act_new_flight.triggered.connect(self._on_new_flight)
        file_menu.addAction(act_new_flight)

        file_menu.addSeparator()

        act_export = QAction("Datenbank exportieren...", self)
        act_export.triggered.connect(self._on_export_database)
        file_menu.addAction(act_export)

        act_import = QAction("Datenbank importieren...", self)
        act_import.triggered.connect(self._on_import_database)
        file_menu.addAction(act_import)

        file_menu.addSeparator()

        act_exit = QAction("Beenden", self)
        act_exit.setShortcut("Ctrl+Q")
        act_exit.triggered.connect(self.close)
        file_menu.addAction(act_exit)

        # Bearbeiten-Menü
        edit_menu = menubar.addMenu("&Bearbeiten")

        act_manage_checklist = QAction("Checkliste verwalten", self)
        act_manage_checklist.setShortcut("Ctrl+L")
        act_manage_checklist.triggered.connect(self._on_manage_checklist)
        edit_menu.addAction(act_manage_checklist)

        # Ansicht-Menü
        view_menu = menubar.addMenu("&Ansicht")

        act_refresh = QAction("Aktualisieren", self)
        act_refresh.setShortcut("F5")
        act_refresh.triggered.connect(self._on_refresh)
        view_menu.addAction(act_refresh)

        view_menu.addSeparator()

        self.act_dark_mode = QAction("Dunkler Modus", self)
        self.act_dark_mode.setCheckable(True)
        self.act_dark_mode.triggered.connect(self._on_toggle_dark_mode)
        view_menu.addAction(self.act_dark_mode)

        # Hilfe-Menü
        help_menu = menubar.addMenu("&Hilfe")

        act_about = QAction("Über FlightCheck", self)
        act_about.triggered.connect(self._on_about)
        help_menu.addAction(act_about)

    def _setup_toolbar(self):
        """Erstellt die Toolbar"""
        toolbar = QToolBar("Haupt-Toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        # Neues Flugzeug
        act_new_aircraft = QAction("➕ Neues Flugzeug", self)
        act_new_aircraft.triggered.connect(self._on_new_aircraft)
        toolbar.addAction(act_new_aircraft)

        # Neuer Flug
        self.act_new_flight = QAction("✈ Neuer Flug", self)
        self.act_new_flight.triggered.connect(self._on_new_flight)
        self.act_new_flight.setEnabled(False)
        toolbar.addAction(self.act_new_flight)

        toolbar.addSeparator()

        # Checkliste verwalten
        self.act_manage_checklist = QAction("📋 Checkliste verwalten", self)
        self.act_manage_checklist.triggered.connect(self._on_manage_checklist)
        self.act_manage_checklist.setEnabled(False)
        toolbar.addAction(self.act_manage_checklist)

        toolbar.addSeparator()

        # Aktualisieren
        act_refresh = QAction("🔄 Aktualisieren", self)
        act_refresh.triggered.connect(self._on_refresh)
        toolbar.addAction(act_refresh)

    def _setup_statusbar(self):
        """Erstellt die Statusleiste"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)

        self.lbl_status = QLabel("Bereit")
        self.statusbar.addWidget(self.lbl_status)

        self.lbl_aircraft_info = QLabel("")
        self.statusbar.addPermanentWidget(self.lbl_aircraft_info)

    def _on_aircraft_selected(self, aircraft: Aircraft):
        """Handler für Flugzeug-Selektion"""
        self.current_aircraft = aircraft
        self.checklist_widget.set_aircraft(aircraft.id)
        self.btn_new_flight.setEnabled(True)
        self.act_new_flight.setEnabled(True)
        self.act_manage_checklist.setEnabled(True)

        self.lbl_aircraft_info.setText(f"Aktuell: {aircraft.name}")
        self.statusbar.showMessage(f"Flugzeug '{aircraft.name}' ausgewählt", 3000)

    def _on_aircraft_list_changed(self):
        """Handler für Änderungen in der Flugzeugliste"""
        self.statistics_widget.refresh()
        # Aktuelle Auswahl beibehalten wenn möglich
        if self.current_aircraft:
            self.aircraft_list.refresh()

    def _on_checklist_changed(self):
        """Handler für Checklisten-Änderungen"""
        # Statistik nicht nötig, aber könnte für Validierung genutzt werden
        pass

    def _on_new_aircraft(self):
        """Öffnet Dialog für neues Flugzeug"""
        dialog = AircraftDialog(self.repository, parent=self)
        if dialog.exec() == AircraftDialog.DialogCode.Accepted:
            self.aircraft_list.refresh()
            self.statistics_widget.refresh()

    def _on_new_flight(self):
        """Öffnet Dialog für neuen Flug"""
        if not self.current_aircraft:
            return

        dialog = FlightDialog(self.repository, self.current_aircraft.id, parent=self)
        if dialog.exec() == FlightDialog.DialogCode.Accepted:
            self.statistics_widget.refresh()
            self.statusbar.showMessage("Flug erfolgreich gespeichert", 3000)

    def _on_manage_checklist(self):
        """Öffnet Dialog zur Checklisten-Verwaltung"""
        if not self.current_aircraft:
            return

        from .checklist_dialog import ChecklistDialog
        dialog = ChecklistDialog(self.repository, self.current_aircraft.id, parent=self)
        if dialog.exec() == ChecklistDialog.DialogCode.Accepted:
            self.checklist_widget.refresh()
            self.statusbar.showMessage("Checkliste aktualisiert", 3000)

    def _on_refresh(self):
        """Aktualisiert alle Ansichten"""
        self.aircraft_list.refresh()
        self.checklist_widget.refresh()
        self.statistics_widget.refresh()
        self.statusbar.showMessage("Aktualisiert", 2000)

    def _on_toggle_dark_mode(self, checked: bool):
        """Wechselt zwischen Hell- und Dunkelmodus"""
        from .styles import apply_style
        from PyQt6.QtWidgets import QApplication
        apply_style(QApplication.instance(), checked)
        self.statusbar.showMessage(f"{'Dunkler' if checked else 'Heller'} Modus aktiviert", 2000)

    def _on_export_database(self):
        """Exportiert die Datenbank"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Datenbank exportieren", "flightcheck_backup.db",
            "SQLite Datenbank (*.db *.sqlite);;Alle Dateien (*)"
        )
        if file_path:
            try:
                import shutil
                shutil.copy2(self.repository.db_path, file_path)
                QMessageBox.information(self, "Export", f"Datenbank erfolgreich exportiert nach:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Fehler", f"Export fehlgeschlagen:\n{str(e)}")

    def _on_import_database(self):
        """Importiert eine Datenbank"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Datenbank importieren", "",
            "SQLite Datenbank (*.db *.sqlite);;Alle Dateien (*)"
        )
        if file_path:
            reply = QMessageBox.warning(
                self,
                "Datenbank importieren",
                "Dies überschreibt die aktuelle Datenbank. Alle aktuellen Daten gehen verloren!\n\nFortfahren?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                try:
                    import shutil
                    shutil.copy2(file_path, self.repository.db_path)
                    # Repository neu initialisieren
                    self.repository._init_database()
                    self._on_refresh()
                    QMessageBox.information(self, "Import", "Datenbank erfolgreich importiert")
                except Exception as e:
                    QMessageBox.critical(self, "Fehler", f"Import fehlgeschlagen:\n{str(e)}")

    def _on_about(self):
        """Zeigt About-Dialog"""
        QMessageBox.about(
            self,
            "Über FlightCheck",
            "<h3>FlightCheck v1.0.0</h3>"
            "<p>RC-Pilot Checklisten und Flugprotokoll App</p>"
            "<p>Entwickelt mit Python und PyQt6</p>"
            "<p>Lokale SQLite-Datenbank - Keine Cloud, keine API-Keys</p>"
            "<br>"
            "<p><b>Funktionen:</b></p>"
            "<ul>"
            "<li>Flugzeugprofile verwalten</li>"
            "<li>Individuelle Checklisten pro Flugzeug</li>"
            "<li>Pflichtpunkte für sichere Flüge</li>"
            "<li>Flugprotokolle mit Zeit, Ort, Wetter, Akku</li>"
            "<li>Statistiken und Übersichten</li>"
            "</ul>"
        )