import folium


CITY_RISK_ZONES = [
    {"location": [11.0168, 76.9558], "color": "green",  "label": "🟢 Gandhipuram — Safe",      "risk": "safe"},
    {"location": [11.0250, 76.9800], "color": "orange", "label": "🟡 Peelamedu — Moderate",    "risk": "moderate"},
    {"location": [11.0150, 77.0000], "color": "red",    "label": "🔴 Singanallur — High Risk", "risk": "high"},
    {"location": [11.0020, 76.9600], "color": "green",  "label": "🟢 TownHall — Safe",         "risk": "safe"},
    {"location": [10.9980, 76.9550], "color": "red",    "label": "🔴 Ukkadam — High Risk",     "risk": "high"},
    {"location": [11.0800, 76.9950], "color": "green",  "label": "🟢 Saravanampatti — Safe",   "risk": "safe"},
    {"location": [10.9870, 76.9605], "color": "orange", "label": "🟡 Podanur — Moderate",      "risk": "moderate"},
    {"location": [11.0300, 77.0430], "color": "green",  "label": "🟢 Airport — Safe",          "risk": "safe"},
]


def add_risk_zones(map_object, zones=None):
    if zones is None:
        zones = CITY_RISK_ZONES

    for zone in zones:
        folium.Circle(
            location=zone["location"],
            radius=350,
            color=zone["color"],
            fill=True,
            fill_opacity=0.20,
            popup=folium.Popup(zone["label"], max_width=180),
            tooltip=zone["label"],
        ).add_to(map_object)

    return map_object