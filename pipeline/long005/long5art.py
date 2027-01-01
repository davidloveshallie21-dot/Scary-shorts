"""Long #5 art: STAY OUT OF THE LIGHT. Sets 2400x1350, the cast (realtoon), the Bright Man (new creature: a tall figure built of
lighthouse-lens glass rings and brass, a lens for a face with one white burning point, prism-splinter fingers, rags of an old
yellow oilskin), the lighthouse, the watch-room wall of shadows, the lantern room + lens curtains, inserts (photo, tapes, phones).
Reuses drawing helpers from long4art (copied here)."""
import functools, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
import realtoon as R
import toonfx as X
from rt2 import Canvas, spline, sh, SS, INK
import long4art as A4
from long4art import rect, _txt, glow, wallpaper, planks, frame_pic, chair, lamp, clock, box, phone_screen, paste_sprite, grim_sprite, ANTON, OLDHAND, HAND

SW, SH = 2400, 1350
ST = R.SKIN_TONES
FB = K.FONT_SB

# ---------------------------------------------------------------- cast (inclusive: skin tones, builds, ages)
MUSTARD = (206, 160, 48)
DELLA = R.Look(female=True, skin=ST["deep_brown"], hair=(118, 114, 110), hair_style="short", temples=(196, 194, 190), top=MUSTARD, top_style="coat",
               top2=(46, 84, 60), build="athletic", age=44, lips=(132, 72, 66), iris=(60, 40, 30))
MILES = R.Look(female=False, skin=ST["brown"], hair=(34, 26, 24), hair_style="messy", top=(118, 120, 126), top_style="hoodie", top2=(170, 40, 40),
               build="slim", age=17, iris=(60, 40, 30))
VITA = R.Look(female=True, skin=ST["tan"], hair=(28, 24, 26), hair_style="bun", top=(222, 98, 36), top_style="jacket", top2=(40, 50, 70), build="buff",
              age=18, lips=(150, 84, 76), iris=(50, 36, 28))
VANE = R.Look(female=False, skin=ST["porcelain"], hair=(206, 206, 210), hair_style="short", top=(178, 140, 96), top_style="coat", top2=(232, 230, 224),
              build="slim", age=56, glasses=True, iris=(90, 110, 130))
# the Crane family, 1986 (photo + shadows only)
EZRA = R.Look(female=False, skin=ST["dark"], hair=(30, 26, 26), hair_style="short", beard=(40, 36, 34), cap=(40, 50, 76), top=(40, 50, 76), top_style="jacket",
              top2=(220, 216, 206), build="buff", age=46)
LORNA = R.Look(female=True, skin=ST["brown"], hair=(36, 28, 26), hair_style="bun", top=(150, 70, 60), top_style="sweater", build="curvy", age=40, lips=(140, 70, 66))
CALVIN = R.Look(female=False, skin=ST["deep_brown"], hair=(30, 24, 24), hair_style="short", top=(60, 110, 150), top_style="sweater", build="slim", age=10)
DELLA4 = R.Look(female=True, skin=ST["deep_brown"], hair=(30, 24, 24), hair_style="bob", top=(230, 190, 50), top_style="coat", top2=(230, 190, 50), build="slim", age=5)

# ================================================================ THE BRIGHT MAN (new creature)
GLASS, GLASS_D, GLASS_L = (170, 214, 204), (112, 156, 150), (226, 246, 240)
BRASS, BRASS_D = (184, 146, 70), (120, 90, 40)
OILSKIN, OILSKIN_D = (196, 166, 64), (134, 110, 40)
LIGHT = (255, 248, 214)
BW, BFLOOR, BHEAD = 1000, 2160, (500, 320)

def glow_at(rgb, pts, rad, col=LIGHT, k=1.0):
    """additive soft glow at points (works on any rgb image)"""
    h, w = rgb.shape[:2]; g = np.zeros((h // 4 + 1, w // 4 + 1), np.float32)
    for (x, y) in pts:
        if -rad * 3 < x < w + rad * 3 and -rad * 3 < y < h + rad * 3: cv2.circle(g, (int(x / 4), int(y / 4)), max(1, int(rad / 4)), 1.0, -1)
    g = cv2.GaussianBlur(g, (0, 0), max(1.0, rad / 6)); g = cv2.resize(g, (w, h))
    return np.clip(rgb.astype(np.float32) + g[..., None] * np.array(col, np.float32) * k, 0, 255).astype(np.uint8)

def _ring(c, cx, cy, rx, ry, fill=GLASS, lw=2.2):
    c.ell((cx - rx, cy - ry, cx + rx, cy + ry), fill, lw)
    c.ell((cx - rx * 0.78, cy - ry * 0.55, cx + rx * 0.78, cy + ry * 0.55), sh(fill, 0.86), 1.2)
    c.stroke([(cx - rx * 0.6, cy - ry * 0.35), (cx, cy - ry * 0.62), (cx + rx * 0.5, cy - ry * 0.4)], 2.2, GLASS_L)

def lens_face(c, cx, cy, s=1.0, face=0.0):
    """round faceted lens head: concentric glass ridges in a brass rim, one white burning point; face>0 cracks it into a radial smile"""
    R0 = 150 * s
    c.ell((cx - R0 - 14 * s, cy - R0 - 14 * s, cx + R0 + 14 * s, cy + R0 + 14 * s), BRASS, 2.6)
    for k in range(6):
        r = R0 * (1 - k * 0.15); col = [GLASS, GLASS_D, GLASS, GLASS_L, GLASS, GLASS_D][k]
        c.ell((cx - r, cy - r * 1.02, cx + r, cy + r * 1.02), col, 1.6)
        c.stroke([(cx - r * 0.7, cy - r * 0.62), (cx - r * 0.1, cy - r * 0.92)], 2.0 * s, GLASS_L)
    for a in range(0, 360, 45):   # rim bolts
        x = cx + math.cos(math.radians(a)) * (R0 + 7 * s); y = cy + math.sin(math.radians(a)) * (R0 + 7 * s); c.ell((x - 5 * s, y - 5 * s, x + 5 * s, y + 5 * s), BRASS_D, 0)
    if face > 0.02:   # jagged radial crack opening like a grin below the point
        pts = []
        for j, a in enumerate(np.linspace(math.radians(15), math.radians(165), 11)):
            rr = R0 * (0.82 if j % 2 == 0 else 0.5 + 0.1 * face)
            pts.append((cx + math.cos(a) * rr * (0.5 + 0.5 * face), cy + 20 * s + math.sin(a) * rr * (0.35 + 0.55 * face)))
        c.shape([(cx - R0 * 0.42 * (0.5 + 0.5 * face), cy + 30 * s)] + pts + [(cx + R0 * 0.42 * (0.5 + 0.5 * face), cy + 30 * s)], (255, 252, 236), 2.0, smooth=False)
        for a in np.linspace(0, 2 * math.pi, 9, endpoint=False):
            c.stroke([(cx + math.cos(a) * 20 * s, cy + math.sin(a) * 20 * s), (cx + math.cos(a + 0.2) * R0 * 0.95, cy + math.sin(a + 0.2) * R0 * 0.95)], 1.6, (40, 46, 44))
    c.ell((cx - 26 * s, cy - 26 * s, cx + 26 * s, cy + 26 * s), (255, 255, 250), 0)

def _rod(c, a, b, w):
    dx, dy = b[0] - a[0], b[1] - a[1]; L_ = math.hypot(dx, dy) + 1e-6; nx, ny = -dy / L_ * w, dx / L_ * w
    c.shape([(a[0] + nx, a[1] + ny), (b[0] + nx * 0.8, b[1] + ny * 0.8), (b[0] - nx * 0.8, b[1] - ny * 0.8), (a[0] - nx, a[1] - ny)], BRASS, 2.0, smooth=False)
    c.stroke([(a[0] + nx * 0.5, a[1] + ny * 0.5), (b[0] + nx * 0.4, b[1] + ny * 0.4)], 2.4, (230, 200, 130), smooth=False)

def prism_hand(c, wr, ang, L=1.0, spread=1.0, n=4):
    """splinter-of-prism fingers: long thin glass shards fanning from a brass cuff"""
    c.ell((wr[0] - 22, wr[1] - 22, wr[0] + 22, wr[1] + 22), BRASS_D, 2.0)
    tips = []
    for j in range(n):
        a = math.radians(ang + (j - (n - 1) / 2) * 16 * spread); Lj = (230 + 50 * (1 - abs(j - (n - 1) / 2) / 2)) * L
        tip = (wr[0] + math.cos(a) * Lj, wr[1] + math.sin(a) * Lj); p = (-math.sin(a) * 11, math.cos(a) * 11)
        mid = (wr[0] + math.cos(a) * Lj * 0.45, wr[1] + math.sin(a) * Lj * 0.45)
        c.shape([(wr[0] + p[0], wr[1] + p[1]), (mid[0] + p[0] * 1.3, mid[1] + p[1] * 1.3), tip, (mid[0] - p[0] * 1.1, mid[1] - p[1] * 1.1), (wr[0] - p[0], wr[1] - p[1])], GLASS_L, 1.6, smooth=False)
        c.stroke([mid, tip], 1.4, (255, 190, 200)); c.stroke([(mid[0] + p[0] * 0.6, mid[1] + p[1] * 0.6), tip], 1.2, (170, 200, 255))   # rainbow edge
        tips.append(tip)
    return tips

@functools.lru_cache(maxsize=48)
def bright_man(face=0.0, reach=0.0, glow_k=1.0, rags=True, lean=0.0, seed=1):
    """sprite BW x 2300 (RGBA): feet floor at y BFLOOR, head centre BHEAD. face 0 = a single burning point, 1 = cracked radial grin.
    reach 0 = arms hanging, 1 = both arms forward/up, fingers spread toward camera."""
    r = np.random.default_rng(seed); c = Canvas(BW, 2300); cx = 500
    hot = []
    # legs: two tall columns of stacked glass rings, brass-banded, ending in points (it never quite stands on the floor)
    for s_ in (-1, 1):
        x0 = cx + s_ * 80
        for k in range(14):
            y = 1300 + k * 60; rx = 46 - k * 1.2
            _ring(c, x0 + s_ * k * 3, y, rx, 24, GLASS if k % 3 else GLASS_D, 1.8)
            if k % 4 == 3: rect(c, x0 + s_ * k * 3 - rx - 4, y - 6, x0 + s_ * k * 3 + rx + 4, y + 6, BRASS, 1.4)
        c.shape([(x0 + s_ * 42 - 34, 2130), (x0 + s_ * 42 + 34, 2130), (x0 + s_ * 42, 2175)], BRASS, 1.8, smooth=False)
        hot += [(x0 + s_ * 20, 1500), (x0 + s_ * 30, 1800)]
    # torso: a lens-like ribcage of wide glass rings stacked, narrowing to a waist, brass bands; light burning between the ribs
    for k in range(13):
        y = 560 + k * 60; rx = 230 - abs(k - 3.5) * 14 - max(0, k - 7) * 10
        _ring(c, cx + lean * k * 4, y, rx, 40, [GLASS, GLASS_D, GLASS_L][k % 3], 2.2)
        if k % 3 == 2: rect(c, cx + lean * k * 4 - rx - 6, y - 8, cx + lean * k * 4 + rx + 6, y + 8, BRASS, 1.6)
        hot.append((cx + lean * k * 4, y))
    c.stroke([(cx, 540), (cx + lean * 50, 1320)], 6, (255, 250, 230))          # the bright core
    # oilskin rags over the shoulders (the keeper's coat it took)
    if rags:   # narrow, filthy, shredded: hangs from the shoulders in long uneven strips, open down the front so the glass ribs show
        OS, OSD = (150, 128, 56), (96, 80, 34)
        for s_ in (-1, 1):
            strips = []
            for j in range(5):
                x0 = cx + s_ * (70 + j * 46); L_ = 380 + r.uniform(0, 520) * (1 if j % 2 else 0.6)
                c.shape([(x0 - 22, 470 + j * 12), (x0 + 24, 470 + j * 12), (x0 + s_ * 14 + 18, 470 + L_), (x0 + s_ * 10, 470 + L_ + 40), (x0 + s_ * 8 - 20, 470 + L_)], OS if j % 2 else OSD, 1.8, smooth=False)
                c.stroke([(x0, 500 + j * 12), (x0 + s_ * 10, 440 + L_)], 1.2, (70, 60, 28))
            c.shape([(cx + s_ * 60, 455), (cx + s_ * 250, 500), (cx + s_ * 280, 620), (cx + s_ * 150, 600), (cx + s_ * 80, 540)], OS, 2.0, smooth=False)   # shoulder yoke
            for k in range(3): c.ell((cx + s_ * (140 + k * 40) - 9, 560 + k * 30 - 9, cx + s_ * (140 + k * 40) + 9, 560 + k * 30 + 9), (16, 16, 18), 0)   # holes
    # arms: long brass rods with glass-ring joints, prism fingers
    for s_ in (-1, 1):
        sho = (cx + s_ * 250, 540)
        k = reach
        el = (cx + s_ * (320 + 60 * k), 940 - 320 * k); wr = (cx + s_ * (330 + 40 * k), 1340 - 700 * k)
        a_dn, a_up = 90 - s_ * 8, (-60 if s_ > 0 else 240)
        ang = a_dn + (a_up - a_dn) * k
        _rod(c, sho, el, 18); _ring(c, el[0], el[1], 30, 22, GLASS, 1.8); _rod(c, el, wr, 15)
        hot += prism_hand(c, wr, ang, 1.0 + 0.2 * reach, 1.0 + 0.6 * reach)
    # neck + head
    for k in range(3): _ring(c, cx, 470 - k * 30, 50 - k * 6, 16, GLASS_D, 1.6)
    lens_face(c, BHEAD[0], BHEAD[1], 1.0, face)
    rgb, m = c.done()
    # glow: light burning inside + a halo around the whole figure (it is made of light)
    rgb = glow_at(rgb, hot, 40, LIGHT, 0.4 * glow_k)
    rgb = glow_at(rgb, [BHEAD], 90, LIGHT, 1.2 * glow_k)
    halo = cv2.GaussianBlur(m, (0, 0), 26) * 0.55 * glow_k
    m2 = np.maximum(m, halo)
    add = np.clip(halo - m, 0, 1)[..., None]
    rgb = np.clip(rgb.astype(np.float32) * (1 - add) + add * np.array(LIGHT, np.float32), 0, 255).astype(np.uint8)
    return rgb, m2

def bright_face_close(face=0.0, glow_k=1.0, bg=(12, 14, 16), fingers=0.0):
    """full-frame close-up of the lens head (scare shots)"""
    c = Canvas(SW, SH); rect(c, 0, 0, SW, SH, bg, 0)
    for k in range(5): _ring(c, 1200, 1250 + k * 90, 520 - k * 30, 70, GLASS if k % 2 else GLASS_D, 3.0)
    c.shape([(560, 1100), (900, 1000), (1500, 1000), (1840, 1100), (1900, SH), (500, SH)], OILSKIN, 3.0, smooth=False)
    lens_face(c, 1200, 600, 2.9, face)
    tips = []
    if fingers > 0:
        for s_ in (-1, 1): tips += prism_hand(c, (1200 + s_ * 700, 1200 - 300 * fingers), -90 + s_ * (20 - 60 * fingers), 1.6 + fingers, 1.4)
    rgb, _ = c.done()
    rgb = glow_at(rgb, [(1200, 600)], 120, LIGHT, 0.7 * glow_k)
    if tips: rgb = glow_at(rgb, tips, 40, LIGHT, 0.6)
    return rgb

def glass_finger(c, base, h, lean=0.0):
    """a single long glass finger rising out of a circle of light"""
    pts = [(base[0] - 16, base[1]), (base[0] - 12 + lean * h * 0.3, base[1] - h * 0.5), (base[0] + lean * h * 0.6, base[1] - h), (base[0] + 12 + lean * h * 0.3, base[1] - h * 0.5), (base[0] + 16, base[1])]
    c.shape(pts, GLASS_L, 1.8, smooth=False)
    for k in range(1, 4): y = base[1] - h * k / 4; c.stroke([(base[0] - 14 + lean * (base[1] - y) * 0.6, y), (base[0] + 14 + lean * (base[1] - y) * 0.6, y)], 2.0, BRASS)

# ================================================================ SETS
def _sky(c, top, bot, y1=SH):
    n = 24
    for k in range(n):
        col = tuple(int(top[i] + (bot[i] - top[i]) * k / (n - 1)) for i in range(3))
        rect(c, 0, y1 * k / n, SW, y1 * (k + 1) / n + 2, col, 0)

def _sea(c, y0, col, y1=SH, seed=1):
    rect(c, 0, y0, SW, y1, col, 0); r = np.random.default_rng(seed)
    for k in range(70):
        y = y0 + (y1 - y0) * (k / 70) ** 1.6; x = r.uniform(-100, SW); w = 40 + 160 * (y - y0) / max(1, y1 - y0)
        c.stroke([(x, y), (x + w, y + 2)], 1.2 + 2 * (y - y0) / max(1, y1 - y0), sh(col, 1.25), False)

def lighthouse(c, x, ground, h, lit=False, scale=1.0, bricked=False):
    """white tapering tower with a black lantern gallery; x = center, ground = base y"""
    w0, w1 = 130 * scale, 90 * scale; top = ground - h
    c.shape([(x - w0, ground), (x - w1, top), (x + w1, top), (x + w0, ground)], (226, 226, 220), 2.4, smooth=False)
    for k in range(1, 4): y = ground - h * k / 4; c.stroke([(x - w0 + (w0 - w1) * k / 4 + 6, y), (x + w0 - (w0 - w1) * k / 4 - 6, y)], 1.4, (190, 190, 186), False)
    rect(c, x - 14 * scale, ground - h * 0.55, x + 14 * scale, ground - h * 0.5, (40, 44, 56), 1.2)
    rect(c, x - 20 * scale, ground - 70 * scale, x + 20 * scale, ground, (70, 44, 34), 1.4)
    rect(c, x - w1 - 20 * scale, top - 12 * scale, x + w1 + 20 * scale, top + 6 * scale, (30, 30, 34), 1.6)        # gallery
    for k in range(7): c.stroke([(x - w1 - 14 * scale + k * (w1 + 14 * scale) * 2 / 6, top - 12 * scale), (x - w1 - 14 * scale + k * (w1 + 14 * scale) * 2 / 6, top - 40 * scale)], 1.4, (30, 30, 34), False)
    lx0, lx1, ly0, ly1 = x - w1 * 0.7, x + w1 * 0.7, top - 110 * scale, top - 12 * scale
    rect(c, lx0, ly0, lx1, ly1, (255, 246, 200) if lit else ((60, 60, 64) if bricked else (50, 62, 74)), 1.8)
    if bricked:
        for yy in range(int(ly0), int(ly1), max(3, int(10 * scale))): c.stroke([(lx0, yy), (lx1, yy)], 0.8, (90, 80, 76), False)
    for k in range(1, 3): c.stroke([(lx0 + (lx1 - lx0) * k / 3, ly0), (lx0 + (lx1 - lx0) * k / 3, ly1)], 1.6, (30, 30, 34), False)
    c.shape([(lx0 - 10 * scale, ly0), (x, ly0 - 60 * scale), (lx1 + 10 * scale, ly0)], (30, 30, 34), 1.8, smooth=False)
    return (x, (ly0 + ly1) / 2)

def cottage_ext(c, x, ground, s=1.0, lit=False):
    """the keeper's cottage: white clapboard, red roof, two windows, a door"""
    w, h = 520 * s, 300 * s
    rect(c, x, ground - h, x + w, ground, (214, 212, 204), 2.2)
    for k in range(1, 9): c.stroke([(x + 2, ground - h + k * h / 9), (x + w - 2, ground - h + k * h / 9)], 1.0, (186, 184, 178), False)
    c.shape([(x - 30 * s, ground - h), (x + w / 2, ground - h - 170 * s), (x + w + 30 * s, ground - h)], (140, 50, 44), 2.2, smooth=False)
    rect(c, x + w * 0.42, ground - 190 * s, x + w * 0.58, ground, (70, 50, 40), 1.6)
    for xx in (x + 50 * s, x + w - 150 * s):
        rect(c, xx, ground - 230 * s, xx + 100 * s, ground - 120 * s, (240, 210, 140) if lit else (40, 48, 60), 1.6)
        c.stroke([(xx + 50 * s, ground - 230 * s), (xx + 50 * s, ground - 120 * s)], 1.6, (214, 212, 204), False)
    rect(c, x + w - 120 * s, ground - h - 150 * s, x + w - 80 * s, ground - h - 60 * s, (120, 80, 70), 1.4)        # chimney

def house(c, x, ground, w, h, col, bricked=False, lit=False, seed=0):
    r = np.random.default_rng(seed)
    rect(c, x, ground - h, x + w, ground, col, 2.0)
    for k in range(1, 7): c.stroke([(x + 2, ground - h + k * h / 7), (x + w - 2, ground - h + k * h / 7)], 0.8, sh(col, 0.86), False)
    c.shape([(x - 14, ground - h), (x + w / 2, ground - h - w * 0.42), (x + w + 14, ground - h)], (56, 52, 56), 2.0, smooth=False)
    for j in range(2):
        for i in range(2):
            wx = x + w * (0.18 + 0.44 * i); wy = ground - h * (0.78 - 0.42 * j)
            if bricked:
                rect(c, wx, wy, wx + w * 0.22, wy + h * 0.24, (128, 84, 70), 1.4)
                for yy in range(int(wy) + 8, int(wy + h * 0.24), 10): c.stroke([(wx, yy), (wx + w * 0.22, yy)], 0.8, (90, 60, 50), False)
            else:
                rect(c, wx, wy, wx + w * 0.22, wy + h * 0.24, (246, 214, 140) if (lit and r.random() < 0.8) else (36, 44, 58), 1.4)
    rect(c, x + w * 0.44, ground - h * 0.34, x + w * 0.56, ground, (60, 44, 40), 1.2)

VILLAGE_COLS = [(160, 60, 52), (60, 90, 140), (200, 170, 70), (70, 120, 96), (170, 100, 60), (110, 70, 110), (60, 110, 130), (190, 190, 180)]
LH_VILLAGE = (2080, 330)     # lighthouse lantern position in the village set (beam apex)
def build_village(kind="dark"):
    """the harbor village at night from the pier: colored houses around the harbor, the point + lighthouse far right.
    kind: dark | lit (every window + streetlight on) | dawn | day"""
    c = Canvas(SW, SH)
    sky = {"dark": ((14, 18, 30), (40, 48, 66)), "lit": ((14, 18, 30), (40, 48, 66)), "dawn": ((120, 110, 130), (230, 180, 150)), "day": ((140, 150, 160), (196, 200, 204))}[kind]
    _sky(c, *sky, 700)
    c.shape([(1700, 700), (1900, 520), (2200, 470), (SW, 480), (SW, 720)], (40, 44, 46) if kind in ("dark", "lit") else (96, 96, 90), 2.0)   # the point
    lighthouse(c, LH_VILLAGE[0], 520, 250, lit=False, scale=0.55)
    _sea(c, 700, (24, 34, 48) if kind in ("dark", "lit") else (90, 110, 126), SH, 3)
    # houses around the harbor (left two thirds), the ones facing the point have bricked windows
    x = 60
    for k in range(9):
        w = 170 + (k * 37) % 60; h = 190 + (k * 53) % 80
        house(c, x, 700, w, h, VILLAGE_COLS[k % len(VILLAGE_COLS)], bricked=(k >= 5), lit=(kind == "lit" and k < 5), seed=k)
        x += w + 22
    # streetlights along the harbor road
    for k in range(6):
        sx = 180 + k * 300; c.stroke([(sx, 700), (sx, 590)], 3, (40, 40, 44), False); c.ell((sx - 12, 580, sx + 12, 600), (255, 230, 160) if kind == "lit" else (60, 60, 64), 1.2)
    # the pier (foreground): planks running out, posts, a bollard, the harbor bell on a post
    c.shape([(700, SH), (1300, 880), (1500, 880), (1500, SH)], (96, 78, 60), 2.2, smooth=False)
    for k in range(12): y = 880 + (SH - 880) * (k / 12) ** 1.3; c.stroke([(1300 - (1300 - 700) * (y - 880) / (SH - 880), y), (1500, y)], 1.4, (70, 56, 44), False)
    for k in range(5): y = 880 + (SH - 880) * (k / 5) ** 1.3; px = 1300 - (1300 - 700) * (y - 880) / (SH - 880); rect(c, px - 14, y - 60, px + 6, y + 40, (70, 54, 40), 1.6)
    rect(c, 1440, 700, 1456, 900, (60, 48, 40), 1.4); c.shape([(1420, 700), (1476, 700), (1488, 760), (1408, 760)], (150, 120, 60), 1.8, smooth=False)   # harbor bell
    c.stroke([(1448, 760), (1448, 860)], 1.4, (200, 190, 170), False)
    rgb, _ = c.done()
    if kind == "lit": rgb = glow(rgb, [(180 + k * 300, 590) for k in range(6)], (90, 70, 30), (160, 140))
    return rgb

LH_POINT = (1700, 250)       # lantern in the point set
def build_point(kind="dusk", bricked=False):
    """the lighthouse and the keeper's cottage at the end of the point, the gravel path in front. kind: dusk | night | dawn | day"""
    c = Canvas(SW, SH)
    sky = {"dusk": ((60, 60, 96), (230, 140, 100)), "night": ((10, 14, 26), (34, 42, 60)), "dawn": ((110, 110, 140), (240, 190, 150)), "day": ((140, 150, 164), (200, 204, 206))}[kind]
    _sky(c, *sky, 900)
    _sea(c, 760, {"dusk": (70, 70, 96), "night": (20, 28, 40), "dawn": (110, 120, 140), "day": (90, 110, 124)}[kind], 900, 5)
    c.shape([(0, 900), (300, 820), (900, 790), (1500, 800), (2100, 780), (SW, 820), (SW, SH), (0, SH)], (70, 80, 60) if kind != "night" else (30, 36, 30), 2.0)
    lighthouse(c, LH_POINT[0], 900, 650, scale=1.0, bricked=bricked)
    cottage_ext(c, 900, 900, 1.15, lit=(kind == "dusk"))
    # gravel path winding toward the camera
    c.shape([(1130, 900), (1250, 900), (1500, 1100), (1700, SH), (1050, SH), (1060, 1100)], (150, 140, 122) if kind != "night" else (84, 80, 74), 1.6)
    r = np.random.default_rng(2)
    for _ in range(160): x = r.uniform(1080, 1650); y = r.uniform(920, SH); c.ell((x - 3, y - 2, x + 3, y + 2), (120, 112, 98) if kind != "night" else (70, 66, 62), 0)
    for k in range(10): c.stroke([(80 + k * 90, 900), (70 + k * 90 + 14, 860)], 2.0, (90, 100, 70) if kind != "night" else (40, 46, 40), False)   # dune grass
    for k in range(8): c.stroke([(1900 + k * 60, 880), (1890 + k * 60 + 12, 840)], 2.0, (90, 100, 70) if kind != "night" else (40, 46, 40), False)
    rgb, _ = c.done()
    if kind == "night": rgb = glow(rgb, [(1200, 700)], (20, 24, 40), (900, 500))     # moonlight fill
    return rgb

def build_ferry(kind="fog"):
    """the deck of the Margaret Ann: rail, life ring, rope coil, the wheelhouse (right, with a door frame), gray sea + fog.
    kind: fog | island (Skerrow visible: village + the bricked side + the lighthouse)"""
    c = Canvas(SW, SH)
    _sky(c, (150, 156, 164), (196, 198, 200), 700)
    _sea(c, 640, (96, 112, 122), 1000, 7)
    if kind == "island":
        c.shape([(300, 650), (600, 600), (1200, 590), (1500, 610), (1700, 650)], (90, 96, 92), 1.8)
        x = 560
        for k in range(8):
            house(c, x, 640, 60, 50, VILLAGE_COLS[k % len(VILLAGE_COLS)], bricked=(k >= 5), seed=k); x += 78
        lighthouse(c, 1550, 630, 150, scale=0.3)
    # deck
    c.shape([(0, 980), (SW, 940), (SW, SH), (0, SH)], (120, 116, 108), 2.2, smooth=False)
    for k in range(9): c.stroke([(0, 1000 + k * 40), (SW, 960 + k * 44)], 1.2, (100, 96, 90), False)
    c.stroke([(0, 760), (1700, 740)], 8, (210, 80, 50), False); c.stroke([(0, 860), (1700, 845)], 5, (210, 80, 50), False)   # rail
    for k in range(9): c.stroke([(60 + k * 200, 760 - k * 2), (60 + k * 200, 990 - k * 4)], 5, (210, 80, 50), False)
    c.ell((260, 760, 470, 970), (236, 110, 70), 2.4); c.ell((310, 810, 420, 920), (120, 130, 136), 2.0)          # life ring
    for k in range(4): a = k * math.pi / 2 + 0.6; c.stroke([(365 + 95 * math.cos(a), 865 + 95 * math.sin(a)), (365 + 60 * math.cos(a), 865 + 60 * math.sin(a))], 8, (240, 240, 236), False)
    for k in range(5): c.ell((1100 - k * 8, 1150 - k * 14, 1380 + k * 8, 1230 - k * 10), None, 7, line=(176, 150, 100))   # rope coil
    # wheelhouse (right)
    rect(c, 1700, 380, SW, 990, (220, 220, 214), 2.6)
    rect(c, 1760, 460, 2000, 640, (70, 90, 104), 2.0); rect(c, 2060, 460, 2340, 640, (70, 90, 104), 2.0)
    rect(c, 1800, 680, 1980, 990, (30, 30, 34), 2.2)      # open door (dark) - Grim peeks round its frame
    rect(c, 1780, 660, 2000, 680, (200, 200, 194), 1.4)
    c.shape([(1680, 380), (SW, 380), (SW, 340), (1720, 340)], (60, 64, 70), 2.0, smooth=False)
    _txt(c, (2150, 720), "MARGARET ANN", 40, (40, 60, 90), K.FONT_B)
    rgb, _ = c.done()
    fog = np.zeros(rgb.shape[:2], np.float32); yy = np.arange(SH)[:, None]
    fog += np.clip(1 - np.abs(yy - 640) / 260.0, 0, 1) * (0.55 if kind == "fog" else 0.3)
    return np.clip(rgb * (1 - fog[..., None]) + fog[..., None] * 200, 0, 255).astype(np.uint8)

FOIL = (178, 180, 184)
def _foil(c, x0, y0, x1, y1, seed=0):
    r = np.random.default_rng(seed); rect(c, x0, y0, x1, y1, FOIL, 2.0)
    for _ in range(40):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1); c.stroke([(x, y), (x + r.uniform(-40, 40), y + r.uniform(-30, 30))], 1.0, (214, 216, 222) if r.random() < 0.5 else (140, 142, 148))
    for (a, b) in ((x0, y0), (x1 - 60, y0), (x0, y1 - 20), (x1 - 60, y1 - 20)): rect(c, a, b, a + 60, b + 20, (220, 210, 170), 0.8)   # tape

def build_apartment(kind="kitchen", lamp_on=False):
    """mainland apartment at night. kitchen: foil on the window, fridge, the table covered in bills. bedroom: Miles's room later
    (foil windows, bed, desk with a lamp; lamp_on paints its circle of light on the wall)"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1000, (70, 78, 84), (78, 86, 92), 100); planks(c, 1000, SH, (90, 70, 56), 6)
    if kind == "kitchen":
        _foil(c, 300, 200, 820, 700, 1)
        rect(c, 1500, 260, 1860, 1000, (206, 208, 206), 2.4); c.stroke([(1500, 520), (1860, 520)], 2, INK, False); rect(c, 1820, 300, 1836, 480, (150, 150, 150), 1.0); rect(c, 1820, 560, 1836, 760, (150, 150, 150), 1.0)
        for k in range(4): rect(c, 1540 + k * 70, 320 + (k % 2) * 60, 1600 + k * 70, 380 + (k % 2) * 60, [(220, 90, 80), (90, 150, 210), (240, 220, 120), (140, 200, 140)][k], 0.8)   # magnets/photos
        rect(c, 900, 700, 1400, 1000, (120, 96, 70), 2.0); rect(c, 880, 680, 1420, 720, (150, 120, 86), 2.0)          # counter
        rect(c, 1000, 540, 1100, 680, (40, 40, 44), 1.6); rect(c, 1010, 560, 1090, 600, (30, 30, 32), 0.8)          # microwave, clock taped
        rect(c, 1020, 566, 1080, 592, (210, 200, 170), 0.6)
        c.shape([(300, 1000), (900, 1000), (880, 1040), (320, 1040)], (110, 80, 56), 2.0, smooth=False)               # table edge (foreground)
        for k in range(7): rect(c, 340 + k * 74, 960 - (k % 3) * 8, 420 + k * 74, 1000, (236, 232, 222), 0.8)        # bills
        _txt(c, (470, 975), "FINAL NOTICE", 18, (170, 30, 30), K.FONT_B)
    else:
        _foil(c, 200, 180, 640, 640, 2); _foil(c, 700, 180, 1140, 640, 3)
        c.shape([(1300, 1000), (2300, 1000), (2300, 760), (1300, 760)], (70, 76, 110), 2.2, smooth=False)            # bed
        c.shape([(1300, 760), (1500, 700), (1600, 760)], (220, 220, 214), 1.6, smooth=False)
        rect(c, 300, 760, 900, 800, (120, 90, 60), 2.0); rect(c, 330, 800, 360, 1000, (100, 74, 50), 1.2); rect(c, 840, 800, 870, 1000, (100, 74, 50), 1.2)   # desk
        c.stroke([(700, 760), (680, 600), (760, 540)], 6, (50, 50, 56)); c.shape([(720, 520), (820, 560), (790, 600), (700, 560)], (50, 50, 56), 1.6, smooth=False)   # desk lamp
        rect(c, 640, 750, 760, 762, (50, 50, 56), 1.0)
        for k in range(5): rect(c, 380 + k * 40, 700, 410 + k * 40, 760, [(120, 60, 60), (60, 90, 120), (200, 180, 90), (70, 110, 80), (140, 100, 160)][k], 0.8)   # books
    rgb, _ = c.done()
    if kind == "bedroom" and lamp_on:
        rgb = glow(rgb, [(760, 620)], (110, 96, 60), (300, 240))
        yy, xx = np.mgrid[0:SH, 0:SW]; circ = np.clip(1.2 - np.sqrt(((xx - 980) / 420.0) ** 2 + ((yy - 380) / 300.0) ** 2), 0, 1) ** 0.8
        rgb = np.clip(rgb + circ[..., None] * np.array([120, 110, 80]), 0, 255).astype(np.uint8)
    return rgb

def build_cottage(kind="day"):
    """keeper's cottage kitchen: window onto the point (right), the table you can hide under (center), chairs, the camel coat on a chair,
    stove, the mantel + framed photo (left), the bowl of bulbs on the counter, the fridge, back bedroom door. kind: day | night | coat_gone"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1000, (170, 160, 130), (182, 172, 142), 90, "stripe" if False else "damask"); A4._wainscot(c, 720, 1000, (120, 90, 64))
    planks(c, 1000, SH, (120, 90, 64), 7)
    # fireplace + mantel (left), framed photo on it
    rect(c, 120, 520, 620, 1000, (150, 80, 66), 2.2); rect(c, 240, 680, 500, 1000, (30, 24, 22), 1.6); rect(c, 90, 500, 650, 540, (110, 80, 56), 2.0)
    for k in range(8):
        for j in range(5): c.stroke([(120, 560 + k * 56), (620, 560 + k * 56)], 0.8, (120, 64, 52), False)
    rect(c, 300, 340, 450, 500, (60, 44, 32), 2.0); rect(c, 314, 354, 436, 486, (190, 150, 110), 1.0)             # photo frame (contents painted at render: PHOTO_SLOT)
    # back bedroom door (center-left)
    rect(c, 760, 300, 1000, 1000, (200, 196, 184), 2.2); rect(c, 780, 320, 980, 1000, (110, 80, 60), 1.6); c.ell((950, 640, 970, 660), (176, 140, 66), 1.0)
    # window onto the point (right)
    rect(c, 1700, 220, 2200, 700, (214, 210, 200), 2.6)
    win = {"day": (170, 180, 190), "night": (20, 26, 40), "coat_gone": (20, 26, 40)}[kind]
    rect(c, 1726, 246, 2174, 674, win, 1.6); c.stroke([(1950, 246), (1950, 674)], 7, (214, 210, 200), False); c.stroke([(1726, 460), (2174, 460)], 7, (214, 210, 200), False)
    if kind == "day": lighthouse(c, 2060, 674, 380, scale=0.5)
    # counter with the bowl of bulbs + stove
    rect(c, 1100, 700, 1640, 1000, (140, 110, 80), 2.0); rect(c, 1080, 680, 1660, 720, (170, 150, 120), 2.0)
    c.ell((1180, 630, 1320, 690), (200, 200, 196), 1.6)
    for k in range(5): c.ell((1196 + k * 22, 606 - (k % 2) * 10, 1236 + k * 22, 650 - (k % 2) * 10), (236, 236, 226), 1.2)   # bulbs in the bowl
    rect(c, 1400, 560, 1620, 680, (40, 40, 44), 1.8); rect(c, 1420, 580, 1500, 610, (20, 30, 20), 1.0)                # old stove + clock
    rect(c, 2240, 300, 2400, 1000, (210, 210, 204), 2.2)                                                              # fridge (right edge)
    # table + chairs (foreground center); one chair holds the camel coat
    c.shape([(900, 880), (1700, 880), (1760, 920), (840, 920)], (130, 96, 66), 2.2, smooth=False)
    for x in (880, 1720): rect(c, x - 14, 920, x + 14, 1240, (110, 80, 56), 1.6)
    for x in (1000, 1600): rect(c, x - 10, 920, x + 10, 1180, (110, 80, 56), 1.4)
    chair(c, 700, 1240, 1.0, (110, 74, 46)); chair(c, 1900, 1240, 1.0, (110, 74, 46))
    if kind != "coat_gone":
        c.shape([(1880, 760), (1960, 740), (2000, 1000), (1980, 1160), (1860, 1170), (1840, 980)], VANE.top, 2.2)      # camel coat over the chair back
        c.stroke([(1900, 780), (1910, 1150)], 1.4, sh(VANE.top, 0.8))
    else:
        c.shape([(1830, 1250), (2000, 1240), (2060, 1320), (1790, 1330)], (26, 22, 22), 0, smooth=False)               # burned coat shadow on the boards
        c.shape([(1860, 1240), (1990, 1230), (1940, 1300), (1880, 1300)], (20, 18, 18), 0, smooth=False)
    c.shape([(760, 1100), (1840, 1100), (1960, 1300), (640, 1300)], (120, 60, 50), 1.6, smooth=False)                 # rag rug
    rgb, _ = c.done()
    if kind == "day": return glow(rgb, [(1950, 460)], (60, 56, 40), (500, 400))
    return glow((rgb * 0.62).astype(np.uint8), [(1950, 460)], (20, 26, 44), (600, 500))    # moonlight fill through the window
PHOTO_SLOT = (314, 354, 122, 132)

# the watch room (round stone room at the foot of the tower): the wall of shadows
SHADOW_SPOTS = [(360, "ezra"), (620, "lorna"), (850, "calvin"), (1130, "della")]
def _shadow_figure(c, x, floor, who, done=1.0, col=(34, 30, 30)):
    """a burned-in human shadow on the whitewash, arms slightly out. done<1 fades it out from the feet up."""
    s = {"ezra": 1.15, "lorna": 1.0, "calvin": 0.72, "della": 0.5, "della_adult": 1.0, "miles": 1.08, "vane": 1.08}[who]
    h = 560 * s; top = floor - h
    pts = [(x - 40 * s, top + 60 * s), (x, top), (x + 40 * s, top + 60 * s), (x + 34 * s, top + 110 * s), (x + 110 * s, top + 160 * s), (x + 150 * s, top + 330 * s), (x + 120 * s, top + 340 * s),
           (x + 80 * s, top + 220 * s), (x + 74 * s, top + 360 * s), (x + 60 * s, floor), (x + 14 * s, floor), (x, top + 380 * s), (x - 14 * s, floor), (x - 60 * s, floor), (x - 74 * s, top + 360 * s),
           (x - 80 * s, top + 220 * s), (x - 120 * s, top + 340 * s), (x - 150 * s, top + 330 * s), (x - 110 * s, top + 160 * s), (x - 34 * s, top + 110 * s)]
    if who == "della_adult":   # arms spread straight out, like blocking a door
        pts = [(x - 34 * s, top + 100 * s), (x + 34 * s, top + 100 * s), (x + 60 * s, top + 130 * s), (x + 200 * s, top + 120 * s), (x + 210 * s, top + 170 * s), (x + 90 * s, top + 200 * s),
               (x + 76 * s, top + 360 * s), (x + 62 * s, floor), (x + 14 * s, floor), (x, top + 380 * s), (x - 14 * s, floor), (x - 62 * s, floor), (x - 76 * s, top + 360 * s), (x - 90 * s, top + 200 * s),
               (x - 210 * s, top + 170 * s), (x - 200 * s, top + 120 * s), (x - 60 * s, top + 130 * s)]
    if who not in ("miles",): c.ell((x - 46 * s, top - 4 * s, x + 46 * s, top + 100 * s), col, 0)    # round head
    c.shape(pts, col, 0, smooth=False)
    return top

def build_watch(lit=False, girl="half", fifth=False):
    """round stone room: whitewashed curved wall with the four shadows low down, the iron spiral staircase (right), the floor hatch
    to the oil cellar (left), a slit window, the bare ceiling bulb. girl: half | adult"""
    c = Canvas(SW, SH)
    rect(c, 0, 0, SW, SH, (222, 218, 206), 0)
    for k in range(14):
        for j in range(8): x = j * 320 + (k % 2) * 160; y = k * 80; c.stroke([(x, y), (x + 300, y)], 0.7, (200, 196, 184), False)
    # curved floor line
    c.shape([(0, 1040), (600, 1000), (1200, 990), (1800, 1000), (SW, 1040), (SW, SH), (0, SH)], (120, 112, 100), 2.0)
    for k in range(6): c.stroke([(0, 1080 + k * 50), (SW, 1080 + k * 50)], 0.8, (100, 94, 84), False)
    # slit window (upper left) + ceiling bulb
    rect(c, 300, 180, 380, 420, (30, 38, 56), 2.0)
    c.stroke([(1200, 0), (1200, 90)], 2, (40, 40, 40), False); c.ell((1180, 88, 1220, 136), (255, 250, 220) if lit else (190, 190, 180), 1.4)
    # the shadows
    col = (40, 34, 32)
    for x, who in SHADOW_SPOTS:
        if who == "della":
            if girl == "adult": _shadow_figure(c, x, 1000, "della_adult", 1.0, col)
            else:
                top = _shadow_figure(c, x, 1000, "della", 1.0, col)
                rect(c, x - 120, top + 150, x + 120, 1010, (222, 218, 206), 0)       # only the head + shoulders: the rest never drawn
                for k in range(6): c.stroke([(x - 60 + k * 20, top + 150), (x - 66 + k * 20, top + 190 + (k % 3) * 20)], 3, (120, 110, 104))
        else: _shadow_figure(c, x, 1000, who, 1.0, col)
    if fifth:
        top = _shadow_figure(c, 1470, 1000, "miles", 1.0, col)
        rect(c, 1320, top + 300, 1620, 1010, (222, 218, 206), 0)
        for k in range(8): c.stroke([(1410 + k * 16, top + 300), (1436 + k * 16, top + 340 + (k % 3) * 24)], 3, (120, 110, 104))
    # spiral staircase (right): central pole, wedge treads climbing off the top
    rect(c, 1900, 0, 1940, 1000, (40, 40, 44), 1.6)
    for k in range(9):
        y = 980 - k * 120; side = 1 if k % 2 == 0 else -1
        ln = 360 if side > 0 else 170
        c.shape([(1920, y), (1920 + side * ln, y - 20), (1920 + side * (ln + 20), y + 16), (1920, y + 26)], (60, 60, 66), 1.8, smooth=False)
        c.stroke([(1920 + side * (ln + 10), y - 20), (1920 + side * (ln + 10), y - 200)], 3, (40, 40, 44), False)
    c.stroke([(2290, 960), (2290, 760), (1740, 520), (1740, 400), (2290, 160)], 4, (40, 40, 44), False)               # handrail
    # floor hatch (left, open or shut at render)
    c.shape([(360, 1160), (760, 1160), (800, 1260), (320, 1260)], (110, 80, 56), 2.2, smooth=False); c.ell((540, 1196, 580, 1226), (70, 70, 74), 1.4)
    rgb, _ = c.done()
    if lit: return glow(rgb, [(1200, 112)], (60, 56, 40), (700, 500))
    return glow((rgb * 0.42).astype(np.uint8), [(340, 300)], (20, 26, 44), (600, 600))
HATCH = (560, 1210)

def build_stairs_up(beam=True):
    """inside the tower, side view of the iron spiral climbing the stone wall; a column of white light pours down the middle"""
    c = Canvas(SW, SH)
    rect(c, 0, 0, SW, SH, (170, 166, 156), 0)
    for k in range(18):
        for j in range(9): x = j * 300 + (k % 2) * 150; y = k * 76; c.stroke([(x, y), (x + 280, y)], 0.7, (150, 146, 136), False)
    rect(c, 1000, 0, 1400, SH, (230, 228, 220) if beam else (80, 80, 84), 0)      # the open center of the spiral
    for k in range(12):   # treads zig-zag left/right going up
        y = SH - 60 - k * 118; side = -1 if k % 2 == 0 else 1
        x0 = 1200 + side * 200; x1 = 1200 + side * 900
        c.shape([(min(x0, x1), y), (max(x0, x1), y - 18), (max(x0, x1), y + 10), (min(x0, x1), y + 24)], (58, 58, 64), 1.8, smooth=False)
        c.stroke([(x0, y), (x0, y - 160)], 3, (40, 40, 44), False)
    for (x, y) in ((400, 300), (2000, 700)):    # narrow windows
        rect(c, x - 30, y - 110, x + 30, y + 110, (250, 246, 226) if beam else (30, 38, 56), 1.8)
    rgb, _ = c.done()
    if beam:
        rgb = glow(rgb, [(1200, 200), (1200, 700), (1200, 1200)], (120, 116, 96), (360, 500))
        rgb = glow(rgb, [(400, 300), (2000, 700)], (100, 96, 70), (200, 200))
    return rgb

LENS_C, LENS_FLOOR = (1200, 700), 1180
def lens(c, cx=1200, floor=1180, s=1.0, lit=0.0):
    """the first-order Fresnel lens: a glass beehive of stacked ribbed rings in a brass frame, a central bullseye band"""
    h = 900 * s; top = floor - h
    c.shape([(cx - 200 * s, floor), (cx + 200 * s, floor), (cx + 160 * s, floor + 50 * s), (cx - 160 * s, floor + 50 * s)], (50, 50, 56), 2.0, smooth=False)   # pedestal
    for k in range(15):
        y = top + k * h / 15; frac = k / 14; rx = (180 + 200 * math.sin(math.pi * min(1, frac * 1.1))) * s
        col = GLASS if k % 2 else GLASS_L
        if 5 <= k <= 8: col = (196, 232, 222)
        c.shape([(cx - rx, y), (cx + rx, y), (cx + rx * 0.98, y + h / 15), (cx - rx * 0.98, y + h / 15)], col, 1.6, smooth=False)
        for j in range(1, 4): c.stroke([(cx - rx + j * rx / 2, y + 4), (cx - rx + j * rx / 2, y + h / 15 - 4)], 2.0, BRASS, False)
    c.ell((cx - 120 * s, top + h * 0.38, cx + 120 * s, top + h * 0.62), (226, 246, 240), 2.4)
    for k in range(4): r_ = (100 - k * 24) * s; c.ell((cx - r_, top + h * 0.5 - r_, cx + r_, top + h * 0.5 + r_), None, 1.6, line=(150, 190, 182))
    c.shape([(cx - 120 * s, top), (cx + 120 * s, top), (cx, top - 90 * s)], BRASS, 2.0, smooth=False)

def build_lantern(sky="sunset", closed=0, lit=False, rainbow=False):
    """the lantern room: storm panes all round (sky), the lens center, a brass curtain rail with 8 canvas panels (closed = how many drawn
    shut, from the left), the hatch in the floor. sky: sunset | night | dawn | dusk_gray"""
    c = Canvas(SW, SH)
    top, bot = {"sunset": ((70, 60, 110), (250, 150, 90)), "night": ((8, 10, 20), (24, 30, 46)), "dawn": ((120, 120, 150), (246, 196, 150)), "gray": ((80, 84, 96), (120, 120, 128))}[sky]
    _sky(c, top, bot, 1000)
    if sky == "sunset": c.ell((1500, 820, 1760, 1080), (255, 220, 150), 0)
    _sea(c, 900, {"sunset": (120, 90, 110), "night": (14, 20, 30), "dawn": (130, 130, 150), "gray": (70, 80, 90)}[sky], 1000, 9)
    for k in range(7): x = k * 400; c.stroke([(x, 0), (x + 40, 1000)], 10, (30, 30, 34), False)     # pane mullions
    rect(c, 0, 1000, SW, SH, (60, 58, 60), 2.0)
    for k in range(10): c.stroke([(0, 1020 + k * 34), (SW, 1020 + k * 34)], 0.8, (50, 48, 50), False)
    rect(c, 0, 960, SW, 1010, (40, 40, 44), 1.6)
    lens(c, 1200, 1180, 1.0)
    # curtain rail + canvas panels (8 across the front of the lens, drawn shut from the left)
    c.stroke([(560, 250), (1840, 250)], 8, BRASS, False)
    for k in range(8):
        x0 = 560 + k * 160; shut = k < closed
        if shut:
            c.shape([(x0, 250), (x0 + 166, 250), (x0 + 170, 1200), (x0 - 4, 1200)], (200, 180, 140), 1.8, smooth=False)
            for j in range(3): c.stroke([(x0 + 30 + j * 50, 256), (x0 + 24 + j * 52, 1196)], 1.2, (170, 150, 112), False)
        else:   # gathered at the side: a bunched fold
            side = 540 if k < 4 else 1860
            pass
    nopen = 8 - closed
    if nopen > 0:
        for s_, x in ((-1, 530), (1, 1870)): c.shape([(x - 40, 250), (x + 40, 250), (x + 50, 1200), (x - 50, 1200)], (190, 170, 130), 1.8, smooth=False)
    c.shape([(1050, 1240), (1350, 1240), (1380, 1320), (1020, 1320)], (50, 50, 52), 2.0, smooth=False)                # floor hatch
    rgb, _ = c.done()
    if rainbow:
        r = np.random.default_rng(4); ov = np.zeros_like(rgb, np.float32)
        for k in range(14):
            x, y = r.uniform(200, 2200), r.uniform(150, 1250); rr = r.uniform(80, 220); col = [(255, 80, 80), (255, 200, 60), (80, 255, 120), (80, 160, 255), (200, 90, 255)][k % 5]
            cv2.circle(ov, (int(x), int(y)), int(rr), col, 14)
        ov = cv2.GaussianBlur(ov, (0, 0), 7); rgb = np.clip(rgb + ov * 0.35, 0, 255).astype(np.uint8)
    if lit:
        x0 = 560 + closed * 160
        rgb = glow(rgb, [(int((x0 + 1840) / 2), 700)], (255, 250, 220), (max(120, (1840 - x0) * 0.45), 520))
    elif sky == "night":
        rgb = glow((rgb * 0.8).astype(np.uint8), [(1200, 500)], (18, 24, 40), (900, 600))
    return rgb

def build_cellar():
    """the oil cellar: stone walls, the ladder up to the hatch, kerosene cans, a wooden box, a boat hook on the wall; near-dark with
    a faint cold fill so faces read"""
    c = Canvas(SW, SH)
    rect(c, 0, 0, SW, SH, (70, 70, 74), 0)
    r = np.random.default_rng(6)
    for k in range(12):
        for j in range(8): x = j * 320 + (k % 2) * 160 + r.uniform(-20, 20); y = k * 90; c.shape([(x, y), (x + 300, y + 4), (x + 296, y + 86), (x + 4, y + 84)], (78 + int(r.uniform(-8, 8)),) * 3, 1.0, smooth=False)
    rect(c, 0, 1060, SW, SH, (54, 50, 48), 2.0)
    rect(c, 1500, 0, 1800, 60, (110, 80, 56), 2.0)                                           # hatch above
    for s_ in (1520, 1780): c.stroke([(s_, 60), (s_ + 40, 1080)], 10, (110, 80, 56), False)  # ladder
    for k in range(8): y = 140 + k * 120; c.stroke([(1524 + k * 5, y), (1784 + k * 5, y)], 8, (110, 80, 56), False)
    for k in range(5):
        x = 200 + k * 160; rect(c, x, 860, x + 130, 1070, (140, 40, 36) if k % 2 else (60, 90, 70), 1.8); rect(c, x + 40, 840, x + 70, 860, (60, 60, 60), 1.2)   # kerosene cans
    box(c, 1000, 1070 - 160, 320, 160, "KEEPER", hand=True)
    c.stroke([(2100, 200), (2140, 900)], 8, (120, 90, 60), False); c.stroke([(2100, 200), (2060, 160), (2090, 130)], 6, (90, 90, 94), False)   # boat hook
    rgb, _ = c.done()
    return glow((rgb * 0.5).astype(np.uint8), [(1650, 60)], (24, 30, 46), (700, 700))

# ================================================================ INSERTS
PH_W, PH_H = 1500, 1150
def _put(lay, spr, hx, hy, sc): X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, shadow=0.0)
@functools.lru_cache(maxsize=2)
def photo1986():
    """the faded orange family photo: Ezra in his keeper's cap, Lorna at the sewing machine with tan canvas in her lap, Calvin pulling a face,
    Della (4) in a too-big yellow raincoat pointing up at the tower"""
    c = Canvas(PH_W, PH_H); rect(c, 0, 0, PH_W, PH_H, (180, 190, 196), 0)
    lighthouse(c, 1230, 900, 820, scale=1.1); rect(c, 0, 880, PH_W, PH_H, (110, 120, 90), 0)
    lay = c.done()[0]
    _put(lay, R.person(EZRA, "idle", "open", "smile", (0.1, 0), "neutral"), 330, 380, 0.66)
    _put(lay, R.person(LORNA, "carry", "down", "smile", (0, 0.3), "neutral"), 640, 520, 0.6)
    c2 = Canvas(PH_W, PH_H); c2.shape([(420, 900), (860, 880), (900, 1100), (400, 1120)], (200, 180, 140), 2.0); rect(c2, 470, 760, 700, 860, (60, 60, 64), 1.6)   # canvas heap + machine
    l2 = c2.done(); lay = K.blend(lay, l2[0], l2[1])
    _put(lay, R.person(CALVIN, "idle", "closed", "open", (0, 0), "raised"), 960, 640, 0.46)
    _put(lay, R.person(DELLA4, "flash", "open", "smile", (0.6, -0.8), "raised"), 1120, 800, 0.36)
    out = lay.astype(np.float32) * np.array([1.12, 0.96, 0.74]) + np.array([24, 10, -6])
    rr = np.random.default_rng(86); out = out + rr.normal(0, 7, out.shape[:2])[..., None]
    yy, xx = np.mgrid[0:PH_H, 0:PH_W]; v = 1 - 0.35 * (((xx - PH_W / 2) / PH_W) ** 2 + ((yy - PH_H / 2) / PH_H) ** 2) * 2.5
    return np.clip(out * v[..., None], 0, 255).astype(np.uint8)

def photo_insert():
    img = np.zeros((SH, SW, 3), np.uint8); img[:] = (120, 96, 70)
    p = photo1986(); x0, y0 = (SW - PH_W) // 2, (SH - PH_H) // 2
    cv2.rectangle(img, (x0 - 60, y0 - 60), (x0 + PH_W + 60, y0 + PH_H + 60), (60, 44, 32), -1); cv2.rectangle(img, (x0 - 60, y0 - 60), (x0 + PH_W + 60, y0 + PH_H + 60), (24, 22, 24), 4)
    img[y0:y0 + PH_H, x0:x0 + PH_W] = p
    return img

def cassette_insert(thumb=False, led=False, tape=1):
    """the 1980s cassette recorder on the cellar floor in the dark; the label in square handwriting; the red LED (Della's thumb over it)"""
    c = Canvas(SW, SH); rect(c, 0, 0, SW, SH, (22, 22, 26), 0)
    c.shape([(500, 420), (1900, 380), (1960, 1060), (460, 1100)], (46, 46, 50), 3.0, smooth=False)
    rect(c, 700, 500, 1500, 880, (30, 30, 34), 2.2); rect(c, 760, 560, 1440, 820, (190, 184, 170), 1.8)            # cassette window + tape
    for x in (920, 1280): c.ell((x - 90, 600, x + 90, 780), (60, 50, 44), 2.0); c.ell((x - 30, 660, x + 30, 720), (200, 200, 196), 1.4)
    _txt(c, (1100, 585), "KEEPER'S LOG  NOV. 1986" if tape == 1 else "1986", 40, (40, 40, 60), OLDHAND)
    for k in range(5): rect(c, 620 + k * 150, 940, 740 + k * 150, 1010, (80, 80, 86), 1.6)                         # keys
    for k in range(18): c.stroke([(1580, 520 + k * 20), (1820, 520 + k * 20)], 3, (30, 30, 34), False)               # speaker grille
    c.ell((1640, 900, 1680, 940), (255, 40, 30) if led else (70, 20, 20), 1.2)
    if thumb:
        c.shape([(1560, 1000), (1620, 880), (1700, 870), (1740, 960), (1720, 1200), (1560, 1240)], DELLA.skin, 2.2)
        c.shape([(1630, 890), (1690, 884), (1700, 930), (1640, 936)], sh(DELLA.skin, 1.15), 1.2)
    rgb, _ = c.done()
    if led and not thumb: rgb = glow(rgb, [(1660, 920)], (120, 20, 10), (120, 120))
    return glow(rgb, [(1100, 700)], (26, 30, 44), (800, 500))

def phone_grass(finger=0.0, dead=False):
    """Vane's phone face up in the grass, flashlight on, a long glass finger coming up out of the circle of light"""
    c = Canvas(SW, SH); rect(c, 0, 0, SW, SH, (26, 34, 28), 0)
    r = np.random.default_rng(3)
    for _ in range(500): x = r.uniform(0, SW); y = r.uniform(0, SH); c.stroke([(x, y), (x + r.uniform(-14, 14), y - r.uniform(30, 80))], 2, (40 + int(r.uniform(0, 30)), 60 + int(r.uniform(0, 30)), 40), False)
    c.shape([(960, 1000), (1400, 960), (1430, 1120), (980, 1170)], (20, 20, 24), 2.2, smooth=False)                 # phone
    if not dead: c.ell((1330, 990, 1370, 1020), (255, 255, 240), 0)
    if finger > 0: glass_finger(c, (1250, 760), 520 * finger, 0.25)
    rgb, _ = c.done()
    if not dead:
        yy, xx = np.mgrid[0:SH, 0:SW]; circ = np.clip(1.15 - np.sqrt(((xx - 1250) / 380.0) ** 2 + ((yy - 760) / 240.0) ** 2), 0, 1)
        rgb = np.clip(rgb + circ[..., None] * np.array([150, 150, 130]), 0, 255).astype(np.uint8)
        if finger > 0: rgb = glow_at(rgb, [(1250 + 0.25 * 520 * finger * 0.6, 760 - 520 * finger)], 40, LIGHT, 0.8)
    return rgb

F_CLOCK = ImageFont.truetype(K.FONT_B, 220)
def lockscreen(hhmm, bg=None):
    """Miles's phone under the blanket: the lock screen clock"""
    img = np.zeros((SH, SW, 3), np.uint8) if bg is None else bg.copy()
    pil = Image.fromarray(img); d = ImageDraw.Draw(pil)
    d.rounded_rectangle((760, 40, 1640, 1400), 80, fill=(14, 14, 16), outline=(70, 70, 76), width=6)
    d.rounded_rectangle((790, 70, 1610, 1400), 60, fill=(40, 46, 80))
    d.text((1200, 360), hhmm, font=F_CLOCK, fill=(236, 236, 244), anchor="mm"); d.text((1200, 520), "Thursday, December 17", font=ImageFont.truetype(K.FONT, 46), fill=(210, 210, 224), anchor="mm")
    return np.array(pil)

def april_photo():
    """the photo Vita sends in April, shown big on a phone: the watch-room wall with five shadows, the fifth hooded and half done"""
    wall = build_watch(lit=True, girl="adult", fifth=True)
    crop = cv2.resize(wall[260:1100, 300:1800], (820, 460))
    img = phone_screen([], False, "Vita", None)
    img[440:900, 790:1610] = crop
    pil = Image.fromarray(img); d = ImageDraw.Draw(pil)
    d.rounded_rectangle((1000, 940, 1590, 1040), 34, fill=(226, 226, 232)); d.text((1030, 990), "miles. look at the wall.", font=ImageFont.truetype(K.FONT, 40), fill=(20, 20, 24), anchor="lm")
    return np.array(pil)

def shadow_floor(who="vane", bg="gravel"):
    """a burned shadow on the ground (gravel path / pier boards), seen from above"""
    c = Canvas(SW, SH)
    if bg == "gravel":
        rect(c, 0, 0, SW, SH, (84, 80, 74), 0); r = np.random.default_rng(8)
        for _ in range(900): x = r.uniform(0, SW); y = r.uniform(0, SH); c.ell((x - 6, y - 4, x + 6, y + 4), (100 + int(r.uniform(-20, 20)),) * 3, 0)
    else:
        rect(c, 0, 0, SW, SH, (96, 78, 60), 0)
        for k in range(12): c.stroke([(0, k * 120), (SW, k * 120)], 3, (70, 56, 44), False)
    s = 1.6
    x, floor = 1200, 1250
    pts = [(x - 40 * s, 300), (x, 250), (x + 40 * s, 300), (x + 34 * s, 360), (x + 110 * s, 420), (x + 170 * s, 160 if who == "vane" else 600), (x + 140 * s, 150 if who == "vane" else 620), (x + 80 * s, 480),
           (x + 74 * s, 700), (x + 60 * s, floor), (x + 14 * s, floor), (x, 760), (x - 14 * s, floor), (x - 60 * s, floor), (x - 74 * s, 700), (x - 80 * s, 480), (x - 140 * s, 150 if who == "vane" else 620), (x - 170 * s, 160 if who == "vane" else 600), (x - 110 * s, 420), (x - 34 * s, 360)]
    c.shape(pts, (24, 20, 20), 0, smooth=False)
    rgb, _ = c.done(); return rgb

# ================================================================ title card
def title_card(u):
    im = Image.new("RGB", (K.W, K.H), (6, 6, 9)); g = Image.new("L", (K.W, K.H), 0); ImageDraw.Draw(g).ellipse((K.W / 2 - 420, 160, K.W / 2 + 420, 760), fill=60)
    im = Image.composite(Image.new("RGB", (K.W, K.H), (60, 38, 14)), im, g.filter(ImageFilter.GaussianBlur(90))); d = ImageDraw.Draw(im)
    d.text((K.W / 2, 330), "CANDLEGRIM  ·  TALE #005", font=ImageFont.truetype(K.FONT_B, 42), fill=(240, 196, 110), anchor="mm")
    d.text((K.W / 2, 500), "STAY OUT OF THE LIGHT", font=ImageFont.truetype(ANTON, 150), fill=(232, 226, 218), anchor="mm")
    d.text((K.W / 2, 660), "an original animated horror story", font=ImageFont.truetype(K.FONT_B, 38), fill=(160, 156, 150), anchor="mm")
    fr = np.array(im)
    # a thin lighthouse beam sweeps once behind the title
    x = int(-400 + (K.W + 800) * min(1, u / 3.5)); yy, xx = np.mgrid[0:K.H:4, 0:K.W:4]
    band = np.clip(1 - np.abs(xx - x / 1.0 + (yy - 540) * 0.35) / 160.0, 0, 1) * 0.22
    band = cv2.resize(band.astype(np.float32), (K.W, K.H))[..., None]
    fr = np.clip(fr + band * np.array([255, 246, 210]), 0, 255).astype(np.uint8)
    return K.fade(fr, min(1, u / 0.5))
