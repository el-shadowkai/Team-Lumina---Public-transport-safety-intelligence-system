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
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

html, body, [class*="css"]  { font-family: 'JetBrains Mono', monospace; }
.stApp {
    background: 
        radial-gradient(circle at 10% 10%, rgba(11, 61, 145, 0.1), transparent 40%),
        radial-gradient(circle at 90% 80%, rgba(252, 61, 33, 0.1), transparent 40%),
        #0f172a; /* Dark background */
    color: #e2e8f0;
}

/* ── hide default chrome ──────────────── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem; padding-bottom: 4rem; max-width: 1200px; }

/* ── hero title ───────────────────────── */
.hero-title {
    font-family: 'Rajdhani', sans-serif;
    font-size: 5rem;
    font-weight: 700;
    color: #00e5ff; /* Cyan for dark mode */
    text-transform: uppercase;
    letter-spacing: -0.02em;
    line-height: 1.1;
    margin: 0;
    text-shadow: 0 4px 15px rgba(0, 229, 255, 0.15);
}

.hero-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.1rem;
    color: #cbd5e1;
    margin-top: 0.8rem;
    letter-spacing: 0.05em;
    font-weight: 500;
}

/* ── pill badge ───────────────────────── */
.badge {
    display: inline-flex;
    align-items: center;
    background: rgba(0, 229, 255, 0.1);
    border: 1px solid rgba(0, 229, 255, 0.3);
    color: #00e5ff;
    font-size: 0.8rem;
    font-family: 'Rajdhani', sans-serif;
    font-weight: 700;
    letter-spacing: 0.2em;
    padding: 8px 18px;
    border-radius: 4px;
    text-transform: uppercase;
    margin-bottom: 1.2rem;
}

/* ── transport cards ──────────────────── */
.card-grid { display: flex; gap: 1.6rem; flex-wrap: wrap; margin: 2rem 0; }

.t-card {
    flex: 1 1 200px;
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 4px;
    padding: 2.5rem 1.6rem;
    text-align: center;
    cursor: pointer;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
    box-shadow: 0 4px 6px rgba(0,0,0,0.3);
}
.t-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    background: #00e5ff;
    transition: 0.3s;
}
.t-card:hover {
    border-color: #00e5ff;
    transform: translateY(-4px);
    box-shadow: 0 12px 20px rgba(0, 229, 255, 0.1);
}
.t-card .icon  { 
    font-size: 3.5rem; 
    margin-bottom: 1.2rem; 
    display: inline-block;
    transition: transform 0.4s ease;
}
.t-card:hover .icon { transform: scale(1.1); filter: drop-shadow(0 4px 8px rgba(0, 229, 255, 0.2));}

.t-card .label {
    font-family: 'Rajdhani', sans-serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: #00e5ff;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}
.t-card .desc  { font-size: 0.8rem; color: #cbd5e1; margin-top: 0.6rem; line-height: 1.5; font-weight: 400;}

/* ── stat strip ───────────────────────── */
.stat-strip {
    display: flex; gap: 1rem; flex-wrap: wrap;
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 4px;
    padding: 1.8rem;
    margin: 1.8rem 0;
    box-shadow: 0 2px 4px rgba(0,0,0,0.3);
}
.stat-item { text-align: center; flex: 1 1 100px; border-right: 1px solid #334155; }
.stat-item:last-child { border-right: none; }
.stat-val  { 
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.2rem; 
    font-weight: 700; 
    color: #00e5ff; 
}
.stat-lbl  { font-family: 'JetBrains Mono', monospace; font-size: 0.7rem; color: #cbd5e1; text-transform: uppercase; letter-spacing: 0.2em; font-weight: 600; margin-top: 6px;}

/* ── buttons ─────────────────────────── */
div[data-testid="stButton"] > button {
    font-family: 'Rajdhani', sans-serif !important;
    border-radius: 2px !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase;
    transition: all 0.3s ease !important;
    background: #1e293b;
    border: 1px solid #334155;
    color: #00e5ff;
    padding: 0.5rem 1rem !important;
}
div[data-testid="stButton"] > button:hover {
    background: rgba(0, 229, 255, 0.1);
    box-shadow: 0 4px 10px rgba(0, 229, 255, 0.2) !important;
    border-color: #00e5ff;
}
div[data-testid="stButton"] > button[kind="primary"] {
    background: #fc3d21; /* NASA Red */
    border: none;
    color: #000000;
    box-shadow: 0 4px 10px rgba(252, 61, 33, 0.3);
}
div[data-testid="stButton"] > button[kind="primary"]:hover {
    background: #e02e12;
    box-shadow: 0 6px 15px rgba(252, 61, 33, 0.4) !important;
    color: #000000;
}

/* ── Hero SOS button modifier ── */
.hero-sos-btn > div > button {
    font-size: 1.4rem !important;
    padding: 1.5rem !important;
    border-radius: 4px !important;
    animation: sos-pulse-light 2s infinite;
}
@keyframes sos-pulse-light {
    0% { box-shadow: 0 0 0 0 rgba(252, 61, 33, 0.4); }
    70% { box-shadow: 0 0 0 20px rgba(252, 61, 33, 0); }
    100% { box-shadow: 0 0 0 0 rgba(252, 61, 33, 0); }
}

/* ── divider ──────────────────────────── */
hr { border-color: #334155 !important; margin: 2.5rem 0 !important; }

/* ── metrics ──────────────────────────── */
[data-testid="metric-container"] {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 4px;
    padding: 1.4rem;
    transition: all 0.3s ease;
    box-shadow: 0 2px 4px rgba(0,0,0,0.3);
}
[data-testid="metric-container"]:hover {
    box-shadow: 0 8px 15px rgba(0, 229, 255, 0.1);
    border-color: #00e5ff;
}
[data-testid="stMetricValue"] {
    font-family: 'Rajdhani', sans-serif;
    font-weight: 700;
    color: #00e5ff;
}
[data-testid="stMetricLabel"] {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem !important;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #cbd5e1 !important;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 600;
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
    st.session_state["is_auto_running"] = False
    st.session_state["metro_started"] = False
    st.session_state["metro_pos"] = 0
    st.session_state["metro_is_auto"] = False
    st.session_state["bus_started"] = False
    st.session_state["bus_pos"] = 0
    st.session_state["bus_is_auto"] = False
    st.session_state["bus_analysed"]  = False
    st.session_state["sos_active"]    = False
    st.session_state["critical_alert"] = None
    st.rerun()

# ─────────────────────────────────────────────
# HOME
# ─────────────────────────────────────────────
if st.session_state["page"] == "home":

    # ── Hero ──────────────────────────────────────────────────────────────────
    st.markdown('<div class="badge">AI-Powered Safety Platform</div>', unsafe_allow_html=True)
    st.markdown('<h1 class="hero-title">SafeSphere</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="hero-sub" style="margin-bottom: 2rem;">Real-time public transport safety intelligence for Coimbatore</p>',
        unsafe_allow_html=True,
    )

    # ── Emergency button (TOP) ────────────────────────────────────────────────
    st.markdown('<div class="hero-sos-btn">', unsafe_allow_html=True)
    if st.button(
        "🚨  ACTIVATE EMERGENCY SOS NOW",
        use_container_width=True,
        type="primary",
        key="btn_sos_top",
    ):
        go("sos")
    st.markdown('</div>', unsafe_allow_html=True)
    st.divider()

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
    col1, _ = st.columns([1, 4])
    if col1.button("⬅ BACK TO HUB", key="back_taxi_top", use_container_width=True):
        go("home")
    st.divider()
    from modes.taxi_mode import show as taxi_show
    taxi_show()

# ─────────────────────────────────────────────
# BUS
# ─────────────────────────────────────────────
elif st.session_state["page"] == "bus":
    col1, _ = st.columns([1, 4])
    if col1.button("⬅ BACK TO HUB", key="back_bus_top", use_container_width=True):
        go("home")
    st.divider()
    from modes.bus_mode import show as bus_show
    bus_show()

# ─────────────────────────────────────────────
# METRO
# ─────────────────────────────────────────────
elif st.session_state["page"] == "metro":
    col1, _ = st.columns([1, 4])
    if col1.button("⬅ BACK TO HUB", key="back_metro_top", use_container_width=True):
        go("home")
    st.divider()
    from modes.metro_mode import show as metro_show
    metro_show()

# ─────────────────────────────────────────────
# SOS
# ─────────────────────────────────────────────
elif st.session_state["page"] == "sos":
    col1, _ = st.columns([1, 4])
    if col1.button("⬅ BACK TO HUB", key="back_sos_top", use_container_width=True):
        go("home")
    st.divider()
    from components.sos_button import sos_panel
    st.title("🚨 Emergency Center")
    sos_panel()