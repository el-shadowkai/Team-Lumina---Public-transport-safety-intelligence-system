# 🛡️ SafeSphere
### AI-Powered Public Transport Safety System

SafeSphere protects passengers travelling by **Taxi**, **Bus**, or **Metro** across Coimbatore using real-time AI risk detection, wearable heart-rate monitoring, and one-tap SOS emergency alerts.

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the Passenger App
streamlit run passenger_app/app.py
```

---

## 📁 Project Structure

```
safesphere-ai/
├── passenger_app/
│   ├── app.py                  # Main entry point
│   ├── modes/
│   │   ├── taxi_mode.py        # Live taxi simulation + risk zones
│   │   ├── bus_mode.py         # Bus route risk map
│   │   └── metro_mode.py       # Metro station + carriage monitor
│   └── components/
│       ├── map_view.py         # Shared map engine
│       ├── risk_zones.py       # City risk zone overlay
│       ├── sensor_panel.py     # Live sensor dashboard
│       └── sos_button.py       # Emergency SOS system
├── data/
│   ├── bus_routes.csv
│   ├── bus_stop_environment.csv
│   ├── metro_station_data.csv
│   ├── police_stations.json
│   └── sample_sensor_data.csv
└── requirements.txt
```

---

## 🔑 Key Features

| Feature | Description |
|---|---|
| 🗺 Risk-Colored Route Map | Bus routes shown green / orange / red by AI risk score |
| 🚕 Live Taxi Simulation | Taxi moves across map, triggers alerts in danger zones |
| ❤️ Wearable Detection | Heart-rate spike → auto safety check → SOS |
| 🚓 Police Alert | Nearest station found via Haversine distance |
| 🎙 Audio Evidence | Recording starts automatically on SOS |
| 📡 Live Location | GPS shared continuously during emergency |

---

## 🏆 Built for Hackathon Demo

Demo flow: **Taxi → moves through map → enters red zone → heart-rate spike → SOS → police alerted**