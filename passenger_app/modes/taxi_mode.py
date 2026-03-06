import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import folium
import pydeck as pdk
import pandas as pd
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
MILD_ZONE_CENTER      = (11.0180, 76.9590)  # Race Course
CRITICAL_ZONE_CENTER  = (11.0210, 76.9680)  # Gandhipuram


def _distance(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def _get_zone_status(lat, lon, sim_mode="Normal Trip"):
    multiplier = 1.35 if sim_mode == "Simulate Night Time" else 1.0

    if _distance((lat, lon), CRITICAL_ZONE_CENTER) < 0.012 * multiplier:
        return "critical"
    elif _distance((lat, lon), HIGH_RISK_ZONE_CENTER) < 0.015 * multiplier:
        return "high"
    elif _distance((lat, lon), MODERATE_ZONE_CENTER) < 0.015 * multiplier:
        return "moderate"
    elif _distance((lat, lon), MILD_ZONE_CENTER) < 0.01 * multiplier:
        return "mild"
        
    if sim_mode == "Simulate Night Time":
        return "mild" # Base danger gets elevated throughout the city at night
    return "safe"


def _trigger_db_sos(user_lat, user_lon, transport_mode, message):
    try:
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
                alert_message=message,
                latitude=user_lat,
                longitude=user_lon,
                status="ACTIVE"
            )
            db.add(new_alert)
            db.flush()
            st.session_state["sos_alert_id"] = new_alert.alert_id
    except Exception as e:
        pass


def show():
    st.title("🚕 Taxi Live Safety Monitor")
    st.write(
        "SafeSphere tracks your taxi trip in real time, detects route deviations, "
        "monitors wearable heart rate, and raises alerts when entering unsafe zones."
    )
    st.divider()

    # Simulation choices
    sim_mode = st.radio(
        "Simulation Scenario", 
        ["Normal Trip", "Simulate Heart Rate Spike", "Simulate Route Deviation", "Simulate Night Time"], 
        horizontal=True
    )

    start_trip = st.button("🚕  Start Auto-Simulation", use_container_width=True, type="primary")

    if start_trip:
        st.session_state["taxi_started"]     = True
        st.session_state["taxi_pos"]         = 0
        st.session_state["sos_active"]       = False
        st.session_state["critical_alert"]   = None
        st.session_state["alert_handled"]    = False
        st.session_state["taxi_sim_mode"]    = sim_mode
        st.session_state["is_auto_running"]  = True
        if "alert_timestamp" in st.session_state:
            del st.session_state["alert_timestamp"]

    # ── Step-by-step simulation ────────────────────────────────────────────────
    if st.session_state.get("taxi_started"):

        pos   = st.session_state.get("taxi_pos", 0.0)
        total = len(TAXI_ROUTE)
        current_sim_mode = st.session_state.get("taxi_sim_mode", "Normal Trip")

        idx = int(math.floor(pos))
        frac = pos - idx

        # Trigger simulation conditions
        if current_sim_mode == "Simulate Heart Rate Spike" and idx == 3 and not st.session_state.get("alert_handled"):
            st.session_state["critical_alert"] = "Heart Rate Elevated (> 120 BPM)"
        elif current_sim_mode == "Simulate Route Deviation" and idx == 5 and not st.session_state.get("alert_handled"):
            st.session_state["critical_alert"] = "Route Deviation Detected (> 500m off expected path)"

        if idx < total:
            if idx >= total - 1:
                idx = total - 1
                lat, lon = TAXI_ROUTE[idx]
            else:
                lat1, lon1 = TAXI_ROUTE[idx]
                lat2, lon2 = TAXI_ROUTE[idx+1]
                lat = lat1 + (lat2 - lat1) * frac
                lon = lon1 + (lon2 - lon1) * frac
                
            zone     = _get_zone_status(lat, lon, current_sim_mode)

            sim_hr = None
            sim_lt = 85
            if st.session_state.get("critical_alert") and "Heart Rate" in st.session_state["critical_alert"]:
                sim_hr = random.randint(125, 142)
            if current_sim_mode == "Simulate Night Time":
                sim_lt = random.randint(10, 30)

            # ── EMERGENCY / SOS TRIGGER (TOP) ──────────────────────────────────
            sos_panel(user_lat=lat, user_lon=lon, transport_mode="Taxi")
            st.divider()

            # ── MASSIVE TIMER FOR CRITICAL ALERTS (TOP) ────────────────────────
            if st.session_state.get("critical_alert") and not st.session_state.get("sos_active"):
                if "alert_timestamp" not in st.session_state:
                    st.session_state["alert_timestamp"] = time.time()
                
                timeLeft = 20 - int(time.time() - st.session_state["alert_timestamp"])
                
                if timeLeft <= 0:
                    alert_msg = st.session_state["critical_alert"]
                    st.session_state["critical_alert"] = None
                    st.session_state["alert_handled"] = True
                    st.session_state["sos_active"] = True
                    if "alert_timestamp" in st.session_state: del st.session_state["alert_timestamp"]
                    _trigger_db_sos(lat, lon, "Taxi", f"Emergency SOS Activated: {alert_msg}")
                    st.rerun()

                alert_text = st.session_state["critical_alert"]
                alert_text = st.session_state["critical_alert"]

                st.markdown(f"""
                <style>
                .big-timer-box {{
                    background: rgba(15, 23, 42, 0.9);
                    border: 2px solid #ef4444;
                    padding: 2rem;
                    border-radius: 8px;
                    text-align: center;
                    margin-bottom: 2rem;
                    box-shadow: inset 0 0 15px rgba(239, 68, 68, 0.2);
                }}
                .tick {{ font-family: 'JetBrains Mono', monospace; text-align: center; color: #ef4444; font-size: 7rem; font-weight: 700; animation: pulse 1s infinite; text-shadow: 0 0 20px rgba(239,68,68,0.5); }}
                @keyframes pulse {{ 0% {{ transform: scale(1); }} 50% {{ transform: scale(1.05); }} 100% {{ transform: scale(1); }} }}
                </style>
                <div class="big-timer-box" id="critical-timer-box">
                    <h2 style="color: #ef4444; margin: 0; font-family: 'Rajdhani', sans-serif; font-size: 2.8rem; text-shadow: 0 0 10px rgba(239,68,68,0.5);">
                        ⚠️ AUTOMATIC SAFETY CHECK
                    </h2>
                    <p style="font-size: 1.5rem; color: #e2e8f0; font-weight: 700; margin-top: 15px; font-family: 'Rajdhani', sans-serif;">
                        {alert_text}
                    </p>
                    <p style="color: #64748b; font-size: 1.2rem; margin-bottom: 5px; font-weight: 600;">
                        Please confirm your safety within <span id="js-sec-span">{timeLeft}</span> seconds.
                    </p>
                    <div class="tick" id="js-tick-span">{timeLeft}</div>
                </div>
                """, unsafe_allow_html=True)
                
                c1, c2 = st.columns(2)
                
                if c1.button("✅ I AM SAFE", use_container_width=True):
                    st.session_state["critical_alert"] = None
                    st.session_state["alert_handled"] = True
                    st.session_state["is_auto_running"] = True
                    if "alert_timestamp" in st.session_state: del st.session_state["alert_timestamp"]
                    st.success("Safety confirmed. Resuming auto-simulation.")
                    st.rerun()

                if c2.button("🚨 I NEED HELP (SOS)", type="primary", use_container_width=True, key="sos_btn"):
                    alert_msg = st.session_state["critical_alert"]
                    st.session_state["critical_alert"] = None
                    st.session_state["alert_handled"] = True
                    st.session_state["sos_active"] = True
                    if "alert_timestamp" in st.session_state: del st.session_state["alert_timestamp"]
                    _trigger_db_sos(lat, lon, "Taxi", f"Emergency SOS Activated: {alert_msg}")
                    st.rerun()
                
                # Smooth Javascript injection to handle counting down perfectly without lagging out python loop
                import streamlit.components.v1 as components
                components.html(f"""
                    <script>
                        let tBox = window.parent.document.getElementById('critical-timer-box');
                        if (tBox) {{
                            tBox.scrollIntoView({{behavior: "smooth", block: "center"}});
                            window.parent.document.body.style.overflow = "hidden"; // Lock scroll
                        }}

                        let timeLeft = {timeLeft};
                        let timerId = setInterval(() => {{
                            timeLeft--;
                            let secNode = window.parent.document.getElementById('js-sec-span');
                            let tickNode = window.parent.document.getElementById('js-tick-span');
                            if (secNode) secNode.innerText = timeLeft;
                            if (tickNode) tickNode.innerText = timeLeft;
                            
                            if (timeLeft <= 0) {{
                                clearInterval(timerId);
                                let btns = window.parent.document.querySelectorAll('button');
                                btns.forEach(b => {{
                                    if(b.innerText.includes('I NEED HELP')) {{
                                        b.click();
                                    }}
                                }});
                            }}
                        }}, 1000);
                    </script>
                """, height=0)

            # ── Zone entry logic (catchy popup) ─────────────────────────────────
            # Ensure we only toast ONCE per zone entry
            prev_zone = st.session_state.get("taxi_prev_zone", "safe")
            
            # Catchy dynamic banner
            zone_html = ""
            if zone == "high":
                zone_html = '<div style="background: #ef4444; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(239, 68, 68, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🔴 DANGER: ENTERING HIGH RISK ZONE</div>'
            elif zone == "critical":
                zone_html = '<div style="background: #991b1b; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(153, 27, 27, 0.5); margin-bottom: 1rem; animation: pulse 1s infinite; font-family: \'Rajdhani\', sans-serif;">🚨 CRITICAL: EXTREME DANGER ZONE DETECTED</div>'
            elif zone == "moderate":
                zone_html = '<div style="background: #f59e0b; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(245, 158, 11, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🟡 CAUTION: ENTERING MODERATE RISK ZONE</div>'
            elif zone == "mild":
                zone_html = '<div style="background: #3b82f6; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(59, 130, 246, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🔵 NOTICE: ENTERING CLUSTERED ZONE</div>'
            else:
                zone_html = '<div style="background: #10b981; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(16, 185, 129, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🟢 SAFE: NOW IN A SAFE AREA</div>'
                
            st.markdown(zone_html, unsafe_allow_html=True)

            if zone != prev_zone:
                st.session_state["taxi_prev_zone"] = zone

            # ── Map ────────────────────────────────────────────────────────────
            st.subheader("🗺 Live Taxi Location")
            
            radius_mul = 1.35 if current_sim_mode == "Simulate Night Time" else 1.0
            
            df_current = pd.DataFrame([{"lat": lat, "lon": lon}])
            df_traveled = pd.DataFrame([{"path": [[p[1], p[0]] for p in TAXI_ROUTE[:idx+1]]}])
            df_remaining = pd.DataFrame([{"path": [[p[1], p[0]] for p in TAXI_ROUTE[idx:]]}])
            df_risk = pd.DataFrame([
                {"lat": HIGH_RISK_ZONE_CENTER[0], "lon": HIGH_RISK_ZONE_CENTER[1], "color": [239, 68, 68, 60], "rad": 1500 * radius_mul}, # Red zone
                {"lat": CRITICAL_ZONE_CENTER[0], "lon": CRITICAL_ZONE_CENTER[1], "color": [153, 27, 27, 70], "rad": 1200 * radius_mul}, # Dark Red zone
                {"lat": MODERATE_ZONE_CENTER[0], "lon": MODERATE_ZONE_CENTER[1], "color": [245, 158, 11, 40], "rad": 1500 * radius_mul}, # Orange zone
                {"lat": MILD_ZONE_CENTER[0], "lon": MILD_ZONE_CENTER[1], "color": [59, 130, 246, 40], "rad": 1000 * radius_mul} # Blue zone
            ])

            layers = [
                pdk.Layer(
                    "ScatterplotLayer",
                    df_risk,
                    get_position=["lon", "lat"],
                    get_fill_color="color",
                    get_radius="rad",
                ),
                pdk.Layer(
                    "PathLayer",
                    df_remaining,
                    get_path="path",
                    get_color=[156, 163, 175, 120], # Gray
                    width_scale=20,
                    width_min_pixels=3,
                ),
                pdk.Layer(
                    "PathLayer",
                    df_traveled,
                    get_path="path",
                    get_color=[37, 99, 235, 200], # Blue path
                    width_scale=20,
                    width_min_pixels=5,
                ),
                pdk.Layer(
                    "ScatterplotLayer",
                    df_current,
                    get_position=["lon", "lat"],
                    get_fill_color=[255, 255, 255, 255],
                    get_line_color=[37, 99, 235, 255],
                    line_width_min_pixels=3,
                    get_radius=160,
                )
            ]
            
            st.pydeck_chart(pdk.Deck(
                map_style=None,
                initial_view_state=pdk.ViewState(
                    latitude=lat,
                    longitude=lon,
                    zoom=13.5,
                    pitch=50,
                    transition_duration=100,
                    transition_easing='linear',
                ),
                layers=layers
            ))
            
            st.caption(f"Stop {pos + 1} / {total} — Coordinates: `{lat:.4f}, {lon:.4f}`")
            st.divider()

            # ── Sensor panel ───────────────────────────────────────────────────
            if sim_hr:
                sensors = sensor_panel(simulate=False, heart_rate=sim_hr, lighting=sim_lt, crowd_density=30)
            else:
                sim_hr_rand = random.randint(68, 92)
                sensors = sensor_panel(simulate=False, heart_rate=sim_hr_rand, lighting=sim_lt, crowd_density=35)
            st.divider()

            # Removed static inline zone alerts as they are now toast popups above the map

            # ── Auto-advance controls ──────────────────────────────────────────
            col_a, col_b = st.columns(2)
            
            auto_lbl = "⏸ Pause Auto-Simulate" if st.session_state.get("is_auto_running") else "▶ Resume Auto-Simulate"
            if col_a.button(auto_lbl, use_container_width=True):
                st.session_state["is_auto_running"] = not st.session_state.get("is_auto_running", False)
                st.rerun()

            if col_b.button("🏁 End Trip", use_container_width=True):
                st.session_state["taxi_started"]     = False
                st.session_state["is_auto_running"]  = False
                st.session_state["taxi_pos"]         = 0
                st.success("Trip ended. Stay safe!")
                st.rerun()

            # auto-advance loop
            if st.session_state.get("is_auto_running") and not st.session_state.get("sos_active"):
                time.sleep(0.1)
                st.session_state["taxi_pos"] = pos + 0.1
                st.rerun()

            # ── SOS moved to top ───────────────────────────────────────────────

        else:
            st.success("🏁  **Trip Completed** — You have reached your destination!")
            st.balloons()
            if st.button("Start New Trip"):
                st.session_state["taxi_started"] = False
                st.session_state["taxi_pos"]     = 0
                st.rerun()