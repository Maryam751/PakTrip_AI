"""Pytest suite for SQLite DatabaseManager CRUD operations."""

from database.db import DatabaseManager


def test_sqlite_trip_crud(tmp_path):
    db = DatabaseManager(db_path=tmp_path / "test_paktrip.db")

    trip_payload = {
        "title": "4-Day Swat Adventure",
        "origin": "Lahore",
        "destination": "Swat",
        "start_date": "2026-06-01",
        "end_date": "2026-06-04",
        "num_days": 4,
        "num_travelers": 3,
        "budget_pkr": 60000.0,
        "estimated_total_pkr": 54000.0,
        "travel_style": "Adventure",
        "interests": ["Nature", "Adventure"],
        "accommodation_pref": "Mid-Range Hotel",
        "transport_pref": "Private Car / Coach",
        "itinerary_days": [
            {
                "day_number": 1,
                "title": "Day 1: Lahore to Swat",
                "summary": "Drive to Mingora and check in.",
                "estimated_day_cost_pkr": 13500.0,
                "locations": [
                    {
                        "place_name": "Fizagat Park",
                        "category": "Nature",
                        "latitude": 34.7875,
                        "longitude": 72.3714,
                        "time_slot": "Evening",
                        "notes": "Riverside walk",
                    }
                ],
            }
        ],
    }

    # Create
    trip_id = db.create_trip(trip_payload)
    assert trip_id > 0

    # Read
    loaded = db.get_trip(trip_id)
    assert loaded is not None
    assert loaded["destination"] == "Swat"
    assert loaded["interests"] == ["Nature", "Adventure"]
    assert len(loaded["itinerary_days"]) == 1
    assert loaded["itinerary_days"][0]["locations"][0]["place_name"] == "Fizagat Park"

    # List
    trips = db.list_trips()
    assert len(trips) == 1

    # Update
    updated = db.update_trip(trip_id, {"title": "Updated Swat Trip", "budget_pkr": 75000.0})
    assert updated is True
    loaded_after = db.get_trip(trip_id)
    assert loaded_after["title"] == "Updated Swat Trip"
    assert loaded_after["budget_pkr"] == 75000.0

    # Delete
    deleted = db.delete_trip(trip_id)
    assert deleted is True
    assert db.get_trip(trip_id) is None


def test_saved_destinations_and_chat_history(tmp_path):
    db = DatabaseManager(db_path=tmp_path / "test_bookmarks.db")

    bm_id = db.save_destination("Hunza", "Gilgit-Baltistan", "Mountain Valley", 36.3167, 74.65, "Apr - Oct")
    assert bm_id > 0
    assert len(db.list_saved_destinations()) == 1
    assert db.remove_saved_destination("Hunza") is True
    assert len(db.list_saved_destinations()) == 0

    db.add_chat_message("sess1", "user", "Plan a trip to Skardu")
    db.add_chat_message("sess1", "assistant", "Planning Skardu...", tool_calls=[{"tool": "search_tourist_places"}])
    hist = db.get_chat_history("sess1")
    assert len(hist) == 2
    assert hist[1]["tool_calls"][0]["tool"] == "search_tourist_places"
    db.clear_chat_history("sess1")
    assert db.get_chat_history("sess1") == []
