# Town Heritage - downloads heritage sites and streets from OpenStreetMap into heritage_data.json
import json
import math
import time
import osmnx as ox
import networkx as nx
from places_data import PLACES, DATA_FILE

CENTER = (31.5830, 74.3160)
RADIUS = 1800
MAX_SHIFT = 600

HERITAGE_TAGS = {"historic": True, "heritage": True, "tourism": "attraction", "amenity": "place_of_worship"}

KEYWORDS = {
    "Lahore Fort": "Lahore Fort", "Badshahi Mosque": "Badshahi", "Wazir Khan Mosque": "Wazir Khan",
    "Shahi Hammam": "Hammam", "Sunehri Masjid": "Sunehri", "Hazuri Bagh": "Hazuri",
    "Samadhi of Ranjit Singh": "Ranjit Singh", "Gurdwara Dera Sahib": "Dera Sahib",
    "Haveli Nau Nihal Singh": "Nau Nihal", "Kashmiri Bazaar": "Kashmiri Bazaar",
    "Fort Road Food Street": "Food Street", "Data Darbar": "Data Darbar", "Delhi Gate": "Delhi Gate",
    "Roshnai Gate": "Roshnai", "Bhati Gate": "Bhati Gate", "Lohari Gate": "Lohari", "Mochi Gate": "Mochi",
    "Taxali Gate": "Taxali", "Kashmiri Gate": "Kashmiri Gate", "Akbari Gate": "Akbari Gate",
}


# Step 1: Download From OpenStreetMap
# Download the walking streets and heritage features around the Walled City
def download():
    print("Downloading walking streets of the Walled City...")
    streets = ox.graph_from_point(CENTER, dist=RADIUS, network_type="walk")
    biggest = max(nx.weakly_connected_components(streets), key=len)
    streets = streets.subgraph(biggest).copy()
    print("  streets graph:", len(streets.nodes), "points,", len(streets.edges), "street parts")
    print("Downloading heritage places...")
    features = ox.features_from_point(CENTER, tags=HERITAGE_TAGS, dist=RADIUS)
    print("  heritage features found:", len(features))
    return streets, features


# Step 2: Find Each Site In OSM
# Haversine distance in metres between two lat/lon points
def meters(lat1, lon1, lat2, lon2):
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    h = math.sin(d_lat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))


# Search the OSM features for a name that contains the keyword
def find_site(features, keyword):
    for column in ["name", "name:en"]:
        if column not in features.columns:
            continue
        for i in range(len(features)):
            value = features[column].iloc[i]
            if isinstance(value, str) and keyword.lower() in value.lower():
                point = features.geometry.iloc[i].representative_point()
                return point.y, point.x, value
    return None


# Find each of our 20 sites in OSM; keep our estimate if it is missing or too far away
def locate_sites(features):
    sites = {}
    for name in PLACES:
        found = find_site(features, KEYWORDS[name])
        if found is not None:
            shift = meters(PLACES[name]["lat"], PLACES[name]["lon"], found[0], found[1])
            if shift > MAX_SHIFT:
                print("  ignored far match for", name, "->", found[2], "(" + str(round(shift)) + " m away)")
                found = None
        if found is None:
            sites[name] = {"lat": PLACES[name]["lat"], "lon": PLACES[name]["lon"], "from_osm": False}
            print("  NOT FOUND in OSM, kept our estimate:", name)
        else:
            sites[name] = {"lat": round(found[0], 6), "lon": round(found[1], 6), "from_osm": True}
            print("  found:", name, "->", found[2])
    return sites


# Step 3: Real Streets For The Map
# Save every street piece (shape and name); the app builds its road graph from these
def road_lines(streets, sites):
    lats = []
    lons = []
    for name in sites:
        lats.append(sites[name]["lat"])
        lons.append(sites[name]["lon"])
    south = min(lats) - 0.002
    north = max(lats) + 0.002
    west = min(lons) - 0.002
    east = max(lons) + 0.002
    lines = []
    for u, v, info in streets.edges(data=True):
        if u > v:
            continue
        if "geometry" in info:
            points = list(info["geometry"].coords)
        else:
            points = [(streets.nodes[u]["x"], streets.nodes[u]["y"]), (streets.nodes[v]["x"], streets.nodes[v]["y"])]
        lon, lat = points[0]
        if lat < south or lat > north or lon < west or lon > east:
            continue
        line = []
        for lon, lat in points:
            line.append([round(lon, 5), round(lat, 5)])
        name = info.get("name", "")
        if isinstance(name, list):
            name = name[0]
        if not isinstance(name, str):
            name = ""
        lines.append({"name": name, "points": line})
    return lines


# Step 4: Save The Dataset
# Write the sites and the streets to heritage_data.json
def save(sites, roads):
    data = {"source": "OpenStreetMap contributors (ODbL)", "date": time.strftime("%Y-%m-%d"),
            "sites": sites, "roads": roads}
    file = open(DATA_FILE, "w", encoding="utf-8")
    json.dump(data, file)
    file.close()
    print("Saved", len(sites), "sites and", len(roads), "street pieces to", DATA_FILE)


if __name__ == "__main__":
    street_graph, heritage = download()
    print("Matching our", len(PLACES), "heritage sites...")
    site_data = locate_sites(heritage)
    print("Saving the real streets for the map and the route search...")
    roads = road_lines(street_graph, site_data)
    save(site_data, roads)
    print("Done! Now run main.py")
