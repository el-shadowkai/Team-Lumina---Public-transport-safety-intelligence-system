import streamlit as st

st.set_page_config(
    page_title="SafeSphere — Authority Dashboard",
    page_icon="🚔",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────────────────
# GLOBAL CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&family=JetBrains+Mono:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'JetBrains Mono', monospace;
    background: #020812;
    color: #c9d1e0;
}
.stApp { background: #020812; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1400px; }

/* ── scan-line atmosphere ── */
.stApp::before {
    content: '';
    position: fixed; top: 0; left: 0; right: 0; bottom: 0;
    background: repeating-linear-gradient(
        0deg,
        transparent,
        transparent 2px,
        rgba(0,255,180,0.012) 2px,
        rgba(0,255,180,0.012) 4px
    );
    pointer-events: none;
    z-index: 0;
}

/* ── header bar ── */
.auth-header {
    display: flex; align-items: center; justify-content: space-between;
    border-bottom: 1px solid rgba(0,255,180,0.18);
    padding-bottom: 1rem; margin-bottom: 1.6rem;
}
.auth-title {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.2rem; font-weight: 700;
    color: #00ffb4;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    text-shadow: 0 0 24px rgba(0,255,180,0.55);
}
.auth-sub {
    font-size: 0.68rem; color: #3a7a6a;
    letter-spacing: 0.2em; text-transform: uppercase; margin-top: 2px;
}
.live-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(0,255,180,0.08);
    border: 1px solid rgba(0,255,180,0.3);
    color: #00ffb4; font-size: 0.7rem;
    padding: 4px 12px; border-radius: 4px;
    letter-spacing: 0.12em; text-transform: uppercase;
    animation: pulse-badge 2s ease-in-out infinite;
}
.live-dot {
    width: 7px; height: 7px; border-radius: 50%;
    background: #00ffb4;
    animation: blink 1.1s ease-in-out infinite;
}
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.2} }
@keyframes pulse-badge { 0%,100%{box-shadow:0 0 0 0 rgba(0,255,180,0.3)} 50%{box-shadow:0 0 0 6px rgba(0,255,180,0)} }

/* ── stat cards ── */
.stat-row { display: flex; gap: 1rem; margin-bottom: 1.4rem; flex-wrap: wrap; }
.stat-card {
    flex: 1 1 140px;
    background: rgba(0,255,180,0.04);
    border: 1px solid rgba(0,255,180,0.14);
    border-radius: 8px;
    padding: 1rem 1.2rem;
    position: relative; overflow: hidden;
    transition: border-color 0.2s;
}
.stat-card:hover { border-color: rgba(0,255,180,0.4); }
.stat-card::after {
    content: ''; position: absolute; top: 0; left: 0;
    width: 3px; height: 100%;
    background: linear-gradient(180deg, #00ffb4, transparent);
}
.stat-card.red::after   { background: linear-gradient(180deg, #ff4444, transparent); }
.stat-card.amber::after { background: linear-gradient(180deg, #ffaa00, transparent); }
.stat-card.blue::after  { background: linear-gradient(180deg, #38bdf8, transparent); }
.stat-val {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.4rem; font-weight: 700;
    line-height: 1; color: #00ffb4;
}
.stat-card.red   .stat-val { color: #ff4444; }
.stat-card.amber .stat-val { color: #ffaa00; }
.stat-card.blue  .stat-val { color: #38bdf8; }
.stat-lbl { font-size: 0.65rem; color: #4a7a6a; letter-spacing: 0.14em; text-transform: uppercase; margin-top: 4px; }

/* ── alert table ── */
.alert-row {
    display: flex; align-items: center; gap: 0.8rem;
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 6px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.5rem;
    transition: all 0.2s;
    font-size: 0.82rem;
}
.alert-row:hover { background: rgba(0,255,180,0.04); border-color: rgba(0,255,180,0.2); }
.alert-row.sos   { border-left: 3px solid #ff4444; }
.alert-row.dev   { border-left: 3px solid #ffaa00; }
.alert-row.dist  { border-left: 3px solid #a78bfa; }
.alert-row.info  { border-left: 3px solid #38bdf8; }

.badge-sos  { background: rgba(255,68,68,0.15);  color: #ff4444;  border: 1px solid rgba(255,68,68,0.3);  padding: 2px 8px; border-radius: 4px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; }
.badge-dev  { background: rgba(255,170,0,0.12);  color: #ffaa00;  border: 1px solid rgba(255,170,0,0.3);  padding: 2px 8px; border-radius: 4px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; }
.badge-dist { background: rgba(167,139,250,0.12); color: #a78bfa; border: 1px solid rgba(167,139,250,0.3); padding: 2px 8px; border-radius: 4px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; }
.badge-info { background: rgba(56,189,248,0.12); color: #38bdf8;  border: 1px solid rgba(56,189,248,0.3);  padding: 2px 8px; border-radius: 4px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; }

.al-name  { font-weight: 600; color: #e2e8f0; min-width: 90px; }
.al-loc   { color: #64748b; flex: 1; }
.al-mode  { color: #475569; font-size: 0.72rem; }
.al-time  { color: #334155; font-size: 0.68rem; white-space: nowrap; }

/* ── section headers ── */
.section-hdr {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.72rem; font-weight: 600;
    color: #00ffb4; letter-spacing: 0.22em;
    text-transform: uppercase;
    border-bottom: 1px solid rgba(0,255,180,0.15);
    padding-bottom: 0.4rem; margin-bottom: 1rem;
}

/* ── incident detail card ── */
.detail-card {
    background: rgba(0,255,180,0.03);
    border: 1px solid rgba(0,255,180,0.15);
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.8rem;
    font-size: 0.82rem;
}
.detail-card .dk { color: #3a6a5a; font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.1em; }
.detail-card .dv { color: #e2e8f0; font-size: 0.9rem; font-weight: 500; margin-top: 2px; }

/* ── buttons ── */
div[data-testid="stButton"] > button {
    font-family: 'JetBrains Mono', monospace !important;
    border-radius: 6px !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.05em !important;
    transition: all 0.2s !important;
}
div[data-testid="stButton"] > button:hover { transform: translateY(-1px) !important; }

/* ── metrics ── */
[data-testid="metric-container"] {
    background: rgba(0,255,180,0.04);
    border: 1px solid rgba(0,255,180,0.12);
    border-radius: 8px; padding: 0.8rem;
}
[data-testid="stMetricValue"] { font-family: 'Rajdhani', sans-serif; color: #00ffb4; }

/* ── tabs ── */
.stTabs [data-baseweb="tab-list"] { gap: 4px; background: transparent; border-bottom: 1px solid rgba(0,255,180,0.15); }
.stTabs [data-baseweb="tab"] {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem; letter-spacing: 0.08em;
    background: transparent; color: #3a7a6a;
    border-radius: 4px 4px 0 0; padding: 6px 14px;
}
.stTabs [aria-selected="true"] { background: rgba(0,255,180,0.08) !important; color: #00ffb4 !important; border-bottom: 2px solid #00ffb4 !important; }

/* ── divider ── */
hr { border-color: rgba(0,255,180,0.1) !important; }

/* ── selectbox / text inputs ── */
.stSelectbox label, .stTextInput label { color: #3a7a6a !important; font-size: 0.72rem !important; letter-spacing: 0.1em !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# SESSION DEFAULTS
# ─────────────────────────────────────────────────────────────────────────────
import datetime, random, json, os, math
import pandas as pd
import folium
from streamlit_folium import st_folium

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

def _load_json(fname):
    try:
        with open(os.path.join(BASE_DIR, "data", fname)) as f:
            return json.load(f)
    except Exception:
        return []

def _load_csv(fname):
    try:
        return pd.read_csv(os.path.join(BASE_DIR, "data", fname))
    except Exception:
        return pd.DataFrame()

# ── Simulated alert feed ──────────────────────────────────────────────────────
ALERT_TYPES = [
    {"type": "SOS",               "badge_cls": "badge-sos",  "row_cls": "sos",  "icon": "🚨"},
    {"type": "Route Deviation",   "badge_cls": "badge-dev",  "row_cls": "dev",  "icon": "⚠️"},
    {"type": "Heart Rate Spike",  "badge_cls": "badge-dist", "row_cls": "dist", "icon": "❤️"},
    {"type": "High Risk Zone",    "badge_cls": "badge-info", "row_cls": "info", "icon": "🔴"},
]
NAMES      = ["Priya S.", "Kavya R.", "Ananya M.", "Deepa K.", "Meena V.", "Lakshmi P.", "Renu T.", "Sujatha N."]
LOCATIONS  = ["Gandhipuram", "Singanallur", "Ukkadam", "Peelamedu", "TownHall", "Thudiyalur", "Podanur", "Saravanampatti"]
MODES      = ["🚕 Taxi", "🚌 Bus 45B", "🚇 Metro Blue", "🚕 Taxi", "🚌 Bus 21G", "🚇 Metro Green"]

def _gen_alerts(n=12):
    now = datetime.datetime.now()
    alerts = []
    for i in range(n):
        at  = random.choice(ALERT_TYPES)
        loc = random.choice(LOCATIONS)
        alerts.append({
            "id":        f"ALT-{1000 + i}",
            "name":      random.choice(NAMES),
            "location":  loc,
            "mode":      random.choice(MODES),
            "type":      at["type"],
            "badge_cls": at["badge_cls"],
            "row_cls":   at["row_cls"],
            "icon":      at["icon"],
            "time":      (now - datetime.timedelta(minutes=random.randint(1, 90))).strftime("%H:%M"),
            "status":    random.choice(["ACTIVE", "ACTIVE", "ACTIVE", "RESOLVED"]),
            "hr":        random.randint(78, 130),
            "lat":       round(random.uniform(10.97, 11.09), 4),
            "lon":       round(random.uniform(76.93, 77.05), 4),
        })
    return sorted(alerts, key=lambda x: x["time"], reverse=True)

if "alerts" not in st.session_state:
    st.session_state["alerts"] = _gen_alerts()

alerts = st.session_state["alerts"]
active = [a for a in alerts if a["status"] == "ACTIVE"]

# ─────────────────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="auth-header">
  <div>
    <div class="auth-title">⬡ SafeSphere — Authority Command</div>
    <div class="auth-sub">Coimbatore Transport Safety Intelligence · {datetime.datetime.now().strftime("%d %b %Y")}</div>
  </div>
  <div class="live-badge">
    <div class="live-dot"></div>
    LIVE MONITORING
  </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# STAT STRIP
# ─────────────────────────────────────────────────────────────────────────────
sos_count  = sum(1 for a in active if a["type"] == "SOS")
dev_count  = sum(1 for a in active if a["type"] == "Route Deviation")
dist_count = sum(1 for a in active if a["type"] == "Heart Rate Spike")
zone_count = sum(1 for a in active if a["type"] == "High Risk Zone")

st.markdown(f"""
<div class="stat-row">
  <div class="stat-card red">
    <div class="stat-val">{sos_count}</div>
    <div class="stat-lbl">Active SOS</div>
  </div>
  <div class="stat-card amber">
    <div class="stat-val">{dev_count}</div>
    <div class="stat-lbl">Route Deviations</div>
  </div>
  <div class="stat-card">
    <div class="stat-val">{dist_count}</div>
    <div class="stat-lbl">Distress Signals</div>
  </div>
  <div class="stat-card blue">
    <div class="stat-val">{zone_count}</div>
    <div class="stat-lbl">Zone Alerts</div>
  </div>
  <div class="stat-card">
    <div class="stat-val">{len(active)}</div>
    <div class="stat-lbl">Total Active</div>
  </div>
  <div class="stat-card blue">
    <div class="stat-val">8</div>
    <div class="stat-lbl">Stations Online</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# MAIN TABS
# ─────────────────────────────────────────────────────────────────────────────
import sys, os
_DASH_DIR = os.path.dirname(os.path.abspath(__file__))
if _DASH_DIR not in sys.path:
    sys.path.append(_DASH_DIR)
from incidents    import show as show_incidents
from map_monitor  import show as show_map
from alert_system import show as show_alerts

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🚨  LIVE ALERTS",
    "🗺  INCIDENT MAP",
    "📋  INCIDENT LOG",
    "🔔  ALERT SYSTEM",
    "📊  ANALYTICS",
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — LIVE ALERTS
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    col_left, col_right = st.columns([3, 2], gap="large")

    with col_left:
        st.markdown('<div class="section-hdr">Active Incident Feed</div>', unsafe_allow_html=True)

        # Filter
        f_col1, f_col2 = st.columns(2)
        filter_type   = f_col1.selectbox("Filter by type", ["All", "SOS", "Route Deviation", "Heart Rate Spike", "High Risk Zone"])
        filter_mode   = f_col2.selectbox("Filter by mode", ["All", "🚕 Taxi", "🚌 Bus", "🚇 Metro"])

        filtered = active
        if filter_type != "All":
            filtered = [a for a in filtered if a["type"] == filter_type]
        if filter_mode != "All":
            filtered = [a for a in filtered if filter_mode.split()[0] in a["mode"]]

        if not filtered:
            st.info("No alerts match the current filter.")
        else:
            for a in filtered:
                st.markdown(f"""
                <div class="alert-row {a['row_cls']}">
                  <span style="font-size:1.1rem">{a['icon']}</span>
                  <span class="al-name">{a['name']}</span>
                  <span class="{a['badge_cls']}">{a['type']}</span>
                  <span class="al-loc">📍 {a['location']}</span>
                  <span class="al-mode">{a['mode']}</span>
                  <span class="al-time">{a['time']}</span>
                </div>
                """, unsafe_allow_html=True)

        st.divider()
        if st.button("🔄 Refresh Alert Feed", use_container_width=True):
            st.session_state["alerts"] = _gen_alerts()
            st.rerun()

    with col_right:
        st.markdown('<div class="section-hdr">Incident Detail</div>', unsafe_allow_html=True)

        if active:
            sel_id = st.selectbox(
                "Select Alert ID",
                [a["id"] for a in active[:10]],
            )
            sel = next((a for a in active if a["id"] == sel_id), active[0])

            # colour based on type
            accent = {"SOS": "#ff4444", "Route Deviation": "#ffaa00", "Heart Rate Spike": "#a78bfa", "High Risk Zone": "#38bdf8"}.get(sel["type"], "#00ffb4")

            st.markdown(f"""
            <div style="
                background: rgba(0,0,0,0.3);
                border: 1px solid {accent}44;
                border-left: 3px solid {accent};
                border-radius: 8px;
                padding: 1.2rem 1.4rem;
                font-size: 0.82rem;
            ">
              <div style="color:{accent}; font-family:'Rajdhani',sans-serif; font-size:1.1rem; font-weight:700; margin-bottom:0.8rem;">
                {sel['icon']}  {sel['type']}  —  {sel['id']}
              </div>
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.6rem;">
                <div><div class="dk">Passenger</div><div class="dv">{sel['name']}</div></div>
                <div><div class="dk">Mode</div><div class="dv">{sel['mode']}</div></div>
                <div><div class="dk">Location</div><div class="dv">{sel['location']}</div></div>
                <div><div class="dk">Time</div><div class="dv">{sel['time']}</div></div>
                <div><div class="dk">Heart Rate</div><div class="dv" style="color:#{'ff4444' if sel['hr']>105 else '00ffb4'}">{sel['hr']} BPM</div></div>
                <div><div class="dk">Status</div><div class="dv" style="color:#{'ff4444' if sel['status']=='ACTIVE' else '00ffb4'}">{sel['status']}</div></div>
                <div><div class="dk">Coordinates</div><div class="dv">{sel['lat']}, {sel['lon']}</div></div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            r1, r2 = st.columns(2)
            if r1.button("🚓 Dispatch Police", use_container_width=True, key=f"disp_{sel_id}"):
                st.success(f"Police dispatched to {sel['location']}")
            if r2.button("✅ Mark Resolved",   use_container_width=True, key=f"res_{sel_id}"):
                for a in st.session_state["alerts"]:
                    if a["id"] == sel_id:
                        a["status"] = "RESOLVED"
                st.success("Incident marked as resolved.")
                st.rerun()

            if st.button("🎙 Play Audio Evidence (Simulated)", use_container_width=True, key=f"aud_{sel_id}"):
                st.audio("https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3")


# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — INCIDENT MAP  (full page)
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    show_map()

with tab3:
    show_incidents()

with tab4:
    show_alerts()

# analytics becomes tab5
with tab5:
    st.markdown('<div class="section-hdr">Live Incident & Station Map</div>', unsafe_allow_html=True)

    police_stations = _load_json("police_stations.json")

    m = folium.Map(location=[11.0168, 76.9558], zoom_start=12, tiles="cartodbdark_matter")

    # Police stations
    for ps in police_stations:
        folium.Marker(
            location=[ps["lat"], ps["lon"]],
            popup=folium.Popup(f"<b>🚓 {ps['name']}</b>", max_width=200),
            icon=folium.Icon(color="blue", icon="shield", prefix="fa"),
        ).add_to(m)

    # Active incidents
    colors = {"SOS": "red", "Route Deviation": "orange", "Heart Rate Spike": "purple", "High Risk Zone": "cadetblue"}
    icons  = {"SOS": "exclamation",  "Route Deviation": "road",       "Heart Rate Spike": "heartbeat", "High Risk Zone": "warning"}

    for a in active:
        folium.Marker(
            location=[a["lat"], a["lon"]],
            popup=folium.Popup(
                f"<b>{a['icon']} {a['type']}</b><br>"
                f"Passenger: {a['name']}<br>"
                f"Mode: {a['mode']}<br>"
                f"HR: {a['hr']} BPM<br>"
                f"Time: {a['time']}",
                max_width=220,
            ),
            icon=folium.Icon(
                color=colors.get(a["type"], "red"),
                icon=icons.get(a["type"], "exclamation"),
                prefix="fa",
            ),
        ).add_to(m)

    # Risk zone circles
    risk_zones = [
        ([11.0150, 77.0000], "red",    "🔴 Singanallur — High Risk"),
        ([10.9980, 76.9550], "red",    "🔴 Ukkadam — High Risk"),
        ([11.0250, 76.9800], "orange", "🟡 Peelamedu — Moderate"),
        ([11.0168, 76.9558], "green",  "🟢 Gandhipuram — Safe"),
        ([11.0800, 76.9950], "green",  "🟢 Saravanampatti — Safe"),
    ]
    for loc, color, label in risk_zones:
        folium.Circle(location=loc, radius=350, color=color, fill=True, fill_opacity=0.15, popup=label).add_to(m)

    st_folium(m, width=None, height=560, returned_objects=[])

    st.caption(
        "🔵 Blue markers = Police stations  |  🔴 Red = SOS  |  🟠 Orange = Route Deviation  |  🟣 Purple = Distress  |  Circles = Risk Zones"
    )


with tab5:
    st.markdown('<div class="section-hdr">Incident Analytics</div>', unsafe_allow_html=True)

    import numpy as np

    a_col1, a_col2 = st.columns(2)

    with a_col1:
        # Alerts by type
        type_counts = pd.Series([a["type"] for a in alerts]).value_counts().reset_index()
        type_counts.columns = ["Type", "Count"]
        st.subheader("Alerts by Type")
        st.bar_chart(type_counts.set_index("Type")["Count"])

    with a_col2:
        # Alerts by location
        loc_counts = pd.Series([a["location"] for a in alerts]).value_counts().reset_index()
        loc_counts.columns = ["Location", "Count"]
        st.subheader("Alerts by Location")
        st.bar_chart(loc_counts.set_index("Location")["Count"])

    st.divider()

    a_col3, a_col4 = st.columns(2)

    with a_col3:
        # Mode breakdown
        mode_counts = pd.Series([a["mode"].split()[0] + " " + a["mode"].split()[1] for a in alerts]).value_counts().reset_index()
        mode_counts.columns = ["Mode", "Count"]
        st.subheader("Alerts by Transport Mode")
        st.bar_chart(mode_counts.set_index("Mode")["Count"])

    with a_col4:
        # Heart rate distribution
        hrs = [a["hr"] for a in alerts]
        hr_df = pd.DataFrame({"Heart Rate (BPM)": hrs})
        st.subheader("Heart Rate Distribution")
        st.bar_chart(hr_df["Heart Rate (BPM)"].value_counts().sort_index())

    st.divider()

    # Summary metrics
    st.subheader("Summary Statistics")
    s1, s2, s3, s4, s5 = st.columns(5)
    s1.metric("Total Incidents",  len(alerts))
    s2.metric("Active",           len(active))
    s3.metric("Resolved",         len(alerts) - len(active))
    s4.metric("Avg Heart Rate",   f"{int(np.mean([a['hr'] for a in alerts]))} BPM")
    s5.metric("SOS Rate",         f"{round(sos_count/max(len(active),1)*100)}%")