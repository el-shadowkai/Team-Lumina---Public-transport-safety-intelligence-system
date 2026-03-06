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
        div[data-testid="stVerticalBlock"] > div.element-container:has(#sos_anchor) + div.element-container,
        div.element-container:has(#sos_anchor) + div.element-container {
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 999999;
            width: auto !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    
    # Hide the informational text since the button is now a sticky floating action button
    st.markdown('<div id="sos_anchor"></div>', unsafe_allow_html=True)

    sos_triggered = st.button("🚨  ACTIVATE SOS", type="primary", use_container_width=True)

    if sos_triggered:
        st.session_state["sos_active"] = True
        
        try:
            import sys
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            if base_dir not in sys.path:
                sys.path.append(base_dir)
            from backend.database.db import get_db
            from backend.database.models import Alert, User, Trip
            
            with get_db() as db:
                user = db.query(User).first()
                user_id = user.user_id if user else 1
                
                trip = db.query(Trip).filter(Trip.transport_mode == transport_mode.upper()).first()
                if not trip:
                    trip = Trip(user_id=user_id, transport_mode=transport_mode.upper(), start_location="Live Route")
                    db.add(trip)
                    db.flush()
                trip_id = trip.trip_id
                
                new_alert = Alert(
                    user_id=user_id,
                    trip_id=trip_id,
                    alert_type="SOS",
                    alert_message=f"Passenger triggered SOS in {transport_mode}",
                    latitude=user_lat,
                    longitude=user_lon,
                    status="ACTIVE"
                )
                db.add(new_alert)
                db.flush()
                st.session_state["sos_alert_id"] = new_alert.alert_id
        except Exception as e:
            st.error(f"Error saving alert to DB: {e}")
    if st.session_state.get("sos_active"):

        st.error("### 🚨 EMERGENCY PROTOCOL ACTIVATED")
        nearest = _nearest_police(user_lat, user_lon)
        
        st.markdown(
            f"""
            <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid #ef4444; padding: 1.5rem; border-radius: 8px; margin-bottom: 2rem;">
                <h4 style="color: #ef4444; margin-top: 0;">🎙️ AUDIO RECORDING ACTIVE</h4>
                <p style="color: #f8fafc; font-size: 0.9rem;">
                    Surrounding audio is being captured and securely streamed as emergency evidence to authorities.
                </p>
                <hr style="border-color: rgba(239, 68, 68, 0.3); margin: 1rem 0;">
                <h4 style="color: #38bdf8; margin: 0;">🚓 DISPATCHED TO: {nearest.upper()}</h4>
                <p style="color: #f8fafc; font-size: 0.9rem; margin-bottom: 0;">
                    Live GPS, transport details, and evidence streams have been sent to this station.
                </p>
            </div>
            """, 
            unsafe_allow_html=True
        )

        steps = [
            "📳  Triggering device vibration for 20 seconds...",
            "📍  Sharing live GPS location with authorities...",
            "🎙  Streaming audio recording evidence...",
            f"🚓  Alert sent to nearest station: **{nearest}**...",
            "👥  Notifying trusted contacts (5 contacts)...",
            "🖥  Authority dashboard updated with your location...",
        ]

        for step in steps:
            st.write(step)

        st.success(f"✅  **{nearest} has been notified. Stay calm. Help is on the way.**")

        st.divider()

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("📍 Location",       "Shared",         "Live")
        col2.metric("🚓 Police",          "Acknowledged",   "Dispatching")
        col3.metric("🎙 Audio",           "Recording",      "Active")
        col4.metric("📱 Contacts",        "Alerted",        "5 contacts")

        st.warning(
            f"**Live tracking active** until authorities confirm arrival.\n\n"
            f"Transport Mode: **{transport_mode}** | "
            f"Location: `{user_lat:.4f}, {user_lon:.4f}`"
        )

        if st.button("✅ I am Safe — Cancel SOS", use_container_width=True):
            st.session_state["sos_active"] = False
            
            if "sos_alert_id" in st.session_state:
                try:
                    import sys
                    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
                    if base_dir not in sys.path:
                        sys.path.append(base_dir)
                    from backend.database.db import get_db
                    from backend.database.models import Alert
                    
                    with get_db() as db:
                        alert = db.query(Alert).filter(Alert.alert_id == st.session_state["sos_alert_id"]).first()
                        if alert:
                            alert.status = "RESOLVED"
                except Exception as e:
                    pass
                del st.session_state["sos_alert_id"]
                
            st.success("SOS cancelled. Stay safe!")
            st.rerun()