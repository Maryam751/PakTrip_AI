"""
Tool 3: Weather Tool.
Retrieves destination weather via WeatherService, handling missing keys,
out-of-range dates, and errors without fabricating fake live weather.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from services.weather_service import WeatherService

_weather_service = WeatherService()


def get_destination_weather(
    destination: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> Dict[str, Any]:
    """Fetch live forecast if available, otherwise return an honest unavailable notice."""
    return _weather_service.get_weather(
        destination_name=destination,
        start_date=start_date,
        end_date=end_date,
    )
