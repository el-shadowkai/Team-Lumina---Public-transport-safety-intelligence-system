import streamlit as st
import time

st.set_page_config(
    page_title="SafeSphere — Authority Dashboard",
    page_icon="🚔",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Initialize session state for UI persistence during refreshes
if "selected_alert_id" not in st.session_state:
    st.session_state.selected_alert_id = None

# Smooth refresh with CSS transitions - reduces visual flicker
st.markdown("""
<style>
/* Smooth transitions for all elements to reduce flicker during refresh */
body, .block-container, .stApp { 
    transition: opacity 0.3s ease-in-out;
    animation: smoothLoad 0.3s ease-out;
}
@keyframes smoothLoad { 
    from { opacity: 0.98; transform: translateY(2px); } 
    to { opacity: 1; transform: translateY(0); } 
}

/* Prevent layout shift during updates */
.metric-card, .stat-card, .alert-row {
    will-change: transform;
    backface-visibility: hidden;
}

/* Smooth content updates */
[data-testid="element-container"] {
    transition: all 0.2s ease-in-out;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# GLOBAL CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'JetBrains Mono', monospace;
    background: #0f172a; /* Dark background */
    color: #e2e8f0;
}
.stApp { background: #0f172a; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1400px; }

/* ── Deep Atmospheric Background ── */
.stApp::before {
    content: '';
    position: fixed; inset: 0;
    background: 
        radial-gradient(circle at 50% 0%, rgba(0, 229, 255, 0.05), transparent 50%),
        radial-gradient(circle at 10% 90%, rgba(252, 61, 33, 0.05), transparent 40%),
        repeating-linear-gradient(
            0deg,
            transparent,
            transparent 2px,
            rgba(255,255,255,0.02) 2px,
            rgba(255,255,255,0.02) 4px
        );
    pointer-events: none;
    z-index: 0;
}

/* ── header bar ── */
.auth-header {
    display: flex; align-items: center; justify-content: space-between;
    border-bottom: 1px solid rgba(0, 229, 255, 0.2);
    padding-bottom: 1rem; margin-bottom: 1.8rem;
    position: relative;
}
.auth-header::after {
    content: ''; position: absolute; bottom: -1px; left: 0; width: 300px; height: 1px;
    background: linear-gradient(90deg, #00e5ff, transparent);
}
.auth-title {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.2rem; font-weight: 700;
    color: #00e5ff;
    letter-spacing: 0.15em;
    text-transform: uppercase;
}
.auth-sub {
    font-size: 0.68rem; color: #cbd5e1;
    letter-spacing: 0.2em; text-transform: uppercase; margin-top: 2px;
}
.live-badge {
    display: inline-flex; align-items: center; gap: 8px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #059669; font-size: 0.7rem; font-weight: 700;
    padding: 6px 14px; border-radius: 2px;
    letter-spacing: 0.15em; text-transform: uppercase;
    box-shadow: 0 2px 4px rgba(16, 185, 129, 0.05);
}
.live-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: #059669;
    box-shadow: 0 0 8px rgba(5,150,105,0.8);
    animation: blink 1.1s ease-in-out infinite;
}
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.3} }

/* ── stat cards ── */
.stat-row { display: flex; gap: 1rem; margin-bottom: 1.6rem; flex-wrap: wrap; }
.stat-card {
    flex: 1 1 140px;
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 4px;
    padding: 1rem 1.2rem;
    position: relative; overflow: hidden;
    transition: all 0.3s;
    box-shadow: 0 2px 4px rgba(0,0,0,0.3);
}
.stat-card:hover { 
    transform: translateY(-2px);
    border-color: #00e5ff;
    box-shadow: 0 8px 15px rgba(0, 229, 255, 0.1); 
}
.stat-card::after {
    content: ''; position: absolute; top: 0; left: 0;
    width: 4px; height: 100%;
    background: #00e5ff;
}
.stat-card.red::after   { background: #fc3d21; }
.stat-card.amber::after { background: #d97706; }
.stat-card.blue::after  { background: #4f46e5; }
.stat-val {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.6rem; font-weight: 700;
    line-height: 1; color: #e2e8f0;
}
.stat-card.red   .stat-val { color: #dc2626; }
.stat-card.amber .stat-val { color: #d97706; }
.stat-card.blue  .stat-val { color: #4f46e5; }
.stat-lbl { font-size: 0.65rem; color: #cbd5e1; letter-spacing: 0.14em; text-transform: uppercase; margin-top: 6px; font-weight: 600; }

/* ── alert table ── */
.alert-row {
    display: flex; align-items: center; gap: 0.8rem;
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 4px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.5rem;
    transition: all 0.2s;
    font-size: 0.82rem;
    color: #e2e8f0;
}
.alert-row:hover { background: #334155; border-color: #00e5ff; box-shadow: 0 2px 4px rgba(0, 229, 255, 0.1); }
.alert-row.sos   { border-left: 4px solid #fc3d21; background: linear-gradient(90deg, rgba(252,61,33,0.1) 0%, transparent 100%); }
.alert-row.dev   { border-left: 4px solid #f59e0b; background: linear-gradient(90deg, rgba(245,158,11,0.1) 0%, transparent 100%); }
.alert-row.dist  { border-left: 4px solid #8b5cf6; background: linear-gradient(90deg, rgba(139,92,246,0.1) 0%, transparent 100%); }
.alert-row.info  { border-left: 4px solid #00e5ff; }

.badge-sos  { background: rgba(252,61,33,0.1); color: #dc2626; border: 1px solid rgba(252,61,33,0.2); padding: 2px 8px; border-radius: 2px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; font-weight:700; }
.badge-dev  { background: rgba(245,158,11,0.1); color: #d97706; border: 1px solid rgba(245,158,11,0.2); padding: 2px 8px; border-radius: 2px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; font-weight:700; }
.badge-dist { background: rgba(139,92,246,0.1); color: #7c3aed; border: 1px solid rgba(139,92,246,0.2); padding: 2px 8px; border-radius: 2px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; font-weight:700; }
.badge-info { background: rgba(2,132,199,0.1); color: #0284c7; border: 1px solid rgba(2,132,199,0.2); padding: 2px 8px; border-radius: 2px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; font-weight:700; }

.al-name  { font-weight: 700; color: #00e5ff; min-width: 90px; }
.al-loc   { color: #cbd5e1; flex: 1; }
.al-mode  { color: #94a3b8; font-size: 0.72rem; }
.al-time  { color: #64748b; font-size: 0.68rem; white-space: nowrap; }

/* ── section headers ── */
.section-hdr {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.8rem; font-weight: 700;
    color: #00e5ff; letter-spacing: 0.25em;
    text-transform: uppercase;
    border-bottom: 1px solid #334155;
    padding-bottom: 0.4rem; margin-bottom: 1rem;
}

/* ── buttons ── */
div[data-testid="stButton"] > button {
    font-family: 'JetBrains Mono', monospace !important;
    border-radius: 2px !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.1em !important;
    transition: all 0.3s !important;
    background: #1e293b;
    border: 1px solid #334155;
    color: #00e5ff;
    font-weight: 600;
    text-transform: uppercase;
}
div[data-testid="stButton"] > button:hover { 
    transform: translateY(-2px) !important; 
    box-shadow: 0 4px 10px rgba(0, 229, 255, 0.2) !important; 
    border-color: #00e5ff; 
    background: rgba(0, 229, 255, 0.05);
}

/* ── tabs ── */
.stTabs [data-baseweb="tab-list"] { gap: 8px; background: transparent; border-bottom: 1px solid #334155; }
.stTabs [data-baseweb="tab"] {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem; letter-spacing: 0.1em;
    background: transparent; color: #94a3b8;
    border-radius: 2px 2px 0 0; padding: 8px 16px;
    font-weight: 600; border: 1px solid transparent; border-bottom: none;
    text-transform: uppercase;
}
.stTabs [aria-selected="true"] { 
    background: rgba(0, 229, 255, 0.05) !important; 
    color: #00e5ff !important; 
    border: 1px solid rgba(0, 229, 255, 0.2) !important; 
    border-bottom: 2px solid #00e5ff !important; 
}

/* ── divider ── */
hr { border-color: #334155 !important; }

/* ── selectbox / text inputs ── */
.stSelectbox label, .stTextInput label { color: #cbd5e1 !important; font-size: 0.72rem !important; letter-spacing: 0.15em !important; font-weight: 600 !important; text-transform: uppercase; }
.stSelectbox [data-baseweb="select"] > div { background: #1e293b; border: 1px solid #334155; color: #e2e8f0; }

/* ── smooth map transitions ── */
[data-testid="stIFrame"] {
    transition: opacity 0.3s ease-in-out !important;
    animation: mapFadeIn 0.4s ease-out;
}
@keyframes mapFadeIn {
    from { opacity: 0.95; }
    to { opacity: 1; }
}
.folium-map {
    will-change: opacity;
    backface-visibility: hidden;
}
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

# ── Cached map builders for smooth rendering (prevent flicker) ────────────────
@st.cache_data(ttl=2)  # Cache for 2 seconds to allow updates but prevent flicker
def build_small_zone_map(zone_lat_lon, zone_color, sel_location):
    """Build map for risk zone with smoother transitions"""
    m_small = folium.Map(location=zone_lat_lon, zoom_start=14, tiles="cartodbpositron")
    folium.Circle(
        location=zone_lat_lon,
        radius=380,
        color=zone_color,
        fill=True,
        fill_opacity=0.15,
        tooltip=sel_location + ' Risk Area'
    ).add_to(m_small)
    return m_small

@st.cache_data(ttl=2)  # Cache for 2 seconds to allow updates but prevent flicker
def build_incident_map(active_alerts, police_stations):
    """Build main incident map with all markers"""
    m = folium.Map(location=[11.0168, 76.9558], zoom_start=12, tiles="cartodbpositron")
    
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

    for a in active_alerts:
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

    # Risk zones
    risk_zones = [
        ([11.0150, 77.0000], "red",    "🔴 Singanallur — High Risk"),
        ([10.9980, 76.9550], "red",    "🔴 Ukkadam — High Risk"),
        ([11.0250, 76.9800], "orange", "🟡 Peelamedu — Moderate"),
        ([11.0168, 76.9558], "green",  "🟢 Gandhipuram — Safe"),
        ([11.0800, 76.9950], "green",  "🟢 Saravanampatti — Safe"),
    ]
    for loc, color, label in risk_zones:
        folium.Circle(location=loc, radius=350, color=color, fill=True, fill_opacity=0.15, popup=label).add_to(m)

    return m

# ── Live database query ───────────────────────────────────────────────────────
ALERT_TYPES = {
    "SOS":               {"badge_cls": "badge-sos",  "row_cls": "sos",  "icon": "🚨"},
    "Route Deviation":   {"badge_cls": "badge-dev",  "row_cls": "dev",  "icon": "⚠️"},
    "Heart Rate Spike":  {"badge_cls": "badge-dist", "row_cls": "dist", "icon": "❤️"},
    "High Risk Zone":    {"badge_cls": "badge-info", "row_cls": "info", "icon": "🔴"},
}

import sys
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from backend.database.db import get_db
from backend.database.models import Alert, Trip, WearableData

alerts = []
with get_db() as db:
    for a in db.query(Alert).all():
        u = a.user
        t = a.trip
        
        mode_raw = t.transport_mode.upper() if t and t.transport_mode else "UNKNOWN"
        if "TAXI" in mode_raw: mode = "🚕 Taxi"
        elif "BUS" in mode_raw: mode = "🚌 Bus"
        elif "METRO" in mode_raw: mode = "🚇 Metro"
        else: mode = "❓ Unknown"

        hr = 100
        loc = "Live Area"
        if t and t.start_location:
            loc = t.start_location
            
        w = db.query(WearableData).filter(WearableData.user_id == a.user_id).first()
        if w: hr = w.heart_rate

        at = ALERT_TYPES.get(a.alert_type, {"badge_cls": "badge-info", "row_cls": "info", "icon": "🔴"})

        alerts.append({
            "id":        f"ALT-{a.alert_id:04d}",
            "name":      u.name if u else "Unknown",
            "location":  loc,
            "mode":      mode,
            "type":      a.alert_type,
            "badge_cls": at["badge_cls"],
            "row_cls":   at["row_cls"],
            "icon":      at["icon"],
            "time":      a.created_at.strftime("%H:%M"),
            "status":    a.status,
            "hr":        hr,
            "lat":       round(a.latitude, 4) if a.latitude else 0,
            "lon":       round(a.longitude, 4) if a.longitude else 0,
        })
    alerts = sorted(alerts, key=lambda x: x["time"], reverse=True)

active = [a for a in alerts if a["status"] == "ACTIVE"]

# Play siren and Voice Announcement automatically if there are any active SOS alerts
if any(a["type"] == "SOS" for a in active):
    st.markdown(
        """
        <audio autoplay loop>
            <source src="https://assets.mixkit.co/active_storage/sfx/933/933-preview.mp3" type="audio/mpeg">
        </audio>
        <script>
            // Use Web Speech API for the "voice" component on the dashboard
            if (!window.sosEmergencyVoicePlayed) {
                let utterance = new SpeechSynthesisUtterance("Attention command center. Critical SOS alert detected. Immediate response required.");
                utterance.rate = 1.0;
                utterance.pitch = 1.1;
                window.speechSynthesis.speak(utterance);
                window.sosEmergencyVoicePlayed = true;
            }
        </script>
        """,
        unsafe_allow_html=True
    )
else:
    # Reset voice lock when clear
    st.markdown("<script>window.sosEmergencyVoicePlayed = false;</script>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# HEADER WITH REFRESH CONTROL
# ─────────────────────────────────────────────────────────────────────────────
header_col1, header_col2 = st.columns([1, 0.2])

with header_col1:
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

with header_col2:
    # Manual refresh button for smooth updates
    if st.button("🔄 Refresh", key="manual_refresh_btn", use_container_width=True):
        st.rerun()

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
tabs = st.tabs([
    "🚨  LIVE ALERTS", 
    "🗺  INCIDENT MAP", 
    "📋  INCIDENT LOG", 
    "🔔  ALERT SYSTEM", 
    "📊  ANALYTICS"
])
tab1, tab2, tab3, tab4, tab5 = tabs

def show_map():
    import map_monitor
    map_monitor.show()

def show_incidents():
    import incidents
    incidents.show()

def show_alerts():
    import alert_system
    alert_system.show()

with tab1:
    col_left, col_right = st.columns([1.8, 1.2])

    with col_left:
        st.markdown('<div class="section-hdr">Active Alert Queue</div>', unsafe_allow_html=True)
        if not active:
            st.info("🟢 System Clear: No active emergency alerts.")
        else:
            for a in active:
                st.markdown(f"""
                <div class="alert-row {a['row_cls']}">
                    <div class="badge {a['badge_cls']}">{a['type'].upper()}</div>
                    <div class="al-name">{a['name']}</div>
                    <div class="al-loc">📍 {a['location']}</div>
                    <div class="al-mode">{a['mode']}</div>
                    <div class="al-time">{a['time']}</div>
                </div>
                """, unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="section-hdr">Passenger Detail</div>',
                    unsafe_allow_html=True)

        if active:
            current_sel = st.session_state.get("selected_alert_id")
            idx = 0
            active_ids = [a["id"] for a in active]
            if current_sel in active_ids:
                idx = active_ids.index(current_sel)

            sel_id = st.selectbox(
                "Select Alert ID",
                active_ids,
                index=idx,
            )
            st.session_state["selected_alert_id"] = sel_id
            sel = next((a for a in active if a["id"] == sel_id), active[0])

            accent = {"SOS": "#ef4444", "Route Deviation": "#f59e0b", "Heart Rate Spike": "#8b5cf6", "High Risk Zone": "#0ea5e9"}.get(sel["type"], "#2563eb")

            # Find nearest police station
            nearest_ps_name = "Nearest Police Station"
            try:
                ps_data = _load_json("police_stations.json")
                if ps_data:
                    def _hav(lat1, lon1, lat2, lon2):
                        R = 6371; dl = math.radians(lat2-lat1); dln = math.radians(lon2-lon1)
                        a = math.sin(dl/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dln/2)**2
                        return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
                    nearest = min(ps_data, key=lambda s: _hav(sel['lat'], sel['lon'], s["lat"], s["lon"]))
                    nearest_ps_name = nearest["name"]
            except Exception:
                pass

            st.markdown(f"""
            <div style="
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-left: 4px solid {accent};
                border-radius: 8px;
                padding: 1.4rem 1.6rem;
                font-size: 0.85rem;
                box-shadow: 0 4px 15px rgba(0,0,0,0.05);
            ">
              <div style="color:{accent}; font-family:'Rajdhani',sans-serif; font-size:1.3rem; font-weight:700; margin-bottom:1rem;">
                {sel['icon']}  {sel['type']}  —  {sel['id']}
              </div>
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.8rem;">
                <div><div class="dk" style="color:#64748b;font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;">Passenger</div><div class="dv" style="color:#0f172a;font-size:0.95rem;font-weight:700;">{sel['name']}</div></div>
                <div><div class="dk" style="color:#64748b;font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;">Mode</div><div class="dv" style="color:#0f172a;font-size:0.95rem;font-weight:700;">{sel['mode']}</div></div>
                <div><div class="dk" style="color:#64748b;font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;">Location</div><div class="dv" style="color:#0f172a;font-size:0.95rem;font-weight:700;">{sel['location']}</div></div>
                <div><div class="dk" style="color:#64748b;font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;">Time</div><div class="dv" style="color:#0f172a;font-size:0.95rem;font-weight:700;">{sel['time']}</div></div>
                <div><div class="dk" style="color:#64748b;font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;">Heart Rate</div><div class="dv" style="font-size:0.95rem;font-weight:700;color:#{'ef4444' if sel['hr']>105 else '10b981'};">{sel['hr']} BPM</div></div>
                <div><div class="dk" style="color:#64748b;font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;">Nearest Police</div><div class="dv" style="font-size:0.95rem;font-weight:700;color:#2563eb;">🚓 {nearest_ps_name}</div></div>
                <div><div class="dk" style="color:#64748b;font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;">Status</div><div class="dv" style="font-size:0.95rem;font-weight:700;color:#{'ef4444' if sel['status']=='ACTIVE' else '10b981'}">{sel['status']}</div></div>
                <div><div class="dk" style="color:#64748b;font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;">Coordinates</div><div class="dv" style="color:#0f172a;font-size:0.95rem;font-weight:700;">{sel['lat']}, {sel['lon']}</div></div>
              </div>
            </div>""", unsafe_allow_html=True)

            # Mini Map
            st.markdown(f"<div style='font-size:0.75rem; font-weight:700; color:#64748b; margin-top:0.8rem; margin-bottom:0.4rem; text-transform:uppercase; letter-spacing:0.08em;'>📍 Live Area Tracker — {sel['location']}</div>", unsafe_allow_html=True)
            
            from map_monitor import RISK_ZONES
            zone_color = "gray"
            zone_lat_lon = [sel['lat'], sel['lon']]
            
            for rz in RISK_ZONES:
                if sel['location'] in rz['label']:
                    zone_color = rz['color']
                    zone_lat_lon = [rz['lat'], rz['lon']]
                    break

            m_small = build_small_zone_map(tuple(zone_lat_lon), zone_color, sel['location'])
            
            # Show all active users in that area
            for a_inf in active:
                if a_inf['location'] == sel['location']:
                    icon_color = "red" if a_inf['type'] == "SOS" else ("orange" if a_inf['type'] == "Route Deviation" else "blue")
                    folium.Marker(
                        [a_inf['lat'], a_inf['lon']],
                        popup=f"{a_inf['name']} ({a_inf['type']})",
                        icon=folium.Icon(color=icon_color, icon="user", prefix="fa")
                    ).add_to(m_small)
            
            # Use key to prevent flicker on rerun
            st_folium(m_small, width=None, height=220, returned_objects=[], key=f"zone_map_{sel_id}")

            st.markdown("<br>", unsafe_allow_html=True)
            r1, r2 = st.columns(2)
            if r1.button("🚓 Dispatch Police", use_container_width=True, key=f"disp_{sel_id}"):
                st.success(f"Police dispatched from {nearest_ps_name} to {sel['location']}")
            if r2.button("✅ Mark Resolved",   use_container_width=True, key=f"res_{sel_id}"):
                with get_db() as db:
                    actual_id = int(sel_id.replace("ALT-", ""))
                    db_alert = db.query(Alert).filter(Alert.alert_id == actual_id).first()
                    if db_alert:
                        db_alert.status = "RESOLVED"
                        db.commit()
                st.success("Incident marked as resolved.")
                st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 — INCIDENT MAP
# ─────────────────────────────────────────────────────────────────────────────
with tab2:
    show_map()

# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 — INCIDENT LOG
# ─────────────────────────────────────────────────────────────────────────────
with tab3:
    show_incidents()

# ─────────────────────────────────────────────────────────────────────────────
# TAB 4 — ALERT SYSTEM
# ─────────────────────────────────────────────────────────────────────────────
with tab4:
    show_alerts()

# ─────────────────────────────────────────────────────────────────────────────
# TAB 5 — ANALYTICS
# ─────────────────────────────────────────────────────────────────────────────
with tab5:
    st.markdown('<div class="section-hdr">Live Incident & Station Map</div>', unsafe_allow_html=True)

    police_stations = _load_json("police_stations.json")
    
    # Convert to tuple for caching (hashable)
    active_tuple = tuple(tuple(a.items()) for a in active)
    police_tuple = tuple(tuple(p.items()) for p in police_stations)

    # Use cached map builder for smooth rendering
    m = build_incident_map(active, police_stations)

    # Use key to prevent flicker on rerun
    st_folium(m, width=None, height=560, returned_objects=[], key="main_incident_map")

    st.caption(
        "🔵 Blue markers = Police stations  |  🔴 Red = SOS  |  🟠 Orange = Route Deviation  |  🟣 Purple = Distress  |  Circles = Risk Zones"
    )


with tab5:
    st.markdown('<div class="section-hdr">Incident Analytics</div>', unsafe_allow_html=True)

    import numpy as np
    import plotly.express as px

    a_col1, a_col2 = st.columns(2)

    with a_col1:
        # Alerts by type
        type_counts = pd.Series([a["type"] for a in alerts]).value_counts().reset_index()
        type_counts.columns = ["Type", "Count"]
        
        fig1 = px.pie(
            type_counts, values='Count', names='Type', hole=0.5, 
            title="Incident Classification",
            color_discrete_sequence=["#ef4444", "#f59e0b", "#0ea5e9", "#8b5cf6"]
        )
        fig1.update_layout(margin=dict(t=40, b=10, l=10, r=10), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#475569', family="JetBrains Mono"))
        st.plotly_chart(fig1, use_container_width=True)

    with a_col2:
        # Alerts by location
        loc_counts = pd.Series([a["location"] for a in alerts]).value_counts().reset_index()
        loc_counts.columns = ["Location", "Count"]
        
        fig2 = px.bar(
            loc_counts, x='Count', y='Location', orientation='h', 
            title="City Risk Hotspots",
            color='Count', color_continuous_scale='Blues'
        )
        fig2.update_layout(margin=dict(t=40, b=10, l=10, r=10), yaxis={'categoryorder':'total ascending'}, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#475569', family="JetBrains Mono"))
        fig2.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(148, 163, 184, 0.2)')
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    a_col3, a_col4 = st.columns(2)

    with a_col3:
        # Mode breakdown
        def get_mode_label(m):
            parts = str(m).split()
            return parts[0] + " " + parts[1] if len(parts) >= 2 else str(m)
        mode_counts = pd.Series([get_mode_label(a["mode"]) for a in alerts]).value_counts().reset_index()
        mode_counts.columns = ["Mode", "Count"]
        
        fig3 = px.pie(
            mode_counts, values='Count', names='Mode', hole=0.4, 
            title="Transport Mode Breakdown",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig3.update_layout(margin=dict(t=40, b=10, l=10, r=10), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#475569', family="JetBrains Mono"))
        st.plotly_chart(fig3, use_container_width=True)

    with a_col4:
        # Heart rate distribution
        hrs = [a["hr"] for a in alerts]
        fig4 = px.histogram(
            x=hrs, nbins=15, 
            title="Biometric Stress Matrix (BPM)",
            labels={'x': 'Heart Rate (BPM)', 'y': 'Frequency'},
            color_discrete_sequence=['#8b5cf6']
        )
        fig4.update_layout(margin=dict(t=40, b=10, l=10, r=10), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#475569', family="JetBrains Mono"))
        fig4.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(148, 163, 184, 0.2)')
        st.plotly_chart(fig4, use_container_width=True)

    st.divider()

    # Summary metrics
    st.markdown('<div class="section-hdr">System Diagnostics</div>', unsafe_allow_html=True)
    
    sos_count = len([a for a in active if a["type"] == "SOS"])
    avg_hr = int(np.mean([a['hr'] for a in alerts])) if alerts else 0
    sos_rate = round((sos_count / max(len(active), 1)) * 100)
    
    s1, s2, s3, s4, s5 = st.columns(5)
    s1.metric("Total Incidents Logged", len(alerts))
    s2.metric("Active Events",          len(active))
    s3.metric("Resolved Cases",         len(alerts) - len(active))
    s4.metric("Average Stress (HR)",    f"{avg_hr} BPM")
    s5.metric("Critical SOS Index",     f"{sos_rate}%")

import time
time.sleep(2)
st.rerun()
