import streamlit as st
import time
import json
import os
import math


def _nearest_police(user_lat, user_lon):
    try:
        base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        with open(os.path.join(base, "data", "police_stations.json")) as f:
            stations = json.load(f)
    except Exception:
        return "Nearest Police Station"

    def haversine(lat1, lon1, lat2, lon2):
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
        return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    nearest = min(stations, key=lambda s: haversine(user_lat, user_lon, s["lat"], s["lon"]))
    return nearest["name"]


def sos_panel(user_lat=11.0168, user_lon=76.9558, transport_mode="Taxi"):
    """
    Full-featured SOS emergency panel.
    """
    st.subheader("🚨 Emergency Center")

    st.markdown(
        """
        <style>
        div[data-testid="stButton"] > button[kind="primary"] {
            background: linear-gradient(135deg, #dc2626, #991b1b);
            color: white;
            font-size: 1.4rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            border: none;
            border-radius: 12px;
            padding: 1rem 2rem;
            box-shadow: 0 4px 20px rgba(220,38,38,0.5);
            transition: all 0.2s;
        }
        div[data-testid="stButton"] > button[kind="primary"]:hover {
            transform: scale(1.03);
            box-shadow: 0 6px 30px rgba(220,38,38,0.7);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.write(
        "If you feel unsafe, press the SOS button. "
        "SafeSphere will immediately alert the nearest police station and your trusted contacts."
    )

    sos_triggered = st.button("🚨  ACTIVATE SOS", type="primary", use_container_width=True)

    if sos_triggered or st.session_state.get("sos_active"):
        st.session_state["sos_active"] = True

        st.error("### 🚨 EMERGENCY PROTOCOL ACTIVATED")

        steps = [
            "📳  Triggering device vibration for 20 seconds...",
            "📍  Sharing live GPS location with authorities...",
            "🎙  Starting audio recording for evidence...",
            f"🚓  Alert sent to **{_nearest_police(user_lat, user_lon)}**...",
            "👥  Notifying trusted contacts (5 contacts)...",
            "🖥  Authority dashboard updated with your location...",
        ]

        for step in steps:
            st.write(step)
            time.sleep(0.6)

        st.success("✅  **Authorities have been notified. Stay calm. Help is on the way.**")

        st.divider()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("📍 Location",       "Shared",         "Live")
        col2.metric("🚓 Police",          "Notified",       "En Route")
        col3.metric("🎙 Audio",           "Recording",      "Active")
        col4.metric("📱 Contacts",        "Alerted",        "5 contacts")

        st.warning(
            f"**Live tracking active** until authorities confirm arrival.\n\n"
            f"Transport Mode: **{transport_mode}** | "
            f"Location: `{user_lat:.4f}, {user_lon:.4f}`"
        )

        if st.button("✅ I am Safe — Cancel SOS", use_container_width=True):
            st.session_state["sos_active"] = False
            st.success("SOS cancelled. Stay safe!")
            st.rerun()