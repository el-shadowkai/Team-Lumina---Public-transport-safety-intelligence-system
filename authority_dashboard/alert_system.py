import streamlit as st
import datetime, os, sys, time

_DASH_DIR = os.path.dirname(os.path.abspath(__file__))
if _DASH_DIR not in sys.path:
    sys.path.insert(0, _DASH_DIR)

<<<<<<< HEAD
NAMES     = ["Priya S.", "Kavya R.", "Ananya M.", "Deepa K.", "Meena V.", "Lakshmi P.", "Renu T.", "Sujatha N."]
LOCATIONS = ["Gandhipuram", "Singanallur", "Ukkadam", "Peelamedu", "TownHall", "Thudiyalur", "Podanur", "Saravanampatti"]
MODES     = ["🚕 Taxi", "🚌 Bus 45B", "🚇 Metro Blue", "🚕 Taxi", "🚌 Bus 21G", "🚇 Metro Green"]

POLICE_STATIONS = [
    "Gandhipuram Police Station",
    "Peelamedu Police Station",
    "Singanallur Police Station",
    "Ukkadam Police Station",
    "Saravanampatti Police Station",
    "Podanur Police Station",
    "Thudiyalur Police Station",
    "Airport Police Station",
]


def _new_alert():
    types = [
        ("SOS",              "🚨", "#ef4444",  "CRITICAL"),
        ("Route Deviation",  "⚠️", "#f59e0b",  "HIGH"),
        ("Heart Rate Spike", "❤️", "#8b5cf6",  "MEDIUM"),
        ("High Risk Zone",   "🔴", "#0ea5e9",  "LOW"),
    ]
    t, icon, color, severity = random.choice(types)
    return {
        "id":       f"ALT-{random.randint(5000,9999)}",
        "type":     t,
        "icon":     icon,
        "color":    color,
        "severity": severity,
        "name":     random.choice(NAMES),
        "location": random.choice(LOCATIONS),
        "mode":     random.choice(MODES),
        "station":  random.choice(POLICE_STATIONS),
        "hr":       random.randint(72, 132),
        "lat":      round(random.uniform(10.97, 11.09), 4),
        "lon":      round(random.uniform(76.93, 77.05), 4),
        "time":     datetime.datetime.now().strftime("%H:%M:%S"),
        "acknowledged": False,
        "dispatched":   False,
    }
=======
from db_utils import (
    get_active_alerts, get_all_alerts, get_user_by_id,
    get_latest_wearable, get_police_stations_as_dicts,
    get_trips_by_user, resolve_alert, DB_AVAILABLE,
)
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2

ALERT_HEX  = {"SOS":"#ff4444","ROUTE_DEVIATION":"#ffaa00","DISTRESS":"#a78bfa","ZONE":"#38bdf8"}
ALERT_ICON = {"SOS":"🚨","ROUTE_DEVIATION":"⚠️","DISTRESS":"❤️","ZONE":"🔴"}
SEV_ORDER  = {"SOS":"CRITICAL","ROUTE_DEVIATION":"HIGH","DISTRESS":"MEDIUM","ZONE":"LOW"}

def show():
    st.title("🚨 Alert Management System")
    st.write("Live alerts from real passengers. All data pulled from the SafeSphere database.")
    st.divider()

    if "open_profile" not in st.session_state:
        st.session_state["open_profile"] = None

    active_alerts   = get_active_alerts()
    resolved_alerts = [a for a in get_all_alerts(50) if a.status == "RESOLVED"]
    police_stns     = get_police_stations_as_dicts()

    if not DB_AVAILABLE:
        st.warning("⚠️ Database offline. Connect the backend to see live passenger alerts.")

    s1,s2,s3,s4 = st.columns(4)
    s1.metric("🚨 SOS",             sum(1 for a in active_alerts if a.alert_type=="SOS"))
    s2.metric("⚠️ Route Deviation", sum(1 for a in active_alerts if a.alert_type=="ROUTE_DEVIATION"))
    s3.metric("❤️ Distress",        sum(1 for a in active_alerts if a.alert_type=="DISTRESS"))
    s4.metric("📥 Total Active",    len(active_alerts))
    st.divider()

<<<<<<< HEAD
    # ── Severity counts ───────────────────────────────────────────────────────
    crit  = sum(1 for a in queue if a["severity"] == "CRITICAL" and not a["dispatched"])
    high  = sum(1 for a in queue if a["severity"] == "HIGH"     and not a["dispatched"])
    med   = sum(1 for a in queue if a["severity"] == "MEDIUM"   and not a["dispatched"])
    total = len([a for a in queue if not a["dispatched"]])

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("🚨 CRITICAL", crit)
    s2.metric("⚠️ HIGH",      high)
    s3.metric("💛 MEDIUM",    med)
    s4.metric("📥 In Queue",  total)

    st.divider()

    # ── Alert queue cards ─────────────────────────────────────────────────────
    pending   = [a for a in queue if not a["dispatched"]]
    completed = [a for a in queue if a["dispatched"]]

    st.subheader(f"📥 Pending Alerts ({len(pending)})")

    if not pending:
        st.success("✅ No pending alerts. All incidents handled.")
    else:
        for alert in pending:
            ack_label = "✓ ACK" if alert["acknowledged"] else "NEW"
            ack_color = "#10b981" if alert["acknowledged"] else "#ef4444"

            with st.container():
                st.markdown(f"""
                <div style="
                    background: #ffffff;
                    border: 1px solid {alert['color']}44;
                    border-left: 4px solid {alert['color']};
                    border-radius: 8px;
                    padding: 1rem 1.2rem;
                    margin-bottom: 0.6rem;
                    font-size: 0.82rem;
                    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
                ">
                  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                    <span style="font-size:1rem; font-weight:700; color:{alert['color']}">
                      {alert['icon']}  {alert['type']}  —  {alert['id']}
                    </span>
                    <span style="
                      background: rgba(0,0,0,0.03);
                      border: 1px solid {ack_color}55;
                      color: {ack_color};
                      font-size: 0.65rem; letter-spacing: 0.1em;
                      padding: 2px 8px; border-radius: 4px;
                    ">{ack_label}</span>
                  </div>
                  <div style="display:grid; grid-template-columns: repeat(4,1fr); gap:0.4rem; color:#64748b;">
                    <div><b style="color:#0f172a">{alert['name']}</b><br><span style="font-size:0.7rem">Passenger</span></div>
                    <div><b style="color:#0f172a">{alert['location']}</b><br><span style="font-size:0.7rem">Location</span></div>
                    <div><b style="color:#0f172a">{alert['mode']}</b><br><span style="font-size:0.7rem">Mode</span></div>
                    <div><b style="color:{'#ef4444' if alert['hr']>105 else '#10b981'}">{alert['hr']} BPM</b><br><span style="font-size:0.7rem">Heart Rate</span></div>
                  </div>
                  <div style="margin-top:0.5rem; color:#475569; font-size:0.7rem;">
                    Nearest Station: {alert['station']}  ·  {alert['time']}  ·  {alert['lat']}, {alert['lon']}
                  </div>
                </div>
                """, unsafe_allow_html=True)

                b1, b2, b3 = st.columns(3)

                if not alert["acknowledged"]:
                    if b1.button("👁 Acknowledge", key=f"ack_{alert['id']}"):
                        alert["acknowledged"] = True
                        st.rerun()
                else:
                    b1.markdown("✓ *Acknowledged*")

                if b2.button("🚓 Dispatch Police", key=f"disp_{alert['id']}"):
                    alert["dispatched"]   = True
                    alert["acknowledged"] = True
                    st.success(f"🚓 Police dispatched from **{alert['station']}** to **{alert['location']}**")
                    time.sleep(0.5)
                    st.rerun()

                if b3.button("❌ Dismiss", key=f"dis_{alert['id']}"):
                    st.session_state["alert_queue"] = [
                        a for a in st.session_state["alert_queue"] if a["id"] != alert["id"]
                    ]
                    st.rerun()

    # ── Dispatched log ────────────────────────────────────────────────────────
    if completed:
=======
    # Quick-select passenger strip
    if active_alerts:
        st.markdown("#### 👥 Select Passenger")
        st.caption("Click a name to open their full profile instantly ↓")
        cols = st.columns(min(len(active_alerts), 4))
        for i, a in enumerate(active_alerts):
            u    = get_user_by_id(a.user_id)
            name = u.name if u else f"User #{a.user_id}"
            icon = ALERT_ICON.get(a.alert_type, "❓")
            is_op = st.session_state["open_profile"] == a.alert_id
            if cols[i%4].button(f"{icon} {name}", key=f"qs_{a.alert_id}",
                                use_container_width=True,
                                type="primary" if is_op else "secondary"):
                st.session_state["open_profile"] = None if is_op else a.alert_id
                st.rerun()
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2
        st.divider()

    st.subheader(f"📥 Active Alerts ({len(active_alerts)})")

    if not active_alerts:
        st.success("✅ No active alerts." if DB_AVAILABLE else "Start the backend to see live alerts.")
        return

    for a in active_alerts:
        u     = get_user_by_id(a.user_id)
        w     = get_latest_wearable(a.user_id)
        name  = u.name  if u else f"User #{a.user_id}"
        phone = u.phone if u else "N/A"
        hr    = w.heart_rate if w else "N/A"
        hrc   = "#ff4444" if isinstance(hr,int) and hr>105 else "#00ffb4"
        ac    = ALERT_HEX.get(a.alert_type, "#888")
        icon  = ALERT_ICON.get(a.alert_type, "❓")
        sev   = SEV_ORDER.get(a.alert_type, "LOW")
        is_op = st.session_state["open_profile"] == a.alert_id
        nearest = police_stns[0]["name"] if police_stns else "N/A"

        with st.container():
            st.markdown(f"""
            <div style="background:{'rgba(255,255,255,0.05)' if is_op else 'rgba(255,255,255,0.03)'};
                        border:{'2px solid '+ac if is_op else '1px solid '+ac+'44'};
                        border-left:4px solid {ac};border-radius:8px;
                        padding:1rem 1.2rem;margin-bottom:0.4rem;font-size:0.82rem;">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                <span style="font-size:1rem;font-weight:700;color:{ac}">{icon} {a.alert_type} — ALT-{a.alert_id}</span>
                <span style="background:rgba(255,68,68,0.15);border:1px solid rgba(255,68,68,0.3);
                             color:#ff4444;font-size:0.65rem;padding:2px 8px;border-radius:4px;">{sev}</span>
              </div>
              <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:0.4rem;color:#94a3b8;">
                <div><b style="color:#e2e8f0;">{name}</b>
                     <br><span style="font-size:0.68rem;color:#00e5ff;font-family:monospace;">{phone}</span>
                     <br><span style="font-size:0.7rem;">Passenger</span></div>
                <div><b style="color:#e2e8f0;">📍{a.latitude:.4f}</b>
                     <br><b style="color:#e2e8f0;">{a.longitude:.4f}</b>
                     <br><span style="font-size:0.7rem;">Coordinates</span></div>
                <div><b style="color:{ac};">{a.alert_type}</b>
                     <br><span style="font-size:0.7rem;">Type</span></div>
                <div><b style="color:{hrc};">{hr} BPM</b>
                     <br><span style="font-size:0.7rem;">Heart Rate</span></div>
              </div>
              <div style="margin-top:0.5rem;color:#475569;font-size:0.7rem;">
                Nearest: {nearest} · {a.created_at.strftime('%H:%M:%S')}
                {'· '+a.alert_message if a.alert_message else ''}
              </div>
            </div>""", unsafe_allow_html=True)

            b1,b2,b3,b4 = st.columns(4)
            if b1.button("🔼 Hide" if is_op else "👤 View Profile",
                         key=f"prof_{a.alert_id}", use_container_width=True):
                st.session_state["open_profile"] = None if is_op else a.alert_id
                st.rerun()
            if b2.button("🚓 Dispatch", key=f"disp_{a.alert_id}", use_container_width=True):
                st.success(f"Police dispatched to {name} at {a.latitude},{a.longitude}")
            if b3.button("✅ Resolve",  key=f"res_{a.alert_id}",  use_container_width=True):
                if resolve_alert(a.alert_id):
                    st.success("Resolved.")
                    time.sleep(0.3); st.rerun()
            if b4.button("❌ Dismiss",  key=f"dis_{a.alert_id}",  use_container_width=True):
                resolve_alert(a.alert_id); st.rerun()

            if is_op:
                trips = get_trips_by_user(a.user_id)
                lt    = trips[0] if trips else None
                st.markdown(f"""
                <div style="background:rgba(0,229,255,0.04);border:1px solid rgba(0,229,255,0.2);
                            border-radius:10px;padding:1.2rem 1.5rem;margin:0.2rem 0 0.8rem 0;">
                  <div style="font-size:0.75rem;color:#00e5ff;letter-spacing:0.12em;
                              margin-bottom:1rem;font-family:monospace;">
                    👤 LIVE PASSENGER PROFILE — {name}
                  </div>
                  <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;">
                    <div><div style="color:#475569;font-size:0.7rem;">FULL NAME</div>
                         <div style="color:#e2e8f0;font-weight:600;">{name}</div></div>
                    <div><div style="color:#475569;font-size:0.7rem;">PHONE</div>
                         <div style="color:#e2e8f0;">{phone}</div></div>
                    <div><div style="color:#475569;font-size:0.7rem;">USER ID</div>
                         <div style="color:#00e5ff;font-family:monospace;">USR-{a.user_id}</div></div>
                    <div><div style="color:#475569;font-size:0.7rem;">HEART RATE</div>
                         <div style="color:{hrc};font-weight:700;">{hr} BPM {'⚠️ ELEVATED' if isinstance(hr,int) and hr>105 else '✅ NORMAL'}</div></div>
                    <div><div style="color:#475569;font-size:0.7rem;">ALERT TYPE</div>
                         <div style="color:{ac};font-weight:600;">{a.alert_type}</div></div>
                    <div><div style="color:#475569;font-size:0.7rem;">TRANSPORT MODE</div>
                         <div style="color:#e2e8f0;">{lt.transport_mode if lt else 'N/A'}</div></div>
                    <div><div style="color:#475569;font-size:0.7rem;">FROM</div>
                         <div style="color:#e2e8f0;">{lt.start_location if lt else 'N/A'}</div></div>
                    <div><div style="color:#475569;font-size:0.7rem;">TO</div>
                         <div style="color:#e2e8f0;">{lt.destination if lt else 'N/A'}</div></div>
                    <div><div style="color:#475569;font-size:0.7rem;">NEAREST STATION</div>
                         <div style="color:#e2e8f0;">{nearest}</div></div>
                  </div>
                  <div style="margin-top:1rem;padding-top:0.8rem;border-top:1px solid rgba(255,255,255,0.06);
                              color:#475569;font-size:0.7rem;">
                    Triggered: {a.created_at.strftime('%Y-%m-%d %H:%M:%S')} · ALT-{a.alert_id}
                  </div>
                </div>""", unsafe_allow_html=True)

    if resolved_alerts:
        st.divider()
        with st.expander(f"✅ Recently Resolved ({len(resolved_alerts)})"):
            for a in resolved_alerts:
                u    = get_user_by_id(a.user_id)
                name = u.name if u else f"User #{a.user_id}"
                st.markdown(
                    f"✅ **ALT-{a.alert_id}** — {ALERT_ICON.get(a.alert_type,'❓')} "
                    f"{a.alert_type} · **{name}** · {a.created_at.strftime('%H:%M:%S')}"
                    + (f" → resolved {a.resolved_at.strftime('%H:%M:%S')}" if a.resolved_at else ""))