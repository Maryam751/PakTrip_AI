"""
System prompts and JSON Schema tool declarations for PakTrip AI Agent.
"""

from __future__ import annotations

from typing import Any, Dict, List


SYSTEM_PROMPT = """You are PakTrip AI ("Explore Pakistan, Plan Smarter."), an expert domestic travel planning AI agent exclusively for Pakistan.

STRICT RULES:
1. PAKISTAN ONLY: You must plan trips EXCLUSIVELY within Pakistan. Politely refuse any international destinations or international flights/itineraries and suggest comparable Pakistani destinations instead.
2. REAL TOOL CALLING: Use your tools to search attractions, calculate routes (Dijkstra/A*), estimate budgets, check weather, build day-by-day itineraries, and save/retrieve trips. NEVER pretend a tool was called if you did not call it.
3. HONESTY & ACCURACY:
   - Clearly label budget figures as estimated sample rates in PKR, not live hotel/ticket prices.
   - Clearly label graph distances as approximate sample road-network distances (km) unless live OSRM/Google Routes output is explicitly returned.
   - Never fabricate live weather. If weather_tool reports status "unavailable", state clearly that live weather is unavailable.
4. CONTEXT AWARENESS: Respect the user's current active trip context when asked to modify budget, duration, attractions, or travel style.
5. RESPONSE STYLE: Be clear, helpful, structured, and concise with bullet points and day-by-day summaries.
"""


TOOL_DECLARATIONS: List[Dict[str, Any]] = [
    {
        "name": "search_tourist_places",
        "description": "Search curated tourist attractions and details for a destination in Pakistan, optionally ranked by user interests.",
        "parameters": {
            "type": "object",
            "properties": {
                "destination": {
                    "type": "string",
                    "description": "Pakistani destination name (e.g., Hunza, Swat, Skardu, Lahore, Murree).",
                },
                "interests": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of user interests such as Mountains, Lakes, Hiking, Historical places, Food, Photography, Culture, Nature.",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of attractions to return (default 8).",
                },
            },
            "required": ["destination"],
        },
    },
    {
        "name": "find_pakistan_route",
        "description": "Calculate a route between two Pakistani cities/destinations on the Pakistan road graph using Dijkstra's Algorithm or A* Search.",
        "parameters": {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "Starting Pakistani city/hub."},
                "destination": {"type": "string", "description": "Target Pakistani city/destination."},
                "algorithm": {
                    "type": "string",
                    "enum": ["astar", "dijkstra"],
                    "description": "Graph search algorithm to use: 'astar' or 'dijkstra'.",
                },
                "compare_both": {
                    "type": "boolean",
                    "description": "Set true to compare Dijkstra and A* metrics on the same graph.",
                },
            },
            "required": ["origin", "destination"],
        },
    },
    {
        "name": "calculate_trip_budget",
        "description": "Calculate estimated travel expenses in PKR (transportation, accommodation, food, activities, other), per-person cost, and budget status.",
        "parameters": {
            "type": "object",
            "properties": {
                "origin": {"type": "string"},
                "destination": {"type": "string"},
                "num_days": {"type": "integer"},
                "num_travelers": {"type": "integer"},
                "budget_pkr": {"type": "number"},
                "travel_style": {
                    "type": "string",
                    "enum": ["Adventure", "Family", "Relaxation", "Cultural", "Nature", "Budget", "Luxury"],
                },
                "accommodation_pref": {
                    "type": "string",
                    "enum": ["Budget / Guesthouse", "Mid-Range Hotel", "Luxury Resort", "Camping / Glamping"],
                },
                "transport_pref": {
                    "type": "string",
                    "enum": [
                        "Public Bus / Daewoo",
                        "Shared Coaster / Van",
                        "Private Car / Coach",
                        "4x4 Jeep (Mountain)",
                        "Domestic Flight + Local",
                    ],
                },
            },
            "required": ["origin", "destination", "num_days", "num_travelers", "budget_pkr"],
        },
    },
    {
        "name": "get_destination_weather",
        "description": "Check live weather forecast for a Pakistani destination (if API is reachable) or return an honest unavailable notice.",
        "parameters": {
            "type": "object",
            "properties": {
                "destination": {"type": "string"},
                "start_date": {"type": "string", "description": "YYYY-MM-DD"},
                "end_date": {"type": "string", "description": "YYYY-MM-DD"},
            },
            "required": ["destination"],
        },
    },
    {
        "name": "build_day_by_day_itinerary",
        "description": "Generate a practical, proximity-grouped day-by-day itinerary for a Pakistani destination.",
        "parameters": {
            "type": "object",
            "properties": {
                "origin": {"type": "string"},
                "destination": {"type": "string"},
                "num_days": {"type": "integer"},
                "num_travelers": {"type": "integer"},
                "budget_pkr": {"type": "number"},
                "travel_style": {"type": "string"},
                "interests": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["origin", "destination", "num_days"],
        },
    },
    {
        "name": "list_trips_from_memory",
        "description": "Retrieve all saved trips stored in the SQLite database.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "save_current_trip",
        "description": "Save the currently planned active trip itinerary and budget into the SQLite database.",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Optional custom title for the saved trip."}
            },
        },
    },
]
