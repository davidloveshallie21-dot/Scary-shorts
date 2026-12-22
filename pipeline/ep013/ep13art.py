"""Ep 13/14 - UNDER THE ICE (Parts 1 + 2): cast, frozen-lake sets and the Underice (official realtoon style, vertical Short, CANDLEGRIM).
Palette: white-blue snow and black clear ice lit from below; pink-gold sunrise (Part 1) / gray blue-hour dusk (Part 2);
a small weathered red-brown ice shanty.

NEW CREATURE (copy into shared/entities.py later): the Underice
  underice(press, tap, reach, mouth, seed)  - full sprite (rgb, mask, glow) seen from ABOVE through the ice: a long drowned-white
                                             figure lying face-up under the ice, faint blue glow, two lantern-bright eyes, a long
                                             thin smile, hair spreading out across the underside of the ice like frost ferns, long
                                             arms reaching up the ice ending in very long jointed fingers. `tap` 0..1 lifts one
                                             finger (it knocks), `press` 0..1 flattens the face against the ice (brighter, sharper).
  under_composite(base, spr, x, y, sc, depth) - puts it under the ice: tinted toward the water and blurred by depth, its
                                             light glowing up through the ice around it.
  underice_burst(k)                         - Part 2's final scare frame: it breaks the surface of the hole for the first time,
                                             frost-hair spiking, mouth wide on a huge inhale, fingers clawing over the ice edge.
  drowned_over(spr)                         - turns a realtoon bust into one of its kept ones (pale blue-white skin, lantern eyes,
                                             frost spreading from the hair): Dess / Walt / Theo under the ice in Part 2.
It never breaks the surface until the very end of Part 2. Under the ice it only rises, smiles, and taps."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, lowbody as LB
from rt2 import Canvas, sh

ST, HC = R.SKIN_TONES, R.HAIR_COLORS
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def mixc(a, b, u): u = min(1, max(0, u)); return tuple(int(x + (y - x) * u) for x, y in zip(a, b))
def comp(dst, layer): rgb, m = layer[:2]; return K.blend(dst, rgb, m)
def over(spr, ov):
    rgb, m = spr; o, om = ov
    return K.blend(rgb, o, om), np.maximum(m, om)
def _rect(c, x0, y0, x1, y1, col, lw=2.0, line=None):
    if line is None: c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, lw, smooth=False)
    else: c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, lw, smooth=False, line=line)

# ---------------------------------------------------------------- cast (inclusive: deep/medium-brown, light-brown; heavy, athletic; 68 / 19 / 70s)
CHECK_R = (176, 32, 36); CAP_Y = (214, 160, 46); PUFF_G = (52, 118, 78)
# Odessa "Dess" Pryor, 68: medium-brown skin, heavy build, short gray natural hair under a mustard knit cap, round glasses
# on a beaded cord, big red-and-black buffalo-check parka, dark snow pants, winter boots
DESS = R.Look(female=True, skin=ST["brown"], hair=HC["gray"], hair_style="short", top=CHECK_R, top_style="coat", top2=(70, 60, 58),
              build="heavy", age=68, glasses=True, iris=(52, 34, 24), lips=(132, 74, 72), chest_k=0.95)
DESS_LEGS = LB.Legs((48, 50, 58), (58, 44, 34), "pants", sole=(40, 36, 34), shoe_kind="boot")
# Theo, 19 (Part 2): light-brown skin, athletic, curly brown hair, green puffer over a gray hoodie
THEO = R.Look(female=False, skin=ST["tan"], hair=HC["brown"], hair_style="messy", top=PUFF_G, top_style="jacket", top2=(120, 120, 126),
              build="athletic", age=19, iris=(70, 96, 60))
THEO_LEGS = LB.Legs((54, 62, 86), (40, 34, 30), "jeans", sole=(210, 204, 194), shoe_kind="boot")
# Walt (only in the photo): deep-brown skin, gray beard, old ball cap
WALT = R.Look(female=False, skin=ST["deep_brown"], hair=HC["gray"], hair_style="short", top=(86, 98, 70), top_style="jacket", top2=(170, 160, 140),
              build="average", age=72, beard=(190, 188, 182), cap=(150, 52, 40), iris=(40, 28, 20))

def _near_col(rgb, m, col, tol=0.05, minsum=60):
    f = rgb.astype(np.float32); s = f.sum(2) + 1
    cr = np.array(col, np.float32); cr = cr / cr.sum()
    return (np.abs(f / s[..., None] - cr).sum(2) < tol) & (s > minsum) & (m > 0.5)

def buffalo(spr, col=CHECK_R, cell=58, dy=0):
    """red-and-black buffalo check on every parka-red pixel: black bands both ways, near-black where they cross"""
    rgb, m = spr; f = rgb.astype(np.float32)
    near = _near_col(rgb, m, col, 0.06)
    yy, xx = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]]
    vb = ((xx - 500) // cell) % 2 == 0; hb = ((yy - dy - 300) // cell) % 2 == 0
    # light level of the original pixel keeps the cel shading and folds
    lum = f.sum(2) / sum(col)
    base = np.array(col, np.float32)
    dark = np.array((54, 14, 18), np.float32); blk = np.array((22, 18, 22), np.float32)
    c = np.where((vb & hb)[..., None], blk, np.where((vb | hb)[..., None], dark, base))
    # fine weave lines inside the black bands
    weave = ((xx + yy) % 6 < 1) & (vb ^ hb)
    c = np.where(weave[..., None], c * 0.8 + base * 0.2, c)
    out = np.where(near[..., None], np.clip(c * np.clip(lum, 0.5, 1.15)[..., None], 0, 255), f)
    return out.astype(np.uint8), m

def puffy(spr, col=PUFF_G, dy=0):
    rgb, m = spr; f = rgb.astype(np.float32)
    near = _near_col(rgb, m, col, 0.05)
    yy, xx = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]].astype(np.float32)
    ph = ((yy - dy + 18 * np.cos((xx - 500) / 160)) % 96) / 96
    k = np.where(ph < 0.05, 0.62, 1.0 + 0.12 * np.sin(ph * math.pi))
    return np.clip(f * np.where(near, k, 1.0)[..., None], 0, 255).astype(np.uint8), m

def knit_cap(spr, dy=0, col=CAP_Y, pom=True):
    """mustard knit beanie sitting on the head: ribbed fold-up cuff meeting the hair (no skin gap), knit texture, pompom"""
    rgb, m = spr; c = Canvas(rgb.shape[1], rgb.shape[0]); cx, cy = 500, 400 + dy
    P = lambda pts: [(cx + x, cy + y) for x, y in pts]
    dome = [(-132, -92), (-134, -150), (-112, -210), (-60, -248), (0, -258), (60, -248), (112, -210), (134, -150), (132, -92)]
    c.shape(P(dome + [(90, -100), (0, -104), (-90, -100)]), col, 2.6)
    for k in range(-5, 6):   # knit columns
        c.stroke(P([(k * 22, -104), (k * 21, -170), (k * 16, -236)]), 1.3, sh(col, 0.78))
    c.shape(P([(100, -110), (128, -150), (110, -206), (70, -238), (96, -170), (88, -112)]), sh(col, 0.82), 0)   # shade side
    cuff = [(-142, -66), (-140, -128), (0, -136), (140, -128), (142, -66), (0, -58)]
    c.shape(P(cuff), sh(col, 0.92), 2.6)
    for k in range(-13, 14): c.stroke(P([(k * 10.6, -126 + abs(k) * 0.2), (k * 10.8, -64 + abs(k) * 0.3)]), 1.4, sh(col, 0.7))
    c.stroke(P([(-120, -118), (-40, -128)]), 4, sh(col, 1.15))
    if pom:
        r = np.random.default_rng(3)
        c.ell((cx - 56, cy - 330, cx + 56, cy - 226), sh(col, 1.02), 2.4)
        for k in range(40):
            a = r.uniform(0, 6.28); rr = r.uniform(10, 50); x, y = cx + math.cos(a) * rr, cy - 278 + math.sin(a) * rr
            c.stroke([(x, y), (x + math.cos(a) * 8, y + math.sin(a) * 8)], 1.4, sh(col, r.uniform(0.7, 1.15)))
    return over(spr, c.done())

def natural_hair(spr, dy=0, col=HC["gray"]):
    """tight natural coils on the visible gray hair at the temples under the cap"""
    rgb, m = spr; near = _near_col(rgb, m, col, 0.03, 200)
    near[: 400 + dy - 130] = False; near[400 + dy - 10:] = False; near[:, 400:600] = False
    r = np.random.default_rng(5); c = Canvas(rgb.shape[1], rgb.shape[0])
    ys, xs = np.nonzero(near)
    if len(xs):
        for i in r.choice(len(xs), min(220, len(xs)), replace=False):
            x, y = xs[i], ys[i]; c.ell((x - 4, y - 4, x + 4, y + 4), None, 1.0, sh(col, r.uniform(0.6, 0.8)))
    return over(spr, c.done())

def glasses_cord(spr, dy=0):
    """beaded eyeglass cord: from both temples down behind the jaw to the collar"""
    rgb, m = spr; c = Canvas(rgb.shape[1], rgb.shape[0]); cx, cy = 500, 400 + dy
    for s in (-1, 1):
        pts = [(cx + s * 116, cy - 14), (cx + s * 126, cy + 60), (cx + s * 110, cy + 150), (cx + s * 70, cy + 220), (cx, cy + 250)]
        c.stroke(pts, 2.2, (60, 48, 40))
        for k in range(1, 9):
            u = k / 9; i = min(3, int(u * 4)); v = u * 4 - i
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * v; y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * v
            c.ell((x - 4, y - 4, x + 4, y + 4), (196, 150, 70) if k % 2 else (120, 160, 170), 1.0)
    return over(spr, c.done())

def hood_ruff(spr, dy=0):
    """the parka's hood bunched behind the neck with a gray faux-fur edge"""
    rgb, m = spr; c = Canvas(rgb.shape[1], rgb.shape[0]); cx, cy = 500, 400 + dy
    r = np.random.default_rng(8)
    for k in range(60):
        a = math.pi * (0.05 + 0.9 * k / 59); x = cx - math.cos(a) * 190; y = cy + 210 - math.sin(a) * 50
        c.stroke([(x, y), (x + r.uniform(-14, 14), y - r.uniform(18, 34))], r.uniform(3, 6), (150, 146, 140) if k % 3 else (190, 186, 180))
    out = c.done()
    # only behind: keep the ruff where the sprite is not skin (neck stays in front)
    rgb2, m2 = out; skin = _near_col(rgb, m, DESS.skin, 0.05)
    m2 = m2 * (~skin)
    return over(spr, (rgb2, m2))

def dess_dress(spr, dy=0):
    return glasses_cord(knit_cap(natural_hair(buffalo(spr, dy=dy), dy), dy), dy)

@functools.lru_cache(maxsize=96)
def dess_bust(pose="idle", eyes="open", mouth="closed", lk=(0.0, 0.0), brows="neutral"):
    return dess_dress(R.person(DESS, pose, eyes, mouth, lk, brows))

def _bob(phase): return 0 if phase is None else int(round(-12 * abs(math.cos(phase))))
@functools.lru_cache(maxsize=48)
def dess_full(phase=None, eyes="open", mouth="closed", lk=(0.0, 0.0), brows="neutral", pose="idle"):
    return dess_dress(LB.full_body(DESS, DESS_LEGS, phase, eyes, mouth, lk, brows, pose), _bob(phase))

@functools.lru_cache(maxsize=64)
def theo_bust(pose="idle", eyes="open", mouth="closed", lk=(0.0, 0.0), brows="neutral"):
    return curls(puffy(R.person(THEO, pose, eyes, mouth, lk, brows)))
@functools.lru_cache(maxsize=32)
def theo_full(phase=None, eyes="open", mouth="closed", lk=(0.0, 0.0), brows="neutral", pose="idle"):
    d = _bob(phase); return curls(puffy(LB.full_body(THEO, THEO_LEGS, phase, eyes, mouth, lk, brows, pose), dy=d), d)

def curls(spr, dy=0):
    """curly texture on Theo's brown hair: little loops and highlights over the messy hair mass"""
    rgb, m = spr; near = _near_col(rgb, m, HC["brown"], 0.035, 120); near[400 + dy + 20:] = False
    r = np.random.default_rng(11); c = Canvas(rgb.shape[1], rgb.shape[0]); ys, xs = np.nonzero(near)
    if len(xs):
        for i in r.choice(len(xs), min(260, len(xs)), replace=False):
            x, y = xs[i], ys[i]; rr = r.uniform(5, 9)
            c.stroke([(x - rr, y), (x - rr * 0.3, y - rr), (x + rr * 0.6, y - rr * 0.4), (x + rr * 0.2, y + rr * 0.5)], 1.6, sh(HC["brown"], r.choice([0.62, 0.7, 1.35])))
    return over(spr, c.done())

# ---------------------------------------------------------------- props
def bucket_side(c, x, y, s=1.0, tipped=False, lid=True):
    """white 5-gallon bucket (upright, seen from the side) with an orange label band and a wire handle; (x, y) = bottom centre"""
    w0, w1, h = 120 * s, 140 * s, 300 * s
    body = [(x - w0, y), (x - w1, y - h), (x + w1, y - h), (x + w0, y)]
    c.shape(body, (226, 228, 226), 2.4 * s, smooth=False)
    c.shape([(x + w0 * 0.55, y), (x + w1 * 0.6, y - h), (x + w1, y - h), (x + w0, y)], (196, 200, 202), 0, smooth=False)
    for k in (0.16, 0.22): c.stroke([(x - w1 + 2, y - h * (1 - k)), (x + w1 - 2, y - h * (1 - k))], 2.0 * s, (170, 172, 172))
    c.shape([(x - w0 - 6 * s, y - h * 0.62), (x + w0 + 6 * s, y - h * 0.62), (x + w0 + 10 * s, y - h * 0.4), (x - w0 - 10 * s, y - h * 0.4)], (226, 110, 40), 1.6 * s, smooth=False)
    c.ell((x - w1 - 6 * s, y - h - 22 * s, x + w1 + 6 * s, y - h + 22 * s), (210, 212, 210) if lid else (60, 64, 70), 2.4 * s)
    if lid: c.ell((x - w1 + 18 * s, y - h - 12 * s, x + w1 - 18 * s, y - h + 10 * s), None, 1.4 * s, (170, 172, 172))
    c.stroke([(x - w1, y - h + 10 * s), (x - w1 * 0.6, y - h + 120 * s), (x + w1 * 0.6, y - h + 120 * s), (x + w1, y - h + 10 * s)], 2.0 * s, (90, 90, 96))

def bucket_top(c, x, y, r=110, tipped=False, lid=True):
    """the bucket seen from above (lid on): white rim, recessed lid; tipped = lying on its side"""
    if tipped:
        L = r * 2.6
        c.shape([(x - L / 2, y - r * 0.92), (x + L / 2, y - r * 0.8), (x + L / 2, y + r * 0.8), (x - L / 2, y + r * 0.92)], (222, 224, 222), 2.4, smooth=False)
        c.shape([(x - L * 0.1, y - r * 0.9), (x + L * 0.05, y - r * 0.87), (x + L * 0.05, y + r * 0.87), (x - L * 0.1, y + r * 0.9)], (226, 110, 40), 1.4, smooth=False)
        c.ell((x + L / 2 - r * 0.35, y - r * 0.8, x + L / 2 + r * 0.35, y + r * 0.8), (40, 44, 52), 2.4)
        c.stroke([(x + L / 2 - r * 0.2, y - r * 0.6), (x + L / 2 + r * 0.1, y + r * 0.7)], 1.2, (90, 96, 104))
        c.shape([(x - L / 2, y + r * 0.6), (x + L / 2, y + r * 0.5), (x + L / 2, y + r * 0.8), (x - L / 2, y + r * 0.92)], (186, 190, 194), 0, smooth=False)
        return
    c.ell((x - r, y - r, x + r, y + r), (230, 232, 230), 2.6)
    c.ell((x - r * 0.84, y - r * 0.84, x + r * 0.84, y + r * 0.84), (206, 208, 206) if lid else (40, 44, 52), 1.6)
    if lid:
        c.ell((x - r * 0.3, y - r * 0.3, x + r * 0.3, y + r * 0.3), None, 1.2, (170, 172, 172))
        c.stroke([(x - r * 0.95, y + r * 0.1), (x - r * 0.4, y + r * 0.9), (x + r * 0.3, y + r * 0.95)], 2.0, (90, 90, 96))

def boots_top(c, x, y, s=1.0):
    """her two winter boots seen from straight above (toes up the frame), snow-pant cuffs at the bottom edge"""
    for sx in (-1, 1):
        bx = x + sx * 95 * s
        c.shape([(bx - 62 * s, y + 220 * s), (bx - 70 * s, y + 40 * s), (bx - 58 * s, y - 120 * s), (bx - 20 * s, y - 178 * s), (bx + 26 * s, y - 182 * s),
                 (bx + 60 * s, y - 128 * s), (bx + 70 * s, y + 40 * s), (bx + 62 * s, y + 220 * s)], (78, 58, 42), 2.6 * s)
        c.shape([(bx - 54 * s, y - 110 * s), (bx - 20 * s, y - 166 * s), (bx + 24 * s, y - 170 * s), (bx + 54 * s, y - 116 * s), (bx + 40 * s, y - 70 * s), (bx - 40 * s, y - 70 * s)], (40, 34, 30), 2.0 * s)   # rubber toe
        for k in range(5):
            yy = y - 50 * s + k * 34 * s; c.stroke([(bx - 34 * s, yy), (bx + 34 * s, yy + 6 * s)], 2.2 * s, (196, 170, 110))   # laces
            c.ell((bx - 40 * s, yy - 5 * s, bx - 30 * s, yy + 5 * s), (190, 190, 196), 0); c.ell((bx + 30 * s, yy + 1 * s, bx + 40 * s, yy + 11 * s), (190, 190, 196), 0)
        c.shape([(bx - 74 * s, y + 140 * s), (bx + 74 * s, y + 140 * s), (bx + 84 * s, y + 420 * s), (bx - 84 * s, y + 420 * s)], (46, 48, 56), 2.4 * s, smooth=False)   # snow-pant cuff
        c.stroke([(bx - 74 * s, y + 160 * s), (bx + 74 * s, y + 160 * s)], 2.0 * s, (30, 30, 36))
        c.shape([(bx + 30 * s, y + 150 * s), (bx + 74 * s, y + 150 * s), (bx + 84 * s, y + 420 * s), (bx + 40 * s, y + 420 * s)], (34, 36, 42), 0, smooth=False)

def glove_top(c, x, y, s=1.0, rot=0.0, col=(60, 62, 70)):
    """a knit work glove seen from above, fingers pointing along rot (degrees, 0 = up)"""
    a = math.radians(rot)
    def T(u, v): return (x + (u * math.cos(a) - v * math.sin(a)) * s, y + (u * math.sin(a) + v * math.cos(a)) * s)
    P = lambda pts: [T(u, v) for u, v in pts]
    c.shape(P([(-70, 120), (-80, 10), (-60, -50), (60, -50), (82, 10), (70, 120)]), col, 2.4)
    for j, (o, L) in enumerate(((-48, 90), (-16, 112), (16, 108), (46, 86))):
        c.shape(P([(o - 15, -40), (o - 15, -40 - L), (o, -52 - L), (o + 15, -40 - L), (o + 15, -40)]), col, 2.0)
        c.stroke(P([(o, -50), (o, -30 - L)]), 1.0, sh(col, 0.7))
    c.shape(P([(-74, 10), (-130, -30), (-146, -60), (-128, -76), (-88, -40), (-60, -30)]), col, 2.0)
    c.shape(P([(-74, 120), (74, 120), (74, 170), (-74, 170)]), sh(col, 0.85), 2.0, smooth=False)
    for k in range(-6, 7): c.stroke(P([(k * 11, 124), (k * 11, 166)]), 1.0, sh(col, 0.6))

# ---------------------------------------------------------------- the frozen lake, wide (1400 x 2400)
PAL = {
    "dawn": dict(sky=[(34, 52, 104), (112, 104, 160), (226, 150, 150), (252, 196, 128)], trees=(24, 30, 46), snow=(226, 228, 240), snow_d=(170, 176, 206),
                 ice=(40, 50, 78), ice_hi=(220, 160, 160), sun=(255, 214, 140), shanty=(122, 62, 46), win=(255, 170, 80)),
    "dusk": dict(sky=[(22, 30, 52), (52, 66, 96), (96, 112, 140), (134, 146, 168)], trees=(14, 18, 28), snow=(156, 170, 196), snow_d=(104, 118, 150),
                 ice=(22, 30, 48), ice_hi=(110, 126, 160), sun=None, shanty=(80, 46, 40), win=None),
}
HZ = 1000           # horizon (far shore snow line)
SH_X, SH_Y = 930, 1640   # shanty: front-face bottom centre
DOOR = (SH_X - 150, SH_X - 40)    # door x span on the shanty front (left part)
DOOR_TOP = SH_Y - 300

def _pine(c, x, base, h, col, snow=None, r=None):
    w = h * 0.36; n = 6
    c.stroke([(x, base), (x, base - h)], max(2, h / 60), sh(col, 0.8))
    for k in range(n):
        y0 = base - h * (0.1 + 0.85 * k / n); ww = w * (1 - k / (n + 1)); yb = y0 + h * 0.16
        jit = (r.uniform(-0.12, 0.12) if r is not None else 0) * ww
        c.shape([(x - ww + jit, yb), (x - ww * 0.4, yb - h * 0.04), (x, y0 - h * 0.1), (x + ww * 0.4, yb - h * 0.05), (x + ww + jit, yb), (x, yb - h * 0.02)], col, 0, smooth=False)
        if snow is not None:
            c.shape([(x - ww * 0.8 + jit, yb - h * 0.02), (x - ww * 0.3, yb - h * 0.06), (x, y0 - h * 0.07), (x - ww * 0.1, yb - h * 0.04)], snow, 0, smooth=False)

def shanty(c, x, y, pal, door_open=0.0, s=1.0):
    """weathered red-brown plank ice shanty, front face + right side in perspective; (x, y) bottom centre of the front face"""
    col = pal["shanty"]; dk = sh(col, 0.72); W2 = 220 * s; Hh = 380 * s; D = 170 * s
    fl, fr = x - W2, x + W2
    # right side (receding)
    side = [(fr, y), (fr + D, y - 70 * s), (fr + D, y - Hh - 40 * s), (fr, y - Hh)]
    c.shape(side, dk, 2.4 * s, smooth=False)
    for k in range(1, 6): xx = fr + D * k / 6; c.stroke([(xx, y - 70 * s * k / 6), (xx, y - Hh - 40 * s * k / 6)], 1.2 * s, sh(dk, 0.7), smooth=False)
    # front
    c.shape([(fl, y), (fr, y), (fr, y - Hh), (fl, y - Hh)], col, 2.6 * s, smooth=False)
    r = np.random.default_rng(4)
    for k in range(1, 10):
        xx = fl + 2 * W2 * k / 10; c.stroke([(xx, y), (xx, y - Hh)], 1.4 * s, sh(col, 0.66), smooth=False)
    for k in range(26):   # weathering: scuffs and nail heads
        xx = r.uniform(fl + 6, fr - 6); yy = r.uniform(y - Hh + 10, y - 10)
        c.stroke([(xx, yy), (xx + r.uniform(-4, 4), yy + r.uniform(10, 40))], 1.0 * s, sh(col, r.uniform(0.8, 1.2)))
    for xx in np.linspace(fl + 20, fr - 20, 10): c.ell((xx - 3, y - Hh + 30 * s - 3, xx + 3, y - Hh + 30 * s + 3), (60, 50, 44), 0); c.ell((xx - 3, y - 40 * s - 3, xx + 3, y - 40 * s + 3), (60, 50, 44), 0)
    # roof (slanted shed roof) with a snow cap
    c.shape([(fl - 26 * s, y - Hh + 6), (fr + 30 * s, y - Hh - 30 * s), (fr + D + 30 * s, y - Hh - 80 * s), (fl + D - 26 * s, y - Hh - 40 * s)], (60, 58, 62), 2.2 * s, smooth=False)
    c.shape([(fl - 30 * s, y - Hh + 2), (fl - 30 * s, y - Hh - 22 * s), (fl + D * 0.4 - 26 * s, y - Hh - 46 * s), (fr + D * 0.5, y - Hh - 84 * s), (fr + D + 34 * s, y - Hh - 96 * s),
             (fr + D + 34 * s, y - Hh - 76 * s), (fr + 30 * s, y - Hh - 26 * s), (x, y - Hh - 8 * s)], pal["snow"], 2.0 * s)
    # stovepipe
    px = fr + D * 0.5
    c.shape([(px - 14 * s, y - Hh - 70 * s), (px + 14 * s, y - Hh - 74 * s), (px + 14 * s, y - Hh - 200 * s), (px - 14 * s, y - Hh - 196 * s)], (70, 70, 76), 1.6 * s, smooth=False)
    c.shape([(px - 26 * s, y - Hh - 196 * s), (px + 26 * s, y - Hh - 200 * s), (px + 18 * s, y - Hh - 230 * s), (px - 18 * s, y - Hh - 226 * s)], (60, 60, 66), 1.6 * s, smooth=False)
    # window (right part of the front): warm glow at dawn, dark at dusk
    wx0, wx1, wy0, wy1 = x + 50 * s, x + 170 * s, y - Hh + 90 * s, y - Hh + 190 * s
    c.shape([(wx0 - 10, wy0 - 10), (wx1 + 10, wy0 - 10), (wx1 + 10, wy1 + 10), (wx0 - 10, wy1 + 10)], (200, 196, 186), 2.0 * s, smooth=False)
    c.shape([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)], pal["win"] or (24, 28, 38), 1.6 * s, smooth=False)
    c.stroke([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], 3 * s, (200, 196, 186), smooth=False); c.stroke([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], 3 * s, (200, 196, 186), smooth=False)
    # door (left part): plank door with a Z brace; door_open 0..1 swings it outward (left), showing the dark inside
    d0, d1 = x - 150 * s, x - 40 * s; dt = y - 300 * s
    c.shape([(d0, y), (d1, y), (d1, dt), (d0, dt)], (18, 16, 18), 2.0 * s, smooth=False)            # dark doorway
    if door_open > 0.02:
        c.shape([(d0 + 6, y - 6), (d1 - 6, y - 6), (d1 - 6, y - 60 * s), (d0 + 6, y - 60 * s)], (34, 30, 30), 0, smooth=False)   # a sliver of floor
    wd = (d1 - d0) * (1 - 0.8 * door_open); xr = d0 + wd if door_open < 0.5 else d0
    if door_open < 0.5:
        dp = [(d0, y), (d0 + wd, y + 6 * door_open * s), (d0 + wd, dt - 8 * door_open * s), (d0, dt)]
    else:
        wd2 = (d1 - d0) * 0.75 * (door_open - 0.5) * 2 + 10
        dp = [(d0 - wd2, y + 18 * s), (d0, y), (d0, dt), (d0 - wd2, dt - 20 * s)]
    c.shape(dp, sh(col, 1.12), 2.2 * s, smooth=False)
    xs = [p[0] for p in dp]; ys = [p[1] for p in dp]
    for k in range(1, 4):
        xx = min(xs) + (max(xs) - min(xs)) * k / 4; c.stroke([(xx, max(ys) - 4), (xx, min(ys) + 4)], 1.0 * s, sh(col, 0.75), smooth=False)
    c.stroke([(min(xs) + 4, max(ys) - 60 * s), (max(xs) - 4, min(ys) + 60 * s)], 6 * s, sh(col, 0.85), smooth=False)
    c.ell((dp[1][0] - 10 * s if door_open < 0.5 else dp[0][0] + 4 * s, y - 160 * s, dp[1][0] - 2 * s if door_open < 0.5 else dp[0][0] + 12 * s, y - 148 * s), (170, 160, 140), 1.0)
    # snow drifted against the base
    c.shape([(fl - 50 * s, y + 14 * s), (fl - 30 * s, y - 30 * s), (fl + 10 * s, y - 44 * s), (fl + 70 * s, y - 20 * s), (x - 40 * s, y - 12 * s), (x + 60 * s, y - 22 * s),
             (fr - 10 * s, y - 40 * s), (fr + 50 * s, y - 70 * s), (fr + D + 10 * s, y - 104 * s), (fr + D + 50 * s, y - 70 * s), (fr + D + 30 * s, y - 30 * s), (fr + 60 * s, y + 24 * s), (x, y + 30 * s)], pal["snow"], 1.6 * s)

@functools.lru_cache(maxsize=8)
def build_lake(tod="dawn", door_open=0.0, gear=True, ring=False):
    """wide exterior: sky, far spruce shore + truck at the landing, the frozen lake (snow, wind streaks, black clear-ice patches,
    pressure cracks), Dess's shanty in the middle distance, her bucket/auger/hole in front of it"""
    pal = PAL[tod]; Wd, Hd = 1400, 2400
    im = Image.new("RGB", (Wd, Hd)); d = ImageDraw.Draw(im)
    sk = pal["sky"]
    for y in range(0, HZ):
        u = y / HZ; i = min(2, int(u * 3)); v = u * 3 - i
        d.line([(0, y), (Wd, y)], fill=mixc(sk[i], sk[i + 1], v))
    rgb = np.array(im).astype(np.float32)
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    if pal["sun"]:   # the sun just breaking the far shore, haze glow
        g = np.exp(-(((xx - 1040) / 520) ** 2 + ((yy - HZ + 40) / 260) ** 2))[..., None]
        rgb = rgb + g * np.array([70, 40, 10], np.float32) * (yy < HZ)[..., None]
    # soft clouds streaks
    r = np.random.default_rng(2)
    cl = Image.new("L", (Wd, Hd), 0); cd = ImageDraw.Draw(cl)
    for k in range(9):
        y = r.uniform(120, HZ - 250); x = r.uniform(-200, 1200); w = r.uniform(300, 700)
        cd.ellipse((x, y, x + w, y + r.uniform(20, 44)), fill=int(r.uniform(40, 90)))
    cl = np.array(cl.filter(ImageFilter.GaussianBlur(14))).astype(np.float32)[..., None] / 255
    ccol = np.array((252, 186, 170) if tod == "dawn" else (120, 132, 156), np.float32)
    rgb = rgb * (1 - cl * 0.6) + ccol * cl * 0.6
    if pal["sun"]:
        sun = np.exp(-(((xx - 1040) / 70) ** 2 + ((yy - HZ + 18) / 70) ** 2)); rgb += (sun * (yy < HZ - 2))[..., None] * np.array([120, 100, 60], np.float32)
    # lake surface
    snow = np.array(pal["snow"], np.float32); snd = np.array(pal["snow_d"], np.float32)
    k = np.clip((yy - HZ) / (Hd - HZ), 0, 1)[..., None]
    lake = snd * (1 - k) * 0.4 + snow * (0.6 + 0.4 * k)
    lake = lake * (1 - 0.18 * (1 - k))
    if pal["sun"]:  # sunrise tint on the snow, stronger far away
        lake = lake + (1 - k) * np.array([30, 6, -6], np.float32)
    rgb = np.where((yy >= HZ)[..., None], lake, rgb)
    out = np.clip(rgb, 0, 255).astype(np.uint8)
    # canvas for the drawn things
    c = Canvas(Wd, Hd)
    # black clear-ice patches (swept bare by wind), in perspective, with sky-sheen
    def P3(xm, zm): return (700 + xm * 900 / zm, HZ + 420 / zm * 3)
    for (xm, zm, wm, dm) in ((-2.6, 2.2, 1.6, 0.5), (1.2, 4.0, 2.4, 0.8), (-0.7, 1.35, 1.1, 0.18), (3.0, 1.6, 1.3, 0.25), (-3.0, 6.5, 3.0, 1.4), (2.6, 9.0, 3.0, 2.0)):
        pts = []
        for j in range(10):
            a = j / 10 * 2 * math.pi; rr = 1 + 0.25 * math.sin(3 * a + xm)
            pts.append(P3(xm + math.cos(a) * wm * rr, zm + math.sin(a) * dm * rr))
        c.shape(pts, pal["ice"], 0)
        x0, y0 = P3(xm - wm * 0.5, zm); x1, y1 = P3(xm + wm * 0.3, zm - dm * 0.3)
        c.stroke([(x0, y0), (x1, y1)], 2.0, mixc(pal["ice"], pal["ice_hi"], 0.4))
    # pressure crack lines running across
    for (a_, b_) in (((-4, 1.3), (5, 6)), ((-6, 8), (2, 1.1)), ((1, 20), (4, 1.4))):
        pts = [P3(a_[0] + (b_[0] - a_[0]) * u + 0.15 * math.sin(u * 17), a_[1] + (b_[1] - a_[1]) * u) for u in np.linspace(0, 1, 18)]
        c.stroke(pts, 1.6, sh(pal["snow_d"], 0.82))
    # wind streaks in the snow
    for j in range(70):
        zm = r.uniform(1.1, 14); xm = r.uniform(-6, 6); x0, y0 = P3(xm, zm); L = 160 / zm
        c.stroke([(x0 - L, y0), (x0 + L, y0 + r.uniform(-2, 2))], max(1, 3 / zm), sh(pal["snow"], 1.04) if j % 2 else sh(pal["snow_d"], 0.95))
    # far shore: snowy bank + spruce line, a truck at the landing (left)
    c.shape([(0, HZ + 4), (0, HZ - 20), (300, HZ - 34), (700, HZ - 26), (1100, HZ - 36), (1400, HZ - 22), (1400, HZ + 6)], sh(pal["snow"], 0.92), 0)
    rr = np.random.default_rng(9)
    for x in np.arange(-20, 1440, 26):
        h = rr.uniform(90, 200) * (0.8 if 300 < x < 600 else 1.0); _pine(c, x + rr.uniform(-8, 8), HZ - 16, h, pal["trees"], None, rr)
    for x in np.arange(0, 1440, 60):
        h = rr.uniform(160, 260); _pine(c, x + rr.uniform(-20, 20), HZ - 4, h, sh(pal["trees"], 0.8), sh(pal["snow_d"], 0.8), rr)
    # truck at the landing (small, dark red pickup with snow on the roof)
    tx, ty = 250, HZ + 6
    c.shape([(tx - 70, ty), (tx - 70, ty - 30), (tx - 20, ty - 32), (tx - 6, ty - 56), (tx + 34, ty - 56), (tx + 44, ty - 32), (tx + 76, ty - 30), (tx + 76, ty)], (96, 34, 34), 1.4, smooth=False)
    c.shape([(tx - 2, ty - 52), (tx + 30, ty - 52), (tx + 38, ty - 34), (tx - 8, ty - 34)], (150, 170, 196) if tod == "dawn" else (60, 70, 90), 1.0, smooth=False)
    c.shape([(tx - 8, ty - 58), (tx + 36, ty - 58), (tx + 34, ty - 54), (tx - 6, ty - 54)], pal["snow"], 0, smooth=False)
    for wx in (tx - 44, tx + 50): c.ell((wx - 13, ty - 13, wx + 13, ty + 13), (24, 24, 28), 1.0)
    # the shanty
    shanty(c, SH_X, SH_Y, pal, door_open, 0.92)
    lay = K.blend(out, *c.done())
    # gear in front of the shanty: her bucket seat by the hole, the auger stuck in a snowbank, the rod
    if gear:
        g = Canvas(Wd, Hd)
        hx, hy = 560, 1860
        g.ell((hx - 70, hy - 22, hx + 70, hy + 22), (236, 238, 246) if tod == "dawn" else (170, 184, 206), 1.8)    # slush rim
        g.ell((hx - 48, hy - 13, hx + 48, hy + 13), (20, 26, 36), 1.4)                                           # the hole
        if tod == "dawn":
            bucket_side(g, hx + 140, hy + 60, 0.55)
            g.shape([(hx - 250, hy - 40), (hx - 244, hy - 44), (hx - 206, hy - 330), (hx - 212, hy - 326)], (70, 74, 80), 1.4, smooth=False)   # auger shaft
            for k in range(6): yy_ = hy - 60 - k * 26; g.stroke([(hx - 246 + k * 3.4, yy_), (hx - 220 + k * 3.4, yy_ - 10)], 3.0, (130, 136, 144))
            g.shape([(hx - 250, hy - 330), (hx - 170, hy - 340), (hx - 168, hy - 326), (hx - 248, hy - 316)], (200, 60, 40), 1.4, smooth=False)  # red handle
        lay = comp(lay, g.done())
    return X.enrich_set(lay, ao=0.12, tex=0.05)

# ---------------------------------------------------------------- the Underice (seen from above, through the ice)
UI_SKIN = (214, 224, 230); UI_SHD = (146, 166, 188); UI_LINE = (30, 40, 62); LANTERN = (255, 240, 190)

def frost_fern(c, x, y, ang, L, depth, w, col, r):
    """one frost fern: a curved spine with alternating side branches that branch again (recursive)"""
    pts = [(x, y)]; a = ang
    for k in range(8):
        a += r.uniform(-0.12, 0.12); px, py = pts[-1]; pts.append((px + math.cos(a) * L / 8, py + math.sin(a) * L / 8))
    c.stroke(pts, w, col)
    if depth <= 0: return
    for k in range(1, 8):
        px, py = pts[k]; sa = math.atan2(pts[k][1] - pts[k - 1][1], pts[k][0] - pts[k - 1][0])
        for side in (1, -1):
            if r.random() < 0.8:
                frost_fern(c, px, py, sa + side * r.uniform(0.5, 0.85), L * r.uniform(0.22, 0.36) * (1 - k / 10), depth - 1, max(0.9, w * 0.55), col, r)

def ui_head(c, cx, cy, s=1.0, mouth=0.0, eyes=1.0, rot=0.0):
    """the face: long and gaunt, drowned-white with cold blue shading and veins, no brows, no nose (two slits), deep sockets with
    two lantern-bright eyes, and a smile far too wide, lips parted on small pale teeth (mouth 0..1 opens it on the inhale)"""
    a = math.radians(rot)
    def T(x, y): return (cx + (x * math.cos(a) - y * math.sin(a)) * s, cy + (x * math.sin(a) + y * math.cos(a)) * s)
    P = lambda pts: [T(x, y) for x, y in pts]
    head = [(0, -262), (70, -246), (114, -196), (128, -110), (116, -40), (124, 30), (118, 100), (92, 176), (54, 244), (0, 280), (-54, 244), (-92, 176), (-118, 100), (-124, 30), (-116, -40), (-128, -110), (-114, -196), (-70, -246)]
    c.shape(P(head), UI_SKIN, 2.6 * s, line=UI_LINE)
    c.shape(P([(76, -210), (112, -120), (104, -40), (114, 40), (100, 130), (64, 216), (30, 254), (64, 150), (82, 40), (74, -60), (86, -140)]), UI_SHD, 0)   # shade side
    for sx in (-1, 1):
        c.shape(P([(sx * 112, -40), (sx * 92, -8), (sx * 70, 60), (sx * 96, 130), (sx * 118, 90)]), sh(UI_SHD, 0.92), 0)      # hollow cheeks
        c.stroke(P([(sx * 60, 20), (sx * 92, 60), (sx * 100, 120)]), 1.4 * s, sh(UI_SHD, 0.8))
        c.stroke(P([(sx * 96, -170), (sx * 70, -120), (sx * 84, -70), (sx * 60, -20)]), 1.0 * s, (120, 150, 190))          # faint blue veins
        c.stroke(P([(sx * 70, -120), (sx * 40, -150)]), 0.9 * s, (120, 150, 190))
        # deep sockets
        ox = sx * 56
        c.shape(P([(ox - 44, -30), (ox - 32, -70), (ox, -82), (ox + 32, -70), (ox + 44, -30), (ox + 28, 6), (ox, 14), (ox - 28, 6)]), (112, 128, 154), 0)
        c.shape(P([(ox - 34, -32), (ox - 22, -60), (ox, -66), (ox + 22, -60), (ox + 34, -32), (ox + 20, -6), (ox, 0), (ox - 20, -6)]), (40, 48, 70), 0)
        if eyes > 0:
            ex, ey = T(sx * 56, -33); rr = 21 * s
            c.ell((ex - rr, ey - rr, ex + rr, ey + rr), mixc((60, 70, 90), (240, 170, 70), eyes), 0)
            c.ell((ex - rr * 0.74, ey - rr * 0.74, ex + rr * 0.74, ey + rr * 0.74), mixc((70, 80, 100), (255, 214, 120), eyes), 0)
            c.ell((ex - rr * 0.42, ey - rr * 0.42, ex + rr * 0.42, ey + rr * 0.42), mixc((80, 90, 110), LANTERN, eyes), 0)
            c.ell((ex - rr * 0.16, ey - rr * 0.5, ex + rr * 0.16, ey + rr * 0.5), mixc((90, 90, 110), (255, 255, 250), eyes), 0)   # the "wick"
        else:
            c.stroke(P([(sx * 50 - 30, -34), (sx * 50, -28), (sx * 50 + 30, -34)]), 2.4 * s, UI_LINE)
    c.stroke(P([(-9, 44), (-13, 76)]), 2.0 * s, (70, 84, 110)); c.stroke(P([(9, 44), (13, 76)]), 2.0 * s, (70, 84, 110))   # two slits, no nose
    # the smile: corners pulled far up the cheeks, thin dark lips parted on rows of small translucent teeth
    o = 22 + 120 * mouth
    upper = [(-122, 56), (-98, 98), (-52, 124), (0, 130), (52, 124), (98, 98), (122, 56)]
    lower = [(122, 56), (100, 114 + o * 0.5), (56, 140 + o), (0, 146 + o), (-56, 140 + o), (-100, 114 + o * 0.5), (-122, 56)]
    c.shape(P(upper + lower[1:-1]), (10, 14, 24), 2.4 * s, line=UI_LINE)
    tr = np.random.default_rng(21)
    for k in range(-8, 9):
        if tr.random() < 0.25: continue                     # gaps: some teeth missing
        x0 = k * 12.5 + tr.uniform(-3, 3); yt = 130 - (k * k) * 0.55; L_ = tr.uniform(10, 22) + 6 * mouth
        c.shape(P([(x0 - 3.5, yt - 2), (x0 + 3.5, yt - 2), (x0 + tr.uniform(-2, 2), yt + L_)]), (196, 210, 220), 0, smooth=False)
        yb = 146 + o - (k * k) * 0.65; L_ = tr.uniform(8, 18) + 6 * mouth
        if tr.random() < 0.8: c.shape(P([(x0 - 3, yb + 2), (x0 + 3, yb + 2), (x0 + tr.uniform(-2, 2), yb - L_)]), (170, 186, 200), 0, smooth=False)
    for sx in (-1, 1): c.stroke(P([(sx * 122, 70), (sx * 128, 50), (sx * 124, 30)]), 1.6 * s, sh(UI_SHD, 0.8))   # smile creases
    c.stroke(P([(-70, 170 + o), (0, 182 + o), (70, 170 + o)]), 1.2 * s, UI_SHD)

def ui_hand(c, x, y, s=1.0, rot=0.0, tap=0.0, spread=1.0):
    """long flat hand pressed to the ice from below: narrow palm, four very long jointed fingers + thumb. tap lifts finger 2"""
    a = math.radians(rot)
    def T(u, v): return (x + (u * math.cos(a) - v * math.sin(a)) * s, y + (u * math.sin(a) + v * math.cos(a)) * s)
    P = lambda pts: [T(u, v) for u, v in pts]
    c.shape(P([(-46, 60), (-54, -10), (-40, -70), (40, -70), (54, -10), (46, 60), (24, 120), (-24, 120)]), UI_SKIN, 2.0 * s, line=UI_LINE)
    for j, (o, L) in enumerate(((-36, 250), (-12, 300), (12, 290), (36, 230))):
        lift = tap if j == 1 else 0.0
        Lf = L * (1 - 0.45 * lift); ang = (j - 1.5) * 0.12 * spread
        pts = [(o, -66)]
        for k in range(1, 4):
            pts.append((o + math.sin(ang) * Lf * k / 3, -66 - math.cos(ang) * Lf * k / 3))
        col = sh(UI_SKIN, 1 - 0.25 * lift)
        for k in range(3):
            (u0, v0), (u1, v1) = pts[k], pts[k + 1]; w0 = 11 - k * 1.6; w1 = 10 - k * 2
            c.shape(P([(u0 - w0, v0), (u1 - w1, v1), (u1, v1 - 6), (u1 + w1, v1), (u0 + w0, v0)]), col, 1.6 * s, line=UI_LINE)
        for k in (1, 2): c.ell(tuple(np.tile(np.array(T(*pts[k])), 2) + np.array([-10, -8, 10, 8]) * s), sh(col, 0.92), 1.2 * s, line=UI_LINE)   # knuckles
        tx, ty = T(*pts[3]); c.ell((tx - 6 * s, ty - 8 * s, tx + 6 * s, ty + 4 * s), (176, 196, 214), 0)                                           # pale nail
    c.shape(P([(-50, 20), (-110, -40), (-150, -90), (-140, -104), (-96, -70), (-48, -40)]), UI_SKIN, 1.8 * s, line=UI_LINE)

@functools.lru_cache(maxsize=4)
def _ferns(seed=1, ferns=1.0):
    """frost-fern hair spreading out across the underside of the ice (cached: it is thousands of strokes)"""
    Wd, Hd = 1400, 2400; hx, hy = 700, 760; r = np.random.default_rng(seed); f = Canvas(Wd, Hd)
    for k in range(44):
        a = -math.pi + 2 * math.pi * k / 44 + r.uniform(-0.05, 0.05)
        if 0.7 < a < 2.45: continue        # not over the body
        x0, y0 = hx + math.cos(a) * 100, hy + math.sin(a) * 240 * (0.8 if math.sin(a) < 0 else 0.4)
        frost_fern(f, x0, y0, a, r.uniform(340, 640) * ferns, 3, 5.0, (232, 246, 255), r)
    return f.done()

@functools.lru_cache(maxsize=10)
def underice(press=0.0, tap=0.0, reach=1.0, mouth=0.0, eyes=1.0, seed=1, ferns=1.0):
    """the Underice seen from above: (rgb, mask, glow). 1400 x 2400 canvas, head centre at (700, 760); body trails down into the dark"""
    Wd, Hd = 1400, 2400; hx, hy = 700, 760; r = np.random.default_rng(seed)
    frgb, fm = _ferns(seed, ferns)
    c = Canvas(Wd, Hd)
    # narrow shoulders and the top of a thin body, fading fast into the dark water
    c.shape([(hx - 44, hy + 250), (hx - 120, hy + 330), (hx - 190, hy + 380), (hx - 180, hy + 760), (hx, hy + 820), (hx + 180, hy + 760), (hx + 190, hy + 380), (hx + 120, hy + 330), (hx + 44, hy + 250)], UI_SKIN, 2.2, line=UI_LINE)
    c.shape([(hx + 70, hy + 380), (hx + 180, hy + 400), (hx + 170, hy + 760), (hx + 60, hy + 800), (hx + 100, hy + 600)], UI_SHD, 0)
    for sx in (-1, 1):
        c.stroke([(hx + sx * 30, hy + 350), (hx + sx * 110, hy + 372), (hx + sx * 170, hy + 384)], 1.6, UI_SHD)       # collarbones
        for k in range(4): yy = hy + 460 + k * 64; c.stroke([(hx + sx * 24, yy), (hx + sx * 90, yy + 18), (hx + sx * 150, yy + 44)], 1.3, UI_SHD)
    # arms bent up beside the head, long hands flat on the ice either side of the face (pressed to it like a window)
    for sx in (-1, 1):
        sh_ = (hx + sx * 176, hy + 400); el = (hx + sx * (330 + 30 * reach), hy + 230); wr = (hx + sx * (250 + 20 * reach), hy - 60 - 60 * reach)
        for (p0, p1, w0, w1) in ((sh_, el, 38, 30), (el, wr, 30, 22)):
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
            c.shape([(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1), (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)], UI_SKIN, 2.0, smooth=False, line=UI_LINE)
            q = -sx
            c.shape([(p0[0] + q * nx * w0 * 0.2, p0[1] + q * ny * w0 * 0.2), (p1[0] + q * nx * w1 * 0.2, p1[1] + q * ny * w1 * 0.2), (p1[0] + q * nx * w1 * 0.9, p1[1] + q * ny * w1 * 0.9), (p0[0] + q * nx * w0 * 0.9, p0[1] + q * ny * w0 * 0.9)], UI_SHD, 0, smooth=False)
            mx_, my_ = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2; c.stroke([(mx_ - q * nx * w0 * 0.3, my_ - q * ny * w0 * 0.3), (mx_ + (p1[0] - p0[0]) * 0.2, my_ + (p1[1] - p0[1]) * 0.2)], 1.0, (120, 150, 190))   # a vein
        c.ell((el[0] - 30, el[1] - 30, el[0] + 30, el[1] + 30), UI_SKIN, 1.6, line=UI_LINE)
        ui_hand(c, wr[0], wr[1], 0.95, sx * 18, tap if sx > 0 else 0.0)
    ui_head(c, hx, hy, 1.0 + 0.04 * press, mouth, eyes)
    rgb, m = c.done()
    rgb = K.blend(frgb, rgb, m); m = np.maximum(m, fm * 0.9)
    # the light it gives off: lantern eyes + a cold blue glow from the skin and the frost
    g = np.zeros((Hd, Wd), np.float32)
    for sx in (-1, 1): cv2.circle(g, (int(hx + sx * 56), int(hy - 33)), 14, 1.0, -1)
    glow_e = cv2.GaussianBlur(g, (0, 0), 20) * 2.4 * eyes
    glow_b = cv2.GaussianBlur(cv2.resize(np.maximum(m, fm), (Wd // 4, Hd // 4)), (0, 0), 14); glow_b = cv2.resize(glow_b, (Wd, Hd))
    glow = np.stack([glow_b * 26 + glow_e * 255, glow_b * 60 + glow_e * 220, glow_b * 100 + glow_e * 130], 2)
    # fade the lower body into the dark water
    yy = np.arange(Hd, dtype=np.float32)[:, None]; fade_ = np.clip(1 - (yy - (hy + 380)) / 420, 0.0, 1)
    return rgb, (m * fade_).astype(np.float32), (glow * fade_[..., None]).astype(np.float16)

def under_composite(base, spr, x, y, sc, depth, alpha=1.0):
    """put a (rgb, mask, glow) sprite UNDER the ice onto base (float32 HxWx3). (x, y) = where its head centre lands; depth 0..1"""
    rgb, m, glow = spr; Hd, Wd = base.shape[:2]
    M = np.float32([[sc, 0, x - 700 * sc], [0, sc, y - 760 * sc]])
    sig = 1.0 + 16 * depth ** 1.2
    r2 = cv2.warpAffine(rgb, M, (Wd, Hd)).astype(np.float32); m2 = cv2.warpAffine(m, M, (Wd, Hd))
    Mq = M.copy(); Mq[:, :] *= 0.25; g2 = cv2.warpAffine(glow.astype(np.float32), Mq, (Wd // 4, Hd // 4))      # the glow is soft: work at 1/4 size
    g2 = cv2.resize(cv2.GaussianBlur(g2, (0, 0), (sig * 1.5 + 6) / 4), (Wd, Hd))
    if sig > 3:
        q = 2 if sig < 8 else 4
        r2 = cv2.resize(cv2.GaussianBlur(cv2.resize(r2, (Wd // q, Hd // q), interpolation=cv2.INTER_AREA), (0, 0), sig / q), (Wd, Hd))
        m2 = cv2.resize(cv2.GaussianBlur(cv2.resize(m2, (Wd // q, Hd // q), interpolation=cv2.INTER_AREA), (0, 0), sig / q), (Wd, Hd))
    else:
        r2 = cv2.GaussianBlur(r2, (0, 0), sig); m2 = cv2.GaussianBlur(m2, (0, 0), sig)
    water = np.array((14, 30, 52), np.float32)
    tint = (1 - 0.82 * depth); r2 = r2 * tint + water * (1 - tint); r2 = r2 * np.array((0.9, 0.96, 1.02), np.float32)
    a = (m2 * alpha * (1 - 0.35 * depth))[..., None]
    out = base * (1 - a) + r2 * a
    out += g2 * (0.45 * (1 - 0.5 * depth)) * alpha
    return out

# ---------------------------------------------------------------- black clear ice from above (1400 x 2400)
HOLE = (700, 1180); HOLE_R = 150
@functools.lru_cache(maxsize=4)
def ice_base(tod="dawn", seed=3):
    """what's under the clear ice: black-blue water depth with faint pale planes and fractures deep inside the ice"""
    Wd, Hd = 1400, 2400; r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    top = np.array((26, 40, 66) if tod == "dawn" else (16, 26, 44), np.float32); bot = np.array((8, 14, 26), np.float32)
    n = cv2.resize(r.random((14, 8)).astype(np.float32), (Wd, Hd), interpolation=cv2.INTER_CUBIC)
    k = np.clip(0.5 + 0.6 * (n - 0.5), 0, 1)[..., None]
    out = top * (1 - k) + bot * k
    pl = Image.new("L", (Wd, Hd), 0); d = ImageDraw.Draw(pl)
    for j in range(16):   # deep internal fracture planes
        x0, y0 = r.uniform(0, Wd), r.uniform(0, Hd); a = r.uniform(0, 3.14); L = r.uniform(200, 700)
        d.line([(x0, y0), (x0 + math.cos(a) * L, y0 + math.sin(a) * L)], fill=int(r.uniform(30, 70)), width=int(r.uniform(2, 6)))
    pl = np.array(pl.filter(ImageFilter.GaussianBlur(5))).astype(np.float32)[..., None] / 255
    sky = np.array((200, 160, 170) if tod == "dawn" else (110, 126, 156), np.float32)
    out = out * (1 - pl * 0.4) + sky * pl * 0.4
    # sky sheen on the surface: a broad soft reflection band
    sheen = np.exp(-(((xx * 0.6 + yy * 0.3) - 900) / 500) ** 2)[..., None] * (0.14 if tod == "dawn" else 0.08)
    return (out * (1 - sheen) + sky * sheen).astype(np.float32)

def _bubbles(c, r, n, region, col):
    x0, y0, x1, y1 = region
    for k in range(n):   # frozen methane bubbles: little stacks of flat white discs, larger near the top of each stack
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); m = int(r.integers(1, 5)); rr = r.uniform(8, 30)
        for j in range(m):
            q = rr * (1 - j * 0.2); yy = y + j * rr * 0.5; xx = x + j * r.uniform(-4, 4)
            c.ell((xx - q, yy - q * 0.7, xx + q, yy + q * 0.7), col + (int(r.uniform(50, 110)),), 1.0, (255, 255, 255, 150))
            c.ell((xx - q * 0.5, yy - q * 0.5, xx + q * 0.1, yy - q * 0.1), (255, 255, 255, 160), 0)

def _crack(c, r, x, y, a, L, w, col):
    pts = [(x, y)]
    for k in range(10):
        a += r.uniform(-0.25, 0.25); px, py = pts[-1]; pts.append((px + math.cos(a) * L / 10, py + math.sin(a) * L / 10))
    c.stroke(pts, w, col)
    c.stroke([(p[0] + 3, p[1] + 2) for p in pts], w * 0.6, (255, 255, 255, 90))
    return pts

@functools.lru_cache(maxsize=24)
def ice_top(tod="dawn", hole=True, frozen=0.0, slack=0.0, ring=0.0, boots=False, seed=3, rod=True, ringscar=False, hole_xy=HOLE, water_a=255):
    """the ice surface details as an overlay (rgb, mask): bubbles, cracks, frost, snow along the edges, the hole + line.
    frozen 0..1 skins the hole over; ring 0..1 opens the circular crack around her; boots = her boots + bucket in frame"""
    Wd, Hd = 1400, 2400; r = np.random.default_rng(seed); c = Canvas(Wd, Hd)
    snow = PAL[tod]["snow"]; sd = PAL[tod]["snow_d"]
    # snow dust and drifts at the edges of the bare ice
    _bubbles(c, r, 16, (60, 80, Wd - 60, Hd - 80), (236, 242, 250))
    for k in range(5):
        _crack(c, r, r.uniform(0, Wd), r.uniform(0, Hd), r.uniform(0, 6.28), r.uniform(400, 900), 2.2, (226, 236, 250, 200))
    hx, hy = hole_xy
    if hole:
        rr = HOLE_R
        rim = []   # churned slush + auger shavings thrown out round the hole: one ragged mound
        for k in range(48):
            a = k / 48 * 6.28; d = rr + 50 + 12 * math.sin(5 * a + 1) + r.uniform(-8, 14); rim.append((hx + math.cos(a) * d, hy + math.sin(a) * d))
        c.shape(rim, (228, 234, 244, 255), 2.0, line=(150, 162, 184, 255))
        for k in range(18):
            a = r.uniform(0, 6.28); d = rr + r.uniform(20, 90); x, y = hx + math.cos(a) * d, hy + math.sin(a) * d
            c.stroke([(x, y), (x + math.cos(a + 1.4) * 26, y + math.sin(a + 1.4) * 26)], 2.0, (170, 182, 204, 255))
        c.ell((hx - rr - 14, hy - rr - 14, hx + rr + 14, hy + rr + 14), (186, 198, 218, 255), 2.4, (120, 130, 150, 255))
        c.ell((hx - rr, hy - rr, hx + rr, hy + rr), (6, 12, 22, water_a), 2.0, (60, 70, 90, 255))       # open black water
        c.ell((hx - rr * 0.8, hy - rr * 0.9, hx + rr * 0.3, hy - rr * 0.2), (40, 56, 80, 120), 0)  # sky glint on the water
        if frozen > 0:   # a skin of new ice over it: gray-white with fine needle crystals, the line frozen in
            c.ell((hx - rr, hy - rr, hx + rr, hy + rr), (170, 186, 206, int(240 * frozen)), 0)
            for k in range(int(40 * frozen)):
                a = r.uniform(0, 6.28); q = r.uniform(0.2, 0.95) * rr; x, y = hx + math.cos(a) * q, hy + math.sin(a) * q
                b = r.uniform(0, 6.28); L = r.uniform(20, 60)
                c.stroke([(x, y), (x + math.cos(b) * L, y + math.sin(b) * L)], 1.6, (236, 244, 255, int(220 * frozen)))
        if rod:   # her line: from the top-right (the jig rod) down into the hole; slack = it loops loose on the ice
            sx_, sy_ = 1400, 520
            if slack < 0.5: c.stroke([(sx_, sy_), (hx + 60, hy - 40), (hx + 6, hy)], 2.0, (240, 240, 236, 255))
            else: c.stroke([(sx_, sy_), (1060, 760), (900, 900), (840, 1000), (900, 1060), (820, 1100), (hx + 20, hy + 4)], 2.0, (240, 240, 236, 255))
            c.ell((hx + 40, hy - 30, hx + 64, hy - 6), (230, 70, 40, 255), 1.2)   # little orange bobber
    if ringscar:   # Part 2: the ring cut through the ice, frozen over again smooth as glass
        R0 = 470; c.ell((hx - R0, hy - R0, hx + R0, hy + R0), None, 10, (210, 226, 244, 220)); c.ell((hx - R0 + 14, hy - R0 + 14, hx + R0 - 14, hy + R0 - 14), None, 3, (255, 255, 255, 150))
    rgb, m = c.done()
    # soft wind-blown snow drifts at the edges of the bare ice (blurred, irregular)
    sm = Image.new("L", (Wd, Hd), 0); d = ImageDraw.Draw(sm)
    for k in range(14):
        side = k % 4; t_ = r.uniform(0, 1)
        x, y = [(t_ * Wd, r.uniform(-80, 60)), (t_ * Wd, Hd - r.uniform(-80, 80)), (r.uniform(-80, 60), t_ * Hd), (Wd - r.uniform(-80, 60), t_ * Hd)][side]
        pts = [(x + math.cos(j / 24 * 6.28) * r.uniform(150, 220), y + math.sin(j / 24 * 6.28) * r.uniform(70, 110)) for j in range(24)]
        d.polygon(pts, fill=int(r.uniform(90, 170)))
    for k in range(40):
        x, y = r.uniform(0, Wd), r.uniform(0, Hd); L = r.uniform(30, 160); d.line([(x, y), (x + L, y + L * 0.3)], fill=int(r.uniform(40, 110)), width=int(r.uniform(3, 10)))
    sm = np.array(sm.filter(ImageFilter.GaussianBlur(26))).astype(np.float32) / 255
    under = sm * (1 - m)
    rgb = K.blend(rgb, np.full_like(rgb, snow), under); m = np.maximum(m, sm)
    return rgb, m

@functools.lru_cache(maxsize=12)
def ring_crack(k, cx=700, cy=1350, R0=520, seed=5):
    """the circular crack opening round her: (rgb, mask, light) overlay; k 0..1 = how much of the ring has split"""
    Wd, Hd = 1400, 2400; r = np.random.default_rng(seed); c = Canvas(Wd, Hd); g = np.zeros((Hd, Wd), np.float32)
    n = 90; pts = []
    for i in range(int(n * k) + 1):
        a = -math.pi / 2 + 2 * math.pi * i / n; rr = R0 * (1 + 0.03 * math.sin(7 * a) + r.uniform(-0.015, 0.015))
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    if len(pts) > 1:
        c.stroke(pts, 9, (250, 252, 255, 255)); c.stroke(pts, 3, (120, 190, 255, 255))
        cv2.polylines(g, [np.int32(pts)], False, 1.0, 26)
        for i in range(0, len(pts), 6):   # little radial splinters off the ring
            x, y = pts[i]; a = math.atan2(y - cy, x - cx) + r.uniform(-0.3, 0.3); L = r.uniform(30, 120) * (1 if i % 12 else -1)
            c.stroke([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], 2.6, (230, 244, 255, 230))
    rgb, m = c.done(); g = cv2.GaussianBlur(g, (0, 0), 30) * 2.2
    return rgb, m, g

def ice_view(tod="dawn", ui=None, ui_xy=(700, 760), ui_sc=1.0, depth=0.5, top=None, ring=None, boots=False, extra=None, glow_all=0.0):
    """compose: water base -> the Underice under the ice -> surface overlay -> optional ring light -> her boots / bucket"""
    base = ice_base(tod).copy()
    if ui is not None: base = under_composite(base, ui, ui_xy[0], ui_xy[1], ui_sc, depth)
    if glow_all: base += glow_all * np.array((40, 90, 140), np.float32)
    out = np.clip(base, 0, 255).astype(np.uint8)
    if top is not None: out = comp(out, top)
    if ring is not None:
        rgb, m, g = ring; o = out.astype(np.float32) + g[..., None] * np.array((90, 170, 255), np.float32)
        out = K.blend(np.clip(o, 0, 255).astype(np.uint8), rgb, m)
    if boots:
        c = Canvas(1400, 2400); bucket_top(c, 960, 1420, 105); boots_top(c, 640, 1560, 0.95); out = comp(out, c.done())
    if extra is not None: out = comp(out, extra)
    return out

# ---------------------------------------------------------------- inside the shanty (1400 x 2400): plank wall, frosted window, Walt's photo, lantern
@functools.lru_cache(maxsize=2)
def walt_photo():
    """a real drawn portrait of Walt (the old ball cap, gray beard, grin) holding up a fish, printed photo with a white border"""
    spr = R.person(WALT, "idle", "open", "smile", (0.2, 0.0), "raised")
    bg = np.zeros((1400, 1000, 3), np.uint8); yy = np.arange(1400)[:, None]
    bg[:] = np.where(yy < 700, np.array((150, 176, 200)), np.array((214, 220, 226)))[:, None, :].astype(np.uint8) if False else 0
    sky = np.linspace(0, 1, 1400)[:, None, None]
    bg = (np.array((126, 156, 196)) * (1 - sky) + np.array((228, 230, 236)) * sky).astype(np.uint8).repeat(1000, 1)
    c = Canvas(1000, 1400)
    for x in range(0, 1000, 70): _pine(c, x + 20, 760, 240, (40, 56, 60), None, None)
    c.shape([(0, 760), (1000, 740), (1000, 1400), (0, 1400)], (230, 232, 238), 0, smooth=False)
    bg = comp(bg, c.done()); bg = K.blend(bg, spr[0], spr[1])
    f = Canvas(1000, 1400)   # the fish he's holding up (a walleye: olive back, gold flank, white belly, spiny dorsal)
    fx, fy = 690, 1000
    f.shape([(fx - 210, fy), (fx - 150, fy - 52), (fx, fy - 70), (fx + 150, fy - 40), (fx + 210, fy - 6), (fx + 150, fy + 34), (fx, fy + 50), (fx - 150, fy + 40)], (170, 150, 70), 2.4)
    f.shape([(fx - 190, fy - 6), (fx - 140, fy - 46), (fx, fy - 64), (fx + 140, fy - 36), (fx + 190, fy - 10), (fx, fy - 20)], (96, 100, 52), 0)
    f.shape([(fx - 150, fy + 20), (fx, fy + 44), (fx + 140, fy + 26), (fx, fy + 30)], (232, 228, 210), 0)
    f.shape([(fx - 210, fy), (fx - 290, fy - 60), (fx - 270, fy), (fx - 290, fy + 60)], (150, 130, 60), 2.0)
    f.shape([(fx - 60, fy - 66), (fx - 20, fy - 120), (fx + 60, fy - 100), (fx + 80, fy - 56)], (110, 110, 60), 1.6)
    f.ell((fx + 150, fy - 24, fx + 174, fy), (240, 220, 140), 1.6); f.ell((fx + 158, fy - 18, fx + 168, fy - 8), (20, 20, 20), 0)
    f.stroke([(fx + 120, fy - 40), (fx + 104, fy), (fx + 120, fy + 30)], 1.6, (90, 80, 40))
    bg = comp(bg, f.done())
    for sx in (1,):   # his hand under the fish
        hc = Canvas(1000, 1400); hc.shape([(fx - 30, fy + 30), (fx + 40, fy + 26), (fx + 50, fy + 90), (fx - 40, fy + 96)], WALT.skin, 2.0); bg = comp(bg, hc.done())
    ph = cv2.resize(bg[150:1250], (460, 506))
    ph = (ph.astype(np.float32) * np.array((1.06, 0.98, 0.84)) + 10).clip(0, 255).astype(np.uint8)   # warm, faded print
    out = np.full((620, 520, 3), (238, 232, 218), np.uint8); out[30:536, 30:490] = ph
    im = Image.fromarray(out); d = ImageDraw.Draw(im); d.text((260, 578), "Walt - Feb, 40th winter", font=ImageFont.truetype(F_SANS, 26), fill=(70, 60, 80), anchor="mm")
    return np.array(im)

@functools.lru_cache(maxsize=2)
def build_shanty_in(tod="dawn"):
    Wd, Hd = 1400, 2400; c = Canvas(Wd, Hd); r = np.random.default_rng(6)
    wood = (118, 92, 70) if tod == "dawn" else (70, 60, 56)
    for k in range(0, Wd, 140):   # vertical planks with grain and knots
        col = sh(wood, r.uniform(0.86, 1.08)); _rect(c, k, 0, k + 140, Hd, col, 1.6)
        for j in range(8):
            x = k + r.uniform(8, 132); c.stroke([(x, 0), (x + r.uniform(-10, 10), Hd / 2), (x + r.uniform(-8, 8), Hd)], r.uniform(0.8, 1.8), sh(col, 0.84))
        for j in range(2):
            x, y = k + r.uniform(30, 110), r.uniform(100, Hd - 100); c.ell((x - 12, y - 26, x + 12, y + 26), sh(col, 0.7), 1.2, sh(col, 0.5))
        for y in (160, 1180, 2200): c.ell((k + 64, y - 5, k + 76, y + 5), (60, 56, 54), 0)
    # window (frosted panes, the sunrise outside)
    wx0, wy0, wx1, wy1 = 120, 380, 560, 840
    _rect(c, wx0 - 26, wy0 - 26, wx1 + 26, wy1 + 26, (206, 198, 182), 2.4)
    _rect(c, wx0, wy0, wx1, wy1, (250, 186, 140) if tod == "dawn" else (90, 104, 130), 2.0)
    c.stroke([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], 10, (206, 198, 182), smooth=False); c.stroke([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], 10, (206, 198, 182), smooth=False)
    for k in range(10): frost_fern(c, wx0 + r.uniform(0, 440), wy1 - r.uniform(0, 60), -math.pi / 2 + r.uniform(-0.6, 0.6), r.uniform(80, 170), 2, 2.0, (250, 250, 255), r)
    # rod rack with two short jig rods, a hanging lantern, a thermos on a shelf
    _rect(c, 820, 300, 1340, 340, sh(wood, 0.7), 2.0)
    for k, col in enumerate(((40, 40, 46), (170, 40, 40))):
        x = 900 + k * 220; c.stroke([(x, 320), (x + 300, 280)], 6, col); c.ell((x - 30, 300, x + 30, 346), (180, 180, 186), 2.0)
    c.stroke([(1110, 0), (1110, 980)], 3, (60, 56, 54))
    c.shape([(1060, 980), (1160, 980), (1176, 1060), (1150, 1200), (1070, 1200), (1044, 1060)], (255, 214, 140) if tod == "dawn" else (60, 60, 70), 2.4)
    for x in (1060, 1160): c.stroke([(x, 980), (x + (16 if x > 1100 else -16), 1060), (x + (10 if x > 1100 else -10), 1200)], 5, (40, 40, 44))
    _rect(c, 1040, 1200, 1180, 1230, (40, 40, 44), 1.6); _rect(c, 1050, 950, 1170, 980, (40, 40, 44), 1.6)
    _rect(c, 0, 1460, 520, 1490, sh(wood, 0.7), 2.0)
    c.shape([(180, 1460), (180, 1250), (200, 1230), (260, 1230), (280, 1250), (280, 1460)], (40, 90, 70), 2.2, smooth=False); _rect(c, 186, 1200, 274, 1232, (180, 180, 186), 1.8)
    rgb, _ = c.done()
    ph = walt_photo(); ph_s = cv2.resize(ph, (360, 430)); px, py = 760, 520
    rgb[py:py + 430, px:px + 360] = ph_s
    tp = Canvas(Wd, Hd); tp.shape([(px + 150, py - 20), (px + 220, py - 14), (px + 216, py + 26), (px + 146, py + 20)], (230, 220, 170), 0, smooth=False); rgb = comp(rgb, tp.done())
    out = X.enrich_set(rgb, ao=0.2, tex=0.06).astype(np.float32)
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    if tod == "dawn":
        out += np.exp(-(((xx - 1110) / 380) ** 2 + ((yy - 1090) / 500) ** 2))[..., None] * np.array((80, 50, 10), np.float32)    # lantern light
        out += np.exp(-(((xx - 340) / 420) ** 2 + ((yy - 610) / 420) ** 2))[..., None] * np.array((70, 30, 30), np.float32)     # window light
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- phone close-up: the text to Theo
def phone_shot(msg_lines, header="Theo", time_s="6:52 AM", tod="dawn"):
    bg = cv2.GaussianBlur(build_shanty_in(tod), (0, 0), 18)
    c = Canvas(1400, 2400); x0, y0, x1, y1 = 360, 640, 1040, 1960
    c.shape([(x0, y0 + 60), (x0 + 60, y0), (x1 - 60, y0), (x1, y0 + 60), (x1, y1 - 60), (x1 - 60, y1), (x0 + 60, y1), (x0, y1 - 60)], (24, 24, 28), 3.0, smooth=False)
    rgb = comp(bg, c.done())
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 + 24, y0 + 24, x1 - 24, y1 - 24), 40, fill=(244, 244, 246))
    d.rectangle((x0 + 24, y0 + 64, x1 - 24, y0 + 190), fill=(232, 232, 236))
    d.text(((x0 + x1) / 2, y0 + 40), time_s, font=ImageFont.truetype(F_SANS_B, 30), fill=(40, 40, 44), anchor="mm")
    d.ellipse(((x0 + x1) / 2 - 40, y0 + 80, (x0 + x1) / 2 + 40, y0 + 160), fill=(120, 160, 120)); d.text(((x0 + x1) / 2, y0 + 121), header[0], font=ImageFont.truetype(F_SANS_B, 40), fill=(255, 255, 255), anchor="mm")
    d.text(((x0 + x1) / 2, y0 + 176), header, font=ImageFont.truetype(F_SANS, 24), fill=(60, 60, 66), anchor="mm")
    y = y0 + 260
    fnt = ImageFont.truetype(F_SANS, 52)
    for who, txt in msg_lines:
        w = max(d.textlength(t, font=fnt) for t in txt.split("\n")); hgt = 70 * len(txt.split("\n")) + 34
        if who == "me": bx1 = x1 - 50; bx0 = bx1 - w - 50; col, tc = (52, 120, 246), (255, 255, 255)
        else: bx0 = x0 + 50; bx1 = bx0 + w + 50; col, tc = (226, 226, 232), (20, 20, 24)
        d.rounded_rectangle((bx0, y, bx1, y + hgt), 30, fill=col); d.multiline_text((bx0 + 25, y + 16), txt, font=fnt, fill=tc, spacing=16)
        y += hgt + 26
    rgb = np.array(im)
    g = Canvas(1400, 2400); glove_top(g, 560, 2190, 1.5, 12, (58, 52, 56)); rgb = comp(rgb, g.done())   # her knit glove holding it
    return rgb

# ---------------------------------------------------------------- from below: looking up through the water at the hole
@functools.lru_cache(maxsize=8)
def from_below(tod="dawn", who=None, ferns=0.0):
    """the underside of the ice as a ceiling, light shafts, the hole a bright disc of sky; who = (bust sprite name) peering down"""
    Wd, Hd = 1400, 2400; yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    top = np.array((70, 110, 150) if tod == "dawn" else (40, 60, 90), np.float32); bot = np.array((4, 10, 20), np.float32)
    k = np.clip(yy / Hd, 0, 1)[..., None] ** 0.7; out = top * (1 - k) + bot * k
    hx, hy, hr = 700, 520, 330
    # the hole: sky through the water, seen from below
    sky = np.array((250, 196, 170) if tod == "dawn" else (120, 140, 170), np.float32)
    dh = np.sqrt((xx - hx) ** 2 + ((yy - hy) * 2.4) ** 2)
    hole = np.clip((hr - dh) / 10, 0, 1)[..., None]
    out = out * (1 - hole) + sky * hole
    # light shafts falling from the hole
    rays = np.zeros((Hd, Wd), np.float32); r = np.random.default_rng(2)
    for j in range(9):
        a = r.uniform(-0.35, 0.35); w = r.uniform(30, 80); x0 = hx + r.uniform(-hr, hr) * 0.7
        pts = np.array([[x0 - w / 3, hy], [x0 + w / 3, hy], [x0 + w + math.sin(a) * 2200, hy + 2200], [x0 - w + math.sin(a) * 2200, hy + 2200]], np.int32)
        cv2.fillPoly(rays, [pts], r.uniform(0.3, 0.7))
    rays = cv2.GaussianBlur(rays, (0, 0), 24) * np.clip(1 - (yy - hy) / 1800, 0, 1)
    out += rays[..., None] * np.array((60, 80, 90), np.float32)
    out = np.clip(out, 0, 255).astype(np.uint8)
    if who is not None:   # a face peering down into the hole, blurred and wobbling through the water
        spr = {"dess": dess_bust("idle", "down", "closed", (0.0, 0.8), "worried"), "theo": theo_bust("flash", "down", "open", (0.0, 0.8), "worried")}[who]
        lay = out.copy(); X.put_actor(lay, spr, hx - 500 * 0.62, hy - 400 * 0.62 - 10, 0.62, shadow=0)
        sil = cv2.GaussianBlur(lay, (0, 0), 3).astype(np.float32) * np.array((0.6, 0.7, 0.85), np.float32)
        out = (out * (1 - hole) + sil * hole).astype(np.uint8)
    c = Canvas(Wd, Hd)   # the rough underside of the ice: frost and bubbles hanging from the ceiling
    for j in range(60):
        x = r.uniform(0, Wd); y = r.uniform(0, 160) + 40 * math.sin(x / 200); rr = r.uniform(20, 70)
        c.ell((x - rr, y - rr * 0.3, x + rr, y + rr * 0.3), (180, 210, 230, int(r.uniform(20, 60))), 0)
    c.ell((hx - hr - 30, hy - hr / 2.4 - 14, hx + hr + 30, hy + hr / 2.4 + 14), None, 8, (200, 226, 240, 200))
    out = comp(out, c.done())
    return out

def backdrop(lay, sigma=6):
    return cv2.GaussianBlur(lay, (0, 0), sigma)

def grim_sprite(name="grim-peek-edge.png", h=220, tint=(0.62, 0.52, 0.5)):
    im = Image.open(f"../shared/mascot/{name}").convert("RGBA"); w = int(im.width * h / im.height)
    a = np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    rgb = np.clip(a[..., :3] * np.array(tint, np.float32), 0, 255).astype(np.uint8); m = a[..., 3] / 255
    return rgb, m

def paste_sprite(dst, spr, x, y, alpha=1.0):
    rgb, m = spr[:2]; h, w = m.shape; H_, W_ = dst.shape[:2]; x, y = int(x), int(y)
    a0, b0, a1, b1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if a1 <= a0 or b1 <= b0: return dst
    dst[b0:b1, a0:a1] = K.blend(dst[b0:b1, a0:a1], rgb[b0 - y:b1 - y, a0 - x:a1 - x], m[b0 - y:b1 - y, a0 - x:a1 - x] * alpha)
    return dst
