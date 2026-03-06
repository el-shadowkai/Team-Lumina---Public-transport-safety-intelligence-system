import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import pydeck as pdk
import random
import time
import math

from components.map_view import calculate_risk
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

def show():
    st.title("🚌 Bus Route Safety Intelligence")
    st.write("Simulate a live bus trip and monitor environmental sensors, risks, and biometric data in realtime.")
    st.divider()

    # Load data once
    base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    routes = pd.read_csv(os.path.join(base, "data", "bus_routes.csv"))
    env    = pd.read_csv(os.path.join(base, "data", "bus_stop_environment.csv"))

    col1, col2 = st.columns([2, 1])
    bus_no = col1.selectbox("Select Bus Number", ["45B", "21G", "S1", "3C", "12A"])

    sim_mode = st.radio(
        "Simulation Scenario", 
        ["Normal Trip", "Simulate Heart Rate Spike", "Simulate Night Time"], 
        horizontal=True
    )

    start_trip = st.button("🚌  Start Auto-Simulation", use_container_width=True, type="primary")

    if start_trip:
        st.session_state["bus_started"]      = True
        st.session_state["bus_pos"]          = 0
        st.session_state["sos_active"]       = False
        st.session_state["critical_alert"]   = None
        st.session_state["alert_handled"]    = False
        st.session_state["bus_sim_mode"]     = sim_mode
        st.session_state["bus_is_auto"]      = True
        st.session_state["bus_no_running"]   = bus_no
        if "alert_timestamp" in st.session_state:
            del st.session_state["alert_timestamp"]

    if st.session_state.get("bus_started"):
        selected_bus = st.session_state.get("bus_no_running", bus_no)
        pos = st.session_state.get("bus_pos", 0.0)
        current_sim_mode = st.session_state.get("bus_sim_mode", "Normal Trip")

        route = routes[routes["bus_no"] == selected_bus].copy()
        route = route.merge(env, on="stop_name")
        route["risk_score"] = route.apply(calculate_risk, axis=1)

        # Danger meter dynamics: dynamically scale risk depending on Night time
        if current_sim_mode == "Simulate Night Time":
            route["risk_score"] = route["risk_score"].apply(lambda x: min(100.0, x * 1.6 + 25))

        route = route.sort_values("sequence").reset_index(drop=True)
        
        total = len(route)

        idx = int(math.floor(pos))
        frac = pos - idx

        # Trigger simulation conditions
        if current_sim_mode == "Simulate Heart Rate Spike" and idx == 3 and not st.session_state.get("alert_handled"):
            st.session_state["critical_alert"] = "Heart Rate Elevated (> 120 BPM)"

        if idx < total:
            if idx >= total - 1:
                idx = total - 1
                current_stop = route.iloc[idx]
                lat = current_stop["lat"]
                lon = current_stop["lon"]
                danger = current_stop["risk_score"]
                stop_name = current_stop["stop_name"]
            else:
                p1 = route.iloc[idx]
                p2 = route.iloc[idx+1]
                lat = p1["lat"] + (p2["lat"] - p1["lat"]) * frac
                lon = p1["lon"] + (p2["lon"] - p1["lon"]) * frac
                danger = p1["risk_score"] + (p2["risk_score"] - p1["risk_score"]) * frac
                current_stop = p2 if frac > 0.5 else p1
                stop_name = current_stop["stop_name"]


            # Zone determination based on danger score
            if danger >= 60: zone = "high"
            elif danger >= 30: zone = "moderate"
            else: zone = "safe"

            sim_hr = None
            sim_lt = current_stop["lighting"]
            
            if st.session_state.get("critical_alert") and "Heart Rate" in st.session_state["critical_alert"]:
                sim_hr = random.randint(125, 142)
            if current_sim_mode == "Simulate Night Time":
                sim_lt = random.randint(10, 30)

            # ── EMERGENCY / SOS TRIGGER (TOP) ──────────────────────────────────
            sos_panel(user_lat=lat, user_lon=lon, transport_mode="Bus")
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
                    _trigger_db_sos(lat, lon, "Bus", f"Emergency SOS Activated: {alert_msg}")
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
                    st.session_state["bus_is_auto"] = True
                    if "alert_timestamp" in st.session_state: del st.session_state["alert_timestamp"]
                    st.success("Safety confirmed. Resuming auto-simulation.")
                    st.rerun()

                if c2.button("🚨 I NEED HELP (SOS)", type="primary", use_container_width=True, key="sos_btn"):
                    alert_msg = st.session_state["critical_alert"]
                    st.session_state["critical_alert"] = None
                    st.session_state["alert_handled"] = True
                    st.session_state["sos_active"] = True
                    if "alert_timestamp" in st.session_state: del st.session_state["alert_timestamp"]
                    _trigger_db_sos(lat, lon, "Bus", f"Emergency SOS Activated: {alert_msg}")
                    st.rerun()
                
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
            prev_zone = st.session_state.get("bus_prev_zone", "safe")
            
            # Bright, catchy HTML banners for zones
            zone_html = ""
            if zone == "high":
                zone_html = f'<div style="background: #ef4444; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(239, 68, 68, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🔴 DANGER: ENTERING HIGH RISK ZONE AT {stop_name.upper()}</div>'
            elif zone == "critical":
                zone_html = f'<div style="background: #991b1b; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(153, 27, 27, 0.5); margin-bottom: 1rem; animation: pulse 1s infinite; font-family: \'Rajdhani\', sans-serif;">🚨 CRITICAL: SEVERE DANGER DETECTED AT {stop_name.upper()}</div>'
            elif zone == "moderate":
                zone_html = f'<div style="background: #f59e0b; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(245, 158, 11, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🟡 CAUTION: MODERATE RISK ZONE AT {stop_name.upper()}</div>'
            elif zone == "mild":
                zone_html = f'<div style="background: #3b82f6; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(59, 130, 246, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🔵 NOTICE: DENSE CROWD ZONE AT {stop_name.upper()}</div>'
            else:
                zone_html = f'<div style="background: #10b981; color: white; padding: 1rem; border-radius: 8px; font-weight: bold; text-align: center; font-size: 1.2rem; box-shadow: 0 4px 15px rgba(16, 185, 129, 0.5); margin-bottom: 1rem; font-family: \'Rajdhani\', sans-serif;">🟢 SAFE: IN SECURE AREA AT {stop_name.upper()}</div>'
                
            st.markdown(zone_html, unsafe_allow_html=True)

            if zone != prev_zone:
                st.session_state["bus_prev_zone"] = zone

            # ── Map ────────────────────────────────────────────────────────────
            st.subheader(f"🗺  Live Bus Route — {selected_bus}")
            
            # Assembly of path
            full_path = [[r["lon"], r["lat"]] for _, r in route.iterrows()]
            traveled_path = [[r["lon"], r["lat"]] for _, r in route.iloc[:idx+1].iterrows()]
            remaining_path = [[r["lon"], r["lat"]] for _, r in route.iloc[idx:].iterrows()]

            df_current = pd.DataFrame([{"lat": lat, "lon": lon}])
            df_traveled = pd.DataFrame([{"path": traveled_path}])
            df_remaining = pd.DataFrame([{"path": remaining_path}])
            
            # Red/Orange risk areas
            risk_areas = []
            for _, r in route.iterrows():
                # Adjusted thresholds drastically to drop MORE risk bubbles on map
                if r["risk_score"] >= 75:     _z = "critical"; _r = 1300; _c = [153, 27, 27, 70]
                elif r["risk_score"] >= 50:   _z = "high";     _r = 1500; _c = [239, 68, 68, 60]
                elif r["risk_score"] >= 35:   _z = "moderate"; _r = 1500; _c = [245, 158, 11, 40]
                elif r["risk_score"] >= 20:   _z = "mild";     _r = 1000; _c = [59, 130, 246, 40]
                else: continue
                risk_areas.append({"lat": r["lat"], "lon": r["lon"], "color": _c, "rad": _r})
                
                # Manually sync the current stop `zone` logic based on same thresholds
                if stop_name == r["stop_name"]: 
                    zone = _z
            df_risk = pd.DataFrame(risk_areas)
            df_risk = pd.DataFrame(risk_areas)

            layers = [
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
                    get_color=[37, 99, 235, 200], # Blue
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
                    get_radius=180,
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
            
            st.caption(f"📍 Upcoming Stop {pos + 1} / {total}: **{stop_name}** | Coordinates: `{lat:.4f}, {lon:.4f}`")
            st.divider()

            # ── Sensor panel ───────────────────────────────────────────────────
            if sim_hr:
                sensors = sensor_panel(simulate=False, heart_rate=sim_hr, lighting=sim_lt, crowd_density=current_stop["crowd_density"])
            else:
                sim_hr_rand = random.randint(68, 92)
                sensors = sensor_panel(simulate=False, heart_rate=sim_hr_rand, lighting=sim_lt, crowd_density=current_stop["crowd_density"])
            st.divider()

            # ── Auto-advance controls ──────────────────────────────────────────
            col_a, col_b = st.columns(2)
            
            auto_lbl = "⏸ Pause Auto-Simulate" if st.session_state.get("bus_is_auto") else "▶ Resume Auto-Simulate"
            if col_a.button(auto_lbl, use_container_width=True):
                st.session_state["bus_is_auto"] = not st.session_state.get("bus_is_auto", False)
                st.rerun()

            if col_b.button("🏁 End Trip", use_container_width=True):
                st.session_state["bus_started"]     = False
                st.session_state["bus_is_auto"]     = False
                st.session_state["bus_pos"]         = 0
                st.success("Trip ended. Stay safe!")
                st.rerun()

            # auto-advance loop
            if st.session_state.get("bus_is_auto") and not st.session_state.get("sos_active"):
                time.sleep(0.1)
                st.session_state["bus_pos"] = pos + 0.1
                st.rerun()

            # ── SOS moved to top ───────────────────────────────────────────────

        else:
            st.success("🏁  **Trip Completed** — You have reached the terminal!")
            st.balloons()
            if st.button("Start New Trip"):
                st.session_state["bus_started"] = False
                st.session_state["bus_pos"]     = 0
                st.rerun()