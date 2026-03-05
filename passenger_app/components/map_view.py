import folium
import pandas as pd
import os


# ─────────────────────────────────────────────
# Risk Calculation
# ─────────────────────────────────────────────

def calculate_risk(row):
    lighting_risk = 100 - row["lighting"]
    score = (
        0.35 * row["crime_rate"]
        + 0.30 * lighting_risk
        + 0.20 * row["crowd_density"]
        + 0.15 * row["accident_rate"]
    )
    return round(score, 2)


def risk_color(score):
    if score < 30:
        return "green"
    elif score < 60:
        return "orange"
    else:
        return "red"


def risk_label(score):
    if score < 30:
        return "🟢 Safe"
    elif score < 60:
        return "🟡 Moderate Risk"
    else:
        return "🔴 High Risk"


# ─────────────────────────────────────────────
# Base Map Creator
# ─────────────────────────────────────────────

def create_base_map(lat, lon, zoom=13):
    m = folium.Map(
        location=[lat, lon],
        zoom_start=zoom,
        tiles="cartodbpositron",
    )
    return m


# ─────────────────────────────────────────────
# Bus Route Risk Map
# ─────────────────────────────────────────────

def bus_route_map(bus_no):
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    routes = pd.read_csv(os.path.join(base_dir, "data", "bus_routes.csv"))
    env = pd.read_csv(os.path.join(base_dir, "data", "bus_stop_environment.csv"))

    route = routes[routes["bus_no"] == bus_no].copy()
    route = route.merge(env, on="stop_name")
    route["risk_score"] = route.apply(calculate_risk, axis=1)
    route = route.sort_values("sequence").reset_index(drop=True)

    m = create_base_map(route.iloc[0]["lat"], route.iloc[0]["lon"])

    # Draw route segments
    for i in range(len(route) - 1):
        start = (route.iloc[i]["lat"], route.iloc[i]["lon"])
        end = (route.iloc[i + 1]["lat"], route.iloc[i + 1]["lon"])
        score = route.iloc[i]["risk_score"]
        color = risk_color(score)

        folium.PolyLine(
            locations=[start, end],
            color=color,
            weight=7,
            opacity=0.85,
            tooltip=f"{route.iloc[i]['stop_name']} → {route.iloc[i+1]['stop_name']}",
        ).add_to(m)

    # Draw stop markers
    for _, row in route.iterrows():
        score = row["risk_score"]
        color = risk_color(score)
        folium.CircleMarker(
            location=(row["lat"], row["lon"]),
            radius=8,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.9,
            popup=folium.Popup(
                f"<b>{row['stop_name']}</b><br>"
                f"Risk Score: {score}<br>"
                f"Status: {risk_label(score)}<br>"
                f"Lighting: {row['lighting']} lux<br>"
                f"Crowd: {row['crowd_density']}",
                max_width=200,
            ),
        ).add_to(m)

    return m, route


# ─────────────────────────────────────────────
# Taxi Map
# ─────────────────────────────────────────────

def taxi_map(lat, lon, risk_zones=None):
    m = create_base_map(lat, lon, zoom=14)

    # Taxi marker
    folium.Marker(
        location=[lat, lon],
        popup="🚕 Taxi Location",
        icon=folium.Icon(color="blue", icon="car", prefix="fa"),
    ).add_to(m)

    # Risk zones overlay
    if risk_zones:
        for zone in risk_zones:
            folium.Circle(
                location=zone["location"],
                radius=300,
                color=zone["color"],
                fill=True,
                fill_opacity=0.25,
                popup=zone.get("label", "Risk Zone"),
            ).add_to(m)

    return m


# ─────────────────────────────────────────────
# Metro Station Map
# ─────────────────────────────────────────────

def metro_map(lat, lon, station_name):
    m = create_base_map(lat, lon, zoom=15)

    folium.Marker(
        location=[lat, lon],
        popup=f"🚇 {station_name}",
        icon=folium.Icon(color="green", icon="train", prefix="fa"),
    ).add_to(m)

    folium.Circle(
        location=[lat, lon],
        radius=150,
        color="green",
        fill=True,
        fill_opacity=0.2,
    ).add_to(m)

    return m