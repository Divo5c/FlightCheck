-- FlightCheck Database Schema

-- Flugzeugprofile
CREATE TABLE IF NOT EXISTS aircraft (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT,
    weight REAL,
    battery_type TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Checklistenpunkte
CREATE TABLE IF NOT EXISTS checklist_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    aircraft_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    is_mandatory BOOLEAN DEFAULT 0,
    sort_order INTEGER DEFAULT 0,
    category TEXT DEFAULT 'Pre-Flight',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (aircraft_id) REFERENCES aircraft(id) ON DELETE CASCADE
);

-- Flugprotokolle
CREATE TABLE IF NOT EXISTS flights (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    aircraft_id INTEGER NOT NULL,
    flight_date DATE NOT NULL,
    flight_time INTEGER DEFAULT 0,  -- in Sekunden
    location TEXT,
    weather TEXT,
    battery_used TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (aircraft_id) REFERENCES aircraft(id) ON DELETE CASCADE
);

-- Checklisten-Ergebnisse pro Flug
CREATE TABLE IF NOT EXISTS checklist_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_id INTEGER NOT NULL,
    checklist_item_id INTEGER NOT NULL,
    is_checked BOOLEAN DEFAULT 0,
    checked_at TIMESTAMP,
    FOREIGN KEY (flight_id) REFERENCES flights(id) ON DELETE CASCADE,
    FOREIGN KEY (checklist_item_id) REFERENCES checklist_items(id) ON DELETE CASCADE,
    UNIQUE(flight_id, checklist_item_id)
);

-- Indizes für Performance
CREATE INDEX IF NOT EXISTS idx_checklist_items_aircraft ON checklist_items(aircraft_id);
CREATE INDEX IF NOT EXISTS idx_flights_aircraft ON flights(aircraft_id);
CREATE INDEX IF NOT EXISTS idx_flights_date ON flights(flight_date);
CREATE INDEX IF NOT EXISTS idx_checklist_results_flight ON checklist_results(flight_id);

-- Trigger für updated_at
CREATE TRIGGER IF NOT EXISTS update_aircraft_timestamp
AFTER UPDATE ON aircraft
BEGIN
    UPDATE aircraft SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;