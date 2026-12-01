# koi_feesh.py - kobai.exe
# two koi (one emerald, one pearl white) swim in on a dark pond, chase each other in circles
# n curl around each other into a yin yang shape. it locks in w a shockwave, they rise up outta
# la water inside a glowing ring n turn so u see em in 3d, then they set back down n swim off yk
#
# 100% my own code, built from scratch bru
#
#   run:     python koi_feesh/koi_feesh.py
#   record:  python koi_feesh/koi_feesh.py --record   (saves la png frames to frames_koi/)
#   keys:    SPACE = restart, ESC = quit
# How to run -> New Terminal -> Paste this :" & $HOME\.venv\Scripts\python.exe koi_feesh/koi_feesh.py  "
import math
import os
import sys
import time

print("art by @kobai.dao", flush=True)
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"    # hides la pygame hello message

import numpy as np
import pygame


# ===================== my settings =====================

MESSAGE = "kobai was here "         # shows on la brightest spots + flies out when it splits
TYPED = "kobai.exe"                 # la command that types itself at la start
CHAR_RAMP = ".:-+*xo%#@"            # dim -> bright characters
DECODE_CHARS = "01<>/\\|=+*#{}"     # random stuff that flickers before a spot settles
WATER_CHARS = " .-~="               # calm -> big ripple
SPARK_CHARS = ".+*"                 # dim -> bright sparkle
MESSAGE_SPOTS = 0.84                # how bright a spot gotta be to show la MESSAGE (higher = less of it)
BACKGROUND = (0, 0, 0)              # 0-255
TEXT_COLOR = (200, 255, 225)        # 0-255

# la emerald koi (0-1)
EMERALD_KOI = [[0.10, 0.80, 0.42], [0.04, 0.55, 0.26], [0.02, 0.38, 0.18]]   # head -> tail
EMERALD_BELLY = [0.45, 0.95, 0.68]  # lighter underneath
EMERALD_MARKS = [0.01, 0.20, 0.09]  # darker koi patches
EMERALD_FINS = [0.30, 0.90, 0.55]   # see-thru fins

# la pearl white koi
PEARL_KOI = [[1.00, 1.00, 1.00], [0.94, 0.99, 0.96], [0.86, 0.94, 0.90]]
PEARL_BELLY = [1.00, 1.00, 1.00]
PEARL_MARKS = [0.05, 0.62, 0.30]    # big emerald patches like a kohaku but green
PEARL_TANCHO = [0.08, 0.75, 0.38]   # la round spot on its head
PEARL_FINS = [0.85, 0.98, 0.90]

EYE_COLOR = [0.02, 0.05, 0.03]
RIM_GLOW = [0.45, 1.00, 0.70]       # mint glow on la edges
RIM_WARM = [1.00, 0.70, 0.36]       # warm gold backlight on la edges (makes em look 3d)
WATER_DARK = [0.02, 0.10, 0.09]
WATER_LIGHT = [0.40, 0.95, 0.75]
FIREFLY_COLORS = [[0.55, 1.00, 0.65], [0.90, 1.00, 0.92], [0.20, 0.90, 0.45]]
RING_COLOR = [0.60, 1.00, 0.78]     # orbit ring
FLASH_COLOR = [0.85, 1.00, 0.90]    # lock-in flash + shockwave

FIREFLIES = 45
RING_SPARKS = 420

# ===================== screen / timing =====================

WIDTH, HEIGHT = 960, 760
FONT_SIZE = 10
RECORD_FPS = 30
LOOP_SECONDS = 16.0

RECORDING = "--record" in sys.argv
FRAMES_FOLDER = "frames_koi"

# when stuff happens (secs)
FISH_IN_AT = 2.2                    # koi swim in
CRUISE_AT = 4.4                     # done swimming in, now they js cruise around la pond chasing each other
CURL_AT = 8.6                       # start curling around each other
LOCK_AT = 9.8                       # in position. shockwave
RISE_AT, RISEN_AT = 10.0, 10.7      # comes up outta la water
LAND_AT, LANDED_AT = 12.0, 12.6     # sets back down
SPLIT_AT, SPLIT_DONE = 12.7, 13.6   # break apart
GONE_AT = 15.4                      # they swam off

# ===================== camera / shapes =====================

CAMERA_TILT = math.radians(50)      # how much we look down at la pond
CAMERA_DIST = 6.0
ZOOM = 300                          # how big everything is
CENTER_Y = HEIGHT * 0.50
LIGHT_DIR = np.array([-0.45, 0.80, 0.40])

BODY_LEN = 1.55                     # koi body length
TAIL_LEN = 0.28                     # how long la tail fin is
KOI_WIDTH = 0.35                    # how fat la koi are (big round heads)
HOVER = 0.08                        # how high they float when they rise
CRUISE_SIZE = 0.88                  # how big a circle they swim in while cruising
SWIM_SPEED = 1.15                   # how fast they go around (higher = faster)
SIDE_SWAY = 0.35                    # how much they sway side to side while theyre up (0 = none)
RING_SIZE = 1.10                    # orbit ring radius


# ===================== window + text grid =====================

if RECORDING:
    os.makedirs(FRAMES_FOLDER, exist_ok=True)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("koi_feesh.py")
font = pygame.font.SysFont("consolas,menlo,dejavusansmono,liberationmono,couriernew", FONT_SIZE, bold=True)
cell_w, cell_h = font.size("M")
COLS, ROWS = WIDTH // cell_w, HEIGHT // cell_h

letters = [c for c in MESSAGE if c != " "]
message_grid = np.array([[MESSAGE[(r * COLS + c) % len(MESSAGE)] for c in range(COLS)] for r in range(ROWS)])
rand_grid = np.random.default_rng(3).random((ROWS, COLS))   # random number per cell (for sparkles n decode)

SOLID, SPARK, LETTER = 0, 1, 2      # what kinda thing each point is


# ===================== lil math helpers =====================

def ease(start, end, x):
    """0 before start, 1 after end, smooth in between"""
    k = np.clip((x - start) / (end - start), 0.0, 1.0)
    return k * k * (3 - 2 * k)


def mix(a, b, k):
    return a + (b - a) * k


def turn_around(axis, ang):
    """rotation matrix that turns stuff around any axis"""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    x, y, z = axis
    c, s, C = math.cos(ang), math.sin(ang), 1 - math.cos(ang)
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def color_walk(stops, k):
    """walks thru a list of colors as k goes 0 -> 1"""
    stops = np.array(stops, float)
    pos = np.clip(k, 0, 1) * (len(stops) - 1)
    i = np.minimum(pos.astype(int), len(stops) - 2)
    f = (pos - i)[..., None]
    return stops[i] * (1 - f) + stops[i + 1] * f


def surface_normals(grid):
    """which way each point on a (rows, cols, 3) surface is facing"""
    n = np.cross(np.gradient(grid, axis=0), np.gradient(grid, axis=1))
    return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)


# camera: looks down at la pond from up front
cos_e, sin_e = math.cos(CAMERA_TILT), math.sin(CAMERA_TILT)
to_camera = np.array([[1, 0, 0], [0, cos_e, -sin_e], [0, sin_e, cos_e]])   # world -> camera space
view_dir = np.array([0.0, sin_e, cos_e])                                   # points at la camera
camera_up = np.array([0.0, cos_e, -sin_e])
light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
half_way = (light + view_dir) / np.linalg.norm(light + view_dir)
back_light = to_camera.T @ np.array([0.75, 0.25, -0.6])       # comes from behind on la right
back_light = back_light / np.linalg.norm(back_light)

# lying flat on la water: local x -> right, local y -> away from u, local z -> up
FLAT = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]])


# ===================== swimming path =====================

# how fast they go around (radians per sec) at each moment
time_grid = np.linspace(0, LOOP_SECONDS, 3001)
spin_rate = (SWIM_SPEED + 0.4 * (1 - ease(FISH_IN_AT, CRUISE_AT, time_grid))       # faster while swimming in
             - 0.55 * ease(CURL_AT, LOCK_AT, time_grid) + 0.9 * ease(LAND_AT, SPLIT_DONE, time_grid))
angle_grid = 0.6 + np.concatenate([[0], np.cumsum(spin_rate[:-1] * np.diff(time_grid))])


def swim_angle(t):
    """where la emerald koi's nose is around la circle (la white one is always across from it)"""
    return float(np.interp(t, time_grid, angle_grid))


def swim_radius(t):
    """spirals in from off screen, cruises round la pond, tightens up to curl, then spirals back out"""
    coming_in = CRUISE_SIZE + (4.2 - CRUISE_SIZE) * (1 - ease(FISH_IN_AT, CRUISE_AT, t)) ** 1.5
    drifting = 0.08 * math.sin(t * 0.9) * float(ease(CRUISE_AT - 0.5, CRUISE_AT + 0.5, t))   # lil wider n tighter
    cruising = coming_in + drifting
    return float(mix(cruising, 0.62, ease(CURL_AT - 0.8, CURL_AT + 0.6, t))) + 4.2 * float(ease(SPLIT_AT + 0.2, GONE_AT, t)) ** 1.3


def curled(t):
    """0 = swimming in a circle, 1 = curled around each other in la yin yang shape"""
    return float(ease(CURL_AT, LOCK_AT, t) * (1 - ease(SPLIT_AT, SPLIT_DONE, t)))


def pose(t):
    """la big turn for everything: lying on la water, rising up, turning around so u see em in 3d"""
    up = float(ease(RISE_AT, RISEN_AT, t) * (1 - ease(LAND_AT, LANDED_AT, t)))
    tilt = turn_around([1, 0, 0], (math.pi / 2 - CAMERA_TILT) * 0.85 * up)     # stands up to face u
    wobble = turn_around([1, 0, 0], 0.18 * math.sin(t * 1.3) * up)             # lil floaty tilt
    showcase = turn_around(camera_up, SIDE_SWAY * math.sin((t - RISEN_AT) * 1.2) * up)        # gentle sway, no full spin
    return showcase @ wobble @ tilt @ FLAT, np.array([0.0, HOVER * up, 0.0]), up


# ===================== la koi =====================

TOTAL_LEN = BODY_LEN + TAIL_LEN
PATH = np.linspace(0, TOTAL_LEN, 300)              # distance from la nose along each koi

# yin yang spot: each koi curls from its head near la middle around la outside to its tail
u = np.linspace(0, 1.25, 900)
curve = np.stack([(0.47 + 0.30 * u) * np.cos(math.pi / 2 + 0.30 - math.pi * u),
                  (0.47 + 0.30 * u) * np.sin(math.pi / 2 + 0.30 - math.pi * u)], -1)
curve_len = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(curve, axis=0), axis=1))])
CURL_PATH = np.stack([np.interp(PATH, curve_len, curve[:, 0]), np.interp(PATH, curve_len, curve[:, 1])], -1)
CURL_HEAD_ANGLE = math.atan2(CURL_PATH[0, 1], CURL_PATH[0, 0])

BODY_STEPS, AROUND = 210, 66
b = np.linspace(0, 1, BODY_STEPS)[:, None]                 # 0 = nose, 1 = where la tail starts
around = np.linspace(0, 2 * math.pi, AROUND)[None, :]       # around la body (pi/2 = la back)

# koi shape from above: round head, widest up front, skinny right before la tail
head = np.sqrt(np.clip(1 - (1 - np.clip(b / 0.20, 0, 1)) ** 2, 0, 1))
taper = 0.10 + 0.90 * np.cos(np.pi / 2 * np.clip((b - 0.20) / 0.80, 0, 1)) ** 1.2
body_w = KOI_WIDTH * np.where(b < 0.20, head, taper)
body_h = 0.78 * body_w                                       # nice n chunky


def blobs(x, y, seed):
    """smooth wavy noise for la koi patches"""
    return (np.sin(6.5 * x + seed) * np.cos(2.6 * y + 1.7 * seed) + 0.55 * np.sin(12.0 * x + 3.1 * y + 2 * seed)
            + 0.35 * np.cos(17.0 * x - 2.0 * y + seed))


def skin(base, belly, marks, seed, tancho=None):
    """koi skin: gradient, lighter belly, patches, scale shimmer (n la head spot for la white one)"""
    col = color_walk(base, b * np.ones_like(around))
    under = np.clip(-np.sin(around), 0, 1) ** 0.8                     # belly side
    col = col * (1 - under[..., None] * 0.6) + np.array(belly) * (under[..., None] * 0.6)
    patch = (blobs(b, around, seed) > 0.62) & (b > 0.18) & (np.sin(around) > -0.2)
    col = np.where(patch[..., None], col * 0.25 + np.array(marks) * 0.75, col)
    if tancho is not None:                                            # round spot on top of la head
        d = np.hypot((b - 0.11) / 0.07, (around - math.pi / 2) / 0.75)
        col = np.where((d < 1)[..., None], np.array(tancho) * np.ones_like(col), col)
    scales = 0.86 + 0.14 * np.sin(95 * b + 6 * around) * np.sin(95 * b - 6 * around)
    return col * scales[..., None]


KOI = [dict(skin=skin(EMERALD_KOI, EMERALD_BELLY, EMERALD_MARKS, 1.0), fins=np.array(EMERALD_FINS)),
       dict(skin=skin(PEARL_KOI, PEARL_BELLY, PEARL_MARKS, 4.0, tancho=PEARL_TANCHO), fins=np.array(PEARL_FINS))]

TAIL_STEPS, TAIL_ACROSS = 40, 25
tail_f = np.linspace(0, 1, TAIL_STEPS)[:, None]              # 0 = base of la tail, 1 = tip
tail_c = np.linspace(-1, 1, TAIL_ACROSS)[None, :]            # side to side
tail_rays = 0.55 + 0.45 * np.cos(tail_c * math.pi * 5) ** 2   # lil lines in la fin

FIN_STEPS, FIN_FAN = 16, 14
fin_r = np.linspace(0, 1, FIN_STEPS)[:, None]
fin_s = np.linspace(-1, 1, FIN_FAN)[None, :]
fin_rays = 0.55 + 0.45 * np.cos(fin_s * math.pi * 3) ** 2

eye_a = np.linspace(0, 2 * math.pi, 18, endpoint=False)
eye_b = np.linspace(0.3, math.pi - 0.3, 7)


def along(spine, normal, dist):
    """position + side direction at some distance down la koi"""
    p = np.stack([np.interp(dist, PATH, spine[:, 0]), np.interp(dist, PATH, spine[:, 1])], -1)
    n = np.stack([np.interp(dist, PATH, normal[:, 0]), np.interp(dist, PATH, normal[:, 1])], -1)
    return p, n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)


def koi_spine(f, t):
    """la line down la middle of a koi: swim circle -> curled spot, plus la swimming wiggle"""
    k = curled(t)
    a, r = swim_angle(t) + f * math.pi, swim_radius(t)
    swim = np.stack([r * np.cos(a - PATH / r), r * np.sin(a - PATH / r)], -1)
    turn = a - CURL_HEAD_ANGLE
    c, sn = math.cos(turn), math.sin(turn)
    curl = CURL_PATH @ np.array([[c, sn], [-sn, c]])
    spine = mix(swim, curl, k)
    tangent = np.gradient(spine, axis=0)
    normal = np.stack([-tangent[:, 1], tangent[:, 0]], -1)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-9
    wiggle = (0.015 + 0.07 * (PATH / TOTAL_LEN) ** 1.6) * np.sin(6.5 * PATH - 8.5 * t + f)   # swims like a real fish
    spine = spine + normal * wiggle[:, None]
    tangent = np.gradient(spine, axis=0)
    normal = np.stack([-tangent[:, 1], tangent[:, 0]], -1)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-9
    return spine, normal


def build_fish(t):
    """both koi as points w colors n normals in world space"""
    turn, lift, up = pose(t)
    k = curled(t)
    flash = 1.0 * math.exp(-((t - LOCK_AT) / 0.18) ** 2)
    pts, nrms, cols = [], [], []

    def add_grid(local, col):
        grid = local @ turn.T + lift
        pts.append(grid.reshape(-1, 3))
        nrms.append(surface_normals(grid).reshape(-1, 3))
        cols.append(np.broadcast_to(col, grid.shape).reshape(-1, 3))

    for f, koi in enumerate(KOI):
        spine, normal = koi_spine(f, t)
        z_up = np.array([0.0, 0.0, 1.0])

        # la body: a round tube that gets skinny toward la tail
        p, n = along(spine, normal, b[:, 0] * BODY_LEN)
        side = np.cos(around)[..., None] * body_w[..., None] * n[:, None, :]
        body = np.concatenate([p[:, None, :] + side, (np.sin(around) * body_h)[..., None]], -1)
        add_grid(body, koi["skin"])

        # dorsal fin: lil ridge down la back
        dorsal_b = np.linspace(0.32, 0.72, 40)[:, None]
        dp, _ = along(spine, normal, dorsal_b[:, 0] * BODY_LEN)
        top = np.interp(dorsal_b[:, 0], b[:, 0], body_h[:, 0])[:, None]
        rise = np.linspace(0, 1, 4)[None, :] * 0.07 * np.sin(np.pi * (dorsal_b - 0.32) / 0.40)
        dorsal = np.concatenate([np.broadcast_to(dp[:, None, :], (40, 4, 2)), (top + rise)[..., None]], -1)
        add_grid(dorsal, koi["fins"] * 0.8)

        # long flowy tail fin w a fork, waving
        reach = tail_f * (1 - 0.35 * (1 - np.abs(tail_c)) * tail_f)              # middle is shorter = fork
        tp, tn = along(spine, normal, BODY_LEN - 0.03 + reach * TAIL_LEN)
        span = 0.02 + 0.20 * tail_f ** 0.9
        wave = 0.07 * np.sin(5 * tail_f - 8 * t + f) * tail_f
        tail = np.concatenate([tp + tn * (tail_c * span)[..., None], (wave + 0 * tail_c)[..., None]], -1)
        add_grid(tail, (koi["fins"] * (0.85 + 0.5 * tail_rays)[..., None]) * (1 - 0.2 * tail_f[..., None]))

        # pectoral (big) n pelvic (small) fins, flapping
        for at, size, phase in ((0.30, 0.20, 0.0),):                        # pectoral fins
            bp, bn = along(spine, normal, np.array([at * BODY_LEN]))
            bp, bn = bp[0], bn[0]
            ti = np.interp(at * BODY_LEN, PATH, np.arange(len(PATH))).astype(int)
            back = spine[min(ti + 1, len(PATH) - 1)] - spine[max(ti - 1, 0)]
            back = -back / (np.linalg.norm(back) + 1e-9)
            wb = float(np.interp(at, b[:, 0], body_w[:, 0]))
            for out in (-1, 1):
                flap = 0.35 * math.sin(t * 6 + phase + out)
                base_dir = math.atan2(*(out * bn * 0.75 + back * 0.65)[::-1])
                ang = base_dir + fin_s * 0.55 + out * flap
                fx = bp[0] + out * bn[0] * wb * 0.8 + fin_r * size * np.cos(ang)
                fy = bp[1] + out * bn[1] * wb * 0.8 + fin_r * size * np.sin(ang)
                fz = -0.02 - 0.05 * fin_r ** 2 + 0 * fin_s
                add_grid(np.stack([fx, fy, fz], -1), koi["fins"] * (0.7 + 0.4 * fin_rays)[..., None])

        # eyes on both sides of la head
        ep, en = along(spine, normal, np.array([0.07 * BODY_LEN]))
        we = float(np.interp(0.07, b[:, 0], body_w[:, 0]))
        he = float(np.interp(0.07, b[:, 0], body_h[:, 0]))
        for out in (-1, 1):
            centre = np.array([*(ep[0] + out * en[0] * we * 0.62), he * 0.55])
            ball = np.stack([np.sin(eye_b)[:, None] * np.cos(eye_a)[None, :], np.sin(eye_b)[:, None] * np.sin(eye_a)[None, :],
                             np.cos(eye_b)[:, None] * np.ones_like(eye_a)[None, :]], -1) * 0.05
            add_grid(centre + ball, np.array(EYE_COLOR))

    pts, nrms, cols = np.concatenate(pts), np.concatenate(nrms), np.concatenate(cols)
    angle = swim_angle(t)
    return pts, nrms, cols, np.full(len(pts), flash), (turn, lift, angle, k)


# ===================== sparkles: fireflies, orbit ring, shockwave, letters =====================

rng = np.random.default_rng(7)
fly_base = rng.uniform([-3.2, 0.2, -2.6], [3.2, 2.2, 1.6], (FIREFLIES, 3))
fly_wobble = rng.uniform(0.6, 1.4, (FIREFLIES, 3))
fly_phase = rng.uniform(0, 2 * math.pi, (FIREFLIES, 3))
fly_color = np.array(FIREFLY_COLORS)[rng.integers(0, len(FIREFLY_COLORS), FIREFLIES)]

ring_a = np.linspace(0, 2 * math.pi, RING_SPARKS, endpoint=False)
ring_tail = (np.arange(RING_SPARKS) * 3 / RING_SPARKS) % 1            # 3 comets chasing each other

LETTER_COUNT = 140
seam_u = rng.uniform(0, 1, LETTER_COUNT)
letter_push = rng.normal(size=(LETTER_COUNT, 3)) * np.array([0.9, 0.9, 0.5])
letter_life = rng.uniform(1.0, 1.7, LETTER_COUNT)
letter_col = np.where((rng.random(LETTER_COUNT) < 0.5)[:, None], PEARL_BELLY, RING_COLOR)


def build_sparks(t, info):
    turn, lift, angle, k = info
    pts, cols, kinds, ids = [], [], [], []

    # fireflies drifting around
    show = float(ease(1.8, 3.0, t) * (1 - ease(LOOP_SECONDS - 0.7, LOOP_SECONDS, t)))
    if show > 0:
        p = fly_base + 0.35 * np.sin(t * fly_wobble * 0.7 + fly_phase)
        glow = (0.5 + 0.5 * np.sin(t * fly_wobble[:, 0] * 2.3 + fly_phase[:, 1])) ** 3 * show
        pts.append(p)
        cols.append(fly_color * glow[:, None])
        kinds.append(np.full(FIREFLIES, SPARK))
        ids.append(np.arange(FIREFLIES))

    # orbit ring w 3 comets
    ring_show = float(ease(LOCK_AT, LOCK_AT + 0.4, t) * (1 - ease(LANDED_AT, SPLIT_AT + 0.3, t)))
    if ring_show > 0:
        speed_up = float(ease(RISEN_AT, RISEN_AT + 0.6, t) * (1 - ease(LAND_AT - 0.4, LAND_AT, t)))
        a = ring_a + t * (1.0 + 3.0 * speed_up)
        r = mix(0.9, RING_SIZE, float(ease(LOCK_AT, LOCK_AT + 0.5, t)))
        lane = (np.arange(RING_SPARKS) % 3 - 1) * 0.035                  # 3 lanes = thicker ring
        local = np.stack([(r + lane) * np.cos(a), (r + lane) * np.sin(a), np.zeros(RING_SPARKS)], -1)
        bright = (0.25 + 0.75 * ring_tail ** 3) * ring_show
        pts.append(local @ turn.T + lift)
        cols.append(np.outer(bright, RING_COLOR))
        kinds.append(np.full(RING_SPARKS, SPARK))
        ids.append(np.arange(RING_SPARKS))

    # shockwave when it locks in
    age = t - LOCK_AT
    if 0 < age < 0.9:
        a = np.linspace(0, 2 * math.pi, 220, endpoint=False)
        r = 1.0 + 3.0 * float(ease(0, 1, age / 0.9))
        local = np.stack([r * np.cos(a), r * np.sin(a), np.zeros(220)], -1)
        pts.append(local @ turn.T + lift)
        cols.append(np.tile(np.array(FLASH_COLOR) * (1 - age / 0.9) ** 1.5, (220, 1)))
        kinds.append(np.full(220, SPARK))
        ids.append(np.arange(220))

    # "kobai was here" bursts outta la middle when they break apart
    age = t - SPLIT_AT
    if 0 < age < 1.7:
        spot = seam_u * 2 * math.pi
        local = np.stack([0.35 * np.cos(spot), 0.35 * np.sin(spot), np.zeros(LETTER_COUNT)], -1)
        local = local + letter_push * age * (1 - 0.25 * age)
        world = local @ turn.T + lift + np.array([0, 0.45 * age, 0])          # drifts up a lil
        fade = np.clip(1 - age / letter_life, 0, 1)
        pts.append(world)
        cols.append(letter_col * fade[:, None])
        kinds.append(np.full(LETTER_COUNT, LETTER))
        ids.append(np.arange(LETTER_COUNT))

    if not pts:
        return None
    return np.concatenate(pts), np.concatenate(cols), np.concatenate(kinds), np.concatenate(ids)


# ===================== la pond =====================

px = (np.arange(COLS) * cell_w + cell_w / 2 - WIDTH / 2) / ZOOM
py = (CENTER_Y - (np.arange(ROWS) * cell_h + cell_h / 2)) / ZOOM
sx, sy = np.meshgrid(px, py)
ray_y = sy * cos_e - CAMERA_DIST * sin_e                       # shoot a ray from la camera thru each cell
hits = ray_y < 0
hit_t = np.where(hits, -CAMERA_DIST * sin_e / np.where(hits, ray_y, -1), 0)
water_x = sx * hit_t
water_z = CAMERA_DIST * cos_e + (-sy * sin_e - CAMERA_DIST * cos_e) * hit_t
water_r = np.hypot(water_x, water_z)
pond_edge = hits * (1 - ease(2.4, 3.6, water_r))


def koi_nose(t, f):
    """where a koi's nose is on la water (for la wake ripples)"""
    a, r = swim_angle(t) + f * math.pi, swim_radius(t)
    return r * math.cos(a), -r * math.sin(a)


def pond_light(t):
    """how bright la water is in each cell: ripples from la koi + la big shockwaves"""
    b = np.zeros((ROWS, COLS))
    sources = [(0.0, 0.0, LOCK_AT, 0.7, 1.5, 1.2), (0.0, 0.0, LANDED_AT - 0.25, 0.5, 1.3, 1.0)]
    step = 0.2
    now = math.floor(t / step) * step
    for j in range(1, 13):                                      # wake ripples behind each koi
        t0 = now - j * step
        if FISH_IN_AT < t0 < GONE_AT:
            strength = 0.4 * (1 - curled(t0)) * (1 - float(ease(RISE_AT, RISEN_AT, t0) * (1 - ease(LAND_AT, LANDED_AT, t0))))
            for f in (0, 1):
                x0, z0 = koi_nose(t0, f)
                sources.append((x0, z0, t0, strength, 0.6, 1.0))
    for x0, z0, t0, amp, speed, fade_time in sources:
        age = t - t0
        if age <= 0 or age > 3 * fade_time or amp <= 0:
            continue
        d = np.hypot(water_x - x0, water_z + 0 - z0)
        ring = amp * math.exp(-age / fade_time) * (np.exp(-((d - speed * age) / 0.06) ** 2)
                                                  + 0.5 * np.exp(-((d - 0.7 * speed * age) / 0.05) ** 2))
        b += ring
    glints = (rand_grid > 0.985) * (0.12 + 0.1 * np.sin(t * 2 + rand_grid * 90))   # lil reflections
    show = float(ease(1.6, 2.6, t) * (1 - ease(LOOP_SECONDS - 0.6, LOOP_SECONDS, t)))
    return (b + glints) * pond_edge * show


# ===================== drawing =====================

def render(t):
    """everything -> one character + color per cell"""
    pts, nrms, cols, glow, info = build_fish(t) if FISH_IN_AT < t < GONE_AT + 0.3 else (None,) * 4 + ((np.eye(3), np.zeros(3), 0.0, 0.0),)
    sparks = build_sparks(t, info)

    all_pts, all_rgb, all_light, all_kind, all_id = [], [], [], [], []
    if pts is not None:
        facing = nrms @ view_dir
        nrms = np.where((facing < 0)[:, None], -nrms, nrms)
        facing = np.abs(facing)
        diffuse = np.maximum(nrms @ light, 0)
        shine = np.maximum(nrms @ half_way, 0) ** 40
        rim = (1 - facing) ** 2.5
        warm = (1 - facing) ** 1.0 * np.maximum(nrms @ back_light, 0) ** 0.8 * 1.5   # gold glow sneaking round la back edge
        rgb = (cols * (0.18 + 1.0 * diffuse)[:, None] + 0.7 * shine[:, None]
               + 0.25 * rim[:, None] * RIM_GLOW + 0.9 * warm[:, None] * RIM_WARM + 0.5 * glow[:, None] * FLASH_COLOR)
        lum = (0.10 + 0.8 * diffuse + 0.6 * shine + 0.2 * rim + 0.5 * warm + glow) * (0.4 + 0.6 * cols.max(1))
        all_pts.append(pts), all_rgb.append(rgb), all_light.append(lum)
        all_kind.append(np.full(len(pts), SOLID)), all_id.append(np.zeros(len(pts), int))
    if sparks is not None:
        p, c, k, i = sparks
        all_pts.append(p), all_rgb.append(c * 1.3), all_light.append(c.max(1) * 1.3)
        all_kind.append(k), all_id.append(i)
    if not all_pts:
        return None

    pts, rgb, lum = np.concatenate(all_pts), np.concatenate(all_rgb), np.concatenate(all_light)
    kind, ids = np.concatenate(all_kind), np.concatenate(all_id)

    # project onto la screen
    cam = pts @ to_camera.T
    persp = CAMERA_DIST / np.maximum(CAMERA_DIST - cam[:, 2], 0.2)
    col = ((WIDTH / 2 + cam[:, 0] * persp * ZOOM) // cell_w).astype(int)
    row = ((CENTER_Y - cam[:, 1] * persp * ZOOM) // cell_h).astype(int)
    keep = (cam[:, 2] < CAMERA_DIST - 0.3) & (col >= 0) & (col < COLS) & (row >= 0) & (row < ROWS) & (lum > 0.02)
    idx = np.nonzero(keep)[0]
    cell = row[idx] * COLS + col[idx]
    order = np.lexsort((-cam[idx, 2], cell))                  # closest one in each cell wins
    cell, idx = cell[order], idx[order]
    cells, first = np.unique(cell, return_index=True)
    win = idx[first]

    n = ROWS * COLS
    light_grid, color_grid = np.zeros(n), np.zeros((n, 3))
    kind_grid, id_grid = np.full(n, -1), np.zeros(n, int)
    light_grid[cells], color_grid[cells], kind_grid[cells], id_grid[cells] = lum[win], rgb[win], kind[win], ids[win]
    return light_grid.reshape(ROWS, COLS), color_grid.reshape(ROWS, COLS, 3), kind_grid.reshape(ROWS, COLS), id_grid.reshape(ROWS, COLS)


def outline(solid):
    """picks - | / \\ for la edge of la shape based on which side is inside"""
    pad = np.pad(solid.astype(int), 1)
    gx = pad[1:-1, 2:] - pad[1:-1, :-2]
    gy = pad[2:, 1:-1] - pad[:-2, 1:-1]
    edge = solid & ((pad[1:-1, 2:] == 0) | (pad[1:-1, :-2] == 0) | (pad[2:, 1:-1] == 0) | (pad[:-2, 1:-1] == 0))
    chars = np.where(gy == 0, "|", np.where(gx == 0, "-", np.where(gx * gy > 0, "/", "\\")))
    return edge, chars


def intro_text(t, rand):
    """cursor -> types TYPED -> holds -> glitches away -> cursor at la end"""
    row = int(CENTER_Y / cell_h)
    left = COLS // 2 - len(TYPED) // 2
    cursor = "_" if (t * 2.2) % 1 < 0.55 else " "
    out = []
    if t < 0.3:
        out.append((cursor, COLS // 2, row, TEXT_COLOR))
    elif t < 1.2:
        shown = int((t - 0.3) / 0.9 * len(TYPED)) + 1
        for i, ch in enumerate(TYPED[:shown] + "_"):
            out.append((ch, left + i, row, TEXT_COLOR))
    elif t < 2.0:
        for i, ch in enumerate(TYPED + cursor):
            out.append((ch, left + i, row, TEXT_COLOR))
    elif t < 2.45:
        fade = 1 - (t - 2.0) / 0.45
        for i, ch in enumerate(TYPED):
            if rand.random() < 1 - fade * 0.8:
                ch = DECODE_CHARS[rand.integers(len(DECODE_CHARS))]
            if rand.random() < fade + 0.2:
                g = int(255 * fade)
                out.append((ch, left + i, row, (int(g * 0.5), g, int(g * 0.75))))
    elif t > LOOP_SECONDS - 0.6:
        out.append((cursor, COLS // 2, row, TEXT_COLOR))
    return out


glyphs = {}


def get_glyph(ch, rgb):
    """renders each (character, color) once n reuses it so its not slow"""
    if (ch, rgb) not in glyphs:
        glyphs[(ch, rgb)] = font.render(ch, True, rgb)
    return glyphs[(ch, rgb)]


# ===================== main loop =====================

def main():
    rand = np.random.default_rng(5)
    seen_at = np.full((ROWS, COLS), np.inf)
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
            seen_at[:] = np.inf
        prev_t = t

        screen.fill(BACKGROUND)
        to_draw = []

        # la pond in la back
        water = pond_light(t)
        wchars = np.array(list(WATER_CHARS))[np.clip((water * 6).astype(int), 0, len(WATER_CHARS) - 1)]
        wcol = color_walk([WATER_DARK, WATER_LIGHT], np.clip(water * 1.6, 0, 1)) * np.clip(water * 3 + 0.3, 0, 1)[..., None]

        result = render(t)
        if result is not None:
            light_grid, color_grid, kind_grid, id_grid = result
        else:
            light_grid, color_grid, kind_grid, id_grid = np.zeros((ROWS, COLS)), np.zeros((ROWS, COLS, 3)), np.full((ROWS, COLS), -1), np.zeros((ROWS, COLS), int)

        solid = kind_grid == SOLID
        edge, edge_chars = outline(solid)
        chars = np.array(list(CHAR_RAMP))[np.clip((light_grid * (len(CHAR_RAMP) - 1)).astype(int), 0, len(CHAR_RAMP) - 1)]
        chars = np.where(solid & (light_grid > MESSAGE_SPOTS), message_grid, chars)
        chars = np.where(edge, edge_chars, chars)
        chars = np.where(kind_grid == SPARK, np.array(list(SPARK_CHARS))[np.clip((light_grid * 3).astype(int), 0, 2)], chars)
        chars = np.where(kind_grid == LETTER, np.array(letters)[id_grid % len(letters)], chars)
        colors = np.where(edge[..., None], color_grid * 1.15 + np.array(RIM_GLOW) * 0.25, color_grid)

        # new spots flicker random characters for a sec while la koi swim in (digital decode look)
        seen_at[solid & np.isinf(seen_at)] = t
        seen_at[~solid] = np.inf
        decoding = solid & (t < FISH_IN_AT + 1.2) & ((t - seen_at) < 0.1 + rand_grid * 0.25)

        colors = (np.clip(colors, 0, 1) * 255 // 8 * 8).astype(int)
        wcol = (np.clip(wcol, 0, 1) * 255 // 8 * 8).astype(int)
        for r in range(ROWS):
            for c in range(COLS):
                if kind_grid[r, c] >= 0:
                    ch = DECODE_CHARS[rand.integers(len(DECODE_CHARS))] if decoding[r, c] else str(chars[r, c])
                    rgb = tuple(colors[r, c].tolist())
                else:
                    ch, rgb = str(wchars[r, c]), tuple(wcol[r, c].tolist())
                if ch == " " or rgb == (0, 0, 0):
                    continue
                to_draw.append((get_glyph(ch, rgb), (c * cell_w, r * cell_h)))

        for ch, c, r, rgb in intro_text(t, rand):
            if ch != " ":
                to_draw.append((get_glyph(ch, rgb), (c * cell_w, r * cell_h)))
        screen.blits(to_draw, doreturn=False)

        # glow: shrinks it + blurs it + adds it back on top yk
        for shrink in (4, 14):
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
