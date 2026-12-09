# Town Heritage - heritage places of Androon Lahore and the walking road graph between them
import math
import json
import os
import random

WALK_FACTOR = 1.15
WALK_SPEED = 75
GALI = "gali"
LANE_STEP = 0.0007


# Places
PLACES = {
    "Delhi Gate": {
        "lat": 31.5816, "lon": 74.3268, "score": 4, "visit": 15, "open": 0, "close": 24,
        "info": "One of the 13 gates of the Walled City. The old road to Delhi started here."},
    "Shahi Hammam": {
        "lat": 31.5820, "lon": 74.3255, "score": 4, "visit": 30, "open": 9, "close": 17,
        "info": "A Mughal royal bathhouse built in 1635 by Wazir Khan, just inside Delhi Gate."},
    "Wazir Khan Mosque": {
        "lat": 31.5832, "lon": 74.3234, "score": 5, "visit": 40, "open": 6, "close": 20,
        "info": "Built 1634-1641 under Shah Jahan. Famous for its colourful kashi tile work."},
    "Kashmiri Bazaar": {
        "lat": 31.5826, "lon": 74.3210, "score": 3, "visit": 25, "open": 10, "close": 21,
        "info": "A busy old bazaar of the Walled City, full of small shops and narrow lanes."},
    "Sunehri Masjid": {
        "lat": 31.5817, "lon": 74.3194, "score": 4, "visit": 20, "open": 6, "close": 20,
        "info": "The Golden Mosque, built in 1753, known for its gilded domes."},
    "Mochi Gate": {
        "lat": 31.5765, "lon": 74.3215, "score": 3, "visit": 15, "open": 0, "close": 24,
        "info": "A gate of the Walled City. Mochi Bagh nearby is famous for political rallies."},
    "Lohari Gate": {
        "lat": 31.5745, "lon": 74.3115, "score": 3, "visit": 15, "open": 0, "close": 24,
        "info": "A gate of the Walled City, close to Anarkali. Its name comes from lohar (ironsmith)."},
    "Bhati Gate": {
        "lat": 31.5795, "lon": 74.3060, "score": 3, "visit": 15, "open": 0, "close": 24,
        "info": "A famous gate of the Walled City, known for its food and history."},
    "Taxali Gate": {
        "lat": 31.5840, "lon": 74.3062, "score": 3, "visit": 15, "open": 0, "close": 24,
        "info": "A gate on the western side of the Walled City, near the old royal mint (taksal)."},
    "Fort Road Food Street": {
        "lat": 31.5859, "lon": 74.3105, "score": 4, "visit": 45, "open": 12, "close": 24,
        "info": "A food street with rooftop restaurants and a view of Badshahi Mosque."},
    "Badshahi Mosque": {
        "lat": 31.5879, "lon": 74.3099, "score": 5, "visit": 45, "open": 7, "close": 20,
        "info": "Built by Emperor Aurangzeb and completed in 1673. One of the largest mosques in the world."},
    "Roshnai Gate": {
        "lat": 31.5882, "lon": 74.3117, "score": 3, "visit": 10, "open": 0, "close": 24,
        "info": "The Gate of Lights, between Lahore Fort and Badshahi Mosque."},
    "Hazuri Bagh": {
        "lat": 31.5886, "lon": 74.3123, "score": 3, "visit": 15, "open": 7, "close": 20,
        "info": "A garden between the Fort and Badshahi Mosque, with a marble baradari from 1818."},
    "Samadhi of Ranjit Singh": {
        "lat": 31.5893, "lon": 74.3110, "score": 4, "visit": 25, "open": 8, "close": 17,
        "info": "The funerary building of Maharaja Ranjit Singh, the Sikh ruler of Punjab."},
    "Gurdwara Dera Sahib": {
        "lat": 31.5897, "lon": 74.3124, "score": 3, "visit": 20, "open": 8, "close": 17,
        "info": "A Sikh gurdwara that marks the place where Guru Arjan Dev died in 1606."},
    "Lahore Fort": {
        "lat": 31.5880, "lon": 74.3150, "score": 5, "visit": 90, "open": 8, "close": 17,
        "info": "The Shahi Qila. A UNESCO World Heritage Site, rebuilt by Emperor Akbar."},
    "Haveli Nau Nihal Singh": {
        "lat": 31.5776, "lon": 74.3125, "score": 4, "visit": 30, "open": 9, "close": 17,
        "info": "A Sikh-era haveli from the 1830s, famous for its painted and decorated front."},
    "Data Darbar": {
        "lat": 31.5783, "lon": 74.3038, "score": 4, "visit": 30, "open": 0, "close": 24,
        "info": "The shrine of Ali Hujwiri (Data Ganj Bakhsh), one of the oldest Sufi shrines in South Asia."},
    "Kashmiri Gate": {
        "lat": 31.5866, "lon": 74.3195, "score": 3, "visit": 10, "open": 0, "close": 24,
        "info": "A gate on the northern side of the Walled City, facing the direction of Kashmir."},
    "Akbari Gate": {
        "lat": 31.5845, "lon": 74.3263, "score": 3, "visit": 10, "open": 0, "close": 24,
        "info": "A gate named after Emperor Akbar, near the old Akbari Mandi grain market."},
}


# Junctions (chowks and road corners, approximate positions)
JUNCTIONS = {
    "Rang Mahal Chowk": {"lat": 31.5806, "lon": 74.3168},
    "Masti Gate": {"lat": 31.5864, "lon": 74.3172},
    "Bhati Chowk": {"lat": 31.5803, "lon": 74.3098},
    "Mochi Chowk": {"lat": 31.5788, "lon": 74.3200},
    "Circular Road (south-west)": {"lat": 31.5752, "lon": 74.3080},
    "Circular Road (south-east)": {"lat": 31.5768, "lon": 74.3255},
}


# The City Wall (gates and corners in order around the Walled City)
WALL = ["Lahore Fort", "Gurdwara Dera Sahib", "Samadhi of Ranjit Singh", "Badshahi Mosque", "Taxali Gate", "Bhati Gate",
        "Lohari Gate", "Mochi Gate", "Delhi Gate", "Akbari Gate", "Kashmiri Gate"]


# Named Roads (each road is a list of places and junctions in order)
ROADS = [
    ["Shahi Guzargah", ["Delhi Gate", "Shahi Hammam", "Wazir Khan Mosque", "Kashmiri Bazaar", "Sunehri Masjid",
                        "Masti Gate", "Lahore Fort"]],
    ["Circular Road", ["Taxali Gate", "Bhati Gate", "Circular Road (south-west)", "Lohari Gate", "Mochi Gate",
                       "Circular Road (south-east)", "Delhi Gate", "Akbari Gate", "Kashmiri Gate", "Masti Gate"]],
    ["Fort Road", ["Taxali Gate", "Fort Road Food Street", "Roshnai Gate", "Lahore Fort"]],
    ["Hazuri Bagh Walk", ["Roshnai Gate", "Hazuri Bagh", "Badshahi Mosque"]],
    ["Gurdwara Road", ["Badshahi Mosque", "Samadhi of Ranjit Singh", "Gurdwara Dera Sahib", "Lahore Fort"]],
    ["Bhati Gate Bazaar", ["Bhati Gate", "Bhati Chowk", "Rang Mahal Chowk"]],
    ["Lohari Gate Bazaar", ["Lohari Gate", "Haveli Nau Nihal Singh", "Rang Mahal Chowk"]],
    ["Mochi Gate Bazaar", ["Mochi Gate", "Mochi Chowk", "Rang Mahal Chowk"]],
    ["Rang Mahal Road", ["Rang Mahal Chowk", "Sunehri Masjid"]],
    ["Akbari Bazaar", ["Akbari Gate", "Wazir Khan Mosque"]],
    ["Kashmiri Gate Road", ["Kashmiri Gate", "Kashmiri Bazaar"]],
    ["Shahi Mohalla Road", ["Bhati Chowk", "Fort Road Food Street"]],
    ["Data Darbar Road", ["Data Darbar", "Bhati Gate"]],
    ["Dabbi Bazaar", ["Mochi Chowk", "Kashmiri Bazaar"]],
]

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "heritage_data.json")
DATA_SOURCE = "Built-in estimate"
OSM_LINES = []
LANE_NODES = {}


# Muhammad Hanzala (BSAI25042)
# Return the dictionary of all heritage places
def load_places():
    return PLACES


# Return (lat, lon) of a place, a chowk or a gali corner
def location(node):
    if node in PLACES:
        return PLACES[node]["lat"], PLACES[node]["lon"]
    if node in JUNCTIONS:
        return JUNCTIONS[node]["lat"], JUNCTIONS[node]["lon"]
    return LANE_NODES[node]


# Haversine formula: straight-line distance in metres between two lat/lon points
def meters_between(lat1, lon1, lat2, lon2):
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    h = math.sin(d_lat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))


# Straight-line distance between two nodes (also used as the A* heuristic)
def straight_line(a, b):
    lat_a, lon_a = location(a)
    lat_b, lon_b = location(b)
    return meters_between(lat_a, lon_a, lat_b, lon_b)


# Ray casting test: True if a point is inside the Walled City wall
def inside_wall(lat, lon):
    inside = False
    j = len(WALL) - 1
    for i in range(len(WALL)):
        lat_i, lon_i = location(WALL[i])
        lat_j, lon_j = location(WALL[j])
        if (lat_i > lat) != (lat_j > lat):
            cross = lon_i + (lat - lat_i) * (lon_j - lon_i) / (lat_j - lat_i)
            if lon < cross:
                inside = not inside
        j = i
    return inside


# Add a two-way street between a and b; cost is rounded UP so it is never below the straight line
def add_street(graph, road_names, a, b, name, meters=None):
    if a == b or b in graph[a]:
        return
    if meters is None:
        meters = math.ceil(straight_line(a, b) * WALK_FACTOR)
    graph[a][b] = meters
    graph[b][a] = meters
    road_names[(a, b)] = name
    road_names[(b, a)] = name


# Find the closest gali corners to a node
def nearest_lanes(node, count):
    others = []
    for lane in LANE_NODES:
        others.append([straight_line(node, lane), lane])
    others.sort()
    return others[0:count]


# Fill the area inside the wall with a grid of small galis and join every place to them
def make_lanes(graph, road_names):
    rng = random.Random(7)
    lats = []
    lons = []
    for name in WALL:
        lat, lon = location(name)
        lats.append(lat)
        lons.append(lon)
    grid = {}
    rows = int((max(lats) - min(lats)) / LANE_STEP) + 1
    cols = int((max(lons) - min(lons)) / LANE_STEP) + 1
    for r in range(rows):
        for c in range(cols):
            lat = min(lats) + r * LANE_STEP + rng.uniform(-0.25, 0.25) * LANE_STEP
            lon = min(lons) + c * LANE_STEP + rng.uniform(-0.25, 0.25) * LANE_STEP
            if inside_wall(lat, lon):
                name = "Gali " + str(r) + "-" + str(c)
                LANE_NODES[name] = (lat, lon)
                graph[name] = {}
                grid[(r, c)] = name
    for (r, c), a in grid.items():
        for dr, dc, chance in [[0, 1, 0.85], [1, 0, 0.85], [1, 1, 0.15], [1, -1, 0.15]]:
            b = grid.get((r + dr, c + dc))
            if b is not None and rng.random() < chance:
                add_street(graph, road_names, a, b, GALI)
    for node in list(PLACES.keys()) + list(JUNCTIONS.keys()):
        for meters, lane in nearest_lanes(node, 2):
            if meters < 250:
                add_street(graph, road_names, node, lane, GALI)


# Build the built-in road graph: named roads first, then the galis
def build_graph():
    graph = {}
    road_names = {}
    for node in list(PLACES.keys()) + list(JUNCTIONS.keys()):
        graph[node] = {}
    for road, stops in ROADS:
        for i in range(len(stops) - 1):
            add_street(graph, road_names, stops[i], stops[i + 1], road)
    make_lanes(graph, road_names)
    return keep_reachable(graph), road_names


# Build the road graph from real OpenStreetMap streets (used when heritage_data.json exists)
def build_osm_graph():
    graph = {}
    road_names = {}
    for line in OSM_LINES:
        if isinstance(line, dict):
            name = line["name"]
            points = line["points"]
        else:
            name = ""
            points = line
        if name == "":
            name = GALI
        a = str(points[0][1]) + "," + str(points[0][0])
        b = str(points[-1][1]) + "," + str(points[-1][0])
        LANE_NODES[a] = (points[0][1], points[0][0])
        LANE_NODES[b] = (points[-1][1], points[-1][0])
        meters = 0
        for i in range(len(points) - 1):
            meters = meters + meters_between(points[i][1], points[i][0], points[i + 1][1], points[i + 1][0])
        for node in [a, b]:
            if node not in graph:
                graph[node] = {}
        if b not in graph[a] or meters < graph[a][b]:
            graph[a][b] = math.ceil(meters)
            graph[b][a] = math.ceil(meters)
            road_names[(a, b)] = name
            road_names[(b, a)] = name
    for name in PLACES:
        graph[name] = {}
        for meters, lane in nearest_lanes(name, 2):
            add_street(graph, road_names, name, lane, GALI)
    return keep_reachable(graph), road_names


# Keep only the nodes that can be reached from the places (drops broken street pieces)
def keep_reachable(graph):
    start = list(PLACES.keys())[0]
    seen = {start}
    queue = [start]
    while len(queue) > 0:
        current = queue.pop(0)
        for n in graph[current]:
            if n not in seen:
                seen.add(n)
                queue.append(n)
    small = {}
    for node in graph:
        if node in seen:
            small[node] = graph[node]
    return small


# Load site positions and streets from heritage_data.json if the file exists
def load_osm_data():
    global DATA_SOURCE, OSM_LINES
    if not os.path.exists(DATA_FILE):
        return
    file = open(DATA_FILE, encoding="utf-8")
    data = json.load(file)
    file.close()
    for name in data["sites"]:
        if name in PLACES:
            PLACES[name]["lat"] = data["sites"][name]["lat"]
            PLACES[name]["lon"] = data["sites"][name]["lon"]
    if "roads" in data:
        OSM_LINES = data["roads"]
    DATA_SOURCE = "OpenStreetMap (" + data["date"] + ")"


load_osm_data()
if len(OSM_LINES) > 0:
    ROADS = []
    JUNCTIONS = {}
    GRAPH, ROAD_NAMES = build_osm_graph()
else:
    GRAPH, ROAD_NAMES = build_graph()


# Return the neighbours of a node and the walking cost to each one
def get_neighbors(place):
    return GRAPH[place]


# Return the name of the road between two neighbouring nodes
def road_name(a, b):
    return ROAD_NAMES[(a, b)]


# True if the node is a gali corner (not a place or a chowk)
def is_lane(node):
    return node not in PLACES and node not in JUNCTIONS


# Return a short text card about a place
def place_info(place):
    p = PLACES[place]
    if p["open"] == 0 and p["close"] == 24:
        hours = "Open all day"
    else:
        hours = "Open " + str(p["open"]) + ":00 to " + str(p["close"]) + ":00"
    return (place + "\n\n" + p["info"] + "\n\n" + hours +
            "\nVisit time: " + str(p["visit"]) + " min" +
            "\nInterest: " + "★" * p["score"] + "☆" * (5 - p["score"]))


# True if every heritage place is in the road graph
def is_connected():
    for name in PLACES:
        if name not in GRAPH:
            return False
    return True
