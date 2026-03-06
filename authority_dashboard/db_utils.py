"""
SafeSphere AI — Dashboard DB Utils
All database query helpers used by the authority dashboard.
Falls back gracefully to empty data if DB is unavailable.
"""

import os
import sys

# ── Path setup so we can import from backend ─────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR   = os.path.join(BASE_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from datetime import datetime, timedelta

# ── Try importing DB stack ────────────────────────────────────────────────────
try:
    from backend.database.db     import SessionLocal
    from backend.database.models import (
        User, Trip, Alert, WearableData, TaxiRoute,
        RiskZone, PoliceStation, DangerScore, Notification,
        BusEnvironment, PlatformEnvironment,
    )
    DB_AVAILABLE = True
except Exception:
    DB_AVAILABLE = False


# ─────────────────────────────────────────────────────────────────────────────
# Generic session helper
# ─────────────────────────────────────────────────────────────────────────────
def _session():
    return SessionLocal() if DB_AVAILABLE else None


# ─────────────────────────────────────────────────────────────────────────────
# USERS
# ─────────────────────────────────────────────────────────────────────────────
def get_all_users():
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        return db.query(User).filter(User.is_active == True).all()
    except Exception:
        return []
    finally:
        db.close()


def get_user_by_id(user_id: int):
    if not DB_AVAILABLE:
        return None
    db = _session()
    try:
        return db.query(User).filter(User.user_id == user_id).first()
    except Exception:
        return None
    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────────────────
# TRIPS
# ─────────────────────────────────────────────────────────────────────────────
def get_active_trips():
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        return db.query(Trip).filter(Trip.status == "ACTIVE").all()
    except Exception:
        return []
    finally:
        db.close()


def get_trips_by_user(user_id: int):
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        return db.query(Trip).filter(Trip.user_id == user_id)\
                             .order_by(Trip.start_time.desc()).all()
    except Exception:
        return []
    finally:
        db.close()


def get_recent_trips(hours: int = 24):
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return db.query(Trip).filter(Trip.start_time >= cutoff)\
                             .order_by(Trip.start_time.desc()).all()
    except Exception:
        return []
    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────────────────
# ALERTS  — this is the LIVE feed from real users
# ─────────────────────────────────────────────────────────────────────────────
def get_active_alerts():
    """Live alerts triggered by real passengers."""
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        return db.query(Alert).filter(Alert.status == "ACTIVE")\
                              .order_by(Alert.created_at.desc()).all()
    except Exception:
        return []
    finally:
        db.close()


def get_all_alerts(limit: int = 100):
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        return db.query(Alert).order_by(Alert.created_at.desc()).limit(limit).all()
    except Exception:
        return []
    finally:
        db.close()


def get_alerts_by_user(user_id: int):
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        return db.query(Alert).filter(Alert.user_id == user_id)\
                              .order_by(Alert.created_at.desc()).all()
    except Exception:
        return []
    finally:
        db.close()


def resolve_alert(alert_id: int):
    if not DB_AVAILABLE:
        return False
    db = _session()
    try:
        alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
        if alert:
            alert.status      = "RESOLVED"
            alert.resolved_at = datetime.utcnow()
            db.commit()
            return True
        return False
    except Exception:
        db.rollback()
        return False
    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────────────────
# WEARABLE DATA
# ─────────────────────────────────────────────────────────────────────────────
def get_latest_wearable(user_id: int):
    if not DB_AVAILABLE:
        return None
    db = _session()
    try:
        return db.query(WearableData)\
                 .filter(WearableData.user_id == user_id)\
                 .order_by(WearableData.recorded_at.desc()).first()
    except Exception:
        return None
    finally:
        db.close()


def get_wearable_history(user_id: int, hours: int = 2):
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return db.query(WearableData)\
                 .filter(WearableData.user_id == user_id,
                         WearableData.recorded_at >= cutoff)\
                 .order_by(WearableData.recorded_at.asc()).all()
    except Exception:
        return []
    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────────────────
# POLICE STATIONS
# ─────────────────────────────────────────────────────────────────────────────
def get_police_stations():
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        return db.query(PoliceStation).filter(PoliceStation.is_active == True).all()
    except Exception:
        return []
    finally:
        db.close()


def _fallback_police():
    """Used when DB has no data yet."""
    return [
        {"name": "Gandhipuram Police Station",   "lat": 11.0168, "lon": 76.9558, "phone": "0422-2301100"},
        {"name": "Peelamedu Police Station",      "lat": 11.0250, "lon": 76.9800, "phone": "0422-2573200"},
        {"name": "Singanallur Police Station",    "lat": 11.0150, "lon": 77.0000, "phone": "0422-2670100"},
        {"name": "Ukkadam Police Station",        "lat": 10.9980, "lon": 76.9550, "phone": "0422-2431100"},
        {"name": "Saravanampatti Police Station", "lat": 11.0800, "lon": 76.9950, "phone": "0422-2690100"},
        {"name": "Podanur Police Station",        "lat": 10.9870, "lon": 76.9605, "phone": "0422-2410100"},
        {"name": "Thudiyalur Police Station",     "lat": 11.0805, "lon": 76.9410, "phone": "0422-2690200"},
        {"name": "Airport Police Station",        "lat": 11.0300, "lon": 77.0430, "phone": "0422-2572222"},
        {"name": "RS Puram Police Station",       "lat": 11.0050, "lon": 76.9530, "phone": "0422-2541100"},
        {"name": "Sundarapuram Police Station",   "lat": 11.0060, "lon": 76.9720, "phone": "0422-2361100"},
    ]


def get_police_stations_as_dicts():
    rows = get_police_stations()
    if rows:
        return [{"name": r.name, "lat": r.latitude, "lon": r.longitude,
                 "phone": r.phone or "N/A"} for r in rows]
    return _fallback_police()


# ─────────────────────────────────────────────────────────────────────────────
# RISK ZONES
# ─────────────────────────────────────────────────────────────────────────────
def get_risk_zones():
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        return db.query(RiskZone).order_by(RiskZone.risk_score.desc()).all()
    except Exception:
        return []
    finally:
        db.close()


def _fallback_risk_zones():
    return [
        {"zone_name": "Gandhipuram",    "latitude": 11.0168, "longitude": 76.9558, "risk_level": "SAFE",     "risk_score": 15, "crime_rate": 5,  "lighting": 85, "crowd_density": 60},
        {"zone_name": "Peelamedu",      "latitude": 11.0250, "longitude": 76.9800, "risk_level": "MODERATE", "risk_score": 45, "crime_rate": 18, "lighting": 65, "crowd_density": 55},
        {"zone_name": "Singanallur",    "latitude": 11.0150, "longitude": 77.0000, "risk_level": "HIGH",     "risk_score": 78, "crime_rate": 42, "lighting": 30, "crowd_density": 80},
        {"zone_name": "TownHall",       "latitude": 11.0020, "longitude": 76.9600, "risk_level": "SAFE",     "risk_score": 20, "crime_rate": 8,  "lighting": 80, "crowd_density": 50},
        {"zone_name": "Ukkadam",        "latitude": 10.9980, "longitude": 76.9550, "risk_level": "HIGH",     "risk_score": 82, "crime_rate": 50, "lighting": 25, "crowd_density": 75},
        {"zone_name": "Saravanampatti", "latitude": 11.0800, "longitude": 76.9950, "risk_level": "SAFE",     "risk_score": 12, "crime_rate": 3,  "lighting": 90, "crowd_density": 30},
        {"zone_name": "Podanur",        "latitude": 10.9870, "longitude": 76.9605, "risk_level": "MODERATE", "risk_score": 50, "crime_rate": 22, "lighting": 55, "crowd_density": 60},
        {"zone_name": "Airport",        "latitude": 11.0300, "longitude": 77.0430, "risk_level": "SAFE",     "risk_score": 10, "crime_rate": 2,  "lighting": 95, "crowd_density": 45},
        {"zone_name": "Thudiyalur",     "latitude": 11.0805, "longitude": 76.9410, "risk_level": "MODERATE", "risk_score": 40, "crime_rate": 15, "lighting": 60, "crowd_density": 40},
        {"zone_name": "RS Puram",       "latitude": 11.0050, "longitude": 76.9530, "risk_level": "MODERATE", "risk_score": 38, "crime_rate": 14, "lighting": 70, "crowd_density": 55},
        {"zone_name": "Hopes College",  "latitude": 11.0350, "longitude": 76.9620, "risk_level": "HIGH",     "risk_score": 70, "crime_rate": 35, "lighting": 35, "crowd_density": 70},
    ]


def get_risk_zones_as_dicts():
    rows = get_risk_zones()
    if rows:
        return [{"zone_name": r.zone_name, "latitude": r.latitude,
                 "longitude": r.longitude, "risk_level": r.risk_level,
                 "risk_score": r.risk_score, "crime_rate": r.crime_rate,
                 "lighting": r.lighting, "crowd_density": r.crowd_density} for r in rows]
    return _fallback_risk_zones()


# ─────────────────────────────────────────────────────────────────────────────
# DANGER SCORES
# ─────────────────────────────────────────────────────────────────────────────
def get_recent_danger_scores(limit: int = 50):
    if not DB_AVAILABLE:
        return []
    db = _session()
    try:
        return db.query(DangerScore).order_by(DangerScore.recorded_at.desc()).limit(limit).all()
    except Exception:
        return []
    finally:
        db.close()


# ─────────────────────────────────────────────────────────────────────────────
# ANALYTICS AGGREGATES
# ─────────────────────────────────────────────────────────────────────────────
def get_alert_counts_by_type():
    alerts = get_all_alerts(limit=500)
    counts = {}
    for a in alerts:
        counts[a.alert_type] = counts.get(a.alert_type, 0) + 1
    return counts


def get_alerts_by_hour():
    alerts = get_all_alerts(limit=500)
    hours  = {str(h).zfill(2): 0 for h in range(24)}
    for a in alerts:
        h = a.created_at.strftime("%H")
        hours[h] = hours.get(h, 0) + 1
    return hours


def get_trip_mode_counts():
    if not DB_AVAILABLE:
        return {}
    db = _session()
    try:
        trips = db.query(Trip).all()
        counts = {}
        for t in trips:
            counts[t.transport_mode] = counts.get(t.transport_mode, 0) + 1
        return counts
    except Exception:
        return {}
    finally:
        db.close()


def get_summary_stats():
    if not DB_AVAILABLE:
        return {"total_users": 0, "active_trips": 0, "active_alerts": 0,
                "resolved_today": 0, "sos_count": 0, "stations_online": 0}
    db = _session()
    try:
        today = datetime.utcnow().replace(hour=0, minute=0, second=0)
        return {
            "total_users":    db.query(User).filter(User.is_active == True).count(),
            "active_trips":   db.query(Trip).filter(Trip.status == "ACTIVE").count(),
            "active_alerts":  db.query(Alert).filter(Alert.status == "ACTIVE").count(),
            "resolved_today": db.query(Alert).filter(
                                  Alert.status == "RESOLVED",
                                  Alert.resolved_at >= today).count(),
            "sos_count":      db.query(Alert).filter(
                                  Alert.alert_type == "SOS",
                                  Alert.status == "ACTIVE").count(),
            "stations_online": db.query(PoliceStation).filter(
                                  PoliceStation.is_active == True).count(),
        }
    except Exception:
        return {"total_users": 0, "active_trips": 0, "active_alerts": 0,
                "resolved_today": 0, "sos_count": 0, "stations_online": 0}
    finally:
        db.close()