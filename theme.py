# Town Heritage - colours, fonts and small reusable widgets for the app
import tkinter as tk
from tkinter import ttk


# Qasim Imran (BSAI25054)
# Colours
SIDEBAR = "#2a1317"
SIDEBAR_HOVER = "#3d1d23"
SIDEBAR_ACTIVE = "#8c2232"
MAROON = "#8c2232"
GOLD = "#d4a24c"
BG = "#f4ece0"
CARD = "#fffaf2"
BORDER = "#e4d2b6"
INK = "#33271d"
MUTED = "#8a7a60"
BLUE = "#2f6fd6"
GREEN = "#2e7d32"
ORANGE = "#e07b00"
PAPER = "#f6efe2"

TYPE_COLORS = {"Gate": "#8d6e63", "Religious site": GREEN, "Monument": MAROON, "Bazaar / Food": ORANGE}

TITLE = ("Georgia", 15, "bold")
SUBTITLE = ("Segoe UI", 9)
TEXT = ("Segoe UI", 9)
BOLD = ("Segoe UI", 9, "bold")
SMALL = ("Segoe UI", 8)
MONO = ("Consolas", 9)


# Helper Functions
# Type of a place from its name: gate, religious site, monument or bazaar
def place_type(name):
    if "Gate" in name:
        return "Gate"
    if "Mosque" in name or "Masjid" in name or "Gurdwara" in name or "Samadhi" in name or "Darbar" in name:
        return "Religious site"
    if name == "Lahore Fort" or "Bagh" in name or "Hammam" in name or "Haveli" in name:
        return "Monument"
    return "Bazaar / Food"


# Colour used on the map for this type of place
def type_color(name):
    return TYPE_COLORS[place_type(name)]


# Make a hex colour a little lighter (for hover effects)
def lighter(color, amount=28):
    r = min(255, int(color[1:3], 16) + amount)
    g = min(255, int(color[3:5], 16) + amount)
    b = min(255, int(color[5:7], 16) + amount)
    return "#" + format(r, "02x") + format(g, "02x") + format(b, "02x")


# Flat coloured button that gets lighter when the mouse is over it
def make_button(parent, text, color, command, fg="white", width=14):
    button = tk.Button(parent, text=text, command=command, bg=color, fg=fg, activebackground=lighter(color),
                       activeforeground=fg, font=BOLD, relief="flat", bd=0, width=width, pady=7, cursor="hand2")
    button.bind("<Enter>", lambda e: button.config(bg=lighter(color)))
    button.bind("<Leave>", lambda e: button.config(bg=color))
    return button


# Underlined text that works like a link
def make_link(parent, text, command, bg=CARD):
    link = tk.Label(parent, text=text, font=("Segoe UI", 8, "underline"), fg=MAROON, bg=bg, cursor="hand2")
    link.bind("<Button-1>", lambda e: command())
    return link


# Light card with a thin border
def make_card(parent, bg=CARD):
    return tk.Frame(parent, bg=bg, highlightbackground=BORDER, highlightcolor=BORDER, highlightthickness=1)


# Big title and small subtitle at the top of a page
def page_header(parent, title, subtitle):
    tk.Label(parent, text=title, font=TITLE, fg=MAROON, bg=BG).pack(anchor="w", padx=16, pady=(14, 0))
    tk.Label(parent, text=subtitle, font=SUBTITLE, fg=MUTED, bg=BG, justify="left").pack(anchor="w", padx=16, pady=(0, 10))


# Small grey capital label above a section
def section_label(parent, text, bg=CARD):
    return tk.Label(parent, text=text.upper(), font=("Segoe UI", 8, "bold"), fg=MUTED, bg=bg)


# Tile with a coloured stripe, a big number and a small title
def stat_tile(parent, title, value, color):
    tile = make_card(parent)
    tk.Frame(tile, bg=color, width=4).pack(side="left", fill="y")
    inner = tk.Frame(tile, bg=CARD)
    inner.pack(side="left", fill="both", expand=True, padx=10, pady=7)
    value_label = tk.Label(inner, text=value, font=("Georgia", 15, "bold"), fg=color, bg=CARD, anchor="w")
    value_label.pack(fill="x")
    tk.Label(inner, text=title, font=SMALL, fg=MUTED, bg=CARD, anchor="w").pack(fill="x")
    return tile, value_label


# Small coloured label like 'Gate' or 'Monument'
def badge(parent, text, color, bg=None):
    return tk.Label(parent, text=text, font=("Segoe UI", 7, "bold"), fg="white", bg=color, padx=6, pady=1)


# Score 1-5 as star characters
def stars(score):
    return "★" * score + "☆" * (5 - score)


# Read-only text box with a scrollbar and colour tags
def make_textbox(parent, height):
    holder = make_card(parent)
    scroll = tk.Scrollbar(holder, relief="flat", bd=0, width=12)
    scroll.pack(side="right", fill="y")
    box = tk.Text(holder, height=height, font=MONO, bg=CARD, fg=INK, relief="flat", bd=0, wrap="word",
                  padx=12, pady=10, yscrollcommand=scroll.set, cursor="arrow", spacing1=2)
    box.pack(side="left", fill="both", expand=True)
    scroll.config(command=box.yview)
    box.tag_config("title", font=("Georgia", 11, "bold"), foreground=MAROON)
    box.tag_config("time", foreground="#a8741c", font=("Consolas", 9, "bold"))
    box.tag_config("place", foreground=INK, font=("Segoe UI", 9, "bold"))
    box.tag_config("muted", foreground=MUTED)
    box.tag_config("warn", foreground="#b3261e")
    box.tag_config("good", foreground=GREEN)
    return holder, box


# Frame that scrolls when its content is taller than the page
def scrollable_frame(parent, bg=BG):
    outer = tk.Frame(parent, bg=bg)
    canvas = tk.Canvas(outer, bg=bg, highlightthickness=0)
    scroll = tk.Scrollbar(outer, command=canvas.yview, width=12)
    inner = tk.Frame(canvas, bg=bg)
    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    window_id = canvas.create_window(0, 0, window=inner, anchor="nw")
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(window_id, width=e.width))
    canvas.configure(yscrollcommand=scroll.set)
    canvas.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", lambda ev: canvas.yview_scroll(int(-ev.delta / 120), "units")))
    canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
    return outer, inner


# Colours for the combo boxes, spin boxes and progress bar
def setup_style():
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TCombobox", fieldbackground="white", background=CARD, foreground=INK, arrowcolor=MAROON,
                    bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER, padding=4)
    style.map("TCombobox", fieldbackground=[("readonly", "white")], selectbackground=[("readonly", "white")],
              selectforeground=[("readonly", INK)])
    style.configure("TSpinbox", fieldbackground="white", foreground=INK, arrowcolor=MAROON,
                    bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER, padding=3)
    style.configure("Gold.Horizontal.TProgressbar", troughcolor="#4a2329", background=GOLD,
                    bordercolor="#4a2329", lightcolor=GOLD, darkcolor=GOLD, thickness=6)
