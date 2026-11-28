"""
Reusable UI components for PakTrip AI:
SVG asset loader, navbar banner, hero section, destination cards, KPI cards,
budget breakdown charts, and footer.
"""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any, Dict

import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

from config import settings


def svg_data_uri(filename: str) -> str:
    """Read a local SVG file from assets/images and encode it as a reliable data URI."""
    path: Path = settings.ASSETS_DIR / filename
    if not path.exists():
        return ""
    raw = path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def render_topbar(active_page: str) -> None:
    """Render the branded PakTrip AI top header bar."""
    logo_uri = svg_data_uri("logo.svg")
    logo_html = (
        f'<img src="{logo_uri}" width="44" height="44" style="border-radius:10px;" alt="PakTrip AI Logo"/>'
        if logo_uri
        else ""
    )
    ai_status = "Gemini API Ready" if settings.has_gemini_key() else "Local Agent Mode"
    st.markdown(
        f"""
        <div class="pak-topbar">
            <div class="pak-brand">
                {logo_html}
                <div>
                    <p class="pak-brand-title">PakTrip AI</p>
                    <p class="pak-brand-tagline">Explore Pakistan, Plan Smarter. &nbsp;|&nbsp; {active_page}</p>
                </div>
            </div>
            <div class="pak-badge">Pakistan Domestic Only &bull; {ai_status}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, subtext: str = "") -> None:
    """Render a clean KPI metric card."""
    st.markdown(
        f"""
        <div class="pak-kpi">
            <div class="pak-kpi-label">{label}</div>
            <div class="pak-kpi-value">{value}</div>
            <div class="pak-kpi-sub">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_destination_card(
    dest: Dict[str, Any], key_prefix: str = "home", staggered: bool = False
) -> bool:
    """
    Render a styled destination card with local SVG artwork and a Plan Trip action button.
    Uses uniform flex-body sizing and optional subtle stagger offset for 2-column grids.
    Returns True if the user clicked the action button.
    """
    img_uri = svg_data_uri(dest.get("image", "hunza.svg"))
    img_html = (
        f'<img src="{img_uri}" style="width:100%; height:155px; object-fit:cover; display:block;" alt="{dest["name"]}"/>'
        if img_uri
        else ""
    )
    std_cost = dest.get("sample_daily_cost_pkr", {}).get("standard", 10000)
    desc = dest.get("description", "")
    slot_class = "pak-dest-slot pak-dest-stagger" if staggered else "pak-dest-slot"

    st.markdown(
        f"""
        <div class="{slot_class}">
            <div class="pak-dest-card">
                {img_html}
                <div class="pak-dest-body">
                    <div>
                        <div class="pak-dest-meta">{dest['region']} &bull; {dest['category']}</div>
                        <div class="pak-dest-title">{dest['name']}</div>
                        <div class="pak-dest-desc">{desc}</div>
                    </div>
                    <div class="pak-dest-footer">
                        Best: {dest.get('best_season', 'Apr - Oct')} &nbsp;|&nbsp; Est. ~PKR {std_cost:,}/day*
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    return st.button(f"Plan {dest['name']} Trip", key=f"{key_prefix}_plan_{dest['id']}", width="stretch")


def render_budget_charts(budget_data: Dict[str, Any]) -> None:
    """Display interactive Plotly charts for estimated trip expenses."""
    breakdown = budget_data.get("breakdown", {})
    if not breakdown:
        return

    categories = list(breakdown.keys())
    values = list(breakdown.values())

    col1, col2 = st.columns(2)
    with col1:
        fig_bar = px.bar(
            x=categories,
            y=values,
            title="Estimated Expense Breakdown (PKR)",
            labels={"x": "Category", "y": "Estimated Cost (PKR)"},
            color=categories,
            color_discrete_sequence=["#0B1F3A", "#10B981", "#1E40AF", "#059669", "#64748B"],
        )
        fig_bar.update_layout(
            showlegend=False,
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(color="#0F172A"),
            margin=dict(t=42, b=24, l=24, r=24),
            height=320,
        )
        st.plotly_chart(fig_bar, width="stretch")

    with col2:
        fig_pie = px.pie(
            names=categories,
            values=values,
            title="Budget Allocation Share",
            hole=0.45,
            color_discrete_sequence=["#0B1F3A", "#10B981", "#1E40AF", "#059669", "#64748B"],
        )
        fig_pie.update_layout(
            paper_bgcolor="#FFFFFF",
            font=dict(color="#0F172A"),
            margin=dict(t=42, b=24, l=24, r=24),
            height=320,
        )
        st.plotly_chart(fig_pie, width="stretch")


def render_folium_map(fmap: Any, height: int = 470) -> None:
    """
    Render a Folium map as a self-contained HTML iframe so pan/zoom/mount events
    do not trigger bidirectional Streamlit reruns that can reset page state.
    """
    map_html = fmap.get_root().render()
    components.html(map_html, height=height, scrolling=False)


def render_footer() -> None:
    """Render the consistent PakTrip AI footer."""
    st.markdown(
        """
        <div class="pak-footer">
            <div>
                <strong style="color:#FFFFFF;">PakTrip AI</strong> &mdash; Explore Pakistan, Plan Smarter.<br/>
                <span style="font-size:0.78rem; color:#94A3B8;">
                    BS Information Technology Artificial Intelligence Project &bull; Pakistan Domestic Travel Agent
                </span>
            </div>
            <div style="text-align:right; font-size:0.78rem; color:#94A3B8;">
                Dijkstra &amp; A* Search &bull; Gemini Tool-Calling Agent &bull; Folium &amp; SQLite
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
