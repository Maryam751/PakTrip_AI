"""
PakTrip AI Agent implementation.
Features a true multi-tool calling loop powered by Gemini AIProvider when configured,
and a transparent deterministic local tool-orchestrator fallback when offline or
without a Gemini API key. Strictly enforces Pakistan-only travel planning.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any, Dict, List, Optional

from agent.memory import AgentMemory
from agent.prompts import SYSTEM_PROMPT, TOOL_DECLARATIONS
from database.db import DatabaseManager
from services.ai_service import AIProvider, get_ai_provider
from services.places_service import PlacesService
from tools.budget_tool import calculate_trip_budget
from tools.itinerary_tool import build_day_by_day_itinerary
from tools.map_tool import prepare_map_payload
from tools.memory_tool import list_trips_from_memory, save_trip_to_memory
from tools.places_tool import search_tourist_places
from tools.route_tool import find_pakistan_route
from tools.weather_tool import get_destination_weather

# Common international places to explicitly guard against
INTERNATIONAL_KEYWORDS = {
    "dubai", "uae", "abu dhabi", "turkey", "istanbul", "antalya", "london", "uk",
    "paris", "france", "new york", "usa", "canada", "toronto", "baku", "azerbaijan",
    "thailand", "bangkok", "phuket", "bali", "indonesia", "malaysia", "kuala lumpur",
    "singapore", "maldives", "saudi", "makkah", "madinah", "riyadh", "jeddah",
    "egypt", "cairo", "europe", "switzerland", "italy", "rome", "japan", "tokyo",
    "india", "delhi", "mumbai", "afghanistan", "kabul", "iran", "tehran", "china", "beijing",
}


class PakTripAgent:
    """
    Goal-based, tool-using AI Travel Planning Agent for Pakistan.
    """

    def __init__(
        self,
        ai_provider: Optional[AIProvider] = None,
        db: Optional[DatabaseManager] = None,
        session_id: str = "default",
    ):
        self.db = db or DatabaseManager()
        self.memory = AgentMemory(db=self.db, session_id=session_id)
        self.ai_provider = ai_provider or get_ai_provider()
        self.places_service = PlacesService()
        self.active_trip: Optional[Dict[str, Any]] = None

    def set_active_trip(self, trip_data: Optional[Dict[str, Any]]) -> None:
        """Attach an active trip context so chat modifications preserve state."""
        self.active_trip = trip_data

    # ------------------------------------------------------------------
    # STRUCTURED TRIP GENERATION (Called by Plan Your Trip page)
    # ------------------------------------------------------------------
    def plan_trip(self, trip_request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the complete planning pipeline using real tools:
        1. Validate Pakistan-only origin and destination.
        2. Search tourist attractions matching interests.
        3. Compute route using Dijkstra or A*.
        4. Calculate budget breakdown & check budget compliance.
        5. Fetch weather (live or honest unavailable notice).
        6. Build realistic day-by-day itinerary.
        7. Prepare map payload.
        """
        origin = str(trip_request.get("origin", "Islamabad")).strip()
        destination = str(trip_request.get("destination", "Hunza")).strip()
        start_date = str(trip_request.get("start_date") or date.today().isoformat())
        end_date = str(trip_request.get("end_date") or (date.today() + timedelta(days=3)).isoformat())
        num_days = max(1, int(trip_request.get("num_days", 4)))
        num_travelers = max(1, int(trip_request.get("num_travelers", 2)))
        budget_pkr = float(trip_request.get("budget_pkr", 60000))
        travel_style = trip_request.get("travel_style", "Nature")
        interests = list(trip_request.get("interests", []))
        accommodation_pref = trip_request.get("accommodation_pref", "Mid-Range Hotel")
        transport_pref = trip_request.get("transport_pref", "Private Car / Coach")
        additional_requirements = trip_request.get("additional_requirements", "")
        algorithm = trip_request.get("algorithm", "astar")

        if self._contains_international_destination(f"{origin} {destination}"):
            return {
                "success": False,
                "error": "PakTrip AI only plans trips within Pakistan. International destinations are not supported.",
            }

        tool_trace: List[Dict[str, Any]] = []

        places_res = search_tourist_places(destination, interests=interests, limit=10)
        tool_trace.append({"step": 1, "tool": "search_tourist_places", "arguments": {"destination": destination, "interests": interests}, "result": places_res})
        if not places_res.get("found"):
            return {"success": False, "error": places_res.get("message", "Destination not supported."), "tool_trace": tool_trace}

        route_res = find_pakistan_route(origin, destination, algorithm=algorithm, compare_both=True)
        tool_trace.append({"step": 2, "tool": "find_pakistan_route", "arguments": {"origin": origin, "destination": destination, "algorithm": algorithm}, "result": route_res})

        budget_res = calculate_trip_budget(
            origin=origin,
            destination=places_res["destination"],
            num_days=num_days,
            num_travelers=num_travelers,
            budget_pkr=budget_pkr,
            travel_style=travel_style,
            accommodation_pref=accommodation_pref,
            transport_pref=transport_pref,
            attractions=places_res.get("attractions"),
        )
        tool_trace.append({"step": 3, "tool": "calculate_trip_budget", "arguments": {"origin": origin, "destination": destination, "num_days": num_days, "num_travelers": num_travelers, "budget_pkr": budget_pkr}, "result": budget_res})

        weather_res = get_destination_weather(places_res["destination"], start_date=start_date, end_date=end_date)
        tool_trace.append({"step": 4, "tool": "get_destination_weather", "arguments": {"destination": places_res["destination"], "start_date": start_date, "end_date": end_date}, "result": weather_res})

        itinerary_res = build_day_by_day_itinerary(
            origin=origin,
            destination=places_res["destination"],
            num_days=num_days,
            num_travelers=num_travelers,
            budget_pkr=budget_pkr,
            travel_style=travel_style,
            interests=interests,
            budget_summary=budget_res,
        )
        tool_trace.append({"step": 5, "tool": "build_day_by_day_itinerary", "arguments": {"origin": origin, "destination": places_res["destination"], "num_days": num_days}, "result": itinerary_res})

        map_payload = prepare_map_payload(
            destinations=[self.places_service.get_destination(places_res["destination"])],
            route_coords=route_res.get("coordinates"),
            itinerary_days=itinerary_res.get("itinerary_days"),
        )
        tool_trace.append({"step": 6, "tool": "prepare_map_payload", "arguments": {"destination": places_res["destination"]}, "result": map_payload})

        trip_package = {
            "success": True,
            "title": f"{num_days}-Day {places_res['destination']} {travel_style} Trip",
            "origin": route_res.get("origin") or origin,
            "destination": places_res["destination"],
            "region": places_res["region"],
            "start_date": start_date,
            "end_date": end_date,
            "num_days": num_days,
            "num_travelers": num_travelers,
            "budget_pkr": budget_pkr,
            "estimated_total_pkr": budget_res["estimated_total_pkr"],
            "travel_style": travel_style,
            "interests": interests,
            "accommodation_pref": accommodation_pref,
            "transport_pref": transport_pref,
            "additional_requirements": additional_requirements,
            "notes": additional_requirements,
            "budget_breakdown": budget_res,
            "route_info": route_res,
            "weather_info": weather_res,
            "places_info": places_res,
            "itinerary_days": itinerary_res["itinerary_days"],
            "map_payload": map_payload,
            "tool_trace": tool_trace,
        }
        self.active_trip = trip_package
        return trip_package

    # ------------------------------------------------------------------
    # CONVERSATIONAL AGENT LOOP
    # ------------------------------------------------------------------
    def handle_message(self, user_message: str) -> Dict[str, Any]:
        """
        Process a natural-language user message, invoke tools via Gemini or
        deterministic local orchestrator, update active trip context, and log to SQLite.
        """
        clean_msg = (user_message or "").strip()
        if not clean_msg:
            return {
                "reply": "Please enter a travel question or trip request for Pakistan.",
                "tool_trace": [],
                "provider": "Validation",
                "active_trip": self.active_trip,
            }

        self.memory.append_message("user", clean_msg)

        # Hard Pakistan-only guardrail before tool execution
        if self._contains_international_destination(clean_msg):
            refusal = (
                "I am **PakTrip AI**, specialized **exclusively for domestic travel inside Pakistan**. "
                "I cannot plan international trips or foreign destinations.\n\n"
                "If you'd like, I can plan a similar experience inside Pakistan—for example:\n"
                "- Alpine mountains & lakes: **Hunza, Skardu, Fairy Meadows, Swat, Naran**\n"
                "- Coastal & cliffs: **Gwadar, Karachi**\n"
                "- Heritage & food: **Lahore, Islamabad, Multan, Peshawar, Chitral**"
            )
            self.memory.append_message("assistant", refusal)
            return {
                "reply": refusal,
                "tool_trace": [],
                "provider": "Pakistan Scope Guardrail",
                "active_trip": self.active_trip,
            }

        # Context-enriched message if an active trip is loaded
        context_prefix = ""
        if self.active_trip:
            context_prefix = (
                f"[ACTIVE TRIP CONTEXT: origin={self.active_trip.get('origin')}, "
                f"destination={self.active_trip.get('destination')}, "
                f"days={self.active_trip.get('num_days')}, "
                f"travelers={self.active_trip.get('num_travelers')}, "
                f"budget_pkr={self.active_trip.get('budget_pkr')}, "
                f"style={self.active_trip.get('travel_style')}, "
                f"accommodation={self.active_trip.get('accommodation_pref')}, "
                f"transport={self.active_trip.get('transport_pref')}]\n\n"
            )

        # Path A: Live Gemini API Function Calling Loop
        if self.ai_provider.is_available():
            history = self.memory.get_history(limit=12)
            ai_res = self.ai_provider.run_tool_loop(
                system_prompt=SYSTEM_PROMPT,
                user_message=context_prefix + clean_msg,
                history=history[:-1],  # exclude current user message already added
                tool_declarations=TOOL_DECLARATIONS,
                tool_executor=self._execute_tool,
            )
            if ai_res.get("success") and ai_res.get("text"):
                self.memory.append_message(
                    "assistant",
                    ai_res["text"],
                    tool_calls=ai_res.get("tool_trace", []),
                )
                return {
                    "reply": ai_res["text"],
                    "tool_trace": ai_res.get("tool_trace", []),
                    "provider": ai_res.get("provider", "Gemini"),
                    "active_trip": self.active_trip,
                }

        # Path B: Transparent Local Tool-Orchestrator Fallback (works offline / without Gemini key)
        local_res = self._run_local_agent_loop(clean_msg)
        self.memory.append_message(
            "assistant",
            local_res["reply"],
            tool_calls=local_res.get("tool_trace", []),
        )
        return local_res

    def _execute_tool(self, tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """Actual tool dispatcher invoked by Gemini function calls and local orchestrator."""
        if tool_name == "search_tourist_places":
            res = search_tourist_places(
                destination=args.get("destination", ""),
                interests=args.get("interests"),
                limit=int(args.get("limit", 8)),
            )
            if res.get("found") and self.active_trip:
                self.active_trip["places_info"] = res
            return res

        if tool_name == "find_pakistan_route":
            res = find_pakistan_route(
                origin=args.get("origin", "Islamabad"),
                destination=args.get("destination", "Hunza"),
                algorithm=args.get("algorithm", "astar"),
                compare_both=bool(args.get("compare_both", False)),
            )
            if res.get("found") and self.active_trip:
                self.active_trip["route_info"] = res
            return res

        if tool_name == "calculate_trip_budget":
            res = calculate_trip_budget(
                origin=args.get("origin", "Islamabad"),
                destination=args.get("destination", "Hunza"),
                num_days=int(args.get("num_days", 4)),
                num_travelers=int(args.get("num_travelers", 2)),
                budget_pkr=float(args.get("budget_pkr", 60000)),
                travel_style=args.get("travel_style", "Nature"),
                accommodation_pref=args.get("accommodation_pref", "Mid-Range Hotel"),
                transport_pref=args.get("transport_pref", "Private Car / Coach"),
            )
            self._ensure_active_trip_scaffold(args)
            self.active_trip["budget_breakdown"] = res
            self.active_trip["estimated_total_pkr"] = res["estimated_total_pkr"]
            return res

        if tool_name == "get_destination_weather":
            res = get_destination_weather(
                destination=args.get("destination", ""),
                start_date=args.get("start_date"),
                end_date=args.get("end_date"),
            )
            if self.active_trip:
                self.active_trip["weather_info"] = res
            return res

        if tool_name == "build_day_by_day_itinerary":
            budget_ctx = (
                self.active_trip.get("budget_breakdown")
                if self.active_trip
                else None
            )
            res = build_day_by_day_itinerary(
                origin=args.get("origin", "Islamabad"),
                destination=args.get("destination", "Hunza"),
                num_days=int(args.get("num_days", 4)),
                num_travelers=int(args.get("num_travelers", 2)),
                budget_pkr=float(args.get("budget_pkr", 60000)),
                travel_style=args.get("travel_style", "Nature"),
                interests=args.get("interests"),
                budget_summary=budget_ctx,
            )
            if res.get("success"):
                self._ensure_active_trip_scaffold(args)
                self.active_trip["itinerary_days"] = res["itinerary_days"]
                self.active_trip["route_info"] = res.get("route", self.active_trip.get("route_info", {}))
            return res

        if tool_name == "list_trips_from_memory":
            return list_trips_from_memory(db=self.db)

        if tool_name == "save_current_trip":
            if not self.active_trip:
                return {"saved": False, "message": "There is no active trip to save yet."}
            payload = dict(self.active_trip)
            if args.get("title"):
                payload["title"] = args["title"]
            return save_trip_to_memory(payload, db=self.db)

        return {"error": f"Unknown tool '{tool_name}'"}

    def _ensure_active_trip_scaffold(self, args: Dict[str, Any]) -> None:
        if self.active_trip is None:
            sd = date.today() + timedelta(days=7)
            days = max(1, int(args.get("num_days", 4)))
            ed = sd + timedelta(days=days - 1)
            self.active_trip = {
                "success": True,
                "title": f"{days}-Day {args.get('destination', 'Pakistan')} Trip",
                "origin": args.get("origin", "Islamabad"),
                "destination": args.get("destination", "Hunza"),
                "region": "Pakistan",
                "start_date": sd.isoformat(),
                "end_date": ed.isoformat(),
                "num_days": days,
                "num_travelers": int(args.get("num_travelers", 2)),
                "budget_pkr": float(args.get("budget_pkr", 60000)),
                "estimated_total_pkr": 0.0,
                "travel_style": args.get("travel_style", "Nature"),
                "interests": args.get("interests", ["Nature"]),
                "accommodation_pref": args.get("accommodation_pref", "Mid-Range Hotel"),
                "transport_pref": args.get("transport_pref", "Private Car / Coach"),
                "additional_requirements": "",
                "itinerary_days": [],
                "budget_breakdown": {},
                "route_info": {},
                "weather_info": {},
            }

    # ------------------------------------------------------------------
    # LOCAL TOOL-ORCHESTRATOR FALLBACK (OFFLINE / NO GEMINI KEY)
    # ------------------------------------------------------------------
    def _run_local_agent_loop(self, message: str) -> Dict[str, Any]:
        """
        Parses travel intent from the user message + active trip context,
        selects and runs the actual Python tools, and builds an honest response.
        """
        lower = message.lower()
        tool_trace: List[Dict[str, Any]] = []

        # Check saved-trips list intent
        if any(p in lower for p in ("my saved trips", "list saved trips", "show saved trips")):
            res = self._execute_tool("list_trips_from_memory", {})
            tool_trace.append({"step": 1, "tool": "list_trips_from_memory", "arguments": {}, "result": res})
            if res["count"] == 0:
                reply = "You currently have **0 saved trips** in the database. Plan a trip and click **Save Trip** or ask me to save it!"
            else:
                lines = [f"Found **{res['count']} saved trip(s)** in SQLite:"]
                for t in res["trips"][:8]:
                    lines.append(
                        f"- **#{t['id']} {t['title']}** ({t['origin']} -> {t['destination']}, "
                        f"{t['num_days']} days, Budget PKR {t['budget_pkr']:,.0f})"
                    )
                reply = "\n".join(lines)
            return {
                "reply": reply,
                "tool_trace": tool_trace,
                "provider": "Local Tool-Orchestrator (Offline Fallback)",
                "active_trip": self.active_trip,
            }

        # Check save-trip intent
        if "save" in lower and "trip" in lower and self.active_trip:
            res = self._execute_tool("save_current_trip", {})
            tool_trace.append({"step": 1, "tool": "save_current_trip", "arguments": {}, "result": res})
            return {
                "reply": res.get("message", "Trip saved."),
                "tool_trace": tool_trace,
                "provider": "Local Tool-Orchestrator (Offline Fallback)",
                "active_trip": self.active_trip,
            }

        # Extract parameters from message + active trip defaults
        parsed = self._extract_trip_slots(message)

        # Route-only query
        is_route_only = any(w in lower for w in ("route", "dijkstra", "a*", "astar", "distance", "shortest path")) and not any(
            w in lower for w in ("plan", "itinerary", "trip", "days", "day", "budget", "cheaper")
        )
        if is_route_only and parsed.get("origin") and parsed.get("destination"):
            algo = "dijkstra" if "dijkstra" in lower else "astar"
            compare = "compare" in lower or ("dijkstra" in lower and ("a*" in lower or "astar" in lower))
            r_args = {
                "origin": parsed["origin"],
                "destination": parsed["destination"],
                "algorithm": algo,
                "compare_both": compare,
            }
            r_res = self._execute_tool("find_pakistan_route", r_args)
            tool_trace.append({"step": 1, "tool": "find_pakistan_route", "arguments": r_args, "result": r_res})
            if not r_res.get("found"):
                reply = r_res.get("message", "Could not calculate route.")
            else:
                reply = (
                    f"### Route Result ({r_res['algorithm']})\n"
                    f"- **Path:** {' -> '.join(r_res['path'])}\n"
                    f"- **Sample Graph Distance:** {r_res['total_distance_km']} km *(approximate sample graph)*\n"
                    f"- **Nodes Visited:** {r_res['nodes_visited']} | **Execution Time:** {r_res['execution_time_ms']} ms\n"
                )
                if r_res.get("comparison"):
                    reply += f"\n**Comparison Note:** {r_res['comparison']['observation']}"
            return {
                "reply": reply,
                "tool_trace": tool_trace,
                "provider": "Local Tool-Orchestrator (Offline Fallback)",
                "active_trip": self.active_trip,
            }

        # Full planning or modification workflow
        if parsed.get("destination"):
            plan = self.plan_trip(parsed)
            if not plan.get("success"):
                return {
                    "reply": plan.get("error", "Could not build trip plan."),
                    "tool_trace": plan.get("tool_trace", []),
                    "provider": "Local Tool-Orchestrator (Offline Fallback)",
                    "active_trip": self.active_trip,
                }
            tool_trace = plan.get("tool_trace", [])
            b = plan["budget_breakdown"]
            r = plan["route_info"]
            w = plan["weather_info"]

            budget_status_str = (
                f"Exceeds budget by PKR {b['exceeded_by_pkr']:,.0f}"
                if b["budget_exceeded"]
                else f"Within budget (PKR {b['budget_remaining_pkr']:,.0f} remaining)"
            )

            lines = [
                f"### {plan['title']} ({plan['origin']} -> {plan['destination']})",
                "*Mode: Local Tool-Orchestrator (configure `GEMINI_API_KEY` in `.env` for live Gemini reasoning)*",
                "",
                f"- **Travelers:** {plan['num_travelers']} | **Duration:** {plan['num_days']} day(s) | **Style:** {plan['travel_style']}",
                f"- **Route ({r.get('algorithm', 'A*')}):** {' -> '.join(r.get('path', []))} (**{r.get('total_distance_km', 'N/A')} km** sample graph distance)",
                f"- **Estimated Total:** **PKR {b['estimated_total_pkr']:,.0f}** (PKR {b['per_person_pkr']:,.0f}/person) vs Budget **PKR {plan['budget_pkr']:,.0f}**",
                f"  - Transport: PKR {b['breakdown']['Transportation']:,.0f} | Stay: PKR {b['breakdown']['Accommodation']:,.0f} | Food: PKR {b['breakdown']['Food']:,.0f} | Activities: PKR {b['breakdown']['Activities']:,.0f} | Other: PKR {b['breakdown']['Other']:,.0f}",
                f"- **Budget Status:** {budget_status_str}",
                f"- **Weather:** {w.get('source')}: {w.get('message')}",
                "",
                "#### Day-by-Day Itinerary",
            ]
            for d in plan["itinerary_days"]:
                spots = ", ".join(loc["place_name"] for loc in d.get("locations", []))
                lines.append(f"- **{d['title']}**: {d['summary']} (*Stops: {spots}*)")

            if b["budget_exceeded"]:
                lines.append("")
                lines.append("#### Budget Optimization Suggestions")
                for sug in b.get("cost_saving_suggestions", []):
                    lines.append(f"- {sug}")

            lines.append("")
            lines.append("_Note: All costs are estimated sample rates in PKR, not live hotel or ticket prices._")
            return {
                "reply": "\n".join(lines),
                "tool_trace": tool_trace,
                "provider": "Local Tool-Orchestrator (Offline Fallback)",
                "active_trip": self.active_trip,
            }

        # General Pakistan travel advice fallback
        all_names = ", ".join(self.places_service.list_destination_names()[:12])
        return {
            "reply": (
                "I can help you plan or modify any trip inside **Pakistan**! Try asking something like:\n"
                '- *"Plan a 4-day trip to Swat for 3 people with a budget of Rs. 60,000 from Lahore. We like nature and adventure."*\n'
                '- *"Make it more affordable"* or *"Change duration to 5 days"* (when a trip is active)\n'
                '- *"Find the shortest route from Islamabad to Skardu using A*"*\n\n'
                f"Supported Pakistan destinations include: **{all_names}** and more."
            ),
            "tool_trace": [],
            "provider": "Local Tool-Orchestrator (Offline Fallback)",
            "active_trip": self.active_trip,
        }

    def _extract_trip_slots(self, message: str) -> Dict[str, Any]:
        """Extract origin, destination, days, travelers, budget, style, and interests from text + active trip."""
        lower = message.lower()
        base = dict(self.active_trip) if self.active_trip else {}

        known_places = sorted(
            set(self.places_service.list_destination_names())
            | {"Abbottabad", "Mansehra", "Muzaffarabad", "Hyderabad", "Sukkur", "Bahawalpur", "Faisalabad"},
            key=len,
            reverse=True,
        )

        # Look for "from <X>" and "to <Y>"
        origin = base.get("origin", "Islamabad")
        destination = base.get("destination")

        from_match = re.search(r"\bfrom\s+([A-Za-z\s]{3,25}?)(?:\s+(?:to|for|with|on|in|,|\.)|$)", message, re.IGNORECASE)
        if from_match:
            cand = from_match.group(1).strip()
            for p in known_places:
                if p.lower() in cand.lower():
                    origin = p
                    break

        to_match = re.search(r"\bto\s+([A-Za-z\s]{3,25}?)(?:\s+(?:from|for|with|on|in|,|\.)|$)", message, re.IGNORECASE)
        if to_match:
            cand = to_match.group(1).strip()
            for p in known_places:
                if p.lower() in cand.lower():
                    destination = p
                    break

        # Fallback scan of mentioned destination names
        if not to_match or not destination:
            for p in known_places:
                if re.search(rf"\b{re.escape(p.lower())}\b", lower):
                    if p.lower() != origin.lower():
                        destination = p
                        break

        # Days
        num_days = int(base.get("num_days", 4))
        day_match = re.search(r"(\d+)\s*[-\s]?day", lower)
        if day_match:
            num_days = max(1, min(21, int(day_match.group(1))))
        elif "add" in lower and "day" in lower:
            num_days = min(21, num_days + 1)
        elif ("shorter" in lower or "reduce" in lower) and "day" in lower:
            num_days = max(1, num_days - 1)

        # Travelers
        num_travelers = int(base.get("num_travelers", 2))
        trav_match = re.search(r"(\d+)\s*(?:people|persons|travelers|travellers|guests|friends)", lower)
        if trav_match:
            num_travelers = max(1, min(30, int(trav_match.group(1))))

        # Budget in PKR
        budget_pkr = float(base.get("budget_pkr", 60000))
        bud_match = re.search(r"(?:rs\.?|pkr|budget(?:\s+of)?)\s*[:\-]?\s*([\d,]+)", lower)
        if bud_match:
            try:
                budget_pkr = float(bud_match.group(1).replace(",", ""))
            except ValueError:
                pass

        # Travel style & budget modifications
        travel_style = base.get("travel_style", "Nature")
        accommodation_pref = base.get("accommodation_pref", "Mid-Range Hotel")
        transport_pref = base.get("transport_pref", "Private Car / Coach")

        if any(w in lower for w in ("cheaper", "affordable", "low budget", "budget")):
            travel_style = "Budget"
            accommodation_pref = "Budget / Guesthouse"
            transport_pref = "Public Bus / Daewoo"
        elif "family" in lower:
            travel_style = "Family"
        elif "luxury" in lower:
            travel_style = "Luxury"
            accommodation_pref = "Luxury Resort"
        elif "adventure" in lower:
            travel_style = "Adventure"
        elif "relax" in lower:
            travel_style = "Relaxation"
        elif "cultur" in lower or "histor" in lower:
            travel_style = "Cultural"

        # Interests
        interest_catalog = [
            "Mountains", "Hiking", "Lakes", "Historical places", "Food",
            "Photography", "Wildlife", "Adventure", "Shopping", "Culture", "Nature",
        ]
        interests = [i for i in interest_catalog if i.lower() in lower]
        if not interests:
            interests = base.get("interests", ["Nature", "Mountains"])

        sd = base.get("start_date") or (date.today() + timedelta(days=7)).isoformat()
        ed = (date.fromisoformat(str(sd)) + timedelta(days=num_days - 1)).isoformat()

        return {
            "origin": origin,
            "destination": destination or base.get("destination") or "",
            "start_date": sd,
            "end_date": ed,
            "num_days": num_days,
            "num_travelers": num_travelers,
            "budget_pkr": budget_pkr,
            "travel_style": travel_style,
            "interests": interests,
            "accommodation_pref": accommodation_pref,
            "transport_pref": transport_pref,
        }

    @staticmethod
    def _contains_international_destination(text: str) -> bool:
        lower = text.lower()
        for kw in INTERNATIONAL_KEYWORDS:
            if re.search(rf"\b{re.escape(kw)}\b", lower):
                return True
        return False
