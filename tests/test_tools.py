"""Pytest suite for Agent Tools and API fallback behavior."""

import requests

from services.places_service import PlacesService
from services.weather_service import WeatherService
from tools.itinerary_tool import build_day_by_day_itinerary
from tools.places_tool import search_tourist_places
from tools.route_tool import find_pakistan_route


def test_places_tool_and_non_pakistan_rejection():
    res_ok = search_tourist_places("Hunza", interests=["Historical places", "Lakes"])
    assert res_ok["found"] is True
    assert len(res_ok["attractions"]) >= 3

    res_bad = search_tourist_places("Istanbul")
    assert res_bad["found"] is False
    assert "only supports trips within pakistan" in res_bad["message"].lower()


def test_weather_fallback_never_fakes_live_data(monkeypatch):
    def _mock_fail(*args, **kwargs):
        raise requests.ConnectionError("Simulated offline environment")

    monkeypatch.setattr(requests, "get", _mock_fail)
    ws = WeatherService()
    res = ws.get_weather("Skardu", start_date="2026-06-01", end_date="2026-06-04")
    assert res["status"] == "unavailable"
    assert res["is_live"] is False
    assert res["daily_forecasts"] == []
    assert res["seasonal_note"] is not None


def test_places_api_fallback_on_error(monkeypatch):
    def _mock_post_fail(*args, **kwargs):
        raise requests.Timeout("Simulated timeout")

    monkeypatch.setattr(requests, "post", _mock_post_fail)
    ps = PlacesService()
    res = ps.search_attractions("Swat", provider="osm")
    assert res["found"] is True
    assert res["source"] == "Curated Local Dataset (Pakistan)"
    assert len(res["attractions"]) > 0


def test_itinerary_and_route_tools():
    route = find_pakistan_route("Lahore", "Swat", algorithm="astar", compare_both=True)
    assert route["found"] is True
    assert "comparison" in route

    itin = build_day_by_day_itinerary("Lahore", "Swat", num_days=4, num_travelers=3, budget_pkr=60000)
    assert itin["success"] is True
    assert len(itin["itinerary_days"]) == 4
