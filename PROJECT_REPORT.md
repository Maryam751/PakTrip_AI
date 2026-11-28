# PakTrip AI: University Artificial Intelligence Project Report

**Course:** Artificial Intelligence (BS Information Technology)  
**Project Title:** PakTrip AI — *Explore Pakistan, Plan Smarter.*  
**Domain:** Intelligent Domestic Travel Planning & Heuristic Route Search

---

## 1. Introduction
Planning a domestic trip across Pakistan involves coordinating multiple interdependent factors: choosing destinations suited to seasonal windows, estimating realistic PKR expenses across transportation, lodging, and food, finding efficient highway routes across mountainous and plains terrain, and building balanced day-by-day schedules. **PakTrip AI** is an Artificial Intelligence travel planning agent built specifically for domestic tourism in Pakistan. Rather than acting as a static brochure or single-prompt chatbot, it integrates a tool-calling AI agent, classical graph search algorithms (Dijkstra's Algorithm and A* Search), geospatial mapping, external APIs, and SQLite persistence into one cohesive Streamlit web application.

## 2. Problem Statement
Travelers planning domestic trips in Pakistan often rely on fragmented blogs, manual spreadsheets, and guesswork to estimate distances, budgets, and daily itineraries. General-purpose chatbots frequently hallucinate prices, fabricate live weather, or suggest unrealistic travel schedules without verifying route connectivity or respecting user budgets. Furthermore, general travel platforms rarely demonstrate the underlying AI search and agent-orchestration principles required for academic AI engineering.

## 3. Objectives
- Build an intelligent AI travel planning agent restricted exclusively to **Pakistan**.
- Implement **Dijkstra's Algorithm** and **A* Search** on a weighted Pakistani road-network graph and provide an empirical side-by-side comparison.
- Implement a real **tool-calling agent loop** capable of selecting, invoking, and chaining multiple Python tools.
- Provide PKR budget estimation with deficit detection and cost-saving alternatives.
- Visualize Pakistani tourist destinations and calculated routes on an interactive **Folium** map.
- Persist trips, preferences, chat history, and bookmarked destinations in **SQLite**.
- Verify correctness and fallback behavior with automated **pytest** suites.

## 4. Scope
- **Included:** 21 curated Pakistani destinations (including Hunza, Skardu, Swat, Kalam, Murree, Naran, Kaghan, Chitral, Gilgit, Lahore, Islamabad, Karachi, Gwadar, Ziarat, Fairy Meadows, Neelum Valley, Shogran, Khunjerab Pass, Peshawar, Multan, Quetta), a 30-node / 41-edge Pakistan road graph, interactive trip planning, conversational modification, algorithm comparison, and SQLite trip management.
- **Excluded:** International destinations, cross-border flights, live hotel booking/payment processing, and fabricated real-time pricing or weather.

## 5. Proposed Solution
PakTrip AI combines a **Goal-Based Tool-Using AI Agent** (`PakTripAgent`) with modular domain services. When a user submits a travel form or natural-language request, the agent orchestrates seven specialized tools—tourist places search, route finding, budget calculation, weather lookup, itinerary generation, map preparation, and SQLite memory—while clearly distinguishing estimated sample data from live API responses.

## 6. System Architecture
The system uses a layered modular architecture:
1. **UI Layer (`app.py`, `ui/`):** 8-page Streamlit application with custom Navy/Emerald CSS, Plotly charts, and Folium maps.
2. **Agent Layer (`agent/`):** `PakTripAgent`, `SYSTEM_PROMPT`, `TOOL_DECLARATIONS`, and `AgentMemory`.
3. **Tools Layer (`tools/`):** 7 independent tools callable both by the Gemini LLM and the offline orchestrator.
4. **Algorithms & Services (`algorithms/`, `services/`):** Graph search engines and swappable API wrappers.
5. **Data & Database (`data/`, `database/`):** Curated JSON datasets and normalized SQLite storage.

## 7. AI Agent Architecture
`PakTripAgent` separates **reasoning/orchestration** from **tool execution**:
- An abstract `AIProvider` interface wraps the **Gemini API** (`google-genai`), sending system instructions, conversation context, and JSON tool schemas.
- When Gemini emits a function call, the agent invokes the real Python tool via `_execute_tool()`, records the execution in `tool_trace`, feeds the result back to the model, and continues until a final response is produced.
- When no `GEMINI_API_KEY` is configured or when offline, a deterministic `_run_local_agent_loop()` parses user intent and executes the exact same Python tools transparently.

## 8. Agent Characteristics
- **Autonomy:** Selects which tools to call and in what sequence based on user goals.
- **Reactivity:** Responds immediately to budget overruns, invalid inputs, and API failures.
- **Proactiveness:** Suggests cost-saving adjustments when estimated expenses exceed the user's PKR budget.
- **Context Persistence:** Maintains active trip state across multi-turn chat modifications and SQLite sessions.
- **Safety / Guardrails:** Enforces domestic Pakistan-only boundaries and honest labeling of sample vs. live data.

## 9. PEAS Representation

| Component | Description in PakTrip AI |
|---|---|
| **P — Performance Measure** | Feasibility of generated itinerary, adherence to PKR budget, optimality of route distance, accuracy of attraction matching, honesty of API fallback reporting, and user satisfaction. |
| **E — Environment** | Pakistan tourist destination dataset, 30-node road network graph, external Weather/Places/Routing APIs, user conversation stream, and local SQLite database. |
| **A — Actuators** | Day-by-day itinerary builder, budget breakdown & adjustment generator, Folium map renderer, natural-language chat responses, and SQLite read/write operations. |
| **S — Sensors** | Streamlit trip-planner form inputs, natural-language chat prompts, JSON graph/destination datasets, and HTTP responses from external APIs. |

## 10. Environment Characteristics
- **Partially Observable:** Live weather, traffic, and real-time hotel pricing are only partially observable via external APIs (and unavailable offline).
- **Deterministic vs. Stochastic:** Graph search (`Dijkstra`/`A*`) and budget formulas are deterministic; external weather/network APIs and LLM phrasing are stochastic.
- **Sequential:** Decisions in earlier steps (e.g., route distance and budget excess) constrain subsequent itinerary generation and modification turns.
- **Dynamic / Semi-Dynamic:** Weather and network availability change over time, while curated attraction metadata and the sample road graph remain static during a session.
- **Discrete:** Locations, graph nodes, days, and tool actions are discrete entities.

## 11. Agent Type
PakTrip AI is primarily a **Goal-Based Agent** augmented with **Utility-Based** elements:
- **Goal-Based:** Plans sequences of tool actions to satisfy explicit user goals (origin, destination, dates, travelers, interests).
- **Utility-Based:** Evaluates and ranks paths by shortest road cost (`Dijkstra`/`A*`), clusters attractions by proximity to minimize intra-day travel, and evaluates plans against budget utility (flagging over-budget scenarios and optimizing accommodation/transport tiers).

## 12. Agent Workflow
1. Receive user request (form or chat) + load active trip context.
2. Check Pakistan-only guardrail.
3. Extract travel slots (origin, destination, days, travelers, budget, style, interests).
4. Invoke `search_tourist_places` to fetch relevant attractions.
5. Invoke `find_pakistan_route` (Dijkstra or A*) to compute path and sample distance.
6. Invoke `calculate_trip_budget` to compute expenses and check budget compliance.
7. Invoke `get_destination_weather` for live forecast or honest fallback notice.
8. Invoke `build_day_by_day_itinerary` to cluster attractions across days.
9. Synthesize final response, update UI state, and log turn + tool trace to SQLite.

## 13. Tools
1. **Tourist Places Search (`places_tool.py`):** Ranks local Pakistani attractions by user interests, with optional Google Places / OSM Overpass support.
2. **Budget Calculator (`budget_tool.py`):** Estimates Transportation, Accommodation, Food, Activities, and Other costs in PKR, per-person shares, and savings tips.
3. **Weather Tool (`weather_tool.py`):** Queries OpenWeatherMap or Open-Meteo and refuses to fabricate weather when offline.
4. **Itinerary Planner (`itinerary_tool.py`):** Groups nearby attractions using Haversine proximity into realistic daily schedules.
5. **Route Tool (`route_tool.py`):** Runs Dijkstra/A* and optional OSRM queries.
6. **Map Tool (`map_tool.py`):** Renders Folium maps centered on Pakistan.
7. **Trip Memory Tool (`memory_tool.py`):** Saves and loads trips and bookmarks in SQLite.

## 14. Algorithms
PakTrip AI implements two foundational shortest-path graph algorithms on `RoadGraph` (`algorithms/graph.py`), modeling 30 Pakistani cities/tourist hubs and 41 bidirectional road links.

## 15. Dijkstra's Algorithm Explanation
Dijkstra's Algorithm (`algorithms/dijkstra.py`) explores vertices in strictly non-decreasing order of accumulated distance $g(n)$ from the start node using Python's `heapq` min-priority queue. Because all sample road weights are non-negative, the first time the destination node is popped from the heap, its shortest path is mathematically guaranteed.

## 16. A* Search Explanation
A* Search (`algorithms/astar.py`) prioritizes nodes using $f(n) = g(n) + h(n)$, where $g(n)$ is the exact road distance traveled so far and $h(n)$ estimates the remaining distance to the goal. By factoring goal direction into the priority score, A* often avoids expanding branches heading away from the destination.

## 17. Heuristic Function
The heuristic $h(n)$ (`algorithms/heuristic.py`) uses the **Haversine formula** to compute spherical great-circle distance in kilometers between node $n$'s coordinates and the goal's coordinates. Because graph road weights are $\ge$ straight-line distance, $h(n)$ never overestimates the true remaining road cost (**admissible heuristic**), guaranteeing optimal paths matching Dijkstra.

## 18. Algorithm Comparison
`compare_algorithms()` (`algorithms/comparison.py`) executes both Dijkstra and A* on the identical graph and endpoints, recording route cost, path hops, nodes visited, nodes expanded, unvisited ratio (%), and execution time (ms). The application explicitly explains that A* does not always visit fewer nodes or run faster on every query—efficiency depends on graph topology, branching factor, and trigonometric heuristic overhead on short paths.

## 19. Map Implementation
Using **Folium** and **streamlit-folium** with OpenStreetMap tiles (`tools/map_tool.py`), PakTrip AI renders:
- Country-wide destination markers with rich HTML popups.
- Day-numbered itinerary attraction circle markers.
- Color-coded route polylines comparing Dijkstra (navy dashed), A* (emerald solid), and optional OSRM road geometry (blue).

## 20. APIs
- **Gemini API (`google-genai`):** AI reasoning & function calling.
- **OpenWeatherMap & Open-Meteo:** Live weather forecasts when online.
- **Google Maps Places & OSM Overpass:** Optional live attraction search.
- **OSRM & Google Maps Routes:** Optional real-road distance and polyline lookup.
All APIs have explicit timeouts, error handling, and documented fallbacks.

## 21. Database
SQLite (`database/paktrip.db`) stores six normalized tables (`trips`, `trip_preferences`, `itinerary_days`, `itinerary_locations`, `conversation_history`, `saved_destinations`) with foreign-key cascades and full CRUD operations via `DatabaseManager`.

## 22. UI
Built with Streamlit and custom CSS (`ui/styles.py`) in a Deep Navy Blue, Emerald Green, White, and Light Gray theme across 8 dedicated pages: Home, Plan Your Trip, My Itinerary, Route Explorer, Explore Pakistan, AI Travel Chat, My Trips, and About.

## 23. Functional Requirements
- FR1: Restrict trip planning exclusively to Pakistan.
- FR2: Validate dates, traveler counts, budgets, and locations.
- FR3: Generate multi-day itineraries tailored to travel style and interests.
- FR4: Calculate itemized PKR budgets and suggest alternatives when exceeded.
- FR5: Compute and compare Dijkstra and A* routes on Pakistan's road graph.
- FR6: Display interactive Pakistan maps with markers and routes.
- FR7: Support conversational itinerary modification via AI Chat.
- FR8: Save, view, edit, and delete trips in SQLite.

## 24. Non-Functional Requirements
- **Modularity:** Clear separation between UI, Agent, Tools, Algorithms, Services, and Database.
- **Reliability:** Graceful offline fallback when API keys or internet access are unavailable.
- **Transparency:** Explicit labeling of sample PKR estimates, sample graph distances, and weather status.
- **Usability:** Responsive layout, clean typography, local SVG assets (zero broken links).

## 25. Use Cases
- **UC1:** Student/tourist plans a 4-day Swat trip from Lahore for 3 travelers on a Rs. 60,000 budget.
- **UC2:** Demonstrator compares Dijkstra vs. A* from Karachi to Hunza in Route Explorer.
- **UC3:** User asks AI Travel Chat to reduce trip cost ("Make it more affordable") while preserving destination context.
- **UC4:** User saves a generated trip to SQLite, reopens it from My Trips, edits the title/budget, and deletes old drafts.

## 26. Testing
Automated verification is implemented with `pytest` across 8 test modules (`tests/test_dijkstra.py`, `tests/test_astar.py`, `tests/test_budget.py`, `tests/test_validation.py`, `tests/test_database.py`, `tests/test_tools.py`, `tests/test_agent.py`), covering known graphs, unreachable/invalid nodes, budget math, CRUD persistence, API fallbacks, and mocked Gemini tool-calling. See `TESTING.md` for executed test results.

## 27. Limitations
- Graph edge weights are approximate sample distances and do not reflect live landslides or seasonal mountain pass closures (e.g., Babusar Top in winter).
- Budget prices are representative PKR estimates rather than live hotel/airline inventory quotes.
- Offline mode relies on deterministic slot parsing rather than full LLM conversational nuance when `GEMINI_API_KEY` is absent.

## 28. Future Improvements
- Integrate live seasonal pass-closure rules for northern areas (Babusar, Shandur, Khunjerab).
- Add multi-city loop optimization (Traveling Salesperson / multi-stop A* routing).
- Integrate real-time hotel/bus booking feeds and exportable PDF itineraries.

## 29. Conclusion
PakTrip AI successfully demonstrates how classical Artificial Intelligence search algorithms, goal-based tool-calling agents, relational persistence, and modern web UI design can work together to solve a practical real-world problem: smarter domestic travel planning across Pakistan.
