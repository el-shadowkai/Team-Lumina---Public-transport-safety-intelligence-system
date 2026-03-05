import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import os
from streamlit_folium import st_folium

from components.map_view import bus_route_map, calculate_risk, risk_label
from components.sensor_panel import sensor_panel
from components.sos_button import sos_panel


def show():
    st.title("🚌 Bus Route Safety Intelligence")
    st.write(
        "Select your bus number. SafeSphere analyses every stop on the route "
        "and colour-codes the map — **green** for safe, **orange** for moderate risk, "
        "**red** for high risk."
    )
    st.divider()

    # ── Bus Selection ──────────────────────────────────────────────────────────
    col1, col2 = st.columns([2, 1])
    bus_no = col1.selectbox("Select Bus Number", ["45B", "21G", "S1", "3C", "12A"])

    analyse = col2.button("🔍 Analyse Route", use_container_width=True)

    if analyse or st.session_state.get("bus_analysed"):
        st.session_state["bus_analysed"] = True
        st.session_state["bus_no"] = bus_no

    if st.session_state.get("bus_analysed"):
        selected = st.session_state.get("bus_no", bus_no)

        # ── Load data ─────────────────────────────────────────────────────────
        base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        routes = pd.read_csv(os.path.join(base, "data", "bus_routes.csv"))
        env    = pd.read_csv(os.path.join(base, "data", "bus_stop_environment.csv"))

        route = routes[routes["bus_no"] == selected].copy()
        route = route.merge(env, on="stop_name")
        route["risk_score"] = route.apply(calculate_risk, axis=1)
        route = route.sort_values("sequence").reset_index(drop=True)

        # ── Route map ─────────────────────────────────────────────────────────
        st.subheader(f"🗺  Route Map — Bus {selected}")
        m, _ = bus_route_map(selected)
        st_folium(m, width=None, height=500, returned_objects=[])

        st.caption(
            "🟢 Green = Safe &nbsp;&nbsp; 🟡 Orange = Moderate Risk &nbsp;&nbsp; 🔴 Red = High Risk"
        )
        st.divider()

        # ── Risk Summary ──────────────────────────────────────────────────────
        st.subheader("📊 Route Risk Summary")

        safe     = len(route[route["risk_score"] < 30])
        moderate = len(route[(route["risk_score"] >= 30) & (route["risk_score"] < 60)])
        high     = len(route[route["risk_score"] >= 60])
        total    = len(route)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("🛑 Total Stops",        total)
        c2.metric("🟢 Safe Stops",          safe)
        c3.metric("🟡 Moderate Risk",       moderate)
        c4.metric("🔴 High Risk Stops",     high)

        # Overall route safety
        avg_score = route["risk_score"].mean()
        st.divider()

        if avg_score < 30:
            st.success(f"✅ **This route is SAFE** (average risk score: {avg_score:.1f})")
        elif avg_score < 60:
            st.warning(f"⚠️ **This route has MODERATE RISK** (average risk score: {avg_score:.1f}). Stay alert.")
        else:
            st.error(f"🚨 **This route is HIGH RISK** (average risk score: {avg_score:.1f}). Consider an alternative.")

        st.divider()

        # ── High-risk stops list ──────────────────────────────────────────────
        high_risk_stops = route[route["risk_score"] >= 60]["stop_name"].tolist()
        if high_risk_stops:
            st.warning("⚠️  **High Risk Stops on this route:**")
            for stop in high_risk_stops:
                st.write(f"&nbsp;&nbsp;&nbsp;• {stop}")
        else:
            st.success("✅  No high-risk stops detected on this route.")

        st.divider()

        # ── Stops detail table ────────────────────────────────────────────────
        with st.expander("📍 View All Stops Data"):
            display = route[["stop_name","lighting","crowd_density","crime_rate","accident_rate","risk_score"]].copy()
            display.columns = ["Stop","Lighting (lux)","Crowd Density","Crime Rate","Accident Rate","Risk Score"]
            st.dataframe(display, use_container_width=True)

        st.divider()

        # ── Live sensors ──────────────────────────────────────────────────────
        if st.button("🔄 Refresh Live Sensors", use_container_width=True):
            st.rerun()
        sensor_panel()

        st.divider()

        # ── SOS ───────────────────────────────────────────────────────────────
        sos_panel(transport_mode="Bus")