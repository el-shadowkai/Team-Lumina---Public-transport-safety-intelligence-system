import json
import math

def haversine(lat1, lon1, lat2, lon2):

    R = 6371

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) \
        * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

    return R * c


def find_nearest_police_station(lat, lon):

    with open("data/police_stations.json") as f:
        stations = json.load(f)

    nearest = None
    min_dist = 9999

    for s in stations:

        dist = haversine(
            lat,
            lon,
            s["lat"],
            s["lon"]
        )

        if dist < min_dist:
            min_dist = dist
            nearest = s["name"]

    return nearest, round(min_dist,2)