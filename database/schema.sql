-- PakTrip AI SQLite Database Schema
-- Stores trips, preferences, daily itineraries, locations, chat history, and saved destinations.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS trips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    num_days INTEGER NOT NULL,
    num_travelers INTEGER NOT NULL,
    budget_pkr REAL NOT NULL,
    estimated_total_pkr REAL NOT NULL DEFAULT 0.0,
    travel_style TEXT NOT NULL DEFAULT 'Nature',
    notes TEXT DEFAULT '',
    budget_breakdown_json TEXT DEFAULT '{}',
    route_info_json TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS trip_preferences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trip_id INTEGER NOT NULL,
    interests_json TEXT NOT NULL DEFAULT '[]',
    accommodation_pref TEXT NOT NULL DEFAULT 'Mid-Range Hotel',
    transport_pref TEXT NOT NULL DEFAULT 'Private Car / Coach',
    additional_requirements TEXT DEFAULT '',
    FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS itinerary_days (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trip_id INTEGER NOT NULL,
    day_number INTEGER NOT NULL,
    title TEXT NOT NULL,
    summary TEXT DEFAULT '',
    estimated_day_cost_pkr REAL NOT NULL DEFAULT 0.0,
    FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS itinerary_locations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day_id INTEGER NOT NULL,
    place_name TEXT NOT NULL,
    category TEXT DEFAULT 'Sightseeing',
    latitude REAL,
    longitude REAL,
    time_slot TEXT DEFAULT 'Morning',
    notes TEXT DEFAULT '',
    FOREIGN KEY (day_id) REFERENCES itinerary_days(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS conversation_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    trip_id INTEGER,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'tool')),
    content TEXT NOT NULL,
    tool_calls_json TEXT DEFAULT '[]',
    created_at TEXT NOT NULL,
    FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS saved_destinations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    destination_name TEXT NOT NULL UNIQUE,
    region TEXT NOT NULL,
    category TEXT DEFAULT '',
    latitude REAL,
    longitude REAL,
    notes TEXT DEFAULT '',
    saved_at TEXT NOT NULL
);
