"""
Run this once to:
  1. Create all tables
  2. Seed police stations, risk zones, bus stops, metro stations
  3. Create 3 demo users with trusted contacts

Usage:
    python scripts/seed_database.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend.database.db     import init_db, get_db
from backend.database.models import (
    User, TrustedContact, PoliceStation,
    RiskZone, BusEnvironment, PlatformEnvironment,
)
from datetime import datetime


# ─────────────────────────────────────────────
# Police Stations
# ─────────────────────────────────────────────
POLICE = [
    {"name": "Gandhipuram Police Station", "lat": 11.0168, "lon": 76.9558, "phone": "0422-2300100"},
    {"name": "Peelamedu Police Station",   "lat": 11.0250, "lon": 76.9800, "phone": "0422-2570100"},
    {"name": "Singanallur Police Station", "lat": 11.0150, "lon": 77.0000, "phone": "0422-2672100"},
    {"name": "Ukkadam Police Station",     "lat": 10.9980, "lon": 76.9550, "phone": "0422-2382100"},
    {"name": "Saravanampatti Police",      "lat": 11.0800, "lon": 76.9950, "phone": "0422-2690100"},
    {"name": "Podanur Police Station",     "lat": 10.9870, "lon": 76.9605, "phone": "0422-2410100"},
    {"name": "Thudiyalur Police Station",  "lat": 11.0805, "lon": 76.9410, "phone": "0422-2661100"},
    {"name": "Airport Police Station",     "lat": 11.0300, "lon": 77.0430, "phone": "0422-2572100"},
]

# ─────────────────────────────────────────────
# Risk Zones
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
]

# ─────────────────────────────────────────────
# Bus Stop Environment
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
# Metro Stations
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
# Demo Users
# ─────────────────────────────────────────────
USERS = [
    {
        "name": "Priya Sharma", "phone": "9876543210",
        "email": "priya@example.com", "password": "hashed_pass_1",
        "contacts": [
            {"name": "Mum",    "phone": "9876500001", "rel": "Mother"},
            {"name": "Dad",    "phone": "9876500002", "rel": "Father"},
            {"name": "Sister", "phone": "9876500003", "rel": "Sibling"},
        ]
    },
    {
        "name": "Kavya Rajan", "phone": "9876543211",
        "email": "kavya@example.com", "password": "hashed_pass_2",
        "contacts": [
            {"name": "Husband", "phone": "9876500011", "rel": "Spouse"},
            {"name": "Friend",  "phone": "9876500012", "rel": "Friend"},
        ]
    },
    {
        "name": "Ananya Menon", "phone": "9876543212",
        "email": "ananya@example.com", "password": "hashed_pass_3",
        "contacts": [
            {"name": "Brother", "phone": "9876500021", "rel": "Sibling"},
        ]
    },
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
# Seed
# ─────────────────────────────────────────────
def seed():
    print("🌱  Initialising database …")
    init_db()

    with get_db() as db:

        # ── Police stations ───────────────────────────────────────────────────
        if db.query(PoliceStation).count() == 0:
            for p in POLICE:
                db.add(PoliceStation(name=p["name"], latitude=p["lat"], longitude=p["lon"], phone=p["phone"]))
            print(f"  ✓ Added {len(POLICE)} police stations")

        # ── Risk zones ────────────────────────────────────────────────────────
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

        # ── Bus environments ──────────────────────────────────────────────────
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

        # ── Metro environments ────────────────────────────────────────────────
        if db.query(PlatformEnvironment).count() == 0:
            for m in METRO:
                lighting_risk = 100 - m["light"]
                score = round((0.35 * m["incident"] + 0.35 * lighting_risk + 0.30 * m["crowd"]) / 1.7, 1)
                level = "SAFE" if score < 30 else ("MODERATE" if score < 60 else "HIGH")
                db.add(PlatformEnvironment(
                    station_name=m["station"], platform_no=m["platform"],
                    crowd_density=m["crowd"], lighting_lux=m["light"],
                    incident_rate=m["incident"], risk_score=score, risk_level=level,
                ))
            print(f"  ✓ Added {len(METRO)} metro station environments")

        # ── Demo users ────────────────────────────────────────────────────────
        if db.query(User).count() == 0:
            for u in USERS:
                user = User(name=u["name"], phone=u["phone"], email=u["email"], password=u["password"])
                db.add(user)
                db.flush()   # get user_id
                for c in u["contacts"]:
                    db.add(TrustedContact(
                        user_id=user.user_id, name=c["name"],
                        phone=c["phone"], relationship=c["rel"],
                    ))
            print(f"  ✓ Added {len(USERS)} demo users with trusted contacts")

    print("\n✅  Seeding complete — safesphere.db is ready!")


if __name__ == "__main__":
    seed()