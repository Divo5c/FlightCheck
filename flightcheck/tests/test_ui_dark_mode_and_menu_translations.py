"""Tests für Dark-Mode-Persistenz und Menüübersetzungen."""
import os

import pytest
from PyQt6.QtCore import QSettings, QCoreApplication
from PyQt6.QtWidgets import QApplication

from flightcheck.database.repository import DatabaseRepository
from flightcheck.i18n import set_language, tr
from flightcheck.ui.main_window import MainWindow

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(scope="session")
def qt_app():
    """Erstellt eine Qt-Anwendung für UI-Tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    QApplication.setOrganizationName("FlightCheck")
    QApplication.setApplicationName("FlightCheck")
    return app


@pytest.fixture(autouse=True)
def isolated_settings(tmp_path, qt_app):
    """Isoliert QSettings für jede Testausführung."""
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, str(tmp_path))
    set_language("de")
    yield
    settings = QSettings("FlightCheck", "FlightCheck")
    settings.clear()


def test_dark_mode_persistence(tmp_path, qt_app):
    """Dark-Mode-Status wird gespeichert und beim nächsten Fenster geladen."""
    db_path = tmp_path / "flightcheck.db"
    repository = DatabaseRepository(str(db_path))

    window = MainWindow(repository)
    window._on_toggle_dark_mode(True)

    settings = QSettings("FlightCheck", "FlightCheck")
    assert str(settings.value("dark_mode", "false")).lower() == "true"
    assert window.act_dark_mode.isChecked() is True

    second_window = MainWindow(DatabaseRepository(str(tmp_path / "flightcheck2.db")))
    assert second_window._dark_mode is True
    assert second_window.act_dark_mode.isChecked() is True


def test_menu_text_updates_on_language_switch(tmp_path, qt_app):
    """Menütexte wechseln sofort bei Sprachwechsel."""
    repository = DatabaseRepository(str(tmp_path / "menu_test.db"))
    window = MainWindow(repository)

    assert window.file_menu.title() == tr("menu.file")
    assert window.view_menu.title() == tr("menu.view")
    assert window.act_new_aircraft.text() == tr("menu.new_aircraft")
    assert window.act_dark_mode.text() == tr("menu.dark_mode")

    set_language("en")

    assert window.file_menu.title() == tr("menu.file")
    assert window.view_menu.title() == tr("menu.view")
    assert window.act_new_aircraft.text() == tr("menu.new_aircraft")
    assert window.act_dark_mode.text() == tr("menu.dark_mode")
    assert window.file_menu.title() == "&File"
    assert window.view_menu.title() == "&View"
    assert window.lang_menu.title() == "Language"
