# Town Heritage - turns a route into turn-by-turn walking directions
import math
from places_data import location, road_name, get_neighbors, is_lane, GALI


# Qasim Imran (BSAI25054)
# Compass Direction
# Compass angle (0 = north, 90 = east) when walking from a to b
def heading(a, b):
    lat_a, lon_a = location(a)
    lat_b, lon_b = location(b)
    east = (lon_b - lon_a) * math.cos(math.radians(lat_a))
    north = lat_b - lat_a
    return math.degrees(math.atan2(east, north)) % 360


# Turn an angle into a word like north or south-east
def compass(angle):
    names = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"]
    return names[int((angle + 22.5) // 45) % 8]


# Left Or Right Turn
# Compare the old and new heading and say straight, keep left/right, turn left/right or U-turn
def turn_word(old_heading, new_heading):
    # change of direction from -180 to 180 degrees (positive = right)
    change = (new_heading - old_heading + 540) % 360 - 180
    if abs(change) < 30:
        return "Continue straight"
    if abs(change) > 150:
        return "Make a U-turn"
    if change > 0:
        side = "right"
    else:
        side = "left"
    if abs(change) < 60:
        return "Keep " + side
    return "Turn " + side


# Text for the next road, e.g. 'onto Fort Road' or 'into a gali'
def road_text(name):
    if name == GALI:
        return "into a gali"
    return "onto " + name


# ' at <place>' for named places, nothing for gali corners
def where(node):
    if is_lane(node):
        return ""
    return " at " + node


# Turn-By-Turn Directions
# Turn a route into simple walking steps; straight parts on the same road are joined
def directions(path):
    if path is None or len(path) < 2:
        return ["You are already there."]
    steps = []
    current_road = road_name(path[0], path[1])
    meters = get_neighbors(path[0])[path[1]]
    if current_road == GALI:
        start_text = "through the galis"
    else:
        start_text = "on " + current_road
    steps.append("Start at " + path[0] + " and head " + compass(heading(path[0], path[1])) + " " + start_text)
    for i in range(1, len(path) - 1):
        next_road = road_name(path[i], path[i + 1])
        turn = turn_word(heading(path[i - 1], path[i]), heading(path[i], path[i + 1]))
        same_road = next_road == current_road
        gali_change = next_road == GALI or current_road == GALI
        if (turn == "Continue straight" and (same_road or gali_change)) or (same_road and (next_road != GALI or turn.startswith("Keep"))):
            meters = meters + get_neighbors(path[i])[path[i + 1]]
            current_road = next_road
            continue
        if same_road:
            text = turn + " into the next gali"
        else:
            text = turn + " " + road_text(next_road)
        steps.append("After " + str(meters) + " m" + where(path[i]) + ": " + text)
        current_road = next_road
        meters = get_neighbors(path[i])[path[i + 1]]
    steps.append("After " + str(meters) + " m, arrive at " + path[-1])
    return steps


# List the roads used on a route, in order, without repeats
def roads_used(path):
    roads = []
    for i in range(len(path) - 1):
        name = road_name(path[i], path[i + 1])
        if name == GALI:
            name = "galis"
        if len(roads) == 0 or roads[-1] != name:
            roads.append(name)
    return roads
