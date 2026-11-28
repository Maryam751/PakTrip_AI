# Technical Documentation — PakTrip AI

## 1. System Architecture

PakTrip AI follows a clean 5-layer modular architecture:

1. **Presentation Layer (`ui/`, `app.py`):** Streamlit multi-page dashboard styled with Deep Navy (`#0B1F3A`) and Emerald Green (`#10B981`) CSS, interactive Plotly charts, local SVG assets, and `streamlit-folium` maps.
2. **AI Agent Layer (`agent/`):** `PakTripAgent` manages natural-language understanding, Pakistan-only scope guardrails, multi-step tool calling via `AIProvider`, and active trip context synchronization with SQLite-backed `AgentMemory`.
3. **Tools Layer (`tools/`):** Seven focused Python tool modules (`places_tool`, `budget_tool`, `weather_tool`, `itinerary_tool`, `route_tool`, `map_tool`, `memory_tool`) exposing structured, JSON-serializable results.
4. **Algorithms & Services Layer (`algorithms/`, `services/`):**
   - `algorithms/` implements `RoadGraph`, `haversine_km`, `dijkstra_shortest_path`, `astar_shortest_path`, and `compare_algorithms`.
   - `services/` encapsulates `AIProvider`/`GeminiAIProvider`, `PlacesService`, `WeatherService`, and `RoutingService`.
5. **Persistence & Data Layer (`database/`, `data/`):** SQLite database (`database/paktrip.db`) managed by `DatabaseManager`, plus curated JSON datasets (`data/destinations.json`, `data/sample_graph.json`).

---

## 2. Folder & Module Descriptions

| File / Package | Responsibility |
|---|---|
| `app.py` | Streamlit bootstrap, session state initialization, sidebar router |
| `config.py` | Loads `.env` variables and exposes `Settings` singleton |
| `agent/agent.py` | `PakTripAgent` with Gemini function calling & offline orchestrator fallback |
| `agent/prompts.py` | `SYSTEM_PROMPT` & JSON schema `TOOL_DECLARATIONS` |
| `agent/memory.py` | `AgentMemory` wrapper over SQLite `conversation_history` |
| `algorithms/graph.py` | `RoadGraph`, `GraphNode`, `GraphEdge`, JSON loader |
| `algorithms/heuristic.py` | `haversine_km()` great-circle heuristic |
| `algorithms/dijkstra.py` | Min-heap Dijkstra implementation & `RouteResult` |
| `algorithms/astar.py` | Informed `f(n) = g(n) + h(n)` A* Search |
| `algorithms/comparison.py` | Runs both algorithms on identical inputs and computes efficiency metrics |
| `tools/*.py` | 7 independent agent tools for places, budget, weather, itinerary, route, map, and memory |
| `services/*.py` | Swappable external API clients with graceful fallbacks |
| `database/schema.sql` | 6-table normalized SQLite schema with cascading foreign keys |
| `database/db.py` | `DatabaseManager` providing full CRUD operations |
| `ui/styles.py` | Custom CSS theme injection |
| `ui/components.py` | Reusable KPI cards, destination cards, SVG loader, Plotly charts, footer |
| `ui/pages.py` | All 8 Streamlit pages + `validate_trip_inputs()` |

---

## 3. Agent Logic & Tool Calling

1. User submits a message in **AI Travel Chat** or submits the **Plan Your Trip** form.
2. `PakTripAgent` checks `_contains_international_destination()` to enforce Pakistan-only scope.
3. If `GeminiAIProvider.is_available()` is `True`:
   - Sends `SYSTEM_PROMPT`, recent conversation history, active trip context, and `TOOL_DECLARATIONS` to `google-genai`.
   - Loops up to `max_steps=8`: whenever Gemini emits `function_calls`, `_execute_tool()` runs the real Python function and sends `FunctionResponse` back to Gemini.
4. If `GEMINI_API_KEY` is missing or the API raises an exception:
   - Falls back to `_run_local_agent_loop()`, which extracts trip parameters via `_extract_trip_slots()`, runs the exact same Python tools (`_execute_tool()`), records `tool_trace`, updates `active_trip`, and formats an honest summary.

---

## 4. Database Schema (`database/schema.sql`)

- **`trips`**: Primary trip metadata (`id`, `title`, `origin`, `destination`, `start_date`, `end_date`, `num_days`, `num_travelers`, `budget_pkr`, `estimated_total_pkr`, `travel_style`, `notes`, `budget_breakdown_json`, `route_info_json`, `created_at`, `updated_at`).
- **`trip_preferences`**: 1-to-1 preference details (`trip_id` FK, `interests_json`, `accommodation_pref`, `transport_pref`, `additional_requirements`).
- **`itinerary_days`**: Ordered days (`id`, `trip_id` FK, `day_number`, `title`, `summary`, `estimated_day_cost_pkr`).
- **`itinerary_locations`**: Stops per day (`id`, `day_id` FK, `place_name`, `category`, `latitude`, `longitude`, `time_slot`, `notes`).
- **`conversation_history`**: Persistent chat turns (`id`, `session_id`, `trip_id` FK nullable, `role`, `content`, `tool_calls_json`, `created_at`).
- **`saved_destinations`**: Bookmarked Pakistani destinations (`id`, `destination_name` UNIQUE, `region`, `category`, `latitude`, `longitude`, `notes`, `saved_at`).

---

## 5. Error Handling & Configuration

- Missing API keys never crash the app; `Settings` helper methods (`has_gemini_key()`, `has_openweather_key()`, `has_google_maps_key()`) gate optional external calls.
- All HTTP calls use explicit `timeout=6` seconds and catch `Exception` to trigger clean fallbacks.
- Input validation in `validate_trip_inputs()` prevents invalid dates, negative budgets, empty interests, or foreign destinations before planning begins.
