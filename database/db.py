"""
Modular SQLite Database Manager for PakTrip AI.
Handles schema initialization and CRUD operations for trips, preferences,
itinerary days/locations, conversation history, and saved destinations.
"""

from __future__ import annotations

import json
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import settings


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class DatabaseManager:
    """Encapsulates all SQLite persistence operations for PakTrip AI."""

    def __init__(self, db_path: Optional[Path] = None, schema_path: Optional[Path] = None):
        self.db_path = Path(db_path) if db_path else settings.DATABASE_PATH
        self.schema_path = Path(schema_path) if schema_path else settings.SCHEMA_PATH
        self.using_temp_fallback = False

        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self.initialize()
        except (OSError, PermissionError, sqlite3.OperationalError):
            # Fallback to system temp directory if project directory is read-only in cloud hosting
            fallback_dir = Path(tempfile.gettempdir()) / "paktrip_ai"
            fallback_dir.mkdir(parents=True, exist_ok=True)
            self.db_path = fallback_dir / self.db_path.name
            self.using_temp_fallback = True
            self.initialize()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def initialize(self) -> None:
        """Create database tables from schema.sql if they do not exist."""
        schema_sql = self.schema_path.read_text(encoding="utf-8")
        with self._connect() as conn:
            conn.executescript(schema_sql)

    # ------------------------------------------------------------------
    # TRIPS CRUD
    # ------------------------------------------------------------------
    def create_trip(self, trip_data: Dict[str, Any]) -> int:
        """
        Save a complete trip including preferences, itinerary days, and locations.
        Returns the newly created trip_id.
        """
        now = _utc_now()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO trips (
                    title, origin, destination, start_date, end_date, num_days,
                    num_travelers, budget_pkr, estimated_total_pkr, travel_style,
                    notes, budget_breakdown_json, route_info_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    trip_data.get("title") or f"{trip_data['origin']} to {trip_data['destination']}",
                    trip_data["origin"],
                    trip_data["destination"],
                    str(trip_data["start_date"]),
                    str(trip_data["end_date"]),
                    int(trip_data["num_days"]),
                    int(trip_data["num_travelers"]),
                    float(trip_data["budget_pkr"]),
                    float(trip_data.get("estimated_total_pkr", 0.0)),
                    trip_data.get("travel_style", "Nature"),
                    trip_data.get("notes", ""),
                    json.dumps(trip_data.get("budget_breakdown", {})),
                    json.dumps(trip_data.get("route_info", {})),
                    now,
                    now,
                ),
            )
            trip_id = int(cursor.lastrowid)

            # Insert preferences
            conn.execute(
                """
                INSERT INTO trip_preferences (
                    trip_id, interests_json, accommodation_pref, transport_pref, additional_requirements
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    trip_id,
                    json.dumps(trip_data.get("interests", [])),
                    trip_data.get("accommodation_pref", "Mid-Range Hotel"),
                    trip_data.get("transport_pref", "Private Car / Coach"),
                    trip_data.get("additional_requirements", ""),
                ),
            )

            # Insert itinerary days and locations
            self._insert_itinerary_days(conn, trip_id, trip_data.get("itinerary_days", []))
            return trip_id

    def _insert_itinerary_days(
        self, conn: sqlite3.Connection, trip_id: int, days: List[Dict[str, Any]]
    ) -> None:
        for idx, day in enumerate(days, start=1):
            day_cursor = conn.execute(
                """
                INSERT INTO itinerary_days (trip_id, day_number, title, summary, estimated_day_cost_pkr)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    trip_id,
                    int(day.get("day_number", idx)),
                    day.get("title", f"Day {idx}"),
                    day.get("summary", ""),
                    float(day.get("estimated_day_cost_pkr", 0.0)),
                ),
            )
            day_id = int(day_cursor.lastrowid)
            for loc in day.get("locations", []):
                conn.execute(
                    """
                    INSERT INTO itinerary_locations (day_id, place_name, category, latitude, longitude, time_slot, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        day_id,
                        loc.get("place_name") or loc.get("name", "Attraction"),
                        loc.get("category", "Sightseeing"),
                        loc.get("latitude", loc.get("lat")),
                        loc.get("longitude", loc.get("lon")),
                        loc.get("time_slot", "Morning"),
                        loc.get("notes", ""),
                    ),
                )

    def get_trip(self, trip_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a single trip with its preferences, days, and locations."""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
            if not row:
                return None
            trip = dict(row)
            trip["budget_breakdown"] = json.loads(trip.pop("budget_breakdown_json") or "{}")
            trip["route_info"] = json.loads(trip.pop("route_info_json") or "{}")

            pref = conn.execute(
                "SELECT * FROM trip_preferences WHERE trip_id = ?", (trip_id,)
            ).fetchone()
            if pref:
                trip["interests"] = json.loads(pref["interests_json"] or "[]")
                trip["accommodation_pref"] = pref["accommodation_pref"]
                trip["transport_pref"] = pref["transport_pref"]
                trip["additional_requirements"] = pref["additional_requirements"]
            else:
                trip["interests"] = []
                trip["accommodation_pref"] = "Mid-Range Hotel"
                trip["transport_pref"] = "Private Car / Coach"
                trip["additional_requirements"] = ""

            day_rows = conn.execute(
                "SELECT * FROM itinerary_days WHERE trip_id = ? ORDER BY day_number ASC",
                (trip_id,),
            ).fetchall()
            days: List[Dict[str, Any]] = []
            for d in day_rows:
                day_dict = dict(d)
                loc_rows = conn.execute(
                    "SELECT * FROM itinerary_locations WHERE day_id = ? ORDER BY id ASC",
                    (d["id"],),
                ).fetchall()
                day_dict["locations"] = [dict(l) for l in loc_rows]
                days.append(day_dict)
            trip["itinerary_days"] = days
            return trip

    def list_trips(self) -> List[Dict[str, Any]]:
        """Return summary records for all saved trips ordered by most recently updated."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, title, origin, destination, start_date, end_date, num_days,
                       num_travelers, budget_pkr, estimated_total_pkr, travel_style,
                       created_at, updated_at
                FROM trips
                ORDER BY updated_at DESC, id DESC
                """
            ).fetchall()
            return [dict(r) for r in rows]

    def update_trip(self, trip_id: int, updates: Dict[str, Any]) -> bool:
        """Update trip fields and optionally replace itinerary days/preferences."""
        existing = self.get_trip(trip_id)
        if not existing:
            return False

        now = _utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE trips
                SET title = ?, origin = ?, destination = ?, start_date = ?, end_date = ?,
                    num_days = ?, num_travelers = ?, budget_pkr = ?, estimated_total_pkr = ?,
                    travel_style = ?, notes = ?, budget_breakdown_json = ?, route_info_json = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    updates.get("title", existing["title"]),
                    updates.get("origin", existing["origin"]),
                    updates.get("destination", existing["destination"]),
                    str(updates.get("start_date", existing["start_date"])),
                    str(updates.get("end_date", existing["end_date"])),
                    int(updates.get("num_days", existing["num_days"])),
                    int(updates.get("num_travelers", existing["num_travelers"])),
                    float(updates.get("budget_pkr", existing["budget_pkr"])),
                    float(updates.get("estimated_total_pkr", existing["estimated_total_pkr"])),
                    updates.get("travel_style", existing["travel_style"]),
                    updates.get("notes", existing.get("notes", "")),
                    json.dumps(updates.get("budget_breakdown", existing.get("budget_breakdown", {}))),
                    json.dumps(updates.get("route_info", existing.get("route_info", {}))),
                    now,
                    trip_id,
                ),
            )

            if any(
                k in updates
                for k in ("interests", "accommodation_pref", "transport_pref", "additional_requirements")
            ):
                conn.execute(
                    """
                    UPDATE trip_preferences
                    SET interests_json = ?, accommodation_pref = ?, transport_pref = ?, additional_requirements = ?
                    WHERE trip_id = ?
                    """,
                    (
                        json.dumps(updates.get("interests", existing.get("interests", []))),
                        updates.get("accommodation_pref", existing.get("accommodation_pref", "Mid-Range Hotel")),
                        updates.get("transport_pref", existing.get("transport_pref", "Private Car / Coach")),
                        updates.get("additional_requirements", existing.get("additional_requirements", "")),
                        trip_id,
                    ),
                )

            if "itinerary_days" in updates:
                conn.execute("DELETE FROM itinerary_days WHERE trip_id = ?", (trip_id,))
                self._insert_itinerary_days(conn, trip_id, updates["itinerary_days"])

        return True

    def delete_trip(self, trip_id: int) -> bool:
        """Delete a trip and its cascading preferences and itinerary rows."""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM trips WHERE id = ?", (trip_id,))
            return cursor.rowcount > 0

    # ------------------------------------------------------------------
    # SAVED DESTINATIONS CRUD
    # ------------------------------------------------------------------
    def save_destination(
        self,
        destination_name: str,
        region: str,
        category: str = "",
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        notes: str = "",
    ) -> int:
        """Bookmark a Pakistani destination."""
        now = _utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO saved_destinations (destination_name, region, category, latitude, longitude, notes, saved_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(destination_name) DO UPDATE SET
                    region = excluded.region,
                    category = excluded.category,
                    latitude = excluded.latitude,
                    longitude = excluded.longitude,
                    notes = excluded.notes,
                    saved_at = excluded.saved_at
                """,
                (destination_name, region, category, latitude, longitude, notes, now),
            )
            row = conn.execute(
                "SELECT id FROM saved_destinations WHERE destination_name = ?",
                (destination_name,),
            ).fetchone()
            return int(row["id"])

    def list_saved_destinations(self) -> List[Dict[str, Any]]:
        """List all bookmarked destinations."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM saved_destinations ORDER BY saved_at DESC, id DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    def remove_saved_destination(self, destination_name: str) -> bool:
        """Delete a bookmarked destination by name."""
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM saved_destinations WHERE destination_name = ?",
                (destination_name,),
            )
            return cursor.rowcount > 0

    # ------------------------------------------------------------------
    # CONVERSATION HISTORY CRUD
    # ------------------------------------------------------------------
    def add_chat_message(
        self,
        session_id: str,
        role: str,
        content: str,
        trip_id: Optional[int] = None,
        tool_calls: Optional[List[Dict[str, Any]]] = None,
    ) -> int:
        """Persist a chat turn in SQLite."""
        now = _utc_now()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO conversation_history (session_id, trip_id, role, content, tool_calls_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    trip_id,
                    role,
                    content,
                    json.dumps(tool_calls or []),
                    now,
                ),
            )
            return int(cursor.lastrowid)

    def get_chat_history(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch recent conversation messages for a session."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM conversation_history
                WHERE session_id = ?
                ORDER BY id ASC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["tool_calls"] = json.loads(d.pop("tool_calls_json") or "[]")
                result.append(d)
            return result

    def clear_chat_history(self, session_id: str) -> int:
        """Clear messages for a session."""
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM conversation_history WHERE session_id = ?", (session_id,)
            )
            return cursor.rowcount
