"""
Tourist Places Service for PakTrip AI.
Loads curated Pakistani destination data from `data/destinations.json`
and optionally integrates Google Maps Places API or OpenStreetMap Overpass API.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from config import settings


class PlacesService:
    """Provides Pakistan-only tourist destination & attraction discovery."""

    def __init__(self, destinations_path: Optional[Path] = None):
        self.destinations_path = Path(destinations_path) if destinations_path else settings.DESTINATIONS_FILE
        self._data = self._load_local_dataset()

    def _load_local_dataset(self) -> List[Dict[str, Any]]:
        with open(self.destinations_path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        return payload.get("destinations", [])

    def list_all_destinations(self) -> List[Dict[str, Any]]:
        """Return all curated Pakistani destinations."""
        return list(self._data)

    def list_destination_names(self) -> List[str]:
        """Return sorted destination names."""
        return sorted(d["name"] for d in self._data)

    def get_destination(self, name: str) -> Optional[Dict[str, Any]]:
        """Lookup a Pakistani destination by name or id (case-insensitive)."""
        if not name:
            return None
        query = name.strip().lower()
        for dest in self._data:
            if dest["name"].lower() == query or dest["id"].lower() == query:
                return dest
        # Partial match fallback within local Pakistan dataset
        for dest in self._data:
            if query in dest["name"].lower():
                return dest
        return None

    def is_pakistani_destination(self, location_name: str) -> bool:
        """Verify whether a location name is recognized within our Pakistan dataset or cities."""
        if not location_name:
            return False
        known_extra = {
            "abbottabad", "mansehra", "muzaffarabad", "hyderabad", "sukkur",
            "bahawalpur", "faisalabad", "rawalpindi", "sialkot", "besham", "chilas",
        }
        q = location_name.strip().lower()
        if q in known_extra:
            return True
        return self.get_destination(location_name) is not None

    def search_attractions(
        self,
        destination_name: str,
        interests: Optional[List[str]] = None,
        provider: Optional[str] = None,
        limit: int = 8,
    ) -> Dict[str, Any]:
        """
        Search attractions in a Pakistani destination.
        Tries optional external provider (`google_places` or `osm`) if configured,
        otherwise uses the curated local Pakistan dataset cleanly.
        """
        dest = self.get_destination(destination_name)
        if not dest:
            return {
                "found": False,
                "destination": destination_name,
                "source": "Curated Local Dataset (Pakistan)",
                "attractions": [],
                "message": (
                    f"'{destination_name}' is not in PakTrip AI's supported Pakistan destinations. "
                    "PakTrip AI only supports trips within Pakistan."
                ),
            }

        chosen_provider = (provider or settings.PLACES_PROVIDER).lower()
        external_attractions: List[Dict[str, Any]] = []
        source_label = "Curated Local Dataset (Pakistan)"
        api_note = ""

        if chosen_provider == "google_places":
            if settings.has_google_maps_key():
                ext, err = self._fetch_google_places(dest["name"], dest["latitude"], dest["longitude"])
                if ext:
                    external_attractions = ext
                    source_label = "Google Maps Places API"
                else:
                    api_note = f"Google Places API fallback triggered: {err}"
            else:
                api_note = "GOOGLE_MAPS_API_KEY not configured; using curated local dataset."

        elif chosen_provider == "osm":
            ext, err = self._fetch_osm_overpass(dest["latitude"], dest["longitude"])
            if ext:
                external_attractions = ext
                source_label = "OpenStreetMap Overpass API"
            else:
                api_note = f"OpenStreetMap Overpass fallback triggered: {err}"

        attractions = external_attractions or list(dest.get("attractions", []))

        # Score and rank attractions by user interests when available
        if interests:
            interest_tokens = {i.strip().lower() for i in interests}

            def score_item(item: Dict[str, Any]) -> int:
                cat = item.get("category", "").lower()
                name = item.get("name", "").lower()
                score = 0
                for tok in interest_tokens:
                    if tok in cat or tok in name:
                        score += 2
                    if tok == "historical places" and "historical" in cat:
                        score += 2
                    if tok == "mountains" and any(w in cat for w in ("viewpoint", "pass", "hiking", "meadow")):
                        score += 1
                    if tok == "lakes" and "lake" in cat:
                        score += 2
                return score

            attractions = sorted(attractions, key=score_item, reverse=True)

        return {
            "found": True,
            "destination": dest["name"],
            "region": dest["region"],
            "category": dest["category"],
            "latitude": dest["latitude"],
            "longitude": dest["longitude"],
            "best_season": dest["best_season"],
            "description": dest["description"],
            "source": source_label,
            "api_note": api_note,
            "attractions": attractions[:limit],
        }

    def _fetch_google_places(
        self, destination_name: str, lat: float, lon: float
    ) -> tuple[List[Dict[str, Any]], str]:
        """Optional Google Maps Places Text Search (New / Legacy endpoint)."""
        try:
            url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
            params = {
                "query": f"tourist attractions in {destination_name} Pakistan",
                "location": f"{lat},{lon}",
                "radius": 35000,
                "key": settings.GOOGLE_MAPS_API_KEY,
            }
            resp = requests.get(url, params=params, timeout=6)
            data = resp.json()
            if data.get("status") != "OK":
                return [], data.get("error_message") or data.get("status", "Unknown Places error")

            items = []
            for p in data.get("results", [])[:8]:
                loc = p.get("geometry", {}).get("location", {})
                items.append(
                    {
                        "name": p.get("name", "Attraction"),
                        "category": ", ".join(p.get("types", ["tourist_attraction"])[:2]),
                        "lat": loc.get("lat", lat),
                        "lon": loc.get("lng", lon),
                        "est_entry_pkr": 0,
                        "duration_hrs": 2.0,
                        "rating": p.get("rating"),
                    }
                )
            return items, ""
        except Exception as exc:
            return [], str(exc)

    def _fetch_osm_overpass(self, lat: float, lon: float) -> tuple[List[Dict[str, Any]], str]:
        """Optional OpenStreetMap Overpass API query for tourism nodes around coordinates."""
        try:
            query = (
                f'[out:json][timeout:6];'
                f'(node["tourism"~"attraction|viewpoint|museum|picnic_site"](around:20000,{lat},{lon}););'
                f'out body 10;'
            )
            resp = requests.post(
                "https://overpass-api.de/api/interpreter",
                data={"data": query},
                timeout=6,
            )
            resp.raise_for_status()
            elements = resp.json().get("elements", [])
            items = []
            for el in elements:
                tags = el.get("tags", {})
                if "name" not in tags:
                    continue
                items.append(
                    {
                        "name": tags["name"],
                        "category": tags.get("tourism", "Attraction").title(),
                        "lat": el.get("lat", lat),
                        "lon": el.get("lon", lon),
                        "est_entry_pkr": 0,
                        "duration_hrs": 2.0,
                    }
                )
            return items, "" if items else "No named OSM tourism nodes returned."
        except Exception as exc:
            return [], str(exc)
