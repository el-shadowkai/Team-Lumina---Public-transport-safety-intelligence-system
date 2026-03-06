from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship as orm_relationship
from datetime import datetime

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    user_id     = Column(Integer, primary_key=True, autoincrement=True)
    name        = Column(String(100), nullable=False)
    phone       = Column(String(20),  nullable=False, unique=True)
    email       = Column(String(150), nullable=True)
    password    = Column(String(255), nullable=False)
    is_active   = Column(Boolean, default=True)
    created_at  = Column(DateTime, default=datetime.utcnow)

    trips            = orm_relationship("Trip",           back_populates="user")
    trusted_contacts = orm_relationship("TrustedContact", back_populates="user")
    wearable_data    = orm_relationship("WearableData",   back_populates="user")
    alerts           = orm_relationship("Alert",          back_populates="user")


class TrustedContact(Base):
    __tablename__ = "trusted_contacts"

    contact_id  = Column(Integer, primary_key=True, autoincrement=True)
    user_id     = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    name        = Column(String(100), nullable=False)
    phone       = Column(String(20),  nullable=False)
    relation    = Column(String(50),  nullable=True)   # ← renamed from 'relationship'
    created_at  = Column(DateTime, default=datetime.utcnow)

    user = orm_relationship("User", back_populates="trusted_contacts")


class Trip(Base):
    __tablename__ = "trips"

    trip_id        = Column(Integer, primary_key=True, autoincrement=True)
    user_id        = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    transport_mode = Column(String(20),  nullable=False)
    start_location = Column(String(200), nullable=True)
    destination    = Column(String(200), nullable=True)
    bus_number     = Column(String(20),  nullable=True)
    metro_line     = Column(String(50),  nullable=True)
    metro_station  = Column(String(100), nullable=True)
    carriage_no    = Column(Integer,     nullable=True)
    start_lat      = Column(Float, nullable=True)
    start_lon      = Column(Float, nullable=True)
    start_time     = Column(DateTime, default=datetime.utcnow)
    end_time       = Column(DateTime, nullable=True)
    status         = Column(String(20), default="ACTIVE")

<<<<<<< HEAD
    user           = orm_relationship("User",         back_populates="trips")
    alerts         = orm_relationship("Alert",        back_populates="trip")
    wearable_data  = orm_relationship("WearableData", back_populates="trip")
    taxi_routes    = orm_relationship("TaxiRoute",    back_populates="trip")
    danger_scores  = orm_relationship("DangerScore",  back_populates="trip")
=======
    user          = relationship("User",         back_populates="trips")
    alerts        = relationship("Alert",        back_populates="trip")
    wearable_data = relationship("WearableData", back_populates="trip")
    taxi_routes   = relationship("TaxiRoute",    back_populates="trip")
    danger_scores = relationship("DangerScore",  back_populates="trip")
>>>>>>> 7fcd868ff4effc6c2ec7f6c426f29c699c4410e2


class WearableData(Base):
    __tablename__ = "wearable_data"

    wearable_id       = Column(Integer, primary_key=True, autoincrement=True)
    user_id           = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    trip_id           = Column(Integer, ForeignKey("trips.trip_id"), nullable=True)
    heart_rate        = Column(Integer, nullable=False)
    baseline_rate     = Column(Integer, default=75)
    distress_detected = Column(Boolean, default=False)
    recorded_at       = Column(DateTime, default=datetime.utcnow)

    user = orm_relationship("User", back_populates="wearable_data")
    trip = orm_relationship("Trip", back_populates="wearable_data")


class TaxiRoute(Base):
    __tablename__ = "taxi_routes"

    route_id           = Column(Integer, primary_key=True, autoincrement=True)
    trip_id            = Column(Integer, ForeignKey("trips.trip_id"), nullable=False)
    current_lat        = Column(Float, nullable=False)
    current_lon        = Column(Float, nullable=False)
    deviation_detected = Column(Boolean, default=False)
    deviation_distance = Column(Float, default=0.0)
    recorded_at        = Column(DateTime, default=datetime.utcnow)

    trip = orm_relationship("Trip", back_populates="taxi_routes")


class BusEnvironment(Base):
    __tablename__ = "bus_environment"

    env_id        = Column(Integer, primary_key=True, autoincrement=True)
    stop_name     = Column(String(100), nullable=False)
    bus_no        = Column(String(20),  nullable=True)
    crowd_density = Column(Integer, default=0)
    lighting_lux  = Column(Integer, default=0)
    crime_rate    = Column(Integer, default=0)
    accident_rate = Column(Integer, default=0)
    risk_score    = Column(Float,   default=0.0)
    risk_level    = Column(String(20), default="SAFE")
    recorded_at   = Column(DateTime, default=datetime.utcnow)


class PlatformEnvironment(Base):
    __tablename__ = "platform_environment"

    record_id     = Column(Integer, primary_key=True, autoincrement=True)
    station_name  = Column(String(100), nullable=False)
    platform_no   = Column(Integer, default=1)
    crowd_density = Column(Integer, default=0)
    lighting_lux  = Column(Integer, default=0)
    incident_rate = Column(Integer, default=0)
    risk_score    = Column(Float,   default=0.0)
    risk_level    = Column(String(20), default="SAFE")
    recorded_at   = Column(DateTime, default=datetime.utcnow)


class RiskZone(Base):
    __tablename__ = "risk_zones"

    zone_id       = Column(Integer, primary_key=True, autoincrement=True)
    zone_name     = Column(String(100), nullable=False)
    latitude      = Column(Float, nullable=False)
    longitude     = Column(Float, nullable=False)
    crime_rate    = Column(Integer, default=0)
    lighting      = Column(Integer, default=50)
    accident_rate = Column(Integer, default=0)
    crowd_density = Column(Integer, default=0)
    risk_score    = Column(Float,   default=0.0)
    risk_level    = Column(String(20), default="SAFE")
    last_updated  = Column(DateTime, default=datetime.utcnow)


class DangerScore(Base):
    __tablename__ = "danger_scores"

    score_id              = Column(Integer, primary_key=True, autoincrement=True)
    trip_id               = Column(Integer, ForeignKey("trips.trip_id"), nullable=False)
    heart_rate_score      = Column(Float, default=0.0)
    route_deviation_score = Column(Float, default=0.0)
    crowd_score           = Column(Float, default=0.0)
    lighting_score        = Column(Float, default=0.0)
    total_score           = Column(Float, default=0.0)
    risk_level            = Column(String(20), default="SAFE")
    recorded_at           = Column(DateTime, default=datetime.utcnow)

    trip = orm_relationship("Trip", back_populates="danger_scores")


class Alert(Base):
    __tablename__ = "alerts"

    alert_id      = Column(Integer, primary_key=True, autoincrement=True)
    user_id       = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    trip_id       = Column(Integer, ForeignKey("trips.trip_id"), nullable=True)
    alert_type    = Column(String(50), nullable=False)
    alert_message = Column(Text,       nullable=True)
    latitude      = Column(Float, nullable=True)
    longitude     = Column(Float, nullable=True)
    status        = Column(String(20), default="ACTIVE")
    created_at    = Column(DateTime, default=datetime.utcnow)
    resolved_at   = Column(DateTime, nullable=True)

    user          = orm_relationship("User", back_populates="alerts")
    trip          = orm_relationship("Trip", back_populates="alerts")
    notifications = orm_relationship("Notification", back_populates="alert")
    audio_records = orm_relationship("AudioRecord",  back_populates="alert")


class Notification(Base):
    __tablename__ = "notifications"

    notification_id   = Column(Integer, primary_key=True, autoincrement=True)
    user_id           = Column(Integer, ForeignKey("users.user_id"),   nullable=False)
    alert_id          = Column(Integer, ForeignKey("alerts.alert_id"), nullable=False)
    recipient_name    = Column(String(100), nullable=True)
    recipient_phone   = Column(String(20),  nullable=True)
    notification_type = Column(String(30),  default="SMS")
    status            = Column(String(20),  default="SENT")
    sent_at           = Column(DateTime, default=datetime.utcnow)

    alert = orm_relationship("Alert", back_populates="notifications")


class AudioRecord(Base):
    __tablename__ = "audio_records"

    record_id   = Column(Integer, primary_key=True, autoincrement=True)
    alert_id    = Column(Integer, ForeignKey("alerts.alert_id"), nullable=False)
    trip_id     = Column(Integer, nullable=True)
    audio_file  = Column(String(255), nullable=True)
    duration    = Column(Integer, default=30)
    recorded_at = Column(DateTime, default=datetime.utcnow)

    alert = orm_relationship("Alert", back_populates="audio_records")


class PoliceStation(Base):
    __tablename__ = "police_stations"

    station_id = Column(Integer, primary_key=True, autoincrement=True)
    name       = Column(String(150), nullable=False)
    latitude   = Column(Float, nullable=False)
    longitude  = Column(Float, nullable=False)
    phone      = Column(String(20), nullable=True)
    is_active  = Column(Boolean, default=True)