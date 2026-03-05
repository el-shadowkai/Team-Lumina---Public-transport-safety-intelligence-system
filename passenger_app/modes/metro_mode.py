import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import os
from streamlit_folium import st_folium

from components.map_view import metro_map, calculate_risk
from components.sensor_panel import sensor_panel
from components.sos_button import sos_panel


def _metro_risk_score(row):
    lighting_risk = 100 - row["lighting"]
    score = (
        0.35 * row["incident_rate"]
        + 0.35 * lighting_risk
        + 0.30 * row["crowd_density"]
    ) / 1.7
    return round(score, 1)


def _risk_label(score):
    if score < 30:
        return ("🟢 SAFE", "success")
    elif score < 60:
        return ("🟡 MODERATE RISK", "warning")
    else:
        return ("🔴 HIGH RISK", "error")


def show():
    st.title("🚇 Metro Safety Monitor")
    st.write(
        "SafeSphere monitors metro stations and train carriages for passenger safety, "
        "crowd density, and distress signals."
    )
    st.divider()

    # ── Load stations ──────────────────────────────────────────────────────────
    base     = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    stations = pd.read_csv(os.path.join(base, "data", "metro_station_data.csv"))
    stations["risk_score"] = stations.apply(_metro_risk_score, axis=1)

    # ── Selection ──────────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    line     = col1.selectbox("Metro Line",    ["Blue Line", "Green Line", "Airport Line"])
    station  = col2.selectbox("Station",       stations["station_name"].tolist())
    carriage = col3.selectbox("Carriage No.",  [1, 2, 3, 4, 5, 6])

    start = st.button("🚇 Start Metro Monitoring", use_container_width=True)

    if start:
        st.session_state["metro_started"]  = True
        st.session_state["metro_station"]  = station
        st.session_state["metro_carriage"] = carriage
        st.session_state["metro_line"]     = line

    if st.session_state.get("metro_started"):
        sel_station  = st.session_state.get("metro_station",  station)
        sel_carriage = st.session_state.get("metro_carriage", carriage)
        sel_line     = st.session_state.get("metro_line",     line)

        row = stations[stations["station_name"] == sel_station].iloc[0]
        lat = row["lat"]
        lon = row["lon"]

        st.success(f"✅  Monitoring **{sel_station}** | {sel_line} | Carriage **{sel_carriage}**")
        st.divider()

        # ── Station map ────────────────────────────────────────────────────────
        st.subheader("🗺 Station Location")
        m = metro_map(lat, lon, sel_station)
        st_folium(m, width=None, height=450, returned_objects=[])
        st.divider()

        # ── Safety metrics ─────────────────────────────────────────────────────
        st.subheader("📊 Station Safety Analysis")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("💡 Lighting",      f"{row['lighting']} lux",        "Good" if row["lighting"] > 60 else "Low")
        c2.metric("👥 Crowd Density", row["crowd_density"],             "High" if row["crowd_density"] > 70 else "Normal")
        c3.metric("⚠️ Incident Rate",  row["incident_rate"],             "High" if row["incident_rate"] > 20 else "Low")
        c4.metric("🎯 Risk Score",     row["risk_score"],                "")

        label, kind = _risk_label(row["risk_score"])

        st.divider()
        if kind == "success":
            st.success(f"**Station Status: {label}**")
        elif kind == "warning":
            st.warning(f"**Station Status: {label}** — Exercise caution at this station.")
        else:
            st.error(f"**Station Status: {label}** — High incident rate. Stay vigilant.")

        st.divider()

        # ── Carriage info ──────────────────────────────────────────────────────
        st.subheader(f"🚆 Carriage {sel_carriage} Monitoring")
        st.info(
            f"You are in **Carriage {sel_carriage}** of the **{sel_line}** at "
            f"**{sel_station}** station.\n\n"
            "SafeSphere is monitoring wearable data and environmental sensors inside your carriage."
        )

        # ── Live sensors ───────────────────────────────────────────────────────
        if st.button("🔄 Refresh Sensor Data", use_container_width=True):
            st.rerun()

        sensor_panel()

        st.divider()

        # ── SOS ────────────────────────────────────────────────────────────────
        sos_panel(user_lat=lat, user_lon=lon, transport_mode=f"Metro — {sel_line} — Carriage {sel_carriage}")

        st.divider()
        if st.button("🏁 End Metro Journey", use_container_width=True):
            st.session_state["metro_started"] = False
            st.success("Journey ended. Stay safe!")
            st.rerun()