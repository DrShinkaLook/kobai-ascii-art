# el_bootyfly.py - kobai.exe
# a jade chrysalis cracks open n a forest green swallowtail climbs out, opens its wings,
# flexes for a sec n then flies off leaving gold sparkles behind it yk
#
#   run:     python el_bootyfly/el_bootyfly.py
#   record:  python el_bootyfly/el_bootyfly.py --record   (saves la png frames to frames_bootyfly/)
#   keys:    SPACE = restart, ESC = quit
# How to run -> New Terminal -> Paste this :" & $HOME\.venv\Scripts\python.exe el_bootyfly/el_bootyfly.py  "

import math
import os
import sys
import time

print("art by @kobai.dao", flush=True)
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"    # hides la pygame hello message

import numpy as np
import pygame


# ===================== my settings =====================

MESSAGE = "greatness "                 # shows up on la brightest spots + la flying letters
TYPED = "grow.()"            # la command that types itself at la start
CHAR_RAMP = ".:-=+*#%@"             # dim -> bright characters (no letters so la shading looks clean fr)
GLITCH_CHARS = "01<>{}[]#$%&*+=?!ABXZ"
BACKGROUND = (0, 0, 0)              # 0-255
TEXT_COLOR = (220, 230, 255)        # 0-255
MESSAGE_SPOTS = 0.90                # how bright a spot gotta be to show la MESSAGE (higher = less of it)

# wing colors from la body out to la edge (0-1)
WING_COLORS = [
    [0.01, 0.07, 0.03],   # almost black green
    [0.02, 0.20, 0.08],   # deep forest green
    [0.04, 0.33, 0.13],   # forest green
    [0.12, 0.52, 0.22],   # leaf green
]
EMERALD_BAND = [0.20, 1.00, 0.45]   # la glowing emerald stripe across la wings
BAND_SPOT = 0.58                    # where la stripe sits (0 = body, 1 = edge)
VEIN_COLOR = [0.01, 0.07, 0.03]     # veins + la dark border
SPOT_COLOR = [1.00, 0.85, 0.40]     # gold spots along la edge
EYESPOT_RING = [1.00, 0.78, 0.25]   # gold ring on la back wings
EYESPOT_CENTER = [0.02, 0.06, 0.03]
BODY_DARK = [0.10, 0.12, 0.07]
BODY_GOLD = [0.95, 0.72, 0.28]      # gold stripes on la body
ANTENNA_COLOR = [1.00, 0.80, 0.35]
SHIMMER = [0.28, 0.10, -0.06]       # wings shift toward gold when they tilt away (iridescent)
EDGE_TINT = [0.16, 0.14, 0.04]      # gold glow on la outlines

CHRYSALIS_COLORS = [[0.04, 0.38, 0.22], [0.40, 0.88, 0.62]]   # jade, bottom -> top
CHRYSALIS_GOLD = [1.00, 0.78, 0.22]                          # gold band + dots
CRACK_GLOW = [0.95, 1.00, 0.80]                              # glow when it cracks open

SPARKLES = 90                       # how many gold sparkles float around it (0 = none)
SPARKLE_GOLD = (255, 215, 110)
SPARKLE_MINT = (170, 255, 190)

# ===================== screen / timing =====================

WIDTH, HEIGHT = 960, 760
FONT_SIZE = 10
RECORD_FPS = 30
LOOP_SECONDS = 10.0

RECORDING = "--record" in sys.argv
FRAMES_FOLDER = "frames_bootyfly"

# when stuff happens (secs)
CRACK_AT = 2.9                      # chrysalis starts cracking
HATCH_AT = 3.3                      # it breaks open
WINGS_OPEN_AT = 5.6                 # wings all la way open
FLY_AT = 7.7                        # takes off

# ===================== camera / lighting =====================

ZOOM = 265                          # how big everything is
CENTER_Y = HEIGHT * 0.50            # where la middle of it sits
CAMERA_DIST = 5.0
LIGHT_DIR = np.array([-0.5, 0.6, 0.75])
WIND = np.array([0.9, 0.5, 0.35])   # which way la shell pieces blow


# ===================== window + character grid =====================

if RECORDING:
    os.makedirs(FRAMES_FOLDER, exist_ok=True)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("el_bootyfly.py")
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


def smooth_curve(keys, x):
    """draws a smooth line thru la (x, y) points in keys"""
    xs, ys = np.array(keys, float).T
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    slope = np.gradient(ys, xs)
    gap = xs[i + 1] - xs[i]
    s = (x - xs[i]) / gap
    return ((2 * s**3 - 3 * s**2 + 1) * ys[i] + (s**3 - 2 * s**2 + s) * gap * slope[i]
            + (3 * s**2 - 2 * s**3) * ys[i + 1] + (s**3 - s**2) * gap * slope[i + 1])


# ===================== la wings =====================

# wing outlines: (angle, how far out it reaches)
FRONT_WING = [(-14, 0.82), (-4, 0.90), (10, 0.95), (24, 1.12), (36, 1.33),
              (43, 1.36), (50, 1.16), (58, 0.72), (66, 0.10)]
BACK_WING = [(-88, 0.12), (-78, 0.62), (-72, 0.84), (-68, 1.02), (-65.5, 1.24), (-63.5, 1.04),   # swallowtail tail
             (-59, 0.95), (-50, 0.97), (-42, 0.96), (-28, 0.90), (-12, 0.78), (4, 0.55), (14, 0.30)]
STEPS_OUT, STEPS_AROUND = 84, 150    # points from la body out / around each wing
wing_stops = np.array(WING_COLORS)


def make_wing(outline, vein_count, spot_row, eyespot=None):
    """builds one wing: its shape, colors, veins, gold spots n eyespot"""
    angles = np.linspace(outline[0][0], outline[-1][0], STEPS_AROUND)
    around = np.linspace(0, 1, STEPS_AROUND)[None, :]
    out = np.linspace(0, 1, STEPS_OUT)[:, None]
    reach = np.maximum(smooth_curve(outline, angles), 0.05)
    reach = reach * (1 + 0.022 * np.cos(around[0] * math.pi * 2 * vein_count))   # wavy edge
    radius = out * reach[None, :]
    ang = np.radians(angles)[None, :]
    side, forward = radius * np.cos(ang), radius * np.sin(ang)
    out_grid = out * np.ones_like(around)

    # color gradient from la body out
    grad_pos = np.clip(out_grid * 1.15, 0, 1) * (len(wing_stops) - 1)
    stop_idx = np.minimum(grad_pos.astype(int), len(wing_stops) - 2)
    blend = (grad_pos - stop_idx)[..., None]
    colors = wing_stops[stop_idx] * (1 - blend) + wing_stops[stop_idx + 1] * blend
    band = np.exp(-((out_grid - BAND_SPOT) / 0.13) ** 2) * (0.55 + 0.45 * np.sin(around * math.pi))   # emerald stripe
    colors = colors * (1 - 0.8 * band[..., None]) + np.array(EMERALD_BAND) * (0.8 * band[..., None])
    shadow = 0.45 + 0.55 * out_grid ** 0.6

    # dark border + veins
    border = smoothstep(0.80, 0.88, out_grid + 0.10 * smoothstep(0.72, 1.0, around)
                        + 0.015 * np.cos(around * math.pi * 2 * vein_count))
    vein_cell = (around * vein_count) % 1
    vein_phase = np.abs(vein_cell - 0.5)
    vein_gap = np.minimum(vein_cell, 1 - vein_cell)
    vein = ((vein_gap * radius < 0.0035 * vein_count) & (out_grid > 0.22)).astype(float)
    dark = np.maximum(border, vein * 0.72)
    colors = colors * (1 - dark[..., None]) + np.array(VEIN_COLOR) * dark[..., None]
    shadow = shadow * (1 - 0.5 * dark)

    # gold spots along la edge
    spot = (np.abs(out_grid - spot_row) < 0.026) & (vein_phase < 0.20)
    colors[spot] = SPOT_COLOR
    shadow[spot] = 1.25

    if eyespot:                                       # gold ring w a dark middle n a lil shine dot
        eye_out, eye_around = eyespot
        d = np.sqrt(((out_grid - eye_out) / 0.10) ** 2 + ((around * np.ones_like(out_grid) - eye_around) / 0.08) ** 2)
        colors[(d > 0.55) & (d < 1.0)] = EYESPOT_RING
        shadow[(d > 0.55) & (d < 1.0)] = 1.2
        colors[d <= 0.55] = EYESPOT_CENTER
        colors[d < 0.2] = [0.85, 1.0, 0.85]
        shadow[d < 0.2] = 1.3
    return side, forward, out_grid, around * np.ones_like(out_grid), colors, shadow


wings = [make_wing(FRONT_WING, 8, 0.91), make_wing(BACK_WING, 7, 0.91, eyespot=(0.66, 0.42))]

# ===================== la body + antennas =====================

BODY_STEPS, BODY_AROUND = 120, 60
body_y = np.linspace(-0.46, 0.36, BODY_STEPS)
body_r = np.interp(body_y, [-0.46, -0.40, -0.25, -0.08, -0.02, 0.10, 0.20, 0.235, 0.27, 0.32, 0.36],
                   [0.005, 0.030, 0.050, 0.042, 0.050, 0.075, 0.058, 0.035, 0.052, 0.045, 0.005])
body_angle = np.linspace(0, 2 * math.pi, BODY_AROUND)
body_points = np.stack(np.broadcast_arrays(body_r[:, None] * np.cos(body_angle), body_y[:, None],
                                           body_r[:, None] * np.sin(body_angle)), -1)
stripe = (np.sin(body_y * 80) ** 2)[:, None, None]                   # gold stripes on a dark body
body_colors = ((np.array(BODY_DARK) * (1 - 0.7 * stripe) + np.array(BODY_GOLD) * (0.7 * stripe))
               * np.ones((BODY_STEPS, BODY_AROUND, 1)))

ANTENNA_STEPS = 260
ant_k = np.linspace(0, 1, ANTENNA_STEPS)
antenna_points = np.concatenate([np.stack([side * (0.02 + 0.24 * ant_k ** 1.3), 0.33 + 0.42 * ant_k,
                                           0.04 + 0.10 * ant_k - 0.07 * ant_k ** 3], -1) for side in (-1, 1)])
antenna_colors = np.tile(np.array(ANTENNA_COLOR) * (0.65 + 0.5 * (ant_k > 0.93))[:, None], (2, 1))   # brighter tips

# ===================== la chrysalis =====================

SHELL_STEPS, SHELL_AROUND = 150, 170
shell_y = np.linspace(-0.62, 0.62, SHELL_STEPS)
shell_r = smooth_curve([(-0.62, 0.01), (-0.5, 0.11), (-0.25, 0.22), (0.05, 0.30), (0.25, 0.28),
                        (0.42, 0.17), (0.54, 0.06), (0.62, 0.015)], shell_y)
shell_angle = np.linspace(-math.pi, math.pi, SHELL_AROUND)
ridge = ((1 + 0.07 * np.cos(shell_angle * 6))[None, :]
         * (1 + 0.05 * np.sin(shell_y * 34) * (shell_y < 0.08))[:, None])   # lil bumps n ridges
shell_points = np.stack(np.broadcast_arrays(shell_r[:, None] * ridge * np.sin(shell_angle), shell_y[:, None],
                                            shell_r[:, None] * ridge * np.cos(shell_angle)), -1).copy()
shell_k = np.linspace(0, 1, SHELL_STEPS)[:, None, None]
shell_colors = ((np.array(CHRYSALIS_COLORS[0]) * (1 - shell_k) + np.array(CHRYSALIS_COLORS[1]) * shell_k)
                * np.ones((SHELL_STEPS, SHELL_AROUND, 1)))
gold_band = (np.abs(shell_y - 0.27) < 0.02)[:, None] & (np.cos(shell_angle * 12) > 0.1)[None, :]
shell_colors[gold_band] = CHRYSALIS_GOLD
dots = ((np.abs(shell_y + 0.30) < 0.022) | (np.abs(shell_y + 0.42) < 0.018))[:, None] & (np.cos(shell_angle * 7) > 0.8)[None, :]
shell_colors[dots] = CHRYSALIS_GOLD                               # lil gold dots like a real chrysalis

# la zigzag crack it splits open along
zig = 0.16 * np.sign(np.sin(shell_y * 31)) * np.abs(np.sin(shell_y * 15.5))
seam = np.abs(shell_angle[None, :] + zig[:, None]) / math.pi
shell_break_time = (HATCH_AT + 0.85 * seam + 0.25 * (0.62 - shell_y[:, None]) / 1.24).reshape(-1)
SHELL_POINTS = SHELL_STEPS * SHELL_AROUND
shell_scatter = rng.normal(size=(SHELL_POINTS, 3)) * np.array([0.8, 0.8, 0.6])
shell_ids = rng.integers(0, 10_000, SHELL_POINTS)
shell_out = shell_points.reshape(-1, 3) * np.array([1.0, 0.25, 1.0])

BUTTERFLY_POINTS = 4 * STEPS_OUT * STEPS_AROUND + BODY_STEPS * BODY_AROUND + 2 * ANTENNA_STEPS
bfly_ids = rng.integers(0, 10_000, BUTTERFLY_POINTS)
bfly_scatter = rng.normal(size=(BUTTERFLY_POINTS, 3))


def get_normals(points):
    """which way each lil piece of a surface is facing"""
    n = np.cross(np.gradient(points, axis=0), np.gradient(points, axis=1))
    return (n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)).reshape(-1, 3)


shell_normals = get_normals(shell_points)
shell_normals = np.where(np.sum(shell_normals * shell_out, axis=1, keepdims=True) < 0, -shell_normals, shell_normals)


# ===================== moving la butterfly =====================

def wing_flap(t):
    """how open la wings are at time t (closed -> open -> lil flexes -> flapping to take off)"""
    a = 87 - 69 * smoothstep(HATCH_AT + 0.45, WINGS_OPEN_AT, t)
    a += (7 * math.sin(2 * math.pi * (t - WINGS_OPEN_AT) / 1.8) * smoothstep(5.5, 6.2, t)
          * (1 - smoothstep(FLY_AT - 0.5, FLY_AT - 0.2, t)))
    beat = smoothstep(FLY_AT - 0.45, FLY_AT, t)
    a += beat * (14 - 48 * math.cos(2 * math.pi * (t - FLY_AT + 0.45) / 0.62))
    return math.radians(float(a))


def butterfly_shape(t):
    """all la points of la butterfly at time t (wings start crumpled n grow out)"""
    grow = float(smoothstep(HATCH_AT + 0.1, WINGS_OPEN_AT - 0.2, t))
    size = 0.15 + 0.85 * grow
    crumple = (1 - grow) ** 1.4
    points, normals, colors, shadows = [], [], [], []
    for wing_num, (side, forward, out_grid, around, wing_colors, wing_shadow) in enumerate(wings):
        flap = wing_flap(t - 0.025 * wing_num)
        flap_tip = wing_flap(t - 0.025 * wing_num - 0.09)       # tips lag a lil so it bends
        ang = flap + (flap_tip - flap) * out_grid ** 1.5
        x = side * size
        wobble = crumple * 0.10 * np.sin(around * 21 + out_grid * 9) * out_grid
        bow = 0.10 * np.sin(out_grid * math.pi) * grow + 0.012 * np.cos(around * 40) * out_grid + wobble
        lift = 0.018 if wing_num == 0 else -0.018
        for flip in (-1, 1):                                    # left wing n right wing
            px = flip * (0.045 + x * np.cos(ang) - bow * np.sin(ang))
            pz = 0.02 + lift + x * np.sin(ang) + bow * np.cos(ang)
            py = 0.08 - 0.06 * wing_num + forward * size
            p = np.stack([px, py, pz], -1)
            points.append(p.reshape(-1, 3))
            normals.append(get_normals(p))
            colors.append(wing_colors.reshape(-1, 3))
            shadows.append(wing_shadow.reshape(-1))
    points += [body_points.reshape(-1, 3), antenna_points * (0.5 + 0.5 * grow) + np.array([0, 0.165 * (1 - grow), 0])]
    normals += [get_normals(body_points), np.tile([0.0, 0.0, 1.0], (2 * ANTENNA_STEPS, 1))]
    colors += [body_colors.reshape(-1, 3), antenna_colors]
    shadows += [np.full(BODY_STEPS * BODY_AROUND, 0.9), np.full(2 * ANTENNA_STEPS, 1.0)]
    return np.concatenate(points), np.concatenate(normals), np.concatenate(colors), np.concatenate(shadows)


def rotation(yaw, pitch, roll):
    c, s = math.cos(yaw), math.sin(yaw)
    turn_y = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    c, s = math.cos(pitch), math.sin(pitch)
    turn_x = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    c, s = math.cos(roll), math.sin(roll)
    turn_z = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return turn_z @ turn_x @ turn_y


light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
view_dir = np.array([0.0, 0.0, 1.0])
shine_dir = (light + view_dir) / np.linalg.norm(light + view_dir)


def butterfly_pose(t):
    """where la butterfly is + how its turned at time t"""
    out = float(smoothstep(HATCH_AT, WINGS_OPEN_AT, t))
    fly = float(np.clip((t - FLY_AT) / 1.25, 0, 1.6))
    yaw = 0.75 - 1.25 * float(smoothstep(HATCH_AT, 7.4, t)) + 0.45 * float(smoothstep(7.3, 8.6, t))
    pitch = -0.08 - 0.42 * out + 0.62 * float(smoothstep(FLY_AT - 0.2, FLY_AT + 1.0, t))
    turn = rotation(yaw, pitch, 0.10 * math.sin(t * 1.3) * out - 0.18 * float(smoothstep(FLY_AT, FLY_AT + 0.8, t)))
    hover = 0.035 * math.sin(t * 2.4) * out
    offset = np.array([0.05 * math.sin(fly * 4), hover - 0.12 * math.sin(min(fly, 1) * math.pi), 0])
    return turn, offset, 4.55 * fly ** 2.2


def build_scene(t):
    """everything on screen at time t: la chrysalis n/or la butterfly"""
    parts = []

    # la chrysalis: shows up, shivers, cracks open n la pieces blow away
    if 1.0 < t < HATCH_AT + 3.0:
        s = float(smoothstep(1.05, 2.5, t))
        shiver = (0.05 * math.sin(t * 46) * float(smoothstep(2.5, HATCH_AT, t))
                  * (1 - float(smoothstep(HATCH_AT, HATCH_AT + 0.4, t))))
        turn = rotation(-0.9 + 0.95 * float(smoothstep(1.0, HATCH_AT + 0.2, t)), 0.08, shiver)
        since_break = np.maximum(0.0, t - shell_break_time)
        breaking = np.maximum(0.0, since_break - 0.12)
        pos = shell_points.reshape(-1, 3) * s + shell_out * (since_break * 1.5)[:, None]
        pos = pos @ turn.T + WIND * (since_break ** 2)[:, None] + shell_scatter * (breaking ** 1.4 * 0.45)[:, None]
        survives = (breaking == 0) | (shell_ids % 4 == 0)
        fade = np.clip(1 - since_break / 1.0, 0, 1) * survives
        crack = float(smoothstep(CRACK_AT - 0.3, HATCH_AT + 0.1, t))
        glow = np.exp(-((seam.reshape(-1) / (0.02 + 0.13 * crack)) ** 2)) * crack   # la crack glows
        col = shell_colors.reshape(-1, 3) * (1 - glow[:, None]) + np.array(CRACK_GLOW) * glow[:, None]
        parts.append((pos, shell_normals @ turn.T, col, 0.9 + glow, fade, breaking > 0, shell_ids, glow))

    # la butterfly: climbs out, opens up, flexes, flies at u n breaks into letters
    if HATCH_AT < t < 9.45:
        p, n, c, a = butterfly_shape(t)
        breathe = float(smoothstep(WINGS_OPEN_AT, 6.3, t)) * (1 - float(smoothstep(FLY_AT - 0.4, FLY_AT, t)))
        p = p * (1 + 0.015 * math.sin(2 * math.pi * (t - 6) / 2.4) * breathe)
        turn, offset, push = butterfly_pose(t)
        pos = p @ turn.T + offset
        pos[:, 2] += push
        since_gone = max(0.0, t - (FLY_AT + 0.95))
        pos = pos + bfly_scatter * np.array([0.22, 0.22, 0.35]) * since_gone ** 1.2 * 1.5
        fade = np.full(BUTTERFLY_POINTS, float(smoothstep(HATCH_AT, HATCH_AT + 0.5, t)) * (1 - float(smoothstep(8.95, 9.4, t))))
        fade *= (bfly_ids % 100) < 100 - 72 * float(smoothstep(8.6, 9.1, t))
        flying = (bfly_ids % 1000) / 1000 < float(smoothstep(FLY_AT + 0.65, FLY_AT + 1.05, t))
        parts.append((pos, n @ turn.T, c, a, fade, flying, bfly_ids, np.zeros(BUTTERFLY_POINTS)))
    return parts


# ===================== drawing it as text =====================

def render_scene(t):
    """turns la 3d scene into one brightness/color/depth value per text cell"""
    parts = build_scene(t)
    if not parts:
        return None
    pos, nrm, col, shadow, fade, flying, ids, glow = [np.concatenate(x) for x in zip(*parts)]

    # lighting
    depth = pos[:, 2]
    facing = nrm[:, 2]
    nrm = np.where((facing < 0)[:, None], -nrm, nrm)
    facing = np.abs(facing)
    diffuse = np.maximum(nrm @ light, 0)
    shine = np.maximum(nrm @ shine_dir, 0) ** 22
    bright = (0.25 + 0.95 * diffuse + 0.3 * (1 - facing) ** 2) * (0.25 + 0.75 * shadow) + 0.6 * glow
    focus = 0.55 + 0.45 * np.clip((depth + 0.8) / 1.6, 0, 1)
    shift = (1 - facing)[:, None] ** 2 * np.array(SHIMMER)               # iridescent shimmer
    sheen = (0.45 * shine * np.clip(shadow, 0, 1))[:, None]
    rgb = ((col + shift * col[:, 1:2]) * bright[:, None] * 1.2 + sheen) * (focus * fade)[:, None]
    final_bright = np.clip((bright * (0.35 + 0.65 * col.max(1)) + 0.45 * shine * shadow) * focus * fade, 0, 1)

    # puts it onto la screen grid
    in_front = depth < CAMERA_DIST - 0.12
    persp = CAMERA_DIST / np.maximum(CAMERA_DIST - depth, 0.1)
    col_i = np.floor((WIDTH / 2 + pos[:, 0] * persp * ZOOM) / cell_w).astype(int)
    row_i = np.floor((CENTER_Y - pos[:, 1] * persp * ZOOM) / cell_h).astype(int)
    on_screen = in_front & (col_i >= 0) & (col_i < COLS) & (row_i >= 0) & (row_i < ROWS) & (fade > 0)
    visible = np.nonzero(on_screen)[0]
    cell = row_i[visible] * COLS + col_i[visible]

    # closest point wins each cell bru
    order = np.argsort(-depth[visible], kind="stable")
    cells, first = np.unique(cell[order], return_index=True)
    winner = visible[order[first]]

    n = ROWS * COLS
    bright_grid, color_grid, depth_grid = np.zeros(n), np.zeros((n, 3)), np.full(n, -3.0)
    flying_grid, id_grid = np.zeros(n, bool), np.zeros(n, int)
    bright_grid[cells], color_grid[cells], depth_grid[cells] = final_bright[winner], rgb[winner], depth[winner]
    flying_grid[cells], id_grid[cells] = flying[winner], ids[winner]
    shape = (ROWS, COLS)
    return (bright_grid.reshape(shape), color_grid.reshape(shape + (3,)), depth_grid.reshape(shape),
            flying_grid.reshape(shape), id_grid.reshape(shape))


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
    elif t < 1.0:
        shown = int((t - 0.3) / 0.6 * len(TYPED)) + 1
        for i, char in enumerate(TYPED[:shown] + "_"):
            out.append((char, left + i, row, TEXT_COLOR))
    elif t < 1.4:
        fade = 1 - (t - 1.0) / 0.4
        for i, char in enumerate(TYPED):
            if rand.random() < 0.6:
                char = GLITCH_CHARS[rand.integers(len(GLITCH_CHARS))]
            if rand.random() < fade:
                v = int(255 * fade)
                out.append((char, left + i, row, (int(v * 0.55), v, int(v * 0.6))))   # glitches out green
    elif t > 9.4 and cursor_on:
        out.append(("_", COLS // 2, row, TEXT_COLOR))
    return out


# ===================== gold sparkles =====================

sparkle_rng = np.random.default_rng(21)
sparkle_pos = sparkle_rng.uniform(-1, 1, (SPARKLES, 3)) * np.array([1.6, 1.3, 0.45])   # around la wings
sparkle_phase = sparkle_rng.uniform(0, 2 * math.pi, SPARKLES)
sparkle_speed = sparkle_rng.uniform(2.0, 5.0, SPARKLES)
sparkle_lag = sparkle_rng.uniform(0.0, 0.7, SPARKLES)        # how far behind it trails when it flies
sparkle_is_gold = sparkle_rng.random(SPARKLES) < 0.65


def sparkles(t, filled):
    """twinkly lil sparkles that float around it n trail behind when it flies off"""
    show = float(smoothstep(WINGS_OPEN_AT - 0.6, WINGS_OPEN_AT + 0.4, t)) * (1 - float(smoothstep(8.95, 9.4, t)))
    if show <= 0:
        return []
    out = []
    trail = float(smoothstep(FLY_AT - 0.2, FLY_AT + 0.3, t))
    for i in range(SPARKLES):
        turn, offset, push = butterfly_pose(t - sparkle_lag[i] * trail)
        p = sparkle_pos[i] + np.array([0.0, 0.10 * math.sin(t * 0.8 + sparkle_phase[i]), 0.0])   # floats a lil
        p = p @ turn.T + offset
        p[2] += push
        if p[2] > CAMERA_DIST - 0.12:
            continue
        persp = CAMERA_DIST / (CAMERA_DIST - p[2])
        c = int((WIDTH / 2 + p[0] * persp * ZOOM) // cell_w)
        r = int((CENTER_Y - p[1] * persp * ZOOM) // cell_h)
        twinkle = max(0.0, math.sin(t * sparkle_speed[i] + sparkle_phase[i])) ** 4 * show
        if twinkle < 0.08 or not (0 <= c < COLS and 0 <= r < ROWS) or (filled is not None and filled[r, c]):
            continue
        char = "*" if twinkle > 0.7 else ("+" if twinkle > 0.35 else ".")
        base = SPARKLE_GOLD if sparkle_is_gold[i] else SPARKLE_MINT
        out.append((char, c, r, tuple(int(x * twinkle) // 10 * 10 for x in base)))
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
        filled = None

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
            colors = np.where(edge[..., None], colors * 1.25 + np.array(EDGE_TINT), colors)   # gold-ish outlines

            # new cells glitch for a sec before they settle
            if t < WINGS_OPEN_AT:
                lit_since[filled & np.isinf(lit_since)] = t
                lit_since[~filled] = np.inf
                glitching = filled & ~flying & ((t - lit_since) < settle_time)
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

        for char, c, r, rgb in sparkles(t, filled):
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