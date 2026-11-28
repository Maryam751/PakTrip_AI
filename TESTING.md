# Testing Documentation — PakTrip AI

## 1. Test Framework
All automated unit and integration tests are written using **pytest** and stored in `tests/`. Configuration is defined in `pytest.ini` (`pythonpath = .`, `testpaths = tests`).

Run the complete test suite:
```powershell
.\.venv\Scripts\pytest.exe -v
```

---

## 2. Test Cases & Expected Results

| Test File | Test Case | Expected Result |
|---|---|---|
| `tests/test_dijkstra.py` | `test_graph_creation_from_json` | Loads 30 Pakistani nodes and edges from `data/sample_graph.json`. |
| `tests/test_dijkstra.py` | `test_dijkstra_known_shortest_paths` | Returns `['A','B','D']` (9.0 km) and `['A','B','E','F']` (6.0 km) on reference graph. |
| `tests/test_dijkstra.py` | `test_dijkstra_same_start_and_goal` | Returns 0.0 km and single-node path when origin equals goal. |
| `tests/test_dijkstra.py` | `test_dijkstra_unreachable_destination` | Returns `found=False` with clear unreachable message for disconnected nodes. |
| `tests/test_dijkstra.py` | `test_dijkstra_invalid_nodes` | Rejects unknown/foreign or empty nodes cleanly. |
| `tests/test_dijkstra.py` | `test_dijkstra_negative_weight_rejected` | Raises `ValueError` if a negative road edge weight is added. |
| `tests/test_astar.py` | `test_haversine_sanity` | Returns `0.0` for identical coordinates and ~250–300 km between Lahore and Islamabad. |
| `tests/test_astar.py` | `test_astar_matches_dijkstra_on_admissible_graph` | A* matches Dijkstra optimal cost (301.0 km) and path on geographic test graph. |
| `tests/test_astar.py` | `test_astar_on_pakistan_sample_graph` | A* and Dijkstra return equal optimal distance from Lahore to Hunza with comparison metrics. |
| `tests/test_astar.py` | `test_astar_unreachable_and_invalid` | Handles disconnected and unknown nodes safely (`found=False`). |
| `tests/test_comparison.py` | `test_sample_graph_admissibility_for_haversine` | Confirms every edge weight in `data/sample_graph.json` is $\ge$ Haversine distance. |
| `tests/test_comparison.py` | `test_comparison_metrics_across_pakistan_corridors` | Verifies consistent cost, visited counts, and non-negative timing across 4 corridors. |
| `tests/test_budget.py` | `test_budget_within_limit` | Computes 5 expense categories, per-person total, and `budget_exceeded=False`. |
| `tests/test_budget.py` | `test_budget_exceeded_provides_alternatives` | Flags `budget_exceeded=True` and generates actionable cost-saving tips. |
| `tests/test_validation.py` | `test_valid_pakistan_trip_inputs` | Accepts valid domestic Pakistan trip parameters. |
| `tests/test_validation.py` | `test_reject_international_destination_and_bad_dates` | Rejects foreign origins/destinations (`London`, `Dubai`), reversed dates, zero travelers, low budget, and empty interests. |
| `tests/test_database.py` | `test_sqlite_trip_crud` | Creates, reads, lists, updates, and deletes a trip with cascading preferences and itinerary days/locations. |
| `tests/test_database.py` | `test_saved_destinations_and_chat_history` | Bookmarks/removes destinations and persists/clears chat history with tool call logs. |
| `tests/test_tools.py` | `test_places_tool_and_non_pakistan_rejection` | Returns Hunza attractions and rejects `Istanbul`. |
| `tests/test_tools.py` | `test_weather_fallback_never_fakes_live_data` | Under simulated network failure, returns `status='unavailable'` and `is_live=False`. |
| `tests/test_tools.py` | `test_places_api_fallback_on_error` | Under simulated OSM Overpass timeout, falls back cleanly to curated local dataset. |
| `tests/test_tools.py` | `test_itinerary_and_route_tools` | Generates 4-day Swat itinerary and compares routes from Lahore. |
| `tests/test_agent.py` | `test_agent_rejects_international_requests` | Refuses international prompt (`Dubai`) without executing planning tools. |
| `tests/test_agent.py` | `test_agent_offline_orchestrator_runs_real_tools` | Executes real Python tools for 4-day Swat prompt and preserves context on "Make it more affordable". |
| `tests/test_agent.py` | `test_agent_with_mocked_gemini_tool_loop` | Executes tool callbacks via mocked Gemini function-calling provider. |

---

## 3. Executed Test Results

Command executed: `.\.venv\Scripts\pytest.exe -v`  
Outcome: **25 passed in 6.88s** (0 failed, 0 skipped).

---

## 4. Testing Limitations

- **Live External APIs:** Live Gemini API, OpenWeatherMap, Google Places, and OSRM HTTP calls depend on external API keys and internet connectivity; automated tests verify fallback behavior using `monkeypatch` and a mocked `AIProvider` rather than hitting paid external endpoints during CI.
- **Interactive Browser Map Clicks:** Folium map rendering inside Streamlit is verified via Python map generation and Streamlit startup checks rather than headless browser clicks on map pins.
