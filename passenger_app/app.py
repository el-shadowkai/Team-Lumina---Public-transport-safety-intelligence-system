import sys, os

# Ensure passenger_app directory is on the path so imports
# like `from modes.taxi_mode import show` always resolve correctly
# regardless of which directory Streamlit is launched from.
_APP_DIR = os.path.dirname(os.path.abspath(__file__))
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)

import streamlit as st

# ─────────────────────────────────────────────
# Page Config  (must be first Streamlit call)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="SafeSphere",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# CSS — dark-glass theme
# ─────────────────────────────────────────────
st.markdown(
    """
<style>
/* ── base ─────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=Inter:wght@300;400;500&display=swap');

html, body, [class*="css"]  { font-family: 'Inter', sans-serif; }
.stApp { background: #060b17; color: #e2e8f0; }

/* ── hide default chrome ──────────────── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; padding-bottom: 4rem; }

/* ── hero title ───────────────────────── */
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 3.6rem;
    font-weight: 800;
    background: linear-gradient(135deg, #38bdf8 0%, #818cf8 50%, #f472b6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.1;
    margin: 0;
}
.hero-sub {
    font-size: 1.05rem;
    color: #94a3b8;
    margin-top: 0.4rem;
    letter-spacing: 0.03em;
}

/* ── pill badge ───────────────────────── */
.badge {
    display: inline-block;
    background: rgba(56,189,248,0.12);
    border: 1px solid rgba(56,189,248,0.35);
    color: #38bdf8;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    padding: 3px 10px;
    border-radius: 99px;
    text-transform: uppercase;
    margin-bottom: 0.6rem;
}

/* ── transport cards ──────────────────── */
.card-grid { display: flex; gap: 1.2rem; flex-wrap: wrap; margin: 1.4rem 0; }

.t-card {
    flex: 1 1 180px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 16px;
    padding: 1.5rem 1.2rem 1.2rem;
    text-align: center;
    cursor: pointer;
    transition: all 0.25s;
    backdrop-filter: blur(10px);
}
.t-card:hover {
    background: rgba(255,255,255,0.08);
    border-color: rgba(56,189,248,0.45);
    transform: translateY(-3px);
    box-shadow: 0 12px 28px rgba(56,189,248,0.15);
}
.t-card .icon  { font-size: 2.6rem; margin-bottom: 0.5rem; }
.t-card .label {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: #f1f5f9;
}
.t-card .desc  { font-size: 0.78rem; color: #94a3b8; margin-top: 0.2rem; }

/* ── stat strip ───────────────────────── */
.stat-strip {
    display: flex; gap: 1rem; flex-wrap: wrap;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px;
    padding: 1rem 1.4rem;
    margin: 1rem 0;
}
.stat-item { text-align: center; flex: 1 1 100px; }
.stat-val  { font-size: 1.5rem; font-weight: 700; color: #38bdf8; }
.stat-lbl  { font-size: 0.72rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.06em; }

/* ── buttons ─────────────────────────── */
div[data-testid="stButton"] > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s !important;
}
div[data-testid="stButton"] > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(56,189,248,0.25) !important;
}

/* ── divider ──────────────────────────── */
hr { border-color: rgba(255,255,255,0.07) !important; }

/* ── back button ──────────────────────── */
.back-btn > div > button {
    background: rgba(255,255,255,0.06) !important;
    color: #94a3b8 !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
}

/* ── metrics ──────────────────────────── */
[data-testid="metric-container"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1rem;
}
</style>
""",
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────
# Session defaults
# ─────────────────────────────────────────────
for key, val in {
    "page":          "home",
    "taxi_started":  False,
    "taxi_pos":      0,
    "metro_started": False,
    "bus_analysed":  False,
    "sos_active":    False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ─────────────────────────────────────────────
# Navigation helpers
# ─────────────────────────────────────────────
def go(page):
    st.session_state["page"] = page
    # Reset sub-states when navigating away
    st.session_state["taxi_started"]  = False
    st.session_state["taxi_pos"]      = 0
    st.session_state["metro_started"] = False
    st.session_state["bus_analysed"]  = False
    st.session_state["sos_active"]    = False
    st.rerun()

# ─────────────────────────────────────────────
# HOME
# ─────────────────────────────────────────────
if st.session_state["page"] == "home":

    # ── Hero ──────────────────────────────────────────────────────────────────
    st.markdown('<div class="badge">AI-Powered Safety Platform</div>', unsafe_allow_html=True)
    st.markdown('<h1 class="hero-title">SafeSphere</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="hero-sub">Real-time public transport safety intelligence for Coimbatore</p>',
        unsafe_allow_html=True,
    )

    # ── Stats strip ───────────────────────────────────────────────────────────
    st.markdown(
        """
        <div class="stat-strip">
          <div class="stat-item"><div class="stat-val">3</div><div class="stat-lbl">Transport Modes</div></div>
          <div class="stat-item"><div class="stat-val">8</div><div class="stat-lbl">Police Stations</div></div>
          <div class="stat-item"><div class="stat-val">20+</div><div class="stat-lbl">Bus Stops Covered</div></div>
          <div class="stat-item"><div class="stat-val">AI</div><div class="stat-lbl">Risk Prediction</div></div>
          <div class="stat-item"><div class="stat-val">SOS</div><div class="stat-lbl">1-Tap Emergency</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    # ── Transport mode cards ──────────────────────────────────────────────────
    st.markdown("### 🚦 Select Your Travel Mode")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="t-card">
              <div class="icon">🚕</div>
              <div class="label">Taxi</div>
              <div class="desc">Live route tracking &amp; deviation alerts</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Taxi Mode", use_container_width=True, key="btn_taxi"):
            go("taxi")

    with col2:
        st.markdown(
            """
            <div class="t-card">
              <div class="icon">🚌</div>
              <div class="label">Bus</div>
              <div class="desc">Route risk map &amp; stop safety analysis</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Bus Mode", use_container_width=True, key="btn_bus"):
            go("bus")

    with col3:
        st.markdown(
            """
            <div class="t-card">
              <div class="icon">🚇</div>
              <div class="label">Metro</div>
              <div class="desc">Station safety &amp; carriage monitoring</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Open Metro Mode", use_container_width=True, key="btn_metro"):
            go("metro")

    st.divider()

    # ── Emergency button ──────────────────────────────────────────────────────
    st.markdown("### 🚨 Emergency")
    if st.button(
        "🚨  EMERGENCY CENTER — Activate SOS",
        use_container_width=True,
        type="primary",
        key="btn_sos",
    ):
        go("sos")

    st.divider()

    # ── Feature overview ──────────────────────────────────────────────────────
    with st.expander("ℹ️ About SafeSphere"):
        st.write(
            """
            **SafeSphere** is an AI-powered public transport safety system that protects
            passengers travelling by taxi, bus, or metro across Coimbatore.

            **Key capabilities:**
            - 🗺 Real-time risk-colored route maps
            - ❤️ Wearable heart-rate distress detection
            - 🚕 Taxi route deviation monitoring
            - 🚓 Automatic nearest police station alerting
            - 🎙 Audio evidence recording on SOS
            - 📡 Live GPS location sharing
            - 🤖 ML-based area risk classification
            """
        )

# ─────────────────────────────────────────────
# TAXI
# ─────────────────────────────────────────────
elif st.session_state["page"] == "taxi":
    from modes.taxi_mode import show as taxi_show
    taxi_show()
    st.divider()
    if st.button("← Back to Home", key="back_taxi"):
        go("home")

# ─────────────────────────────────────────────
# BUS
# ─────────────────────────────────────────────
elif st.session_state["page"] == "bus":
    from modes.bus_mode import show as bus_show
    bus_show()
    st.divider()
    if st.button("← Back to Home", key="back_bus"):
        go("home")

# ─────────────────────────────────────────────
# METRO
# ─────────────────────────────────────────────
elif st.session_state["page"] == "metro":
    from modes.metro_mode import show as metro_show
    metro_show()
    st.divider()
    if st.button("← Back to Home", key="back_metro"):
        go("home")

# ─────────────────────────────────────────────
# SOS
# ─────────────────────────────────────────────
elif st.session_state["page"] == "sos":
    from components.sos_button import sos_panel
    st.title("🚨 Emergency Center")
    sos_panel()
    st.divider()
    if st.button("← Back to Home", key="back_sos"):
        go("home")