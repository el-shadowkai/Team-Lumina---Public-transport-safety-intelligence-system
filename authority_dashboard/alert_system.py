import streamlit as st
import datetime
import random
import time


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


def show():
    st.title("🚨 Alert Management System")
    st.write(
        "Monitor incoming alerts in real time, acknowledge incidents, "
        "and dispatch the nearest police station."
    )
    st.divider()

    # ── Init alert queue ──────────────────────────────────────────────────────
    if "alert_queue" not in st.session_state:
        st.session_state["alert_queue"] = [_new_alert() for _ in range(6)]

    queue = st.session_state["alert_queue"]

    # ── Controls ──────────────────────────────────────────────────────────────
    col_a, col_b, col_c = st.columns(3)

    if col_a.button("➕ Simulate Incoming Alert", use_container_width=True):
        st.session_state["alert_queue"].insert(0, _new_alert())
        st.rerun()

    if col_b.button("✅ Acknowledge All", use_container_width=True):
        for a in st.session_state["alert_queue"]:
            a["acknowledged"] = True
        st.success("All alerts acknowledged.")
        st.rerun()

    if col_c.button("🗑 Clear Resolved", use_container_width=True):
        st.session_state["alert_queue"] = [
            a for a in st.session_state["alert_queue"] if not a["dispatched"]
        ]
        st.rerun()

    st.divider()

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
        st.divider()
        with st.expander(f"✅ Dispatched / Resolved ({len(completed)})"):
            for alert in completed:
                st.markdown(
                    f"✅  **{alert['id']}** — {alert['icon']} {alert['type']} · "
                    f"{alert['name']} · {alert['location']} · {alert['time']}"
                )