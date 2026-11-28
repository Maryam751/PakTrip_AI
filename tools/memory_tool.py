"""
Tool 7: Trip Memory Tool.
Saves and retrieves trips and destination bookmarks using SQLite DatabaseManager.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from database.db import DatabaseManager


def save_trip_to_memory(trip_data: Dict[str, Any], db: Optional[DatabaseManager] = None) -> Dict[str, Any]:
    """Persist a generated or modified trip into SQLite."""
    manager = db or DatabaseManager()
    trip_id = manager.create_trip(trip_data)
    return {
        "saved": True,
        "trip_id": trip_id,
        "title": trip_data.get("title") or f"{trip_data.get('origin')} to {trip_data.get('destination')}",
        "message": f"Trip saved to SQLite database with ID #{trip_id}.",
    }


def list_trips_from_memory(db: Optional[DatabaseManager] = None) -> Dict[str, Any]:
    """List all saved trips from SQLite."""
    manager = db or DatabaseManager()
    trips = manager.list_trips()
    return {
        "count": len(trips),
        "trips": trips,
    }


def load_trip_from_memory(trip_id: int, db: Optional[DatabaseManager] = None) -> Dict[str, Any]:
    """Retrieve full details for a saved trip ID."""
    manager = db or DatabaseManager()
    trip = manager.get_trip(int(trip_id))
    if not trip:
        return {"found": False, "message": f"No saved trip found with ID #{trip_id}."}
    return {"found": True, "trip": trip}


def bookmark_destination(
    destination_name: str,
    region: str,
    category: str = "",
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    notes: str = "",
    db: Optional[DatabaseManager] = None,
) -> Dict[str, Any]:
    """Save a Pakistani destination bookmark in SQLite."""
    manager = db or DatabaseManager()
    row_id = manager.save_destination(
        destination_name=destination_name,
        region=region,
        category=category,
        latitude=latitude,
        longitude=longitude,
        notes=notes,
    )
    return {
        "saved": True,
        "id": row_id,
        "destination_name": destination_name,
        "message": f"Saved '{destination_name}' to your bookmarked Pakistan destinations.",
    }
