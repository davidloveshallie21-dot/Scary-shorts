"""Ep 9 - THE 14TH STEP: cast, sets, forum UI and the Stairwright (official realtoon style, vertical Short).
Palette: sickly yellow bare-bulb light on old wood against cold blue-black depth below; warm amber living room for contrast.

NEW CREATURE (copy into shared/entities.py later): the Stairwright
  stairwright_top(...)   - seen from the top of the stairs: a very long flat body lying along the steps like a stair runner,
                           wood-grain skin, many thin knuckled fingers gripping the step edges, a narrow nosing-shaped head
  stairwright_side(...)  - the same body in a cutaway side view, draped over treads and risers, fingers curled over each nosing,
                           its head (shaped like a step's nosing) can lift off the step
  stairwright_face(...)  - close-up: a step whose nosing peels up into a narrow face (knot-hole eyes, a split-grain smile)
  It only moves when nobody is looking: one step closer between cuts."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, lowbody as LB
from rt2 import Canvas, sh

ST, HC = R.SKIN_TONES, R.HAIR_COLORS
# Dev (narrator, 38): medium-brown South Asian skin, heavy build, short black hair graying at the temples, trimmed beard, glasses,
# gray zip hoodie over a mustard tee
DEV = R.Look(female=False, skin=ST["brown"], hair=HC["black"], hair_style="short", top=(118, 120, 124), top_style="hoodie", top2=(206, 160, 48),
             build="heavy", age=38, iris=(46, 32, 24), glasses=True, beard=(34, 30, 30), temples=(150, 148, 146))
DEV_LEGS = LB.Legs((50, 56, 70), (40, 34, 30), "jeans", shoe_kind="sneaker")

F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
SW, SH = 1400, 2400
WOOD = (150, 112, 74); WOOD_D = (104, 74, 48); PAINT = (128, 62, 52)     # old stair wood + worn oxblood paint
BULB = (255, 226, 130); DEEP = (14, 20, 34)

def _rect(c, x0, y0, x1, y1, col, lw=2.0): c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, lw, smooth=False)
def mixc(a, b, u): u = min(1, max(0, u)); return tuple(int(x + (y - x) * u) for x, y in zip(a, b))

# =============================================================== TOP VIEW: looking down the stairs from the top
VP = (700, 520)        # vanishing point (the dark far end)
def step_geom(n):
    """screen geometry of n steps seen from the top: list of (y_near, y_far, half_w_near, half_w_far) per tread.
    More steps = the stair reaches deeper (compressed toward the vanishing point)."""
    g = []; depth = 0.30 * (13 / max(13, n)) ** 0.35
    for i in range(n):
        z0, z1 = 1 + i * depth * 1.0, 1 + (i + 0.82) * depth
        y0 = VP[1] + (2500 - VP[1]) / z0; y1 = VP[1] + (2500 - VP[1]) / z1
        g.append((y0, y1, 760 / z0, 760 / z1))
    return g

def light_k(i, n, base=13):
    """bulb light falloff down the stair: warm and readable for the house's own steps, cold blue-black below"""
    return max(0.0, 1 - i / (base + 2)) ** 1.3

@functools.lru_cache(maxsize=12)
def build_stairs_top(n=13, glasses=False):
    c = Canvas(SW, SH); r = np.random.default_rng(3)
    _rect(c, 0, 0, SW, SH, DEEP, 0)
    g = step_geom(n)
    # walls: left = old beadboard paneling (lit), right = rough stone basement wall
    yb = g[-1][1]; hwb = g[-1][3]
    c.shape([(0, 0), (VP[0] - hwb - 30, yb - 260), (VP[0] - hwb, yb), (0, SH)], (120, 104, 70), 2.2, smooth=False)
    c.shape([(SW, 0), (VP[0] + hwb + 30, yb - 260), (VP[0] + hwb, yb), (SW, SH)], (92, 92, 96), 2.2, smooth=False)
    for k in range(16):   # beadboard grooves converging
        u = k / 16; x0 = u * 520; c.stroke([(x0, -40 + u * 300), (VP[0] - hwb - 10 + u * 6, yb - 200 + u * 150)], 1.2, (86, 72, 48))
    for k in range(60):   # stones on the right wall
        u = r.uniform(0, 1); yy = r.uniform(0, SH)
        xin = VP[0] + hwb + (SW - VP[0] - hwb) * (abs(yy - yb) / max(1, SH - yb)) ** 0.8 if yy > yb else VP[0] + hwb + 40
        x = r.uniform(xin, SW); s = 14 + (x - 700) / 18
        c.ell((x - s * 1.4, yy - s, x + s * 1.4, yy + s), sh((104, 104, 108), r.uniform(0.75, 1.05)), 1.2)
    # treads, far to near
    for i in range(n - 1, -1, -1):
        y0, y1, hw0, hw1 = g[i]; k = light_k(i, n)
        tc = mixc(DEEP, WOOD, 0.15 + 0.85 * k); pc = mixc(DEEP, PAINT, 0.12 + 0.88 * k)
        c.shape([(VP[0] - hw0, y0), (VP[0] + hw0, y0), (VP[0] + hw1, y1), (VP[0] - hw1, y1)], tc, 1.6 + k, smooth=False)
        # worn paint: oxblood at the sides, bare wood worn pale down the middle where feet go
        for s in (-1, 1):
            c.shape([(VP[0] + s * hw0, y0), (VP[0] + s * hw0 * 0.62, y0), (VP[0] + s * hw1 * 0.62, y1), (VP[0] + s * hw1, y1)], pc, 0, smooth=False)
        for j in range(5):   # grain lines across the tread
            v = (j + 0.5) / 5; yy = y0 + (y1 - y0) * v; hw = hw0 + (hw1 - hw0) * v
            c.stroke([(VP[0] - hw * 0.95, yy), (VP[0] - hw * 0.2, yy + r.uniform(-2, 2)), (VP[0] + hw * 0.4, yy), (VP[0] + hw * 0.95, yy)], 0.8, sh(tc, 0.82))
        # rounded nosing (the front edge, toward the camera)
        c.shape([(VP[0] - hw0, y0), (VP[0] + hw0, y0), (VP[0] + hw0, y0 - 10 * hw0 / 760 - 4), (VP[0] - hw0, y0 - 10 * hw0 / 760 - 4)], sh(tc, 1.12), 1.0, smooth=False)
        if i < 13 and k > 0.25:   # nail heads
            for s in (-1, 1): c.ell((VP[0] + s * hw0 * 0.8 - 3, y0 - 20 * hw0 / 760 - 3, VP[0] + s * hw0 * 0.8 + 3, y0 - 20 * hw0 / 760 + 3), (60, 54, 50), 0)
    # handrail on the left wall, light switch plate at top right
    c.stroke([(-20, 1500), (VP[0] - hwb - 10, yb - 120)], 16, (70, 50, 34)); c.stroke([(-20, 1490), (VP[0] - hwb - 10, yb - 126)], 4, (130, 100, 70))
    for (x, y) in ((140, 1430), (420, 1000)):   # rail brackets
        c.shape([(x - 10, y - 14), (x + 10, y - 14), (x + 10, y + 20), (x - 10, y + 20)], (80, 80, 84), 1.2, smooth=False)
    if glasses:   # Dev's glasses folded on the top step
        y0, y1, hw0, hw1 = g[0]; gy = (y0 + y1) / 2 + 20
        for s in (-1, 1): c.ell((700 + s * 70 - 56, gy - 34, 700 + s * 70 + 56, gy + 34), None, 5, (60, 44, 36))
        c.stroke([(686, gy - 8), (700, gy - 16), (714, gy - 8)], 5, (60, 44, 36)); c.stroke([(586, gy), (540, gy + 60)], 4, (60, 44, 36)); c.stroke([(814, gy), (860, gy + 60)], 4, (60, 44, 36))
        for s in (-1, 1): c.stroke([(700 + s * 70 - 30, gy - 18), (700 + s * 70 - 10, gy - 26)], 3, (240, 240, 230))
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.2)
    # light: bulb pool near the top of the frame (bulb hangs above the camera) + darkness swallowing the far steps
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    pool = np.exp(-(((xx - 600) / 900) ** 2 + ((yy - 2000) / 1100) ** 2))[..., None]
    deep = np.clip((yy - VP[1]) / 900, 0, 1)[..., None] ** 0.8
    out = rgb.astype(np.float32) * (0.45 + 0.65 * pool) * (0.25 + 0.75 * deep) + pool * np.array([40, 30, 4], np.float32)
    out = out * (1 - 0.0) + (1 - deep) * np.array([4, 8, 20], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

def _grain_strip(c, pts_l, pts_r, col, r, lines=7):
    """a long flat body: polygon between two edge polylines, with wood-grain lines running down its length"""
    c.shape(pts_l + pts_r[::-1], col, 2.4, smooth=True)
    for j in range(lines):
        v = (j + 0.5) / lines; pts = []
        for (a, b) in zip(pts_l, pts_r):
            pts.append((a[0] + (b[0] - a[0]) * v + r.uniform(-2, 2), a[1] + (b[1] - a[1]) * v))
        c.stroke(pts, 1.0 + (j % 3 == 1), sh(col, 0.7))
    for k in range(len(pts_l) // 3):   # dark knots in the grain
        i = r.integers(1, len(pts_l) - 1); v = r.uniform(0.25, 0.75); a, b = pts_l[i], pts_r[i]
        x, y = a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v; s = abs(b[0] - a[0]) * 0.08 + 2
        c.ell((x - s * 1.6, y - s, x + s * 1.6, y + s), sh(col, 0.5), 1.0)

def finger_joints(c, pts, w, col):
    """a long knuckled finger through explicit joints, tapering toward a dark nail tip"""
    for k in range(len(pts) - 1):
        ww = w * (1 - 0.18 * k); c.stroke([pts[k], pts[k + 1]], ww + 3, (22, 18, 16), smooth=False); c.stroke([pts[k], pts[k + 1]], ww, col, smooth=False)
    for k, p in enumerate(pts[1:-1]):
        ww = w * (1 - 0.18 * k) * 0.8; c.ell((p[0] - ww, p[1] - ww * 0.8, p[0] + ww, p[1] + ww * 0.8), sh(col, 0.92), 1.4)
        c.stroke([(p[0] - ww * 0.5, p[1] - ww * 0.3), (p[0] + ww * 0.5, p[1] - ww * 0.1)], 1.2, sh(col, 0.6))
    c.ell((pts[-1][0] - w * 0.4, pts[-1][1] - w * 0.4, pts[-1][0] + w * 0.4, pts[-1][1] + w * 0.4), (36, 26, 20), 0)
def finger(c, base, tip, w, col, knuckles=3, curl=0.0):
    """one long thin knuckled finger from base to tip (curl bends the last joint down over an edge)"""
    pts = [base]
    for k in range(1, knuckles + 1):
        u = k / knuckles; pts.append((base[0] + (tip[0] - base[0]) * u, base[1] + (tip[1] - base[1]) * u + (curl * w * 2.6 if k == knuckles else 0)))
    c.stroke(pts, w + 2.4, (22, 18, 16), smooth=False); c.stroke(pts, w, col, smooth=False)
    for p in pts[1:-1]: c.ell((p[0] - w * 0.75, p[1] - w * 0.6, p[0] + w * 0.75, p[1] + w * 0.6), sh(col, 0.85), 1.2)   # knobbly knuckles
    c.ell((pts[-1][0] - w * 0.55, pts[-1][1] - w * 0.55, pts[-1][0] + w * 0.55, pts[-1][1] + w * 0.55), (40, 30, 24), 0)   # dark nail tip

SKIN_W = (78, 50, 34)      # the Stairwright's wood-grain skin (darker, redder than the stairs, like a stained runner)
@functools.lru_cache(maxsize=24)
def stairwright_top(n, a, b, face=0.0, seed=0, alpha_k=1.0):
    """the Stairwright lying along steps a..b (a = its head end, nearest the top), seen from the top of the stairs.
    returns (rgb, mask) layer the size of the stair set. face 0..1 = the head lifting off its step (top-view hint)"""
    c = Canvas(SW, SH); r = np.random.default_rng(40 + seed); g = step_geom(n)
    a, b = max(0, a), min(n - 1, b)
    L, Rr = [], []
    for i in range(a, b + 1):
        y0, y1, hw0, hw1 = g[i]
        for v in (0.0, 0.5):
            y = y0 + (y1 - y0) * v; hw = hw0 + (hw1 - hw0) * v; w = hw * (0.30 + 0.02 * math.sin(i * 1.7 + v * 3))
            L.append((VP[0] - w, y)); Rr.append((VP[0] + w, y))
    k0 = light_k(a, n)
    col = mixc(DEEP, SKIN_W, 0.25 + 0.75 * k0)
    _grain_strip(c, L, Rr, col, r, 7)
    # fingers: from the body's edges out to the tread edges, curled over each nosing (several per step, each side)
    for i in range(a, b + 1):
        y0, y1, hw0, hw1 = g[i]; kk = light_k(i, n); fc = mixc(DEEP, (196, 160, 120), 0.25 + 0.75 * kk)
        for s in (-1, 1):
            for j in range(3):
                v = 0.15 + j * 0.28; y = y0 + (y1 - y0) * v; hw = hw0 + (hw1 - hw0) * v
                bx = VP[0] + s * hw * 0.28; tx = VP[0] + s * hw * (0.62 + 0.12 * j + r.uniform(-0.05, 0.05))
                finger(c, (bx, y), (tx, y0 - 4 + r.uniform(-4, 4) + (y - y0) * 0.1), max(3.5, 13 * hw0 / 760), fc, 3, 0.6)
    # the head: a narrow bar shaped like a step's nosing, at the near end; lifts toward us (face)
    y0, y1, hw0, hw1 = g[a]; hw = hw0 * 0.36; hy = y0 - 6 - face * 120 * hw0 / 760; hh = (16 + face * 70) * hw0 / 760
    c.shape([(VP[0] - hw, hy + hh), (VP[0] - hw - 8, hy), (VP[0] - hw * 0.6, hy - hh * 0.9), (VP[0] + hw * 0.6, hy - hh * 0.9), (VP[0] + hw + 8, hy), (VP[0] + hw, hy + hh)], sh(col, 1.15), 2.6)
    if face > 0.3:
        for s in (-1, 1):
            ex = VP[0] + s * hw * 0.45; c.ell((ex - 14, hy - 10, ex + 14, hy + 8), (12, 8, 8), 1.2); c.ell((ex - 3, hy - 4, ex + 3, hy + 2), (240, 230, 190), 0)
        c.stroke([(VP[0] - hw * 0.7, hy + hh * 0.45), (VP[0], hy + hh * 0.6), (VP[0] + hw * 0.7, hy + hh * 0.45)], 3, (16, 10, 10))
    rgb, m = c.done()
    return rgb, m * alpha_k

def comp(dst, layer):
    rgb, m = layer; return K.blend(dst, rgb, m)

# =============================================================== SIDE VIEW: cutaway of the stairwell
S2W, S2H = 2700, 3600
RISE, RUN = 120, 150
TOP = (520, 1000)     # x where the first step starts, y of the hallway floor/landing
def nose(i):
    """screen point of step i's nosing (i = 0 first step down); tread i surface y"""
    return TOP[0] + i * RUN, TOP[1] + (i + 1) * RISE
def tread_y(i): return TOP[1] + (i + 1) * RISE
FLOOR13 = tread_y(12)  # the basement floor = level of the 13th step

@functools.lru_cache(maxsize=8)
def build_stairs_side(n=13):
    c = Canvas(S2W, S2H); r = np.random.default_rng(5)
    _rect(c, 0, 0, S2W, S2H, DEEP, 0)
    # back wall: old beadboard down to the floor line, then stone foundation
    c.shape([(0, 0), (S2W, 0), (S2W, FLOOR13), (0, FLOOR13)], (118, 102, 70), 0, smooth=False)
    for x in range(0, S2W, 44): c.stroke([(x, 0), (x, FLOOR13)], 1.2, (92, 78, 52))
    c.shape([(0, 300), (S2W, 300), (S2W, 330), (0, 330)], (96, 78, 52), 1.6, smooth=False)
    # hallway at the top: door frame + warm light spilling
    c.shape([(0, 0), (TOP[0] - 40, 0), (TOP[0] - 40, TOP[1]), (0, TOP[1])], (150, 120, 84), 2.4, smooth=False)
    c.shape([(TOP[0] - 70, 160), (TOP[0] - 20, 160), (TOP[0] - 20, TOP[1]), (TOP[0] - 70, TOP[1])], (104, 76, 52), 2.4, smooth=False)
    c.shape([(0, TOP[1]), (TOP[0], TOP[1]), (TOP[0], TOP[1] + 40), (0, TOP[1] + 40)], (96, 72, 50), 2.2, smooth=False)
    # stone basement wall below the floor line (and the real basement floor)
    c.shape([(0, FLOOR13), (S2W, FLOOR13), (S2W, S2H), (0, S2H)], (60, 62, 68), 0, smooth=False)
    for k in range(140):
        x, y = r.uniform(0, S2W), r.uniform(FLOOR13, S2H); s = r.uniform(26, 48)
        c.ell((x - s * 1.5, y - s, x + s * 1.5, y + s), sh((86, 88, 94), r.uniform(0.7, 1.05)), 1.4)
    # concrete floor slab at step 13 level (to the right of the stair)
    fx = nose(12)[0] + RUN
    c.shape([(fx, FLOOR13), (S2W, FLOOR13), (S2W, FLOOR13 + 60), (fx, FLOOR13 + 60)], (120, 118, 112), 2.4, smooth=False)
    # props on the basement floor: a water heater + boxes (it's a real basement)
    c.shape([(fx + 520, FLOOR13 - 520), (fx + 760, FLOOR13 - 520), (fx + 760, FLOOR13), (fx + 520, FLOOR13)], (150, 150, 146), 2.4)
    c.ell((fx + 520, FLOOR13 - 560, fx + 760, FLOOR13 - 480), (170, 170, 166), 2.0)
    c.stroke([(fx + 600, FLOOR13 - 560), (fx + 600, FLOOR13 - 760)], 10, (120, 110, 90))
    for (bx, bw, bh, bc) in ((fx + 120, 260, 200, (170, 136, 92)), (fx + 160, 200, 150, (156, 124, 84))):
        yb = FLOOR13 if bw == 260 else FLOOR13 - 200
        c.shape([(bx, yb - bh), (bx + bw, yb - bh), (bx + bw, yb), (bx, yb)], bc, 2.2, smooth=False); c.stroke([(bx, yb - bh + 30), (bx + bw, yb - bh + 30)], 2, sh(bc, 0.7))
    if n > 13:   # the floor is broken through: the stair keeps going down into the dark
        hx0 = nose(12)[0] - 40; hx1 = nose(min(n - 1, 13))[0] + RUN + 120
        c.shape([(hx0, FLOOR13 + 60), (hx0 + 60, FLOOR13 - 6), (hx1 - 40, FLOOR13 - 4), (hx1, FLOOR13 + 70), (hx1 + 60, S2H), (hx0 - 10, S2H)], (8, 10, 18), 2.4)
    # stringer + steps
    for i in range(n):
        x, y = nose(i); k = light_k(i, n)
        tc = mixc(DEEP, WOOD, 0.12 + 0.88 * k); rc = mixc(DEEP, WOOD_D, 0.12 + 0.88 * k); pc = mixc(DEEP, PAINT, 0.12 + 0.88 * k)
        c.shape([(x - RUN, y - RISE), (x - RUN, y), (x + 6, y), (x + 6, y + 26), (x - RUN, y + 26)], rc, 0, smooth=False)
        c.shape([(x, y - RISE + 4), (x, y), (x + 6, y)], rc, 0, smooth=False)
        _rect(c, x - 4, y - RISE + 0, x + 4, y, rc, 1.4)                              # riser
        _rect(c, x, y - 2, x + RUN + 14, y + 22, tc, 2.0)                               # tread with nosing overhang
        c.shape([(x + RUN + 4, y - 2), (x + RUN + 18, y + 4), (x + RUN + 18, y + 18), (x + RUN + 4, y + 22)], sh(tc, 1.1), 1.4)
        _rect(c, x + 10, y - 2, x + RUN - 10, y + 6, pc, 0)                            # worn paint on the tread top
    # solid side board (stringer) under the whole flight so the steps read as a staircase
    prof = []
    for i in range(n): x, y = nose(i); prof += [(x, y - RISE + 22), (x, y)]
    xl, yl = nose(n - 1); prof += [(xl + RUN + 14, yl), (xl + RUN + 14, yl + 260), (nose(0)[0] - 10, nose(0)[1] + 140)]
    c.shape(prof, mixc(DEEP, (92, 66, 44), 0.75), 2.4, smooth=False)
    for i in range(n):   # tread edges + risers drawn again on top of the side board, lit by the bulb
        x, y = nose(i); k = light_k(i, n); tc = mixc(DEEP, WOOD, 0.12 + 0.88 * k)
        _rect(c, x - 6, y - RISE + 20, x + 6, y, mixc(DEEP, WOOD_D, 0.15 + 0.85 * k), 1.6)
        _rect(c, x - 6, y - 4, x + RUN + 16, y + 26, tc, 2.2); _rect(c, x + 8, y - 4, x + RUN - 6, y + 4, mixc(DEEP, PAINT, 0.12 + 0.88 * k), 0)
    # stringer board under the steps
    # bare bulb on its cord at the top + pull chain
    c.stroke([(TOP[0] + 280, 0), (TOP[0] + 280, 520)], 3, (30, 26, 24))
    c.shape([(TOP[0] + 262, 520), (TOP[0] + 298, 520), (TOP[0] + 298, 556), (TOP[0] + 262, 556)], (150, 140, 110), 1.6, smooth=False)
    c.ell((TOP[0] + 246, 552, TOP[0] + 314, 630), BULB, 1.6)
    c.stroke([(TOP[0] + 300, 560), (TOP[0] + 312, 760)], 1.4, (180, 170, 140))
    # handrail
    c.stroke([(TOP[0] - 20, TOP[1] - 380), (nose(min(n, 13) - 1)[0] + 60, nose(min(n, 13) - 1)[1] - 380)], 18, (76, 54, 36))
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.2)
    yy, xx = np.mgrid[0:S2H, 0:S2W].astype(np.float32)
    bx, by = TOP[0] + 280, 590
    pool = np.exp(-(((xx - bx - 500) / 1800) ** 2 + ((yy - by - 900) / 1800) ** 2))[..., None]
    hall = np.exp(-(((xx - 150) / 500) ** 2 + ((yy - 600) / 700) ** 2))[..., None]
    out = rgb.astype(np.float32) * (0.22 + 0.9 * pool) + pool * np.array([46, 34, 0], np.float32) + hall * np.array([40, 26, 8], np.float32)
    out += np.clip((yy - FLOOR13) / 1200, 0, 1)[..., None] * np.array([0, 4, 16], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

@functools.lru_cache(maxsize=24)
def stairwright_side(n, a, b, lift=0.0, seed=0):
    """the Stairwright draped over steps a..b in the side view; lift 0..1 = its nosing-shaped head rising off step a"""
    c = Canvas(S2W, S2H); r = np.random.default_rng(70 + seed)
    a, b = max(0, a), min(n - 1, b)
    top, bot = [], []
    for i in range(a, b + 1):
        x, y = nose(i)
        top += [(x - 2, y - 14), (x + RUN + 6, y - 14), (x + RUN + 22, y - 6)]
        bot += [(x + 6, y - 2), (x + RUN - 2, y - 2), (x + RUN + 8, y + 2)]
    k0 = light_k(a, n); col = mixc(DEEP, SKIN_W, 0.25 + 0.75 * k0)
    c.shape(top + bot[::-1], col, 2.2, smooth=False)
    for j in range(2): c.stroke([(p[0], p[1] + 4 + j * 4) for p in top], 1.0, sh(col, 0.7), smooth=False)
    for i in range(a, b + 1):   # fingers curled down over every nosing
        x, y = nose(i); fc = mixc(DEEP, (196, 160, 120), 0.25 + 0.75 * light_k(i, n))
        for j in range(3):
            fx = x + RUN + 10 + j * 5; finger(c, (fx - 30 + j * 8, y - 10), (fx + 6, y + 40 + j * 10 + r.uniform(0, 14)), 5, fc, 3, 0.4)
    # head at the upper end, hinged at its back edge
    x, y = nose(a); ang = lift * 62
    hx, hy = x + 10, y - 12; Lh = 190
    pts = [(0, 0), (Lh, -4), (Lh + 18, 8), (Lh + 10, 26), (0, 22)]
    ca, sa = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
    P = [(hx + px * ca - py * sa, hy + px * sa + py * ca) for px, py in pts]
    c.shape(P, sh(col, 1.15), 2.6, smooth=False)
    if lift > 0.2:
        ex, ey = hx + (Lh * 0.75) * ca - 8 * sa, hy + (Lh * 0.75) * sa + 8 * ca
        c.ell((ex - 10, ey - 6, ex + 10, ey + 6), (12, 8, 8), 1); c.ell((ex - 2, ey - 2, ex + 2, ey + 2), (240, 230, 190), 0)
    rgb, m = c.done(); return rgb, m

# =============================================================== CLOSE-UP: a step's nosing lifts up into a face (1080 x 1920 frame)
@functools.lru_cache(maxsize=40)
def stairwright_face(lift=0.0, fingers=0.0, deep_k=1.0):
    """lift 0 = an ordinary worn step (faint knot-holes only), 1 = the narrow face fully raised toward us.
    fingers 0..1 = how many thin fingers grip the step edges around it"""
    c = Canvas(1080, 1920); r = np.random.default_rng(9)
    _rect(c, 0, 0, 1080, 1920, DEEP, 0)
    # three steps seen from just above: tread (light), nosing, riser (dark) - the middle one is the creature
    rows = [(260, 640), (760, 1180), (1290, 1720)]   # (tread top y, nosing y)
    for k, (ty, ny) in enumerate(rows):
        lk = (0.55, 0.85, 1.0)[k] * deep_k
        tc = mixc(DEEP, WOOD, 0.2 + 0.8 * lk); pc = mixc(DEEP, PAINT, 0.2 + 0.8 * lk); rc = mixc(DEEP, WOOD_D, 0.15 + 0.6 * lk)
        _rect(c, -10, ty - 400, 1090, ty, rc, 2.4)                       # riser of the step behind
        _rect(c, -10, ty, 1090, ny, tc, 2.4)                              # tread
        for s in (-1, 1): c.shape([(540 + s * 560, ty), (540 + s * 300, ty), (540 + s * 300, ny), (540 + s * 560, ny)], pc, 0, smooth=False)
        for j in range(9): yy = ty + (ny - ty) * (j + 0.5) / 9; c.stroke([(-10, yy), (300, yy + r.uniform(-6, 6)), (700, yy + r.uniform(-6, 6)), (1090, yy)], 1.2, sh(tc, 0.78))
        c.shape([(-10, ny - 26), (1090, ny - 26), (1090, ny + 18), (-10, ny + 18)], sh(tc, 1.12), 2.6, smooth=False)   # rounded nosing
        c.stroke([(-10, ny - 18), (1090, ny - 18)], 3, sh(tc, 1.3))
    # the middle step's nosing: a long narrow face hinged at the back of the tread
    ty, ny = rows[1]; col = mixc(DEEP, SKIN_W, 0.95)
    if lift <= 0.02:   # plant: two dark knots in the nosing, a split in the grain - looks like wood
        for s in (-1, 1): c.ell((540 + s * 150 - 22, ny - 14, 540 + s * 150 + 22, ny + 6), (60, 40, 28), 1.2)
        c.stroke([(400, ny + 10), (540, ny + 14), (680, ny + 10)], 1.6, (70, 48, 34))
    else:
        u = min(1, lift); hgt = 40 + 330 * u; ytop = ny - 20 - hgt; xw = 500
        _rect(c, 20, ny - 40, 1060, ny + 30, (4, 4, 8), 0)                  # the dark gap it lifted out of
        tilt = 30 * u
        face = [(540 - xw, ny - 10), (540 - xw - 10, ny - hgt * 0.55), (540 - xw + 40, ytop + tilt), (540 + xw - 40, ytop + tilt), (540 + xw + 10, ny - hgt * 0.55), (540 + xw, ny - 10)]
        c.shape(face, col, 3.4, smooth=True)
        c.shape([(540 - xw + 40, ytop + tilt), (540 + xw - 40, ytop + tilt), (540 + xw - 30, ytop + tilt + 30 * u + 8), (540 - xw + 30, ytop + tilt + 30 * u + 8)], sh(col, 1.45), 2.0, smooth=False)  # worn nosing brow
        for j in range(9):   # grain runs along the face
            yy = ytop + tilt + 40 + (ny - ytop - tilt - 50) * (j + 0.5) / 9
            c.stroke([(540 - xw + 10, yy), (300, yy + r.uniform(-6, 6)), (780, yy + r.uniform(-6, 6)), (540 + xw - 10, yy)], 1.4, sh(col, 0.7))
        ey = ytop + tilt + hgt * 0.36
        for s_ in (-1, 1):   # narrow knot-hole eyes slanting down toward the middle, a pale pinprick deep inside
            ex = 540 + s_ * 190; ew, eh = 90 * u + 20, 26 * u + 6
            c.shape([(ex - s_ * ew, ey - eh * 0.8), (ex, ey - eh), (ex + s_ * ew, ey + eh * 0.6), (ex, ey + eh)], (8, 4, 4), 2.4, line=(40, 24, 16))
            c.ell((ex - 8, ey - 6, ex + 8, ey + 8), (250, 240, 200), 0)
        my = ytop + tilt + hgt * 0.7; mw = xw * 0.86; op = 70 * u   # the split-grain smile: a long thin crack across the whole face
        top_ = [(540 - mw, my - 40 * u), (540 - mw * 0.5, my - 4), (540, my), (540 + mw * 0.5, my - 4), (540 + mw, my - 40 * u)]
        bot_ = [(540 + mw * 0.5, my + op * 0.8), (540, my + op), (540 - mw * 0.5, my + op * 0.8)]
        c.shape(top_ + bot_, (10, 4, 4), 2.6, smooth=False)
        for k in range(22):   # splinter teeth, uneven
            v = (k + 0.5) / 22; x = 540 - mw + 2 * mw * v; e_ = (abs(v - 0.5) * 2) ** 2
            yt = my - 40 * u * e_ - 2; L_ = (op * 0.5 + r.uniform(0, 16)) * (1 - e_ * 0.7)
            c.shape([(x - 9, yt), (x + 9, yt), (x + r.uniform(-5, 5), yt + L_)], (200, 176, 134), 1.0, smooth=False)
            if 0.15 < v < 0.85: yb_ = my + op * (1 - e_) * 0.9; c.shape([(x - 8, yb_), (x + 8, yb_), (x + r.uniform(-4, 4), yb_ - L_ * 0.7)], (180, 154, 116), 1.0, smooth=False)
    # fingers gripping the nosings around it
    nf = int(round(fingers * 14)); ty, ny = rows[1]
    xs = [110, 970, 40, 1040, 190, 890, 260, 820, 330, 750, 80, 1000, 160, 920]
    for k in range(nf):   # thin knuckled fingers reaching out of the gap, arching up, then gripping down over the nosing edge
        x0 = xs[k]; s_ = 1 if x0 < 540 else -1; h_ = 150 + (k % 3) * 40
        pts = [(x0, ny - 10), (x0 - s_ * 30, ny - h_), (x0 - s_ * 80, ny - h_ * 0.8), (x0 - s_ * 104, ny + 30), (x0 - s_ * 96, ny + 70)]
        finger_joints(c, pts, 20, (184, 156, 124))
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.18)
    yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
    pool = np.exp(-(((xx - 540) / 800) ** 2 + ((yy - 700) / 1000) ** 2))[..., None]
    out = rgb.astype(np.float32) * (0.35 + 0.75 * pool) + pool * np.array([34, 24, 0], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

# =============================================================== LIVING ROOM (cozy contrast) with the basement door on the right
@functools.lru_cache(maxsize=4)
def build_living(night=False, door_open=0.0):
    c = Canvas(SW, SH); r = np.random.default_rng(12)
    WALL = (150, 112, 82) if not night else (64, 58, 64)
    _rect(c, 0, 0, SW, 1520, WALL, 0)
    for x in range(0, SW, 70): c.d.rectangle((x * 3, 0, (x + 35) * 3, 1260 * 3), fill=sh(WALL, 0.93) + (255,))      # wallpaper stripes
    _rect(c, 0, 1260, SW, 1520, sh(WALL, 0.72), 2); _rect(c, 0, 1250, SW, 1272, sh(WALL, 0.6), 2)                 # wainscot
    for x in range(0, SW, 160): c.stroke([(x, 1280), (x, 1520)], 1.4, sh(WALL, 0.5))
    _rect(c, 0, 1520, SW, SH, (96, 66, 44) if not night else (50, 40, 36), 0)                                     # floorboards
    for y in range(1580, SH, 90): c.stroke([(0, y), (SW, y)], 1.4, (70, 48, 32))
    # rug
    c.shape([(160, 1900), (1240, 1900), (1320, 2240), (80, 2240)], (120, 56, 50) if not night else (60, 34, 36), 2.4, smooth=False)
    c.shape([(220, 1940), (1180, 1940), (1240, 2200), (150, 2200)], None, 2.0, smooth=False, line=(200, 170, 110))
    # window with curtains (left) - dusk outside or night
    _rect(c, 80, 420, 520, 1060, (90, 70, 52), 2.4); _rect(c, 108, 448, 492, 1032, (70, 84, 120) if not night else (16, 22, 40), 2)
    c.stroke([(300, 448), (300, 1032)], 8, (90, 70, 52)); c.stroke([(108, 740), (492, 740)], 8, (90, 70, 52))
    for x0 in (60, 540):
        c.shape([(x0 - 50, 380), (x0 + 50, 380), (x0 + 60, 1120), (x0 - 60, 1120)], (130, 140, 96), 2.2, smooth=False)
        for k in range(3): c.stroke([(x0 - 30 + k * 30, 390), (x0 - 36 + k * 36, 1110)], 1.2, (96, 104, 70))
    # framed photo: Dev's parents on a beach (sepia), and a shelf with books + a plant
    _rect(c, 620, 520, 860, 820, (92, 66, 44), 2.4); _rect(c, 640, 540, 840, 800, (200, 180, 140), 1.6)
    _rect(c, 640, 540, 840, 680, (214, 196, 160), 0); _rect(c, 640, 680, 840, 800, (170, 146, 108), 0)
    for (px, hc) in ((710, (40, 34, 30)), (770, (150, 146, 140))):
        c.ell((px - 16, 620, px + 16, 656), (150, 110, 80), 1.2); c.shape([(px - 26, 660), (px + 26, 660), (px + 30, 760), (px - 30, 760)], (110, 90, 120) if px == 710 else (180, 120, 60), 1.2)
        c.shape([(px - 18, 626), (px - 14, 610), (px + 14, 610), (px + 18, 626)], hc, 1.0)
    _rect(c, 600, 900, 1000, 922, (100, 72, 50), 2)
    x = 612
    for (w, h, cc) in ((28, 120, (120, 50, 44)), (24, 100, (50, 70, 100)), (34, 128, (150, 120, 60)), (26, 96, (70, 96, 70)), (30, 110, (110, 60, 90))):
        _rect(c, x, 900 - h, x + w, 900, cc, 1.6); x += w + 4
    c.shape([(880, 900), (940, 900), (930, 840), (890, 840)], (170, 90, 60), 1.6, smooth=False)
    for k in range(6): c.stroke([(910, 840), (870 + k * 16, 760 + (k % 2) * 20)], 3, (70, 120, 60))
    # the basement door (right): white panel door, brass knob; door_open shows the black gap
    _rect(c, 1010, 560, 1330, 1520, (210, 200, 180) if not night else (110, 106, 100), 3)     # frame
    if door_open > 0:
        _rect(c, 1030, 580, 1310, 1520, (6, 8, 14), 0)
        w = 280 * (1 - door_open)
        c.shape([(1310 - w, 580), (1310, 580), (1310, 1520), (1310 - w, 1520)], (196, 186, 166) if not night else (96, 92, 88), 2.4, smooth=False)
    else:
        _rect(c, 1030, 580, 1310, 1520, (196, 186, 166) if not night else (96, 92, 88), 2.4)
        for (y0, y1) in ((620, 1000), (1060, 1480)):
            for (x0, x1) in ((1060, 1160), (1180, 1280)): _rect(c, x0, y0, x1, y1, None, 1.6)
        c.ell((1060, 1020, 1090, 1050), (200, 160, 70), 1.4)
    # couch (center-left) + side table with lamp + laptop on the coffee table
    c.shape([(80, 1500), (900, 1500), (930, 1580), (930, 1820), (60, 1820), (50, 1580)], (70, 96, 104) if not night else (40, 50, 56), 2.6)
    c.shape([(110, 1380), (870, 1380), (900, 1520), (90, 1520)], (80, 108, 116) if not night else (46, 58, 64), 2.4)
    for x0 in (110, 500): c.shape([(x0, 1520), (x0 + 380, 1520), (x0 + 380, 1600), (x0, 1600)], (90, 118, 126) if not night else (52, 64, 70), 2.0)
    c.shape([(560, 1420), (700, 1400), (720, 1500), (580, 1510)], (196, 150, 70), 1.8)    # mustard throw pillow
    _rect(c, 940, 1500, 1060, 1820, (100, 72, 50), 2.2)
    c.stroke([(1000, 1500), (1000, 1260)], 6, (60, 48, 40))
    c.shape([(930, 1270), (1070, 1270), (1040, 1140), (960, 1140)], (236, 210, 150) if not night else (90, 84, 70), 2.2, smooth=False)
    for k in range(6): c.stroke([(944 + k * 24, 1270), (966 + k * 14, 1140)], 1.0, (200, 170, 110) if not night else (70, 64, 54))
    c.shape([(300, 1880), (1000, 1880), (1060, 1960), (240, 1960)], (110, 78, 54), 2.4, smooth=False)                 # coffee table
    for x0 in (280, 1010): _rect(c, x0, 1960, x0 + 24, 2120, (90, 62, 44), 2)
    c.shape([(520, 1880), (760, 1880), (740, 1862), (540, 1862)], (60, 62, 68), 1.6, smooth=False)                    # laptop base
    c.shape([(540, 1862), (740, 1862), (750, 1700), (530, 1700)], (50, 52, 58), 2.0, smooth=False)
    c.shape([(550, 1852), (730, 1852), (738, 1714), (542, 1714)], (200, 210, 222) if not night else (130, 160, 200), 0, smooth=False)
    c.shape([(380, 1880), (440, 1880), (436, 1830), (384, 1830)], (230, 226, 216), 1.6, smooth=False)                 # mug
    rgb, _ = c.done(); rgb = X.enrich_set(rgb)
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    if not night:
        glow = np.exp(-(((xx - 1000) / 700) ** 2 + ((yy - 1240) / 700) ** 2))[..., None] * np.array([70, 46, 10], np.float32)
        out = rgb.astype(np.float32) * 0.9 + glow
    else:   # lamp off: only the laptop glow and blue window light
        glow = np.exp(-(((xx - 640) / 420) ** 2 + ((yy - 1780) / 380) ** 2))[..., None] * np.array([20, 34, 60], np.float32)
        win = np.exp(-(((xx - 300) / 500) ** 2 + ((yy - 900) / 700) ** 2))[..., None] * np.array([8, 14, 30], np.float32)
        out = rgb.astype(np.float32) * 1.0 + glow + win
    return np.clip(out, 0, 255).astype(np.uint8)

# =============================================================== the invented forum UI ("HOLLOWBOARD", /confessions)
FU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; FUB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
UI_BG, UI_CARD, UI_TXT, UI_DIM, UI_ACC = (18, 18, 22), (236, 232, 222), (30, 28, 30), (120, 116, 110), (176, 40, 36)
def _wrap(d, txt, font, w):
    out, cur = [], ""
    for word in txt.split():
        if d.textlength((cur + " " + word).strip(), font=font) > w and cur: out.append(cur); cur = word
        else: cur = (cur + " " + word).strip()
    if cur: out.append(cur)
    return out

def logo(d, x, y, s=1.0):
    """invented logo: a keyhole inside a ring"""
    d.ellipse((x, y, x + 70 * s, y + 70 * s), outline=UI_ACC, width=int(7 * s))
    d.ellipse((x + 25 * s, y + 16 * s, x + 45 * s, y + 36 * s), fill=UI_ACC); d.polygon([(x + 29 * s, y + 30 * s), (x + 41 * s, y + 30 * s), (x + 45 * s, y + 54 * s), (x + 25 * s, y + 54 * s)], fill=UI_ACC)

POSTS = {
    "op": ("stepcount_throwaway", "posted 9 days ago", "There were 13 steps down to my basement. Tonight there are 14.",
           "Throwaway account. I've never told anyone this. I bought my first house in March..."),
    "u1": ("stepcount_throwaway", "UPDATE 1  ·  5 days ago", "UPDATE 1: seventeen",
           "Seventeen steps tonight. And the bottom is lower than the house goes."),
    "u2": ("stepcount_throwaway", "UPDATE 2  ·  2 days ago", "UPDATE 2: I went down to count them",
           "Twenty. Twenty-one. Twenty-two..."),
    "u3": ("stepcount_throwaway", "UPDATE 3  ·  posted 3:14 AM", "UPDATE 3",
           "there are enough steps now. come count them."),
}
REPLIES = [("nightjar_77", "dev your car is still in the driveway"), ("lowtide_lou", "why are there 40 steps in the photo"), ("m_okoro", "don't go down there. please")]

@functools.lru_cache(maxsize=64)
def forum(key, chars=999, replies=0, photo=False, glow=0.0):
    """full-frame forum screen (1080 x 1920). chars = how much of the body has been typed; replies = reader replies shown"""
    im = Image.new("RGB", (1080, 1920), UI_BG); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1080, 170), fill=(28, 26, 30)); logo(d, 50, 50)
    d.text((140, 62), "HOLLOWBOARD", font=ImageFont.truetype(FUB, 46), fill=(236, 232, 222))
    d.text((140, 116), "/confessions  ·  true or not, nobody asks", font=ImageFont.truetype(FU, 26), fill=UI_DIM)
    user, when, title, body = POSTS[key]
    y = 230; d.rounded_rectangle((36, y, 1044, 1240 if not photo else 1500), 26, fill=UI_CARD)
    d.ellipse((76, y + 40, 146, y + 110), fill=(70, 70, 76)); d.ellipse((98, y + 54, 124, y + 80), fill=(150, 150, 156)); d.chord((86, y + 78, 136, y + 128), 180, 360, fill=(150, 150, 156))
    d.text((170, y + 44), user, font=ImageFont.truetype(FUB, 34), fill=UI_TXT)
    d.text((170, y + 88), when, font=ImageFont.truetype(FU, 26), fill=UI_ACC if key == "u3" else UI_DIM)
    ft = ImageFont.truetype(FUB, 54 if key != "u3" else 64); yy = y + 170
    for ln in _wrap(d, title, ft, 900): d.text((76, yy), ln, font=ft, fill=UI_TXT); yy += 70
    yy += 26; fb = ImageFont.truetype(FU, 40) if key != "u3" else ImageFont.truetype(FU, 46)
    shown = body[:chars]
    for ln in _wrap(d, shown, fb, 900): d.text((76, yy), ln, font=fb, fill=(50, 46, 48) if key != "u3" else (120, 20, 20)); yy += 56
    if chars < len(body): d.rectangle((80 + d.textlength(_wrap(d, shown, fb, 900)[-1] if shown else "", font=fb) if shown else 76, yy - 52, 92 + (d.textlength(_wrap(d, shown, fb, 900)[-1], font=fb) if shown else 0), yy - 8), fill=UI_TXT)
    by = (1240 if not photo else 1500) - 80
    d.text((76, by), "◆ 4.8k     ✉ 1,203 replies     ⚑ save", font=ImageFont.truetype(FUB, 30), fill=UI_DIM)
    ry = (1290 if not photo else 1550)
    for k in range(replies):
        u_, t_ = REPLIES[k]
        d.rounded_rectangle((60, ry, 1020, ry + 110), 18, fill=(40, 38, 44))
        d.text((90, ry + 14), u_, font=ImageFont.truetype(FUB, 28), fill=(200, 196, 188)); d.text((90, ry + 54), t_, font=ImageFont.truetype(FU, 32), fill=(236, 232, 222)); ry += 130
    out = np.array(im)
    if photo:   # the attached photo: the stairs, many steps, the long flat thing on them, glasses on the top step
        st = build_stairs_top(40, True); st = comp(st.copy(), stairwright_top(40, 3, 39, 0.0, 2))
        ph = cv2.resize(st[300:2400, 100:1300], (500, 875 * 500 // 1000))
        ph = cv2.resize(ph, (430, 650)); out[y + 380 + 120: y + 380 + 120 + 650, 76:76 + 430] = ph
        cv2.rectangle(out, (76, y + 500), (506, y + 1150), (30, 28, 30), 4)
        cv2.putText(out, "IMG_3314.jpg", (530, y + 540), cv2.FONT_HERSHEY_SIMPLEX, 1.0, UI_DIM, 2, cv2.LINE_AA)
    return out

def phone_ui(fr, t, stamp="03:12:07", rec=True):
    """night phone-camera footage look: cool desaturated + noise + REC + timestamp"""
    g = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY)[..., None].astype(np.float32)
    out = fr.astype(np.float32) * 0.55 + g * 0.45; out = out * np.array([0.92, 1.0, 1.08], np.float32) * 1.15
    out += np.random.default_rng(int(t * 30)).normal(0, 9, out.shape[:2])[..., None]
    out = np.clip(out, 0, 255).astype(np.uint8)
    im = Image.fromarray(out); d = ImageDraw.Draw(im); f = ImageFont.truetype(FUB, 46)
    if rec and int(t * 2) % 2 == 0: d.ellipse((70, 140, 110, 180), fill=(230, 40, 40))
    d.text((126, 134), "REC", font=f, fill=(240, 240, 240)); d.text((700, 134), stamp, font=f, fill=(240, 240, 240))
    for (x, y, dx, dy) in ((50, 110, 1, 1), (1030, 110, -1, 1), (50, 1640, 1, -1), (1030, 1640, -1, -1)):
        d.line((x, y, x + dx * 70, y), fill=(240, 240, 240), width=5); d.line((x, y, x, y + dy * 70), fill=(240, 240, 240), width=5)
    return np.array(im)
