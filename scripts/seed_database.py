"""
SafeSphere AI — Full Database Seed Script
==========================================
Run this once to:
  1. Create all tables
  2. Seed police stations, risk zones, bus stops, metro stations
  3. Create 8 demo users with trusted contacts
  4. Create 8 active trips
  5. Add wearable / heart rate data
  6. Add 20 demo alerts (13 active + 7 resolved)
  7. Add danger scores

Usage:
    python scripts/seed_database.py

To reseed from scratch:
    del safesphere.db   (Windows)
    python scripts/seed_database.py
"""

import sys, os, random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend.database.db     import init_db, get_db
from backend.database.models import (
    User, TrustedContact, PoliceStation,
    RiskZone, BusEnvironment, PlatformEnvironment,
    Trip, WearableData, Alert, DangerScore,
)


# ─────────────────────────────────────────────
# Police Stations  (10 stations)
# ─────────────────────────────────────────────
POLICE = [
    {"name": "Gandhipuram Police Station",   "lat": 11.0168, "lon": 76.9558, "phone": "0422-2300100"},
    {"name": "Peelamedu Police Station",     "lat": 11.0250, "lon": 76.9800, "phone": "0422-2570100"},
    {"name": "Singanallur Police Station",   "lat": 11.0150, "lon": 77.0000, "phone": "0422-2672100"},
    {"name": "Ukkadam Police Station",       "lat": 10.9980, "lon": 76.9550, "phone": "0422-2382100"},
    {"name": "Saravanampatti Police Station","lat": 11.0800, "lon": 76.9950, "phone": "0422-2690100"},
    {"name": "Podanur Police Station",       "lat": 10.9870, "lon": 76.9605, "phone": "0422-2410100"},
    {"name": "Thudiyalur Police Station",    "lat": 11.0805, "lon": 76.9410, "phone": "0422-2661100"},
    {"name": "Airport Police Station",       "lat": 11.0300, "lon": 77.0430, "phone": "0422-2572100"},
    {"name": "RS Puram Police Station",      "lat": 11.0050, "lon": 76.9530, "phone": "0422-2541100"},
    {"name": "Sundarapuram Police Station",  "lat": 11.0060, "lon": 76.9720, "phone": "0422-2361100"},
]


# ─────────────────────────────────────────────
# Risk Zones  (11 zones)
# ─────────────────────────────────────────────
ZONES = [
    {"name": "Gandhipuram",    "lat": 11.0168, "lon": 76.9558, "crime": 25, "light": 75, "accident": 20, "crowd": 80},
    {"name": "TownHall",       "lat": 11.0020, "lon": 76.9600, "crime": 30, "light": 65, "accident": 15, "crowd": 70},
    {"name": "Ukkadam",        "lat": 10.9980, "lon": 76.9550, "crime": 60, "light": 40, "accident": 40, "crowd": 85},
    {"name": "Peelamedu",      "lat": 11.0250, "lon": 76.9800, "crime": 45, "light": 55, "accident": 30, "crowd": 75},
    {"name": "Singanallur",    "lat": 11.0150, "lon": 77.0000, "crime": 70, "light": 35, "accident": 50, "crowd": 85},
    {"name": "Saravanampatti", "lat": 11.0800, "lon": 76.9950, "crime": 15, "light": 80, "accident": 10, "crowd": 40},
    {"name": "Airport",        "lat": 11.0300, "lon": 77.0430, "crime":  5, "light": 90, "accident":  5, "crowd": 20},
    {"name": "Podanur",        "lat": 10.9870, "lon": 76.9605, "crime": 35, "light": 55, "accident": 20, "crowd": 60},
    {"name": "Thudiyalur",     "lat": 11.0805, "lon": 76.9410, "crime": 25, "light": 60, "accident": 15, "crowd": 50},
    {"name": "RS Puram",       "lat": 11.0050, "lon": 76.9530, "crime": 30, "light": 65, "accident": 18, "crowd": 55},
    {"name": "Hopes College",  "lat": 11.0350, "lon": 76.9620, "crime": 55, "light": 45, "accident": 35, "crowd": 70},
]


# ─────────────────────────────────────────────
# Bus Stop Environments  (9 stops)
# ─────────────────────────────────────────────
BUS_STOPS = [
    {"stop": "Gandhipuram",    "bus": "45B", "light": 75, "crowd": 80, "crime": 25, "accident": 20},
    {"stop": "TownHall",       "bus": "45B", "light": 65, "crowd": 70, "crime": 30, "accident": 15},
    {"stop": "Ukkadam",        "bus": "45B", "light": 40, "crowd": 85, "crime": 60, "accident": 40},
    {"stop": "Podanur",        "bus": "45B", "light": 55, "crowd": 60, "crime": 35, "accident": 20},
    {"stop": "Saravanampatti", "bus": "21G", "light": 80, "crowd": 40, "crime": 15, "accident": 10},
    {"stop": "Peelamedu",      "bus": "21G", "light": 55, "crowd": 75, "crime": 45, "accident": 30},
    {"stop": "Airport",        "bus": "S1",  "light": 90, "crowd": 20, "crime":  5, "accident":  5},
    {"stop": "Singanallur",    "bus": "3C",  "light": 35, "crowd": 85, "crime": 70, "accident": 50},
    {"stop": "Irugur",         "bus": "3C",  "light": 50, "crowd": 40, "crime": 20, "accident": 10},
]


# ─────────────────────────────────────────────
# Metro Station Environments  (6 stations)
# ─────────────────────────────────────────────
METRO = [
    {"station": "Gandhipuram", "platform": 1, "light": 80, "crowd": 60, "incident": 10},
    {"station": "TownHall",    "platform": 1, "light": 70, "crowd": 65, "incident": 15},
    {"station": "Ukkadam",     "platform": 2, "light": 55, "crowd": 75, "incident": 25},
    {"station": "Peelamedu",   "platform": 1, "light": 65, "crowd": 70, "incident": 20},
    {"station": "Singanallur", "platform": 2, "light": 50, "crowd": 85, "incident": 30},
    {"station": "Airport",     "platform": 1, "light": 85, "crowd": 30, "incident":  5},
]


# ─────────────────────────────────────────────
# Demo Users  (8 passengers)
# ─────────────────────────────────────────────
USERS = [
    {
        "name": "Priya Sharma",  "phone": "9876543210",
        "email": "priya@example.com",    "password": "hashed_pass_1",
        "contacts": [
            {"name": "Mum",     "phone": "9876500001", "rel": "Mother"},
            {"name": "Dad",     "phone": "9876500002", "rel": "Father"},
            {"name": "Sister",  "phone": "9876500003", "rel": "Sibling"},
        ],
    },
    {
        "name": "Kavya Rajan",   "phone": "9876543211",
        "email": "kavya@example.com",    "password": "hashed_pass_2",
        "contacts": [
            {"name": "Husband", "phone": "9876500011", "rel": "Spouse"},
            {"name": "Friend",  "phone": "9876500012", "rel": "Friend"},
        ],
    },
    {
        "name": "Ananya Menon",  "phone": "9876543212",
        "email": "ananya@example.com",   "password": "hashed_pass_3",
        "contacts": [
            {"name": "Brother", "phone": "9876500021", "rel": "Sibling"},
        ],
    },
    {
        "name": "Deepa Kumar",   "phone": "9876543213",
        "email": "deepa@example.com",    "password": "hashed_pass_4",
        "contacts": [
            {"name": "Mother",  "phone": "9876500031", "rel": "Mother"},
            {"name": "Husband", "phone": "9876500032", "rel": "Spouse"},
        ],
    },
    {
        "name": "Meena Venkat",  "phone": "9876543214",
        "email": "meena@example.com",    "password": "hashed_pass_5",
        "contacts": [
            {"name": "Sister",  "phone": "9876500041", "rel": "Sibling"},
            {"name": "Friend",  "phone": "9876500042", "rel": "Friend"},
        ],
    },
    {
        "name": "Lakshmi Patel", "phone": "9876543215",
        "email": "lakshmi@example.com",  "password": "hashed_pass_6",
        "contacts": [
            {"name": "Dad",     "phone": "9876500051", "rel": "Father"},
            {"name": "Friend",  "phone": "9876500052", "rel": "Friend"},
        ],
    },
    {
        "name": "Renu Thomas",   "phone": "9876543216",
        "email": "renu@example.com",     "password": "hashed_pass_7",
        "contacts": [
            {"name": "Mum",     "phone": "9876500061", "rel": "Mother"},
        ],
    },
    {
        "name": "Sujatha Nair",  "phone": "9876543217",
        "email": "sujatha@example.com",  "password": "hashed_pass_8",
        "contacts": [
            {"name": "Brother", "phone": "9876500071", "rel": "Sibling"},
            {"name": "Dad",     "phone": "9876500072", "rel": "Father"},
        ],
    },
]


# ─────────────────────────────────────────────
# Demo Trips  (8 active trips, 1 per user)
# ─────────────────────────────────────────────
TRIPS = [
    {"user_idx": 0, "mode": "TAXI",  "from": "Gandhipuram",    "to": "Airport",     "lat": 11.0168, "lon": 76.9558},
    {"user_idx": 1, "mode": "BUS",   "from": "Peelamedu",      "to": "TownHall",    "lat": 11.0250, "lon": 76.9800},
    {"user_idx": 2, "mode": "METRO", "from": "Ukkadam",        "to": "Singanallur", "lat": 10.9980, "lon": 76.9550},
    {"user_idx": 3, "mode": "TAXI",  "from": "Saravanampatti", "to": "Gandhipuram", "lat": 11.0800, "lon": 76.9950},
    {"user_idx": 4, "mode": "BUS",   "from": "Podanur",        "to": "Peelamedu",   "lat": 10.9870, "lon": 76.9605},
    {"user_idx": 5, "mode": "TAXI",  "from": "Singanallur",    "to": "RS Puram",    "lat": 11.0150, "lon": 77.0000},
    {"user_idx": 6, "mode": "METRO", "from": "Airport",        "to": "TownHall",    "lat": 11.0300, "lon": 77.0430},
    {"user_idx": 7, "mode": "BUS",   "from": "Thudiyalur",     "to": "Gandhipuram", "lat": 11.0805, "lon": 76.9410},
]


# ─────────────────────────────────────────────
# Wearable / Heart Rate data per user
# ─────────────────────────────────────────────
HEART_RATES = [95, 128, 88, 135, 72, 118, 105, 112]
#              Priya Kavya Ananya Deepa Meena Lakshmi Renu Sujatha


# ─────────────────────────────────────────────
# Demo Alerts  (13 active + 7 resolved = 20 total)
# ─────────────────────────────────────────────
ALERTS = [
    # ── SOS ──────────────────────────────────────────────────────────────────
    {"user_idx": 0, "type": "SOS",             "lat": 11.0168, "lon": 76.9558,
     "msg": "Manual SOS triggered by passenger",           "status": "ACTIVE"},
    {"user_idx": 4, "type": "SOS",             "lat": 10.9870, "lon": 76.9605,
     "msg": "SOS — passenger in danger near Podanur",      "status": "ACTIVE"},
    {"user_idx": 6, "type": "SOS",             "lat": 11.0300, "lon": 77.0430,
     "msg": "Emergency SOS from Airport metro station",    "status": "ACTIVE"},

    # ── Route Deviation ───────────────────────────────────────────────────────
    {"user_idx": 1, "type": "ROUTE_DEVIATION", "lat": 11.0250, "lon": 76.9800,
     "msg": "Taxi deviated 450m from expected route",      "status": "ACTIVE"},
    {"user_idx": 3, "type": "ROUTE_DEVIATION", "lat": 11.0800, "lon": 76.9950,
     "msg": "Route deviation detected — 600m off track",   "status": "ACTIVE"},
    {"user_idx": 5, "type": "ROUTE_DEVIATION", "lat": 11.0150, "lon": 77.0000,
     "msg": "Unexpected route change detected",            "status": "ACTIVE"},
    {"user_idx": 7, "type": "ROUTE_DEVIATION", "lat": 11.0805, "lon": 76.9410,
     "msg": "Bus deviated from scheduled route",           "status": "ACTIVE"},

    # ── Distress / Heart Rate ─────────────────────────────────────────────────
    {"user_idx": 2, "type": "DISTRESS",        "lat": 10.9980, "lon": 76.9550,
     "msg": "Heart rate spike: 128 BPM detected",          "status": "ACTIVE"},
    {"user_idx": 4, "type": "DISTRESS",        "lat": 10.9870, "lon": 76.9605,
     "msg": "Abnormal heart rate: 135 BPM",                "status": "ACTIVE"},
    {"user_idx": 6, "type": "DISTRESS",        "lat": 11.0300, "lon": 77.0430,
     "msg": "Distress signal — elevated heart rate 118 BPM","status": "ACTIVE"},

    # ── High Risk Zone ────────────────────────────────────────────────────────
    {"user_idx": 0, "type": "ZONE",            "lat": 11.0168, "lon": 76.9558,
     "msg": "Entered Ukkadam high risk zone",              "status": "ACTIVE"},
    {"user_idx": 1, "type": "ZONE",            "lat": 11.0250, "lon": 76.9800,
     "msg": "Passenger near Singanallur danger zone",      "status": "ACTIVE"},
    {"user_idx": 5, "type": "ZONE",            "lat": 11.0150, "lon": 77.0000,
     "msg": "High risk area detected on route",            "status": "ACTIVE"},

    # ── Resolved (history) ────────────────────────────────────────────────────
    {"user_idx": 2, "type": "SOS",             "lat": 10.9980, "lon": 76.9550,
     "msg": "SOS — resolved by authority",                 "status": "RESOLVED"},
    {"user_idx": 3, "type": "ROUTE_DEVIATION", "lat": 11.0800, "lon": 76.9950,
     "msg": "Route deviation — passenger confirmed safe",  "status": "RESOLVED"},
    {"user_idx": 1, "type": "DISTRESS",        "lat": 11.0250, "lon": 76.9800,
     "msg": "Heart rate normalised — distress cleared",    "status": "RESOLVED"},
    {"user_idx": 7, "type": "ZONE",            "lat": 11.0805, "lon": 76.9410,
     "msg": "Passenger exited risk zone safely",           "status": "RESOLVED"},
    {"user_idx": 5, "type": "SOS",             "lat": 11.0150, "lon": 77.0000,
     "msg": "False alarm — passenger confirmed safe",      "status": "RESOLVED"},
    {"user_idx": 0, "type": "DISTRESS",        "lat": 11.0168, "lon": 76.9558,
     "msg": "Distress resolved — passenger safe",          "status": "RESOLVED"},
    {"user_idx": 4, "type": "ROUTE_DEVIATION", "lat": 10.9870, "lon": 76.9605,
     "msg": "Route deviation — driver rerouted correctly", "status": "RESOLVED"},
]


# ─────────────────────────────────────────────
# Risk score helper
# ─────────────────────────────────────────────
def _risk(crime, light, accident, crowd):
    lighting_risk = 100 - light
    score = 0.35 * crime + 0.25 * lighting_risk + 0.20 * accident + 0.20 * crowd
    if score < 30:   return round(score, 1), "SAFE"
    elif score < 60: return round(score, 1), "MODERATE"
    else:            return round(score, 1), "HIGH"


# ─────────────────────────────────────────────
# Main seed function
# ─────────────────────────────────────────────
def seed():
    print("🌱  Initialising SafeSphere database …\n")
    init_db()

    with get_db() as db:
        now = datetime.utcnow()

        # ── 1. Police stations ────────────────────────────────────────────────
        if db.query(PoliceStation).count() == 0:
            for p in POLICE:
                db.add(PoliceStation(
                    name=p["name"], latitude=p["lat"],
                    longitude=p["lon"], phone=p["phone"],
                ))
            print(f"  ✓ Added {len(POLICE)} police stations")
        else:
            print(f"  — Police stations already seeded, skipping")

        # ── 2. Risk zones ─────────────────────────────────────────────────────
        if db.query(RiskZone).count() == 0:
            for z in ZONES:
                score, level = _risk(z["crime"], z["light"], z["accident"], z["crowd"])
                db.add(RiskZone(
                    zone_name=z["name"], latitude=z["lat"], longitude=z["lon"],
                    crime_rate=z["crime"], lighting=z["light"],
                    accident_rate=z["accident"], crowd_density=z["crowd"],
                    risk_score=score, risk_level=level,
                ))
            print(f"  ✓ Added {len(ZONES)} risk zones")
        else:
            print(f"  — Risk zones already seeded, skipping")

        # ── 3. Bus environments ───────────────────────────────────────────────
        if db.query(BusEnvironment).count() == 0:
            for b in BUS_STOPS:
                score, level = _risk(b["crime"], b["light"], b["accident"], b["crowd"])
                db.add(BusEnvironment(
                    stop_name=b["stop"], bus_no=b["bus"],
                    crowd_density=b["crowd"], lighting_lux=b["light"],
                    crime_rate=b["crime"], accident_rate=b["accident"],
                    risk_score=score, risk_level=level,
                ))
            print(f"  ✓ Added {len(BUS_STOPS)} bus stop environments")
        else:
            print(f"  — Bus stops already seeded, skipping")

        # ── 4. Metro environments ─────────────────────────────────────────────
        if db.query(PlatformEnvironment).count() == 0:
            for m in METRO:
                lighting_risk = 100 - m["light"]
                score = round(
                    (0.35 * m["incident"] + 0.35 * lighting_risk + 0.30 * m["crowd"]) / 1.7, 1
                )
                level = "SAFE" if score < 30 else ("MODERATE" if score < 60 else "HIGH")
                db.add(PlatformEnvironment(
                    station_name=m["station"], platform_no=m["platform"],
                    crowd_density=m["crowd"], lighting_lux=m["light"],
                    incident_rate=m["incident"], risk_score=score, risk_level=level,
                ))
            print(f"  ✓ Added {len(METRO)} metro station environments")
        else:
            print(f"  — Metro stations already seeded, skipping")

        # ── 5. Users + trusted contacts ───────────────────────────────────────
        user_ids = []
        if db.query(User).count() == 0:
            for u in USERS:
                user = User(
                    name=u["name"], phone=u["phone"],
                    email=u["email"], password=u["password"],
                )
                db.add(user)
                db.flush()
                user_ids.append(user.user_id)
                for c in u["contacts"]:
                    db.add(TrustedContact(
                        user_id=user.user_id,
                        name=c["name"],
                        phone=c["phone"],
                        relation=c["rel"],
                    ))
            print(f"  ✓ Added {len(USERS)} users with trusted contacts")
        else:
            user_ids = [u.user_id for u in db.query(User).order_by(User.user_id).all()]
            print(f"  — Users already seeded ({len(user_ids)} found), skipping")

        # ── 6. Active trips ───────────────────────────────────────────────────
        trip_ids = []
        if db.query(Trip).count() == 0:
            for t in TRIPS:
                uid = user_ids[t["user_idx"]] if t["user_idx"] < len(user_ids) else user_ids[0]
                trip = Trip(
                    user_id=uid,
                    transport_mode=t["mode"],
                    start_location=t["from"],
                    destination=t["to"],
                    start_lat=t["lat"],
                    start_lon=t["lon"],
                    start_time=now - timedelta(minutes=random.randint(5, 60)),
                    status="ACTIVE",
                )
                db.add(trip)
                db.flush()
                trip_ids.append(trip.trip_id)
            print(f"  ✓ Added {len(TRIPS)} active trips")
        else:
            trip_ids = [t.trip_id for t in db.query(Trip).order_by(Trip.trip_id).all()]
            print(f"  — Trips already seeded ({len(trip_ids)} found), skipping")

        # ── 7. Wearable / heart rate data ─────────────────────────────────────
        if db.query(WearableData).count() == 0:
            for i, uid in enumerate(user_ids):
                hr       = HEART_RATES[i % len(HEART_RATES)]
                distress = hr > 110
                tid      = trip_ids[i] if i < len(trip_ids) else None
                db.add(WearableData(
                    user_id=uid,
                    trip_id=tid,
                    heart_rate=hr,
                    baseline_rate=75,
                    distress_detected=distress,
                    recorded_at=now - timedelta(minutes=random.randint(1, 10)),
                ))
            print(f"  ✓ Added {len(user_ids)} wearable data records")
        else:
            print(f"  — Wearable data already seeded, skipping")

        # ── 8. Alerts (20 total) ──────────────────────────────────────────────
        if db.query(Alert).count() == 0:
            for a in ALERTS:
                uid = user_ids[a["user_idx"]] if a["user_idx"] < len(user_ids) else user_ids[0]
                tid = trip_ids[a["user_idx"]] if a["user_idx"] < len(trip_ids) else None
                resolved_at = (
                    now - timedelta(minutes=random.randint(1, 30))
                    if a["status"] == "RESOLVED" else None
                )
                db.add(Alert(
                    user_id=uid,
                    trip_id=tid,
                    alert_type=a["type"],
                    alert_message=a["msg"],
                    latitude=a["lat"],
                    longitude=a["lon"],
                    status=a["status"],
                    created_at=now - timedelta(minutes=random.randint(1, 90)),
                    resolved_at=resolved_at,
                ))
            active_c   = sum(1 for a in ALERTS if a["status"] == "ACTIVE")
            resolved_c = sum(1 for a in ALERTS if a["status"] == "RESOLVED")
            print(f"  ✓ Added {len(ALERTS)} alerts  ({active_c} active · {resolved_c} resolved)")
        else:
            print(f"  — Alerts already seeded, skipping")

        # ── 9. Danger scores ──────────────────────────────────────────────────
        if db.query(DangerScore).count() == 0:
            for tid in trip_ids:
                hr_s    = round(random.uniform(10, 40), 1)
                dev_s   = round(random.uniform(0,  30), 1)
                crowd_s = round(random.uniform(5,  25), 1)
                light_s = round(random.uniform(5,  20), 1)
                total   = round(hr_s + dev_s + crowd_s + light_s, 1)
                level   = "SAFE" if total < 35 else ("MODERATE" if total < 65 else "HIGH")
                db.add(DangerScore(
                    trip_id=tid,
                    heart_rate_score=hr_s,
                    route_deviation_score=dev_s,
                    crowd_score=crowd_s,
                    lighting_score=light_s,
                    total_score=total,
                    risk_level=level,
                    recorded_at=now - timedelta(minutes=random.randint(1, 30)),
                ))
            print(f"  ✓ Added {len(trip_ids)} danger score records")
        else:
            print(f"  — Danger scores already seeded, skipping")

    # ── Summary ───────────────────────────────────────────────────────────────
    print("\n" + "─" * 50)
    print("✅  SafeSphere database seeded successfully!\n")
    print(f"   👥  Passengers      : {len(USERS)}")
    print(f"   🚗  Active Trips    : {len(TRIPS)}")
    print(f"   🚨  Total Alerts    : {len(ALERTS)}")
    print(f"   🔴  Active Alerts   : {sum(1 for a in ALERTS if a['status'] == 'ACTIVE')}")
    print(f"   ✅  Resolved Alerts : {sum(1 for a in ALERTS if a['status'] == 'RESOLVED')}")
    print(f"   🚓  Police Stations : {len(POLICE)}")
    print(f"   ⚠️   Risk Zones      : {len(ZONES)}")
    print(f"   🚌  Bus Stops       : {len(BUS_STOPS)}")
    print(f"   🚇  Metro Stations  : {len(METRO)}")
    print("─" * 50)
    print("\n▶  Run the dashboard:")
    print("   streamlit run authority_dashboard/dashboard.py\n")


if __name__ == "__main__":
    seed()