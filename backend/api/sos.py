import streamlit as st
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="SentinelRoute AI", layout="wide")

st.title("🚍 SentinelRoute AI")
st.subheader("Public Transport Safety Intelligence System")

# Default map center (example: Coimbatore coordinates – change if needed)
map_center = [11.0168, 76.9558]

m = folium.Map(location=map_center, zoom_start=13)

# Example bus stops
bus_stops = [
    {"name": "Stop A", "location": [11.0168, 76.9558], "risk": "Low"},
    {"name": "Stop B", "location": [11.0250, 76.9600], "risk": "Medium"},
    {"name": "Stop C", "location": [11.0300, 76.9700], "risk": "High"},
]

# Color mapping
risk_colors = {
    "Low": "green",
    "Medium": "orange",
    "High": "red"
}

for stop in bus_stops:
    folium.CircleMarker(
        location=stop["location"],
        radius=8,
        popup=f"{stop['name']} - Risk: {stop['risk']}",
        color=risk_colors[stop["risk"]],
        fill=True,
        fill_color=risk_colors[stop["risk"]],
    ).add_to(m)

st_folium(m, width=1200, height=600)
