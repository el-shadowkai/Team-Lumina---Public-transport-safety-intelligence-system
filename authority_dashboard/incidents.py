import streamlit as st
import pandas as pd
import datetime
import random


# ─────────────────────────────────────────────
# Shared incident generator (importable)
# ─────────────────────────────────────────────

ALERT_TYPES = [
    {"type": "SOS",              "icon": "🚨", "row_cls": "sos",  "badge_cls": "badge-sos"},
    {"type": "Route Deviation",  "icon": "⚠️", "row_cls": "dev",  "badge_cls": "badge-dev"},
    {"type": "Heart Rate Spike", "icon": "❤️", "row_cls": "dist", "badge_cls": "badge-dist"},
    {"type": "High Risk Zone",   "icon": "🔴", "row_cls": "info", "badge_cls": "badge-info"},
]
NAMES     = ["Priya S.", "Kavya R.", "Ananya M.", "Deepa K.", "Meena V.", "Lakshmi P.", "Renu T.", "Sujatha N."]
LOCATIONS = ["Gandhipuram", "Singanallur", "Ukkadam", "Peelamedu", "TownHall", "Thudiyalur", "Podanur", "Saravanampatti"]
MODES     = ["🚕 Taxi", "🚌 Bus 45B", "🚇 Metro Blue", "🚕 Taxi", "🚌 Bus 21G", "🚇 Metro Green"]


def generate_incidents(n=20):
    now = datetime.datetime.now()
    incidents = []
    for i in range(n):
        at = random.choice(ALERT_TYPES)
        incidents.append({
            "id":        f"INC-{2000 + i}",
            "name":      random.choice(NAMES),
            "location":  random.choice(LOCATIONS),
            "mode":      random.choice(MODES),
            "type":      at["type"],
            "icon":      at["icon"],
            "row_cls":   at["row_cls"],
            "badge_cls": at["badge_cls"],
            "time":      (now - datetime.timedelta(minutes=random.randint(1, 480))).strftime("%H:%M"),
            "date":      (now - datetime.timedelta(days=random.randint(0, 7))).strftime("%d %b"),
            "status":    random.choice(["ACTIVE", "ACTIVE", "RESOLVED", "RESOLVED", "PENDING"]),
            "hr":        random.randint(68, 132),
            "lat":       round(random.uniform(10.97, 11.09), 4),
            "lon":       round(random.uniform(76.93, 77.05), 4),
            "response_time": random.randint(3, 25),
        })
    return sorted(incidents, key=lambda x: x["time"], reverse=True)


# ─────────────────────────────────────────────
# Page renderer  (called from dashboard.py)
# ─────────────────────────────────────────────

def show():
    st.title("📋 Incident Management")
    st.write("Full history of all reported incidents across all transport modes.")
    st.divider()

    # ── Init or reload ────────────────────────────────────────────────────────
    if "incidents" not in st.session_state:
        st.session_state["incidents"] = generate_incidents(30)

    incidents = st.session_state["incidents"]

    # ── Summary strip ─────────────────────────────────────────────────────────
    total    = len(incidents)
    active   = sum(1 for i in incidents if i["status"] == "ACTIVE")
    resolved = sum(1 for i in incidents if i["status"] == "RESOLVED")
    pending  = sum(1 for i in incidents if i["status"] == "PENDING")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📁 Total",    total)
    c2.metric("🔴 Active",   active)
    c3.metric("✅ Resolved", resolved)
    c4.metric("⏳ Pending",  pending)

    st.divider()

    # ── Filters ───────────────────────────────────────────────────────────────
    fc1, fc2, fc3, fc4 = st.columns(4)
    f_type   = fc1.selectbox("Type",     ["All", "SOS", "Route Deviation", "Heart Rate Spike", "High Risk Zone"])
    f_mode   = fc2.selectbox("Mode",     ["All", "Taxi", "Bus", "Metro"])
    f_status = fc3.selectbox("Status",   ["All", "ACTIVE", "RESOLVED", "PENDING"])
    f_loc    = fc4.selectbox("Location", ["All"] + LOCATIONS)

    filtered = incidents
    if f_type   != "All": filtered = [i for i in filtered if i["type"]    == f_type]
    if f_mode   != "All": filtered = [i for i in filtered if f_mode in i["mode"]]
    if f_status != "All": filtered = [i for i in filtered if i["status"]  == f_status]
    if f_loc    != "All": filtered = [i for i in filtered if i["location"] == f_loc]

    st.caption(f"Showing **{len(filtered)}** of **{total}** incidents")
    st.divider()

    # ── Incident cards ────────────────────────────────────────────────────────
    if not filtered:
        st.info("No incidents match the selected filters.")
        return

    for inc in filtered:
        status_color = {"ACTIVE": "#ff4444", "RESOLVED": "#00ffb4", "PENDING": "#ffaa00"}.get(inc["status"], "#94a3b8")

        with st.expander(
            f"{inc['icon']}  {inc['id']}  ·  {inc['name']}  ·  {inc['location']}  ·  {inc['date']} {inc['time']}",
            expanded=False,
        ):
            col_a, col_b, col_c = st.columns(3)

            col_a.markdown(f"**Passenger:** {inc['name']}")
            col_a.markdown(f"**Mode:** {inc['mode']}")
            col_a.markdown(f"**Location:** {inc['location']}")

            col_b.markdown(f"**Type:** {inc['icon']} {inc['type']}")
            col_b.markdown(f"**Heart Rate:** {inc['hr']} BPM")
            col_b.markdown(f"**Response Time:** {inc['response_time']} min")

            col_c.markdown(
                f"**Status:** <span style='color:{status_color}; font-weight:700'>{inc['status']}</span>",
                unsafe_allow_html=True,
            )
            col_c.markdown(f"**Coordinates:** `{inc['lat']}, {inc['lon']}`")
            col_c.markdown(f"**Time:** {inc['date']} {inc['time']}")

            st.markdown("---")

            btn1, btn2, btn3 = st.columns(3)

            if btn1.button("🚓 Dispatch Police", key=f"dp_{inc['id']}"):
                st.success(f"Police dispatched to {inc['location']}")

            if btn2.button("✅ Mark Resolved", key=f"mr_{inc['id']}"):
                for item in st.session_state["incidents"]:
                    if item["id"] == inc["id"]:
                        item["status"] = "RESOLVED"
                st.success("Marked as resolved.")
                st.rerun()

            if btn3.button("🗑 Delete Record", key=f"del_{inc['id']}"):
                st.session_state["incidents"] = [
                    item for item in st.session_state["incidents"] if item["id"] != inc["id"]
                ]
                st.warning("Record deleted.")
                st.rerun()

    st.divider()

    # ── Export as CSV ─────────────────────────────────────────────────────────
    export_df = pd.DataFrame([{
        "ID":            i["id"],
        "Passenger":     i["name"],
        "Type":          i["type"],
        "Mode":          i["mode"],
        "Location":      i["location"],
        "Heart Rate":    i["hr"],
        "Date":          i["date"],
        "Time":          i["time"],
        "Status":        i["status"],
        "Response (min)": i["response_time"],
        "Lat":           i["lat"],
        "Lon":           i["lon"],
    } for i in incidents])

    csv = export_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️  Export Incident Log as CSV",
        data=csv,
        file_name=f"safesphere_incidents_{datetime.date.today()}.csv",
        mime="text/csv",
        use_container_width=True,
    )

    col_reload, _ = st.columns([1, 3])
    if col_reload.button("🔄 Regenerate Demo Data"):
        st.session_state["incidents"] = generate_incidents(30)
        st.rerun()