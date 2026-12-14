# Town Heritage - the main app window: splash, sidebar, pages and buttons
import random
import time
import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from places_data import PLACES, GRAPH, DATA_SOURCE, ROADS, JUNCTIONS, is_lane
import route_search
from route_search import bfs, ucs, a_star, compare_search, route_distance
from tour_optimizer import compare_tours, random_order, tour_length
from planner import run_planner, time_text
from directions import directions, roads_used
from map_view import MapView
from theme import *


# App Settings
MAP_W = 650
MAP_H = 610
PANEL_W = 440
MUST_SEE = []
for name in sorted(PLACES):
    if PLACES[name]["score"] == 5:
        MUST_SEE.append(name)

PAGES = [["Dashboard", "⌂"], ["Route Finder", "➜"], ["Tour Planner", "✦"], ["AI Lab", "▤"], ["Places", "☰"], ["About", "ⓘ"]]


# Splash Screen
class Splash:
    # Small window with a logo and loading bar shown at start
    def __init__(self, root, on_done):
        self.root = root
        self.on_done = on_done
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.configure(bg=SIDEBAR)
        w, h = 440, 270
        x = (root.winfo_screenwidth() - w) // 2
        y = (root.winfo_screenheight() - h) // 2
        self.win.geometry(str(w) + "x" + str(h) + "+" + str(x) + "+" + str(y))
        logo = tk.Canvas(self.win, width=74, height=74, bg=SIDEBAR, highlightthickness=0)
        logo.pack(pady=(30, 8))
        logo.create_oval(4, 4, 70, 70, fill=MAROON, outline=GOLD, width=3)
        logo.create_text(37, 38, text="TH", font=("Georgia", 22, "bold"), fill="white")
        tk.Label(self.win, text="Town Heritage", font=("Georgia", 22, "bold"), fg="white", bg=SIDEBAR).pack()
        tk.Label(self.win, text="AI tour planner for Androon Lahore", font=("Segoe UI", 10), fg=GOLD, bg=SIDEBAR).pack()
        self.bar = ttk.Progressbar(self.win, length=300, mode="determinate", style="Gold.Horizontal.TProgressbar")
        self.bar.pack(pady=(24, 6))
        self.message = tk.Label(self.win, text="Starting...", font=("Segoe UI", 8), fg="#c9b79a", bg=SIDEBAR)
        self.message.pack()
        self.steps = ["Loading heritage places...", "Building the street graph...", "Warming up A* search...",
                      "Preparing tour optimizer...", "Ready!"]
        self.step = 0
        self.win.after(150, self.next_step)

    # Move the splash progress bar one step
    def next_step(self):
        if self.step < len(self.steps):
            self.message.config(text=self.steps[self.step])
            self.bar["value"] = (self.step + 1) * 20
            self.step = self.step + 1
            self.win.after(320, self.next_step)
        else:
            self.close()

    # Close the splash and show the main window
    def close(self):
        if self.win.winfo_exists():
            self.win.destroy()
            self.on_done()


# Main App
class TownHeritageApp:
    # Build the whole window and all pages
    def __init__(self, root):
        self.root = root
        self.root.title("Town Heritage - AI Tour Planner for Androon Lahore")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self.names = sorted(PLACES.keys())
        self.tour_vars = {}
        self.pages = {}
        self.nav_items = {}
        self.current = None
        setup_style()

        self.build_sidebar()
        main = tk.Frame(root, bg=BG)
        main.pack(side="left", fill="both", expand=True)
        self.build_topbar(main)
        self.build_statusbar(main)
        body = tk.Frame(main, bg=BG)
        body.pack(fill="both", expand=True)
        map_w, map_h = self.fit_to_screen()
        self.panel = tk.Frame(body, bg=BG, width=PANEL_W, height=map_h + 8)
        self.panel.pack(side="left", fill="y", padx=(6, 0), pady=(6, 0))
        self.panel.pack_propagate(False)
        self.map = MapView(body, map_w, map_h, self.select_place)
        self.map.canvas.pack(side="left", padx=12, pady=(10, 6))

        self.build_dashboard()
        self.build_route_page()
        self.build_tour_page()
        self.build_lab_page()
        self.build_places_page()
        self.build_about_page()

        self.map.show_card("Wazir Khan Mosque")
        self.show_page("Dashboard")
        self.tick_clock()

    # Layout
    # Shrink the map if the screen is small so the whole window fits
    def fit_to_screen(self):
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        map_w = min(MAP_W, screen_w - 205 - PANEL_W - 50)
        map_h = min(MAP_H, screen_h - 54 - 26 - 16 - 90)
        map_w = max(map_w, 420)
        map_h = max(map_h, 470)
        window_w = 205 + PANEL_W + map_w + 30
        x = max(0, (screen_w - window_w) // 2)
        self.root.geometry("+" + str(x) + "+0")
        return map_w, map_h

    # Dark menu on the left with the logo and page buttons
    def build_sidebar(self):
        bar = tk.Frame(self.root, bg=SIDEBAR, width=205)
        bar.pack(side="left", fill="y")
        bar.pack_propagate(False)
        logo = tk.Frame(bar, bg=SIDEBAR)
        logo.pack(fill="x", padx=12, pady=(18, 22))
        icon = tk.Canvas(logo, width=40, height=40, bg=SIDEBAR, highlightthickness=0)
        icon.pack(side="left")
        icon.create_oval(2, 2, 38, 38, fill=MAROON, outline=GOLD, width=2)
        icon.create_text(20, 21, text="TH", font=("Georgia", 12, "bold"), fill="white")
        text = tk.Frame(logo, bg=SIDEBAR)
        text.pack(side="left", padx=8)
        tk.Label(text, text="Town Heritage", font=("Georgia", 11, "bold"), fg="white", bg=SIDEBAR).pack(anchor="w")
        tk.Label(text, text="Androon Lahore", font=("Segoe UI", 8), fg=GOLD, bg=SIDEBAR).pack(anchor="w")

        tk.Label(bar, text="MENU", font=("Segoe UI", 7, "bold"), fg="#8f7470", bg=SIDEBAR).pack(anchor="w", padx=18, pady=(0, 6))
        for page, icon_text in PAGES:
            item = tk.Frame(bar, bg=SIDEBAR, cursor="hand2")
            item.pack(fill="x", pady=1)
            strip = tk.Frame(item, bg=SIDEBAR, width=4)
            strip.pack(side="left", fill="y")
            label = tk.Label(item, text=icon_text + "    " + page, font=("Segoe UI", 10), fg="#e8d8d3", bg=SIDEBAR,
                             anchor="w", padx=14, pady=9)
            label.pack(side="left", fill="x", expand=True)
            self.nav_items[page] = [item, strip, label]
            for widget in [item, label]:
                widget.bind("<Button-1>", lambda e, p=page: self.show_page(p))
                widget.bind("<Enter>", lambda e, p=page: self.nav_hover(p, True))
                widget.bind("<Leave>", lambda e, p=page: self.nav_hover(p, False))

        bottom = tk.Frame(bar, bg=SIDEBAR)
        bottom.pack(side="bottom", fill="x", padx=16, pady=14)
        tk.Frame(bottom, bg="#4a2a30", height=1).pack(fill="x", pady=(0, 10))
        tk.Label(bottom, text="AI Project  •  Fall 2026", font=("Segoe UI", 8), fg="#a88f8a", bg=SIDEBAR).pack(anchor="w")
        tk.Label(bottom, text="Search  •  Local Search  •  CSP", font=("Segoe UI", 7), fg="#8f7470", bg=SIDEBAR).pack(anchor="w")

    # Highlight a menu item when the mouse is over it
    def nav_hover(self, page, inside):
        if page == self.current:
            return
        item, strip, label = self.nav_items[page]
        color = SIDEBAR_HOVER if inside else SIDEBAR
        for widget in [item, strip, label]:
            widget.config(bg=color)

    # White bar with page title, search box and clock
    def build_topbar(self, parent):
        bar = tk.Frame(parent, bg="white", height=54, highlightbackground=BORDER, highlightthickness=1)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        left = tk.Frame(bar, bg="white")
        left.pack(side="left", padx=18)
        self.top_title = tk.Label(left, text="", font=("Georgia", 15, "bold"), fg=INK, bg="white")
        self.top_title.pack(anchor="w", pady=(7, 0))
        self.top_path = tk.Label(left, text="", font=("Segoe UI", 8), fg=MUTED, bg="white")
        self.top_path.pack(anchor="w")

        self.clock = tk.Label(bar, text="", font=("Segoe UI", 9), fg=MUTED, bg="white")
        self.clock.pack(side="right", padx=18)
        search = tk.Frame(bar, bg="#f6f0e6", highlightbackground=BORDER, highlightthickness=1)
        search.pack(side="right", pady=11)
        tk.Label(search, text="⌕", font=("Segoe UI", 12), fg=MUTED, bg="#f6f0e6").pack(side="left", padx=(8, 2))
        self.search_box = tk.Entry(search, font=TEXT, width=26, relief="flat", bg="#f6f0e6", fg=MUTED)
        self.search_box.pack(side="left", ipady=4, padx=(0, 8))
        self.search_box.insert(0, "Search a place...")
        self.search_box.bind("<FocusIn>", self.clear_search_hint)
        self.search_box.bind("<Return>", self.search_place)

    # Dark bar at the bottom that shows what the app just did
    def build_statusbar(self, parent):
        bar = tk.Frame(parent, bg=SIDEBAR, height=26)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)
        tk.Label(bar, text="●", font=("Segoe UI", 8), fg="#6fcf73", bg=SIDEBAR).pack(side="left", padx=(12, 4))
        self.status = tk.Label(bar, text="Ready", font=("Segoe UI", 8), fg="#e8d8d3", bg=SIDEBAR)
        self.status.pack(side="left")
        pieces = 0
        for a in GRAPH:
            pieces = pieces + len(GRAPH[a])
        tk.Label(bar, text=str(len(PLACES)) + " places  •  " + str(pieces // 2) + " street pieces  •  Data: " + DATA_SOURCE,
                 font=("Segoe UI", 8), fg="#a88f8a", bg=SIDEBAR).pack(side="right", padx=12)

    # Create an empty page; all pages sit on top of each other
    def new_page(self, name):
        page = tk.Frame(self.panel, bg=BG)
        page.place(x=0, y=0, relwidth=1, relheight=1)
        self.pages[name] = page
        return page

    # Bring a page to the front and highlight its menu item
    def show_page(self, name):
        if self.current is not None:
            item, strip, label = self.nav_items[self.current]
            for widget in [item, strip, label]:
                widget.config(bg=SIDEBAR)
            label.config(fg="#e8d8d3", font=("Segoe UI", 10))
        self.current = name
        item, strip, label = self.nav_items[name]
        item.config(bg=SIDEBAR_ACTIVE)
        label.config(bg=SIDEBAR_ACTIVE, fg="white", font=("Segoe UI", 10, "bold"))
        strip.config(bg=GOLD)
        self.pages[name].tkraise()
        self.top_title.config(text=name)
        self.top_path.config(text="Town Heritage  /  " + name)
        self.set_status("Opened " + name)

    # Show a message in the status bar
    def set_status(self, text):
        self.status.config(text=text)

    # Update the clock every 30 seconds
    def tick_clock(self):
        self.clock.config(text=time.strftime("%a %d %b  •  %I:%M %p"))
        self.root.after(30000, self.tick_clock)

    # Remove the grey hint text when the search box is clicked
    def clear_search_hint(self, event):
        if self.search_box.get() == "Search a place...":
            self.search_box.delete(0, "end")
            self.search_box.config(fg=INK)

    # Find the first place whose name contains the search text and show it on the map
    def search_place(self, event=None):
        text = self.search_box.get().strip().lower()
        for name in self.names:
            if text != "" and text in name.lower():
                self.select_place(name)
                self.map.focus(name)
                self.set_status("Found: " + name)
                return
        self.set_status("No place found for '" + text + "'")

    # Show a place's info card
    def select_place(self, name):
        self.map.show_card(name)
        self.set_status("Selected: " + name)

    # Write coloured text parts into a text box
    def write(self, box, parts):
        box.config(state="normal")
        box.delete("1.0", "end")
        for text, tag in parts:
            box.insert("end", text, tag)
        box.config(state="disabled")

    # Dashboard Page
    # Dashboard page: stats, quick buttons and must-see places
    def build_dashboard(self):
        page = self.new_page("Dashboard")
        page_header(page, "Assalam-o-Alaikum!", "Plan a smart walk through the Walled City of Lahore.")

        gates = 0
        total_score = 0
        for name in PLACES:
            total_score = total_score + PLACES[name]["score"]
            if place_type(name) == "Gate":
                gates = gates + 1
        streets = 0
        for a in GRAPH:
            streets = streets + len(GRAPH[a])
        tiles = tk.Frame(page, bg=BG)
        tiles.pack(fill="x", padx=16)
        data = [["Heritage places", str(len(PLACES)), MAROON], ["City gates", str(gates), "#8d6e63"],
                ["Road segments", str(streets // 2), BLUE], ["Average rating", str(round(total_score / len(PLACES), 1)) + " ★", GOLD]]
        for i in range(4):
            tile, value = stat_tile(tiles, data[i][0], data[i][1], data[i][2])
            tile.grid(row=i // 2, column=i % 2, sticky="nsew", padx=(0 if i % 2 == 0 else 5, 5 if i % 2 == 0 else 0), pady=4)
        tiles.grid_columnconfigure(0, weight=1)
        tiles.grid_columnconfigure(1, weight=1)

        section_label(page, "Quick actions", BG).pack(anchor="w", padx=16, pady=(12, 4))
        actions = tk.Frame(page, bg=BG)
        actions.pack(fill="x", padx=16)
        make_button(actions, "➜  Find a Route", MAROON, lambda: self.show_page("Route Finder"), width=13).pack(side="left", padx=(0, 6))
        make_button(actions, "✦  Plan a Tour", GOLD, lambda: self.show_page("Tour Planner"), width=13).pack(side="left", padx=(0, 6))
        make_button(actions, "▤  AI Lab", BLUE, lambda: self.show_page("AI Lab"), width=10).pack(side="left")

        section_label(page, "Must-see places", BG).pack(anchor="w", padx=16, pady=(14, 4))
        card = make_card(page)
        card.pack(fill="x", padx=16)
        for i in range(len(MUST_SEE)):
            name = MUST_SEE[i]
            row = tk.Frame(card, bg=CARD)
            row.pack(fill="x", padx=12, pady=6)
            tk.Label(row, text="●", fg=type_color(name), bg=CARD, font=TEXT).pack(side="left")
            tk.Label(row, text=name, font=BOLD, fg=INK, bg=CARD).pack(side="left", padx=6)
            make_link(row, "View on map", lambda n=name: self.view_place(n)).pack(side="right")
            tk.Label(row, text=stars(PLACES[name]["score"]), font=SMALL, fg=GOLD, bg=CARD).pack(side="right", padx=10)
            if i < len(MUST_SEE) - 1:
                tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=12)

        tip = make_card(page, "#fbf1dc")
        tip.pack(fill="x", padx=16, pady=(14, 0))
        tk.Label(tip, text="How it works", font=BOLD, fg=MAROON, bg="#fbf1dc").pack(anchor="w", padx=12, pady=(8, 0))
        tk.Label(tip, text="The Walled City is a graph: places are nodes and streets are edges.\n"
                           "A* finds the shortest walk, local search orders your tour, and\n"
                           "the planner checks your time and opening hours.",
                 font=SMALL, fg=INK, bg="#fbf1dc", justify="left").pack(anchor="w", padx=12, pady=(2, 8))

    # Show a place's card and highlight it on the map
    def view_place(self, name):
        self.select_place(name)
        self.map.focus(name)

    # Route Finder Page
    # Route Finder page: From/To, method, buttons, tiles and result box
    def build_route_page(self):
        page = self.new_page("Route Finder")
        page_header(page, "Find the shortest walking route", "Pick two places and watch the AI search the map.")
        card = make_card(page)
        card.pack(fill="x", padx=16)
        form = tk.Frame(card, bg=CARD)
        form.pack(fill="x", padx=14, pady=10)
        tk.Label(form, text="From", font=BOLD, fg=INK, bg=CARD).grid(row=0, column=0, sticky="w", pady=3)
        self.from_box = ttk.Combobox(form, values=self.names, state="readonly", width=30)
        self.from_box.set("Delhi Gate")
        self.from_box.grid(row=0, column=1, sticky="w", padx=(12, 0), pady=3)
        tk.Label(form, text="To", font=BOLD, fg=INK, bg=CARD).grid(row=1, column=0, sticky="w", pady=3)
        self.to_box = ttk.Combobox(form, values=self.names, state="readonly", width=30)
        self.to_box.set("Badshahi Mosque")
        self.to_box.grid(row=1, column=1, sticky="w", padx=(12, 0), pady=3)
        tk.Label(form, text="Method", font=BOLD, fg=INK, bg=CARD).grid(row=2, column=0, sticky="w", pady=(8, 2))
        self.method = tk.StringVar(value="A*")
        pills = tk.Frame(form, bg=CARD)
        pills.grid(row=2, column=1, sticky="w", padx=(12, 0), pady=(8, 2))
        colors = {"BFS": ORANGE, "UCS": BLUE, "A*": GREEN}
        for m in ["BFS", "UCS", "A*"]:
            tk.Radiobutton(pills, text=m, variable=self.method, value=m, indicatoron=0, width=7, pady=4, font=BOLD,
                           relief="flat", bd=0, bg="#efe3d0", fg=INK, selectcolor=colors[m], activebackground="#e6d6bd",
                           offrelief="flat", cursor="hand2").pack(side="left", padx=(0, 4))
        self.animate = tk.IntVar(value=1)
        tk.Checkbutton(form, text="Animate the search", variable=self.animate, bg=CARD, fg=INK, font=SMALL,
                       activebackground=CARD, selectcolor="white", bd=0, highlightthickness=0).grid(row=3, column=1, sticky="w", padx=(10, 0), pady=(4, 0))

        buttons = tk.Frame(page, bg=BG)
        buttons.pack(fill="x", padx=16, pady=10)
        make_button(buttons, "Find Route", MAROON, self.find_route).pack(side="left", padx=(0, 8))
        make_button(buttons, "Compare All 3", GOLD, self.compare_routes).pack(side="left")

        tiles = tk.Frame(page, bg=BG)
        tiles.pack(fill="x", padx=16)
        self.route_tiles = {}
        data = [["Distance", MAROON], ["Walk time", GOLD], ["Segments", BLUE], ["Explored", GREEN]]
        for i in range(4):
            tile, value = stat_tile(tiles, data[i][0], "-", data[i][1])
            tile.grid(row=0, column=i, sticky="nsew", padx=(0, 5 if i < 3 else 0))
            tiles.grid_columnconfigure(i, weight=1)
            self.route_tiles[data[i][0]] = value

        holder, self.route_text = make_textbox(page, 5)
        holder.pack(fill="both", expand=True, padx=16, pady=(10, 10))
        self.write(self.route_text, [["Your route will appear here\n\n", "title"],
                                     ["Choose From and To, then press Find Route.\nTurn on Animate to watch the AI explore.", "muted"]])

    # Fill the distance, walk time, segments and explored tiles
    def set_route_tiles(self, path, explored):
        meters = route_distance(path)
        self.route_tiles["Distance"].config(text=str(meters) + " m")
        self.route_tiles["Walk time"].config(text=str(round(meters / 75)) + " min")
        self.route_tiles["Segments"].config(text=str(len(path) - 1))
        self.route_tiles["Explored"].config(text=str(explored))

    # Run the chosen search, show it on the map (animated or not) and write the directions
    def find_route(self):
        start = self.from_box.get()
        goal = self.to_box.get()
        name = self.method.get()
        if start == goal:
            self.write(self.route_text, [["Oops!\n\n", "title"], ["Please choose two different places.", "warn"]])
            return
        if name == "BFS":
            path, explored = bfs(start, goal)
        elif name == "UCS":
            path, explored = ucs(start, goal)
        else:
            path, explored = a_star(start, goal)
        order = route_search.explored_order[:]
        colors = {"BFS": ORANGE, "UCS": BLUE, "A*": GREEN}
        if path is None:
            self.write(self.route_text, [["No route found\n\n", "title"], ["These two places are not connected in the street data.", "warn"]])
            return

        parts = [[name + " directions\n\n", "title"]]
        steps = directions(path)
        for i in range(len(steps)):
            parts.append([str(i + 1) + ".  ", "time"])
            parts.append([steps[i] + "\n", "place"])
        named = []
        for node in order:
            if not is_lane(node):
                named.append(node)
        parts.append(["\nPlaces explored: " + " → ".join(named) + "  (+" + str(len(order) - len(named)) + " gali corners)", "muted"])

        # runs when the map animation has finished: fill the tiles and the result text
        def done():
            self.set_route_tiles(path, explored)
            self.write(self.route_text, parts)
            self.set_status(name + " found a " + str(route_distance(path)) + " m route after exploring " + str(explored) + " places")

        if self.animate.get() == 1:
            self.set_status(name + " is exploring the map...")
            self.write(self.route_text, [[name + " is searching...\n\n", "title"], ["Blue dots show the gali corners it explores, and dashed circles show the places, in order.", "muted"]])
            self.map.animate_search(order, path, colors[name], done)
        else:
            self.map.draw_base()
            self.map.draw_path(path, colors[name], 6)
            self.map.mark([start, goal], colors[name])
            done()

    # Run BFS, UCS and A* together and compare distance, segments, nodes and time
    def compare_routes(self):
        start = self.from_box.get()
        goal = self.to_box.get()
        if start == goal:
            self.write(self.route_text, [["Oops!\n\n", "title"], ["Please choose two different places.", "warn"]])
            return
        results = compare_search(start, goal)
        self.map.draw_base()
        colors = {"BFS": ORANGE, "UCS": BLUE, "A*": GREEN}
        offsets = {"BFS": -4, "UCS": 0, "A*": 4}
        for r in results:
            self.map.draw_path(r["path"], colors[r["method"]], 4, offsets[r["method"]])
        self.map.mark([start, goal])
        self.set_route_tiles(results[2]["path"], results[2]["explored"])
        parts = [["BFS vs UCS vs A*\n\n", "title"], ["Method  Distance  Segments  Explored  Time\n", "muted"]]
        for r in results:
            parts.append([r["method"].ljust(8) + (str(r["distance"]) + " m").ljust(10) + str(r["stops"]).ljust(10) +
                          str(r["explored"]).ljust(10) + str(round(r["time_ms"], 2)) + " ms\n", "place"])
        parts.append(["\nOrange = BFS, Blue = UCS, Green = A*\n", "muted"])
        parts.append(["BFS gives the fewest road segments. UCS and A* give the shortest walk, "
                      "and A* explores fewer places thanks to its straight-line heuristic.", "good"])
        self.write(self.route_text, parts)
        self.set_status("Compared BFS, UCS and A* from " + start + " to " + goal)

    # Tour Planner Page
    # Tour Planner page: start, hours, place checkboxes and result box
    def build_tour_page(self):
        page = self.new_page("Tour Planner")
        tk.Label(page, text="Plan my heritage tour", font=TITLE, fg=MAROON, bg=BG).pack(anchor="w", padx=16, pady=(12, 6))
        card = make_card(page)
        card.pack(fill="x", padx=16)
        form = tk.Frame(card, bg=CARD)
        form.pack(fill="x", padx=12, pady=(8, 2))
        tk.Label(form, text="Start", font=BOLD, fg=INK, bg=CARD).grid(row=0, column=0, sticky="w")
        self.start_box = ttk.Combobox(form, values=self.names, state="readonly", width=24)
        self.start_box.set("Delhi Gate")
        self.start_box.grid(row=0, column=1, columnspan=3, sticky="w", padx=8, pady=2)
        tk.Label(form, text="Start hour", font=BOLD, fg=INK, bg=CARD).grid(row=1, column=0, sticky="w", pady=2)
        self.hour_box = ttk.Spinbox(form, from_=6, to=20, width=5)
        self.hour_box.set(10)
        self.hour_box.grid(row=1, column=1, sticky="w", padx=8)
        tk.Label(form, text="Hours I have", font=BOLD, fg=INK, bg=CARD).grid(row=1, column=2, sticky="w", padx=(10, 0))
        self.hours_box = ttk.Spinbox(form, from_=1, to=12, width=5)
        self.hours_box.set(4)
        self.hours_box.grid(row=1, column=3, sticky="w", padx=8)

        tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=12, pady=(4, 2))
        head = tk.Frame(card, bg=CARD)
        head.pack(fill="x", padx=12)
        tk.Label(head, text="Places I want to visit", font=BOLD, fg=MAROON, bg=CARD).pack(side="left")
        make_link(head, "None", lambda: self.tick_places([])).pack(side="right")
        make_link(head, "All", lambda: self.tick_places(self.names)).pack(side="right", padx=6)
        make_link(head, "Must-see", lambda: self.tick_places(MUST_SEE)).pack(side="right")
        boxes = tk.Frame(card, bg=CARD)
        boxes.pack(fill="x", padx=10, pady=(0, 6))
        default = ["Wazir Khan Mosque", "Shahi Hammam", "Sunehri Masjid", "Lahore Fort", "Badshahi Mosque", "Fort Road Food Street"]
        for i in range(len(self.names)):
            name = self.names[i]
            var = tk.IntVar(value=1 if name in default else 0)
            self.tour_vars[name] = var
            item = tk.Frame(boxes, bg=CARD)
            item.grid(row=i // 2, column=i % 2, sticky="w")
            tk.Label(item, text="●", fg=type_color(name), bg=CARD, font=SMALL).pack(side="left")
            tk.Checkbutton(item, text=name, variable=var, bg=CARD, fg=INK, font=SMALL, activebackground=CARD,
                           selectcolor="white", highlightthickness=0, bd=0, pady=0, cursor="hand2").pack(side="left")

        buttons = tk.Frame(page, bg=BG)
        buttons.pack(fill="x", padx=16, pady=7)
        make_button(buttons, "Plan My Tour", MAROON, self.plan_tour).pack(side="left", padx=(0, 8))
        make_button(buttons, "Clear Map", "#d9c7aa", self.clear_tour, fg=INK, width=10).pack(side="left")

        tiles = tk.Frame(page, bg=BG)
        tiles.pack(fill="x", padx=16)
        self.tour_tiles = {}
        data = [["Stops", MAROON], ["Walking", BLUE], ["Ends at", GOLD]]
        for i in range(3):
            tile, value = stat_tile(tiles, data[i][0], "-", data[i][1])
            tile.grid(row=0, column=i, sticky="nsew", padx=(0, 5 if i < 2 else 0))
            tiles.grid_columnconfigure(i, weight=1)
            self.tour_tiles[data[i][0]] = value

        holder, self.tour_text = make_textbox(page, 3)
        holder.pack(fill="both", expand=True, padx=16, pady=(8, 10))
        self.write(self.tour_text, [["Your itinerary will appear here\n", "title"],
                                    ["Tick places and press Plan My Tour.", "muted"]])

    # Tick only the given places
    def tick_places(self, names):
        for name in self.names:
            if name in names:
                self.tour_vars[name].set(1)
            else:
                self.tour_vars[name].set(0)

    # List of ticked places
    def chosen_places(self):
        chosen = []
        for name in self.names:
            if self.tour_vars[name].get() == 1:
                chosen.append(name)
        return chosen

    # Clear the map and the tour result
    def clear_tour(self):
        self.map.draw_base()
        for value in self.tour_tiles.values():
            value.config(text="-")
        self.write(self.tour_text, [["Your itinerary will appear here\n", "title"], ["Map cleared.", "muted"]])

    # Run the planner, draw the tour on the map and write the timed itinerary
    def plan_tour(self):
        start = self.start_box.get()
        wanted = self.chosen_places()
        if len(wanted) == 0:
            self.write(self.tour_text, [["Oops!\n", "title"], ["Please tick at least one place to visit.", "warn"]])
            return
        plan, problems, removed = run_planner(start, wanted, int(self.hour_box.get()), int(self.hours_box.get()))
        order = []
        for stop in plan:
            order.append(stop["place"])
        legs = []
        for i in range(len(order) - 1):
            path, explored = ucs(order[i], order[i + 1])
            if path is None:
                path = [order[i], order[i + 1]]
            legs.append(path)

        total_walk = 0
        parts = [["Your itinerary\n", "title"]]
        for i in range(len(plan)):
            s = plan[i]
            total_walk = total_walk + s["walk"]
            if s["walk"] > 0:
                parts.append(["      ↓ walk " + str(s["walk"]) + " min via " + " → ".join(roads_used(legs[i - 1])) + "\n", "muted"])
            if i > 0:
                wait = s["arrive"] - plan[i - 1]["leave"] - s["walk"]
                if wait > 0:
                    parts.append(["      wait " + str(wait) + " min, it opens at " + time_text(s["arrive"]) + "\n", "muted"])
            parts.append([" " + time_text(s["arrive"]) + "-" + time_text(s["leave"]) + "  ", "time"])
            parts.append([str(i + 1) + ". " + s["place"] + "\n", "place"])
        if len(removed) > 0:
            parts.append(["\nLeft out: " + ", ".join(removed) + "\n", "warn"])
        if len(problems) > 0:
            parts.append(["\nWarnings:\n  " + "\n  ".join(problems), "warn"])
        else:
            parts.append(["\n✔ All places are open at your visit time.", "good"])

        # runs when the map animation has finished: fill the tiles and the result text
        def done():
            self.tour_tiles["Stops"].config(text=str(len(plan)))
            self.tour_tiles["Walking"].config(text=str(total_walk) + " min")
            self.tour_tiles["Ends at"].config(text=time_text(plan[-1]["leave"]))
            self.write(self.tour_text, parts)
            self.set_status("Tour planned: " + str(len(plan)) + " stops, ends at " + time_text(plan[-1]["leave"]))

        self.set_status("Planning the best order...")
        self.map.animate_tour(order, legs, "#a31545", done)

    # AI Lab Page
    # AI Lab page: buttons, chart and results text
    def build_lab_page(self):
        page = self.new_page("AI Lab")
        page_header(page, "AI Lab", "Run experiments and compare the algorithms.")
        buttons = tk.Frame(page, bg=BG)
        buttons.pack(fill="x", padx=16, pady=(0, 8))
        make_button(buttons, "Test Route Search", MAROON, self.run_search_test, width=16).pack(side="left", padx=(0, 8))
        make_button(buttons, "Test Tour Order", GOLD, self.run_tour_test, width=16).pack(side="left")

        card = make_card(page)
        card.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        self.figure = Figure(figsize=(4.3, 3.1), dpi=92, facecolor=CARD)
        self.chart = FigureCanvasTkAgg(self.figure, master=card)
        self.chart.get_tk_widget().config(bg=CARD, highlightthickness=0, bd=0)
        self.chart.get_tk_widget().pack(padx=4, pady=(6, 0))
        self.lab_text = tk.Label(card, text="", bg=CARD, fg=INK, justify="left", font=("Consolas", 8), anchor="w")
        self.lab_text.pack(fill="x", padx=12, pady=(2, 8))
        self.empty_chart("Press a button above to run an experiment")

    # Show a message in place of the chart
    def empty_chart(self, message):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.text(0.5, 0.5, message, ha="center", va="center", color=MUTED, fontsize=10, transform=ax.transAxes)
        ax.axis("off")
        self.chart.draw()

    # Make a chart match the app colours
    def style_axes(self, ax, title, ylabel):
        ax.set_facecolor(CARD)
        ax.set_title(title, fontsize=10, color=MAROON, fontweight="bold")
        ax.set_ylabel(ylabel, fontsize=8, color=INK)
        ax.tick_params(labelsize=8, colors=INK)
        ax.grid(axis="y", color=BORDER, linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ["top", "right"]:
            ax.spines[side].set_visible(False)
        for side in ["left", "bottom"]:
            ax.spines[side].set_color(BORDER)

    # Bar chart with the value written on each bar
    def draw_bars(self, labels, values, colors, title, ylabel, unit):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        bars = ax.bar(labels, values, color=colors, width=0.6)
        for i in range(len(bars)):
            ax.text(bars[i].get_x() + bars[i].get_width() / 2, values[i], str(round(values[i], 1)) + unit,
                    ha="center", va="bottom", fontsize=8, color=INK)
        ax.set_ylim(0, max(values) * 1.2)
        self.style_axes(ax, title, ylabel)
        self.figure.tight_layout()
        self.chart.draw()

    # Run BFS, UCS and A* on all 380 routes and compare nodes, distance and time
    def run_search_test(self):
        self.set_status("Testing BFS, UCS and A* on every pair of places...")
        self.root.update()
        totals = {"BFS": [0, 0, 0], "UCS": [0, 0, 0], "A*": [0, 0, 0]}
        pairs = 0
        longer = 0
        for a in self.names:
            for b in self.names:
                if a != b:
                    pairs = pairs + 1
                    results = compare_search(a, b)
                    for r in results:
                        totals[r["method"]][0] = totals[r["method"]][0] + r["explored"]
                        totals[r["method"]][1] = totals[r["method"]][1] + r["distance"]
                        totals[r["method"]][2] = totals[r["method"]][2] + r["time_ms"]
                    if results[0]["distance"] > results[1]["distance"]:
                        longer = longer + 1
        explored = []
        for m in ["BFS", "UCS", "A*"]:
            explored.append(totals[m][0] / pairs)
        self.draw_bars(["BFS", "UCS", "A*"], explored, [ORANGE, BLUE, GREEN],
                       "Average places explored (" + str(pairs) + " routes)", "Places explored", "")
        saved = round((1 - explored[2] / explored[1]) * 100)
        text = "Method  Avg explored  Avg distance  Avg time\n"
        for m in ["BFS", "UCS", "A*"]:
            text = (text + m.ljust(8) + str(round(totals[m][0] / pairs, 1)).ljust(14) +
                    (str(round(totals[m][1] / pairs)) + " m").ljust(14) + str(round(totals[m][2] / pairs, 2)) + " ms\n")
        text = text + "\nA* explores " + str(saved) + "% fewer places than UCS, same best route.\n"
        text = text + "BFS gave a longer walk in " + str(longer) + " of " + str(pairs) + " routes."
        self.lab_text.config(text=text)
        self.set_status("Route search test finished on " + str(pairs) + " routes")

    # Compare Random, NN, Hill Climbing and SA on the ticked places
    def run_tour_test(self):
        start = self.start_box.get()
        places = self.chosen_places()
        if start not in places:
            places = [start] + places
        if len(places) < 4:
            self.lab_text.config(text="Tick at least 3 places on the Tour Planner page.")
            return
        self.set_status("Running each tour method 30 times...")
        self.root.update()
        results = compare_tours(start, places)
        total = 0
        for r in range(30):
            random.seed(100 + r)
            total = total + tour_length(random_order(start, places))
        results["Random"] = [total / 30, 0, 0]
        names = ["Random", "Nearest Neighbour", "Hill Climbing", "Simulated Annealing"]
        values = []
        for n in names:
            values.append(results[n][0])
        self.draw_bars(["Random", "Nearest\nNeighbour", "Hill\nClimbing", "Simulated\nAnnealing"], values,
                       ["#b9ab95", GOLD, BLUE, GREEN], str(len(places)) + " places, start: " + start, "Average tour length (m)", "")
        text = "Method               Average   Best      Time\n"
        for n in names[1:]:
            text = (text + n.ljust(21) + (str(round(results[n][0])) + " m").ljust(10) +
                    (str(round(results[n][1])) + " m").ljust(10) + str(round(results[n][2], 2)) + " ms\n")
        text = text + "Random order".ljust(21) + str(round(results["Random"][0])) + " m\n"
        text = text + "\nAI tour is " + str(round((1 - values[3] / values[0]) * 100)) + "% shorter than a random order."
        self.lab_text.config(text=text)
        self.set_status("Tour order test finished")

    # Places Page
    # Places page: search box, type filter and place cards
    def build_places_page(self):
        page = self.new_page("Places")
        page_header(page, "Heritage places", "Browse all places, filter by type, and add them to your tour.")
        bar = tk.Frame(page, bg=BG)
        bar.pack(fill="x", padx=16, pady=(0, 8))
        self.filter_text = tk.StringVar()
        entry = tk.Entry(bar, textvariable=self.filter_text, font=TEXT, relief="flat", bg="white", width=24,
                         highlightbackground=BORDER, highlightthickness=1)
        entry.pack(side="left", ipady=4)
        self.filter_type = ttk.Combobox(bar, values=["All types"] + list(TYPE_COLORS.keys()), state="readonly", width=15)
        self.filter_type.set("All types")
        self.filter_type.pack(side="left", padx=8)
        self.filter_text.trace_add("write", lambda *a: self.fill_places())
        self.filter_type.bind("<<ComboboxSelected>>", lambda e: self.fill_places())
        outer, self.places_list = scrollable_frame(page)
        outer.pack(fill="both", expand=True, padx=(16, 6), pady=(0, 10))
        self.fill_places()

    # Show the place cards that match the search and filter
    def fill_places(self):
        for child in self.places_list.winfo_children():
            child.destroy()
        text = self.filter_text.get().strip().lower()
        kind = self.filter_type.get()
        shown = 0
        for name in self.names:
            if text != "" and text not in name.lower():
                continue
            if kind != "All types" and place_type(name) != kind:
                continue
            shown = shown + 1
            p = PLACES[name]
            card = make_card(self.places_list)
            card.pack(fill="x", pady=4, padx=(0, 4))
            tk.Frame(card, bg=type_color(name), width=5).pack(side="left", fill="y")
            inner = tk.Frame(card, bg=CARD)
            inner.pack(side="left", fill="both", expand=True, padx=10, pady=7)
            top = tk.Frame(inner, bg=CARD)
            top.pack(fill="x")
            tk.Label(top, text=name, font=("Georgia", 10, "bold"), fg=INK, bg=CARD).pack(side="left")
            badge(top, place_type(name), type_color(name)).pack(side="right")
            tk.Label(inner, text=p["info"], font=SMALL, fg=INK, bg=CARD, wraplength=340, justify="left", anchor="w").pack(fill="x", pady=(2, 2))
            bottom = tk.Frame(inner, bg=CARD)
            bottom.pack(fill="x")
            tk.Label(bottom, text=stars(p["score"]) + "   " + str(p["visit"]) + " min", font=SMALL, fg=GOLD, bg=CARD).pack(side="left")
            make_link(bottom, "Add to tour", lambda n=name: self.add_to_tour(n)).pack(side="right")
            make_link(bottom, "Show on map", lambda n=name: self.view_place(n)).pack(side="right", padx=10)
        if shown == 0:
            tk.Label(self.places_list, text="No places match your search.", font=TEXT, fg=MUTED, bg=BG).pack(pady=20)

    # Tick a place on the Tour Planner page
    def add_to_tour(self, name):
        self.tour_vars[name].set(1)
        self.set_status(name + " added to your tour (" + str(len(self.chosen_places())) + " places ticked)")

    # About Page
    # About page: project, team, algorithms and dataset
    def build_about_page(self):
        page = self.new_page("About")
        page_header(page, "About Town Heritage", "Town Heritage turns the Walled City into a graph and uses AI search,\n"
                                                 "local search and constraint checks to plan the best heritage walk.")
        outer, body = scrollable_frame(page)
        outer.pack(fill="both", expand=True, padx=(0, 4), pady=(0, 8))
        section_label(body, "Team", BG).pack(anchor="w", padx=16, pady=(0, 4))
        team = make_card(body)
        team.pack(fill="x", padx=16)
        members = [["Qasim Imran", "BSAI25054", "Planner, turn-by-turn directions, app colours",
                    "planner.py, directions.py, theme.py, README, About page", GREEN],
                   ["Muhammad Hanzala", "BSAI25042", "Map data: places, road graph, OpenStreetMap",
                    "places_data.py, build_dataset.py, Places page", MAROON],
                   ["Talha Amin", "BSAI25048", "Route search: BFS, UCS, A*, map and animations",
                    "route_search.py, map_view.py, Route Finder", BLUE],
                   ["Syed Abdul Ghani", "BSAI25060", "Tour order: NN, Hill Climbing, SA, app layout",
                    "tour_optimizer.py, app layout, Dashboard, Tour Planner, AI Lab", GOLD]]
        for m in members:
            row = tk.Frame(team, bg=CARD)
            row.pack(fill="x", padx=12, pady=4)
            circle = tk.Canvas(row, width=26, height=26, bg=CARD, highlightthickness=0)
            circle.pack(side="left", anchor="n")
            circle.create_oval(2, 2, 24, 24, fill=m[4], outline="")
            circle.create_text(13, 13, text=m[0][0], fill="white", font=("Segoe UI", 9, "bold"))
            text = tk.Frame(row, bg=CARD)
            text.pack(side="left", fill="x", expand=True, padx=8)
            top = tk.Frame(text, bg=CARD)
            top.pack(fill="x")
            tk.Label(top, text=m[0], font=BOLD, fg=INK, bg=CARD).pack(side="left")
            tk.Label(top, text=m[1], font=("Consolas", 8), fg=MUTED, bg=CARD).pack(side="right")
            tk.Label(text, text=m[2], font=SMALL, fg=INK, bg=CARD, anchor="w").pack(fill="x")
            tk.Label(text, text=m[3], font=("Consolas", 7), fg=MUTED, bg=CARD, anchor="w", justify="left",
                     wraplength=330).pack(fill="x")

        section_label(body, "Algorithms", BG).pack(anchor="w", padx=16, pady=(10, 4))
        algos = make_card(body)
        algos.pack(fill="x", padx=16)
        lines = [["BFS", "fewest stops"], ["UCS / Dijkstra", "shortest walk"], ["A*", "shortest walk, explores less"],
                 ["Nearest Neighbour", "quick first tour"], ["Hill Climbing", "improves the tour order"],
                 ["Simulated Annealing", "escapes bad orders"], ["Constraint check", "time limit and opening hours"]]
        for name, what in lines:
            row = tk.Frame(algos, bg=CARD)
            row.pack(fill="x", padx=12, pady=1)
            tk.Label(row, text="•  " + name, font=BOLD, fg=MAROON, bg=CARD).pack(side="left")
            tk.Label(row, text=what, font=SMALL, fg=MUTED, bg=CARD).pack(side="right")
        section_label(body, "Dataset", BG).pack(anchor="w", padx=16, pady=(10, 4))
        data = make_card(body)
        data.pack(fill="x", padx=16)
        if DATA_SOURCE.startswith("OpenStreetMap"):
            text = ("Site positions and background streets from " + DATA_SOURCE + ", map data © OpenStreetMap "
                    "contributors (ODbL). The road network is the real OSM street network of the Walled City.")
        else:
            text = ("Road network: " + str(len(ROADS)) + " named roads, " + str(len(JUNCTIONS)) + " chowks and a web of galis (approximate). "
                    "Run build_dataset.py once with internet to get real site positions from OpenStreetMap.")
        tk.Label(data, text=text, font=SMALL, fg=INK, bg=CARD, justify="left", wraplength=380).pack(anchor="w", padx=12, pady=8)


# Start
root = tk.Tk()
root.withdraw()
app = TownHeritageApp(root)
splash = Splash(root, root.deiconify)
root.mainloop()
