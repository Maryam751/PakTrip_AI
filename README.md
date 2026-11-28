# PakTrip AI — Explore Pakistan, Plan Smarter.

**PakTrip AI** is a complete, modular, university-level Artificial Intelligence travel planning agent built exclusively for domestic travel within **Pakistan**. Developed as a BS Information Technology Artificial Intelligence project, it combines a tool-calling AI agent (Gemini API + deterministic offline fallback), classical graph search algorithms (**Dijkstra's Algorithm** and **A* Search** with Haversine heuristic), interactive **Folium** Pakistan maps, external API integrations with safe fallbacks, **SQLite** persistence, and automated **pytest** verification.

---

## Project Objectives

1. Enforce **Pakistan-only** domestic trip planning across UI, tools, routing, and AI chat guardrails.
2. Demonstrate an authentic **AI Agent** architecture using multi-step tool calling rather than plain text generation.
3. Implement and compare **Dijkstra's Algorithm** and **A* Search** on a Pakistani road-network graph.
4. Provide realistic **PKR budget estimation**, **day-by-day itineraries**, **interactive Pakistan maps**, and **SQLite trip memory**.
5. Maintain clean, well-documented, student-friendly modular Python code.

---

## Key Features

- **Home Landing Page**: Hero showcase, platform capabilities, workflow guide, and 15+ popular Pakistani destination cards with local SVG assets.
- **Trip Planner**: Form-validated planning across origin, destination, dates, travelers, PKR budget, travel styles, interests, accommodation, transport, and search algorithm.
- **My Itinerary**: Day-by-day schedule, Plotly budget breakdown charts, cost-saving alternatives, weather outlook, Folium route map, and tool execution trace.
- **Route Explorer & Algorithm Comparison**: Run Dijkstra, A*, or side-by-side comparison on the exact same Pakistan road graph with visited-node counts, execution time (ms), and map visualization.
- **Explore Pakistan Map**: Interactive OpenStreetMap/Folium map centered on Pakistan with region/category filters, attraction details, and bookmarks.
- **AI Travel Chat**: Conversational assistant backed by `PakTripAgent` with Gemini function calling (and transparent offline tool-orchestrator fallback) plus persistent SQLite chat history.
- **My Trips**: Full SQLite CRUD for saving, opening, editing, and deleting trips and bookmarked destinations.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend / UI | Streamlit, Custom CSS, Plotly, Folium, `streamlit-folium` |
| Backend & AI | Python 3.12, `google-genai` (Gemini API), Modular `AIProvider` + Local Orchestrator Fallback |
| Graph Algorithms | Custom `RoadGraph`, `heapq` Dijkstra's Algorithm, A* Search (`f(n) = g(n) + h(n)` with Haversine) |
| External APIs | OpenWeatherMap / Open-Meteo (Weather), Google Maps Places / OSM Overpass, OSRM / Google Routes |
| Database | SQLite (`database/paktrip.db`) with normalized 6-table schema |
| Testing | `pytest` |

---

## Installation

1. **Clone or open the project folder:**
   ```bash
   cd PakTrip_AI
   ```
2. **Create and activate a Python virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   *(On macOS/Linux: `source .venv/bin/activate`)*
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## Configuration & API Keys

Copy `.env.example` to `.env`:
```powershell
Copy-Item .env.example .env
```

Edit `.env` as needed:
- `GEMINI_API_KEY`: Optional for basic demos, **required** for live Gemini LLM reasoning and function calling. Without it, PakTrip AI transparently runs in **Local Tool-Orchestrator Mode** so all Python tools still execute normally.
- `GEMINI_MODEL`: Defaults to `gemini-2.5-flash`.
- `OPENWEATHER_API_KEY`: Optional. If omitted, PakTrip AI attempts the keyless Open-Meteo live forecast API, and if offline, clearly labels weather as unavailable (never faking live weather).
- `GOOGLE_MAPS_API_KEY`: Optional. Enables Google Places & Google Routes providers when selected; otherwise uses curated local Pakistan data and optional OSRM/OSM.

---

## How to Run

```powershell
.\.venv\Scripts\streamlit.exe run app.py
```
Then open the local URL printed by Streamlit (typically `http://localhost:8501`).

---

## Deploying to Streamlit Community Cloud

1. **Push the project to GitHub:**
   Ensure `.env` and `.streamlit/secrets.toml` are excluded (already listed in `.gitignore`) and commit `app.py`, `requirements.txt`, `.streamlit/config.toml`, `data/`, `assets/`, `database/schema.sql`, and all Python modules.
2. **Create a new app on [Streamlit Community Cloud](https://share.streamlit.io/):**
   - **Repository:** Your GitHub `PakTrip_AI` repository
   - **Branch:** `main`
   - **Main file path:** `app.py`
3. **Configure Secrets (Optional but recommended):**
   In **App Settings → Secrets**, paste TOML entries matching your keys:
   ```toml
   GEMINI_API_KEY = "your-gemini-api-key"
   GEMINI_MODEL = "gemini-2.5-flash"
   # Optional:
   OPENWEATHER_API_KEY = ""
   GOOGLE_MAPS_API_KEY = ""
   ```
   If `GEMINI_API_KEY` is omitted, PakTrip AI automatically runs in **Local Tool-Orchestrator Mode**.
4. **SQLite Storage Limitation on Cloud:**
   Streamlit Community Cloud runs in an ephemeral container filesystem. Saved trips, bookmarks, and chat history stored in SQLite (`paktrip.db`) work during active sessions (with an automatic temp-directory fallback if needed), **but are reset when the app sleeps, restarts, or redeploys**.

---

## Running Tests

```powershell
.\.venv\Scripts\pytest.exe -v
```
See [TESTING.md](TESTING.md) for test coverage and executed results.

---

## Troubleshooting

- **Missing packages / `ModuleNotFoundError`:** Ensure `.venv` is activated before running `streamlit` or `pytest`.
- **No Gemini API key:** The app will still run fully using the Local Tool-Orchestrator Mode, clearly displayed in the UI header and chat banner.
- **Offline / blocked external APIs:** Weather reports as `Unavailable (Fallback Notice)` rather than fake data; Places and Routes automatically fall back to `data/destinations.json` and `data/sample_graph.json`.
- **Regenerate destination SVG artwork:** Run `python assets/generate_assets.py`.

---

## Project Structure

```text
PakTrip_AI/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── PROJECT_REPORT.md
├── TECHNICAL_DOCUMENTATION.md
├── API_DOCUMENTATION.md
├── ALGORITHMS.md
├── USER_GUIDE.md
├── TESTING.md
├── agent/
├── algorithms/
├── assets/
├── data/
├── database/
├── services/
├── tests/
├── tools/
└── ui/
```
