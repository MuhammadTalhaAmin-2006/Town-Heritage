# Town Heritage - draws the Walled City map, routes, tooltips and animations
import math
import tkinter as tk
from places_data import PLACES, JUNCTIONS, ROADS, DATA_SOURCE, OSM_LINES, GRAPH, WALL, LANE_NODES, road_name, GALI
from theme import *


# Map Settings

LABELS = {
    "Delhi Gate": [12, 10, "w"], "Shahi Hammam": [10, -12, "w"], "Wazir Khan Mosque": [-6, -12, "se"],
    "Kashmiri Bazaar": [-10, 10, "ne"], "Sunehri Masjid": [-10, 12, "ne"], "Mochi Gate": [-12, 0, "e"],
    "Lohari Gate": [0, 14, "n"], "Bhati Gate": [-12, 0, "e"], "Taxali Gate": [-12, 0, "e"],
    "Fort Road Food Street": [-12, 6, "e"], "Badshahi Mosque": [-12, -6, "e"], "Roshnai Gate": [6, 14, "nw"],
    "Hazuri Bagh": [9, -9, "sw"], "Samadhi of Ranjit Singh": [-10, -12, "se"], "Gurdwara Dera Sahib": [6, -14, "sw"],
    "Lahore Fort": [12, 0, "w"], "Haveli Nau Nihal Singh": [12, 0, "w"], "Data Darbar": [-12, 4, "e"],
    "Kashmiri Gate": [12, 0, "w"], "Akbari Gate": [12, 0, "w"],
}


# Work out how to fit all lat/lon points into the map canvas
def make_projection(width, height):
    lats = []
    lons = []
    for p in PLACES.values():
        lats.append(p["lat"])
        lons.append(p["lon"])
    mid_lat = math.radians((min(lats) + max(lats)) / 2)
    x_span = (max(lons) - min(lons)) * math.cos(mid_lat)
    y_span = max(lats) - min(lats)
    scale = min((width - 230) / x_span, (height - 190) / y_span)
    left = (width - x_span * scale) / 2 - 10
    top = (height - y_span * scale) / 2 + 40
    return {"min_lon": min(lons), "max_lat": max(lats), "cos": math.cos(mid_lat), "scale": scale, "left": left, "top": top}


# Convert lat/lon into canvas pixel coordinates
def to_xy(proj, lat, lon):
    x = proj["left"] + (lon - proj["min_lon"]) * proj["cos"] * proj["scale"]
    y = proj["top"] + (proj["max_lat"] - lat) * proj["scale"]
    return [x, y]


# Map View
class MapView:
    # Create the canvas, the info card and work out where every node sits on the map
    def __init__(self, parent, width, height, on_click):
        self.width = width
        self.height = height
        self.on_click = on_click
        self.proj = make_projection(width, height)
        self.pos = {}
        for name in PLACES:
            self.pos[name] = to_xy(self.proj, PLACES[name]["lat"], PLACES[name]["lon"])
        for name in JUNCTIONS:
            self.pos[name] = to_xy(self.proj, JUNCTIONS[name]["lat"], JUNCTIONS[name]["lon"])
        for name in LANE_NODES:
            lat, lon = LANE_NODES[name]
            self.pos[name] = to_xy(self.proj, lat, lon)
        self.jobs = []
        self.canvas = tk.Canvas(parent, width=width, height=height, bg=PAPER, highlightthickness=1, highlightbackground=BORDER)
        self.build_card()
        self.draw_base()

    # Cancel any animation that is still running
    def stop_animation(self):
        for job in self.jobs:
            self.canvas.after_cancel(job)
        self.jobs = []

    # Run a function after some milliseconds and remember it so it can be cancelled
    def later(self, ms, func):
        self.jobs.append(self.canvas.after(ms, func))

    # Draw the plain map: grid, wall, galis, roads, chowks, places, compass and legend
    def draw_base(self):
        self.stop_animation()
        c = self.canvas
        c.delete("all")
        for i in range(0, self.width, 40):
            c.create_line(i, 0, i, self.height, fill="#f1e7d6")
        for i in range(0, self.height, 40):
            c.create_line(0, i, self.width, i, fill="#f1e7d6")

        wall = []
        for name in WALL:
            wall = wall + self.pos[name]
        c.create_polygon(wall, fill="#efe2c8", outline="#b49a74", width=3, dash=(7, 4), smooth=True)

        self.draw_lanes()
        self.draw_roads()

        for name in JUNCTIONS:
            x, y = self.pos[name]
            c.create_oval(x - 4, y - 4, x + 4, y + 4, fill="white", outline="#a8957a", width=2)
            if not name.startswith("Circular"):
                c.create_text(x, y + 7, text=name, anchor="n", font=("Segoe UI", 7), fill="#8a7458")
        for name in PLACES:
            self.draw_place(name)

        c.create_text(16, 14, text="ANDROON LAHORE", anchor="nw", font=("Georgia", 12, "bold"), fill=MAROON)
        c.create_text(16, 34, text="Walled City heritage map", anchor="nw", font=("Segoe UI", 8), fill=MUTED)
        if DATA_SOURCE.startswith("OpenStreetMap"):
            credit = "Map data © OpenStreetMap contributors"
        else:
            credit = "Approximate positions - run build_dataset.py for OSM data"
        c.create_text(16, 50, text=credit, anchor="nw", font=("Segoe UI", 7, "italic"), fill=MUTED)
        self.draw_compass(self.width - 40, 46)
        self.draw_legend()
        c.create_window(self.width - 12, self.height - 12, window=self.card, anchor="se")

    # Line coordinates for all galis (OSM streets or built-in galis)
    def lane_lines(self):
        lines = []
        if len(OSM_LINES) > 0:
            for line in OSM_LINES:
                if isinstance(line, dict):
                    line = line["points"]
                points = []
                for lon, lat in line:
                    points = points + to_xy(self.proj, lat, lon)
                lines.append(points)
        for a in GRAPH:
            for b in GRAPH[a]:
                if a < b and road_name(a, b) == GALI and (len(OSM_LINES) == 0 or a in PLACES or b in PLACES):
                    lines.append(self.pos[a] + self.pos[b])
        return lines

    # Draw galis as thin double lines
    def draw_lanes(self):
        c = self.canvas
        lines = self.lane_lines()
        for points in lines:
            c.create_line(points, fill="#d8c7a6", width=5, capstyle="round", joinstyle="round")
        for points in lines:
            c.create_line(points, fill="#fbf5e9", width=3, capstyle="round", joinstyle="round")

    # Draw the named roads as wider double lines with their names
    def draw_roads(self):
        c = self.canvas
        for name, stops in ROADS:
            points = []
            for stop in stops:
                points = points + self.pos[stop]
            c.create_line(points, fill="#c9b694", width=9, capstyle="round", joinstyle="round")
        for name, stops in ROADS:
            points = []
            for stop in stops:
                points = points + self.pos[stop]
            c.create_line(points, fill="#fffaf0", width=6, capstyle="round", joinstyle="round")
        for name, stops in ROADS:
            self.draw_road_name(name, stops)

    # Write a road's name along its longest straight part
    def draw_road_name(self, name, stops):
        best = 0
        a = stops[0]
        b = stops[1]
        for i in range(len(stops) - 1):
            x1, y1 = self.pos[stops[i]]
            x2, y2 = self.pos[stops[i + 1]]
            length = math.hypot(x2 - x1, y2 - y1)
            if length > best:
                best = length
                a = stops[i]
                b = stops[i + 1]
        x1, y1 = self.pos[a]
        x2, y2 = self.pos[b]
        if best < 60:
            return
        angle = -math.degrees(math.atan2(y2 - y1, x2 - x1))
        if angle > 90:
            angle = angle - 180
        if angle < -90:
            angle = angle + 180
        self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=name, angle=angle,
                                font=("Segoe UI", 7, "italic"), fill="#8a7458")

    # Small north arrow
    def draw_compass(self, x, y):
        c = self.canvas
        c.create_oval(x - 20, y - 20, x + 20, y + 20, fill="white", outline=BORDER, width=2)
        c.create_polygon(x, y - 16, x - 6, y, x + 6, y, fill=MAROON, outline="")
        c.create_polygon(x, y + 16, x - 6, y, x + 6, y, fill="#c9b79a", outline="")
        c.create_text(x, y - 28, text="N", font=("Segoe UI", 8, "bold"), fill=MAROON)

    # Legend box with the colour of each place type
    def draw_legend(self):
        c = self.canvas
        top = self.height - 82
        c.create_rectangle(12, top, 178, self.height - 12, fill="white", outline=BORDER)
        c.create_text(22, top + 12, text="LEGEND", anchor="w", font=("Segoe UI", 7, "bold"), fill=MUTED)
        i = 0
        for kind, color in TYPE_COLORS.items():
            y = top + 27 + i * 12
            c.create_oval(22, y - 4, 30, y + 4, fill=color, outline="")
            c.create_text(36, y, text=kind, anchor="w", font=("Segoe UI", 8), fill=INK)
            i = i + 1

    # Draw one place as a coloured dot with its name; clicking or hovering it works
    def draw_place(self, name, size=7, ring=None):
        c = self.canvas
        x, y = self.pos[name]
        if ring is not None:
            c.create_oval(x - size - 5, y - size - 5, x + size + 5, y + size + 5, outline=ring, width=3)
        dot = c.create_oval(x - size, y - size, x + size, y + size, fill=type_color(name), outline="white", width=2)
        dx, dy, anchor = LABELS[name]
        label = c.create_text(x + dx, y + dy, text=name, anchor=anchor, font=("Segoe UI", 8, "bold"), fill="#3b2f22")
        for item in [dot, label]:
            c.tag_bind(item, "<Button-1>", lambda e, n=name: self.on_click(n))
            c.tag_bind(item, "<Enter>", lambda e, n=name: self.show_tooltip(n))
            c.tag_bind(item, "<Leave>", lambda e: self.hide_tooltip())

    # Small dark tooltip next to a place (disabled so it never blocks the mouse)
    def show_tooltip(self, name):
        self.canvas.config(cursor="hand2")
        self.hide_tooltip()
        x, y = self.pos[name]
        p = PLACES[name]
        text = name + "\n" + stars(p["score"]) + "   " + str(p["visit"]) + " min visit"
        item = self.canvas.create_text(x + 14, y + 16, text=text, anchor="nw", font=("Segoe UI", 8), fill="white", tags="tip",
                                       state="disabled")
        box = self.canvas.bbox(item)
        back = self.canvas.create_rectangle(box[0] - 6, box[1] - 4, box[2] + 6, box[3] + 4, fill=SIDEBAR, outline="", tags="tip",
                                            state="disabled")
        self.canvas.tag_lower(back, item)

    # Remove the tooltip
    def hide_tooltip(self):
        self.canvas.config(cursor="")
        self.canvas.delete("tip")

    # Create the floating info card in the corner of the map
    def build_card(self):
        self.card = tk.Frame(self.canvas, bg=CARD, highlightbackground=BORDER, highlightthickness=1, width=290)
        self.card_strip = tk.Frame(self.card, bg=GOLD, height=5)
        self.card_strip.pack(fill="x")
        inner = tk.Frame(self.card, bg=CARD)
        inner.pack(fill="both", padx=10, pady=8)
        top = tk.Frame(inner, bg=CARD)
        top.pack(fill="x")
        self.card_name = tk.Label(top, text="", font=("Georgia", 11, "bold"), fg=INK, bg=CARD)
        self.card_name.pack(side="left")
        self.card_badge = badge(top, "", GOLD)
        self.card_badge.pack(side="right")
        self.card_info = tk.Label(inner, text="", font=SMALL, fg=INK, bg=CARD, justify="left", anchor="w", wraplength=270)
        self.card_info.pack(fill="x", pady=(4, 3))
        self.card_meta = tk.Label(inner, text="", font=("Segoe UI", 8), fg=MUTED, bg=CARD, anchor="w")
        self.card_meta.pack(fill="x")

    # Fill the info card with a place's details
    def show_card(self, name):
        p = PLACES[name]
        if p["open"] == 0 and p["close"] == 24:
            hours = "Open all day"
        else:
            hours = "Open " + str(p["open"]) + ":00-" + str(p["close"]) + ":00"
        self.card_strip.config(bg=type_color(name))
        self.card_name.config(text=name)
        self.card_badge.config(text=place_type(name), bg=type_color(name))
        self.card_info.config(text=p["info"])
        self.card_meta.config(text=hours + "   |   " + str(p["visit"]) + " min   |   " + stars(p["score"]))

    # Draw a route as one thick line through its nodes
    def draw_path(self, path, color, width=5, offset=0):
        points = []
        for name in path:
            points = points + [self.pos[name][0] + offset, self.pos[name][1] + offset]
        if len(points) >= 4:
            self.canvas.create_line(points, fill=color, width=width, capstyle="round", joinstyle="round")

    # Ring the given places (e.g. start and goal)
    def mark(self, names, ring=INK):
        for name in names:
            self.draw_place(name, 8, ring)

    # Highlight one place with gold rings
    def focus(self, name):
        self.draw_base()
        x, y = self.pos[name]
        self.canvas.create_oval(x - 22, y - 22, x + 22, y + 22, outline=GOLD, width=3)
        self.canvas.create_oval(x - 32, y - 32, x + 32, y + 32, outline=lighter(GOLD, 40), width=2)
        self.draw_place(name, 9, MAROON)

    # Numbered circle on a place (used for tour stops)
    def number(self, name, n, color):
        x, y = self.pos[name]
        self.canvas.create_oval(x - 10, y - 10, x + 10, y + 10, fill=color, outline="white", width=2)
        self.canvas.create_text(x, y, text=str(n), fill="white", font=("Segoe UI", 8, "bold"))

    # Show the search exploring nodes one by one, then draw the route piece by piece
    def animate_search(self, explored, path, color, on_done):
        self.draw_base()
        delay = 0
        step = max(4, min(110, 3500 // len(explored)))
        for i in range(len(explored)):
            self.later(delay, lambda n=explored[i], k=i + 1: self.explore_step(n, k))
            delay = delay + step
        path_step = max(30, min(160, 1500 // len(path)))
        for i in range(len(path) - 1):
            self.later(delay, lambda a=path[i], b=path[i + 1]: self.draw_path([a, b], color, 6))
            delay = delay + path_step
        self.later(delay, lambda: self.finish_search(path, color, on_done))

    # Mark one explored node (dot for galis, dashed circle and number for places)
    def explore_step(self, name, k):
        x, y = self.pos[name]
        if name in LANE_NODES:
            self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#9cc0f0", outline="")
        else:
            self.canvas.create_oval(x - 13, y - 13, x + 13, y + 13, outline="#7aa7e8", width=2, dash=(3, 2))
            self.canvas.create_text(x - 14, y - 14, text=str(k), font=("Segoe UI", 7, "bold"), fill=BLUE)

    # Ring start and goal and tell the page the animation is done
    def finish_search(self, path, color, on_done):
        self.mark([path[0], path[-1]], color)
        on_done()

    # Draw the tour leg by leg with stop numbers
    def animate_tour(self, order, legs, color, on_done):
        self.draw_base()
        delay = 0
        self.later(0, lambda: self.number(order[0], 1, color))
        for i in range(len(legs)):
            delay = delay + 300
            self.later(delay, lambda p=legs[i], n=order[i + 1], k=i + 2, prev=order[i]: self.tour_step(p, n, k, prev, color))
        self.later(delay + 100, on_done)

    # Draw one leg of the tour and number its stops
    def tour_step(self, path, name, k, prev, color):
        self.draw_path(path, color, 5)
        self.number(prev, k - 1, color)
        self.number(name, k, color)
