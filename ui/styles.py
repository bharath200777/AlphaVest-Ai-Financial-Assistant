"""
Custom CSS styles for AlphaVest Capital Streamlit UI.
"""


def get_custom_css() -> str:
    """Return custom CSS for the AlphaVest Capital theme."""
    return """
    <style>
    /* ── Global ──────────────────────────────────────────────── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* ── Header ──────────────────────────────────────────────── */
    .main-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 50%, #0d9488 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }

    .main-header h1 {
        color: #ffffff;
        font-weight: 700;
        font-size: 1.8rem;
        margin: 0;
        letter-spacing: -0.02em;
    }

    .main-header p {
        color: #94a3b8;
        font-size: 0.9rem;
        margin: 0.3rem 0 0 0;
    }

    /* ── Sidebar ─────────────────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    }

    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #e2e8f0;
    }

    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown li {
        color: #94a3b8;
    }

    /* ── Report Sections ─────────────────────────────────────── */
    .report-section {
        background: #f8fafc;
        border-left: 4px solid #0d9488;
        padding: 1rem 1.2rem;
        margin: 0.8rem 0;
        border-radius: 0 8px 8px 0;
    }

    .report-section h3 {
        color: #0f172a;
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }

    /* ── Metric Cards ────────────────────────────────────────── */
    .metric-card {
        background: linear-gradient(135deg, #f0fdfa 0%, #ccfbf1 100%);
        border: 1px solid #99f6e4;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }

    .metric-card .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #0d9488;
    }

    .metric-card .metric-label {
        font-size: 0.8rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* ── Disclaimer ──────────────────────────────────────────── */
    .disclaimer {
        background: #fef3c7;
        border: 1px solid #fbbf24;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        font-size: 0.8rem;
        color: #92400e;
        margin-top: 1rem;
    }

    /* ── Chat Messages ───────────────────────────────────────── */
    .stChatMessage {
        border-radius: 12px;
    }

    /* ── Expander tweaks ─────────────────────────────────────── */
    .streamlit-expanderHeader {
        font-weight: 600;
        font-size: 0.95rem;
    }

    /* ── Download buttons ────────────────────────────────────── */
    .download-section {
        display: flex;
        gap: 0.5rem;
        margin-top: 1rem;
    }

    /* ── Status indicators ───────────────────────────────────── */
    .status-success {
        color: #059669;
        font-weight: 600;
    }

    .status-error {
        color: #dc2626;
        font-weight: 600;
    }

    .status-processing {
        color: #d97706;
        font-weight: 600;
    }
    </style>
    """
