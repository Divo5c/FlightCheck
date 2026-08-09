"""Flugzeit-Statistiken für FlightCheck"""
from typing import List, Dict
from ..database.models import Flight, Aircraft
from ..database.repository import DatabaseRepository


class FlightStatistics:
    """Berechnet Statistiken über Flüge"""

    def __init__(self, repository: DatabaseRepository):
        self.repository = repository

    def get_total_flights(self) -> int:
        """Gesamtanzahl aller Flüge"""
        return self.repository.get_total_flights()

    def get_total_flight_time(self) -> int:
        """Gesamte Flugzeit in Sekunden"""
        return self.repository.get_total_flight_time()

    def get_total_flight_time_formatted(self) -> str:
        """Gesamte Flugzeit formatiert als HH:MM:SS"""
        total_seconds = self.get_total_flight_time()
        return self._format_seconds(total_seconds)

    def get_flights_by_aircraft(self, aircraft_id: int) -> List[Flight]:
        """Alle Flüge für ein Flugzeug"""
        return self.repository.get_flights_by_aircraft(aircraft_id)

    def get_flight_count_by_aircraft(self, aircraft_id: int) -> int:
        """Anzahl Flüge für ein Flugzeug"""
        return self.repository.get_flight_count_by_aircraft(aircraft_id)

    def get_flight_time_by_aircraft(self, aircraft_id: int) -> int:
        """Gesamte Flugzeit für ein Flugzeug in Sekunden"""
        return self.repository.get_flight_time_by_aircraft(aircraft_id)

    def get_flight_time_by_aircraft_formatted(self, aircraft_id: int) -> str:
        """Gesamte Flugzeit für ein Flugzeug formatiert"""
        total_seconds = self.get_flight_time_by_aircraft(aircraft_id)
        return self._format_seconds(total_seconds)

    def get_aircraft_statistics(self, aircraft: Aircraft) -> Dict:
        """Statistiken für ein einzelnes Flugzeug"""
        return {
            "aircraft_id": aircraft.id,
            "aircraft_name": aircraft.name,
            "flight_count": self.get_flight_count_by_aircraft(aircraft.id),
            "total_flight_time": self.get_flight_time_by_aircraft(aircraft.id),
            "total_flight_time_formatted": self.get_flight_time_by_aircraft_formatted(aircraft.id),
        }

    def get_all_aircraft_statistics(self, aircraft_list: List[Aircraft]) -> List[Dict]:
        """Statistiken für alle Flugzeuge"""
        return [self.get_aircraft_statistics(ac) for ac in aircraft_list]

    def get_recent_flights(self, limit: int = 10) -> List[Flight]:
        """Neueste Flüge"""
        return self.repository.get_recent_flights(limit)

    def get_average_flight_time(self) -> int:
        """Durchschnittliche Flugzeit in Sekunden"""
        total_flights = self.get_total_flights()
        if total_flights == 0:
            return 0
        return self.get_total_flight_time() // total_flights

    def get_average_flight_time_formatted(self) -> str:
        """Durchschnittliche Flugzeit formatiert"""
        return self._format_seconds(self.get_average_flight_time())

    def get_flight_time_by_month(self, year: int) -> Dict[int, int]:
        """Flugzeit pro Monat für ein Jahr (Monat -> Sekunden)"""
        flights = self.repository.get_all_flights()
        monthly_time = {month: 0 for month in range(1, 13)}

        for flight in flights:
            if flight.flight_date and flight.flight_date.year == year:
                month = flight.flight_date.month
                monthly_time[month] += flight.flight_time

        return monthly_time

    def get_flight_count_by_month(self, year: int) -> Dict[int, int]:
        """Fluganzahl pro Monat für ein Jahr"""
        flights = self.repository.get_all_flights()
        monthly_count = {month: 0 for month in range(1, 13)}

        for flight in flights:
            if flight.flight_date and flight.flight_date.year == year:
                month = flight.flight_date.month
                monthly_count[month] += 1

        return monthly_count

    @staticmethod
    def _format_seconds(seconds: int) -> str:
        """Formatiert Sekunden als HH:MM:SS"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"