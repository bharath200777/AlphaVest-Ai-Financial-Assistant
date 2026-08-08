"""
AlphaVest Capital — AI Investment & Financial Research Assistant

Main Streamlit application entry point.
Run with: streamlit run app.py
"""

import uuid
import streamlit as st

from config.settings import get_settings
from ui.styles import get_custom_css
from ui.sidebar import render_sidebar
from ui.chat import render_chat
from ui.report_display import render_report_section


# ── Page Configuration ──────────────────────────────────────────────────

st.set_page_config(
    page_title="AlphaVest Capital — AI Research",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": (
            "AlphaVest Capital AI Investment Research Assistant. "
            "This tool provides AI-powered research for informational purposes only. "
            "It does not constitute financial advice."
        ),
    },
)


# ── Custom CSS ──────────────────────────────────────────────────────────

st.markdown(get_custom_css(), unsafe_allow_html=True)


# ── Session State Initialisation ────────────────────────────────────────


def _init_session_state():
    """Initialise session state with default values."""
    defaults = {
        "messages": [],
        "session_id": str(uuid.uuid4()),
        "investor_name": "",
        "risk_profile": "moderate",
        "uploaded_docs": [],
        "knowledge_base_built": False,
        "current_report": None,
        "comparison_data": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


_init_session_state()


# ── Ensure Data Directories ────────────────────────────────────────────

settings = get_settings()
settings.ensure_directories()


# ── Layout ──────────────────────────────────────────────────────────────

# Sidebar
render_sidebar()

# Main area
render_chat()

# Report / Comparison display (below chat)
render_report_section()
