"""Hauptfenster für FlightCheck"""
from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter,
    QTabWidget, QMenuBar, QStatusBar, QMessageBox, QFileDialog,
    QLabel, QPushButton, QToolBar, QApplication
)
from PyQt6.QtGui import QAction, QIcon

from ..database.repository import DatabaseRepository
from ..database.models import Aircraft
from .widgets import AircraftListWidget, ChecklistWidget, StatisticsWidget
from .aircraft_dialog import AircraftDialog
from .flight_dialog import FlightDialog
from flightcheck.i18n import tr, set_language, get_language, register_observer, unregister_observer


class MainWindow(QMainWindow):
    """Hauptfenster der FlightCheck Applikation"""

    def __init__(self, repository: DatabaseRepository):
        super().__init__()
        self.repository = repository
        self.current_aircraft: Aircraft | None = None
        self._dark_mode = self._load_dark_mode()

        self.setWindowTitle(tr("app.title"))
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)

        self._apply_dark_mode_style(self._dark_mode)
        self._setup_ui()
        self._setup_menu()
        self._setup_toolbar()
        self._setup_statusbar()

        # Signale verbinden
        self.aircraft_list.aircraft_selected.connect(self._on_aircraft_selected)
        self.aircraft_list.aircraft_changed.connect(self._on_aircraft_list_changed)
        self.checklist_widget.checklist_changed.connect(self._on_checklist_changed)

        # Register for language changes
        register_observer(self._retranslate_ui)
        self._retranslate_ui()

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
        self.btn_new_flight = QPushButton(tr("btn.new_flight"))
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
        self.tabs.addTab(self.checklist_widget, tr("tab.preflight"))

        # Tab 2: Statistik
        self.statistics_widget = StatisticsWidget(self.repository)
        self.tabs.addTab(self.statistics_widget, tr("tab.flight_data"))

        splitter.addWidget(right_widget)

        # Splitter-Größen setzen (30% links, 70% rechts)
        splitter.setSizes([350, 1050])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

    def _setup_menu(self):
        """Erstellt die Menüleiste"""
        menubar = self.menuBar()

        # Datei-Menü
        self.file_menu = menubar.addMenu(tr("menu.file"))

        self.act_new_aircraft = QAction(tr("menu.new_aircraft"), self)
        self.act_new_aircraft.setShortcut("Ctrl+N")
        self.act_new_aircraft.triggered.connect(self._on_new_aircraft)
        self.file_menu.addAction(self.act_new_aircraft)

        self.act_new_flight = QAction(tr("menu.new_flight"), self)
        self.act_new_flight.setShortcut("Ctrl+F")
        self.act_new_flight.triggered.connect(self._on_new_flight)
        self.file_menu.addAction(self.act_new_flight)

        self.file_menu.addSeparator()

        self.act_export = QAction(tr("menu.export_db"), self)
        self.act_export.triggered.connect(self._on_export_database)
        self.file_menu.addAction(self.act_export)

        self.act_import = QAction(tr("menu.import_db"), self)
        self.act_import.triggered.connect(self._on_import_database)
        self.file_menu.addAction(self.act_import)

        self.file_menu.addSeparator()

        self.act_exit = QAction(tr("menu.exit"), self)
        self.act_exit.setShortcut("Ctrl+Q")
        self.act_exit.triggered.connect(self.close)
        self.file_menu.addAction(self.act_exit)

        # Bearbeiten-Menü
        self.edit_menu = menubar.addMenu(tr("menu.edit"))

        self.act_manage_checklist = QAction(tr("menu.manage_checklist"), self)
        self.act_manage_checklist.setShortcut("Ctrl+L")
        self.act_manage_checklist.triggered.connect(self._on_manage_checklist)
        self.edit_menu.addAction(self.act_manage_checklist)

        # Ansicht-Menü
        self.view_menu = menubar.addMenu(tr("menu.view"))

        self.act_refresh = QAction(tr("menu.refresh"), self)
        self.act_refresh.setShortcut("F5")
        self.act_refresh.triggered.connect(self._on_refresh)
        self.view_menu.addAction(self.act_refresh)

        self.view_menu.addSeparator()

        self.act_dark_mode = QAction(tr("menu.dark_mode"), self)
        self.act_dark_mode.setCheckable(True)
        self.act_dark_mode.triggered.connect(self._on_toggle_dark_mode)
        self.view_menu.addAction(self.act_dark_mode)

        # Language submenu
        self.lang_menu = self.view_menu.addMenu(tr("menu.language"))
        self.lang_de = QAction(tr("lang.de"), self)
        self.lang_de.setCheckable(True)
        self.lang_en = QAction(tr("lang.en"), self)
        self.lang_en.setCheckable(True)
        # Action group semantics: manual
        self.lang_de.triggered.connect(lambda: set_language("de"))
        self.lang_en.triggered.connect(lambda: set_language("en"))
        self.lang_menu.addAction(self.lang_de)
        self.lang_menu.addAction(self.lang_en)

        # Hilfe-Menü
        self.help_menu = menubar.addMenu(tr("menu.help"))

        self.act_about = QAction(tr("menu.about"), self)
        self.act_about.triggered.connect(self._on_about)
        self.help_menu.addAction(self.act_about)

        self.act_dark_mode.setChecked(self._dark_mode)

        # Ensure language menu reflects current language
        self._update_language_menu_checked()

    def _setup_toolbar(self):
        """Erstellt die Toolbar"""
        self.toolbar = QToolBar(tr("toolbar.main"))
        self.toolbar.setMovable(False)
        self.addToolBar(self.toolbar)

        # Neues Flugzeug
        self.toolbar_new_aircraft_action = QAction("➕ " + tr("menu.new_aircraft"), self)
        self.toolbar_new_aircraft_action.triggered.connect(self._on_new_aircraft)
        self.toolbar.addAction(self.toolbar_new_aircraft_action)

        # Neuer Flug
        self.toolbar_new_flight_action = QAction(tr("btn.new_flight"), self)
        self.toolbar_new_flight_action.triggered.connect(self._on_new_flight)
        self.toolbar_new_flight_action.setEnabled(False)
        self.toolbar.addAction(self.toolbar_new_flight_action)

        self.toolbar.addSeparator()

        # Checkliste verwalten
        self.toolbar_manage_checklist_action = QAction(tr("btn.manage_checklist"), self)
        self.toolbar_manage_checklist_action.triggered.connect(self._on_manage_checklist)
        self.toolbar_manage_checklist_action.setEnabled(False)
        self.toolbar.addAction(self.toolbar_manage_checklist_action)

        self.toolbar.addSeparator()

        # Aktualisieren
        self.toolbar_refresh_action = QAction("🔄 " + tr("menu.refresh"), self)
        self.toolbar_refresh_action.triggered.connect(self._on_refresh)
        self.toolbar.addAction(self.toolbar_refresh_action)

    def _setup_statusbar(self):
        """Erstellt die Statusleiste"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)

        self.lbl_status = QLabel(tr("status.ready"))
        self.statusbar.addWidget(self.lbl_status)

        self.lbl_aircraft_info = QLabel("")
        self.statusbar.addPermanentWidget(self.lbl_aircraft_info)

    def _on_aircraft_selected(self, aircraft: Aircraft):
        """Handler für Flugzeug-Selektion"""
        self.current_aircraft = aircraft
        self.checklist_widget.set_aircraft(aircraft.id)
        self.btn_new_flight.setEnabled(True)
        self.act_new_flight.setEnabled(True)
        self.toolbar_new_flight_action.setEnabled(True)
        self.act_manage_checklist.setEnabled(True)
        self.toolbar_manage_checklist_action.setEnabled(True)

        self.lbl_aircraft_info.setText(tr("status.current_aircraft", name=aircraft.name))
        self.statusbar.showMessage(tr("msg.aircraft_selected", name=aircraft.name), 3000)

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
            self.statusbar.showMessage(tr("msg.flight_saved"), 3000)

    def _on_manage_checklist(self):
        """Öffnet Dialog zur Checklisten-Verwaltung"""
        if not self.current_aircraft:
            return

        from .checklist_dialog import ChecklistDialog
        dialog = ChecklistDialog(self.repository, self.current_aircraft.id, parent=self)
        if dialog.exec() == ChecklistDialog.DialogCode.Accepted:
            self.checklist_widget.refresh()
            self.statusbar.showMessage(tr("msg.checklist_updated"), 3000)

    def _on_refresh(self):
        """Aktualisiert alle Ansichten"""
        self.aircraft_list.refresh()
        self.checklist_widget.refresh()
        self.statistics_widget.refresh()
        self.statusbar.showMessage(tr("status.refreshed"), 2000)

    def _on_toggle_dark_mode(self, checked: bool):
        """Wechselt zwischen Hell- und Dunkelmodus"""
        self._dark_mode = checked
        self._save_dark_mode(checked)
        self._apply_dark_mode_style(checked)
        self.act_dark_mode.setChecked(checked)
        self.statusbar.showMessage(tr("msg.dark_mode_enabled" if checked else "msg.light_mode_enabled"), 2000)

    def _apply_dark_mode_style(self, dark_mode: bool):
        """Wendet den konfigurierten Stil an."""
        from .styles import apply_style

        app = QApplication.instance()
        if app is not None:
            apply_style(app, dark_mode)

    def _load_dark_mode(self) -> bool:
        """Lädt den gespeicherten Dark-Mode-Status."""
        settings = QSettings("FlightCheck", "FlightCheck")
        value = settings.value("dark_mode", False)
        if isinstance(value, str):
            return value.lower() in {"1", "true", "yes", "on"}
        return bool(value)

    def _save_dark_mode(self, dark_mode: bool):
        """Speichert den Dark-Mode-Status."""
        settings = QSettings("FlightCheck", "FlightCheck")
        settings.setValue("dark_mode", dark_mode)

    def _on_export_database(self):
        """Exportiert die Datenbank"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, tr("menu.export_db"), "flightcheck_backup.db",
            tr("file.filter.sqlite")
        )
        if file_path:
            try:
                import shutil
                shutil.copy2(self.repository.db_path, file_path)
                QMessageBox.information(self, tr("menu.export_db"), tr("msg.export_success", path=file_path))
            except Exception as e:
                QMessageBox.critical(self, tr("menu.export_db"), tr("msg.export_failed", error=str(e)))

    def _on_import_database(self):
        """Importiert eine Datenbank"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, tr("menu.import_db"), "",
            tr("file.filter.sqlite")
        )
        if file_path:
            reply = QMessageBox.warning(
                self,
                tr("menu.import_db"),
                tr("msg.import_warning"),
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
                    QMessageBox.information(self, tr("menu.import_db"), tr("msg.import_success"))
                except Exception as e:
                    QMessageBox.critical(self, tr("menu.import_db"), tr("msg.import_failed", error=str(e)))

    def _on_about(self):
        """Zeigt About-Dialog"""
        QMessageBox.about(
            self,
            tr("menu.about"),
            tr("about.html")
        )

    def _update_language_menu_checked(self):
        """Setzt die Sprache-Menü-Markierung entsprechend der aktuellen Sprache"""
        try:
            lang = get_language()
            self.lang_de.setChecked(lang == "de")
            self.lang_en.setChecked(lang == "en")
        except Exception:
            pass

    def _retranslate_ui(self):
        """Aktualisiert UI-Texte bei Sprachwechsel"""
        try:
            self.setWindowTitle(tr("app.title"))
            self.btn_new_flight.setText(tr("btn.new_flight"))
            self.act_new_flight.setText(tr("menu.new_flight"))
            self.act_new_aircraft.setText(tr("menu.new_aircraft"))
            self.act_export.setText(tr("menu.export_db"))
            self.act_import.setText(tr("menu.import_db"))
            self.act_exit.setText(tr("menu.exit"))
            self.act_manage_checklist.setText(tr("menu.manage_checklist"))
            self.act_refresh.setText(tr("menu.refresh"))
            self.act_dark_mode.setText(tr("menu.dark_mode"))
            self.act_about.setText(tr("menu.about"))
            self.toolbar_new_aircraft_action.setText("➕ " + tr("menu.new_aircraft"))
            self.toolbar_new_flight_action.setText(tr("btn.new_flight"))
            self.toolbar_manage_checklist_action.setText(tr("btn.manage_checklist"))
            self.toolbar_refresh_action.setText("🔄 " + tr("menu.refresh"))
            self.file_menu.setTitle(tr("menu.file"))
            self.edit_menu.setTitle(tr("menu.edit"))
            self.view_menu.setTitle(tr("menu.view"))
            self.help_menu.setTitle(tr("menu.help"))
            self.lang_menu.setTitle(tr("menu.language"))
            self.lang_de.setText(tr("lang.de"))
            self.lang_en.setText(tr("lang.en"))
            self.toolbar.setWindowTitle(tr("toolbar.main"))
            self.lbl_status.setText(tr("status.ready"))
            self._update_language_menu_checked()
        except Exception:
            pass
