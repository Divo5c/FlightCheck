"""Tests für die Flugzeit-Statistiken"""
import pytest
import tempfile
import os
from datetime import datetime, date, timedelta

from flightcheck.database.repository import DatabaseRepository
from flightcheck.database.models import Aircraft, Flight
from flightcheck.logic.flight_statistics import FlightStatistics


@pytest.fixture
def temp_db():
    """Erstellt eine temporäre Datenbank für Tests"""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
        db_path = f.name

    repo = DatabaseRepository(db_path)
    yield repo

    os.unlink(db_path)


@pytest.fixture
def sample_aircraft(temp_db):
    """Erstellt ein Beispiel-Flugzeug"""
    aircraft = Aircraft(name="Test Quad", type="Multicopter")
    return temp_db.create_aircraft(aircraft)


@pytest.fixture
def sample_flights(temp_db, sample_aircraft):
    """Erstellt Beispiel-Flüge"""
    now = datetime.now()
    flights = [
        Flight(aircraft_id=sample_aircraft.id, flight_date=now - timedelta(days=10), flight_time=600, location="Platz 1"),
        Flight(aircraft_id=sample_aircraft.id, flight_date=now - timedelta(days=5), flight_time=1200, location="Platz 2"),
        Flight(aircraft_id=sample_aircraft.id, flight_date=now - timedelta(days=1), flight_time=1800, location="Platz 3"),
    ]
    created = []
    for flight in flights:
        created.append(temp_db.create_flight(flight))
    return created


@pytest.fixture
def multiple_aircraft_with_flights(temp_db):
    """Erstellt mehrere Flugzeuge mit Flügen"""
    ac1 = Aircraft(name="Quad 1", type="Multicopter")
    ac1 = temp_db.create_aircraft(ac1)

    ac2 = Aircraft(name="Plane 1", type="Flächenmodell")
    ac2 = temp_db.create_aircraft(ac2)

    now = datetime.now()
    # Flüge für ac1
    for i in range(3):
        flight = Flight(aircraft_id=ac1.id, flight_date=now - timedelta(days=i), flight_time=600 * (i + 1))
        temp_db.create_flight(flight)

    # Flüge für ac2
    for i in range(2):
        flight = Flight(aircraft_id=ac2.id, flight_date=now - timedelta(days=i), flight_time=1200 * (i + 1))
        temp_db.create_flight(flight)

    return ac1, ac2


class TestFlightStatistics:
    """Tests für FlightStatistics"""

    def test_empty_database(self, temp_db):
        """Leere Datenbank -> 0 Flüge, 0 Zeit"""
        stats = FlightStatistics(temp_db)

        assert stats.get_total_flights() == 0
        assert stats.get_total_flight_time() == 0
        assert stats.get_total_flight_time_formatted() == "00:00:00"
        assert stats.get_average_flight_time() == 0
        assert stats.get_average_flight_time_formatted() == "00:00:00"

    def test_single_flight(self, temp_db, sample_aircraft):
        """Ein Flug -> korrekte Werte"""
        flight = Flight(aircraft_id=sample_aircraft.id, flight_date=datetime.now(), flight_time=3661)  # 1h 1m 1s
        temp_db.create_flight(flight)

        stats = FlightStatistics(temp_db)

        assert stats.get_total_flights() == 1
        assert stats.get_total_flight_time() == 3661
        assert stats.get_total_flight_time_formatted() == "01:01:01"
        assert stats.get_average_flight_time() == 3661
        assert stats.get_average_flight_time_formatted() == "01:01:01"

    def test_multiple_flights_sum(self, temp_db, sample_aircraft, sample_flights):
        """Mehrere Flüge -> Summe korrekt"""
        stats = FlightStatistics(temp_db)

        assert stats.get_total_flights() == 3
        assert stats.get_total_flight_time() == 3600  # 600 + 1200 + 1800
        assert stats.get_total_flight_time_formatted() == "01:00:00"
        assert stats.get_average_flight_time() == 1200  # 3600 / 3
        assert stats.get_average_flight_time_formatted() == "00:20:00"

    def test_flights_by_aircraft(self, temp_db, multiple_aircraft_with_flights):
        """Flüge nach Flugzeug gefiltert"""
        ac1, ac2 = multiple_aircraft_with_flights
        stats = FlightStatistics(temp_db)

        # ac1: 3 Flüge, 600+1200+1800 = 3600s
        assert stats.get_flight_count_by_aircraft(ac1.id) == 3
        assert stats.get_flight_time_by_aircraft(ac1.id) == 3600
        assert stats.get_flight_time_by_aircraft_formatted(ac1.id) == "01:00:00"

        # ac2: 2 Flüge, 1200+2400 = 3600s
        assert stats.get_flight_count_by_aircraft(ac2.id) == 2
        assert stats.get_flight_time_by_aircraft(ac2.id) == 3600
        assert stats.get_flight_time_by_aircraft_formatted(ac2.id) == "01:00:00"

        # Gesamt
        assert stats.get_total_flights() == 5
        assert stats.get_total_flight_time() == 7200

    def test_get_aircraft_statistics(self, temp_db, multiple_aircraft_with_flights):
        """get_aircraft_statistics liefert korrektes Dict"""
        ac1, ac2 = multiple_aircraft_with_flights
        stats = FlightStatistics(temp_db)

        ac1_stats = stats.get_aircraft_statistics(ac1)
        assert ac1_stats["aircraft_id"] == ac1.id
        assert ac1_stats["aircraft_name"] == "Quad 1"
        assert ac1_stats["flight_count"] == 3
        assert ac1_stats["total_flight_time"] == 3600
        assert ac1_stats["total_flight_time_formatted"] == "01:00:00"

    def test_get_all_aircraft_statistics(self, temp_db, multiple_aircraft_with_flights):
        """get_all_aircraft_statistics liefert Liste für alle"""
        ac1, ac2 = multiple_aircraft_with_flights
        stats = FlightStatistics(temp_db)

        all_stats = stats.get_all_aircraft_statistics([ac1, ac2])
        assert len(all_stats) == 2

        # Sortierung nach Namen (wie in Repository)
        names = [s["aircraft_name"] for s in all_stats]
        assert "Plane 1" in names
        assert "Quad 1" in names

    def test_get_recent_flights(self, temp_db, sample_flights):
        """get_recent_flights liefert neueste Flüge"""
        stats = FlightStatistics(temp_db)

        recent = stats.get_recent_flights(2)
        assert len(recent) == 2
        # Neueste zuerst
        assert recent[0].flight_date >= recent[1].flight_date

    def test_total_and_average_for_specific_aircraft(self, temp_db, multiple_aircraft_with_flights):
        """Statistiken dürfen für ein spezifisches Flugzeug gefiltert werden"""
        ac1, ac2 = multiple_aircraft_with_flights
        stats = FlightStatistics(temp_db)

        assert stats.get_total_flights(ac1.id) == 3
        assert stats.get_total_flight_time(ac1.id) == 3600
        assert stats.get_average_flight_time(ac1.id) == 1200
        assert stats.get_average_flight_time_formatted(ac1.id) == "00:20:00"

        assert stats.get_total_flights(ac2.id) == 2
        assert stats.get_total_flight_time(ac2.id) == 3600
        assert stats.get_average_flight_time(ac2.id) == 1800
        assert stats.get_average_flight_time_formatted(ac2.id) == "00:30:00"

    def test_get_recent_flights_filtered_by_aircraft(self, temp_db, multiple_aircraft_with_flights):
        """get_recent_flights filtert nach dem ausgewählten Flugzeug"""
        ac1, ac2 = multiple_aircraft_with_flights
        stats = FlightStatistics(temp_db)

        recent_ac1 = stats.get_recent_flights(10, ac1.id)
        assert len(recent_ac1) == 3
        assert all(f.aircraft_id == ac1.id for f in recent_ac1)

        recent_ac2 = stats.get_recent_flights(10, ac2.id)
        assert len(recent_ac2) == 2
        assert all(f.aircraft_id == ac2.id for f in recent_ac2)

    def test_format_seconds(self):
        """_format_seconds formatiert korrekt"""
        stats = FlightStatistics(None)  # Repository nicht nötig für statische Methode

        assert stats._format_seconds(0) == "00:00:00"
        assert stats._format_seconds(45) == "00:00:45"
        assert stats._format_seconds(60) == "00:01:00"
        assert stats._format_seconds(3600) == "01:00:00"
        assert stats._format_seconds(3661) == "01:01:01"
        assert stats._format_seconds(7200) == "02:00:00"
        assert stats._format_seconds(90061) == "25:01:01"  # > 24h

    def test_flight_time_by_month(self, temp_db, sample_aircraft):
        """Flugzeit pro Monat"""
        stats = FlightStatistics(temp_db)
        now = datetime.now()
        year = now.year

        # Flüge in verschiedenen Monaten
        for month in [1, 1, 2, 3]:
            flight_date = datetime(year, month, 15)
            flight = Flight(aircraft_id=sample_aircraft.id, flight_date=flight_date, flight_time=3600)
            temp_db.create_flight(flight)

        monthly = stats.get_flight_time_by_month(year)
        assert monthly[1] == 7200  # 2 Flüge im Januar
        assert monthly[2] == 3600  # 1 Flug im Februar
        assert monthly[3] == 3600  # 1 Flug im März
        assert monthly[4] == 0     # Keine Flüge im April

    def test_flight_count_by_month(self, temp_db, sample_aircraft):
        """Fluganzahl pro Monat"""
        stats = FlightStatistics(temp_db)
        now = datetime.now()
        year = now.year

        for month in [1, 1, 2]:
            flight_date = datetime(year, month, 15)
            flight = Flight(aircraft_id=sample_aircraft.id, flight_date=flight_date, flight_time=3600)
            temp_db.create_flight(flight)

        monthly = stats.get_flight_count_by_month(year)
        assert monthly[1] == 2
        assert monthly[2] == 1
        assert monthly[3] == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])