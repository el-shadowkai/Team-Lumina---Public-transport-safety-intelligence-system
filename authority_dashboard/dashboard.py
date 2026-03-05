import streamlit as st
import datetime, sys, os
import pandas as pd
from streamlit_folium import st_folium

_DASH_DIR = os.path.dirname(os.path.abspath(__file__))
if _DASH_DIR not in sys.path:
    sys.path.insert(0, _DASH_DIR)

from db_utils import (
    get_summary_stats, get_active_alerts, get_all_alerts,
    get_active_trips, get_all_users, get_police_stations_as_dicts,
    get_risk_zones_as_dicts, get_user_by_id, get_latest_wearable,
    get_trip_mode_counts, get_alerts_by_hour, get_recent_danger_scores,
    resolve_alert, DB_AVAILABLE,
)
from incidents    import show as show_incidents
from map_monitor  import show as show_map
from alert_system import show as show_alerts

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SafeSphere — Authority Dashboard",
    page_icon="🚔", layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&family=JetBrains+Mono:wght@300;400;500&display=swap');
html,body,[class*="css"]{font-family:'JetBrains Mono',monospace;background:#020812;color:#c9d1e0;}
.stApp{background:#020812;}
#MainMenu,footer,header{visibility:hidden;}
.block-container{padding-top:1.5rem;max-width:1400px;}
.stApp::before{content:'';position:fixed;top:0;left:0;right:0;bottom:0;
  background:repeating-linear-gradient(0deg,transparent,transparent 2px,rgba(0,255,180,0.012) 2px,rgba(0,255,180,0.012) 4px);
  pointer-events:none;z-index:0;}
.auth-header{display:flex;align-items:center;justify-content:space-between;
  border-bottom:1px solid rgba(0,255,180,0.18);padding-bottom:1rem;margin-bottom:1.6rem;}
.auth-title{font-family:'Rajdhani',sans-serif;font-size:2.2rem;font-weight:700;
  color:#00ffb4;letter-spacing:0.12em;text-shadow:0 0 24px rgba(0,255,180,0.55);}
.auth-sub{font-size:0.68rem;color:#3a7a6a;letter-spacing:0.2em;margin-top:2px;}
.live-badge{display:inline-flex;align-items:center;gap:6px;background:rgba(0,255,180,0.08);
  border:1px solid rgba(0,255,180,0.3);color:#00ffb4;font-size:0.7rem;padding:4px 12px;
  border-radius:4px;letter-spacing:0.12em;}
.live-dot{width:7px;height:7px;border-radius:50%;background:#00ffb4;animation:blink 1.1s ease-in-out infinite;}
@keyframes blink{0%,100%{opacity:1}50%{opacity:0.2}}
.stat-row{display:flex;gap:1rem;margin-bottom:1.4rem;flex-wrap:wrap;}
.stat-card{flex:1 1 130px;background:rgba(0,255,180,0.04);border:1px solid rgba(0,255,180,0.14);
  border-radius:8px;padding:1rem 1.2rem;position:relative;overflow:hidden;}
.stat-card::after{content:'';position:absolute;top:0;left:0;width:3px;height:100%;
  background:linear-gradient(180deg,#00ffb4,transparent);}
.stat-card.red::after{background:linear-gradient(180deg,#ff4444,transparent);}
.stat-card.amber::after{background:linear-gradient(180deg,#ffaa00,transparent);}
.stat-card.blue::after{background:linear-gradient(180deg,#38bdf8,transparent);}
.stat-val{font-family:'Rajdhani',sans-serif;font-size:2.2rem;font-weight:700;line-height:1;color:#00ffb4;}
.stat-card.red .stat-val{color:#ff4444;}
.stat-card.amber .stat-val{color:#ffaa00;}
.stat-card.blue .stat-val{color:#38bdf8;}
.stat-lbl{font-size:0.62rem;color:#4a7a6a;letter-spacing:0.14em;text-transform:uppercase;margin-top:4px;}
.section-hdr{font-family:'Rajdhani',sans-serif;font-size:0.72rem;font-weight:600;color:#00ffb4;
  letter-spacing:0.22em;text-transform:uppercase;border-bottom:1px solid rgba(0,255,180,0.15);
  padding-bottom:0.4rem;margin-bottom:1rem;}
.alert-row{display:flex;align-items:center;gap:0.8rem;background:rgba(255,255,255,0.025);
  border:1px solid rgba(255,255,255,0.07);border-radius:6px;padding:0.75rem 1rem;
  margin-bottom:0.5rem;font-size:0.82rem;}
.alert-row.sos{border-left:3px solid #ff4444;}
.alert-row.dev{border-left:3px solid #ffaa00;}
.alert-row.dist{border-left:3px solid #a78bfa;}
.alert-row.info{border-left:3px solid #38bdf8;}
.stTabs [data-baseweb="tab-list"]{gap:4px;background:transparent;border-bottom:1px solid rgba(0,255,180,0.15);}
.stTabs [data-baseweb="tab"]{font-family:'JetBrains Mono',monospace;font-size:0.75rem;
  background:transparent;color:#3a7a6a;border-radius:4px 4px 0 0;padding:6px 14px;}
.stTabs [aria-selected="true"]{background:rgba(0,255,180,0.08) !important;
  color:#00ffb4 !important;border-bottom:2px solid #00ffb4 !important;}
hr{border-color:rgba(0,255,180,0.1) !important;}
</style>
""", unsafe_allow_html=True)

# ── Alert type helpers ────────────────────────────────────────────────────────
TYPE_CFG = {
    "SOS":             ("🚨", "#ff4444", "sos"),
    "ROUTE_DEVIATION": ("⚠️", "#ffaa00", "dev"),
    "DISTRESS":        ("❤️", "#a78bfa", "dist"),
    "ZONE":            ("🔴", "#38bdf8", "info"),
}
def _icon(t):  return TYPE_CFG.get(t, ("❓", "#888", "info"))[0]
def _color(t): return TYPE_CFG.get(t, ("❓", "#888", "info"))[1]
def _cls(t):   return TYPE_CFG.get(t, ("❓", "#888", "info"))[2]

# ── Load live DB data ─────────────────────────────────────────────────────────
stats         = get_summary_stats()
active_alerts = get_active_alerts()
active_trips  = get_active_trips()
all_alerts_db = get_all_alerts(500)
police_stns   = get_police_stations_as_dicts()
risk_zones    = get_risk_zones_as_dicts()

sos_count  = sum(1 for a in active_alerts if a.alert_type == "SOS")
dev_count  = sum(1 for a in active_alerts if a.alert_type == "ROUTE_DEVIATION")
dist_count = sum(1 for a in active_alerts if a.alert_type == "DISTRESS")
zone_count = sum(1 for a in active_alerts if a.alert_type == "ZONE")

# ── DB status banner ──────────────────────────────────────────────────────────
if DB_AVAILABLE:
    st.markdown("""
    <div style="display:inline-flex;align-items:center;gap:6px;background:rgba(0,255,180,0.08);
        border:1px solid rgba(0,255,180,0.3);color:#00ffb4;font-size:0.68rem;
        padding:3px 12px;border-radius:4px;margin-bottom:12px;">
      🗄️ DATABASE CONNECTED — Showing live passenger data
    </div>""", unsafe_allow_html=True)
else:
    st.markdown("""
    <div style="display:inline-flex;align-items:center;gap:6px;background:rgba(255,170,0,0.08);
        border:1px solid rgba(255,170,0,0.3);color:#ffaa00;font-size:0.68rem;
        padding:3px 12px;border-radius:4px;margin-bottom:12px;">
      ⚠️ DATABASE OFFLINE — Run backend to activate live data
    </div>""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="auth-header">
  <div>
    <div class="auth-title">⬡ SafeSphere — Authority Command</div>
    <div class="auth-sub">
      COIMBATORE TRANSPORT SAFETY INTELLIGENCE ·
      {datetime.datetime.now().strftime("%d %b %Y  %H:%M")}
    </div>
  </div>
  <div class="live-badge"><div class="live-dot"></div>LIVE MONITORING</div>
</div>
""", unsafe_allow_html=True)

# ── Stat strip ────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="stat-row">
  <div class="stat-card red">
    <div class="stat-val">{sos_count}</div><div class="stat-lbl">Active SOS</div>
  </div>
  <div class="stat-card amber">
    <div class="stat-val">{dev_count}</div><div class="stat-lbl">Route Deviations</div>
  </div>
  <div class="stat-card">
    <div class="stat-val">{dist_count}</div><div class="stat-lbl">Distress Signals</div>
  </div>
  <div class="stat-card blue">
    <div class="stat-val">{zone_count}</div><div class="stat-lbl">Zone Alerts</div>
  </div>
  <div class="stat-card">
    <div class="stat-val">{stats['active_trips']}</div><div class="stat-lbl">Active Trips</div>
  </div>
  <div class="stat-card blue">
    <div class="stat-val">{stats['total_users']}</div><div class="stat-lbl">Registered Users</div>
  </div>
  <div class="stat-card">
    <div class="stat-val">{stats['stations_online']}</div><div class="stat-lbl">Stations Online</div>
  </div>
  <div class="stat-card amber">
    <div class="stat-val">{stats['resolved_today']}</div><div class="stat-lbl">Resolved Today</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🚨  LIVE ALERTS",
    "🗺  INCIDENT MAP",
    "📋  INCIDENT LOG",
    "🔔  ALERT SYSTEM",
    "📊  ANALYTICS",
])

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 — LIVE ALERTS
# ─────────────────────────────────────────────────────────────────────────────
with tab1:
    col_left, col_right = st.columns([3, 2], gap="large")

    with col_left:
        st.markdown('<div class="section-hdr">Live Passenger Alert Feed</div>',
                    unsafe_allow_html=True)
        f1, f2 = st.columns(2)
        ft   = f1.selectbox("Filter type",
                            ["All", "SOS", "ROUTE_DEVIATION", "DISTRESS", "ZONE"])
        disp = [a for a in active_alerts if ft == "All" or a.alert_type == ft]

        if not disp:
            st.info("✅ No active alerts." if DB_AVAILABLE
                    else "⚠️ Start the backend to see live alerts.")
        else:
            for a in disp:
                u     = get_user_by_id(a.user_id)
                uname = u.name if u else f"User #{a.user_id}"
                st.markdown(f"""
                <div class="alert-row {_cls(a.alert_type)}">
                  <span style="font-size:1.1rem">{_icon(a.alert_type)}</span>
                  <span style="font-weight:600;color:#e2e8f0;min-width:110px;">{uname}</span>
                  <span style="background:{_color(a.alert_type)}22;
                               border:1px solid {_color(a.alert_type)}55;
                               color:{_color(a.alert_type)};font-size:0.65rem;
                               padding:2px 8px;border-radius:4px;">{a.alert_type}</span>
                  <span style="color:#64748b;flex:1;">
                    📍 {a.latitude:.4f}, {a.longitude:.4f}
                  </span>
                  <span style="color:#334155;font-size:0.68rem;">
                    {a.created_at.strftime('%H:%M')}
                  </span>
                </div>""", unsafe_allow_html=True)

        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()

    with col_right:
        st.markdown('<div class="section-hdr">Passenger Detail</div>',
                    unsafe_allow_html=True)

        if active_alerts:
            opts = {}
            for a in active_alerts:
                u     = get_user_by_id(a.user_id)
                label = (f"{u.name if u else 'User #'+str(a.user_id)}"
                         f"  —  {a.alert_type}"
                         f"  ({a.created_at.strftime('%H:%M')})")
                opts[label] = a

            sel_a = opts[st.selectbox("Select Passenger", list(opts.keys()))]
            sel_u = get_user_by_id(sel_a.user_id)
            w     = get_latest_wearable(sel_a.user_id) if sel_u else None
            hr    = w.heart_rate if w else "N/A"
            hrc   = "#ff4444" if isinstance(hr, int) and hr > 105 else "#00ffb4"
            acc   = _color(sel_a.alert_type)

            st.markdown(f"""
            <div style="background:rgba(0,0,0,0.3);border:1px solid {acc}44;
                        border-left:3px solid {acc};border-radius:8px;
                        padding:1.2rem 1.4rem;font-size:0.82rem;">
              <div style="color:{acc};font-family:'Rajdhani',sans-serif;
                          font-size:1.1rem;font-weight:700;margin-bottom:0.8rem;">
                {_icon(sel_a.alert_type)}  {sel_a.alert_type}  —  ALT-{sel_a.alert_id}
              </div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.6rem;">
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">NAME</div>
                  <div style="color:#e2e8f0;font-weight:500;">
                    {sel_u.name if sel_u else 'Unknown'}
                  </div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">PHONE</div>
                  <div style="color:#e2e8f0;">{sel_u.phone if sel_u else 'N/A'}</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">ALERT TYPE</div>
                  <div style="color:{acc};">{sel_a.alert_type}</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">TIME</div>
                  <div style="color:#e2e8f0;">{sel_a.created_at.strftime('%H:%M:%S')}</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">HEART RATE</div>
                  <div style="color:{hrc};font-weight:600;">{hr} BPM</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">STATUS</div>
                  <div style="color:#ff4444;">{sel_a.status}</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">LAT</div>
                  <div style="color:#e2e8f0;font-family:monospace;">{sel_a.latitude}</div>
                </div>
                <div>
                  <div style="color:#3a6a5a;font-size:0.68rem;">LON</div>
                  <div style="color:#e2e8f0;font-family:monospace;">{sel_a.longitude}</div>
                </div>
              </div>
            </div>""", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            r1, r2 = st.columns(2)
            if r1.button("🚓 Dispatch Police", use_container_width=True, key="t1_disp"):
                st.success(f"Dispatched to {sel_a.latitude}, {sel_a.longitude}")
            if r2.button("✅ Mark Resolved", use_container_width=True, key="t1_res"):
                if resolve_alert(sel_a.alert_id):
                    st.success("Resolved in database.")
                    st.rerun()
        else:
            st.info("No active alerts from passengers." if DB_AVAILABLE
                    else "Connect backend to see live data.")

# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 — INCIDENT MAP
# ─────────────────────────────────────────────────────────────────────────────
with tab2:
    show_map()

# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 — INCIDENT LOG
# ─────────────────────────────────────────────────────────────────────────────
with tab3:
    show_incidents()

# ─────────────────────────────────────────────────────────────────────────────
# TAB 4 — ALERT SYSTEM
# ─────────────────────────────────────────────────────────────────────────────
with tab4:
    show_alerts()

# ─────────────────────────────────────────────────────────────────────────────
# TAB 5 — ANALYTICS
# ─────────────────────────────────────────────────────────────────────────────
with tab5:
    st.markdown('<div class="section-hdr">Analytics — Live Database</div>',
                unsafe_allow_html=True)

    # Summary metrics
    st.subheader("📊 Summary Statistics")
    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("👥 Users",           stats["total_users"])
    m2.metric("🚗 Active Trips",    stats["active_trips"])
    m3.metric("🚨 Active Alerts",   stats["active_alerts"])
    m4.metric("✅ Resolved Today",  stats["resolved_today"])
    m5.metric("🆘 SOS Count",       stats["sos_count"])
    m6.metric("🚓 Stations",        stats["stations_online"])

    st.divider()

    # Charts
    if not all_alerts_db:
        st.info("No alert data yet. Charts appear once passengers use the app.")
    else:
        c1, c2 = st.columns(2)

        with c1:
            st.subheader("🚨 Alerts by Type")
            tc = {}
            for a in all_alerts_db:
                tc[a.alert_type] = tc.get(a.alert_type, 0) + 1
            st.bar_chart(pd.DataFrame.from_dict(tc, orient="index", columns=["Count"]))

        with c2:
            st.subheader("🕐 Alerts by Hour of Day")
            hc = get_alerts_by_hour()
            if any(v > 0 for v in hc.values()):
                st.bar_chart(pd.DataFrame.from_dict(hc, orient="index", columns=["Alerts"]))
            else:
                st.info("No hourly data yet.")

        c3, c4 = st.columns(2)

        with c3:
            st.subheader("🚗 Trips by Transport Mode")
            mc = get_trip_mode_counts()
            if mc:
                st.bar_chart(pd.DataFrame.from_dict(mc, orient="index", columns=["Trips"]))
            else:
                st.info("No trip data yet.")

        with c4:
            st.subheader("📈 Danger Score Trend")
            ds = get_recent_danger_scores(100)
            if ds:
                st.line_chart(pd.DataFrame({"Danger Score": [d.total_score for d in ds]}))
            else:
                st.info("No danger score data yet.")

    st.divider()

    # Police stations
    st.subheader("🚓 Police Stations")
    if police_stns:
        st.dataframe(pd.DataFrame(police_stns), use_container_width=True)
    else:
        st.info("No police station data.")

    st.divider()

    # Risk zones with colour coding
    st.subheader("⚠️ Risk Zones")
    if risk_zones:
        df_z = pd.DataFrame(risk_zones)

        def _color_risk(val):
            if val == "HIGH":
                return "background-color: rgba(255,68,68,0.25); color: #ff4444; font-weight: bold"
            elif val == "MODERATE":
                return "background-color: rgba(255,170,0,0.2); color: #ffaa00; font-weight: bold"
            return "background-color: rgba(0,255,180,0.12); color: #00ffb4; font-weight: bold"

        st.dataframe(
            df_z.style.applymap(_color_risk, subset=["risk_level"]),
            use_container_width=True,
        )
    else:
        st.info("No risk zone data.")

    st.divider()

    # ── Passengers on active trips — FIXED ────────────────────────────────────
    st.subheader("🧑‍💼 Passengers on Active Trips (Live)")

    if not active_trips:
        st.info("No active trips right now. Table appears when passengers start trips.")
    else:
        rows = []
        for trip in active_trips:
            u        = get_user_by_id(trip.user_id)       # ← u, not user
            w        = get_latest_wearable(trip.user_id)
            hr       = w.heart_rate       if w else 0
            distress = w.distress_detected if w else False

            rows.append({
                "Name":     u.name  if u else f"User #{trip.user_id}",
                "Phone":    u.phone if u else "N/A",
                "Mode":     trip.transport_mode,
                "From":     trip.start_location or "N/A",
                "To":       trip.destination    or "N/A",
                "Started":  trip.start_time.strftime("%H:%M"),
                "HR (BPM)": hr,
                "Distress": "⚠️ YES" if distress else "✅ NO",
            })

        df_p = pd.DataFrame(rows)

        def _style_passenger_row(row):
            is_distress = row["Distress"] == "⚠️ YES"
            styles      = [""] * len(row)
            hr_idx      = df_p.columns.get_loc("HR (BPM)")
            dt_idx      = df_p.columns.get_loc("Distress")
            if is_distress:
                styles[hr_idx] = "color: #ff4444; font-weight: bold"
                styles[dt_idx] = (
                    "background-color: rgba(255,68,68,0.25); "
                    "color: #ff4444; font-weight: bold"
                )
            else:
                styles[hr_idx] = "color: #00ffb4; font-weight: bold"
                styles[dt_idx] = (
                    "background-color: rgba(0,255,180,0.12); "
                    "color: #00ffb4; font-weight: bold"
                )
            return styles

        st.dataframe(
            df_p.style.apply(_style_passenger_row, axis=1),
            use_container_width=True,
        )