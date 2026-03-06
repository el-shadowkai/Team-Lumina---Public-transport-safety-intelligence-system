import streamlit as st
import folium, os, sys, datetime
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

<<<<<<< HEAD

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
=======
    if show_zones:
        for z in zones:
            rc = RISK_COLOR.get(z["risk_level"],"#888")
            re = RISK_EMOJI.get(z["risk_level"],"⚪")
            folium.Circle(location=[z["latitude"],z["longitude"]], radius=420,
                color=rc, fill=True, fill_color=rc, fill_opacity=0.18, weight=2,
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2
                popup=folium.Popup(
                    f"<b>{re} {z['zone_name']}</b><br>Risk: {z['risk_level']} ({z['risk_score']:.0f})<br>"
                    f"Crime: {z['crime_rate']} | Lighting: {z['lighting']} | Crowd: {z['crowd_density']}%",
                    max_width=210),
                tooltip=f"{re} {z['zone_name']} — {z['risk_level']}").add_to(m)
            folium.Marker(location=[z["latitude"]+0.003, z["longitude"]],
                icon=folium.DivIcon(
                    html=f'<div style="font-family:monospace;font-size:10px;font-weight:700;'
                         f'color:{rc};text-shadow:0 0 4px #000;white-space:nowrap;">{re} {z["zone_name"]}</div>',
                    icon_size=(130,20), icon_anchor=(65,0))).add_to(m)

    if show_police:
        for ps in police:
            folium.Marker(location=[ps["lat"],ps["lon"]],
                popup=folium.Popup(f"<b>🚓 {ps['name']}</b><br>📞 {ps.get('phone','N/A')}", max_width=230),
                tooltip=f"🚓 {ps['name']}",
                icon=folium.Icon(color="blue", icon="shield", prefix="fa")).add_to(m)

    if show_alerts_flag:
        for a in alerts:
            if filter_type != "All" and a.alert_type != filter_type: continue
            if not a.latitude or not a.longitude: continue
            u = get_user_by_id(a.user_id)
            w = get_latest_wearable(a.user_id)
            name = u.name if u else f"User #{a.user_id}"
            hr   = w.heart_rate if w else "N/A"
            if a.alert_id == selected_id:
                folium.Circle(location=[a.latitude,a.longitude], radius=250,
                              color="#ffffff", fill=False, weight=2).add_to(m)
            folium.Marker(location=[a.latitude,a.longitude],
                popup=folium.Popup(
                    f"<div style='font-family:monospace;font-size:12px;'><b>{a.alert_type}</b><br>"
                    f"👤 {name}<br>📞 {u.phone if u else 'N/A'}<br>❤️ {hr} BPM<br>"
                    f"🕒 {a.created_at.strftime('%H:%M')}<br>📍 {a.latitude:.4f},{a.longitude:.4f}</div>",
                    max_width=240),
                tooltip=f"{a.alert_type} — {name}",
                icon=folium.Icon(color=ALERT_COLOR.get(a.alert_type,"red"),
                                 icon=ALERT_ICON.get(a.alert_type,"exclamation"), prefix="fa")).add_to(m)
    folium.LayerControl().add_to(m)
    return m

def show():
    st.title("🗺 Live Incident Monitor Map")
    st.write("Real-time satellite view of live passenger alerts, police stations & risk zones from the database.")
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
    ft          = c4.selectbox("Filter",["All","SOS","ROUTE_DEVIATION","DISTRESS","ZONE"])

<<<<<<< HEAD
    show_police     = ctrl1.checkbox("🚓 Police Stations", value=True)
    show_risk_zones = ctrl2.checkbox("⚠️ Risk Zones",      value=True)
    show_incidents  = ctrl3.checkbox("🚨 Incidents",       value=True)
    filter_type     = ctrl4.selectbox("Filter Incidents", ["All", "SOS", "Route Deviation", "Heart Rate Spike", "High Risk Zone"])
    map_style       = ctrl5.selectbox("Map Style", ["cartodbpositron", "cartodbdark_matter", "OpenStreetMap"])
=======
    m = _build_map(alerts, police, zones, show_police, show_zones, show_inc, ft,
                   st.session_state["selected_map_alert"])
    st_folium(m, width=None, height=580, returned_objects=[])
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2

    st.markdown("""
<<<<<<< HEAD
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

=======
    <div style="display:flex;flex-wrap:wrap;gap:1rem;background:rgba(255,255,255,0.03);
                border:1px solid rgba(255,255,255,0.07);border-radius:8px;
                padding:0.8rem 1.2rem;font-size:0.78rem;color:#94a3b8;margin-top:0.6rem;">
      <span>🔵 Police Station</span><span>🔴 SOS</span><span>🟠 Route Deviation</span>
      <span>🟣 Distress</span><span>🟢 Safe Zone</span><span>🟡 Moderate</span><span>🔴 High Risk</span>
    </div>""", unsafe_allow_html=True)
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2
    st.divider()

    st.markdown("### 👥 Live Passengers — Click to Select & Highlight on Map")
    filtered = [a for a in alerts if ft=="All" or a.alert_type==ft]

    if not filtered:
        st.success("No active incidents." if DB_AVAILABLE else "⚠️ Connect backend to see live passengers.")
        return

<<<<<<< HEAD
    if not active_list:
        st.success("No active incidents match the current filter.")
    else:
        for inc in active_list:
            type_color = {"SOS": "#ef4444", "Route Deviation": "#f59e0b",
                          "Heart Rate Spike": "#8b5cf6", "High Risk Zone": "#0ea5e9"}.get(inc["type"], "#10b981")
=======
    for a in filtered:
        u    = get_user_by_id(a.user_id)
        w    = get_latest_wearable(a.user_id)
        name  = u.name  if u else f"User #{a.user_id}"
        phone = u.phone if u else "N/A"
        hr    = w.heart_rate if w else "N/A"
        hrc   = "#ff4444" if isinstance(hr,int) and hr>105 else "#00ffb4"
        ac    = ALERT_HEX.get(a.alert_type,"#888")
        is_sel = st.session_state["selected_map_alert"] == a.alert_id
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2

        st.markdown(f"""
        <div style="background:{'rgba(255,255,255,0.06)' if is_sel else 'rgba(255,255,255,0.02)'};
                    border:{'2px solid '+ac if is_sel else '1px solid '+ac+'44'};
                    border-left:4px solid {ac};border-radius:8px;padding:10px 16px;
                    margin-bottom:4px;display:flex;align-items:center;gap:16px;font-size:0.82rem;">
          <div style="min-width:120px;">
            <div style="font-weight:700;color:#e2e8f0;">{name}</div>
            <div style="font-size:0.7rem;color:#00e5ff;font-family:monospace;">{phone}</div>
          </div>
          <div style="flex:1;">
            <span style="color:{ac};font-weight:600;">{a.alert_type}</span>
            <span style="color:#475569;font-size:0.72rem;"> · 📍{a.latitude:.4f},{a.longitude:.4f}</span>
          </div>
          <div style="color:{hrc};font-family:monospace;min-width:70px;">❤️ {hr} BPM</div>
          <div style="color:#334155;font-size:0.72rem;">{a.created_at.strftime('%H:%M')}</div>
          {'<div style="color:'+ac+';font-size:0.7rem;font-weight:700;">◀ SELECTED</div>' if is_sel else ''}
        </div>""", unsafe_allow_html=True)

        b1,b2,b3 = st.columns([1,1,4])
        if b1.button("🔼 Deselect" if is_sel else "📍 Select",
                     key=f"sel_{a.alert_id}", use_container_width=True):
            st.session_state["selected_map_alert"] = None if is_sel else a.alert_id
            st.rerun()
        if b2.button("🚓 Dispatch", key=f"mm_disp_{a.alert_id}", use_container_width=True):
            st.success(f"Dispatched to {name} at {a.latitude},{a.longitude}")

        if is_sel:
            st.markdown(f"""
            <div style="background:rgba(0,229,255,0.04);border:1px solid rgba(0,229,255,0.2);
                        border-radius:8px;padding:12px 18px;margin:4px 0 12px 0;font-size:0.82rem;">
              <div style="color:#00e5ff;font-size:0.7rem;letter-spacing:0.12em;
                          margin-bottom:10px;font-family:monospace;">👤 PASSENGER DETAIL — {name}</div>
              <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;">
                <div><div style="color:#475569;font-size:0.68rem;">NAME</div>
                     <div style="color:#e2e8f0;font-weight:600;">{name}</div></div>
                <div><div style="color:#475569;font-size:0.68rem;">PHONE</div>
                     <div style="color:#e2e8f0;">{phone}</div></div>
                <div><div style="color:#475569;font-size:0.68rem;">HEART RATE</div>
                     <div style="color:{hrc};font-weight:700;">{hr} BPM</div></div>
                <div><div style="color:#475569;font-size:0.68rem;">ALERT TYPE</div>
                     <div style="color:{ac};font-weight:600;">{a.alert_type}</div></div>
                <div><div style="color:#475569;font-size:0.68rem;">LAT</div>
                     <div style="color:#e2e8f0;font-family:monospace;">{a.latitude}</div></div>
                <div><div style="color:#475569;font-size:0.68rem;">LON</div>
                     <div style="color:#e2e8f0;font-family:monospace;">{a.longitude}</div></div>
                <div><div style="color:#475569;font-size:0.68rem;">ALERT ID</div>
                     <div style="color:#e2e8f0;font-family:monospace;">ALT-{a.alert_id}</div></div>
                <div><div style="color:#475569;font-size:0.68rem;">TIME</div>
                     <div style="color:#e2e8f0;">{a.created_at.strftime('%H:%M:%S')}</div></div>
              </div>
            </div>""", unsafe_allow_html=True)

    st.divider()
    if st.button("🔄 Refresh Map", use_container_width=True):
        st.session_state["selected_map_alert"] = None
        st.rerun()