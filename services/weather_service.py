"""
Weather Service for PakTrip AI.
Integrates OpenWeatherMap API (when OPENWEATHER_API_KEY is present) and
Open-Meteo API (keyless fallback for real forecast data within 16 days).
Never fabricates fake live weather when external APIs fail or are unavailable.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List, Optional

import requests

from config import settings
from services.places_service import PlacesService


class WeatherService:
    """Retrieves real weather forecasts or clearly reports unavailability."""

    def __init__(self, places_service: Optional[PlacesService] = None):
        self.places = places_service or PlacesService()

    def get_weather(
        self,
        destination_name: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Retrieve weather for a Pakistani destination.
        Returns clear `status` (`live` vs `unavailable`) and `source`.
        """
        dest = self.places.get_destination(destination_name)
        if not dest:
            return {
                "status": "invalid_location",
                "destination": destination_name,
                "source": "None",
                "is_live": False,
                "message": f"Location '{destination_name}' is not a recognized Pakistani destination.",
                "daily_forecasts": [],
                "seasonal_note": None,
            }

        lat, lon = dest["latitude"], dest["longitude"]
        seasonal_note = (
            f"Best travel window for {dest['name']} ({dest['region']}, ~{dest['elevation_m']} m): "
            f"{dest['best_season']} (static destination guide, not live weather)."
        )

        # 1. Try OpenWeatherMap if API key is configured
        if settings.has_openweather_key():
            owm = self._fetch_openweather(dest["name"], lat, lon, start_date, end_date)
            if owm["status"] == "live":
                owm["seasonal_note"] = seasonal_note
                return owm
            owm_error = owm.get("message", "OpenWeatherMap error")
        else:
            owm_error = "OPENWEATHER_API_KEY is not configured."

        # 2. Try Open-Meteo (free, no key needed) for live current/16-day forecast
        om = self._fetch_open_meteo(dest["name"], lat, lon, start_date, end_date)
        if om["status"] == "live":
            om["seasonal_note"] = seasonal_note
            if not settings.has_openweather_key():
                om["note"] = "OpenWeather key not set; retrieved live forecast from Open-Meteo API."
            return om

        # 3. Honest fallback: do NOT invent fake live weather
        return {
            "status": "unavailable",
            "destination": dest["name"],
            "source": "Unavailable (Fallback Notice)",
            "is_live": False,
            "message": (
                f"Live weather data is currently unavailable ({owm_error}; "
                f"Open-Meteo: {om.get('message', 'unreachable')}). "
                "PakTrip AI does not fabricate live weather."
            ),
            "daily_forecasts": [],
            "seasonal_note": seasonal_note,
        }

    def _fetch_openweather(
        self,
        name: str,
        lat: float,
        lon: float,
        start_date: Optional[str],
        end_date: Optional[str],
    ) -> Dict[str, Any]:
        try:
            url = "https://api.openweathermap.org/data/2.5/forecast"
            params = {
                "lat": lat,
                "lon": lon,
                "appid": settings.OPENWEATHER_API_KEY,
                "units": "metric",
            }
            resp = requests.get(url, params=params, timeout=6)
            data = resp.json()
            if str(data.get("cod")) != "200":
                return {
                    "status": "error",
                    "message": data.get("message", "OpenWeatherMap request failed"),
                }

            # Aggregate 3-hourly entries by date
            by_date: Dict[str, Dict[str, Any]] = {}
            for entry in data.get("list", []):
                dt_txt = entry.get("dt_txt", "")
                day_str = dt_txt.split(" ")[0]
                if not day_str:
                    continue
                if start_date and day_str < str(start_date):
                    continue
                if end_date and day_str > str(end_date):
                    continue
                temp = entry["main"]["temp"]
                cond = entry["weather"][0]["description"].title()
                bucket = by_date.setdefault(
                    day_str, {"temps": [], "conditions": [], "humidity": []}
                )
                bucket["temps"].append(temp)
                bucket["conditions"].append(cond)
                bucket["humidity"].append(entry["main"]["humidity"])

            # If trip dates are outside OWM 5-day window, return the next 5-day live outlook clearly labeled
            outlook_note = ""
            if not by_date:
                outlook_note = (
                    "Trip dates fall outside OpenWeatherMap's 5-day forecast horizon; "
                    "showing live 5-day outlook instead."
                )
                for entry in data.get("list", []):
                    day_str = entry.get("dt_txt", "").split(" ")[0]
                    if not day_str:
                        continue
                    bucket = by_date.setdefault(
                        day_str, {"temps": [], "conditions": [], "humidity": []}
                    )
                    bucket["temps"].append(entry["main"]["temp"])
                    bucket["conditions"].append(entry["weather"][0]["description"].title())
                    bucket["humidity"].append(entry["main"]["humidity"])

            forecasts: List[Dict[str, Any]] = []
            for d_str in sorted(by_date.keys())[:7]:
                b = by_date[d_str]
                forecasts.append(
                    {
                        "date": d_str,
                        "temp_min_c": round(min(b["temps"]), 1),
                        "temp_max_c": round(max(b["temps"]), 1),
                        "condition": max(set(b["conditions"]), key=b["conditions"].count),
                        "avg_humidity_pct": round(sum(b["humidity"]) / len(b["humidity"])),
                    }
                )

            return {
                "status": "live",
                "destination": name,
                "source": "OpenWeatherMap API (Live)",
                "is_live": True,
                "message": outlook_note or f"Live OpenWeatherMap forecast retrieved for {name}.",
                "daily_forecasts": forecasts,
            }
        except Exception as exc:
            return {"status": "error", "message": str(exc)}

    def _fetch_open_meteo(
        self,
        name: str,
        lat: float,
        lon: float,
        start_date: Optional[str],
        end_date: Optional[str],
    ) -> Dict[str, Any]:
        try:
            url = "https://api.open-meteo.com/v1/forecast"
            params: Dict[str, Any] = {
                "latitude": lat,
                "longitude": lon,
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode",
                "timezone": "Asia/Karachi",
                "forecast_days": 7,
            }
            resp = requests.get(url, params=params, timeout=6)
            resp.raise_for_status()
            payload = resp.json()
            daily = payload.get("daily", {})
            dates = daily.get("time", [])
            t_max = daily.get("temperature_2m_max", [])
            t_min = daily.get("temperature_2m_min", [])
            precip = daily.get("precipitation_sum", [])
            codes = daily.get("weathercode", [])

            if not dates:
                return {"status": "error", "message": "Empty Open-Meteo response"}

            wmo_map = {
                0: "Clear Sky",
                1: "Mainly Clear",
                2: "Partly Cloudy",
                3: "Overcast",
                45: "Fog",
                51: "Light Drizzle",
                61: "Rain",
                71: "Snow",
                80: "Rain Showers",
                95: "Thunderstorm",
            }

            forecasts = []
            for idx, d_str in enumerate(dates):
                code = codes[idx] if idx < len(codes) else 0
                forecasts.append(
                    {
                        "date": d_str,
                        "temp_min_c": t_min[idx] if idx < len(t_min) else None,
                        "temp_max_c": t_max[idx] if idx < len(t_max) else None,
                        "precipitation_mm": precip[idx] if idx < len(precip) else 0.0,
                        "condition": wmo_map.get(code, "Variable Conditions"),
                    }
                )

            note = f"Live 7-day forecast retrieved from Open-Meteo API for {name}."
            if start_date:
                try:
                    sd = datetime.strptime(str(start_date), "%Y-%m-%d").date()
                    if (sd - date.today()).days > 7:
                        note = (
                            f"Selected start date ({start_date}) is beyond the 7-day live window; "
                            "showing current 7-day Open-Meteo live forecast."
                        )
                except ValueError:
                    pass

            return {
                "status": "live",
                "destination": name,
                "source": "Open-Meteo API (Live)",
                "is_live": True,
                "message": note,
                "daily_forecasts": forecasts,
            }
        except Exception as exc:
            return {"status": "error", "message": str(exc)}
