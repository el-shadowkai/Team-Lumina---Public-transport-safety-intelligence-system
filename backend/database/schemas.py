from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ─────────────────────────────────────────────
# User
# ─────────────────────────────────────────────
class UserCreate(BaseModel):
    name:     str
    phone:    str
    email:    Optional[str] = None
    password: str

class UserOut(BaseModel):
    user_id:    int
    name:       str
    phone:      str
    email:      Optional[str]
    is_active:  bool
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────
# Trusted Contact
# ─────────────────────────────────────────────
class TrustedContactCreate(BaseModel):
    user_id:      int
    name:         str
    phone:        str
    relationship: Optional[str] = None

class TrustedContactOut(TrustedContactCreate):
    contact_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────
# Trip
# ─────────────────────────────────────────────
class TripCreate(BaseModel):
    user_id:        int
    transport_mode: str          # TAXI / BUS / METRO
    start_location: Optional[str] = None
    destination:    Optional[str] = None
    bus_number:     Optional[str] = None
    metro_line:     Optional[str] = None
    metro_station:  Optional[str] = None
    carriage_no:    Optional[int] = None
    start_lat:      Optional[float] = None
    start_lon:      Optional[float] = None

class TripOut(TripCreate):
    trip_id:    int
    start_time: datetime
    end_time:   Optional[datetime]
    status:     str

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────
# Wearable
# ─────────────────────────────────────────────
class WearableDataCreate(BaseModel):
    user_id:       int
    trip_id:       Optional[int] = None
    heart_rate:    int
    baseline_rate: Optional[int] = 75

class WearableDataOut(WearableDataCreate):
    wearable_id:       int
    distress_detected: bool
    recorded_at:       datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────
# Taxi Route
# ─────────────────────────────────────────────
class TaxiRouteCreate(BaseModel):
    trip_id:     int
    current_lat: float
    current_lon: float

class TaxiRouteOut(TaxiRouteCreate):
    route_id:           int
    deviation_detected: bool
    deviation_distance: float
    recorded_at:        datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────
# Alert
# ─────────────────────────────────────────────
class AlertCreate(BaseModel):
    user_id:       int
    trip_id:       Optional[int]   = None
    alert_type:    str             # SOS / ROUTE_DEVIATION / DISTRESS / ZONE
    alert_message: Optional[str]   = None
    latitude:      Optional[float] = None
    longitude:     Optional[float] = None

class AlertOut(AlertCreate):
    alert_id:    int
    status:      str
    created_at:  datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────
# SOS Trigger (convenience payload)
# ─────────────────────────────────────────────
class SOSTrigger(BaseModel):
    user_id:   int
    trip_id:   Optional[int]   = None
    latitude:  Optional[float] = None
    longitude: Optional[float] = None
    heart_rate: Optional[int]  = None
    reason:    Optional[str]   = "Manual SOS"

class SOSResponse(BaseModel):
    alert_id:        int
    nearest_police:  str
    contacts_alerted: int
    status:          str


# ─────────────────────────────────────────────
# Danger Score
# ─────────────────────────────────────────────
class DangerScoreCreate(BaseModel):
    trip_id:               int
    heart_rate_score:      float
    route_deviation_score: float
    crowd_score:           float
    lighting_score:        float

class DangerScoreOut(DangerScoreCreate):
    score_id:    int
    total_score: float
    risk_level:  str
    recorded_at: datetime

    class Config:
        from_attributes = True


# ─────────────────────────────────────────────
# Notification
# ─────────────────────────────────────────────
class NotificationOut(BaseModel):
    notification_id:   int
    recipient_name:    Optional[str]
    recipient_phone:   Optional[str]
    notification_type: str
    status:            str
    sent_at:           datetime

    class Config:
        from_attributes = True