import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import pydeck as pdk
import random
import time
import math

from components.sensor_panel import sensor_panel
from components.sos_button import sos_panel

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

# Imaginary Coimbatore Metro Line (Ukkadam to Airport)
METRO_ROUTE = [
    {"name": "Ukkadam", "lat": 10.9980, "lon": 76.9550, "danger": 25, "crowd": 40},
    {"name": "Town Hall", "lat": 11.0020, "lon": 76.9600, "danger": 40, "crowd": 55},
    {"name": "Railway Station", "lat": 10.9995, "lon": 76.9630, "danger": 20, "crowd": 70},
    {"name": "Gandhipuram", "lat": 11.0168, "lon": 76.9558, "danger": 15, "crowd": 80},
    {"name": "Peelamedu", "lat": 11.0250, "lon": 76.9800, "danger": 45, "crowd": 50},
    {"name": "Hope College", "lat": 11.0230, "lon": 77.0000, "danger": 75, "crowd": 35}, # High risk
    {"name": "SITRA", "lat": 11.0280, "lon": 77.0200, "danger": 30, "crowd": 45},
    {"name": "Coimbatore Airport", "lat": 11.0300, "lon": 77.0400, "danger": 10, "crowd": 20},
]

def show():
    st.title("🚇 Metro Safety Monitor")
    st.write(
        "Live simulation of SafeSphere monitoring on the new Coimbatore Metro Line. "
        "Tracks train carriages for passenger safety, crowd density, and environmental anomalies."
    )
    st.divider()

    col1, col2 = st.columns([2, 1])
    line = col1.selectbox("Select Metro Line", ["Airport Express (Line 1)", "Green Line (Line 2)", "Blue Line (Line 3)"])

    sim_mode = st.radio(
        "Simulation Scenario", 
        ["Normal Trip", "Simulate Heart Rate Spike", "Simulate Night Time"], 
        horizontal=True
    )

    start_trip = st.button("🚇  Start Auto-Simulation", use_container_width=True, type="primary")

    if start_trip:
        st.session_state["metro_started"]    = True
        st.session_state["metro_pos"]        = 0
        st.session_state["sos_active"]       = False
        st.session_state["critical_alert"]   = None
        st.session_state["alert_handled"]    = False
        st.session_state["metro_sim_mode"]   = sim_mode
        st.session_state["metro_is_auto"]    = True
        st.session_state["metro_line_name"]  = line
        if "alert_timestamp" in st.session_state:
            del st.session_state["alert_timestamp"]

    if st.session_state.get("metro_started"):
        pos = st.session_state.get("metro_pos", 0.0)
        current_sim_mode = st.session_state.get("metro_sim_mode", "Normal Trip")
        selected_line = st.session_state.get("metro_line_name", line)
        
        # Create a deep copy to inflate danger values during night time securely
        import copy
        current_route = copy.deepcopy(METRO_ROUTE)
        if current_sim_mode == "Simulate Night Time":
            for stop in current_route:
                stop["danger"] = min(100.0, stop["danger"] * 1.6 + 25)

        total = len(current_route)

        idx = int(math.floor(pos))
        frac = pos - idx

        if current_sim_mode == "Simulate Heart Rate Spike" and idx == 4 and not st.session_state.get("alert_handled"):
            st.session_state["critical_alert"] = "Heart Rate Elevated (> 120 BPM)"

        if idx < total:
            if idx >= total - 1:
                idx = total - 1
                current_stop = current_route[idx]
                lat = current_stop["lat"]
                lon = current_stop["lon"]
                stop_name = current_stop["name"]
                danger = current_stop["danger"]
                crowd = current_stop["crowd"]
            else:
                p1 = current_route[idx]
                p2 = current_route[idx+1]
                lat = p1["lat"] + (p2["lat"] - p1["lat"]) * frac
                lon = p1["lon"] + (p2["lon"] - p1["lon"]) * frac
                danger = p1["danger"] + (p2["danger"] - p1["danger"]) * frac
                crowd = p1["crowd"] + (p2["crowd"] - p1["crowd"]) * frac
                stop_name = p2["name"] if frac > 0.5 else p1["name"]

            if danger >= 60: zone = "high"
            elif danger >= 30: zone = "moderate"
            else: zone = "safe"

            sim_hr = None
            sim_lt = 90
            
            if st.session_state.get("critical_alert") and "Heart Rate" in st.session_state["critical_alert"]:
                sim_hr = random.randint(125, 142)
            if current_sim_mode == "Simulate Night Time":
                sim_lt = random.randint(10, 30)

            # ── EMERGENCY / SOS TRIGGER (TOP) ──────────────────────────────────
            sos_panel(user_lat=lat, user_lon=lon, transport_mode="Metro")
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
                    _trigger_db_sos(lat, lon, "Metro", f"Emergency SOS Activated: {alert_msg}")
                    st.rerun()

                alert_text = st.session_state["critical_alert"]
                alert_text = st.session_state["critical_alert"]

                st.markdown(f'''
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
                ''', unsafe_allow_html=True)
                
                c1, c2 = st.columns(2)
                
                if c1.button("✅ I AM SAFE", use_container_width=True):
                    st.session_state["critical_alert"] = None
                    st.session_state["alert_handled"] = True
                    st.session_state["metro_is_auto"] = True
                    if "alert_timestamp" in st.session_state: del st.session_state["alert_timestamp"]
                    st.success("Safety confirmed. Resuming auto-simulation.")
                    st.rerun()

                if c2.button("🚨 I NEED HELP (SOS)", type="primary", use_container_width=True, key="sos_btn"):
                    alert_msg = st.session_state["critical_alert"]
                    st.session_state["critical_alert"] = None
                    st.session_state["alert_handled"] = True
                    st.session_state["sos_active"] = True
                    if "alert_timestamp" in st.session_state: del st.session_state["alert_timestamp"]
                    _trigger_db_sos(lat, lon, "Metro", f"Emergency SOS Activated: {alert_msg}")
                    st.rerun()
                
                import streamlit.components.v1 as components
                components.html(f'''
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
                ''', height=0)

            # ── Zone entry logic (catchy popup) ─────────────────────────────────
            prev_zone = st.session_state.get("metro_prev_zone", "safe")
            
            # Bright, catchy HTML banners for zones
            zone_html = ""
            if zone == "high":
                zone_html = f'<div style="background: #ef4444; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(239, 68, 68, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🔴 DANGER: ENTERING HIGH RISK STATION ZONE: {stop_name.upper()}</div>'
            elif zone == "critical":
                zone_html = f'<div style="background: #991b1b; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(153, 27, 27, 0.5); margin-bottom: 1rem; animation: pulse 1s infinite; font-family: \'Rajdhani\', sans-serif;">🚨 CRITICAL: SEVERE DANGER DETECTED AT {stop_name.upper()}</div>'
            elif zone == "moderate":
                zone_html = f'<div style="background: #f59e0b; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(245, 158, 11, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🟡 CAUTION: APPROACHING MODERATE RISK STATION: {stop_name.upper()}</div>'
            elif zone == "mild":
                zone_html = f'<div style="background: #3b82f6; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(59, 130, 246, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🔵 NOTICE: DENSE CROWD ZONE AT {stop_name.upper()}</div>'
            else:
                zone_html = f'<div style="background: #10b981; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(16, 185, 129, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🟢 SAFE: ARRIVING AT SECURE STATION: {stop_name.upper()}</div>'
                
            st.markdown(zone_html, unsafe_allow_html=True)

            if zone != prev_zone:
                st.session_state["metro_prev_zone"] = zone

            st.subheader(f"🗺  Live Metro Tracking — {selected_line}")
            
            full_path = [[r["lon"], r["lat"]] for r in current_route]
            traveled_path = [[r["lon"], r["lat"]] for r in current_route[:idx+1]]
            remaining_path = [[r["lon"], r["lat"]] for r in current_route[idx:]]

            df_current = pd.DataFrame([{"lat": lat, "lon": lon}])
            df_traveled = pd.DataFrame([{"path": traveled_path}])
            df_remaining = pd.DataFrame([{"path": remaining_path}])
            
            risk_areas = []
            for r in current_route:
                if r["danger"] >= 70:     _z = "critical"; _r = 1300; _c = [153, 27, 27, 70]
                elif r["danger"] >= 45:   _z = "high";     _r = 1500; _c = [239, 68, 68, 60]
                elif r["danger"] >= 25:   _z = "moderate"; _r = 1500; _c = [245, 158, 11, 40]
                elif r["danger"] >= 15:   _z = "mild";     _r = 1000; _c = [59, 130, 246, 40]
                else: continue
                risk_areas.append({"lat": r["lat"], "lon": r["lon"], "color": _c, "rad": _r})
                
                # Sync logic for the current stop zone
                if stop_name == r["name"]:
                    zone = _z
            df_risk = pd.DataFrame(risk_areas)

            layers = [
                pdk.Layer(
                    "PathLayer",
                    df_remaining,
                    get_path="path",
                    get_color=[156, 163, 175, 120],
                    width_scale=20,
                    width_min_pixels=4,
                ),
                pdk.Layer(
                    "PathLayer",
                    df_traveled,
                    get_path="path",
                    get_color=[16, 185, 129, 200], # Green path for metro
                    width_scale=20,
                    width_min_pixels=6,
                ),
                pdk.Layer(
                    "ScatterplotLayer",
                    df_current,
                    get_position=["lon", "lat"],
                    get_fill_color=[255, 255, 255, 255],
                    get_line_color=[16, 185, 129, 255],
                    line_width_min_pixels=3,
                    get_radius=150,
                )
            ]
            
            if not df_risk.empty:
                layers.insert(0, pdk.Layer(
                    "ScatterplotLayer",
                    df_risk,
                    get_position=["lon", "lat"],
                    get_fill_color="color",
                    get_radius="rad",
                ))

            st.pydeck_chart(pdk.Deck(
                map_style=None,
                initial_view_state=pdk.ViewState(
                    latitude=lat,
                    longitude=lon,
                    zoom=13.0,
                    pitch=45,
                    transition_duration=100,
                    transition_easing='linear',
                ),
                layers=layers
            ))
            
            st.caption(f"📍 Station {pos + 1} / {total}: **{stop_name}** | Coordinates: `{lat:.4f}, {lon:.4f}`")
            st.divider()

            # ── Sensor panel ───────────────────────────────────────────────────
            if sim_hr:
                sensors = sensor_panel(simulate=False, heart_rate=sim_hr, lighting=sim_lt, crowd_density=crowd)
            else:
                sim_hr_rand = random.randint(65, 85)
                sensors = sensor_panel(simulate=False, heart_rate=sim_hr_rand, lighting=sim_lt, crowd_density=crowd)
            st.divider()

            # ── Auto-advance controls ──────────────────────────────────────────
            col_a, col_b = st.columns(2)
            
            auto_lbl = "⏸ Pause Auto-Simulate" if st.session_state.get("metro_is_auto") else "▶ Resume Auto-Simulate"
            if col_a.button(auto_lbl, use_container_width=True):
                st.session_state["metro_is_auto"] = not st.session_state.get("metro_is_auto", False)
                st.rerun()

            if col_b.button("🏁 End Journey", use_container_width=True):
                st.session_state["metro_started"]     = False
                st.session_state["metro_is_auto"]     = False
                st.session_state["metro_pos"]         = 0
                st.success("Journey ended. Stay safe!")
                st.rerun()

            # auto-advance loop (sped up to 0.1 seconds for 10FPS interpolation)
            if st.session_state.get("metro_is_auto") and not st.session_state.get("sos_active"):
                time.sleep(0.1)
                st.session_state["metro_pos"] = pos + 0.1
                st.rerun()

            # ── SOS moved to top ───────────────────────────────────────────────

        else:
            st.success("🏁  **End of Line** — You have reached the final station!")
            st.balloons()
            if st.button("Start New Journey"):
                st.session_state["metro_started"] = False
                st.session_state["metro_pos"]     = 0
                st.rerun()