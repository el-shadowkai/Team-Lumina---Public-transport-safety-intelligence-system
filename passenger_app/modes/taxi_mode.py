import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import folium
import time
import random
import os
import json
import math
from streamlit_folium import st_folium

from components.sensor_panel import sensor_panel
from components.sos_button import sos_panel
from components.risk_zones import add_risk_zones, CITY_RISK_ZONES


# ─────────────────────────────────────────────
# Simulated taxi route (Coimbatore)
# ─────────────────────────────────────────────
TAXI_ROUTE = [
    (11.0168, 76.9558),
    (11.0180, 76.9590),
    (11.0195, 76.9630),
    (11.0210, 76.9680),
    (11.0220, 76.9700),   # enters moderate zone
    (11.0235, 76.9730),
    (11.0250, 76.9760),
    (11.0240, 76.9800),
    (11.0230, 76.9850),
    (11.0220, 76.9900),
    (11.0200, 76.9950),   # enters high-risk zone
    (11.0180, 76.9980),
    (11.0165, 77.0000),
    (11.0155, 77.0050),
    (11.0150, 77.0100),
]

HIGH_RISK_ZONE_CENTER = (11.0150, 77.0000)  # Singanallur
MODERATE_ZONE_CENTER  = (11.0250, 76.9800)  # Peelamedu


def _distance(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def _get_zone_status(lat, lon):
    if _distance((lat, lon), HIGH_RISK_ZONE_CENTER) < 0.015:
        return "high"
    elif _distance((lat, lon), MODERATE_ZONE_CENTER) < 0.015:
        return "moderate"
    return "safe"


def show():
    st.title("🚕 Taxi Live Safety Monitor")
    st.write(
        "SafeSphere tracks your taxi trip in real time, detects route deviations, "
        "monitors wearable heart rate, and raises alerts when entering unsafe zones."
    )
    st.divider()

    # ── Trip inputs ────────────────────────────────────────────────────────────
    col1, col2 = st.columns(2)
    taxi_number  = col1.text_input("Taxi Number", placeholder="e.g. TN33 AB 1234")
    destination  = col2.text_input("Destination", placeholder="e.g. Singanallur")

    start_trip = st.button("🚕  Start Trip Simulation", use_container_width=True)

    if start_trip:
        st.session_state["taxi_started"] = True
        st.session_state["taxi_pos"]     = 0
        st.session_state["sos_active"]   = False

    # ── Step-by-step simulation ────────────────────────────────────────────────
    if st.session_state.get("taxi_started"):

        pos   = st.session_state.get("taxi_pos", 0)
        total = len(TAXI_ROUTE)

        if pos < total:
            lat, lon = TAXI_ROUTE[pos]
            zone     = _get_zone_status(lat, lon)

            # ── Map ────────────────────────────────────────────────────────────
            st.subheader("🗺 Live Taxi Location")
            m = folium.Map(location=[lat, lon], zoom_start=14, tiles="cartodbpositron")

            # Risk zones overlay
            m = add_risk_zones(m)

            # Taxi marker
            folium.Marker(
                location=[lat, lon],
                popup="🚕 Your Taxi",
                icon=folium.Icon(color="blue", icon="car", prefix="fa"),
            ).add_to(m)

            # Travelled path
            if pos > 0:
                folium.PolyLine(
                    TAXI_ROUTE[: pos + 1],
                    color="blue",
                    weight=4,
                    opacity=0.6,
                    dash_array="6 4",
                ).add_to(m)

            # Remaining path
            if pos < total - 1:
                folium.PolyLine(
                    TAXI_ROUTE[pos:],
                    color="gray",
                    weight=3,
                    opacity=0.35,
                ).add_to(m)

            st_folium(m, width=None, height=500, returned_objects=[])
            st.caption(
                f"Stop {pos + 1} / {total} — "
                f"Coordinates: `{lat:.4f}, {lon:.4f}`"
            )

            st.divider()

            # ── Zone alert ─────────────────────────────────────────────────────
            if zone == "high":
                st.error(
                    "🔴  **DANGER — High Risk Zone Detected!**\n\n"
                    "This area has **low lighting**, **high crime rate**, and past incidents. "
                    "SafeSphere is monitoring closely."
                )
            elif zone == "moderate":
                st.warning(
                    "🟡  **Caution — Moderate Risk Zone**\n\n"
                    "Elevated crowd density detected. Stay alert."
                )
            else:
                st.success("🟢  Area is SAFE — travelling normally.")

            # ── Route deviation (random demo) ──────────────────────────────────
            deviation = random.random() < 0.12  # 12% chance per step
            if deviation:
                st.error(
                    "⚠️  **Route Deviation Detected!**  "
                    "Taxi is more than 200 m off the expected route. Safety check triggered."
                )

            st.divider()

            # ── Sensor panel ───────────────────────────────────────────────────
            sensors = sensor_panel()

            st.divider()

            # ── Auto-advance controls ──────────────────────────────────────────
            col_a, col_b, col_c = st.columns(3)
            if col_a.button("▶ Next Stop", use_container_width=True):
                st.session_state["taxi_pos"] = pos + 1
                st.rerun()

            if col_b.button("⏩ Auto-Simulate (3 steps)", use_container_width=True):
                for _ in range(3):
                    st.session_state["taxi_pos"] = min(
                        st.session_state["taxi_pos"] + 1, total - 1
                    )
                st.rerun()

            if col_c.button("🏁 End Trip", use_container_width=True):
                st.session_state["taxi_started"] = False
                st.session_state["taxi_pos"]     = 0
                st.success("Trip ended. Stay safe!")
                st.rerun()

            # ── SOS ────────────────────────────────────────────────────────────
            st.divider()
            sos_panel(user_lat=lat, user_lon=lon, transport_mode="Taxi")

        else:
            st.success("🏁  **Trip Completed** — You have reached your destination!")
            st.balloons()
            if st.button("Start New Trip"):
                st.session_state["taxi_started"] = False
                st.session_state["taxi_pos"]     = 0
                st.rerun()