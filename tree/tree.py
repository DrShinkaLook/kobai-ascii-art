# tree.py - kobai.exe
# a forest green christmas tree grows outta la snow, gets decorated w a gold garland, shiny ornaments,
# lights n presents, then el_bootyfly flies in n lands on top. fireworks go off, la lights go out
# one by one n then la wind blows it all away into la snow yk
#
#   run:     python tree/tree.py
#   record:  python tree/tree.py --record   (saves la png frames to frames_tree/)
#   keys:    SPACE = restart, ESC = quit
# How to run -> New Terminal -> Paste this :" & $HOME\.venv\Scripts\python.exe tree/tree.py  "
import math
import os
import sys
import time

print("art by @kobai.dao", flush=True)
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"    # hides la pygame hello message

import numpy as np
import pygame


# ===================== my settings =====================

MESSAGE = "merry christmas "        # shows up on la brightest spots + la flying letters
TYPED = "decorate()"                # la command that types itself at la start
CHAR_RAMP = ".:-=+*#%@"             # dim -> bright characters (no letters so la shading looks clean fr)
GLITCH_CHARS = "01<>{}[]#$%&*+=?!ABXZ"
BACKGROUND = (0, 0, 0)              # 0-255
TEXT_COLOR = (220, 255, 225)        # 0-255
MESSAGE_SPOTS = 0.93                # how bright a spot gotta be to show la MESSAGE (higher = less of it)

# la tree (0-1)
TREE_COLORS = [
    [0.01, 0.12, 0.05],   # almost black green (inside la tree)
    [0.03, 0.28, 0.10],   # deep forest green
    [0.07, 0.45, 0.17],   # forest green
    [0.22, 0.66, 0.32],   # light green tips
]
FROST_COLOR = [0.85, 0.93, 1.00]    # icy frost on la branch tips
FROST_AMOUNT = 0.75                 # how frosty (0 = none, 1 = full ice)
TRUNK_COLOR = [0.42, 0.24, 0.10]
GROUND_COLOR = [0.62, 0.72, 0.92]   # snowy ground
EDGE_TINT = [0.10, 0.14, 0.18]      # icy glow on la outlines

ORNAMENT_COLORS = [
    [1.00, 0.78, 0.25],   # gold
    [0.80, 0.04, 0.08],   # deep red
    [0.82, 0.90, 1.00],   # silver
    [0.40, 0.70, 1.00],   # ice blue
    [1.00, 0.86, 0.45],   # champagne
]
ORNAMENT_SHINE = 2.6                # how shiny la ornaments are
LIGHT_COLORS = [
    [1.00, 0.80, 0.40],   # warm gold
    [0.60, 0.85, 1.00],   # ice blue
    [1.00, 0.95, 0.85],   # warm white
    [1.00, 0.25, 0.18],   # red
]
GARLAND_COLOR = [1.00, 0.78, 0.28]  # gold garland
GARLAND_TURNS = 3.2                 # how many times it wraps around la tree

PRESENTS = [                        # (box color, ribbon color)
    ([0.75, 0.04, 0.08], [1.00, 0.80, 0.30]),   # red w gold ribbon
    ([0.95, 0.75, 0.25], [0.75, 0.04, 0.08]),   # gold w red ribbon
    ([0.70, 0.85, 1.00], [1.00, 1.00, 1.00]),   # ice blue w white ribbon
    ([0.04, 0.32, 0.13], [1.00, 0.80, 0.30]),   # green w gold ribbon
]
FIREWORK_COLORS = [[1.00, 0.80, 0.30], [1.00, 0.25, 0.20], [0.55, 0.85, 1.00], [1.00, 1.00, 1.00], [0.25, 1.00, 0.50]]

# el_bootyfly on top
BFLY_SIZE = 0.31
WING_COLORS = [[0.01, 0.07, 0.03], [0.02, 0.20, 0.08], [0.04, 0.33, 0.13], [0.12, 0.52, 0.22]]
EMERALD_BAND = [0.20, 1.00, 0.45]
VEIN_COLOR = [0.01, 0.07, 0.03]
SPOT_COLOR = [1.00, 0.85, 0.40]
EYESPOT_RING = [1.00, 0.78, 0.25]
EYESPOT_CENTER = [0.02, 0.06, 0.03]
BODY_DARK = [0.10, 0.12, 0.07]
BODY_GOLD = [0.95, 0.72, 0.28]
ANTENNA_COLOR = [1.00, 0.80, 0.35]
SPARKLE_GOLD = [1.00, 0.84, 0.43]
SPARKLE_MINT = [0.67, 1.00, 0.75]

# ===================== screen / timing =====================

WIDTH, HEIGHT = 960, 760
FONT_SIZE = 10
RECORD_FPS = 30
LOOP_SECONDS = 15.0

RECORDING = "--record" in sys.argv
FRAMES_FOLDER = "frames_tree"

# when stuff happens (secs)
GROW_AT = 1.3                       # trunk pops up
ORNAMENTS_AT = 3.9                  # ornaments start popping on
GARLAND_AT = 4.2                    # garland wraps down from la top
PRESENTS_AT = 4.4                   # presents pop in
LIGHTS_AT = 4.6                     # lights turn on
BUTTERFLY_AT = 5.8                  # el_bootyfly flies in
LANDS_AT = 7.4                      # n lands on top
FIREWORKS_AT = 8.8                  # first firework
LIGHTS_OUT_AT = 10.9                # lights go out one by one
BLOW_AT = 12.4                      # wind blows it all away
TAKEOFF_AT = BLOW_AT - 0.2          # butterfly bounces right before

# ===================== camera / lighting =====================

ZOOM = 205                          # how big everything is
CENTER_Y = HEIGHT * 0.48            # where la middle sits
CAMERA_DIST = 5.0
TILT = 0.15                         # tips la tree toward u a lil
SPIN_SPEED = 0.42                   # how fast la tree turns
LIGHT_DIR = np.array([-0.55, 0.55, 0.8])
WIND = np.array([0.9, 0.5, 0.35])


# ===================== window + character grid =====================

if RECORDING:
    os.makedirs(FRAMES_FOLDER, exist_ok=True)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("tree.py")
font = pygame.font.SysFont("consolas,menlo,dejavusansmono,liberationmono,couriernew", FONT_SIZE, bold=True)
cell_w, cell_h = font.size("M")
COLS, ROWS = WIDTH // cell_w, HEIGHT // cell_h

ramp_chars = np.array(list(CHAR_RAMP))
message_letters = np.array([c for c in MESSAGE if c != " "])
message_grid = np.array([[MESSAGE[(row * COLS + col) % len(MESSAGE)] for col in range(COLS)]
                         for row in range(ROWS)])
bulb_chars = np.array(["o", "*"])
snow_chars = np.array([["'", "."], ["'", "."], ["'", "."], ["*", "*"]])
spark_chars = np.array([".", "+", "*"])

rng = np.random.default_rng(11)
settle_time = 0.12 + rng.random((ROWS, COLS)) * 0.5   # how long each cell glitches before it settles

# what kinda thing each point is (decides what characters it gets)
SOLID, BULB, SNOW, GROUND, SPARK = 0, 1, 2, 3, 4


def smoothstep(start, end, x):
    """0 before start, 1 after end, n a smooth curve in between bru"""
    k = np.clip((x - start) / (end - start), 0.0, 1.0)
    return k * k * (3 - 2 * k)


def pop(x):
    """overshoots a lil then settles, so stuff pops in instead of js appearing"""
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + 2.9 * x ** 3 + 1.9 * x ** 2


def get_normals(points):
    """which way each lil piece of a surface is facing"""
    n = np.cross(np.gradient(points, axis=0), np.gradient(points, axis=1))
    return (n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)).reshape(-1, 3)


def ball(steps_down, steps_around):
    """points on a ball (used for ornaments, bulbs n bows)"""
    a = np.linspace(0.15, math.pi - 0.15, steps_down)[:, None]
    b = np.linspace(0, 2 * math.pi, steps_around, endpoint=False)[None, :]
    s = np.stack(np.broadcast_arrays(np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)), -1)
    return s.reshape(-1, 3)


def rotation(yaw, pitch, roll):
    c, s = math.cos(yaw), math.sin(yaw)
    turn_y = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    c, s = math.cos(pitch), math.sin(pitch)
    turn_x = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    c, s = math.cos(roll), math.sin(roll)
    turn_z = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return turn_z @ turn_x @ turn_y


def blend_colors(stops, k):
    """walks thru a list of colors as k goes 0 -> 1"""
    stops = np.array(stops)
    pos = np.clip(k, 0, 1) * (len(stops) - 1)
    idx = np.minimum(pos.astype(int), len(stops) - 2)
    f = (pos - idx)[..., None]
    return stops[idx] * (1 - f) + stops[idx + 1] * f


# ===================== la tree =====================

# each layer: (top y, bottom y, how wide, how many branches)
TIERS = [(0.02, -1.02, 0.98, 16), (0.34, -0.62, 0.80, 14), (0.60, -0.24, 0.62, 12),
         (0.83, 0.14, 0.44, 10), (1.02, 0.50, 0.26, 8)]
TIER_START = [GROW_AT + 0.25 + 0.42 * i for i in range(len(TIERS))]
TIER_STEPS = 44


def tier_open(i, t):
    return float(smoothstep(TIER_START[i], TIER_START[i] + 1.1, t))


def tier_surface(i, out, around, opening):
    """one layer of la tree, it unfolds n twists open as opening goes 0 -> 1"""
    top_y, bottom_y, width, branches = TIERS[i]
    scallop = 0.84 + 0.16 * np.abs(np.cos(around * branches / 2))
    r = width * out * scallop * (0.10 + 0.90 * opening)
    y = (top_y + (bottom_y - top_y) * out * (0.45 + 0.55 * opening)
         + 0.03 * out * out * np.cos(around * branches) - 0.16 * out ** 4 * opening)
    ang = around + (1 - opening) * 1.6 * (1 if i % 2 else -1)
    return np.stack(np.broadcast_arrays(r * np.cos(ang), y, r * np.sin(ang)), -1), ang


tiers = []
for i, (top_y, bottom_y, width, branches) in enumerate(TIERS):
    steps_around = int(90 + 230 * width)
    out = np.linspace(0.02, 1, TIER_STEPS)[:, None]
    around = np.linspace(0, 2 * math.pi, steps_around, endpoint=False)[None, :]
    out_grid = out * np.ones_like(around)
    ridge = np.cos(around * branches) * np.ones_like(out)
    col = blend_colors(TREE_COLORS, out_grid * 1.1)
    col = (col * (0.72 + 0.14 * (ridge + 1))[..., None]
           * (0.88 + 0.12 * np.sin(around * branches * 3 + out * 23) * np.cos(out * 41 - around * branches * 1.5))[..., None])
    frost = (smoothstep(0.80, 0.95, out_grid) * smoothstep(0.45, 0.8, ridge) * FROST_AMOUNT)[..., None]
    col = col * (1 - frost) + np.array(FROST_COLOR) * frost          # icy tips
    n = out_grid.size
    tiers.append(dict(out=out, around=around, out_grid=out_grid.reshape(-1), col=col.reshape(-1, 3),
                      shadow=(0.12 + 0.88 * out_grid ** 1.3).reshape(-1),
                      ids=rng.integers(0, 10_000, n), scatter=rng.normal(size=(n, 3))))

# la trunk
TRUNK_STEPS, TRUNK_AROUND = 24, 60
trunk_y = np.linspace(-1.27, -0.85, TRUNK_STEPS)[:, None]
trunk_ang = np.linspace(0, 2 * math.pi, TRUNK_AROUND, endpoint=False)[None, :]
trunk_points = np.stack(np.broadcast_arrays(0.11 * np.cos(trunk_ang), trunk_y, 0.11 * np.sin(trunk_ang)), -1)
trunk_normals = np.stack(np.broadcast_arrays(np.cos(trunk_ang), 0 * trunk_y, np.sin(trunk_ang)), -1).reshape(-1, 3)
trunk_colors = (np.array(TRUNK_COLOR) * (0.6 + 0.4 * np.abs(np.sin(trunk_ang * 9 + trunk_y * 4)))[..., None]
                * np.ones((TRUNK_STEPS, TRUNK_AROUND, 1))).reshape(-1, 3)
TRUNK_POINTS = TRUNK_STEPS * TRUNK_AROUND
trunk_ids, trunk_scatter = rng.integers(0, 10_000, TRUNK_POINTS), rng.normal(size=(TRUNK_POINTS, 3))

# snowy ground (bigger now so la presents got somewhere to sit)
GROUND_POINTS = 9000
ground_r = 1.45 * np.sqrt(rng.random(GROUND_POINTS)) ** 0.8
ground_ang = rng.random(GROUND_POINTS) * 2 * math.pi
ground_points = np.stack([ground_r * np.cos(ground_ang), -1.27 + 0.015 * rng.normal(size=GROUND_POINTS),
                          ground_r * np.sin(ground_ang)], -1)
ground_normals = np.tile([0.0, 1.0, 0.0], (GROUND_POINTS, 1))
ground_colors = (np.array(GROUND_COLOR) * (0.45 + 0.55 * np.clip((ground_r - 0.12) / 0.6, 0, 1))[:, None]
                 * (0.8 + 0.2 * rng.random(GROUND_POINTS))[:, None])
ground_ids, ground_scatter = rng.integers(0, 10_000, GROUND_POINTS), rng.normal(size=(GROUND_POINTS, 3))

# ===================== ornaments =====================

ORNAMENTS = 34
orn_tier = rng.choice(len(TIERS), ORNAMENTS, p=np.array([t[2] for t in TIERS]) / sum(t[2] for t in TIERS))
orn_out = rng.uniform(0.62, 0.92, ORNAMENTS)
orn_around = rng.random(ORNAMENTS) * 2 * math.pi
orn_size = 1.5 * (0.045 + 0.015 * rng.random(ORNAMENTS)) * (0.65 + 0.35 * np.array([TIERS[k][2] for k in orn_tier]))
orn_pop = np.maximum(ORNAMENTS_AT + 0.8 * rng.random(ORNAMENTS), np.array([TIER_START[k] + 0.9 for k in orn_tier]))
orn_color = np.array(ORNAMENT_COLORS)[rng.integers(0, len(ORNAMENT_COLORS), ORNAMENTS)]
orn_ball = ball(12, 18)
ORN_POINTS = len(orn_ball)
orn_ids, orn_scatter = rng.integers(0, 10_000, ORNAMENTS * ORN_POINTS), rng.normal(size=(ORNAMENTS * ORN_POINTS, 3))

# ===================== lights =====================

bulb_tier, bulb_out, bulb_around = [], [], []
for i, (top_y, bottom_y, width, branches) in enumerate(TIERS):
    count = int(round(26 * width))
    s = np.linspace(0, 1, count, endpoint=False)
    bulb_tier += [i] * count
    bulb_out += list(0.95 - 0.45 * s)
    bulb_around += list(1.3 * i + s * 2 * math.pi * 1.15)
bulb_tier, bulb_out, bulb_around = np.array(bulb_tier), np.array(bulb_out), np.array(bulb_around)
BULBS = len(bulb_tier)
bulb_on = LIGHTS_AT + 1.1 * np.arange(BULBS) / BULBS
bulb_off = LIGHTS_OUT_AT + 1.3 * np.arange(BULBS) / BULBS          # bottom ones go out first
bulb_color = np.array(LIGHT_COLORS)[np.arange(BULBS) % len(LIGHT_COLORS)]
bulb_ball = ball(5, 7)
BULB_POINTS = len(bulb_ball)
bulb_ids, bulb_scatter = rng.integers(0, 10_000, BULBS * BULB_POINTS), rng.normal(size=(BULBS * BULB_POINTS, 3))

# ===================== falling snow =====================

SNOWFLAKES = 900
snow_x = rng.uniform(-2.2, 2.2, SNOWFLAKES)
snow_z = rng.uniform(-1.6, 1.4, SNOWFLAKES)
snow_start = rng.uniform(0, 3.4, SNOWFLAKES)
snow_speed = rng.uniform(0.22, 0.42, SNOWFLAKES)
snow_phase = rng.random(SNOWFLAKES) * 2 * math.pi
snow_ids = rng.integers(0, 10_000, SNOWFLAKES)
snow_colors = np.array([0.75, 0.85, 1.0]) * (0.35 + 0.25 * rng.random(SNOWFLAKES))[:, None]

# ===================== gold garland =====================

GARLAND_STEPS, GARLAND_AROUND = 1100, 6
g_s = np.linspace(0, 1, GARLAND_STEPS)[:, None]                    # 0 = top, 1 = bottom
g_y = 0.95 - 1.9 * g_s
g_ang = g_s * 2 * math.pi * GARLAND_TURNS
g_r = 0.98 * (1.02 - g_y) / 2.04 * 1.05 + 0.03                    # sits js outside la branches
g_y = g_y + 0.02 * np.sin(g_ang * 4)                               # lil droops
g_tube = np.linspace(0, 2 * math.pi, GARLAND_AROUND, endpoint=False)[None, :]
g_out_dir = np.stack(np.broadcast_arrays(np.cos(g_ang), 0 * g_ang, np.sin(g_ang)), -1)
g_up_dir = np.array([0.0, 1.0, 0.0])
g_center = np.stack(np.broadcast_arrays(g_r * np.cos(g_ang), g_y, g_r * np.sin(g_ang)), -1)
g_normals = np.cos(g_tube)[..., None] * g_out_dir + np.sin(g_tube)[..., None] * g_up_dir
garland_points = (g_center + 0.017 * g_normals).reshape(-1, 3)
garland_normals = g_normals.reshape(-1, 3)
garland_s = (g_s * np.ones_like(g_tube)).reshape(-1)
GARLAND_POINTS = len(garland_points)
garland_rng = np.random.default_rng(31)
garland_ids, garland_scatter = garland_rng.integers(0, 10_000, GARLAND_POINTS), garland_rng.normal(size=(GARLAND_POINTS, 3))

# ===================== presents =====================


def make_present(w, h, d, box_col, ribbon_col):
    """a wrapped box w a ribbon cross n a lil bow on top"""
    g = np.linspace(-0.5, 0.5, 16)
    a, b = [x.ravel() for x in np.meshgrid(g, g, indexing="ij")]
    one = np.ones_like(a)
    faces = [  # (points, normal, where la ribbon goes)
        (np.stack([a * w, one * h / 2, b * d], -1), [0, 1, 0], (np.abs(a) < 0.09) | (np.abs(b) < 0.09)),
        (np.stack([one * w / 2, a * h, b * d], -1), [1, 0, 0], np.abs(b) < 0.09),
        (np.stack([-one * w / 2, a * h, b * d], -1), [-1, 0, 0], np.abs(b) < 0.09),
        (np.stack([a * w, b * h, one * d / 2], -1), [0, 0, 1], np.abs(a) < 0.09),
        (np.stack([a * w, b * h, -one * d / 2], -1), [0, 0, -1], np.abs(a) < 0.09),
    ]
    pts, nrm, col = [], [], []
    for p, n, ribbon in faces:
        pts.append(p)
        nrm.append(np.tile(n, (len(p), 1)))
        col.append(np.where(ribbon[:, None], ribbon_col, box_col))
    bow = ball(6, 10)
    for offset, size in (((-0.055, h / 2 + 0.03, 0), (0.06, 0.035, 0.03)),
                         ((0.055, h / 2 + 0.03, 0), (0.06, 0.035, 0.03)),
                         ((0.0, h / 2 + 0.02, 0), (0.025, 0.025, 0.025))):
        pts.append(bow * np.array(size) + np.array(offset))
        nrm.append(bow)
        col.append(np.tile(ribbon_col, (len(bow), 1)))
    pts = np.concatenate(pts) + np.array([0, h / 2, 0])               # sits on its bottom
    return pts, np.concatenate(nrm).astype(float), np.concatenate(col).astype(float)


present_rng = np.random.default_rng(41)
presents = []
for i, (box_col, ribbon_col) in enumerate(PRESENTS):
    w, h, d = present_rng.uniform(0.20, 0.28), present_rng.uniform(0.16, 0.26), present_rng.uniform(0.20, 0.28)
    pts, nrm, col = make_present(w, h, d, box_col, ribbon_col)
    ang = 0.4 + i * 2 * math.pi / len(PRESENTS) + present_rng.uniform(-0.3, 0.3)
    r = present_rng.uniform(1.05, 1.2)
    spot = np.array([r * math.cos(ang), -1.27, r * math.sin(ang)])
    twist = rotation(present_rng.uniform(0, math.pi), 0, 0)
    presents.append(dict(pts=pts @ twist.T, nrm=nrm @ twist.T, col=col, spot=spot, pop=PRESENTS_AT + 0.18 * i,
                         ids=present_rng.integers(0, 10_000, len(pts)), scatter=present_rng.normal(size=(len(pts), 3))))

# ===================== el_bootyfly =====================

FRONT_WING = [(-14, 0.82), (-4, 0.90), (10, 0.95), (24, 1.12), (36, 1.33),
              (43, 1.36), (50, 1.16), (58, 0.72), (66, 0.10)]
BACK_WING = [(-88, 0.12), (-78, 0.62), (-72, 0.84), (-68, 1.02), (-65.5, 1.24), (-63.5, 1.04),
             (-59, 0.95), (-50, 0.97), (-42, 0.96), (-28, 0.90), (-12, 0.78), (4, 0.55), (14, 0.30)]
WING_OUT, WING_AROUND = 40, 70


def smooth_curve(keys, x):
    """draws a smooth line thru la (x, y) points in keys"""
    xs, ys = np.array(keys, float).T
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    slope = np.gradient(ys, xs)
    gap = xs[i + 1] - xs[i]
    s = (x - xs[i]) / gap
    return ((2 * s**3 - 3 * s**2 + 1) * ys[i] + (s**3 - 2 * s**2 + s) * gap * slope[i]
            + (3 * s**2 - 2 * s**3) * ys[i + 1] + (s**3 - s**2) * gap * slope[i + 1])


def make_wing(outline, vein_count, eyespot=None):
    """same wing as el_bootyfly, js lower res cuz its smaller"""
    angles = np.linspace(outline[0][0], outline[-1][0], WING_AROUND)
    around = np.linspace(0, 1, WING_AROUND)[None, :]
    out = np.linspace(0, 1, WING_OUT)[:, None]
    reach = np.maximum(smooth_curve(outline, angles), 0.05)
    radius = out * reach[None, :]
    ang = np.radians(angles)[None, :]
    side, forward = radius * np.cos(ang), radius * np.sin(ang)
    out_grid = out * np.ones_like(around)
    colors = blend_colors(WING_COLORS, out_grid * 1.15)
    band = np.exp(-((out_grid - 0.58) / 0.13) ** 2) * (0.55 + 0.45 * np.sin(around * math.pi))
    colors = colors * (1 - 0.8 * band[..., None]) + np.array(EMERALD_BAND) * (0.8 * band[..., None])
    shadow = 0.45 + 0.55 * out_grid ** 0.6
    border = smoothstep(0.80, 0.88, out_grid + 0.10 * smoothstep(0.72, 1.0, around))
    vein_cell = (around * vein_count) % 1
    vein = ((np.minimum(vein_cell, 1 - vein_cell) * radius < 0.0035 * vein_count) & (out_grid > 0.22)).astype(float)
    dark = np.maximum(border, vein * 0.72)
    colors = colors * (1 - dark[..., None]) + np.array(VEIN_COLOR) * dark[..., None]
    shadow = shadow * (1 - 0.5 * dark)
    spot = (np.abs(out_grid - 0.91) < 0.04) & (np.abs(vein_cell - 0.5) < 0.20)
    colors[spot] = SPOT_COLOR
    shadow[spot] = 1.25
    if eyespot:
        d = np.sqrt(((out_grid - eyespot[0]) / 0.10) ** 2 + ((around * np.ones_like(out_grid) - eyespot[1]) / 0.08) ** 2)
        colors[(d > 0.55) & (d < 1.0)] = EYESPOT_RING
        colors[d <= 0.55] = EYESPOT_CENTER
        colors[d < 0.2] = [0.85, 1.0, 0.85]
    return side, forward, out_grid, around * np.ones_like(out_grid), colors, shadow


wings = [make_wing(FRONT_WING, 8), make_wing(BACK_WING, 7, eyespot=(0.66, 0.42))]

body_y = np.linspace(-0.46, 0.36, 50)
body_r = np.interp(body_y, [-0.46, -0.40, -0.25, -0.08, -0.02, 0.10, 0.20, 0.235, 0.27, 0.32, 0.36],
                   [0.005, 0.030, 0.050, 0.042, 0.050, 0.075, 0.058, 0.035, 0.052, 0.045, 0.005])
body_angle = np.linspace(0, 2 * math.pi, 24)
body_points = np.stack(np.broadcast_arrays(body_r[:, None] * np.cos(body_angle), body_y[:, None],
                                           body_r[:, None] * np.sin(body_angle)), -1)
stripe = (np.sin(body_y * 80) ** 2)[:, None, None]
body_colors = ((np.array(BODY_DARK) * (1 - 0.7 * stripe) + np.array(BODY_GOLD) * (0.7 * stripe)) * np.ones((50, 24, 1))).reshape(-1, 3)
ant_k = np.linspace(0, 1, 90)
antenna_points = np.concatenate([np.stack([side * (0.02 + 0.24 * ant_k ** 1.3), 0.33 + 0.42 * ant_k,
                                           0.04 + 0.10 * ant_k - 0.07 * ant_k ** 3], -1) for side in (-1, 1)])
antenna_colors = np.tile(np.array(ANTENNA_COLOR) * (0.65 + 0.5 * (ant_k > 0.93))[:, None], (2, 1))
BFLY_POINTS = 4 * WING_OUT * WING_AROUND + 50 * 24 + 2 * 90
bfly_rng = np.random.default_rng(51)
bfly_ids = bfly_rng.integers(0, 10_000, BFLY_POINTS)

BFLY_SPARKLES = 45
bspark_pos = bfly_rng.uniform(-1, 1, (BFLY_SPARKLES, 3)) * np.array([0.55, 0.45, 0.25])
bspark_phase = bfly_rng.uniform(0, 2 * math.pi, BFLY_SPARKLES)
bspark_speed = bfly_rng.uniform(2.0, 5.0, BFLY_SPARKLES)
bspark_lag = bfly_rng.uniform(0.0, 0.5, BFLY_SPARKLES)
bspark_color = np.where((bfly_rng.random(BFLY_SPARKLES) < 0.65)[:, None], SPARKLE_GOLD, SPARKLE_MINT)


def bfly_flap(t):
    """how folded la wings are (87 = shut, 18 = wide open): flaps fast when flying, chills when perched"""
    flying = 50 + 36 * math.sin(2 * math.pi * t / 0.34)
    perched = 34 - 16 * math.cos(2 * math.pi * (t - LANDS_AT) / 2.8)       # slow lil open n close
    sitting = float(smoothstep(LANDS_AT - 0.3, LANDS_AT + 0.4, t)) * (1 - float(smoothstep(TAKEOFF_AT - 0.3, TAKEOFF_AT, t)))
    return math.radians(flying * (1 - sitting) + perched * sitting), sitting


def bfly_shape(t):
    """all la points of la lil butterfly in its own space"""
    flap, _ = bfly_flap(t)
    flap_tip, _ = bfly_flap(t - 0.09)
    points, normals, colors, shadows = [], [], [], []
    for wing_num, (side, forward, out_grid, around, wing_colors, wing_shadow) in enumerate(wings):
        ang = flap + (flap_tip - flap) * out_grid ** 1.5
        bow = 0.10 * np.sin(out_grid * math.pi) + 0.012 * np.cos(around * 40) * out_grid
        lift = 0.018 if wing_num == 0 else -0.018
        for flip in (-1, 1):
            px = flip * (0.045 + side * np.cos(ang) - bow * np.sin(ang))
            pz = 0.02 + lift + side * np.sin(ang) + bow * np.cos(ang)
            py = 0.08 - 0.06 * wing_num + forward
            p = np.stack([px, py, pz], -1)
            points.append(p.reshape(-1, 3))
            normals.append(get_normals(p))
            colors.append(wing_colors.reshape(-1, 3))
            shadows.append(wing_shadow.reshape(-1))
    points += [body_points.reshape(-1, 3), antenna_points]
    normals += [get_normals(body_points), np.tile([0.0, 0.0, 1.0], (180, 1))]
    colors += [body_colors, antenna_colors]
    shadows += [np.full(50 * 24, 0.9), np.full(180, 1.0)]
    return np.concatenate(points), np.concatenate(normals), np.concatenate(colors), np.concatenate(shadows)


def bezier(a, b, c, s):
    return (1 - s) ** 2 * a + 2 * (1 - s) * s * b + s ** 2 * c


def bfly_pose(t, tree_top):
    """where la butterfly is: flies in, lands on la top, chills, then bounces when la wind comes"""
    land = tree_top + np.array([0.0, 0.46 * BFLY_SIZE - 0.03, 0.0])
    s_in = float(smoothstep(BUTTERFLY_AT, LANDS_AT, t))
    pos = bezier(np.array([2.9, 2.1, -0.6]), np.array([1.7, 0.6, 0.9]), land, s_in)
    pos = pos + np.array([0.0, 0.07 * math.sin(t * 9), 0.0]) * (1 - s_in)          # bobs while flying
    s_out = float(smoothstep(TAKEOFF_AT, TAKEOFF_AT + 1.6, t))
    pos = bezier(pos, pos + np.array([-0.8, 0.9, 0.4]), np.array([-3.0, 2.6, 0.6]), s_out)
    _, sitting = bfly_flap(t)
    yaw = 0.7 * (1 - sitting) + 0.18 * math.sin(t * 0.7) * sitting
    roll = 0.3 * math.sin(t * 3.1) * (1 - sitting) - 0.25 * s_out
    turn = rotation(yaw, -0.15, roll)
    return pos, turn


# ===================== fireworks =====================

# (launch time, where it bursts)
FIREWORKS = [(FIREWORKS_AT + 0.00, (-1.55, 1.05, -0.6)), (FIREWORKS_AT + 0.35, (1.50, 1.20, -0.8)),
             (FIREWORKS_AT + 0.70, (-0.90, 1.40, -1.2)), (FIREWORKS_AT + 1.05, (1.05, 0.70, -0.4)),
             (FIREWORKS_AT + 1.40, (-1.70, 0.50, -0.9)), (FIREWORKS_AT + 1.70, (0.30, 1.45, -1.6))]
FW_SPARKS, FW_TRAIL, FW_RISE = 220, 4, 0.55
fw_rng = np.random.default_rng(61)
fw_dirs = [fw_rng.normal(size=(FW_SPARKS, 3)) for _ in FIREWORKS]
fw_dirs = [d / np.linalg.norm(d, axis=1, keepdims=True) * fw_rng.uniform(0.75, 1.0, (FW_SPARKS, 1)) for d in fw_dirs]
fw_color = [np.array(FIREWORK_COLORS[i % len(FIREWORK_COLORS)]) for i in range(len(FIREWORKS))]
fw_twinkle = fw_rng.uniform(0, 2 * math.pi, FW_SPARKS * FW_TRAIL)


# ===================== building la scene =====================

light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
view_dir = np.array([0.0, 0.0, 1.0])
shine_dir = (light + view_dir) / np.linalg.norm(light + view_dir)


def build_scene(t):
    """everything on screen at time t"""
    parts = []
    turn = rotation(-0.5 + SPIN_SPEED * t, TILT, 0)
    dim = 1 - 0.45 * float(smoothstep(LIGHTS_OUT_AT, LIGHTS_OUT_AT + 1.3, t))   # tree gets darker when la lights go out

    def add(local, nrm, col, shadow, ids, scatter, fade=1.0, glow=0.0, kind=SOLID, shiny=1.0, blows=True):
        """spins it w la tree, lets la wind blow it, n adds it to la scene"""
        n = len(local)
        pos = local @ turn.T
        if blows:
            since_blow = np.maximum(0.0, t - (BLOW_AT + 0.55 * np.clip((1.3 - local[:, 1]) / 2.6, 0, 1)))
            breaking = np.maximum(0.0, since_blow - 0.1)
            pos = pos + WIND * (since_blow ** 2)[:, None] * 1.4 + scatter * (breaking ** 1.4 * 0.5)[:, None]
            survives = (breaking == 0) | (ids % 4 == 0)
            fade = np.clip(1 - since_blow / 0.95, 0, 1) * survives * fade
        else:
            breaking = np.zeros(n)
        parts.append((pos, nrm @ turn.T, col, np.broadcast_to(shadow, n), np.broadcast_to(fade, n), breaking > 0, ids,
                      np.broadcast_to(glow, n), np.full(n, kind), np.broadcast_to(shiny, n)))

    def add_world(pos, nrm, col, shadow, ids, fade, glow, kind, shiny=1.0):
        """same thing but already in world space (butterfly, fireworks, sparkles)"""
        n = len(pos)
        parts.append((pos, nrm, col, np.broadcast_to(shadow, n), np.broadcast_to(fade, n), np.zeros(n, bool), ids,
                      np.broadcast_to(glow, n), np.full(n, kind), np.broadcast_to(shiny, n)))

    # ground + trunk
    if t > GROW_AT - 0.4:
        grow_ground = float(smoothstep(GROW_AT - 0.4, GROW_AT + 0.5, t))
        ground_fade = (ground_r < 1.5 * grow_ground) * (1 - smoothstep(0.95, 1.45, ground_r))
        ground_fade = ground_fade * (1 - float(smoothstep(BLOW_AT + 1.0, BLOW_AT + 2.2, t)))   # melts away at la end
        add(ground_points, ground_normals, ground_colors, 0.55, ground_ids, ground_scatter,
            fade=ground_fade, kind=GROUND, blows=False)
    if t > GROW_AT:
        h = float(smoothstep(GROW_AT, GROW_AT + 0.5, t))
        p = trunk_points.copy()
        p[..., 1] = -1.27 + (p[..., 1] + 1.27) * h
        add(p.reshape(-1, 3), trunk_normals, trunk_colors, 0.7, trunk_ids, trunk_scatter, fade=dim)

    # la tree layers
    opens = [tier_open(i, t) for i in range(len(TIERS))]
    for i, tier in enumerate(tiers):
        if t > TIER_START[i]:
            if opens[i] < 1 or "open" not in tier:
                p, _ = tier_surface(i, tier["out"], tier["around"], opens[i])
                fade = np.clip((0.08 + 1.05 * opens[i] - tier["out_grid"]) / 0.08, 0, 1)
                built = (p.reshape(-1, 3), get_normals(p), fade)
                if opens[i] < 1:
                    tier.pop("open", None)
                    add(built[0], built[1], tier["col"], tier["shadow"], tier["ids"], tier["scatter"], fade=built[2] * dim)
                    continue
                tier["open"] = built                                   # fully open so we save it, no need to rebuild
            p, n, fade = tier["open"]
            add(p, n, tier["col"], tier["shadow"], tier["ids"], tier["scatter"], fade=fade * dim)

    # gold garland wraps down from la top w a glint running along it
    if t > GARLAND_AT:
        shown = garland_s < float(smoothstep(GARLAND_AT, GARLAND_AT + 1.2, t))
        glint = 0.75 + 0.7 * np.maximum(0, np.sin(garland_s * 55 - t * 5)) ** 6
        add(garland_points, garland_normals, np.array(GARLAND_COLOR) * glint[:, None], 1.0, garland_ids, garland_scatter,
            fade=shown * dim, shiny=2.0)

    # ornaments pop on n swing a lil
    on = t > orn_pop
    if on.any():
        pts, cols, glows = [], [], []
        for k in np.nonzero(on)[0]:
            spot, a = tier_surface(orn_tier[k], orn_out[k], orn_around[k], opens[orn_tier[k]])
            out_dir = np.array([math.cos(a), 0.0, math.sin(a)])
            swing = np.array([0.012 * math.sin(t * 2.2 + k), 0.0, 0.012 * math.cos(t * 1.9 + k)])
            centre = spot + out_dir * 0.03 - np.array([0, orn_size[k] * 0.5, 0]) + swing
            pts.append(centre + orn_ball * orn_size[k] * pop((t - orn_pop[k]) / 0.45))
            cols.append(np.tile(orn_color[k], (ORN_POINTS, 1)))
            glows.append(np.full(ORN_POINTS, 0.7 * math.exp(-((t - orn_pop[k] - 0.1) / 0.15) ** 2)))
        idx = np.concatenate([np.arange(k * ORN_POINTS, (k + 1) * ORN_POINTS) for k in np.nonzero(on)[0]])
        add(np.concatenate(pts), np.tile(orn_ball, (len(pts), 1)), np.concatenate(cols), 1.0,
            orn_ids[idx], orn_scatter[idx], fade=dim, glow=np.concatenate(glows), shiny=ORNAMENT_SHINE)

    # presents pop in under la tree
    for present in presents:
        if t > present["pop"]:
            size = pop((t - present["pop"]) / 0.45)
            add(present["pts"] * size + present["spot"], present["nrm"], present["col"], 0.9,
                present["ids"], present["scatter"], fade=dim, shiny=1.3)

    # lights: turn on one by one, twinkle, then go out one by one
    if t > LIGHTS_AT:
        pts, cols, glows = [], [], []
        for k in range(BULBS):
            spot, a = tier_surface(bulb_tier[k], bulb_out[k], bulb_around[k], opens[bulb_tier[k]])
            out_dir = np.array([math.cos(a), 0.35, math.sin(a)])
            pts.append(spot + out_dir * 0.04 + bulb_ball * 0.03)
            lit = float(smoothstep(bulb_on[k], bulb_on[k] + 0.12, t)) * (1 - float(smoothstep(bulb_off[k], bulb_off[k] + 0.15, t)))
            twinkle = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 4.5 - k * 0.7))
            b = lit * twinkle + 1.2 * math.exp(-((t - bulb_on[k] - 0.08) / 0.1) ** 2)
            cols.append(np.tile(bulb_color[k] * (0.15 + 1.1 * b), (BULB_POINTS, 1)))
            glows.append(np.full(BULB_POINTS, 0.9 * b))
        add(np.concatenate(pts), np.tile([0.0, 0.0, 1.0], (BULBS * BULB_POINTS, 1)), np.concatenate(cols), 1.0,
            bulb_ids, bulb_scatter, glow=np.concatenate(glows), kind=BULB)

    # el_bootyfly flies in n lands on top
    tree_top = np.array([0.0, 1.02, 0.0]) @ turn.T
    if BUTTERFLY_AT < t < TAKEOFF_AT + 1.6:
        p, n, c, a = bfly_shape(t)
        where, bturn = bfly_pose(t, tree_top)
        pos = (p * BFLY_SIZE) @ bturn.T + where
        show = float(smoothstep(BUTTERFLY_AT, BUTTERFLY_AT + 0.3, t)) * (1 - float(smoothstep(TAKEOFF_AT + 1.2, TAKEOFF_AT + 1.6, t)))
        glow = 0.35 * float(smoothstep(LIGHTS_OUT_AT, LIGHTS_OUT_AT + 0.8, t))   # it glows last when la lights go out
        add_world(pos, n @ bturn.T, c, a, bfly_ids, show, glow, SOLID, shiny=1.2)

        # its gold sparkles
        trail = 1 - float(smoothstep(LANDS_AT - 0.4, LANDS_AT, t)) + float(smoothstep(TAKEOFF_AT, TAKEOFF_AT + 0.3, t))
        sp = []
        for i in range(BFLY_SPARKLES):
            w, bt = bfly_pose(t - bspark_lag[i] * trail, tree_top)
            sp.append(w + (bspark_pos[i] + np.array([0, 0.08 * math.sin(t * 0.8 + bspark_phase[i]), 0])) @ bt.T)
        twinkle = np.maximum(0, np.sin(t * bspark_speed + bspark_phase)) ** 4 * show
        add_world(np.array(sp), np.tile([0.0, 0.0, 1.0], (BFLY_SPARKLES, 1)), bspark_color * twinkle[:, None],
                  1.0, bfly_ids[:BFLY_SPARKLES], (twinkle > 0.08).astype(float), 0.8 * twinkle, SPARK)

    # fireworks: shoot up, burst, fall n fade
    for f, (launch, burst) in enumerate(FIREWORKS):
        since = t - launch
        if since < 0 or since > FW_RISE + 1.9:
            continue
        burst = np.array(burst)
        if since < FW_RISE:                                            # la rocket going up
            k = np.linspace(0, 1, 10)
            rise = 1 - (1 - np.clip(since / FW_RISE - k * 0.25, 0, 1)) ** 2
            start = np.array([burst[0] * 0.7, -1.3, burst[2]])
            pos = start + (burst - start) * rise[:, None]
            col = np.tile([1.0, 0.85, 0.6], (10, 1)) * (1 - k)[:, None]
            add_world(pos, np.tile([0.0, 0.0, 1.0], (10, 1)), col, 1.0, np.arange(10), 1.0, 0.6 * (1 - k), SPARK)
            continue
        tau = since - FW_RISE
        pts, cols, glows = [], [], []
        for j in range(FW_TRAIL):                                      # each spark leaves a lil streak
            tt = max(tau - 0.05 * j, 0.0)
            spread = fw_dirs[f] * 1.05 * (1 - math.exp(-2.6 * tt))
            fall = np.array([0.0, -0.28 * tt * tt, 0.0])
            pts.append(burst + spread + fall)
            heat = float(smoothstep(0.0, 0.25, tt))                     # starts white hot then turns its color
            col = np.array([1.0, 1.0, 1.0]) * (1 - heat) + fw_color[f] * heat
            cols.append(np.tile(col, (FW_SPARKS, 1)) * (1.5 * math.exp(-1.2 * tt) * (1 - 0.25 * j)))
            glows.append(np.full(FW_SPARKS, 1.2 * math.exp(-((tau) / 0.12) ** 2) + 0.5 * math.exp(-1.5 * tt)))
        twinkle = 0.6 + 0.4 * np.sin(t * 20 + fw_twinkle)
        cols = np.concatenate(cols) * twinkle[:, None]
        add_world(np.concatenate(pts), np.tile([0.0, 0.0, 1.0], (FW_SPARKS * FW_TRAIL, 1)), cols, 1.0,
                  np.arange(FW_SPARKS * FW_TRAIL), 1.0, np.concatenate(glows), SPARK)

    # snow falling la whole time
    if 0.6 < t < LOOP_SECONDS - 0.1:
        y = 1.75 - (snow_start + t * snow_speed) % 3.4
        x = snow_x + 0.06 * np.sin(t * 1.3 + snow_phase)
        fade = float(smoothstep(0.6, 1.6, t) * (1 - smoothstep(LOOP_SECONDS - 0.7, LOOP_SECONDS - 0.1, t)))
        add_world(np.stack([x, y, snow_z], -1), np.tile([0.0, 0.0, 1.0], (SNOWFLAKES, 1)), snow_colors, 1.0,
                  snow_ids, fade, 0.0, SNOW)
    return parts


# ===================== drawing it as text =====================

def render_scene(t):
    """turns la 3d scene into one brightness/color/depth value per text cell"""
    parts = build_scene(t)
    if not parts:
        return None
    pos, nrm, col, shadow, fade, flying, ids, glow, kind, shiny = [np.concatenate(x) for x in zip(*parts)]

    # lighting
    depth = pos[:, 2]
    facing = nrm[:, 2]
    nrm = np.where((facing < 0)[:, None], -nrm, nrm)
    facing = np.abs(facing)
    diffuse = np.maximum(nrm @ light, 0)
    shine = np.maximum(nrm @ shine_dir, 0) ** 22 * (kind == SOLID)
    bright = (0.25 + 0.95 * diffuse + 0.3 * (1 - facing) ** 2) * (0.25 + 0.75 * shadow) + 0.6 * glow
    bright = np.where(kind == SPARK, col.max(1) * 1.4 + 0.3 * glow, bright)   # sparks r js as bright as their color
    focus = 0.55 + 0.45 * np.clip((depth + 0.8) / 1.6, 0, 1)
    sheen = (0.55 * shine * shiny * np.clip(shadow, 0, 1))[:, None]
    lit_col = np.where((kind == SPARK)[:, None], col, col * bright[:, None] * 1.15)
    focus = np.where(kind == SPARK, 1.0, focus)                     # sparks dont get blurry in la back
    rgb = (lit_col + sheen + 0.25 * glow[:, None]) * (focus * fade)[:, None]
    final_bright = np.clip((bright * (0.35 + 0.65 * col.max(1)) + 0.45 * shine * shiny * shadow) * focus * fade, 0, 1)
    final_bright = np.where(kind == SPARK, np.clip(col.max(1) * 1.3 * fade, 0, 1), final_bright)

    # puts it onto la screen grid
    in_front = depth < CAMERA_DIST - 0.12
    persp = CAMERA_DIST / np.maximum(CAMERA_DIST - depth, 0.1)
    col_i = np.floor((WIDTH / 2 + pos[:, 0] * persp * ZOOM) / cell_w).astype(int)
    row_f = (CENTER_Y - pos[:, 1] * persp * ZOOM) / cell_h
    row_i = np.floor(row_f).astype(int)
    on_screen = in_front & (col_i >= 0) & (col_i < COLS) & (row_i >= 0) & (row_i < ROWS) & (fade > 0)
    visible = np.nonzero(on_screen)[0]
    cell = row_i[visible] * COLS + col_i[visible]

    # closest point wins each cell bru
    order = np.argsort(-depth[visible], kind="stable")
    cells, first = np.unique(cell[order], return_index=True)
    winner = visible[order[first]]

    n = ROWS * COLS
    bright_grid, color_grid, depth_grid = np.zeros(n), np.zeros((n, 3)), np.full(n, -3.0)
    flying_grid, id_grid, kind_grid, half_grid = np.zeros(n, bool), np.zeros(n, int), np.zeros(n, int), np.zeros(n, int)
    bright_grid[cells], color_grid[cells], depth_grid[cells] = final_bright[winner], rgb[winner], depth[winner]
    flying_grid[cells], id_grid[cells], kind_grid[cells] = flying[winner], ids[winner], kind[winner]
    half_grid[cells] = row_f[winner] % 1 >= 0.5                       # top or bottom half of la cell (for snow)
    shape = (ROWS, COLS)
    return (bright_grid.reshape(shape), color_grid.reshape(shape + (3,)), depth_grid.reshape(shape),
            flying_grid.reshape(shape), id_grid.reshape(shape), kind_grid.reshape(shape), half_grid.reshape(shape))


def find_edges(filled, depth):
    """outline cells get - / | \\ depending on which way la edge goes"""
    d = np.where(filled, depth, -3.0)
    padded = np.pad(d, 1, constant_values=-3.0)
    neighbors = [padded[1:-1, 2:], padded[1:-1, :-2], padded[2:, 1:-1], padded[:-2, 1:-1]]
    jump = np.max([np.abs(d - nb) for nb in neighbors], axis=0)
    edge = filled & (jump > 0.28) & ((jump > 1.8) | (d >= np.max(neighbors, axis=0)))
    grad_x = (padded[1:-1, 2:] - padded[1:-1, :-2]) / cell_w
    grad_y = (padded[2:, 1:-1] - padded[:-2, 1:-1]) / cell_h
    angle = np.degrees(np.arctan2(-grad_x, -grad_y)) % 180
    edge_char = np.select([(angle < 22.5) | (angle >= 157.5), angle < 67.5, angle < 112.5], ["-", "/", "|"], "\\")
    return edge, edge_char


def typed_text(t, rand):
    """blinking cursor -> types TYPED -> glitches out -> cursor again at la end"""
    row = int(CENTER_Y / cell_h)
    out = []
    cursor_on = (t * 2.2) % 1 < 0.55
    left = COLS // 2 - len(TYPED) // 2
    if t < 0.3:
        if cursor_on:
            out.append(("_", COLS // 2, row, TEXT_COLOR))
    elif t < 0.9:
        shown = int((t - 0.3) / 0.5 * len(TYPED)) + 1
        for i, char in enumerate(TYPED[:shown] + "_"):
            out.append((char, left + i, row, TEXT_COLOR))
    elif t < 1.3:
        fade = 1 - (t - 0.9) / 0.4
        for i, char in enumerate(TYPED):
            if rand.random() < 0.6:
                char = GLITCH_CHARS[rand.integers(len(GLITCH_CHARS))]
            if rand.random() < fade:
                v = int(255 * fade)
                out.append((char, left + i, row, (int(v * 0.55), v, int(v * 0.65))))
    elif t > LOOP_SECONDS - 0.6 and cursor_on:
        out.append(("_", COLS // 2, row, TEXT_COLOR))
    return out


glyphs = {}


def get_glyph(char, rgb):
    """renders each (character, color) once n reuses it so its not slow"""
    if (char, rgb) not in glyphs:
        glyphs[(char, rgb)] = font.render(char, True, rgb)
    return glyphs[(char, rgb)]


# ===================== main loop =====================

def main():
    rand = np.random.default_rng(5)
    lit_since = np.full((ROWS, COLS), np.inf)
    start = time.perf_counter()
    frame, prev_t = 0, 0.0
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                start = time.perf_counter()

        t = frame / RECORD_FPS if RECORDING else (time.perf_counter() - start) % LOOP_SECONDS
        if t < prev_t:              # loop started over
            lit_since[:] = np.inf
        prev_t = t

        screen.fill(BACKGROUND)
        to_draw = []
        result = render_scene(t)

        if result is not None:
            bright, colors, depth, flying, ids, kind, half = result
            filled = bright > 0.03
            edge, edge_char = find_edges(filled & ((kind == SOLID) | (kind == BULB)), depth)
            edge &= ~flying & (kind == SOLID)

            # picks a character for every cell
            chars = ramp_chars[np.clip((bright * (len(CHAR_RAMP) - 1)).astype(int), 0, len(CHAR_RAMP) - 1)]
            chars = np.where((bright > MESSAGE_SPOTS) & (kind == SOLID), message_grid, chars)
            chars = np.where(edge, edge_char, chars)
            chars = np.where(flying, message_letters[ids % len(message_letters)], chars)
            chars = np.where((kind == BULB) & ~flying, bulb_chars[(bright > 0.5).astype(int)], chars)
            chars = np.where(kind == SNOW, snow_chars[ids % len(snow_chars), half], chars)
            chars = np.where(kind == SPARK, spark_chars[np.clip((bright * 3).astype(int), 0, 2)], chars)
            colors = np.where(edge[..., None], colors * 1.25 + np.array(EDGE_TINT), colors)   # icy outlines

            # new cells glitch for a sec before they settle (only while la tree is growing)
            if t < 5.6:
                lit_since[filled & np.isinf(lit_since)] = t
                lit_since[~filled] = np.inf
                glitching = filled & ~flying & ((kind == SOLID) | (kind == BULB) | (kind == GROUND)) & ((t - lit_since) < settle_time)
                colors = np.where(glitching[..., None], colors * 0.5 + 0.45, colors)
            else:
                glitching = np.zeros_like(filled)

            colors = (np.clip(colors, 0, 1) * 255 // 10 * 10).astype(int)
            for r, c in zip(*(a.tolist() for a in np.nonzero(filled))):
                char = GLITCH_CHARS[rand.integers(len(GLITCH_CHARS))] if glitching[r, c] else str(chars[r, c])
                rgb = tuple(colors[r, c].tolist())
                if char == " " or rgb == (0, 0, 0):
                    continue
                to_draw.append((get_glyph(char, rgb), (c * cell_w, r * cell_h)))

        for char, c, r, rgb in typed_text(t, rand):
            to_draw.append((get_glyph(char, rgb), (c * cell_w, r * cell_h)))
        screen.blits(to_draw, doreturn=False)

        # glow: shrinks it + blurs it + adds it back on top yk
        for shrink in (5, 18):
            small = pygame.transform.smoothscale(screen, (WIDTH // shrink, HEIGHT // shrink))
            screen.blit(pygame.transform.smoothscale(small, (WIDTH, HEIGHT)), (0, 0),
                        special_flags=pygame.BLEND_ADD)

        pygame.display.flip()

        if RECORDING:
            pygame.image.save(screen, f"{FRAMES_FOLDER}/f_{frame:04d}.png")
            if frame + 1 >= int(LOOP_SECONDS * RECORD_FPS):
                pygame.quit()
                return
        else:
            clock.tick(60)
        frame += 1


if __name__ == "__main__":
    main()