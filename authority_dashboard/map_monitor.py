import streamlit as st
import folium
import json
import os
import random
import datetime
from streamlit_folium import st_folium


# ─────────────────────────────────────────────
# Data helpers
# ─────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

def _load_police():
    try:
        with open(os.path.join(BASE_DIR, "data", "police_stations.json")) as f:
            return json.load(f)
    except Exception:
        return [
            {"name": "Gandhipuram Police Station", "lat": 11.0168, "lon": 76.9558},
            {"name": "Peelamedu Police Station",   "lat": 11.0250, "lon": 76.9800},
            {"name": "Singanallur Police Station",  "lat": 11.0150, "lon": 77.0000},
            {"name": "Ukkadam Police Station",      "lat": 10.9980, "lon": 76.9550},
        ]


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
                    f"<b>{inc['type']}</b><br>"
                    f"Passenger: {inc['name']}<br>"
                    f"Mode: {inc['mode']}<br>"
                    f"HR: {inc['hr']} BPM<br>"
                    f"Time: {inc['time']}<br>"
                    f"Status: {inc['status']}",
                    max_width=230,
                ),
                tooltip=f"{inc['type']} — {inc['name']}",
                icon=folium.Icon(
                    color=COLOR_MAP.get(inc["type"], "red"),
                    icon=ICON_MAP.get(inc["type"], "exclamation"),
                    prefix="fa",
                ),
            ).add_to(m)

    return m


# ─────────────────────────────────────────────
# Page renderer
# ─────────────────────────────────────────────

def show():
    st.title("🗺 Live Incident Monitor Map")
    st.write(
        "Real-time map of active incidents, police stations, and city risk zones "
        "across Coimbatore. Click any marker for full details."
    )
    st.divider()

    # ── Init data ─────────────────────────────────────────────────────────────
    if "map_incidents" not in st.session_state:
        st.session_state["map_incidents"] = _gen_live_incidents()

    incidents       = st.session_state["map_incidents"]
    police_stations = _load_police()
    active_count    = sum(1 for i in incidents if i["status"] == "ACTIVE")

    # ── Quick stats ───────────────────────────────────────────────────────────
    mc1, mc2, mc3, mc4 = st.columns(4)
    mc1.metric("🔴 Active Incidents", active_count)
    mc2.metric("🚓 Police Stations",  len(police_stations))
    mc3.metric("⚠️ Risk Zones",        len(RISK_ZONES))
    mc4.metric("🕒 Last Updated",      datetime.datetime.now().strftime("%H:%M:%S"))

    st.divider()

    # ── Map controls ──────────────────────────────────────────────────────────
    ctrl1, ctrl2, ctrl3, ctrl4, ctrl5 = st.columns(5)

    show_police     = ctrl1.checkbox("🚓 Police Stations", value=True)
    show_risk_zones = ctrl2.checkbox("⚠️ Risk Zones",      value=True)
    show_incidents  = ctrl3.checkbox("🚨 Incidents",       value=True)
    filter_type     = ctrl4.selectbox("Filter Incidents", ["All", "SOS", "Route Deviation", "Heart Rate Spike", "High Risk Zone"])
    map_style       = ctrl5.selectbox("Map Style", ["cartodbpositron", "cartodbdark_matter", "OpenStreetMap"])

    # ── Build & render map ────────────────────────────────────────────────────
    m = _build_map(
        incidents,
        police_stations,
        show_police=show_police,
        show_risk_zones=show_risk_zones,
        show_incidents=show_incidents,
        filter_type=filter_type,
        map_style=map_style,
    )

    st_folium(m, width=None, height=600, returned_objects=[])

    # ── Legend ────────────────────────────────────────────────────────────────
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

    # ── Active incident list below map ────────────────────────────────────────
    st.subheader("📍 Active Incidents")

    active_list = [i for i in incidents if i["status"] == "ACTIVE"]
    if filter_type != "All":
        active_list = [i for i in active_list if i["type"] == filter_type]

    if not active_list:
        st.success("No active incidents match the current filter.")
    else:
        for inc in active_list:
            type_color = {"SOS": "#ef4444", "Route Deviation": "#f59e0b",
                          "Heart Rate Spike": "#8b5cf6", "High Risk Zone": "#0ea5e9"}.get(inc["type"], "#10b981")

            c_a, c_b, c_c, c_d = st.columns([2, 2, 2, 1])
            c_a.markdown(f"**{inc['name']}** — {inc['mode']}")
            c_b.markdown(f"<span style='color:{type_color}'>{inc['type']}</span>", unsafe_allow_html=True)
            c_c.markdown(f"`{inc['lat']}, {inc['lon']}` · {inc['time']}")
            if c_d.button("🚓 Dispatch", key=f"mm_disp_{inc['id']}"):
                st.success(f"Police dispatched to `{inc['lat']}, {inc['lon']}`")

    st.divider()

    if st.button("🔄 Refresh Map Data", use_container_width=True):
        st.session_state["map_incidents"] = _gen_live_incidents()
        st.rerun()