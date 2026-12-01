# la_flower.py - kobai.exe
# its a 3d flower made outta ascii characters bru. it types a command, blooms,
# sways around n then la wind blows it apart into flying letters yk
#
#   run:     python la_flower/la_flower.py
#   record:  python la_flower/la_flower.py --record   (saves la png frames to frames_flower/)
#   keys:    SPACE = restart, ESC = quit
# How to run -> New Terminal -> Paste this :" & $HOME\.venv\Scripts\python.exe la_flower/la_flower.py  "
import math
import os
import sys
import time

import numpy as np
import pygame


# ===================== my settings =====================

MESSAGE = "kobai was here "        # shows up on la brightest spots + la flying letters
TYPED = "kobai.exe"                # la command that types itself at la start
TYPE_TIME = 0.9                    # how many secs it takes to type it out (was 0.55)
INTRO_HOLD = 1.5                   # js extra secs it chills on screen before la flower pops up
CHAR_RAMP = ".:-=+*#%@"           # dim -> bright characters (no letters so la shading looks clean fr)
GLITCH_CHARS = "01<>{}[]#$%&*+=?!ABXZ:P"

BACKGROUND = (0, 0, 0)             # 0-255
TEXT_COLOR = (220, 230, 255)       # 0-255
MESSAGE_SPOTS = 0.92               # how bright a spot gotta be to show la MESSAGE (higher = less of it)

# petal colors from la base of la petal to la tip (0-1)
PETAL_COLORS = [
    [0.55, 0.03, 0.10],   # deep crimson
    [0.85, 0.07, 0.15],   # red
    [0.95, 0.22, 0.30],   # rose red
    [1.00, 0.52, 0.58],   # soft rose
    [1.00, 0.78, 0.80],   # blush tip
]
CENTER_INNER = [1.00, 0.88, 0.40]   # middle of la flower (gold)
CENTER_OUTER = [0.95, 0.55, 0.10]   # edge of la center (orange)

STEM_COLORS = [[0.04, 0.25, 0.08], [0.18, 0.55, 0.20]]   # stem bottom -> top
LEAF_COLORS = [[0.04, 0.30, 0.08], [0.30, 0.72, 0.28]]   # leaf base -> tip

# ===================== screen / timing =====================

WIDTH, HEIGHT = 960, 760
FONT_SIZE = 10
RECORD_FPS = 30
INTRO_SHIFT = (TYPE_TIME - 0.55) + INTRO_HOLD   # how much later la flower starts
LOOP_SECONDS = 10.0 + INTRO_SHIFT               # longer loop so la ending dont get cut off

RECORDING = "--record" in sys.argv
FRAMES_FOLDER = "frames_flower"

# ===================== camera / lighting =====================

CAMERA_TILT = math.radians(38)      # lower = more side view (was 55)
ZOOM = 360                          # how big la flower is (was 265)
CENTER_Y = HEIGHT * 0.57           # where la flower head sits
LIGHT_DIR = np.array([-0.45, -0.75, 0.9])
WIND = np.array([1.7, 0.0, 0.75])
BLOW_AWAY_AT = 7.6                  # secs til la wind hits
STEM_LENGTH = 1.7                   # long enough to go off la bottom of la screen
BUD_ANGLE = 20                      # how open la petals are when its a bud (was 6, higher = rounder bud)

# ===================== movement (set any of em to 0 to turn it off) =====================

SPIN_SPEED = 0.32                   # how fast it spins
SPIN_WOBBLE = 0.25                  # speeds up + slows down la spin a lil
SWAY = 0.12                         # tilts side to side like theres a breeze
SWAY_SPEED = 1.4
BOB = 14                            # floats up n down (pixels)
BOB_SPEED = 1.8
FLUTTER = 0.10                      # every petal waves on its own
FLUTTER_SPEED = 3.0

# one row for each ring of petals (outside -> inside) yk:
# (how many, length, width, open angle, start opening, done opening, curl, rotation, brightness)
PETAL_RINGS = [
    (8, 1.10, 0.40, 74, 2.0, 5.2, 0.90, 0.00, 1.00),       # la big outer ring
    (8, 0.94, 0.38, 58, 2.2, 5.4, 0.70, math.pi / 8, 0.97),
    (7, 0.78, 0.34, 44, 2.45, 5.6, 0.52, 0.45, 0.93),
    (6, 0.62, 0.30, 30, 2.7, 5.9, 0.38, 0.90, 0.90),
    (5, 0.46, 0.25, 17, 2.95, 6.1, 0.24, 1.30, 0.86),      # la tight lil bud in la middle
]


# ===================== window + character grid =====================

if RECORDING:
    os.makedirs(FRAMES_FOLDER, exist_ok=True)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("la_flower.py")
font = pygame.font.SysFont("consolas,menlo,dejavusansmono,liberationmono,couriernew", FONT_SIZE, bold=True)
cell_w, cell_h = font.size("M")
COLS, ROWS = WIDTH // cell_w, HEIGHT // cell_h

ramp_chars = np.array(list(CHAR_RAMP))
message_letters = np.array([c for c in MESSAGE if c != " "])
message_grid = np.array([[MESSAGE[(row * COLS + col) % len(MESSAGE)] for col in range(COLS)]
                         for row in range(ROWS)])

rng = np.random.default_rng(11)
settle_time = 0.12 + rng.random((ROWS, COLS)) * 0.5   # how long each cell glitches before it settles


def smoothstep(start, end, x):
    """0 before start, 1 after end, n a smooth curve in between bru"""
    k = np.clip((x - start) / (end - start), 0.0, 1.0)
    return k * k * (3 - 2 * k)


# ===================== building la petals =====================

STEPS_ALONG, STEPS_ACROSS = 64, 45    # points along / across each petal
along = np.linspace(0, 1, STEPS_ALONG)[None, :, None]
across = np.linspace(-1, 1, STEPS_ACROSS)[None, None, :]

petal = {key: [] for key in ("angle", "length", "width", "open", "start", "end", "curl", "tint", "blow")}
for ring_num, (count, length, width, open_deg, start, end, curl, rotation, tint) in enumerate(PETAL_RINGS):
    for i in range(count):
        petal["angle"].append(rotation + 2 * math.pi * i / count + rng.uniform(-0.08, 0.08))
        petal["length"].append(length * rng.uniform(0.95, 1.05))
        petal["width"].append(width)
        petal["open"].append(math.radians(open_deg))
        petal["start"].append(start + rng.uniform(-0.1, 0.1))
        petal["end"].append(end)
        petal["curl"].append(curl)
        petal["tint"].append(tint * rng.uniform(0.8, 1.1))
        petal["blow"].append(BLOW_AWAY_AT + 0.22 * ring_num + rng.uniform(0, 0.35))
petal = {key: np.array(vals) for key, vals in petal.items()}
NUM_PETALS = len(petal["angle"])
PETAL_POINTS = NUM_PETALS * STEPS_ALONG * STEPS_ACROSS

petal_scatter = rng.normal(size=(PETAL_POINTS, 3)) * np.array([0.6, 0.6, 0.9])
petal_ids = rng.integers(0, 10_000, PETAL_POINTS)

# color gradient along each petal
color_stops = np.array(PETAL_COLORS)
pos_on_grad = np.linspace(0, 1, STEPS_ALONG) * (len(color_stops) - 1)
stop_idx = np.minimum(pos_on_grad.astype(int), len(color_stops) - 2)
blend = (pos_on_grad - stop_idx)[:, None]
grad_colors = color_stops[stop_idx] * (1 - blend) + color_stops[stop_idx + 1] * blend
petal_colors = (grad_colors[None, :, None, :] * petal["tint"][:, None, None, None]
                * np.ones((1, 1, STEPS_ACROSS, 1))).reshape(-1, 3)

# darker near la base n la side edges (fake shadows lol)
petal_shadow = ((0.25 + 0.75 * np.linspace(0, 1, STEPS_ALONG) ** 0.8)[None, :, None]
                * (1 - 0.35 * np.abs(np.linspace(-1, 1, STEPS_ACROSS)) ** 3)[None, None, :]
                * np.ones((NUM_PETALS, 1, 1))).reshape(-1)

# ===================== la flower center =====================

CENTER_POINTS = 2600
idx = np.arange(CENTER_POINTS)
center_radius = np.sqrt((idx + 0.5) / CENTER_POINTS)
center_angle = idx * 2.39996323          # golden angle -> sunflower spiral, lowkey math magic
center_scatter = rng.normal(size=(CENTER_POINTS, 3)) * np.array([0.5, 0.5, 0.9])
center_ids = rng.integers(0, 10_000, CENTER_POINTS)
center_colors = (np.array(CENTER_INNER) * (1 - center_radius[:, None])
                 + np.array(CENTER_OUTER) * center_radius[:, None])
CENTER_BLOW = BLOW_AWAY_AT + 1.15

# ===================== la stem + leaves =====================

def gradient_2(colors, k):
    """blends between 2 colors, k goes 0 -> 1"""
    return np.array(colors[0]) * (1 - k[..., None]) + np.array(colors[1]) * k[..., None]


def make_stem():
    along_s = np.linspace(0, 1, 90)[:, None]                        # 0 = under la flower, 1 = la bottom
    around = np.linspace(0, 2 * np.pi, 14, endpoint=False)[None, :]
    bend = 0.08 * np.sin(along_s * 2.5)                             # lil curve so its not js a straight stick
    thick = 0.045 - 0.012 * along_s
    x = bend + thick * np.cos(around)
    y = thick * np.sin(around) + 0 * along_s
    z = -0.02 - STEM_LENGTH * along_s + 0 * around
    points = np.stack([x, y, z], -1)
    normals = np.stack([np.cos(around) + 0 * along_s, np.sin(around) + 0 * along_s, 0 * x], -1)
    colors = gradient_2(STEM_COLORS, (1 - along_s) + 0 * around)
    return points.reshape(-1, 3), normals.reshape(-1, 3), colors.reshape(-1, 3)


def make_leaf(height, yaw, length, width, lift):
    """a leaf sticking out la stem at some height, pointing toward yaw"""
    u = np.linspace(0, 1, 40)[:, None]                              # base -> tip
    v = np.linspace(-1, 1, 21)[None, :]                             # side -> side
    k = (-height - 0.02) / STEM_LENGTH
    base = np.array([0.08 * math.sin(k * 2.5), 0.0, height])
    out_dir = np.array([math.cos(yaw), math.sin(yaw), 0.0])
    side_dir = np.array([-math.sin(yaw), math.cos(yaw), 0.0])
    up_dir = np.array([0.0, 0.0, 1.0])
    reach = u * length
    middle = (base + out_dir * (reach * math.cos(lift))[..., None]
              + up_dir * (reach * math.sin(lift) - 0.45 * length * u ** 2)[..., None])   # droops at la tip
    half = width * np.sin(np.pi * u ** 0.7) ** 0.9
    fold = 0.3 * half * np.abs(v)                                   # V shape down la middle
    points = middle + side_dir * (v * half)[..., None] + up_dir * fold[..., None]
    normals = np.cross(np.gradient(points, axis=0), np.gradient(points, axis=1))
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True) + 1e-9
    colors = gradient_2(LEAF_COLORS, u + 0 * v)
    return points.reshape(-1, 3), normals.reshape(-1, 3), colors.reshape(-1, 3)


parts = [make_stem(),
         make_leaf(-0.80, 0.35, 0.62, 0.15, 0.55),
         make_leaf(-1.15, 0.35 + math.pi, 0.54, 0.14, 0.45)]
stem_points = np.concatenate([p[0] for p in parts])
stem_normals = np.concatenate([p[1] for p in parts])
stem_colors = np.concatenate([p[2] for p in parts])
STEM_POINTS = len(stem_points)
stem_rng = np.random.default_rng(7)
stem_scatter = stem_rng.normal(size=(STEM_POINTS, 3)) * np.array([0.5, 0.5, 0.9])
stem_ids = stem_rng.integers(0, 10_000, STEM_POINTS)
STEM_BLOW = BLOW_AWAY_AT + 1.5          # la stem goes last


def petal_shape(t):
    """3d points, normals n blow away times for every petal at time t"""
    opening = smoothstep(petal["start"], petal["end"], t)
    bend = np.radians(BUD_ANGLE) + (petal["open"] - np.radians(BUD_ANGLE)) * opening
    phi = bend[:, None, None] * (0.25 + 0.75 * along) + (petal["curl"] * opening)[:, None, None] * along ** 2
    flutter = FLUTTER * opening * np.sin(t * FLUTTER_SPEED + petal["angle"] * 2)   # every petal waves a lil
    phi = phi + flutter[:, None, None] * along ** 2
    step = 1 / (STEPS_ALONG - 1)
    lengths = petal["length"][:, None, None] * (0.55 + 0.45 * opening)[:, None, None]   # petals grow as they open
    out = np.cumsum(np.sin(phi), axis=1) * step * lengths
    up = np.cumsum(np.cos(phi), axis=1) * step * lengths
    half_width = petal["width"][:, None, None] * np.sin(np.pi * along ** 1.6) ** 0.7
    side = across * half_width
    cup = 0.55 * across ** 2 * half_width
    radius = 0.04 + out - cup * np.cos(phi)
    height = up + cup * np.sin(phi)
    ang = petal["angle"][:, None, None]
    x = radius * np.cos(ang) - side * np.sin(ang)
    y = radius * np.sin(ang) + side * np.cos(ang)
    points = np.stack(np.broadcast_arrays(x, y, height), axis=-1)
    normals = np.cross(np.gradient(points, axis=1), np.gradient(points, axis=2))
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True) + 1e-9
    blow = np.repeat(petal["blow"], STEPS_ALONG * STEPS_ACROSS)
    return points.reshape(-1, 3), normals.reshape(-1, 3), blow


def center_shape(t):
    """la lil dome in la middle"""
    size = 0.17 * smoothstep(3.0, 5.5, t)
    r = center_radius * size
    points = np.stack([r * np.cos(center_angle), r * np.sin(center_angle),
                       0.10 + 0.10 * (1 - center_radius ** 2) * smoothstep(3, 5.5, t)], -1)
    normals = np.stack([np.cos(center_angle) * center_radius * 0.7,
                        np.sin(center_angle) * center_radius * 0.7,
                        np.ones(CENTER_POINTS)], -1)
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    return points, normals


# ===================== camera math =====================

cam_dir = np.array([0.0, -math.cos(CAMERA_TILT), math.sin(CAMERA_TILT)])
cam_up = np.array([0.0, math.sin(CAMERA_TILT), math.cos(CAMERA_TILT)])
light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
shine_dir = (light + cam_dir) / np.linalg.norm(light + cam_dir)


def render_flower(t):
    """turns la 3d flower into one brightness/color/depth value per text cell"""
    petal_pts, petal_nrm, petal_blow = petal_shape(t)
    center_pts, center_nrm = center_shape(t)
    pos = np.concatenate([petal_pts, center_pts, stem_points])
    nrm = np.concatenate([petal_nrm, center_nrm, stem_normals])
    color = np.concatenate([petal_colors, center_colors, stem_colors])
    blow_time = np.concatenate([petal_blow, np.full(CENTER_POINTS, CENTER_BLOW), np.full(STEM_POINTS, STEM_BLOW)])
    scatter = np.concatenate([petal_scatter, center_scatter, stem_scatter])
    shadow = np.concatenate([petal_shadow, np.ones(CENTER_POINTS), np.full(STEM_POINTS, 0.85)])
    ids = np.concatenate([petal_ids, center_ids, stem_ids])

    # grows in, then does a lil "breathing" pulse
    grow = smoothstep(0.9, 2.6, t) * (1 + 0.02 * math.sin(2 * math.pi * (t - 6) / 2.4) * smoothstep(6, 6.8, t))
    if grow <= 0:
        return None
    pos = pos * grow

    # spin (w a lil wobble in la speed)
    spin = 0.4 + SPIN_SPEED * t + SPIN_WOBBLE * math.sin(t * 0.9)
    cos_s, sin_s = math.cos(spin), math.sin(spin)
    spin_matrix = np.array([[cos_s, -sin_s, 0], [sin_s, cos_s, 0], [0, 0, 1]])
    pos = pos @ spin_matrix.T
    nrm = nrm @ spin_matrix.T

    # sway: tilts la whole flower side to side + a bit forward/back
    tilt_x = SWAY * math.sin(t * SWAY_SPEED)
    tilt_y = SWAY * 0.6 * math.sin(t * SWAY_SPEED * 0.7 + 1.0)
    cx, sx = math.cos(tilt_x), math.sin(tilt_x)
    cy, sy = math.cos(tilt_y), math.sin(tilt_y)
    sway_matrix = (np.array([[cx, 0, sx], [0, 1, 0], [-sx, 0, cx]])
                   @ np.array([[1, 0, 0], [0, cy, -sy], [0, sy, cy]]))
    pivot = np.array([0.0, 0.0, -STEM_LENGTH * grow])      # sways from la bottom of la stem
    pos = (pos - pivot) @ sway_matrix.T + pivot
    nrm = nrm @ sway_matrix.T

    # la wind
    since_blow = np.maximum(0.0, t - blow_time)
    breaking = np.maximum(0.0, since_blow - 0.3)
    pos = pos + WIND * (since_blow ** 2)[:, None] * 1.5 + scatter * (breaking ** 1.5 * 0.9)[:, None]
    pos[:, 2] += 0.1 * np.sin(since_blow * 5 + ids % 7) * breaking
    survives = (breaking == 0) | (ids % 9 == 0)
    fade = np.clip(1 - since_blow / 1.5, 0, 1) * survives
    flying = breaking > 0

    # lighting
    depth = pos @ cam_dir
    facing = nrm @ cam_dir
    nrm = np.where((facing < 0)[:, None], -nrm, nrm)
    facing = np.abs(facing)
    diffuse = np.maximum(nrm @ light, 0)
    shine = np.maximum(nrm @ shine_dir, 0) ** 24
    bright = (0.25 + 0.95 * diffuse + 0.3 * (1 - facing) ** 2) * (0.35 + 0.65 * shadow)
    focus = 0.55 + 0.45 * np.clip((depth + 0.8) / 1.6, 0, 1)
    rgb = (color * bright[:, None] * 1.2 + 0.45 * shine[:, None]) * (focus * fade)[:, None]
    final_bright = np.clip((bright + 0.45 * shine) * focus * fade, 0, 1)

    # puts it onto la screen grid
    persp = 5.0 / (5.0 - depth)
    screen_x = pos[:, 0] * persp
    screen_y = (pos @ cam_up) * persp
    col = ((WIDTH / 2 + screen_x * ZOOM) / cell_w).astype(int)
    bob = BOB * math.sin(t * BOB_SPEED)                     # floats up n down
    row = ((CENTER_Y + bob - screen_y * ZOOM) / cell_h).astype(int)
    on_screen = (col >= 0) & (col < COLS) & (row >= 0) & (row < ROWS) & (fade > 0)
    visible = np.nonzero(on_screen)[0]
    cell = row[visible] * COLS + col[visible]

    # closest point wins each cell bru
    order = np.argsort(-depth[visible], kind="stable")
    cells, first = np.unique(cell[order], return_index=True)
    winner = visible[order[first]]

    bright_grid = np.zeros(ROWS * COLS)
    color_grid = np.zeros((ROWS * COLS, 3))
    depth_grid = np.full(ROWS * COLS, -3.0)
    flying_grid = np.zeros(ROWS * COLS, bool)
    id_grid = np.zeros(ROWS * COLS, int)
    bright_grid[cells] = final_bright[winner]
    color_grid[cells] = rgb[winner]
    depth_grid[cells] = depth[winner]
    flying_grid[cells] = flying[winner]
    id_grid[cells] = ids[winner]
    shape = (ROWS, COLS)
    return (bright_grid.reshape(shape), color_grid.reshape(shape + (3,)), depth_grid.reshape(shape),
            flying_grid.reshape(shape), id_grid.reshape(shape))


def find_edges(filled, depth):
    """outline cells get - / | \\ depending on which way la edge goes"""
    d = np.where(filled, depth, -3.0)
    padded = np.pad(d, 1, constant_values=-3.0)
    neighbors = [padded[1:-1, 2:], padded[1:-1, :-2], padded[2:, 1:-1], padded[:-2, 1:-1]]
    jump = np.max([np.abs(d - nb) for nb in neighbors], axis=0)
    edge = filled & (jump > 0.35) & ((jump > 2.0) | (d >= np.max(neighbors, axis=0)))
    grad_x = (padded[1:-1, 2:] - padded[1:-1, :-2]) / cell_w
    grad_y = (padded[2:, 1:-1] - padded[:-2, 1:-1]) / cell_h
    angle = np.degrees(np.arctan2(-grad_x, -grad_y)) % 180
    edge_char = np.select([(angle < 22.5) | (angle >= 157.5), angle < 67.5, angle < 112.5],
                          ["-", "/", "|"], "\\")
    return edge, edge_char


def typed_text(t, rand):
    """blinking cursor -> types TYPED -> holds it -> glitches out -> cursor again at la end"""
    row = int(CENTER_Y / cell_h)
    out = []
    cursor_on = (t * 2.2) % 1 < 0.55
    left = COLS // 2 - len(TYPED) // 2
    typed_done = 0.3 + TYPE_TIME          # done typing
    hold_done = typed_done + INTRO_HOLD   # done flexing it

    if t < 0.3:
        if cursor_on:
            out.append(("_", COLS // 2, row, TEXT_COLOR))
    elif t < typed_done:
        shown = int((t - 0.3) / TYPE_TIME * len(TYPED)) + 1
        for i, char in enumerate(TYPED[:shown] + "_"):
            out.append((char, left + i, row, TEXT_COLOR))
    elif t < hold_done:
        for i, char in enumerate(TYPED + ("_" if cursor_on else " ")):   # js sits there w la cursor blinking
            out.append((char, left + i, row, TEXT_COLOR))
    elif t < hold_done + 0.45:
        fade = 1 - (t - hold_done) / 0.45
        for i, char in enumerate(TYPED):
            if rand.random() < 0.6:
                char = GLITCH_CHARS[rand.integers(len(GLITCH_CHARS))]
            if rand.random() < fade:
                v = int(255 * fade)
                out.append((char, left + i, row, (v, int(v * 0.6), int(v * 0.75))))
    elif t > LOOP_SECONDS - 0.65 and cursor_on:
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
    frame = 0
    prev_t = 0.0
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

        flower_t = t - INTRO_SHIFT    # la flower waits for la intro to finish

        screen.fill(BACKGROUND)
        to_draw = []
        result = render_flower(flower_t)

        if result is not None:
            bright, colors, depth, flying, ids = result
            filled = bright > 0.03
            edge, edge_char = find_edges(filled, depth)
            edge &= ~flying

            # picks a character for every cell
            chars = ramp_chars[np.clip((bright * (len(CHAR_RAMP) - 1)).astype(int), 0, len(CHAR_RAMP) - 1)]
            chars = np.where(bright > MESSAGE_SPOTS, message_grid, chars)
            chars = np.where(edge, edge_char, chars)
            chars = np.where(flying, message_letters[ids % len(message_letters)], chars)

            colors = np.where(edge[..., None], colors * 1.25 + 0.06, colors)

            # new cells glitch for a sec before they settle
            if flower_t < 5.5:
                lit_since[filled & np.isinf(lit_since)] = flower_t
                lit_since[~filled] = np.inf
                glitching = filled & ((flower_t - lit_since) < settle_time)
                colors = np.where(glitching[..., None], colors * 0.5 + 0.45, colors)
            else:
                glitching = np.zeros_like(filled)

            colors = (np.clip(colors, 0, 1) * 255 // 10 * 10).astype(int)
            rows, cols = np.nonzero(filled)
            for r, c in zip(rows.tolist(), cols.tolist()):
                char = GLITCH_CHARS[rand.integers(len(GLITCH_CHARS))] if glitching[r, c] else chars[r, c]
                if char == " ":
                    continue
                rgb = (int(colors[r, c, 0]), int(colors[r, c, 1]), int(colors[r, c, 2]))
                if rgb == (0, 0, 0):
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
                print("@edjonesv")
                pygame.quit()
                return
        else:
            clock.tick(60)
        frame += 1


if __name__ == "__main__":
    main()