#Projet : Résistance
#Auteurs : Louison GOULARD, Timothé CORMIER

from patient import HEALTHY, INFECTED_SENSITIVE, INFECTED_RESISTANT, RECOVERED
from pathlib import Path

ICON_PATH = Path(__file__).resolve().parent.parent / "data" / "assets" / "icon.ico"

GLOBAL_FONT_FILE = Path(__file__).resolve().parent.parent / "data" / "assets" / "EpundaSlabBold-zr6Wl.ttf"
GLOBAL_FONT_FAMILY = "Epunda Slab"
GLOBAL_FONT_FALLBACKS = ("Segoe UI", "Helvetica", "Arial", "DejaVu Sans")

MONOTONE_FONT_FILE = Path(__file__).resolve().parent.parent / "data" / "assets" / "SketchMeFreeVersion-qxyl.ttf"
#
#

NODE_FONT_SIZE = 17

WIDTH = 1280
HEIGHT = 720
MARGIN = 60
NODE_RADIUS = 22
EDGE_WIDTH = 4
RING_WIDTH = 4
ISOLATED_DASH = 8
ISOLATED_GAP = 6

LAYOUT_GRAVITY = 0.006
LAYOUT_MIN_SPACING = 90

MIN_ZOOM = 0.2
MAX_ZOOM = 5.0
ZOOM_STEP = 1.1

SUPERSAMPLE = 2

BACKGROUND_COLOR = "#ece8f9"
PANEL_COLOR = "#d9d3f2"
EDGE_COLOR = "#a79fc9"
TEXT_COLOR = "#2a1f3a"
OUTLINE_COLOR = "#2a1f3a"
UNKNOWN_COLOR = "#b9b2d0"
SELECTED_COLOR = "#ffcf1c"
ISOLATED_COLOR = "#0e8fa3"

STATE_COLORS = {
    HEALTHY: "#8fe0b0",
    INFECTED_SENSITIVE: "#e8a317",
    INFECTED_RESISTANT: "#6d0f45",
    RECOVERED: "#2f6fb5",
}

STATE_TEXT_COLORS = {
    HEALTHY: TEXT_COLOR,
    INFECTED_SENSITIVE: TEXT_COLOR,
    INFECTED_RESISTANT: "#ffffff",
    RECOVERED: "#ffffff"
}

MONOTONE_OUTLINE = "#000000"
MONOTONE_BODY_DARK = "#221629"
MONOTONE_BODY = "#392c49"
MONOTONE_ACCENT = "#ab164a"
MONOTONE_EYES = "#ffcf1c"
