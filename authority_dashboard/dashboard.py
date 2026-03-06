import streamlit as st
<<<<<<< HEAD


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
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'JetBrains Mono', monospace;
    background: #ffffff; /* Spacecraft White */
    color: #1e293b;
}
.stApp { background: #ffffff; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1400px; }

/* ── Deep Atmospheric Background ── */
.stApp::before {
    content: '';
    position: fixed; inset: 0;
    background: 
        radial-gradient(circle at 50% 0%, rgba(11, 61, 145, 0.05), transparent 50%),
        radial-gradient(circle at 10% 90%, rgba(252, 61, 33, 0.03), transparent 40%),
        repeating-linear-gradient(
            0deg,
            transparent,
            transparent 2px,
            rgba(0,0,0,0.015) 2px,
            rgba(0,0,0,0.015) 4px
        );
    pointer-events: none;
    z-index: 0;
}

/* ── header bar ── */
.auth-header {
    display: flex; align-items: center; justify-content: space-between;
    border-bottom: 1px solid rgba(11, 61, 145, 0.2);
    padding-bottom: 1rem; margin-bottom: 1.8rem;
    position: relative;
}
.auth-header::after {
    content: ''; position: absolute; bottom: -1px; left: 0; width: 300px; height: 1px;
    background: linear-gradient(90deg, #0b3d91, transparent);
}
.auth-title {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.2rem; font-weight: 700;
    color: #0b3d91;
    letter-spacing: 0.15em;
    text-transform: uppercase;
}
.auth-sub {
    font-size: 0.68rem; color: #64748b;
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
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 1rem 1.2rem;
    position: relative; overflow: hidden;
    transition: all 0.3s;
    box-shadow: 0 2px 4px rgba(0,0,0,0.02);
}
.stat-card:hover { 
    transform: translateY(-2px);
    border-color: #0b3d91;
    box-shadow: 0 8px 15px rgba(11, 61, 145, 0.1); 
}
.stat-card::after {
    content: ''; position: absolute; top: 0; left: 0;
    width: 4px; height: 100%;
    background: #0b3d91;
}
.stat-card.red::after   { background: #fc3d21; }
.stat-card.amber::after { background: #d97706; }
.stat-card.blue::after  { background: #4f46e5; }
.stat-val {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.6rem; font-weight: 700;
    line-height: 1; color: #1e293b;
}
.stat-card.red   .stat-val { color: #dc2626; }
.stat-card.amber .stat-val { color: #d97706; }
.stat-card.blue  .stat-val { color: #4f46e5; }
.stat-lbl { font-size: 0.65rem; color: #64748b; letter-spacing: 0.14em; text-transform: uppercase; margin-top: 6px; font-weight: 600; }

/* ── alert table ── */
.alert-row {
    display: flex; align-items: center; gap: 0.8rem;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 4px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.5rem;
    transition: all 0.2s;
    font-size: 0.82rem;
    color: #1e293b;
}
.alert-row:hover { background: #ffffff; border-color: #cbd5e1; box-shadow: 0 2px 4px rgba(0,0,0,0.02); }
.alert-row.sos   { border-left: 4px solid #fc3d21; background: linear-gradient(90deg, rgba(252,61,33,0.05) 0%, transparent 100%); }
.alert-row.dev   { border-left: 4px solid #f59e0b; background: linear-gradient(90deg, rgba(245,158,11,0.05) 0%, transparent 100%); }
.alert-row.dist  { border-left: 4px solid #8b5cf6; background: linear-gradient(90deg, rgba(139,92,246,0.05) 0%, transparent 100%); }
.alert-row.info  { border-left: 4px solid #0284c7; }

.badge-sos  { background: rgba(252,61,33,0.1); color: #dc2626; border: 1px solid rgba(252,61,33,0.2); padding: 2px 8px; border-radius: 2px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; font-weight:700; }
.badge-dev  { background: rgba(245,158,11,0.1); color: #d97706; border: 1px solid rgba(245,158,11,0.2); padding: 2px 8px; border-radius: 2px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; font-weight:700; }
.badge-dist { background: rgba(139,92,246,0.1); color: #7c3aed; border: 1px solid rgba(139,92,246,0.2); padding: 2px 8px; border-radius: 2px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; font-weight:700; }
.badge-info { background: rgba(2,132,199,0.1); color: #0284c7; border: 1px solid rgba(2,132,199,0.2); padding: 2px 8px; border-radius: 2px; font-size: 0.65rem; letter-spacing: 0.06em; white-space: nowrap; font-weight:700; }

.al-name  { font-weight: 700; color: #0f172a; min-width: 90px; }
.al-loc   { color: #475569; flex: 1; }
.al-mode  { color: #64748b; font-size: 0.72rem; }
.al-time  { color: #94a3b8; font-size: 0.68rem; white-space: nowrap; }

/* ── section headers ── */
.section-hdr {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.8rem; font-weight: 700;
    color: #0b3d91; letter-spacing: 0.25em;
    text-transform: uppercase;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 0.4rem; margin-bottom: 1rem;
}

/* ── buttons ── */
div[data-testid="stButton"] > button {
    font-family: 'JetBrains Mono', monospace !important;
    border-radius: 2px !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.1em !important;
    transition: all 0.3s !important;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    color: #0b3d91;
    font-weight: 600;
    text-transform: uppercase;
}
div[data-testid="stButton"] > button:hover { 
    transform: translateY(-2px) !important; 
    box-shadow: 0 4px 10px rgba(11,61,145,0.1) !important; 
    border-color: #0b3d91; 
    background: rgba(11,61,145,0.05);
}

/* ── tabs ── */
.stTabs [data-baseweb="tab-list"] { gap: 8px; background: transparent; border-bottom: 1px solid #cbd5e1; }
.stTabs [data-baseweb="tab"] {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem; letter-spacing: 0.1em;
    background: transparent; color: #64748b;
    border-radius: 2px 2px 0 0; padding: 8px 16px;
    font-weight: 600; border: 1px solid transparent; border-bottom: none;
    text-transform: uppercase;
}
.stTabs [aria-selected="true"] { 
    background: rgba(11,61,145,0.05) !important; 
    color: #0b3d91 !important; 
    border: 1px solid rgba(11,61,145,0.2) !important; 
    border-bottom: 2px solid #0b3d91 !important; 
}

/* ── divider ── */
hr { border-color: #e2e8f0 !important; }

/* ── selectbox / text inputs ── */
.stSelectbox label, .stTextInput label { color: #475569 !important; font-size: 0.72rem !important; letter-spacing: 0.15em !important; font-weight: 600 !important; text-transform: uppercase; }
.stSelectbox [data-baseweb="select"] > div { background: #ffffff; border: 1px solid #cbd5e1; color: #1e293b; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# SESSION DEFAULTS
# ─────────────────────────────────────────────────────────────────────────────
import datetime, random, json, os, math
=======
import datetime, sys, os
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2
import pandas as pd
from streamlit_folium import st_folium

<<<<<<< HEAD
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
=======
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2
_DASH_DIR = os.path.dirname(os.path.abspath(__file__))
if _DASH_DIR not in sys.path:
    sys.path.insert(0, _DASH_DIR)

from db_utils import (
    get_summary_stats, get_active_alerts, get_all_alerts,
    get_active_trips, get_all_users, get_police_stations_as_dicts,
    get_risk_zones_as_dicts, get_user_by_id, get_latest_wearable,
    get_trip_mode_counts, get_alerts_by_hour, get_recent_danger_scores,
    resolve_alert, DB_AVAILABLE,
)
from incidents    import show as show_incidents
from map_monitor  import show as show_map
from alert_system import show as show_alerts

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SafeSphere — Authority Dashboard",
    page_icon="🚔", layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&family=JetBrains+Mono:wght@300;400;500&display=swap');
html,body,[class*="css"]{font-family:'JetBrains Mono',monospace;background:#020812;color:#c9d1e0;}
.stApp{background:#020812;}
#MainMenu,footer,header{visibility:hidden;}
.block-container{padding-top:1.5rem;max-width:1400px;}
.stApp::before{content:'';position:fixed;top:0;left:0;right:0;bottom:0;
  background:repeating-linear-gradient(0deg,transparent,transparent 2px,rgba(0,255,180,0.012) 2px,rgba(0,255,180,0.012) 4px);
  pointer-events:none;z-index:0;}
.auth-header{display:flex;align-items:center;justify-content:space-between;
  border-bottom:1px solid rgba(0,255,180,0.18);padding-bottom:1rem;margin-bottom:1.6rem;}
.auth-title{font-family:'Rajdhani',sans-serif;font-size:2.2rem;font-weight:700;
  color:#00ffb4;letter-spacing:0.12em;text-shadow:0 0 24px rgba(0,255,180,0.55);}
.auth-sub{font-size:0.68rem;color:#3a7a6a;letter-spacing:0.2em;margin-top:2px;}
.live-badge{display:inline-flex;align-items:center;gap:6px;background:rgba(0,255,180,0.08);
  border:1px solid rgba(0,255,180,0.3);color:#00ffb4;font-size:0.7rem;padding:4px 12px;
  border-radius:4px;letter-spacing:0.12em;}
.live-dot{width:7px;height:7px;border-radius:50%;background:#00ffb4;animation:blink 1.1s ease-in-out infinite;}
@keyframes blink{0%,100%{opacity:1}50%{opacity:0.2}}
.stat-row{display:flex;gap:1rem;margin-bottom:1.4rem;flex-wrap:wrap;}
.stat-card{flex:1 1 130px;background:rgba(0,255,180,0.04);border:1px solid rgba(0,255,180,0.14);
  border-radius:8px;padding:1rem 1.2rem;position:relative;overflow:hidden;}
.stat-card::after{content:'';position:absolute;top:0;left:0;width:3px;height:100%;
  background:linear-gradient(180deg,#00ffb4,transparent);}
.stat-card.red::after{background:linear-gradient(180deg,#ff4444,transparent);}
.stat-card.amber::after{background:linear-gradient(180deg,#ffaa00,transparent);}
.stat-card.blue::after{background:linear-gradient(180deg,#38bdf8,transparent);}
.stat-val{font-family:'Rajdhani',sans-serif;font-size:2.2rem;font-weight:700;line-height:1;color:#00ffb4;}
.stat-card.red .stat-val{color:#ff4444;}
.stat-card.amber .stat-val{color:#ffaa00;}
.stat-card.blue .stat-val{color:#38bdf8;}
.stat-lbl{font-size:0.62rem;color:#4a7a6a;letter-spacing:0.14em;text-transform:uppercase;margin-top:4px;}
.section-hdr{font-family:'Rajdhani',sans-serif;font-size:0.72rem;font-weight:600;color:#00ffb4;
  letter-spacing:0.22em;text-transform:uppercase;border-bottom:1px solid rgba(0,255,180,0.15);
  padding-bottom:0.4rem;margin-bottom:1rem;}
.alert-row{display:flex;align-items:center;gap:0.8rem;background:rgba(255,255,255,0.025);
  border:1px solid rgba(255,255,255,0.07);border-radius:6px;padding:0.75rem 1rem;
  margin-bottom:0.5rem;font-size:0.82rem;}
.alert-row.sos{border-left:3px solid #ff4444;}
.alert-row.dev{border-left:3px solid #ffaa00;}
.alert-row.dist{border-left:3px solid #a78bfa;}
.alert-row.info{border-left:3px solid #38bdf8;}
.stTabs [data-baseweb="tab-list"]{gap:4px;background:transparent;border-bottom:1px solid rgba(0,255,180,0.15);}
.stTabs [data-baseweb="tab"]{font-family:'JetBrains Mono',monospace;font-size:0.75rem;
  background:transparent;color:#3a7a6a;border-radius:4px 4px 0 0;padding:6px 14px;}
.stTabs [aria-selected="true"]{background:rgba(0,255,180,0.08) !important;
  color:#00ffb4 !important;border-bottom:2px solid #00ffb4 !important;}
hr{border-color:rgba(0,255,180,0.1) !important;}
</style>
""", unsafe_allow_html=True)

# ── Alert type helpers ────────────────────────────────────────────────────────
TYPE_CFG = {
    "SOS":             ("🚨", "#ff4444", "sos"),
    "ROUTE_DEVIATION": ("⚠️", "#ffaa00", "dev"),
    "DISTRESS":        ("❤️", "#a78bfa", "dist"),
    "ZONE":            ("🔴", "#38bdf8", "info"),
}
def _icon(t):  return TYPE_CFG.get(t, ("❓", "#888", "info"))[0]
def _color(t): return TYPE_CFG.get(t, ("❓", "#888", "info"))[1]
def _cls(t):   return TYPE_CFG.get(t, ("❓", "#888", "info"))[2]

# ── Load live DB data ─────────────────────────────────────────────────────────
stats         = get_summary_stats()
active_alerts = get_active_alerts()
active_trips  = get_active_trips()
all_alerts_db = get_all_alerts(500)
police_stns   = get_police_stations_as_dicts()
risk_zones    = get_risk_zones_as_dicts()

sos_count  = sum(1 for a in active_alerts if a.alert_type == "SOS")
dev_count  = sum(1 for a in active_alerts if a.alert_type == "ROUTE_DEVIATION")
dist_count = sum(1 for a in active_alerts if a.alert_type == "DISTRESS")
zone_count = sum(1 for a in active_alerts if a.alert_type == "ZONE")

# ── DB status banner ──────────────────────────────────────────────────────────
if DB_AVAILABLE:
    st.markdown("""
    <div style="display:inline-flex;align-items:center;gap:6px;background:rgba(0,255,180,0.08);
        border:1px solid rgba(0,255,180,0.3);color:#00ffb4;font-size:0.68rem;
        padding:3px 12px;border-radius:4px;margin-bottom:12px;">
      🗄️ DATABASE CONNECTED — Showing live passenger data
    </div>""", unsafe_allow_html=True)
else:
    st.markdown("""
    <div style="display:inline-flex;align-items:center;gap:6px;background:rgba(255,170,0,0.08);
        border:1px solid rgba(255,170,0,0.3);color:#ffaa00;font-size:0.68rem;
        padding:3px 12px;border-radius:4px;margin-bottom:12px;">
      ⚠️ DATABASE OFFLINE — Run backend to activate live data
    </div>""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="auth-header">
  <div>
    <div class="auth-title">⬡ SafeSphere — Authority Command</div>
    <div class="auth-sub">
      COIMBATORE TRANSPORT SAFETY INTELLIGENCE ·
      {datetime.datetime.now().strftime("%d %b %Y  %H:%M")}
    </div>
  </div>
  <div class="live-badge"><div class="live-dot"></div>LIVE MONITORING</div>
</div>
""", unsafe_allow_html=True)

# ── Stat strip ────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="stat-row">
  <div class="stat-card red">
    <div class="stat-val">{sos_count}</div><div class="stat-lbl">Active SOS</div>
  </div>
  <div class="stat-card amber">
    <div class="stat-val">{dev_count}</div><div class="stat-lbl">Route Deviations</div>
  </div>
  <div class="stat-card">
    <div class="stat-val">{dist_count}</div><div class="stat-lbl">Distress Signals</div>
  </div>
  <div class="stat-card blue">
    <div class="stat-val">{zone_count}</div><div class="stat-lbl">Zone Alerts</div>
  </div>
  <div class="stat-card">
    <div class="stat-val">{stats['active_trips']}</div><div class="stat-lbl">Active Trips</div>
  </div>
  <div class="stat-card blue">
    <div class="stat-val">{stats['total_users']}</div><div class="stat-lbl">Registered Users</div>
  </div>
  <div class="stat-card">
    <div class="stat-val">{stats['stations_online']}</div><div class="stat-lbl">Stations Online</div>
  </div>
  <div class="stat-card amber">
    <div class="stat-val">{stats['resolved_today']}</div><div class="stat-lbl">Resolved Today</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🚨  LIVE ALERTS",
    "🗺  INCIDENT MAP",
    "📋  INCIDENT LOG",
    "🔔  ALERT SYSTEM",
    "📊  ANALYTICS",
])

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 — LIVE ALERTS
# ─────────────────────────────────────────────────────────────────────────────
with tab1:
    col_left, col_right = st.columns([3, 2], gap="large")

    with col_left:
        st.markdown('<div class="section-hdr">Live Passenger Alert Feed</div>',
                    unsafe_allow_html=True)
        f1, f2 = st.columns(2)
        ft   = f1.selectbox("Filter type",
                            ["All", "SOS", "ROUTE_DEVIATION", "DISTRESS", "ZONE"])
        disp = [a for a in active_alerts if ft == "All" or a.alert_type == ft]

<<<<<<< HEAD
        # Filter
        f_col1, f_col2 = st.columns(2)
        filter_type   = f_col1.selectbox("Filter by type", ["All", "SOS", "Route Deviation", "Heart Rate Spike", "High Risk Zone"])
        filter_mode   = f_col2.selectbox("Filter by mode", ["All", "🚕 Taxi", "🚌 Bus", "🚇 Metro"])

        filtered = active
        if filter_type != "All":
            filtered = [a for a in filtered if a["type"] == filter_type]
        if filter_mode != "All":
            filtered = [a for a in filtered if filter_mode.split()[0] in a["mode"]]

        # ensure session state is init
        if "selected_alert_id" not in st.session_state:
            st.session_state["selected_alert_id"] = active[0]["id"] if active else None

        if not filtered:
            st.info("No alerts match the current filter.")
        else:
            for a in filtered:
                r_c1, r_c2 = st.columns([4, 1.5], gap="small")
                with r_c1:
                    st.markdown(f"""
                    <div class="alert-row {a['row_cls']}" style="margin-bottom:0.2rem; padding:0.4rem 1rem;">
                      <span style="font-size:1.1rem">{a['icon']}</span>
                      <span class="{a['badge_cls']}">{a['type']}</span>
                      <span class="al-loc">📍 {a['location']}</span>
                      <span class="al-mode">{a['mode']}</span>
                      <span class="al-time">{a['time']}</span>
                    </div>
                    """, unsafe_allow_html=True)
                with r_c2:
                    if st.button(f"👤 {a['name']}", key=f"btn_{a['id']}", use_container_width=True):
                        st.session_state["selected_alert_id"] = a["id"]
                        st.rerun()

        st.divider()
        if st.button("🔄 Refresh DB Sync", use_container_width=True):
=======
        if not disp:
            st.info("✅ No active alerts." if DB_AVAILABLE
                    else "⚠️ Start the backend to see live alerts.")
        else:
            for a in disp:
                u     = get_user_by_id(a.user_id)
                uname = u.name if u else f"User #{a.user_id}"
                st.markdown(f"""
                <div class="alert-row {_cls(a.alert_type)}">
                  <span style="font-size:1.1rem">{_icon(a.alert_type)}</span>
                  <span style="font-weight:600;color:#e2e8f0;min-width:110px;">{uname}</span>
                  <span style="background:{_color(a.alert_type)}22;
                               border:1px solid {_color(a.alert_type)}55;
                               color:{_color(a.alert_type)};font-size:0.65rem;
                               padding:2px 8px;border-radius:4px;">{a.alert_type}</span>
                  <span style="color:#64748b;flex:1;">
                    📍 {a.latitude:.4f}, {a.longitude:.4f}
                  </span>
                  <span style="color:#334155;font-size:0.68rem;">
                    {a.created_at.strftime('%H:%M')}
                  </span>
                </div>""", unsafe_allow_html=True)

        if st.button("🔄 Refresh", use_container_width=True):
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2
            st.rerun()

    with col_right:
        st.markdown('<div class="section-hdr">Passenger Detail</div>',
                    unsafe_allow_html=True)

<<<<<<< HEAD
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
=======
        if active_alerts:
            opts = {}
            for a in active_alerts:
                u     = get_user_by_id(a.user_id)
                label = (f"{u.name if u else 'User #'+str(a.user_id)}"
                         f"  —  {a.alert_type}"
                         f"  ({a.created_at.strftime('%H:%M')})")
                opts[label] = a

            sel_a = opts[st.selectbox("Select Passenger", list(opts.keys()))]
            sel_u = get_user_by_id(sel_a.user_id)
            w     = get_latest_wearable(sel_a.user_id) if sel_u else None
            hr    = w.heart_rate if w else "N/A"
            hrc   = "#ff4444" if isinstance(hr, int) and hr > 105 else "#00ffb4"
            acc   = _color(sel_a.alert_type)

            st.markdown(f"""
            <div style="background:rgba(0,0,0,0.3);border:1px solid {acc}44;
                        border-left:3px solid {acc};border-radius:8px;
                        padding:1.2rem 1.4rem;font-size:0.82rem;">
              <div style="color:{acc};font-family:'Rajdhani',sans-serif;
                          font-size:1.1rem;font-weight:700;margin-bottom:0.8rem;">
                {_icon(sel_a.alert_type)}  {sel_a.alert_type}  —  ALT-{sel_a.alert_id}
              </div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.6rem;">
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">NAME</div>
                  <div style="color:#e2e8f0;font-weight:500;">
                    {sel_u.name if sel_u else 'Unknown'}
                  </div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">PHONE</div>
                  <div style="color:#e2e8f0;">{sel_u.phone if sel_u else 'N/A'}</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">ALERT TYPE</div>
                  <div style="color:{acc};">{sel_a.alert_type}</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">TIME</div>
                  <div style="color:#e2e8f0;">{sel_a.created_at.strftime('%H:%M:%S')}</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">HEART RATE</div>
                  <div style="color:{hrc};font-weight:600;">{hr} BPM</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">STATUS</div>
                  <div style="color:#ff4444;">{sel_a.status}</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">LAT</div>
                  <div style="color:#e2e8f0;font-family:monospace;">{sel_a.latitude}</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">LON</div>
                  <div style="color:#e2e8f0;font-family:monospace;">{sel_a.longitude}</div>
                </div>
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2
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

            m_small = folium.Map(location=zone_lat_lon, zoom_start=14, tiles="cartodbpositron")
            
            # Highlight Risk Area
            folium.Circle(
                location=zone_lat_lon,
                radius=380,
                color=zone_color,
                fill=True,
                fill_opacity=0.15,
                tooltip=sel['location'] + ' Risk Area'
            ).add_to(m_small)
            
            # Show all active users in that area
            for a_inf in active:
                if a_inf['location'] == sel['location']:
                    icon_color = "red" if a_inf['type'] == "SOS" else ("orange" if a_inf['type'] == "Route Deviation" else "blue")
                    folium.Marker(
                        [a_inf['lat'], a_inf['lon']],
                        popup=f"{a_inf['name']} ({a_inf['type']})",
                        icon=folium.Icon(color=icon_color, icon="user", prefix="fa")
                    ).add_to(m_small)
            
            st_folium(m_small, width=None, height=220, returned_objects=[])

            st.markdown("<br>", unsafe_allow_html=True)
            r1, r2 = st.columns(2)
<<<<<<< HEAD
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
=======
            if r1.button("🚓 Dispatch Police", use_container_width=True, key="t1_disp"):
                st.success(f"Dispatched to {sel_a.latitude}, {sel_a.longitude}")
            if r2.button("✅ Mark Resolved", use_container_width=True, key="t1_res"):
                if resolve_alert(sel_a.alert_id):
                    st.success("Resolved in database.")
                    st.rerun()
        else:
            st.info("No active alerts from passengers." if DB_AVAILABLE
                    else "Connect backend to see live data.")
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2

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
<<<<<<< HEAD
    st.markdown('<div class="section-hdr">Live Incident & Station Map</div>', unsafe_allow_html=True)

    police_stations = _load_json("police_stations.json")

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
=======
    st.markdown('<div class="section-hdr">Analytics — Live Database</div>',
                unsafe_allow_html=True)

    # Summary metrics
    st.subheader("📊 Summary Statistics")
    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("👥 Users",           stats["total_users"])
    m2.metric("🚗 Active Trips",    stats["active_trips"])
    m3.metric("🚨 Active Alerts",   stats["active_alerts"])
    m4.metric("✅ Resolved Today",  stats["resolved_today"])
    m5.metric("🆘 SOS Count",       stats["sos_count"])
    m6.metric("🚓 Stations",        stats["stations_online"])

    st.divider()

    # Charts
    if not all_alerts_db:
        st.info("No alert data yet. Charts appear once passengers use the app.")
    else:
        c1, c2 = st.columns(2)

        with c1:
            st.subheader("🚨 Alerts by Type")
            tc = {}
            for a in all_alerts_db:
                tc[a.alert_type] = tc.get(a.alert_type, 0) + 1
            st.bar_chart(pd.DataFrame.from_dict(tc, orient="index", columns=["Count"]))

        with c2:
            st.subheader("🕐 Alerts by Hour of Day")
            hc = get_alerts_by_hour()
            if any(v > 0 for v in hc.values()):
                st.bar_chart(pd.DataFrame.from_dict(hc, orient="index", columns=["Alerts"]))
            else:
                st.info("No hourly data yet.")

        c3, c4 = st.columns(2)

        with c3:
            st.subheader("🚗 Trips by Transport Mode")
            mc = get_trip_mode_counts()
            if mc:
                st.bar_chart(pd.DataFrame.from_dict(mc, orient="index", columns=["Trips"]))
            else:
                st.info("No trip data yet.")

        with c4:
            st.subheader("📈 Danger Score Trend")
            ds = get_recent_danger_scores(100)
            if ds:
                st.line_chart(pd.DataFrame({"Danger Score": [d.total_score for d in ds]}))
            else:
                st.info("No danger score data yet.")

    st.divider()

    # Police stations
    st.subheader("🚓 Police Stations")
    if police_stns:
        st.dataframe(pd.DataFrame(police_stns), use_container_width=True)
    else:
        st.info("No police station data.")

    st.divider()

    # Risk zones with colour coding
    st.subheader("⚠️ Risk Zones")
    if risk_zones:
        df_z = pd.DataFrame(risk_zones)

        def _color_risk(val):
            if val == "HIGH":
                return "background-color: rgba(255,68,68,0.25); color: #ff4444; font-weight: bold"
            elif val == "MODERATE":
                return "background-color: rgba(255,170,0,0.2); color: #ffaa00; font-weight: bold"
            return "background-color: rgba(0,255,180,0.12); color: #00ffb4; font-weight: bold"

        st.dataframe(
            df_z.style.applymap(_color_risk, subset=["risk_level"]),
            use_container_width=True,
        )
    else:
        st.info("No risk zone data.")

    st.divider()

    # ── Passengers on active trips — FIXED ────────────────────────────────────
    st.subheader("🧑‍💼 Passengers on Active Trips (Live)")

    if not active_trips:
        st.info("No active trips right now. Table appears when passengers start trips.")
    else:
        rows = []
        for trip in active_trips:
            u        = get_user_by_id(trip.user_id)       # ← u, not user
            w        = get_latest_wearable(trip.user_id)
            hr       = w.heart_rate       if w else 0
            distress = w.distress_detected if w else False

            rows.append({
                "Name":     u.name  if u else f"User #{trip.user_id}",
                "Phone":    u.phone if u else "N/A",
                "Mode":     trip.transport_mode,
                "From":     trip.start_location or "N/A",
                "To":       trip.destination    or "N/A",
                "Started":  trip.start_time.strftime("%H:%M"),
                "HR (BPM)": hr,
                "Distress": "⚠️ YES" if distress else "✅ NO",
            })

        df_p = pd.DataFrame(rows)

        def _style_passenger_row(row):
            is_distress = row["Distress"] == "⚠️ YES"
            styles      = [""] * len(row)
            hr_idx      = df_p.columns.get_loc("HR (BPM)")
            dt_idx      = df_p.columns.get_loc("Distress")
            if is_distress:
                styles[hr_idx] = "color: #ff4444; font-weight: bold"
                styles[dt_idx] = (
                    "background-color: rgba(255,68,68,0.25); "
                    "color: #ff4444; font-weight: bold"
                )
            else:
                styles[hr_idx] = "color: #00ffb4; font-weight: bold"
                styles[dt_idx] = (
                    "background-color: rgba(0,255,180,0.12); "
                    "color: #00ffb4; font-weight: bold"
                )
            return styles

        st.dataframe(
            df_p.style.apply(_style_passenger_row, axis=1),
            use_container_width=True,
        )
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2
