"""Pytest suite for Trip Planner input validation and Pakistan-only enforcement."""

from datetime import date, timedelta

from services.places_service import PlacesService
from services.routing_service import RoutingService
from ui.pages import validate_trip_inputs


def test_valid_pakistan_trip_inputs():
    places = PlacesService()
    routing = RoutingService()
    sd = date.today() + timedelta(days=5)
    ed = sd + timedelta(days=3)

    ok, errors = validate_trip_inputs(
        origin="Lahore",
        destination="Swat",
        start_date=sd,
        end_date=ed,
        num_travelers=3,
        budget_pkr=60000,
        interests=["Nature", "Adventure"],
        places_service=places,
        routing_service=routing,
    )
    assert ok is True
    assert errors == []


def test_reject_international_destination_and_bad_dates():
    places = PlacesService()
    routing = RoutingService()
    sd = date.today() + timedelta(days=10)
    ed = sd - timedelta(days=2)  # end before start

    ok, errors = validate_trip_inputs(
        origin="London",
        destination="Dubai",
        start_date=sd,
        end_date=ed,
        num_travelers=0,
        budget_pkr=500,
        interests=[],
        places_service=places,
        routing_service=routing,
    )
    assert ok is False
    assert len(errors) >= 5
