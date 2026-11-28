"""
Custom CSS styling for PakTrip AI.
Implements a cohesive, high-contrast Deep Navy Blue (#0B1F3A), Emerald Green (#10B981),
White (#FFFFFF), and Light Gray (#F4F6F9) design system across all Streamlit widgets.
"""

import streamlit as st


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --pak-navy: #0B1F3A;
    --pak-navy-light: #16335B;
    --pak-emerald: #10B981;
    --pak-emerald-dark: #059669;
    --pak-white: #FFFFFF;
    --pak-gray: #F4F6F9;
    --pak-border: #CBD5E1;
    --pak-text: #0F172A;
    --pak-body: #1E293B;
    --pak-muted: #475569;
}

html, body, .stApp {
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
    background-color: var(--pak-gray) !important;
    color: var(--pak-text) !important;
}

/* Hide default Streamlit menu/footer clutter while keeping header & sidebar toggle */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {
    background: rgba(244, 246, 249, 0.92) !important;
    backdrop-filter: blur(8px);
}
header[data-testid="stHeader"] button,
header[data-testid="stHeader"] svg {
    color: #0B1F3A !important;
    fill: #0B1F3A !important;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1240px;
}

/* Main Content Area Default Readable Typography */
[data-testid="stMain"] {
    background-color: var(--pak-gray) !important;
    color: var(--pak-text) !important;
}
[data-testid="stMain"] [data-testid="stMarkdownContainer"],
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] li,
[data-testid="stMain"] [data-testid="stText"] {
    color: var(--pak-body);
}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h3,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h4 {
    color: var(--pak-navy);
}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] code {
    color: #065F46;
    background-color: #ECFDF5;
    padding: 2px 6px;
    border-radius: 5px;
}
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCaptionContainer"] p {
    color: var(--pak-muted) !important;
}

/* Top Navbar Banner */
.pak-topbar {
    background: linear-gradient(135deg, #0B1F3A 0%, #102D54 65%, #064E3B 100%);
    color: #FFFFFF !important;
    border-radius: 18px;
    padding: 16px 24px;
    margin-bottom: 1.25rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 10px 25px rgba(11, 31, 58, 0.14);
}
.pak-brand {
    display: flex;
    align-items: center;
    gap: 14px;
}
.pak-brand-title {
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0;
    color: #FFFFFF !important;
}
.pak-brand-tagline {
    font-size: 0.85rem;
    color: #A7F3D0 !important;
    margin: 0;
    font-weight: 500;
}
.pak-badge {
    background: rgba(16, 185, 129, 0.22);
    border: 1px solid rgba(16, 185, 129, 0.55);
    color: #ECFDF5 !important;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
}

/* Hero Section */
.pak-hero {
    position: relative;
    border-radius: 22px;
    overflow: hidden;
    background: linear-gradient(125deg, #07162B 0%, #0B1F3A 55%, #065F46 100%);
    color: #FFFFFF !important;
    padding: 42px 38px;
    margin-bottom: 1.75rem;
    box-shadow: 0 18px 36px rgba(11, 31, 58, 0.18);
    animation: fadeUp 0.45s ease-out;
}
.pak-hero h1 {
    font-size: 2.55rem;
    font-weight: 800;
    line-height: 1.15;
    margin: 0 0 12px 0;
    color: #FFFFFF !important;
}
.pak-hero p {
    font-size: 1.05rem;
    color: #E2E8F0 !important;
    max-width: 650px;
    line-height: 1.6;
    margin: 0 0 18px 0;
}
.pak-pill-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 12px;
}
.pak-pill {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.24);
    color: #F8FAFC !important;
    padding: 6px 13px;
    border-radius: 999px;
    font-size: 0.80rem;
    font-weight: 600;
}

/* Cards & Containers */
.pak-card {
    background: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #CBD5E1;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    margin-bottom: 14px;
}
.pak-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 24px rgba(11, 31, 58, 0.09);
}

.pak-dest-slot {
    margin-bottom: 10px;
}
.pak-dest-stagger {
    margin-top: 14px;
}
@media (max-width: 768px) {
    .pak-dest-stagger {
        margin-top: 0 !important;
    }
}

.pak-dest-card {
    background: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #CBD5E1;
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
    transition: transform 0.22s ease, box-shadow 0.22s ease;
    margin-bottom: 8px;
}
.pak-dest-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 14px 28px rgba(11, 31, 58, 0.10);
}
.pak-dest-body {
    padding: 14px 16px 14px 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    height: 178px;
    box-sizing: border-box;
}
.pak-dest-meta {
    font-size: 0.76rem;
    font-weight: 700;
    color: #059669 !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 4px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.pak-dest-title {
    font-size: 1.14rem;
    font-weight: 700;
    color: #0B1F3A !important;
    margin: 0 0 6px 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.pak-dest-desc {
    font-size: 0.86rem;
    color: #334155 !important;
    line-height: 1.45;
    height: 62px;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
.pak-dest-footer {
    font-size: 0.78rem;
    color: #0B1F3A !important;
    font-weight: 600;
    margin-top: 8px;
    padding-top: 8px;
    border-top: 1px solid #F1F5F9;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* Metric KPI Cards */
.pak-kpi {
    background: #FFFFFF !important;
    color: #0F172A !important;
    border-left: 4px solid #10B981;
    border-top: 1px solid #CBD5E1;
    border-right: 1px solid #CBD5E1;
    border-bottom: 1px solid #CBD5E1;
    border-radius: 14px;
    padding: 14px 16px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
}
.pak-kpi-label {
    font-size: 0.76rem;
    font-weight: 700;
    color: #475569 !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.pak-kpi-value {
    font-size: 1.38rem;
    font-weight: 800;
    color: #0B1F3A !important;
    margin-top: 4px;
}
.pak-kpi-sub {
    font-size: 0.78rem;
    color: #047857 !important;
    font-weight: 600;
    margin-top: 2px;
}

/* Forms, Labels, Inputs, Dropdowns & Menus */
[data-testid="stForm"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 16px !important;
    padding: 20px !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
}

[data-testid="stMain"] [data-testid="stWidgetLabel"],
[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
[data-testid="stMain"] [data-testid="stWidgetLabel"] label {
    color: #0B1F3A !important;
    font-weight: 600 !important;
}

[data-testid="stMain"] [data-testid="stRadio"] label p,
[data-testid="stMain"] [data-testid="stCheckbox"] label p {
    color: #0F172A !important;
    font-weight: 500 !important;
}

[data-baseweb="input"],
[data-baseweb="base-input"],
[data-baseweb="textarea"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 10px !important;
    color: #0F172A !important;
}

[data-baseweb="input"] input,
[data-baseweb="base-input"] input,
[data-baseweb="textarea"] textarea {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    -webkit-text-fill-color: #0F172A !important;
    caret-color: #0B1F3A !important;
}

[data-baseweb="input"] input::placeholder,
[data-baseweb="textarea"] textarea::placeholder {
    color: #64748B !important;
    -webkit-text-fill-color: #64748B !important;
    opacity: 1 !important;
}

/* Number input +/- buttons */
[data-testid="stNumberInputStepDown"],
[data-testid="stNumberInputStepUp"] {
    background-color: #F1F5F9 !important;
    color: #0B1F3A !important;
    border-left: 1px solid #CBD5E1 !important;
}
[data-testid="stNumberInputStepDown"] svg,
[data-testid="stNumberInputStepUp"] svg {
    fill: #0B1F3A !important;
}

/* Selectbox & Multiselect closed field */
[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 10px !important;
    color: #0F172A !important;
}
[data-baseweb="select"] span,
[data-baseweb="select"] div,
[data-baseweb="select"] input {
    color: #0F172A !important;
    -webkit-text-fill-color: #0F172A !important;
}
[data-baseweb="select"] svg {
    fill: #0B1F3A !important;
    color: #0B1F3A !important;
}

/* Multiselect selected tags */
[data-baseweb="tag"] {
    background-color: #0B1F3A !important;
    color: #FFFFFF !important;
    border-radius: 8px !important;
}
[data-baseweb="tag"] span {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
[data-baseweb="tag"] svg {
    fill: #FFFFFF !important;
    color: #FFFFFF !important;
}

/* Dropdown Popover, Listbox, Datepicker Calendar */
[data-baseweb="popover"],
[data-baseweb="menu"],
ul[role="listbox"],
[data-baseweb="calendar"] {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    border: 1px solid #CBD5E1 !important;
    box-shadow: 0 12px 28px rgba(15, 23, 42, 0.14) !important;
}
[data-baseweb="popover"] *,
[data-baseweb="menu"] li,
ul[role="listbox"] li,
[role="option"] {
    color: #0F172A !important;
}
[role="option"]:hover,
[data-baseweb="menu"] li:hover,
[role="option"][aria-selected="true"] {
    background-color: #ECFDF5 !important;
    color: #065F46 !important;
    font-weight: 600 !important;
}

/* Buttons (Primary Emerald & Secondary White/Navy) */
button[kind="primary"],
[data-testid="stBaseButton-primary"],
[data-testid="stFormSubmitButton"] button[kind="primary"] {
    background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 16px rgba(16, 185, 129, 0.28);
    transition: all 0.2s ease;
}
button[kind="primary"] *,
[data-testid="stBaseButton-primary"] * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
    transform: translateY(-1px);
}

button[kind="secondary"],
[data-testid="stBaseButton-secondary"],
[data-testid="stFormSubmitButton"] button[kind="secondary"] {
    background-color: #FFFFFF !important;
    color: #0B1F3A !important;
    border: 1.5px solid #0B1F3A !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease;
}
button[kind="secondary"] *,
[data-testid="stBaseButton-secondary"] * {
    color: #0B1F3A !important;
    -webkit-text-fill-color: #0B1F3A !important;
}
button[kind="secondary"]:hover,
[data-testid="stBaseButton-secondary"]:hover {
    background-color: #ECFDF5 !important;
    border-color: #059669 !important;
    color: #065F46 !important;
}
button[kind="secondary"]:hover *,
[data-testid="stBaseButton-secondary"]:hover * {
    color: #065F46 !important;
    -webkit-text-fill-color: #065F46 !important;
}

/* Tabs & Expanders */
[data-baseweb="tab-list"] {
    border-bottom: 1px solid #CBD5E1 !important;
}
[data-baseweb="tab-list"] button {
    color: #475569 !important;
    font-weight: 600 !important;
}
[data-baseweb="tab-list"] button[aria-selected="true"] {
    color: #0B1F3A !important;
    font-weight: 700 !important;
    border-bottom-color: #10B981 !important;
}

[data-testid="stExpander"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 14px !important;
    overflow: hidden;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span {
    background-color: #F8FAFC !important;
    color: #0B1F3A !important;
    font-weight: 700 !important;
}
[data-testid="stExpander"] summary svg {
    fill: #0B1F3A !important;
    color: #0B1F3A !important;
}

/* Alerts (st.info, st.success, st.warning, st.error) */
[data-testid="stAlert"] {
    border-radius: 12px !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #0F172A !important;
}

/* AI Chat Messages & Chat Input */
[data-testid="stChatMessage"] {
    background-color: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 14px !important;
    padding: 12px 16px !important;
    color: #0F172A !important;
}
[data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    -webkit-text-fill-color: #0F172A !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: #64748B !important;
    -webkit-text-fill-color: #64748B !important;
}

/* Section Headers */
.pak-section-title {
    font-size: 1.4rem;
    font-weight: 800;
    color: #0B1F3A !important;
    margin: 0.4rem 0 0.25rem 0;
}
.pak-section-sub {
    font-size: 0.92rem;
    color: #475569 !important;
    margin-bottom: 1rem;
}

/* Sidebar styling (Deep Navy with crisp light text) */
section[data-testid="stSidebar"] {
    background-color: #0B1F3A !important;
}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stRadio label p {
    color: #F8FAFC !important;
}
section[data-testid="stSidebar"] .stRadio label {
    padding: 6px 10px;
    border-radius: 8px;
    transition: background-color 0.15s ease;
}
section[data-testid="stSidebar"] .stRadio label:hover {
    background-color: rgba(16, 185, 129, 0.18) !important;
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(255, 255, 255, 0.16) !important;
}

/* Footer */
.pak-footer {
    margin-top: 2.5rem;
    padding: 22px 24px;
    border-radius: 16px;
    background: #0B1F3A;
    color: #E2E8F0 !important;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    font-size: 0.86rem;
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}
</style>
"""


def apply_custom_styles() -> None:
    """Inject PakTrip AI custom CSS into the active Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
