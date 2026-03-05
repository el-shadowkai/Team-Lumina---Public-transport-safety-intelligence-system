import streamlit as st
import requests

st.title("SafeSphere Passenger App")

user_id = st.text_input("User ID")

lat = st.number_input("Latitude", value=11.017)
lon = st.number_input("Longitude", value=76.956)

mode = st.selectbox(
    "Transport Mode",
    ["Taxi","Bus","Metro"]
)

if st.button("Start Trip"):

    requests.post(
        "http://127.0.0.1:8000/start_trip",
        params={
            "user_id": user_id,
            "transport_mode": mode
        }
    )

    st.success("Trip Started")


if st.button("🚨 SOS Emergency"):

    response = requests.post(
        "http://127.0.0.1:8000/sos_alert",
        json={
            "user_id": user_id,
            "latitude": lat,
            "longitude": lon,
            "transport_mode": mode
        }
    )

    result = response.json()

    st.error("Emergency Alert Sent!")

    st.write("Nearest Police Station:", result["nearest_station"])