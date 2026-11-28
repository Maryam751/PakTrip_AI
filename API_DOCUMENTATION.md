# API Documentation — PakTrip AI

This document details all external and internal API integrations in **PakTrip AI**, including configuration, request/response handling, limitations, and honest fallback behavior.

---

## 1. Gemini API (`services/ai_service.py`)

- **Provider:** Google Gemini API via the official `google-genai` Python SDK.
- **Purpose:** Natural-language travel understanding, multi-step reasoning, and function/tool calling (`search_tourist_places`, `find_pakistan_route`, `calculate_trip_budget`, `get_destination_weather`, `build_day_by_day_itinerary`, `save_current_trip`, `list_trips_from_memory`).
- **Required Environment Variables:**
  - `GEMINI_API_KEY`
  - `GEMINI_MODEL` (default: `gemini-2.5-flash`)
- **Request/Response Handling:**
  - `GeminiAIProvider.run_tool_loop()` sends `system_instruction`, conversation history, and JSON-schema `FunctionDeclaration`s.
  - When Gemini returns `function_calls`, `PakTripAgent._execute_tool()` executes the actual Python tool and sends `Part.from_function_response(...)` back to Gemini (up to `max_steps=8`).
- **Fallback Behavior:**
  - If `GEMINI_API_KEY` is missing or an API exception occurs, `PakTripAgent` switches to `_run_local_agent_loop()`, a deterministic slot-extraction + multi-tool orchestrator, and labels responses clearly as `Local Tool-Orchestrator (Offline Fallback)`.
- **Limitations:** Requires internet access and a valid Gemini API key with active quota for LLM-generated conversational phrasing.

---

## 2. Weather API (`services/weather_service.py`)

- **Primary Provider:** OpenWeatherMap 5-Day / 3-Hour Forecast API (`https://api.openweathermap.org/data/2.5/forecast`).
- **Secondary Keyless Provider:** Open-Meteo Forecast API (`https://api.open-meteo.com/v1/forecast`).
- **Purpose:** Retrieve daily minimum/maximum temperatures and weather conditions for Pakistani destinations.
- **Required Environment Variables:** `OPENWEATHER_API_KEY` (optional; Open-Meteo requires no key).
- **Error Handling & Fallback Behavior:**
  - Validates destination coordinates via `PlacesService`.
  - If `OPENWEATHER_API_KEY` is absent or returns a non-200 status, attempts Open-Meteo.
  - If trip dates fall beyond the 5-day (OpenWeatherMap) or 7-day (Open-Meteo) live window, clearly states this in `message` while showing the available live outlook.
  - If both APIs fail or the machine is offline, returns `status="unavailable"`, `is_live=False`, `daily_forecasts=[]`, and a static `seasonal_note` from `data/destinations.json`. **PakTrip AI never fabricates fake live weather.**

---

## 3. Tourist Places API (`services/places_service.py`)

- **Primary Default:** Curated Local Pakistan Dataset (`data/destinations.json`, 21 major destinations with coordinates, elevations, best seasons, and attractions).
- **Optional External Providers:**
  - **Google Maps Places API** (`https://maps.googleapis.com/maps/api/place/textsearch/json`) when `PLACES_PROVIDER=google_places` and `GOOGLE_MAPS_API_KEY` is set.
  - **OpenStreetMap Overpass API** (`https://overpass-api.de/api/interpreter`) when `PLACES_PROVIDER=osm` (no API key required).
- **Fallback Behavior:** Any HTTP timeout, network error, missing key, or empty external response cleanly falls back to `data/destinations.json` with `source="Curated Local Dataset (Pakistan)"` and an `api_note`.
- **Limitations:** Curated dataset entry fees (`est_entry_pkr`) are approximate sample estimates, not live ticket prices.

---

## 4. Routing API (`services/routing_service.py`)

- **Primary Default (`local_graph`):** In-memory `RoadGraph` loaded from `data/sample_graph.json`, solved using **Dijkstra's Algorithm** or **A* Search**.
- **Optional External Providers:**
  - **OSRM Public Driving API** (`https://router.project-osrm.org/route/v1/driving/...`) — keyless open-source OpenStreetMap router used in Route Explorer when the user enables *"Also query OSRM public driving API"*.
  - **Google Maps Routes API** (`https://routes.googleapis.com/directions/v2:computeRoutes`) when `ROUTING_PROVIDER=google_routes` and `GOOGLE_MAPS_API_KEY` is configured.
- **Fallback Behavior:** If OSRM or Google Routes is unreachable or disabled, PakTrip AI relies on `local_graph` and labels distances clearly as **Sample Pakistan Road-Network Graph (Approximate km)**.
- **Limitations:** Sample graph weights do not reflect live traffic, road closures, or seasonal mountain pass status (e.g., Babusar Top / Shandur Pass winter closures).
