"""
All 8 Streamlit UI pages for PakTrip AI:
Home, Plan Your Trip, My Itinerary, Route Explorer, Explore Pakistan,
AI Travel Chat, My Trips, and About.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Dict, List, Tuple

import pandas as pd
import plotly.express as px
import streamlit as st

from agent.agent import PakTripAgent
from config import settings
from database.db import DatabaseManager
from services.places_service import PlacesService
from services.routing_service import RoutingService
from tools.map_tool import build_pakistan_map, build_route_map
from ui.components import (
    render_budget_charts,
    render_destination_card,
    render_folium_map,
    render_footer,
    render_kpi_card,
    svg_data_uri,
)

TRAVEL_STYLES = ["Adventure", "Family", "Relaxation", "Cultural", "Nature", "Budget", "Luxury"]
INTEREST_OPTIONS = [
    "Mountains", "Hiking", "Lakes", "Historical places", "Food",
    "Photography", "Wildlife", "Adventure", "Shopping", "Culture", "Nature",
]
ACCOMMODATION_OPTIONS = [
    "Budget / Guesthouse",
    "Mid-Range Hotel",
    "Luxury Resort",
    "Camping / Glamping",
]
TRANSPORT_OPTIONS = [
    "Public Bus / Daewoo",
    "Shared Coaster / Van",
    "Private Car / Coach",
    "4x4 Jeep (Mountain)",
    "Domestic Flight + Local",
]
POPULAR_HOME_DESTINATIONS = [
    "Hunza", "Gujranwala", "Skardu", "Swat",
    "Murree", "Naran", "Kaghan", "Chitral",
    "Gilgit", "Lahore", "Islamabad", "Karachi",
    "Gwadar", "Neelum Valley", "Ziarat", "Fairy Meadows",
]


def validate_trip_inputs(
    origin: str,
    destination: str,
    start_date: date,
    end_date: date,
    num_travelers: int,
    budget_pkr: float,
    interests: List[str],
    places_service: PlacesService,
    routing_service: RoutingService,
) -> Tuple[bool, List[str]]:
    """Validate all trip planning form fields and enforce Pakistan-only rules."""
    errors: List[str] = []

    if not origin or not origin.strip():
        errors.append("Please select or enter a starting location in Pakistan.")
    elif not routing_service.graph.resolve_node_name(origin) and not places_service.is_pakistani_destination(origin):
        errors.append(f"Starting location '{origin}' is not a supported Pakistani city/hub.")

    if not destination or not destination.strip():
        errors.append("Please select a destination in Pakistan.")
    elif not places_service.get_destination(destination):
        errors.append(
            f"Destination '{destination}' is outside our Pakistan destination catalog. "
            "International travel is not supported."
        )

    if origin and destination and origin.strip().lower() == destination.strip().lower():
        errors.append("Starting location and destination should be different cities/regions.")

    if end_date < start_date:
        errors.append("End date must be on or after the start date.")
    else:
        days = (end_date - start_date).days + 1
        if days > 30:
            errors.append("Please choose a trip duration of 30 days or fewer.")

    if num_travelers < 1 or num_travelers > 30:
        errors.append("Number of travelers must be between 1 and 30.")

    if budget_pkr < 2000:
        errors.append("Budget must be at least PKR 2,000.")

    if not interests:
        errors.append("Please select at least one travel interest.")

    return len(errors) == 0, errors


def _navigate_to(page_name: str) -> None:
    st.session_state["current_page"] = page_name
    st.session_state["nav_radio"] = page_name
    st.rerun()


# ======================================================================
# PAGE 1: HOME
# ======================================================================
def _render_home(places_service: PlacesService) -> None:
    hero_uri = svg_data_uri("hero_pakistan.svg")
    hero_img_html = (
        f'<img src="{hero_uri}" style="width:100%; max-height:210px; object-fit:cover; border-radius:14px; margin-bottom:18px;" alt="Pakistan Landscapes"/>'
        if hero_uri
        else ""
    )

    st.markdown(
        f"""
        <div class="pak-hero">
            {hero_img_html}
            <h1>Explore Pakistan, Plan Smarter.</h1>
            <p>
                PakTrip AI is an intelligent domestic travel planning agent built exclusively for Pakistan.
                Discover valleys, peaks, and heritage cities, compute optimal routes with Dijkstra &amp; A* Search,
                estimate realistic PKR budgets, and tailor day-by-day itineraries with AI tool calling.
            </p>
            <div class="pak-pill-row">
                <span class="pak-pill">100% Pakistan Domestic Focus</span>
                <span class="pak-pill">Dijkstra &amp; A* Route Search</span>
                <span class="pak-pill">AI Agent Tool Calling</span>
                <span class="pak-pill">Interactive Folium Maps</span>
                <span class="pak-pill">SQLite Trip Memory</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, cta3 = st.columns([1.2, 1.2, 2.6])
    with cta1:
        if st.button("Start Planning", type="primary", width="stretch"):
            _navigate_to("Plan Your Trip")
    with cta2:
        if st.button("Explore Pakistan Map", width="stretch"):
            _navigate_to("Explore Pakistan")

    # Features Overview
    st.markdown('<div class="pak-section-title">Platform Capabilities</div>', unsafe_allow_html=True)
    st.markdown('<div class="pak-section-sub">A full-stack AI travel engineering architecture combining search algorithms, APIs, and agent reasoning.</div>', unsafe_allow_html=True)

    f1, f2, f3, f4 = st.columns(4)
    features = [
        ("AI Travel Agent", "Goal-oriented tool-calling loop with Gemini API and local orchestrator fallback to search places, budget, weather, and itineraries."),
        ("Graph Search Engine", "Compare Dijkstra's Algorithm and A* Search (Haversine heuristic) on Pakistan's road network graph with full efficiency metrics."),
        ("Smart PKR Budgeting", "Estimates transport, stays, meals, and activities per person and group, flagging deficits with cost-saving alternatives."),
        ("Interactive Maps & DB", "Visualize destinations and computed routes on OpenStreetMap via Folium, and save itineraries persistently in SQLite."),
    ]
    for col, (title, body) in zip((f1, f2, f3, f4), features):
        with col:
            st.markdown(
                f"""
                <div class="pak-card" style="min-height:175px;">
                    <div style="font-weight:800; color:#0B1F3A; font-size:1.02rem; margin-bottom:8px;">{title}</div>
                    <div style="font-size:0.86rem; color:#475569; line-height:1.5;">{body}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # How It Works
    st.markdown('<div class="pak-section-title">How PakTrip AI Works</div>', unsafe_allow_html=True)
    h1, h2, h3, h4 = st.columns(4)
    steps = [
        ("1. Set Preferences", "Choose your Pakistani origin, destination, dates, travelers, PKR budget, travel style, and interests."),
        ("2. Agent Runs Tools", "The AI agent invokes tourist search, route graph search, weather lookup, and budget calculators."),
        ("3. Inspect & Compare", "Review your day-by-day schedule, budget charts, interactive map, and Dijkstra vs A* comparison."),
        ("4. Chat & Save", "Refine your itinerary conversationally in AI Travel Chat and store it in My Trips via SQLite."),
    ]
    for col, (title, body) in zip((h1, h2, h3, h4), steps):
        with col:
            st.markdown(
                f"""
                <div class="pak-kpi" style="min-height:140px;">
                    <div class="pak-kpi-label">{title}</div>
                    <div style="font-size:0.85rem; color:#334155; margin-top:8px; line-height:1.45;">{body}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Popular Destinations (2-column balanced sequence with subtle right-column stagger)
    st.markdown('<div class="pak-section-title" style="margin-top:1rem;">Popular Pakistani Destinations</div>', unsafe_allow_html=True)
    st.markdown('<div class="pak-section-sub">Select any destination to pre-fill the Trip Planner and generate a tailored itinerary.</div>', unsafe_allow_html=True)

    all_dests = {d["name"]: d for d in places_service.list_all_destinations()}
    popular = [all_dests[name] for name in POPULAR_HOME_DESTINATIONS if name in all_dests]

    for row_start in range(0, len(popular), 2):
        cols = st.columns(2, gap="large")
        for idx, dest in enumerate(popular[row_start : row_start + 2]):
            with cols[idx]:
                if render_destination_card(dest, key_prefix="home", staggered=(idx == 1)):
                    st.session_state["prefill_destination"] = dest["name"]
                    _navigate_to("Plan Your Trip")

    st.caption("*All displayed daily costs are estimated sample PKR rates for academic planning purposes, not live hotel quotes.")

    # About summary card
    st.markdown(
        """
        <div class="pak-card" style="margin-top:1rem;">
            <div style="font-weight:800; color:#0B1F3A; font-size:1.08rem; margin-bottom:6px;">About PakTrip AI</div>
            <div style="font-size:0.9rem; color:#475569; line-height:1.55;">
                Designed as a BS Information Technology Artificial Intelligence capstone project, PakTrip AI demonstrates
                practical AI agent design (PEAS modeling, tool-calling loops, persistent memory) alongside classical
                graph search algorithms (Dijkstra &amp; A*) applied to Pakistan's tourism geography.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_footer()


# ======================================================================
# PAGE 2: PLAN YOUR TRIP
# ======================================================================
def _render_plan_trip(
    agent: PakTripAgent,
    places_service: PlacesService,
    routing_service: RoutingService,
) -> None:
    st.markdown('<div class="pak-section-title">Plan Your Pakistan Trip</div>', unsafe_allow_html=True)
    st.markdown('<div class="pak-section-sub">Enter your preferences below. PakTrip AI validates all inputs and orchestrates its tools to build your itinerary.</div>', unsafe_allow_html=True)

    graph_cities = routing_service.list_locations()
    dest_names = places_service.list_destination_names()

    default_dest = st.session_state.get("prefill_destination", "Hunza")
    if default_dest not in dest_names:
        default_dest = dest_names[0]

    default_origin = "Islamabad" if "Islamabad" in graph_cities else graph_cities[0]

    with st.form("trip_planner_form"):
        c1, c2 = st.columns(2)
        with c1:
            origin = st.selectbox(
                "Starting Location (Pakistan)",
                options=graph_cities,
                index=graph_cities.index(default_origin),
            )
            start_date = st.date_input("Start Date", value=date.today() + timedelta(days=7))
            num_travelers = st.number_input("Number of Travelers", min_value=1, max_value=30, value=2, step=1)
            travel_style = st.selectbox("Travel Style", options=TRAVEL_STYLES, index=4)
            accommodation_pref = st.selectbox("Accommodation Preference", options=ACCOMMODATION_OPTIONS, index=1)

        with c2:
            destination = st.selectbox(
                "Destination (Pakistan Only)",
                options=dest_names,
                index=dest_names.index(default_dest),
            )
            end_date = st.date_input("End Date", value=date.today() + timedelta(days=10))
            budget_pkr = st.number_input(
                "Total Group Budget (PKR)", min_value=2000, max_value=5000000, value=60000, step=5000
            )
            transport_pref = st.selectbox("Transportation Preference", options=TRANSPORT_OPTIONS, index=2)
            algorithm_choice = st.selectbox(
                "Route Search Algorithm",
                options=["astar", "dijkstra"],
                format_func=lambda x: "A* Search (Haversine Heuristic)" if x == "astar" else "Dijkstra's Algorithm",
            )

        interests = st.multiselect(
            "Interests",
            options=INTEREST_OPTIONS,
            default=["Mountains", "Nature", "Photography"],
        )
        additional_req = st.text_area(
            "Additional Requirements (Optional)",
            placeholder="e.g., Prefer kid-friendly stops, vegetarian food options, early morning photography...",
        )

        # Live trip-days preview inside form
        preview_days = (end_date - start_date).days + 1 if end_date >= start_date else 0
        st.info(f"Calculated Trip Duration: **{preview_days} day(s)** | Scope: **Domestic Pakistan Only**")

        submitted = st.form_submit_button("Generate My Trip", type="primary", width="stretch")

    if submitted:
        is_valid, errors = validate_trip_inputs(
            origin=origin,
            destination=destination,
            start_date=start_date,
            end_date=end_date,
            num_travelers=int(num_travelers),
            budget_pkr=float(budget_pkr),
            interests=interests,
            places_service=places_service,
            routing_service=routing_service,
        )
        if not is_valid:
            for err in errors:
                st.error(err)
            return

        num_days = (end_date - start_date).days + 1
        with st.spinner("PakTrip AI Agent is running places search, route search, budget, weather, and itinerary tools..."):
            trip_package = agent.plan_trip(
                {
                    "origin": origin,
                    "destination": destination,
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "num_days": num_days,
                    "num_travelers": int(num_travelers),
                    "budget_pkr": float(budget_pkr),
                    "travel_style": travel_style,
                    "interests": interests,
                    "accommodation_pref": accommodation_pref,
                    "transport_pref": transport_pref,
                    "additional_requirements": additional_req,
                    "algorithm": algorithm_choice,
                }
            )

        if not trip_package.get("success"):
            st.error(trip_package.get("error", "Unable to generate trip."))
            return

        st.session_state["active_trip"] = trip_package
        st.success("Trip generated! Redirecting to My Itinerary...")
        _navigate_to("My Itinerary")


# ======================================================================
# PAGE 3: MY ITINERARY
# ======================================================================
def _render_my_itinerary(db: DatabaseManager, places_service: PlacesService) -> None:
    trip = st.session_state.get("active_trip")
    if not trip:
        st.markdown('<div class="pak-section-title">My Itinerary</div>', unsafe_allow_html=True)
        st.info("No active itinerary yet. Plan a trip or open a saved trip from My Trips.")
        if st.button("Go to Plan Your Trip", type="primary"):
            _navigate_to("Plan Your Trip")
        return

    budget = trip.get("budget_breakdown", {})
    route = trip.get("route_info", {})
    weather = trip.get("weather_info", {})

    st.markdown(f'<div class="pak-section-title">{trip.get("title", "My Pakistan Itinerary")}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="pak-section-sub">{trip["origin"]} &rarr; {trip["destination"]} &bull; '
        f'{trip["start_date"]} to {trip["end_date"]} ({trip["num_days"]} days, {trip["num_travelers"]} traveler(s))</div>',
        unsafe_allow_html=True,
    )

    # KPI Row
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Sample Route Distance",
            f"{route.get('total_distance_km', 'N/A')} km",
            f"Via {route.get('algorithm', 'A*')} (approx. graph)",
        )
    with k2:
        render_kpi_card(
            "Estimated Group Total*",
            f"PKR {budget.get('estimated_total_pkr', 0):,.0f}",
            f"PKR {budget.get('per_person_pkr', 0):,.0f} per person",
        )
    with k3:
        render_kpi_card(
            "Your Budget",
            f"PKR {trip.get('budget_pkr', 0):,.0f}",
            f"Style: {trip.get('travel_style', 'Nature')}",
        )
    with k4:
        exceeded = budget.get("budget_exceeded", False)
        status_val = "Over Budget" if exceeded else "Within Budget"
        sub = (
            f"By PKR {budget.get('exceeded_by_pkr', 0):,.0f}"
            if exceeded
            else f"Buffer: PKR {budget.get('budget_remaining_pkr', 0):,.0f}"
        )
        render_kpi_card("Budget Check", status_val, sub)

    # Action bar
    act1, act2, act3 = st.columns([1.2, 1.2, 2.6])
    with act1:
        if st.button("Save Trip to My Trips", type="primary", width="stretch"):
            saved_id = db.create_trip(trip)
            st.success(f"Saved to SQLite database (Trip ID #{saved_id})!")
    with act2:
        if st.button("Modify in AI Chat", width="stretch"):
            _navigate_to("AI Travel Chat")

    st.markdown("---")
    tab_itin, tab_budget, tab_map, tab_weather, tab_trace = st.tabs(
        ["Day-by-Day Itinerary", "Budget Planner", "Trip Map", "Weather Outlook", "Agent Tool Trace"]
    )

    with tab_itin:
        for day in trip.get("itinerary_days", []):
            with st.expander(f"{day['title']}  —  Est. PKR {day.get('estimated_day_cost_pkr', 0):,.0f}*", expanded=True):
                st.write(day.get("summary", ""))
                for loc in day.get("locations", []):
                    st.markdown(
                        f"- **{loc.get('time_slot', 'Stop')} — {loc.get('place_name')}** "
                        f"*({loc.get('category', 'Sightseeing')})*: {loc.get('notes', '')}"
                    )

    with tab_budget:
        if budget:
            if budget.get("budget_exceeded"):
                st.warning(
                    f"Estimated cost (PKR {budget['estimated_total_pkr']:,.0f}) exceeds your budget "
                    f"by PKR {budget['exceeded_by_pkr']:,.0f}."
                )
            else:
                st.success(
                    f"Estimated cost fits within your PKR {trip['budget_pkr']:,.0f} budget "
                    f"(remaining buffer: PKR {budget.get('budget_remaining_pkr', 0):,.0f})."
                )
            render_budget_charts(budget)
            st.markdown("**Recommendations & Adjustments:**")
            for tip in budget.get("cost_saving_suggestions", []):
                st.markdown(f"- {tip}")
            st.caption(f"*{budget.get('price_disclaimer', 'Estimated sample PKR prices; not live quotes.')}")

    with tab_map:
        dest_obj = places_service.get_destination(trip["destination"])
        dest_list = [dest_obj] if dest_obj else places_service.list_all_destinations()
        fmap = build_pakistan_map(
            destinations=dest_list,
            selected_destination=trip["destination"],
            itinerary_days=trip.get("itinerary_days"),
            route_coords=route.get("coordinates"),
            zoom_start=6,
        )
        render_folium_map(fmap, height=460)
        if route.get("path"):
            st.info(f"**Route Path ({route.get('algorithm')}):** {' -> '.join(route['path'])}")

    with tab_weather:
        if weather.get("is_live"):
            st.success(f"Source: {weather.get('source')} — {weather.get('message')}")
            df_w = pd.DataFrame(weather.get("daily_forecasts", []))
            if not df_w.empty:
                st.dataframe(df_w, width="stretch", hide_index=True)
        else:
            st.warning(f"Source: {weather.get('source', 'Unavailable')} — {weather.get('message', 'Weather API unavailable.')}")
        if weather.get("seasonal_note"):
            st.info(weather["seasonal_note"])

    with tab_trace:
        trace = trip.get("tool_trace", [])
        if not trace:
            st.info("No tool trace recorded for this loaded trip.")
        else:
            for item in trace:
                with st.expander(f"Step {item.get('step')}: {item.get('tool')}"):
                    st.json({"arguments": item.get("arguments"), "result_keys": list(item.get("result", {}).keys())})


# ======================================================================
# PAGE 4: ROUTE EXPLORER
# ======================================================================
def compute_route_explorer_state(
    routing_service: RoutingService,
    origin: str,
    destination: str,
    mode: str,
    use_osrm: bool = False,
) -> Dict[str, Any]:
    """Compute and return a serializable Route Explorer result payload for session_state."""
    same_node = origin == destination
    external_info = None
    external_poly = None

    if use_osrm and not same_node:
        ext = routing_service.fetch_external_driving_route(origin, destination)
        external_info = ext
        if ext.get("available"):
            external_poly = ext.get("polyline")

    payload: Dict[str, Any] = {
        "origin": origin,
        "destination": destination,
        "mode": mode,
        "use_osrm": use_osrm,
        "same_node": same_node,
        "external_info": external_info,
        "external_poly": external_poly,
    }

    if mode == "Compare Both":
        payload["comparison"] = routing_service.compare_route_algorithms(origin, destination)
    else:
        algo_key = "dijkstra" if "Dijkstra" in mode else "astar"
        payload["algo_key"] = algo_key
        payload["single_result"] = routing_service.calculate_graph_route(
            origin, destination, algorithm=algo_key
        )

    return payload


def _render_route_explorer(routing_service: RoutingService) -> None:
    st.markdown('<div class="pak-section-title">Route Explorer &amp; AI Search Algorithms</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="pak-section-sub">Run Dijkstra\'s Algorithm and A* Search (with Haversine heuristic) on Pakistan\'s sample road network graph.</div>',
        unsafe_allow_html=True,
    )

    nodes = routing_service.list_locations()
    mode_options = ["Compare Both", "Dijkstra's Algorithm", "A* Search"]

    # Non-widget persistent keys survive page switches and Streamlit reruns cleanly
    default_origin = st.session_state.get("route_saved_origin", "Lahore")
    if default_origin not in nodes:
        default_origin = "Lahore" if "Lahore" in nodes else nodes[0]
    default_dest = st.session_state.get("route_saved_destination", "Hunza")
    if default_dest not in nodes:
        default_dest = "Hunza" if "Hunza" in nodes else nodes[min(1, len(nodes) - 1)]
    default_mode = st.session_state.get("route_saved_mode", "Compare Both")
    if default_mode not in mode_options:
        default_mode = "Compare Both"
    default_osrm = bool(st.session_state.get("route_saved_use_osrm", False))

    with st.form("route_explorer_form", clear_on_submit=False):
        col1, col2, col3 = st.columns([1.2, 1.2, 1.3])
        with col1:
            origin = st.selectbox(
                "Starting Location",
                options=nodes,
                index=nodes.index(default_origin),
            )
        with col2:
            destination = st.selectbox(
                "Destination",
                options=nodes,
                index=nodes.index(default_dest),
            )
        with col3:
            mode = st.radio(
                "Algorithm Mode",
                options=mode_options,
                index=mode_options.index(default_mode),
                horizontal=True,
            )

        use_osrm = st.checkbox(
            "Also query OSRM public driving API (optional live road geometry if online)",
            value=default_osrm,
        )

        submitted = st.form_submit_button("Calculate Route", type="primary", width="stretch")

    if submitted:
        st.session_state["route_saved_origin"] = origin
        st.session_state["route_saved_destination"] = destination
        st.session_state["route_saved_mode"] = mode
        st.session_state["route_saved_use_osrm"] = use_osrm

        with st.spinner("Calculating optimal route..."):
            try:
                st.session_state["route_explorer_state"] = compute_route_explorer_state(
                    routing_service=routing_service,
                    origin=origin,
                    destination=destination,
                    mode=mode,
                    use_osrm=use_osrm,
                )
            except Exception as exc:
                st.session_state["route_explorer_state"] = {
                    "origin": origin,
                    "destination": destination,
                    "mode": mode,
                    "error": f"Route calculation failed: {exc}",
                }

    state = st.session_state.get("route_explorer_state")
    if state:
        _, clear_col = st.columns([4.2, 0.8])
        with clear_col:
            if st.button("Clear Route", key="clear_route_btn", width="stretch"):
                st.session_state.pop("route_explorer_state", None)
                st.rerun()

        if state.get("error"):
            st.error(state["error"])
            return

        if state.get("same_node"):
            st.warning("Origin and destination are the same node (0 km).")

        external_info = state.get("external_info")
        external_poly = state.get("external_poly")
        if external_info:
            if external_info.get("available"):
                st.info(f"**{external_info['source']}:** {external_info['message']}")
            else:
                st.warning(f"External OSRM fallback: {external_info.get('message')}")

        if state["mode"] == "Compare Both":
            comp = state["comparison"]
            d_res = comp["dijkstra"]
            a_res = comp["astar"]

            if not d_res.found and not a_res.found:
                st.error(d_res.message or "No route could be found between the selected locations.")
            else:
                m1, m2, m3, m4 = st.columns(4)
                with m1:
                    render_kpi_card(
                        "Sample Road Cost",
                        f"{a_res.total_distance_km} km" if a_res.found else "Unreachable",
                        "Approximate graph weights",
                    )
                with m2:
                    render_kpi_card("Dijkstra Nodes Visited", str(d_res.nodes_visited), f"{d_res.execution_time_ms} ms")
                with m3:
                    render_kpi_card("A* Nodes Visited", str(a_res.nodes_visited), f"{a_res.execution_time_ms} ms")
                with m4:
                    render_kpi_card(
                        "Path Hops",
                        str(max(0, len(a_res.path) - 1)),
                        f"Out of {comp['total_graph_nodes']} graph nodes",
                    )

                st.markdown("#### Algorithm Comparison Table")
                df_comp = pd.DataFrame(comp["metrics"])
                st.dataframe(df_comp, width="stretch", hide_index=True)

                st.info(f"**Analysis:** {comp['observation']}\n\n**Technical Note:** {comp['technical_note']}")

                fig = px.bar(
                    df_comp,
                    x="Algorithm",
                    y="Nodes Visited",
                    color="Algorithm",
                    text="Nodes Visited",
                    title="Nodes Settled / Visited Comparison (Same Graph & Endpoints)",
                    color_discrete_sequence=["#0B1F3A", "#10B981"],
                )
                fig.update_layout(
                    showlegend=False,
                    height=300,
                    plot_bgcolor="#FFFFFF",
                    paper_bgcolor="#FFFFFF",
                    font=dict(color="#0F172A"),
                )
                st.plotly_chart(fig, width="stretch", key="route_compare_bar_chart")

                fmap = build_route_map(
                    routing_service.graph.nodes,
                    dijkstra_path=d_res.path,
                    astar_path=a_res.path,
                    external_polyline=external_poly,
                    visited_nodes=d_res.visited_order,
                )
                render_folium_map(fmap, height=470)

                with st.expander("Visited Node Exploration Order & Segment Breakdown", expanded=True):
                    st.write("**Dijkstra Visited Order:**", " -> ".join(d_res.visited_order))
                    st.write("**A* Visited Order:**", " -> ".join(a_res.visited_order))
                    if a_res.segment_details:
                        st.dataframe(pd.DataFrame(a_res.segment_details), width="stretch", hide_index=True)
        else:
            algo_key = state["algo_key"]
            res = state["single_result"]
            if not res["found"]:
                st.error(res["message"])
            else:
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    render_kpi_card("Algorithm", res["algorithm"], "Sample Road Graph")
                with c2:
                    render_kpi_card("Route Cost*", f"{res['total_distance_km']} km", "Approx. graph distance")
                with c3:
                    render_kpi_card("Nodes Visited", str(res["nodes_visited"]), f"Expanded: {res['nodes_expanded']}")
                with c4:
                    render_kpi_card("Execution Time", f"{res['execution_time_ms']} ms", "In-memory graph")

                st.success(f"**Calculated Route:** {' -> '.join(res['path'])}")
                fmap = build_route_map(
                    routing_service.graph.nodes,
                    dijkstra_path=res["path"] if algo_key == "dijkstra" else None,
                    astar_path=res["path"] if algo_key == "astar" else None,
                    external_polyline=external_poly,
                    visited_nodes=res["visited_order"],
                )
                render_folium_map(fmap, height=470)

                with st.expander("Visited Node Exploration Order & Segment Breakdown", expanded=True):
                    st.write(f"**{res['algorithm']} Visited Order:**", " -> ".join(res["visited_order"]))
                    if res["segment_details"]:
                        st.dataframe(pd.DataFrame(res["segment_details"]), width="stretch", hide_index=True)

    st.caption("*Graph weights represent approximate sample road-network distances (km) in `data/sample_graph.json`, not real-time traffic or official highway telemetry.")


# ======================================================================
# PAGE 5: EXPLORE PAKISTAN
# ======================================================================
def _render_explore_pakistan(places_service: PlacesService, db: DatabaseManager) -> None:
    st.markdown('<div class="pak-section-title">Explore Pakistan Interactive Map</div>', unsafe_allow_html=True)
    st.markdown('<div class="pak-section-sub">Filter tourist destinations across Pakistan, inspect attractions, and bookmark favorites.</div>', unsafe_allow_html=True)

    all_dests = places_service.list_all_destinations()
    regions = ["All Regions"] + sorted({d["region"] for d in all_dests})
    categories = ["All Categories"] + sorted({d["category"] for d in all_dests})

    f1, f2, f3 = st.columns([1.2, 1.2, 1.6])
    with f1:
        sel_region = st.selectbox("Filter by Region", options=regions)
    with f2:
        sel_cat = st.selectbox("Filter by Category", options=categories)
    with f3:
        filtered = [
            d for d in all_dests
            if (sel_region == "All Regions" or d["region"] == sel_region)
            and (sel_cat == "All Categories" or d["category"] == sel_cat)
        ]
        if not filtered:
            filtered = all_dests
        sel_name = st.selectbox("Inspect Destination", options=[d["name"] for d in filtered])

    selected_dest = places_service.get_destination(sel_name)

    col_map, col_info = st.columns([1.55, 1.0])
    with col_map:
        fmap = build_pakistan_map(filtered, selected_destination=sel_name, zoom_start=6)
        render_folium_map(fmap, height=500)

    with col_info:
        if selected_dest:
            img_uri = svg_data_uri(selected_dest.get("image", "hunza.svg"))
            if img_uri:
                st.markdown(f'<img src="{img_uri}" style="width:100%; border-radius:14px; margin-bottom:10px;" alt="{selected_dest["name"]}"/>', unsafe_allow_html=True)
            st.markdown(f"### {selected_dest['name']}")
            st.caption(f"{selected_dest['region']} • {selected_dest['category']} • Elevation: {selected_dest['elevation_m']} m")
            st.write(selected_dest["description"])
            st.markdown(f"**Best Season:** {selected_dest['best_season']}")
            st.markdown(f"**Coordinates:** `{selected_dest['latitude']}, {selected_dest['longitude']}`")

            b1, b2 = st.columns(2)
            with b1:
                if st.button("Plan Trip Here", type="primary", width="stretch"):
                    st.session_state["prefill_destination"] = selected_dest["name"]
                    _navigate_to("Plan Your Trip")
            with b2:
                if st.button("Bookmark Place", width="stretch"):
                    db.save_destination(
                        destination_name=selected_dest["name"],
                        region=selected_dest["region"],
                        category=selected_dest["category"],
                        latitude=selected_dest["latitude"],
                        longitude=selected_dest["longitude"],
                        notes=selected_dest["best_season"],
                    )
                    st.success(f"Bookmarked {selected_dest['name']}!")

            st.markdown("#### Key Attractions")
            for attr in selected_dest.get("attractions", []):
                st.markdown(
                    f"- **{attr['name']}** ({attr['category']}) — ~{attr.get('duration_hrs', 2)} hrs | "
                    f"Est. entry: PKR {attr.get('est_entry_pkr', 0)}"
                )


# ======================================================================
# PAGE 6: AI TRAVEL CHAT
# ======================================================================
def _render_ai_chat(agent: PakTripAgent) -> None:
    st.markdown('<div class="pak-section-title">AI Travel Chat Assistant</div>', unsafe_allow_html=True)
    mode_label = (
        f"Gemini Tool-Calling Agent ({settings.GEMINI_MODEL})"
        if settings.has_gemini_key()
        else "Local Tool-Orchestrator Mode (Gemini API key not set — real Python tools active)"
    )
    st.markdown(f'<div class="pak-section-sub">Engine: <strong>{mode_label}</strong></div>', unsafe_allow_html=True)

    active = st.session_state.get("active_trip")
    if active:
        agent.set_active_trip(active)
        st.info(
            f"**Active Trip Context:** {active.get('title')} "
            f"({active.get('origin')} -> {active.get('destination')}, {active.get('num_days')} days, "
            f"{active.get('num_travelers')} travelers, Budget PKR {active.get('budget_pkr', 0):,.0f})"
        )

    # Quick prompts
    q1, q2, q3, q4 = st.columns(4)
    quick_prompt = None
    with q1:
        if st.button("4-Day Swat (3 ppl, 60k)", width="stretch"):
            quick_prompt = "Plan a 4-day trip to Swat for 3 people with a budget of Rs. 60,000. We are travelling from Lahore and like nature and adventure."
    with q2:
        if st.button("Make Trip Cheaper", width="stretch"):
            quick_prompt = "Make the current trip more affordable and budget-friendly."
    with q3:
        if st.button("Family-Friendly Plan", width="stretch"):
            quick_prompt = "Adjust the trip for a family-friendly itinerary."
    with q4:
        if st.button("Clear Chat", width="stretch"):
            agent.memory.clear_history()
            st.session_state["chat_traces"] = {}
            st.rerun()

    # Display persisted history from SQLite
    history = agent.memory.get_history(limit=40)
    if not history:
        with st.chat_message("assistant"):
            st.markdown(
                "Assalam-o-Alaikum! I am **PakTrip AI**. Ask me to plan a trip anywhere in **Pakistan**, "
                "find routes with Dijkstra or A*, check destination attractions, or modify your active itinerary."
            )

    for msg in history:
        role = "user" if msg["role"] == "user" else "assistant"
        with st.chat_message(role):
            st.markdown(msg["content"])
            if role == "assistant" and msg.get("tool_calls"):
                with st.expander(f"Tools Executed ({len(msg['tool_calls'])})"):
                    for tc in msg["tool_calls"]:
                        st.markdown(f"- **`{tc.get('tool')}`** with `{tc.get('arguments')}`")

    user_input = st.chat_input("Ask PakTrip AI to plan or modify a Pakistan trip...")
    prompt_to_run = quick_prompt or user_input

    if prompt_to_run:
        with st.chat_message("user"):
            st.markdown(prompt_to_run)

        with st.spinner("PakTrip AI Agent is reasoning and executing tools..."):
            result = agent.handle_message(prompt_to_run)

        if result.get("active_trip"):
            st.session_state["active_trip"] = result["active_trip"]

        st.rerun()


# ======================================================================
# PAGE 7: MY TRIPS
# ======================================================================
def _render_my_trips(db: DatabaseManager) -> None:
    st.markdown('<div class="pak-section-title">My Saved Trips &amp; Bookmarks</div>', unsafe_allow_html=True)
    st.markdown('<div class="pak-section-sub">Manage your itineraries stored in the local SQLite database.</div>', unsafe_allow_html=True)

    tab_trips, tab_saved = st.tabs(["Saved Trips", "Bookmarked Destinations"])

    with tab_trips:
        trips = db.list_trips()
        if not trips:
            st.info("No trips saved yet. Generate a trip in Plan Your Trip and save it from My Itinerary.")
        else:
            for t in trips:
                with st.container():
                    st.markdown(
                        f"""
                        <div class="pak-card">
                            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                                <div>
                                    <div style="font-weight:800; font-size:1.08rem; color:#0B1F3A;">#{t['id']} &mdash; {t['title']}</div>
                                    <div style="font-size:0.85rem; color:#475569; margin-top:3px;">
                                        {t['origin']} &rarr; {t['destination']} &bull; {t['start_date']} to {t['end_date']} ({t['num_days']} days) &bull;
                                        {t['num_travelers']} traveler(s) &bull; Style: {t['travel_style']}
                                    </div>
                                </div>
                                <div style="text-align:right;">
                                    <div style="font-weight:700; color:#059669;">Budget: PKR {t['budget_pkr']:,.0f}</div>
                                    <div style="font-size:0.8rem; color:#64748B;">Est: PKR {t['estimated_total_pkr']:,.0f}*</div>
                                </div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    b1, b2, b3 = st.columns([1, 1, 1])
                    with b1:
                        if st.button("Open in My Itinerary", key=f"open_trip_{t['id']}", width="stretch"):
                            loaded = db.get_trip(t["id"])
                            if loaded:
                                loaded["success"] = True
                                st.session_state["active_trip"] = loaded
                                _navigate_to("My Itinerary")
                    with b2:
                        if st.button("Edit Details", key=f"edit_btn_{t['id']}", width="stretch"):
                            st.session_state["editing_trip_id"] = t["id"]
                    with b3:
                        if st.button("Delete Trip", key=f"del_trip_{t['id']}", width="stretch"):
                            db.delete_trip(t["id"])
                            if st.session_state.get("editing_trip_id") == t["id"]:
                                st.session_state.pop("editing_trip_id", None)
                            st.success(f"Deleted trip #{t['id']}.")
                            st.rerun()

                    if st.session_state.get("editing_trip_id") == t["id"]:
                        full = db.get_trip(t["id"])
                        if full:
                            with st.form(f"edit_form_{t['id']}"):
                                new_title = st.text_input("Trip Title", value=full["title"])
                                new_budget = st.number_input("Budget (PKR)", min_value=2000.0, value=float(full["budget_pkr"]), step=1000.0)
                                new_style = st.selectbox(
                                    "Travel Style",
                                    options=TRAVEL_STYLES,
                                    index=TRAVEL_STYLES.index(full["travel_style"]) if full["travel_style"] in TRAVEL_STYLES else 0,
                                )
                                new_notes = st.text_area("Notes", value=full.get("notes", ""))
                                s1, s2 = st.columns(2)
                                save_edit = s1.form_submit_button("Save Changes", type="primary")
                                cancel_edit = s2.form_submit_button("Cancel")
                            if save_edit:
                                db.update_trip(
                                    t["id"],
                                    {
                                        "title": new_title,
                                        "budget_pkr": new_budget,
                                        "travel_style": new_style,
                                        "notes": new_notes,
                                    },
                                )
                                st.session_state.pop("editing_trip_id", None)
                                st.success("Trip updated in SQLite!")
                                st.rerun()
                            if cancel_edit:
                                st.session_state.pop("editing_trip_id", None)
                                st.rerun()

    with tab_saved:
        bookmarks = db.list_saved_destinations()
        if not bookmarks:
            st.info("No bookmarked destinations yet. Visit Explore Pakistan to bookmark locations.")
        else:
            for bm in bookmarks:
                c1, c2, c3 = st.columns([2.5, 1, 1])
                c1.markdown(f"**{bm['destination_name']}** ({bm['region']}) — {bm.get('category', '')} | *Best: {bm.get('notes', '')}*")
                if c2.button("Plan Trip", key=f"bm_plan_{bm['id']}", width="stretch"):
                    st.session_state["prefill_destination"] = bm["destination_name"]
                    _navigate_to("Plan Your Trip")
                if c3.button("Remove", key=f"bm_del_{bm['id']}", width="stretch"):
                    db.remove_saved_destination(bm["destination_name"])
                    st.rerun()


# ======================================================================
# PAGE 8: ABOUT
# ======================================================================
def _render_about() -> None:
    st.markdown('<div class="pak-section-title">About PakTrip AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="pak-section-sub">BS Information Technology &mdash; Artificial Intelligence Semester / Capstone Project</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="pak-card">
            <h4 style="color:#0B1F3A; margin-top:0;">Project Overview</h4>
            <p style="color:#334155; line-height:1.6;">
                <strong>PakTrip AI ("Explore Pakistan, Plan Smarter.")</strong> is an intelligent domestic travel planning agent
                exclusively scoped to Pakistan. It combines goal-based AI agent tool calling, classical informed and
                uninformed graph search algorithms (A* Search and Dijkstra's Algorithm), geospatial visualization,
                and SQLite persistence.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            """
            <div class="pak-card">
                <h4 style="color:#0B1F3A; margin-top:0;">PEAS Representation</h4>
                <ul style="color:#334155; line-height:1.65;">
                    <li><strong>Performance Measure:</strong> Feasible domestic itineraries, budget accuracy, optimal route cost, user satisfaction.</li>
                    <li><strong>Environment:</strong> Pakistan road network graph, curated destination knowledge base, weather/places/route APIs, SQLite state.</li>
                    <li><strong>Actuators:</strong> Itinerary generator, Folium map renderer, budget calculator, chat responses, DB persistence.</li>
                    <li><strong>Sensors:</strong> Natural-language user queries, trip form inputs, API responses, graph edge weights.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            """
            <div class="pak-card">
                <h4 style="color:#0B1F3A; margin-top:0;">Search Algorithms &amp; APIs</h4>
                <ul style="color:#334155; line-height:1.65;">
                    <li><strong>Dijkstra's Algorithm:</strong> Uniform-cost shortest-path search using a min-heap priority queue.</li>
                    <li><strong>A* Search:</strong> Informed search using <code>f(n) = g(n) + h(n)</code> with Haversine great-circle heuristic.</li>
                    <li><strong>AI Service:</strong> Modular <code>GeminiAIProvider</code> via <code>google-genai</code> + deterministic offline orchestrator fallback.</li>
                    <li><strong>External APIs:</strong> OpenWeatherMap / Open-Meteo (weather), Google Places / OSM Overpass, OSRM / Google Routes.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    render_footer()


# ======================================================================
# PAGE ROUTER
# ======================================================================
def render_page(
    page_name: str,
    agent: PakTripAgent,
    db: DatabaseManager,
    places_service: PlacesService,
    routing_service: RoutingService,
) -> None:
    """Dispatch rendering to the selected page."""
    if page_name == "Home":
        _render_home(places_service)
    elif page_name == "Plan Your Trip":
        _render_plan_trip(agent, places_service, routing_service)
    elif page_name == "My Itinerary":
        _render_my_itinerary(db, places_service)
    elif page_name == "Route Explorer":
        _render_route_explorer(routing_service)
    elif page_name == "Explore Pakistan":
        _render_explore_pakistan(places_service, db)
    elif page_name == "AI Travel Chat":
        _render_ai_chat(agent)
    elif page_name == "My Trips":
        _render_my_trips(db)
    elif page_name == "About":
        _render_about()
    else:
        _render_home(places_service)
