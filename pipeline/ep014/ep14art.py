"""Ep 14 - UNDER THE ICE, PART 2: reuses Part 1's cast, lake, shanty and the Underice (ep13art.py, copied from pipeline/ep013),
adds the blue-hour versions, the kept ones under the ice (drowned_over), the frozen cap, the knock ripples and the
final scare frame where the Underice breaks the surface for the first time (underice_burst)."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import toonkit as K, toonfx as X, realtoon as R
from ep13art import *
import ep13art as A
from rt2 import Canvas, sh

# ---------------------------------------------------------------- the kept ones: a realtoon bust turned into one of the lake's
KEPT_SKIN = (204, 218, 226)
def drowned_over(spr, skin, hair=None, eyes=1.0, seed=3, frost=1.0):
    """pale blue-white drowned skin, deep sockets with lantern eyes, frost ferns growing out of the hair (sprite 1000 x 1400, head 500,400)"""
    rgb, m = spr; f = rgb.astype(np.float32)
    near = A._near_col(rgb, m, skin, 0.07, 40)
    lum = f.sum(2) / (sum(skin) + 1)
    pale = np.clip(np.array(KEPT_SKIN, np.float32)[None, None] * np.clip(lum, 0.6, 1.25)[..., None], 0, 255)
    f = np.where(near[..., None], pale, f)
    f = f * 0.78 + np.array((30, 46, 70), np.float32) * 0.22 * m[..., None]            # everything washed cold
    rgb = f.astype(np.uint8)
    c = Canvas(rgb.shape[1], rgb.shape[0]); r = np.random.default_rng(seed)
    if frost > 0:   # frost spreading out of the hair
        for k in range(16):
            a = -math.pi + math.pi * k / 15 + r.uniform(-0.08, 0.08)
            A.frost_fern(c, 500 + math.cos(a) * 130, 400 + math.sin(a) * 200, a, r.uniform(160, 300) * frost, 2, 3.0, (232, 246, 255), r)
    for sx in (-1, 1):
        ex, ey = 500 + sx * 52, 394
        c.ell((ex - 40, ey - 30, ex + 40, ey + 30), (60, 74, 100), 0)
        c.ell((ex - 22, ey - 22, ex + 22, ey + 22), mixc((60, 70, 90), (240, 170, 70), eyes), 0)
        c.ell((ex - 15, ey - 15, ex + 15, ey + 15), mixc((70, 80, 100), (255, 214, 120), eyes), 0)
        c.ell((ex - 8, ey - 8, ex + 8, ey + 8), mixc((80, 90, 110), (255, 248, 220), eyes), 0)
    ov = c.done(); rgb, m = A.over((rgb, m), ov)
    g = np.zeros(m.shape, np.float32)
    for sx in (-1, 1): cv2.circle(g, (500 + sx * 52, 394), 14, 1.0, -1)
    ge = cv2.GaussianBlur(g, (0, 0), 18) * 2.4 * eyes
    gb = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (250, 350)), (0, 0), 10), (1000, 1400))
    glow = np.stack([gb * 22 + ge * 255, gb * 50 + ge * 220, gb * 90 + ge * 130], 2).astype(np.float16)
    return rgb, m, glow

def _pad(spr3):
    """place a 1000x1400 kept-one sprite into the 1400x2400 frame the Underice uses (head centre -> 700, 760)"""
    rgb, m, g = spr3; R_ = np.zeros((2400, 1400, 3), np.uint8); M_ = np.zeros((2400, 1400), np.float32); G_ = np.zeros((2400, 1400, 3), np.float16)
    y0, x0 = 360, 200; R_[y0:y0 + 1400, x0:x0 + 1000] = rgb; M_[y0:y0 + 1400, x0:x0 + 1000] = m; G_[y0:y0 + 1400, x0:x0 + 1000] = g
    yy = np.arange(2400, dtype=np.float32)[:, None]; fd = np.clip(1 - (yy - 1300) / 300, 0, 1)
    return R_, M_ * fd, G_

@functools.lru_cache(maxsize=4)
def kept_dess(eyes=1.0):
    """Dess under the water: no cap (it's frozen to the ice up top), gray natural hair, glasses on their cord, smiling"""
    spr = A.glasses_cord(A.natural_hair(A.buffalo(R.person(A.DESS, "idle", "open", "smile", (0.0, 0.0), "raised"))))
    return _pad(drowned_over(spr, A.DESS.skin, eyes=eyes))
@functools.lru_cache(maxsize=2)
def kept_walt():
    return _pad(drowned_over(R.person(A.WALT, "idle", "open", "smile", (0.0, 0.0), "raised"), A.WALT.skin, seed=4))
@functools.lru_cache(maxsize=2)
def kept_theo():
    return _pad(drowned_over(A.theo_bust("idle", "wide", "closed", (0.0, 0.0), "worried"), A.THEO.skin, seed=5, eyes=0.8))
STRANGERS = [R.Look(female=f, skin=A.ST[s], hair=A.HC[h], hair_style=hs, top=tc, top_style=ts, build=b, age=ag)
             for f, s, h, hs, tc, ts, b, ag in ((True, "fair", "blonde", "long", (90, 70, 110), "sweater", "average", 34), (False, "olive", "black", "short", (70, 70, 74), "coat", "heavy", 50),
                                                (True, "dark", "black", "bun", (130, 60, 50), "coat", "curvy", 44), (False, "light", "auburn", "messy", (60, 90, 120), "hoodie", "slim", 16),
                                                (False, "brown", "gray", "short", (100, 80, 60), "jacket", "buff", 61), (True, "porcelain", "white", "bob", (60, 100, 90), "coat", "slim", 80))]
@functools.lru_cache(maxsize=6)
def kept_stranger(i):
    st = STRANGERS[i]; return _pad(drowned_over(R.person(st, "idle", "open", "smile", (0.0, 0.0), "raised"), st.skin, seed=10 + i))

# ---------------------------------------------------------------- Part 2 props on the ice
def cap_top(c, x, y, s=1.0):
    """her mustard knit cap seen from above, frozen flat to the ice: ribbed cuff ring, knit dome, pompom; frost crusted on it"""
    col = A.CAP_Y
    c.ell((x - 130 * s, y - 112 * s, x + 130 * s, y + 112 * s), sh(col, 0.9), 2.4 * s)
    for k in range(36):
        a = k / 36 * 6.28; c.stroke([(x + math.cos(a) * 96 * s, y + math.sin(a) * 82 * s), (x + math.cos(a) * 126 * s, y + math.sin(a) * 108 * s)], 1.4 * s, sh(col, 0.68))
    c.ell((x - 96 * s, y - 82 * s, x + 96 * s, y + 82 * s), col, 2.0 * s)
    for k in range(12):
        a = k / 12 * 6.28; c.stroke([(x + math.cos(a) * 20 * s, y + math.sin(a) * 18 * s), (x + math.cos(a) * 92 * s, y + math.sin(a) * 78 * s)], 1.2 * s, sh(col, 0.78))
    r = np.random.default_rng(2)
    c.ell((x - 44 * s, y - 40 * s, x + 44 * s, y + 40 * s), sh(col, 1.04), 2.0 * s)
    for k in range(30):
        a = r.uniform(0, 6.28); rr = r.uniform(4, 38) * s; px, py = x + math.cos(a) * rr, y + math.sin(a) * rr
        c.stroke([(px, py), (px + math.cos(a) * 7, py + math.sin(a) * 7)], 1.3, sh(col, r.uniform(0.7, 1.15)))
    for k in range(26):   # frost crust
        a = r.uniform(0, 6.28); rr = r.uniform(30, 130) * s; px, py = x + math.cos(a) * rr, y + math.sin(a) * rr * 0.86
        c.stroke([(px, py), (px + r.uniform(-14, 14), py + r.uniform(-14, 14))], 1.6, (236, 244, 255, 220))

def ripples(k, x=A.HOLE[0], y=A.HOLE[1], rr=A.HOLE_R):
    """rings spreading on the black water of the hole (one set per knock); k = list of ages in seconds"""
    c = Canvas(1400, 2400)
    for age in k:
        if 0 <= age < 1.2:
            for j in range(3):
                q = (age * 140 + j * 30) % rr
                al = int(200 * (1 - age / 1.2) * (1 - q / rr))
                if al > 4: c.ell((x - q, y - q, x + q, y + q), None, 3, (170, 200, 230, al))
    return c.done()

@functools.lru_cache(maxsize=8)
def top2(kind):
    if kind == "bucket": return A.ice_top("dusk", hole=False, seed=7)
    if kind == "ring": return A.ice_top("dusk", hole=False, ringscar=True, seed=7)
    if kind == "hole": return A.ice_top("dusk", hole=True, rod=False, seed=8, water_a=150)
    if kind == "bare": return A.ice_top("dusk", hole=False, seed=9)

@functools.lru_cache(maxsize=2)
def props_layer(kind):
    c = Canvas(1400, 2400)
    if kind in ("bucket", "ring"):
        A.bucket_top(c, 420, 900, 110, tipped=True)
    rgb, m = c.done()
    cap = A.knit_cap((np.zeros((1400, 1000, 3), np.uint8), np.zeros((1400, 1000), np.float32)))     # her cap, lying flat, frozen in
    cr, cm = cap[0][60:400, 300:700], cap[1][60:400, 300:700]
    M = cv2.getRotationMatrix2D((200, 170), 28, 0.9); cr = cv2.warpAffine(cr, M, (400, 340)); cm = cv2.warpAffine(cm, M, (400, 340))
    x0, y0 = 760, 1380; rgb[y0:y0 + 340, x0:x0 + 400] = K.blend(rgb[y0:y0 + 340, x0:x0 + 400], cr, cm); m[y0:y0 + 340, x0:x0 + 400] = np.maximum(m[y0:y0 + 340, x0:x0 + 400], cm)
    f = Canvas(1400, 2400); r = np.random.default_rng(3)
    for k in range(40):   # frost crusted over the cap and welding it to the ice
        x, y = x0 + r.uniform(40, 360), y0 + r.uniform(40, 300); f.stroke([(x, y), (x + r.uniform(-18, 18), y + r.uniform(-18, 18))], 1.8, (236, 244, 255, 230))
    return A.over((rgb, m), f.done())

def burst_frame(k=1.0, t=0.0):
    """THE final scare: the Underice breaking the surface of the hole for the first time, frost hair spiking up, mouth wide on a
    huge inhale, long fingers clawing over the ice at the camera; water exploding round it. k 0..1 = how far up it is"""
    Wd, Hd = 1400, 2400; yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    bg = np.array((20, 28, 44), np.float32) * (1 - yy / Hd * 0.6)[..., None]
    out = np.repeat(bg, 1, 0).astype(np.uint8)
    c = Canvas(Wd, Hd); r = np.random.default_rng(4)
    # the ice in front (foreground rim of the hole), seen low from where Theo knelt
    c.shape([(-50, 1800), (300, 1660), (700, 1620), (1100, 1660), (1450, 1800), (1450, 2450), (-50, 2450)], (150, 168, 196), 2.6)
    c.shape([(-50, 1800), (300, 1660), (700, 1620), (1100, 1660), (1450, 1800), (1450, 1860), (700, 1700), (-50, 1860)], (214, 228, 244), 2.0)
    out = A.comp(out, c.done())
    hy = lerp(1900, 900, ease(k)); s = 2.3
    f = Canvas(Wd, Hd)   # stiff frost hair spiking up and out (wet hair freezing the instant it hits the air)
    for j in range(30):
        a = -math.pi + math.pi * j / 29 + r.uniform(-0.05, 0.05)
        A.frost_fern(f, 700 + math.cos(a) * 200, hy + math.sin(a) * 420, a, r.uniform(380, 700), 2, 6.0, (232, 246, 255), r)
    out = A.comp(out, f.done())
    c = Canvas(Wd, Hd)
    c.shape([(700 - 250, hy + 500), (700 - 470, hy + 760), (700 - 520, 2000), (700 + 520, 2000), (700 + 470, hy + 760), (700 + 250, hy + 500)], A.UI_SKIN, 3.0, line=A.UI_LINE)   # shoulders
    c.shape([(700 + 160, hy + 600), (700 + 470, hy + 780), (700 + 500, 2000), (700 + 260, 2000)], A.UI_SHD, 0)
    A.ui_head(c, 700, hy, s, 1.0, 1.0)
    out = A.comp(out, c.done())
    # water exploding up round it: sheets and drops, lit cold blue
    w = Canvas(Wd, Hd)
    for j in range(40):
        x0 = r.uniform(150, 1250); top_ = r.uniform(300, 1500); wd = r.uniform(10, 40)
        w.shape([(x0 - wd, 1720), (x0 + r.uniform(-60, 60), top_), (x0 + wd, 1720)], (200, 226, 250, int(r.uniform(60, 150))), 0)
    for j in range(140):
        x0, y0 = r.uniform(0, Wd), r.uniform(200, 1700); q = r.uniform(4, 16); w.ell((x0 - q, y0 - q * 1.3, x0 + q, y0 + q * 1.3), (226, 240, 255, int(r.uniform(120, 230))), 0)
    out = A.comp(out, w.done())
    # long hands clawing over the ice edge toward the camera, in front of everything
    hc = Canvas(Wd, Hd)
    for sx in (-1, 1): A.ui_hand(hc, 700 + sx * 420, 1880, 1.7, 180 - sx * 25, 0.0, 1.3)
    out = A.comp(out, hc.done())
    g = np.zeros((Hd, Wd), np.float32)
    for sx in (-1, 1): cv2.circle(g, (int(700 + sx * 56 * s), int(hy - 33 * s)), int(14 * s), 1.0, -1)
    g = cv2.GaussianBlur(g, (0, 0), 30) * 2.4
    o = out.astype(np.float32) + g[..., None] * np.array((255, 220, 130), np.float32)
    return np.clip(o, 0, 255).astype(np.uint8)

def lerp(a, b, t): return a + (b - a) * t
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
