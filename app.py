"""
Main Streamlit entry point for PakTrip AI.
Run with: streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from agent.agent import PakTripAgent
from config import settings
from database.db import DatabaseManager
from services.places_service import PlacesService
from services.routing_service import RoutingService
from ui.components import render_topbar, svg_data_uri
from ui.pages import render_page
from ui.styles import apply_custom_styles

PAGES = [
    "Home",
    "Plan Your Trip",
    "My Itinerary",
    "Route Explorer",
    "Explore Pakistan",
    "AI Travel Chat",
    "My Trips",
    "About",
]


def _on_nav_change() -> None:
    """Sync sidebar radio selection into current_page without extra reruns."""
    st.session_state["current_page"] = st.session_state["nav_radio"]


def _init_services():
    if "db_manager" not in st.session_state:
        st.session_state["db_manager"] = DatabaseManager()
    if "places_service" not in st.session_state:
        st.session_state["places_service"] = PlacesService()
    if "routing_service" not in st.session_state:
        st.session_state["routing_service"] = RoutingService()
    if "pak_agent" not in st.session_state:
        st.session_state["pak_agent"] = PakTripAgent(db=st.session_state["db_manager"])
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Home"
    if "nav_radio" not in st.session_state or st.session_state["nav_radio"] not in PAGES:
        st.session_state["nav_radio"] = st.session_state["current_page"]


def main() -> None:
    st.set_page_config(
        page_title="PakTrip AI — Explore Pakistan, Plan Smarter.",
        page_icon="🏔️",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    apply_custom_styles()
    _init_services()

    db: DatabaseManager = st.session_state["db_manager"]
    places_service: PlacesService = st.session_state["places_service"]
    routing_service: RoutingService = st.session_state["routing_service"]
    agent: PakTripAgent = st.session_state["pak_agent"]

    # Sidebar Navigation
    with st.sidebar:
        logo_uri = svg_data_uri("logo.svg")
        if logo_uri:
            st.markdown(
                f'<div style="display:flex; align-items:center; gap:10px; margin-bottom:12px;">'
                f'<img src="{logo_uri}" width="40" height="40" style="border-radius:10px;"/>'
                f'<div>'
                f'<div style="font-weight:800; font-size:1.15rem; color:#FFFFFF;">PakTrip AI</div>'
                f'<div style="font-size:0.75rem; color:#A7F3D0;">Explore Pakistan, Plan Smarter.</div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )

        current = st.session_state.get("current_page", "Home")
        if current in PAGES and st.session_state.get("nav_radio") != current:
            st.session_state["nav_radio"] = current

        st.radio(
            "Navigation",
            options=PAGES,
            key="nav_radio",
            on_change=_on_nav_change,
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("**System Status**")
        st.caption(f"AI: {'Gemini Ready' if settings.has_gemini_key() else 'Local Agent Fallback'}")
        st.caption(f"Weather: {'OpenWeather Key Set' if settings.has_openweather_key() else 'Open-Meteo / Fallback'}")
        st.caption("Database: SQLite Connected")

    active_page = st.session_state.get("current_page", "Home")
    render_topbar(active_page)
    render_page(
        page_name=active_page,
        agent=agent,
        db=db,
        places_service=places_service,
        routing_service=routing_service,
    )


if __name__ == "__main__":
    main()
