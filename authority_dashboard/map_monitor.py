import streamlit as st
import folium, os, sys, datetime, random
from streamlit_folium import st_folium

_DASH_DIR = os.path.dirname(os.path.abspath(__file__))
if _DASH_DIR not in sys.path:
    sys.path.insert(0, _DASH_DIR)

from db_utils import (
    get_active_alerts, get_police_stations_as_dicts,
    get_risk_zones_as_dicts, get_user_by_id,
    get_latest_wearable, resolve_alert, DB_AVAILABLE,
)

RISK_COLOR  = {"HIGH":"#ff4444","MODERATE":"#ffaa00","SAFE":"#00ff88"}
RISK_EMOJI  = {"HIGH":"🔴","MODERATE":"🟡","SAFE":"🟢"}
ALERT_COLOR = {"SOS":"red","ROUTE_DEVIATION":"orange","DISTRESS":"purple","ZONE":"cadetblue"}
ALERT_ICON  = {"SOS":"exclamation","ROUTE_DEVIATION":"road","DISTRESS":"heartbeat","ZONE":"warning"}
ALERT_HEX   = {"SOS":"#ff4444","ROUTE_DEVIATION":"#ffaa00","DISTRESS":"#a78bfa","ZONE":"#38bdf8"}

def _build_map(alerts, police, zones, show_police, show_zones, show_alerts_flag, filter_type, selected_id=None):
    m = folium.Map(location=[11.0168, 76.9558], zoom_start=13, tiles=None)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri World Imagery", name="Satellite", max_zoom=19).add_to(m)
    folium.TileLayer(
        tiles="https://{s}.basemaps.cartocdn.com/dark_only_labels/{z}/{x}/{y}{r}.png",
        attr="CartoDB", name="Labels", opacity=0.75).add_to(m)


RISK_ZONES = [
    {"label": "🟢 Gandhipuram — Safe",        "lat": 11.0168, "lon": 76.9558, "color": "green",  "risk": "safe"},
    {"label": "🟡 Peelamedu — Moderate",       "lat": 11.0250, "lon": 76.9800, "color": "orange", "risk": "moderate"},
    {"label": "🔴 Singanallur — High Risk",    "lat": 11.0150, "lon": 77.0000, "color": "red",    "risk": "high"},
    {"label": "🟢 TownHall — Safe",            "lat": 11.0020, "lon": 76.9600, "color": "green",  "risk": "safe"},
    {"label": "🔴 Ukkadam — High Risk",        "lat": 10.9980, "lon": 76.9550, "color": "red",    "risk": "high"},
    {"label": "🟢 Saravanampatti — Safe",      "lat": 11.0800, "lon": 76.9950, "color": "green",  "risk": "safe"},
    {"label": "🟡 Podanur — Moderate",         "lat": 10.9870, "lon": 76.9605, "color": "orange", "risk": "moderate"},
    {"label": "🟢 Airport — Safe",             "lat": 11.0300, "lon": 77.0430, "color": "green",  "risk": "safe"},
    {"label": "🟡 Thudiyalur — Moderate",      "lat": 11.0805, "lon": 76.9410, "color": "orange", "risk": "moderate"},
]

NAMES     = ["Priya S.", "Kavya R.", "Ananya M.", "Deepa K.", "Meena V.", "Lakshmi P.", "Renu T.", "Sujatha N."]
MODES     = ["🚕 Taxi", "🚌 Bus 45B", "🚇 Metro Blue", "🚕 Taxi", "🚌 Bus 21G", "🚇 Metro Green"]
INC_TYPES = ["SOS", "Route Deviation", "Heart Rate Spike", "High Risk Zone"]

ICON_MAP  = {"SOS": "exclamation",  "Route Deviation": "road",
             "Heart Rate Spike": "heartbeat", "High Risk Zone": "warning"}
COLOR_MAP = {"SOS": "red",          "Route Deviation": "orange",
             "Heart Rate Spike": "purple",    "High Risk Zone": "blue"}

def _gen_live_incidents(n=15):
    now = datetime.datetime.now()
    items = []
    for i in range(n):
        t = random.choice(INC_TYPES)
        items.append({
            "id":       f"INC-{3000 + i}",
            "name":     random.choice(NAMES),
            "mode":     random.choice(MODES),
            "type":     t,
            "time":     (now - datetime.timedelta(minutes=random.randint(1, 90))).strftime("%H:%M"),
            "status":   random.choice(["ACTIVE", "ACTIVE", "RESOLVED"]),
            "hr":       random.randint(72, 130),
            "lat":      round(random.uniform(10.97, 11.09), 4),
            "lon":      round(random.uniform(76.93, 77.05), 4),
        })
    return items


# ─────────────────────────────────────────────
# Map builder
# ─────────────────────────────────────────────

def _build_map(
    incidents,
    police_stations,
    show_police=True,
    show_risk_zones=True,
    show_incidents=True,
    filter_type="All",
    map_style="cartodbpositron",
):
    m = folium.Map(location=[11.0168, 76.9558], zoom_start=12, tiles=map_style)

    # ── Risk zones ─────────────────────────────────────────────────────────
    if show_risk_zones:
        for zone in RISK_ZONES:
            folium.Circle(
                location=[zone["lat"], zone["lon"]],
                radius=380,
                color=zone["color"],
                fill=True,
                fill_opacity=0.18,
                popup=folium.Popup(zone["label"], max_width=200),
                tooltip=zone["label"],
            ).add_to(m)

    # ── Police stations ────────────────────────────────────────────────────
    if show_police:
        for ps in police_stations:
            folium.Marker(
                location=[ps["lat"], ps["lon"]],
                popup=folium.Popup(f"<b>🚓 {ps['name']}</b>", max_width=220),
                tooltip=ps["name"],
                icon=folium.Icon(color="blue", icon="shield", prefix="fa"),
            ).add_to(m)

    # ── Incidents ──────────────────────────────────────────────────────────
    if show_incidents:
        for inc in incidents:
            if filter_type != "All" and inc["type"] != filter_type:
                continue
            if inc["status"] != "ACTIVE":
                continue

            folium.Marker(
                location=[inc["lat"], inc["lon"]],
                popup=folium.Popup(
                    f"<b>{inc['name']}</b><br>Type: {inc['type']}<br>"
                    f"Time: {inc['time']} | Heart Rate: {inc['hr']} BPM",
                    max_width=210),
                tooltip=f"{inc['type']} — {inc['name']}",
                icon=folium.Icon(color=COLOR_MAP.get(inc["type"], "red"),
                                 icon=ICON_MAP.get(inc["type"], "exclamation"), prefix="fa"),
            ).add_to(m)

    folium.LayerControl().add_to(m)
    return m

def show():
    st.title("🗺 Live Incident Monitor Map")
    st.write("Real-time satellite view of live passenger alerts, police stations & risk zones from the database.")
    
    # Add CSS for smooth map transitions - prevent flicker
    st.markdown("""
    <style>
    [data-testid="stIFrame"] {
        transition: opacity 0.3s ease-in-out !important;
        animation: mapSmooth 0.4s ease-out;
    }
    @keyframes mapSmooth {
        from { opacity: 0.95; }
        to { opacity: 1; }
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.divider()

    if "selected_map_alert" not in st.session_state:
        st.session_state["selected_map_alert"] = None

    alerts = get_active_alerts()
    police = get_police_stations_as_dicts()
    zones  = get_risk_zones_as_dicts()

    mc1,mc2,mc3,mc4 = st.columns(4)
    mc1.metric("🔴 Live Alerts",    len(alerts))
    mc2.metric("🚓 Police Stations",len(police))
    mc3.metric("⚠️ Risk Zones",      len(zones))
    mc4.metric("🕒 Updated",         datetime.datetime.now().strftime("%H:%M:%S"))
    st.divider()

    c1,c2,c3,c4 = st.columns(4)
    show_police = c1.checkbox("🚓 Police",    value=True)
    show_zones  = c2.checkbox("⚠️ Risk Zones", value=True)
    show_inc    = c3.checkbox("🚨 Alerts",     value=True)
    filter_type = c4.selectbox("Filter",["All","SOS","ROUTE_DEVIATION","DISTRESS","ZONE"])

    st.markdown("""
    <div style="
        display: flex; flex-wrap: wrap; gap: 1.2rem;
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 0.8rem 1.2rem;
        font-size: 0.78rem;
        color: #475569;
        margin-top: 0.6rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    ">
      <span>🔵 Police Station</span>
      <span>🔴 SOS Alert</span>
      <span>🟠 Route Deviation</span>
      <span>🟣 Heart Rate Spike</span>
      <span>🔵 High Risk Zone</span>
      <span>🟢 Safe Zone</span>
      <span>🟡 Moderate Zone</span>
      <span>🔴 High Risk Zone</span>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Build map
    incidents = _gen_live_incidents(15)
    map_obj = _build_map(
        incidents=incidents,
        police_stations=police,
        show_police=show_police,
        show_risk_zones=show_zones,
        show_incidents=show_inc,
        filter_type=filter_type,
    )
    
    # Use key to prevent flicker on rerun - smooth map updates
    st_folium(map_obj, width=st.session_state.get("map_width", 1350), height=500, key="incident_monitor_map")