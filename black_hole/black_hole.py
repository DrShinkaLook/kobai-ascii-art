# black_hole.py - kobai.exe
# a real ray traced black hole in ascii bru. every character is a ray of light that gets bent
# around la black hole w real general relativity math (schwarzschild), so la disk wraps over la top
# n under la bottom, la stars behind it get warped into rings, n la side of la disk spinning toward
# u glows brighter n bluer (doppler) while la other side goes dim n red. all real physics yk
#
# show: stars -> a dark spot starts bending la starlight -> la disk lights up from la inside out
#       -> it breathes n slowly turns while la camera pushes in -> la disk dies down outside in
#       -> la light un-bends, stars fade
#
# 100% my own code, built from scratch
#
#   run:     python black_hole/black_hole.py
#   record:  python black_hole/black_hole.py --record   (saves la png frames to frames_black_hole/)
#   keys:    SPACE = restart, ESC = quit
# How to run -> New Terminal -> Paste this :" & $HOME\.venv\Scripts\python.exe black_hole/black_hole.py  "
#
# first run bends la light (~3 secs) n saves it to .black_hole_rays.npz so every run after is instant
import math
import os
import sys
import time

print("art by @kobai.dao", flush=True)
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"    # hides la pygame hello message

import numpy as np
import pygame


# ===================== my settings =====================

TYPED = "kobai.exe"                 # la command that types itself at la start
DECODE_CHARS = "01<>/\\|=+*#{}"
BACKGROUND = (0, 0, 0)
TEXT_COLOR = (255, 235, 215)

# la disk
DOPPLER_POWER = 3.0                 # how much brighter la side coming at u is (real physics says 3-4, 0 = off)
EXPOSURE = 2.2                      # overall disk brightness
DISK_ALPHA = 0.93                   # how see-thru la disk is (1 = solid)
STREAKINESS = 0.95                  # how stripey la gas is (0 = smooth)
SPIN = 1                            # which way la disk spins (1 or -1)
SPIN_SPEED = 7.0                    # how fast la gas swirls (inner part does a lap every ~6 secs)

# disk colors by temperature: cold -> hot (0-1)
HEAT_COLORS = [
    (0.00, [0.05, 0.00, 0.00]),     # nothing
    (0.24, [0.38, 0.04, 0.01]),     # ember
    (0.40, [0.78, 0.17, 0.04]),     # deep orange
    (0.56, [1.00, 0.40, 0.11]),     # orange
    (0.72, [1.00, 0.66, 0.40]),     # peach
    (0.88, [1.00, 0.87, 0.74]),     # warm white
    (1.06, [0.98, 0.97, 1.00]),     # white hot
    (1.45, [0.66, 0.79, 1.00]),     # blue white (la side racing toward u)
]

# la photon ring: thin line of light hugging la shadow (light that almost got trapped)
PHOTON_RING = 0.95                  # how bright (0 = off)
PHOTON_RING_WIDTH = 0.075           # how thick

# la sky
STAR_COLORS = [[1.0, 1.0, 1.0], [0.78, 0.86, 1.0], [1.0, 0.85, 0.70]]
STARS = 0.0045                      # how many stars (chance per lil patch of sky)
MILKY_WAY = 0.42                    # faint dusty glow band behind la hole, gets bent around it (0 = off)
MILKY_WAY_COLORS = [[0.50, 0.55, 0.95], [0.95, 0.78, 0.62]]   # lavender blue + warm dust

# la vibe
BREATH_SECONDS = 7.5                # one slow breath
BREATH_GLOW = 0.12                  # how much la disk swells brighter each breath
BREATH_ZOOM = 0.012                 # tiny in n out w each breath
ROLL_SPEED = 0.0045                 # la whole view slowly turns (radians per sec, u barely notice)
GRAIN = 0.07                        # static fuzz on la brightness
STATIC_SWAPS = 0.010                # chance a lit spot flickers to a random char each frame
STATIC_TEARS = 0.035                # chance per frame of a lil sideways glitch tear
SCANLINE = 0.10                     # soft bright band rolling down la screen
SCANLINE_SECONDS = 4.5              # how long it takes to roll top to bottom
VIGNETTE = 0.38                     # darker corners
BLOOM = ((3, 175), (8, 155), (22, 140))   # (how blurry, how strong) for each glow layer

# ===================== screen / timing =====================

WIDTH, HEIGHT = 960, 760
FONT_SIZE = 8                       # smaller = more detail (7 = even more, 10 = faster)
RECORD_FPS = 30
LOOP_SECONDS = 22.5

RECORDING = "--record" in sys.argv
FRAMES_FOLDER = "frames_black_hole"

STARS_IN_AT = 2.4                   # stars fade in
LENS_AT, LENSED_AT = 4.2, 7.4       # la black hole starts bending la light
IGNITE_AT, IGNITED_AT = 7.6, 10.6   # la disk lights up from la inside out
ZOOM_AT, ZOOMED_AT = 9.0, 18.5      # slow push in
DIE_AT, DEAD_AT = 18.3, 20.2        # la disk dies down (outside in)
UNLENS_AT, UNLENSED_AT = 20.0, 21.5 # light un-bends
ZOOM_END = 1.10                     # how close la camera pushes in
ORBIT_SPEED = 0.035                 # camera drifting round la black hole (radians per sec)

# ===================== la physics setup =====================
# units: la event horizon radius = 1

CAMERA_DIST = 28.0
CAMERA_TILT = math.radians(7.5)     # how far above la disk we r (small = more edge on)
FOV = 0.00094                       # lens: smaller = bigger black hole
R_IN, R_OUT = 3.0, 12.5             # disk goes from la innermost stable orbit out to here
RAY_STEP = 2                        # trace a ray every 2 pixels
SAMPLES = 2                         # rays averaged per character (2 = 2x2)
MAX_STEPS = 1600
ESCAPE_R = 45.0
B_CRIT = 1.5 * math.sqrt(3)         # closest a ray can pass n still escape (la shadow edge)


# ===================== window + text grid =====================

if RECORDING:
    os.makedirs(FRAMES_FOLDER, exist_ok=True)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("black_hole.py")
font = pygame.font.SysFont("consolas,menlo,dejavusansmono,liberationmono,couriernew", FONT_SIZE, bold=True)
cell_w, cell_h = font.size("M")
COLS, ROWS = WIDTH // cell_w, HEIGHT // cell_h


def ease(start, end, x):
    """0 before start, 1 after end, smooth in between"""
    k = np.clip((x - start) / (end - start), 0.0, 1.0)
    return k * k * (3 - 2 * k)


# ===================== stage 1: bending la light =====================

cam_pos = np.array([0.0, CAMERA_DIST * math.sin(CAMERA_TILT), CAMERA_DIST * math.cos(CAMERA_TILT)])
forward = -cam_pos / np.linalg.norm(cam_pos)
right = np.cross(forward, [0.0, 1.0, 0.0])
right /= np.linalg.norm(right)
cam_up = np.cross(right, forward)

RAY_W, RAY_H = WIDTH // RAY_STEP, HEIGHT // RAY_STEP
RAY_NAMES = ("start_dir", "end_dir", "fate", "cross_r", "cross_phi", "light_spin", "impact")
CACHE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".black_hole_rays.npz")
CACHE_KEY = repr((CAMERA_DIST, CAMERA_TILT, FOV, R_IN, R_OUT, RAY_STEP, MAX_STEPS, ESCAPE_R, WIDTH, HEIGHT, 2))


def trace_rays():
    """shoots one ray per lil patch of screen n follows it as gravity bends it.
    remembers where it went thru la disk (up to 3 times) n where it ended up"""
    gy, gx = np.mgrid[0:RAY_H, 0:RAY_W]
    px = (gx + 0.5) * RAY_STEP - WIDTH / 2
    py = (gy + 0.5) * RAY_STEP - HEIGHT / 2
    d = forward + (px[..., None] * FOV) * right - (py[..., None] * FOV) * cam_up
    d = (d / np.linalg.norm(d, axis=-1, keepdims=True)).reshape(-1, 3)
    n = len(d)

    pos = np.tile(cam_pos, (n, 1))
    vel = d.copy()
    h2 = np.sum(np.cross(pos, vel) ** 2, axis=1)                 # stays la same la whole trip
    lam = -pos[:, 0] * vel[:, 2] + pos[:, 2] * vel[:, 0]          # spin of la light around la disk axis

    cross_r = np.full((n, 3), np.nan, np.float32)
    cross_phi = np.zeros((n, 3), np.float32)
    hits = np.zeros(n, np.int8)
    fate = np.zeros(n, np.int8)                                   # 1 = flew off to la stars, 2 = fell in
    active = np.arange(n)

    for _ in range(MAX_STEPS):
        if active.size == 0:
            break
        p, v, hh = pos[active], vel[active], h2[active]
        r = np.linalg.norm(p, axis=1)
        dt = np.clip(0.025 * r * r, 0.004, 0.9)[:, None]          # tiny steps near la hole, big ones far away
        a = -1.5 * hh[:, None] * p / r[:, None] ** 5              # how gravity bends light (schwarzschild)
        p2 = p + v * dt + 0.5 * a * dt * dt
        r2 = np.linalg.norm(p2, axis=1)
        a2 = -1.5 * hh[:, None] * p2 / r2[:, None] ** 5
        v2 = v + 0.5 * (a + a2) * dt

        crossed = p[:, 1] * p2[:, 1] < 0                          # went thru la disk plane
        if crossed.any():
            f = p[crossed, 1] / (p[crossed, 1] - p2[crossed, 1])
            q = p[crossed] + (p2[crossed] - p[crossed]) * f[:, None]
            rc = np.hypot(q[:, 0], q[:, 2])
            on_disk = (rc >= R_IN) & (rc <= R_OUT)
            ids = active[crossed][on_disk]
            k = hits[ids]
            room = k < 3
            ids, k, q, rc = ids[room], k[room], q[on_disk][room], rc[on_disk][room]
            cross_r[ids, k] = rc
            cross_phi[ids, k] = np.arctan2(q[:, 2], q[:, 0])
            hits[ids] += 1

        pos[active], vel[active] = p2, v2
        fell = r2 < 1.02
        flew = (r2 > ESCAPE_R) & (np.sum(p2 * v2, axis=1) > 0)
        fate[active[fell]] = 2
        fate[active[flew]] = 1
        active = active[~(fell | flew)]
    fate[active] = 2                                              # still circling la hole = basically lost

    final = vel / np.linalg.norm(vel, axis=1, keepdims=True)
    return (d.astype(np.float32), final.astype(np.float32), fate, cross_r, cross_phi,
            lam.astype(np.float32), np.sqrt(h2).astype(np.float32))


def load_rays():
    """uses la saved rays if la camera n lens settings didnt change, otherwise traces em fresh"""
    try:
        saved = np.load(CACHE_FILE)
        if str(saved["key"]) == CACHE_KEY:
            return tuple(saved[name] for name in RAY_NAMES)
    except (OSError, KeyError, ValueError):
        pass
    print("bending light around la black hole... (only la first time, takes a few secs)", flush=True)
    t0 = time.perf_counter()
    rays = trace_rays()
    print(f"done in {time.perf_counter() - t0:.1f}s", flush=True)
    try:
        np.savez(CACHE_FILE, key=CACHE_KEY, **dict(zip(RAY_NAMES, rays)))
    except OSError:
        pass
    return rays


start_dir, end_dir, fate, cross_r, cross_phi, light_spin, impact = load_rays()
fell_in = fate == 2


def orbit_speed(r):
    """how fast la disk spins at radius r (keplerian: inside goes way faster)"""
    return SPIN * np.sqrt(0.5 / r ** 3)


# doppler + gravity redshift for every spot where a ray hit la disk (never changes so we do it once)
with np.errstate(invalid="ignore"):
    shift = np.sqrt(np.clip(1 - 1.5 / cross_r, 0, 1)) / (1 - orbit_speed(cross_r) * light_spin[:, None])
shift = np.nan_to_num(shift, nan=1.0).astype(np.float32)

# which disk image each ray sees first (front, over la top, or under la bottom). used for character direction
flow_r = np.where(np.isnan(cross_r[:, 0]), cross_r[:, 1], cross_r[:, 0])

# photon ring: rays that skimmed la photon sphere. brighter on la side spinning toward u
ring = np.where(impact >= B_CRIT, np.exp(-(impact - B_CRIT) / PHOTON_RING_WIDTH),
                np.exp(-((B_CRIT - impact) / 0.015) ** 2)).astype(np.float32)
ring_side = np.clip(1 + 0.55 * SPIN * light_spin / np.maximum(impact, 1e-3), 0.35, 1.7).astype(np.float32)


# ===================== stage 2: la disk + sky =====================

def make_disk_texture():
    """gas lanes going round la disk: big clumpy lanes + thin wispy filaments"""
    rng = np.random.default_rng(21)
    r_bins, phi_bins = 320, 1200
    k = np.fft.fftfreq(phi_bins)

    def streaks(cutoff, r_blur):
        noise = rng.normal(size=(r_bins, phi_bins))
        noise = np.real(np.fft.ifft(np.fft.fft(noise, axis=1) * np.exp(-(k / cutoff) ** 2), axis=1))   # smear sideways
        weights = np.exp(-np.linspace(-2, 2, 2 * r_blur + 1) ** 2)
        noise = sum(w * np.roll(noise, i - r_blur, axis=0) for i, w in enumerate(weights)) / weights.sum()
        return (noise - noise.mean()) / noise.std()

    lanes = streaks(0.006, 4)
    wisps = streaks(0.022, 1)
    rr = np.linspace(0, 1, r_bins)[:, None]
    bands = sum(np.sin(rr * f + rng.uniform(0, 6.3)) * a for f, a in ((47, 0.5), (113, 0.35), (211, 0.25), (19, 0.4)))
    tex = np.exp(STREAKINESS * (0.45 * lanes + 0.35 * wisps + 0.35 * bands))
    return (tex / tex.mean()).astype(np.float32)


disk_tex = make_disk_texture()
TEX_R, TEX_PHI = disk_tex.shape

heat_at = np.array([h[0] for h in HEAT_COLORS])
heat_rgb = np.array([h[1] for h in HEAT_COLORS])


def heat_color(temp):
    """temperature -> color"""
    return np.stack([np.interp(temp, heat_at, heat_rgb[:, i]) for i in range(3)], -1)


_r = np.linspace(R_IN, R_OUT, 400)
TEMP_PEAK = ((_r / R_IN) ** -0.75 * (1 - np.sqrt(R_IN / _r)) ** 0.25).max()


def disk_temp(r):
    """hottest a lil outside la inner edge, cooler going out"""
    return (r / R_IN) ** -0.75 * np.clip(1 - np.sqrt(R_IN / r), 0, 1) ** 0.25 / TEMP_PEAK


band_normal = np.array([0.45, 1.0, -0.039])                     # tilted so it runs right behind la hole
band_normal /= np.linalg.norm(band_normal)
MILKY_WAY_COLORS = np.array(MILKY_WAY_COLORS)
STAR_COLORS = np.array(STAR_COLORS)


def sky_light(direction, t, backdrop):
    """stars + milky way in a direction"""
    theta = np.arccos(np.clip(direction[:, 1], -1, 1))
    phi = np.arctan2(direction[:, 2], direction[:, 0]) + ORBIT_SPEED * t
    a = (theta / 0.0033).astype(np.int64)
    b = ((phi % (2 * math.pi)) / 0.0033).astype(np.int64)
    h = ((a * 73856093) ^ (b * 19349663) ^ 0x5bd1e995) & 0xFFFFFF
    bright = np.where(h / float(0xFFFFFF) < STARS, 0.30 + 0.70 * (((h >> 7) % 997) / 997.0) ** 2, 0.0)
    bright = bright * (0.8 + 0.2 * np.sin(t * (1.2 + h % 4 * 0.5) + h % 13))   # soft twinkle
    light = STAR_COLORS[h % len(STAR_COLORS)] * bright[:, None]

    o = ORBIT_SPEED * t
    x = direction[:, 0] * math.cos(o) - direction[:, 2] * math.sin(o)
    z = direction[:, 0] * math.sin(o) + direction[:, 2] * math.cos(o)
    y = direction[:, 1]
    off = np.abs(x * band_normal[0] + y * band_normal[1] + z * band_normal[2])
    dust = (0.70 + 0.30 * np.sin(11 * x + 6 * z + 3) * np.sin(9 * y - 7 * x + 1)) * (0.8 + 0.2 * np.sin(41 * x + 37 * y))
    glow = MILKY_WAY * backdrop * np.exp(-(off / 0.075) ** 2) * dust
    tint = MILKY_WAY_COLORS[0] * (1 - dust[:, None]) + MILKY_WAY_COLORS[1] * dust[:, None]
    return light + tint * glow[:, None]


def shade(ids, t):
    """disk light n sky light for a bunch of rays at time t"""
    lens = float(ease(LENS_AT, LENSED_AT, t) * (1 - ease(UNLENS_AT, UNLENSED_AT, t)))
    lit_r = R_IN + (R_OUT + 1.5 - R_IN) * float(ease(IGNITE_AT, IGNITED_AT, t))         # lights up inside out
    die_r = R_OUT + 1.5 - (R_OUT + 1.5 - R_IN + 1.0) * float(ease(DIE_AT, DEAD_AT, t))  # dies outside in
    glow = float(ease(IGNITE_AT, IGNITE_AT + 1.5, t))
    breath = 1 + BREATH_GLOW * math.sin(2 * math.pi * t / BREATH_SECONDS)
    orbit = ORBIT_SPEED * t

    n = len(ids)
    disk = np.zeros((n, 3), np.float32)
    clear = np.ones(n, np.float32)                                # how much light still gets thru

    if lens > 0 and glow > 0:
        for k in range(3):
            r = cross_r[ids, k]
            hit = ~np.isnan(r)
            if not hit.any():
                continue
            idx = np.nonzero(hit)[0]
            rh = r[hit]
            g = shift[ids[hit], k]
            swirl = cross_phi[ids[hit], k] + orbit - orbit_speed(rh) * t * SPIN_SPEED   # gas going round
            ri = ((rh - R_IN) / (R_OUT - R_IN) * (TEX_R - 1)).astype(int)
            pi = ((swirl % (2 * math.pi)) / (2 * math.pi) * TEX_PHI).astype(int) % TEX_PHI
            tex = disk_tex[ri, pi]
            edge = ease(R_IN, R_IN + 0.3, rh) * (1 - ease(R_OUT - 3.5, R_OUT, rh))
            alive = (1 - ease(lit_r - 1.2, lit_r, rh)) * (1 - ease(die_r - 1.2, die_r, rh))
            temp = disk_temp(rh)
            power = g ** DOPPLER_POWER * temp ** 4 * tex * edge * alive * glow * breath
            bright = 1 - np.exp(-EXPOSURE * power)
            col = heat_color(g * temp * (0.85 + 0.15 * np.minimum(tex, 1.6))) * bright[:, None]
            alpha = DISK_ALPHA * np.clip(0.35 + 0.65 * tex, 0, 1) * edge * alive * min(glow * 1.5, 1)
            disk[idx] += (clear[idx] * alpha)[:, None] * col * 1.5
            clear[idx] *= 1 - alpha

    # photon ring: faint outline while la lens forms, bright once la disk is lit
    disk_on = glow * (1 - float(ease(DIE_AT, DEAD_AT, t)))
    ring_level = PHOTON_RING * lens * (0.18 + 0.82 * disk_on) * (1 + 1.5 * BREATH_GLOW * math.sin(2 * math.pi * t / BREATH_SECONDS))
    if ring_level > 0:
        w = ring[ids] * ring_level * ring_side[ids]
        disk += (clear * w)[:, None] * heat_color(0.82 + 0.28 * (ring_side[ids] - 1)) * 1.3

    # stars behind (bent by gravity as la lens turns on)
    d0, d1 = start_dir[ids], end_dir[ids]
    fell = fell_in[ids]
    if lens < 1:
        d1 = np.where(fell[:, None], d0, d1)
        dirs = d0 * (1 - lens) + d1 * lens
        dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    else:
        dirs = d1
    backdrop = 1 - 0.75 * float(ease(IGNITE_AT, IGNITED_AT, t)) + 0.75 * float(ease(DIE_AT, DEAD_AT, t))
    fade = float(ease(STARS_IN_AT, STARS_IN_AT + 1.5, t) * (1 - ease(LOOP_SECONDS - 0.8, LOOP_SECONDS - 0.1, t)))
    sky = sky_light(dirs, t, backdrop) * fade * np.where(fell, 1 - lens, 1.0)[:, None]   # la shadow eats la stars
    return disk, clear[:, None] * sky, ring[ids]


# ===================== stage 3: rays -> text cells =====================

cy, cx = np.mgrid[0:ROWS, 0:COLS]
cell_x = (cx + 0.5) * cell_w - WIDTH / 2                          # cell centers relative to la screen middle
cell_y = (cy + 0.5) * cell_h - HEIGHT / 2
sub = (np.arange(SAMPLES) + 0.5) / SAMPLES - 0.5
sample_x = np.stack([cell_x + ox * cell_w for oy in sub for ox in sub])
sample_y = np.stack([cell_y + oy * cell_h for oy in sub for ox in sub])


def ray_index(x, y, zoom, roll):
    """screen spot -> which traced ray to look at (w la zoom n slow roll)"""
    c, s = math.cos(roll), math.sin(roll)
    rx = (x * c - y * s) / zoom + WIDTH / 2
    ry = (x * s + y * c) / zoom + HEIGHT / 2
    gx = np.clip((rx / RAY_STEP).astype(int), 0, RAY_W - 1)
    gy = np.clip((ry / RAY_STEP).astype(int), 0, RAY_H - 1)
    return gy * RAY_W + gx


def flow_chars(field):
    """- / | \\ that follow la lines of a field (like la disk rings or la photon ring)"""
    grad_y, grad_x = np.gradient(field, cell_h, cell_w)
    ang = np.degrees(np.arctan2(grad_x, grad_y)) % 180
    chars = np.select([(ang < 22.5) | (ang >= 157.5), ang < 67.5, ang < 112.5], ["-", "/", "|"], "\\")
    return chars, ~np.isnan(grad_x) & ~np.isnan(grad_y)


def render(t):
    """la whole scene -> color per text cell + which way la light flows there"""
    breath = math.sin(2 * math.pi * t / BREATH_SECONDS)
    zoom = (1 + (ZOOM_END - 1) * float(ease(ZOOM_AT, ZOOMED_AT, t))) * (1 + BREATH_ZOOM * breath)
    roll = ROLL_SPEED * t
    ids = ray_index(sample_x, sample_y, zoom, roll).ravel()
    disk, sky, ring_w = shade(ids, t)
    n = SAMPLES * SAMPLES
    disk = disk.reshape(n, ROWS, COLS, 3).mean(0)                # disk gets smoothed over la cell
    sky = sky.reshape(n, ROWS, COLS, 3).max(0)                   # stars r tiny points so keep la brightest
    ring_w = ring_w.reshape(n, ROWS, COLS).mean(0)

    center = ray_index(cell_x, cell_y, zoom, roll)
    disk_dir, disk_ok = flow_chars(flow_r[center].astype(float))
    ring_dir, ring_ok = flow_chars(impact[center].astype(float))
    on_ring = (ring_w > 0.35) & ring_ok
    dir_chars = np.where(on_ring, ring_dir, disk_dir)
    dir_ok = on_ring | disk_ok
    starry = sky.max(axis=2) > np.maximum(disk.max(axis=2), 0.02)
    return disk + sky, starry, dir_chars, dir_ok


# ===================== stage 4: characters + static =====================

vignette = 1 - VIGNETTE * ((cell_x / (WIDTH / 2)) ** 2 + (cell_y / (HEIGHT / 2)) ** 2) / 2
row_ids = np.arange(ROWS)[:, None]
STATIC_CHARS = np.array(list(".:-=+*#%"))


def to_ascii(rgb, starry, dir_chars, dir_ok, t, rand):
    """brightness -> characters, plus grain, flicker, scanline n tears"""
    scan_row = (t / SCANLINE_SECONDS % 1) * ROWS * 1.4 - ROWS * 0.2
    fx = (1 + GRAIN * rand.standard_normal((ROWS, COLS))) * vignette
    fx = fx * (1 + SCANLINE * np.exp(-((row_ids - scan_row) / 2.5) ** 2)) * np.where(row_ids % 2, 0.96, 1.0)
    rgb = rgb * fx[..., None]
    light = rgb.max(axis=2)

    # dim specks, flowy lines for la disk n ring, chunky stuff for la hot parts
    chars = np.full((ROWS, COLS), " ")
    chars = np.where(light > 0.035, ".", chars)
    chars = np.where(light > 0.10, ":", chars)
    chars = np.where(light > 0.18, np.where(dir_ok, dir_chars, "+"), chars)
    chars = np.where((light > 0.50) & dir_ok & (dir_chars == "-"), "=", chars)
    chars = np.where(light > 0.68, "%", chars)
    chars = np.where(light > 0.82, "#", chars)
    chars = np.where(light > 0.94, "@", chars)
    chars = np.where(starry & (light > 0.035), np.where(light > 0.5, "*", np.where(light > 0.2, "+", ".")), chars)

    # static: random flickers on lit spots
    flick = (light > 0.10) & ~starry & (rand.random((ROWS, COLS)) < STATIC_SWAPS)
    chars = np.where(flick, STATIC_CHARS[rand.integers(0, len(STATIC_CHARS), (ROWS, COLS))], chars)

    # static: every now n then a couple rows slip sideways for a frame
    if rand.random() < STATIC_TEARS:
        r0 = rand.integers(0, ROWS - 3)
        rows = slice(r0, r0 + rand.integers(1, 4))
        step = int(rand.choice([-2, -1, 1, 2]))
        chars[rows] = np.roll(chars[rows], step, axis=1)
        rgb[rows] = np.roll(rgb[rows], step, axis=1) * 1.15
    return chars, (np.clip(rgb, 0, 1) * 255 // 8 * 8).astype(np.int32)


# ===================== text =====================

def intro_text(t, rand):
    """cursor -> types TYPED -> holds -> glitches away -> cursor at la end"""
    row = ROWS // 2
    left = COLS // 2 - len(TYPED) // 2
    cursor = "_" if (t * 2.2) % 1 < 0.55 else " "
    out = []
    if t < 0.3:
        out.append((cursor, COLS // 2, row, TEXT_COLOR))
    elif t < 1.1:
        shown = int((t - 0.3) / 0.8 * len(TYPED)) + 1
        for i, ch in enumerate(TYPED[:shown] + "_"):
            out.append((ch, left + i, row, TEXT_COLOR))
    elif t < 1.9:
        for i, ch in enumerate(TYPED + cursor):
            out.append((ch, left + i, row, TEXT_COLOR))
    elif t < 2.35:
        fade = 1 - (t - 1.9) / 0.45
        for i, ch in enumerate(TYPED):
            if rand.random() < 1 - fade * 0.8:
                ch = DECODE_CHARS[rand.integers(len(DECODE_CHARS))]
            if rand.random() < fade + 0.2:
                g = int(255 * fade)
                out.append((ch, left + i, row, (g, int(g * 0.8), int(g * 0.6))))
    elif t > LOOP_SECONDS - 0.6:
        out.append((cursor, COLS // 2, row, TEXT_COLOR))
    return out


glyphs = {}


def get_glyph(ch, key):
    """renders each (character, color) once n reuses it so its not slow"""
    g = glyphs.get((ch, key))
    if g is None:
        g = glyphs[(ch, key)] = font.render(ch, True, ((key >> 16) & 255, (key >> 8) & 255, key & 255))
    return g


cell_px = (cx * cell_w).ravel()
cell_py = (cy * cell_h).ravel()


# ===================== main loop =====================

def main():
    rand = np.random.default_rng(5)
    start = time.perf_counter()
    frame = 0
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                start = time.perf_counter()

        t = frame / RECORD_FPS if RECORDING else (time.perf_counter() - start) % LOOP_SECONDS
        screen.fill(BACKGROUND)
        to_draw = []

        if t > STARS_IN_AT:
            chars, colors = to_ascii(*render(t), t, rand)
            keys = ((colors[..., 0] << 16) | (colors[..., 1] << 8) | colors[..., 2]).ravel()
            spots = np.flatnonzero((chars.ravel() != " ") & (keys > 0))
            to_draw = [(get_glyph(ch, k), (x, y)) for ch, k, x, y in
                       zip(chars.ravel()[spots].tolist(), keys[spots].tolist(),
                           cell_px[spots].tolist(), cell_py[spots].tolist())]

        for ch, c, r, col in intro_text(t, rand):
            if ch != " ":
                key = (col[0] << 16) | (col[1] << 8) | col[2]
                to_draw.append((get_glyph(ch, key), (c * cell_w, r * cell_h)))
        screen.blits(to_draw, doreturn=False)

        # glow: shrinks it + blurs it + adds it back on top (3 sizes = soft dreamy bloom)
        for shrink, strength in BLOOM:
            small = pygame.transform.smoothscale(screen, (WIDTH // shrink, HEIGHT // shrink))
            small.fill((strength, strength, strength), special_flags=pygame.BLEND_MULT)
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
