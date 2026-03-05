from fastapi import FastAPI
from pydantic import BaseModel
from backend.services.police_locator import find_nearest_police_station

app = FastAPI()

INCIDENTS = []

class SOSRequest(BaseModel):
    user_id: str
    latitude: float
    longitude: float
    transport_mode: str


@app.get("/")
def root():
    return {"message": "SafeSphere Backend Running"}


@app.post("/start_trip")
def start_trip(user_id: str, transport_mode: str):
    return {"status": "trip_started", "user": user_id}


@app.post("/sos_alert")
def sos_alert(data: SOSRequest):

    station, distance = find_nearest_police_station(
        data.latitude,
        data.longitude
    )

    incident = {
        "user_id": data.user_id,
        "latitude": data.latitude,
        "longitude": data.longitude,
        "transport_mode": data.transport_mode,
        "nearest_station": station,
        "distance_km": distance
    }

    INCIDENTS.append(incident)

    return {
        "status": "alert_sent",
        "nearest_station": station,
        "distance_km": distance
    }


@app.get("/incidents")
def incidents():
    return INCIDENTS