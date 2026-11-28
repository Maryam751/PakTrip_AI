"""
Tool 1: Tourist Places Search Tool.
Finds attractions and destination details strictly within Pakistan.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from services.places_service import PlacesService

_places_service = PlacesService()


def search_tourist_places(
    destination: str,
    interests: Optional[List[str]] = None,
    provider: Optional[str] = None,
    limit: int = 8,
) -> Dict[str, Any]:
    """
    Search tourist attractions in a Pakistani destination, ranked by user interests.
    Rejects non-Pakistan destinations and provides fallback to curated local data.
    """
    if not destination or not str(destination).strip():
        return {
            "found": False,
            "destination": "",
            "attractions": [],
            "message": "Please specify a Pakistani destination name.",
        }
    return _places_service.search_attractions(
        destination_name=destination.strip(),
        interests=interests,
        provider=provider,
        limit=limit,
    )
