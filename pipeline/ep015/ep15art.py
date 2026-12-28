"""Ep 15 - FACING THE ROAD: cast, sets and the Husker (official realtoon style, vertical Short, CANDLEGRIM).
Palette: dawn peach + lavender sky over a sage-green garden and a butter-yellow clapboard house; warm kitchen;
blue-black night street; dusty roadside farm stand at noon; the buyer's slate-blue house (loop).

NEW CREATURE (copy into shared/entities.py): the Husker
  husker(look, cardigan, seed)  - a scarecrow built from bundled dried corn husks tied with twine at the neck, waist and
                                  wrists, long drooping husk arms ending in thin split-husk fingers, set on a gray post with a
                                  cross-bar; its head is a long warty dried bottle-gourd (ochre/olive) whose narrow neck vanishes
                                  into the husk collar, two round carved eye holes rimmed with stuck seeds and a split crack of a
                                  mouth with seed teeth; husk tufts for hair. `look` (dx, dy) turns the carved face toward a
                                  window. With `cardigan=True` it wears the victim's yellow cardigan. It never moves on screen:
                                  between mornings only the head turns, then it steps off its stake one hole at a time.
  husker_face(look, fog)        - the big close-up head; husker_glass() - the scare frame, face pressed against the kitchen glass."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, lowbody as LB
from rt2 import Canvas, sh

ST, HC = R.SKIN_TONES, R.HAIR_COLORS
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_HAND = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBoldItalic.ttf"

def comp(dst, layer): rgb, m = layer; return K.blend(dst, rgb, m)
def _rect(c, x0, y0, x1, y1, col, lw=2.0):
    c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, lw, smooth=False)
def paste_sprite(dst, spr, x, y, alpha=1.0):
    rgb, m = spr; h, w = m.shape; H_, W_ = dst.shape[:2]; x, y = int(x), int(y)
    a0, b0, a1, b1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if a1 <= a0 or b1 <= b0: return dst
    dst[b0:b1, a0:a1] = K.blend(dst[b0:b1, a0:a1], rgb[b0 - y:b1 - y, a0 - x:a1 - x], m[b0 - y:b1 - y, a0 - x:a1 - x] * alpha)
    return dst
def scale_spr(spr, sc):
    rgb, m = spr; h, w = m.shape; nw, nh = max(2, int(w * sc)), max(2, int(h * sc))
    it = cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR
    return cv2.resize(rgb, (nw, nh), interpolation=it), cv2.resize(m, (nw, nh), interpolation=it)
def rot_spr(spr, deg):
    rgb, m = spr; h, w = m.shape; M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0)
    c, s = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * s + w * c), int(h * c + w * s)
    M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(rgb, M, (nw, nh)), cv2.warpAffine(m, M, (nw, nh))
def light_pool(img, cx, cy, rx, ry, base=0.5, gain=0.6, col=(30, 20, 0)):
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    p = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))[..., None]
    return np.clip(img.astype(np.float32) * (base + gain * p) + p * np.array(col, np.float32), 0, 255).astype(np.uint8)
@functools.lru_cache(maxsize=4)
def grim_sprite(name="grim-peek-post.png", h=220, tint=(0.62, 0.52, 0.5)):
    im = Image.open(f"../shared/mascot/{name}").convert("RGBA"); w = int(im.width * h / im.height)
    a = np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    return np.clip(a[..., :3] * np.array(tint, np.float32), 0, 255).astype(np.uint8), a[..., 3] / 255

# ---------------------------------------------------------------- cast
CARDI = (226, 184, 62); TEAL = (40, 112, 116)
# June, 34: East Asian, light skin, curvy, black hair in a low bun with soft bangs, mustard-yellow cardigan over a teal top
JUNE = R.Look(female=True, skin=ST["light"], hair=HC["black"], hair_style="bun", top=CARDI, top_style="jacket", top2=TEAL,
              build="curvy", age=34, iris=(40, 28, 22), lips=(176, 86, 90), hip_k=1.05)
JUNE_LEGS = LB.Legs((70, 84, 110), (120, 90, 64), "jeans", sole=(80, 60, 44), shoe_kind="boot")
# the buyer, 66: deep brown skin, heavy build, white beard, gray hair, olive work jacket
BUYER = R.Look(female=False, skin=ST["deep_brown"], hair=HC["gray"], hair_style="short", top=(92, 98, 62), top_style="jacket",
               top2=(196, 186, 160), build="heavy", age=66, iris=(36, 24, 18), beard=(214, 212, 206))
BUYER_LEGS = LB.Legs((52, 56, 70), (60, 44, 34), "pants", sole=(50, 40, 34), shoe_kind="boot")

# ---------------------------------------------------------------- the Husker
HUSK = (214, 190, 130); HUSK_D = (168, 140, 86); HUSK_L = (236, 220, 170); TWINE = (120, 86, 52)
GOURD = (176, 156, 84); GOURD_D = (128, 112, 58); SEED = (236, 226, 196); POST = (108, 104, 98)

def _husk_bundle(c, pts_l, pts_r, n, seed, col=HUSK):
    """a bundle of husk strips between a left edge polyline and a right edge polyline (same length)"""
    r = np.random.default_rng(seed)
    poly = list(pts_l) + list(reversed(pts_r)); c.shape(poly, col, 2.4)
    for k in range(n):
        u = (k + 0.5) / n; line = [(a[0] + (b[0] - a[0]) * u + r.uniform(-4, 4), a[1] + (b[1] - a[1]) * u) for a, b in zip(pts_l, pts_r)]
        c.stroke(line, 1.3, HUSK_D if k % 2 else HUSK_L)

def _gourd_head(c, cx, cy, s, look, mouth=1.0, fog=0.0, seed=3):
    """bottle gourd: round bulb (the face) on a long neck going down; look=(dx,dy) slides the carved features"""
    dx, dy = look
    r = np.random.default_rng(seed)
    c.shape([(cx - 70 * s, cy + 150 * s), (cx - 60 * s, cy + 260 * s), (cx + 60 * s, cy + 260 * s), (cx + 70 * s, cy + 150 * s)], GOURD_D, 2.4)   # neck
    bulb = [(cx + math.cos(a) * (150 + 8 * math.sin(a * 5)) * s, cy + math.sin(a) * (175 + 6 * math.cos(a * 3)) * s) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    c.shape(bulb, GOURD, 2.8)
    c.stroke([(cx + 128 * s, cy - 90 * s), (cx + 146 * s, cy), (cx + 128 * s, cy + 100 * s)], 14 * s, sh(GOURD, 0.82))   # soft shade on the right edge
    for k in range(26):   # warts
        a = r.uniform(0, 2 * math.pi); d = r.uniform(0.2, 0.9); x = cx + math.cos(a) * 140 * d * s; y = cy + math.sin(a) * 160 * d * s
        rr = r.uniform(5, 11) * s; c.ell((x - rr, y - rr, x + rr, y + rr), sh(GOURD, 0.9 + r.uniform(0, 0.25)), 1.0)
    for k in range(4): c.stroke([(cx + (-120 + k * 80) * s, cy - 165 * s + abs(k - 1.5) * 20 * s), (cx + (-110 + k * 75) * s + dx * 20 * s, cy + 150 * s)], 1.2, GOURD_D)
    fx, fy = cx + dx * 70 * s, cy + dy * 55 * s; sq = 1 - 0.45 * abs(dx)
    for side in (-1, 1):   # carved eyes, ringed with stuck seeds
        ex = fx + side * 58 * s * sq; ey = fy - 30 * s; er = 30 * s
        c.ell((ex - er * sq * 1.1, ey - er, ex + er * sq * 1.1, ey + er), (14, 10, 8), 2.0)
        pr = 5 * s; c.ell((ex + dx * 8 * s - pr, ey - pr, ex + dx * 8 * s + pr, ey + pr), (250, 236, 200), 0)   # a pinprick of light deep in each hole
        for j in range(9):
            a = j / 9 * 2 * math.pi; sx = ex + math.cos(a) * er * sq * 1.25; sy = ey + math.sin(a) * er * 1.25
            c.shape([(sx - 5 * s, sy), (sx, sy - 8 * s), (sx + 5 * s, sy), (sx, sy + 8 * s)], SEED, 1.0)
    # split crack mouth with seed teeth
    mw = 92 * s * sq; my = fy + 70 * s; mh = 26 * s * mouth
    pts = [(fx - mw, my), (fx - mw * 0.5, my + mh * 0.6), (fx, my + mh), (fx + mw * 0.5, my + mh * 0.6), (fx + mw, my - 4 * s), (fx + mw * 0.4, my - mh * 0.3), (fx - mw * 0.4, my - mh * 0.3)]
    c.shape(pts, (16, 10, 8), 2.0)
    for j in range(8):
        tx = fx - mw * 0.8 + j * mw * 0.23; c.shape([(tx - 7 * s, my - mh * 0.25), (tx + 7 * s, my - mh * 0.25), (tx, my + mh * 0.45)], SEED, 1.0)
    for k in range(9):   # husk tufts on top
        a = -math.pi / 2 + (k - 4) * 0.22; x0 = cx + math.cos(a) * 100 * s; y0 = cy - 150 * s
        c.shape([(x0 - 10 * s, y0), (x0 + math.cos(a) * 110 * s, y0 + math.sin(a) * 120 * s - 30 * s), (x0 + 12 * s, y0)], HUSK if k % 2 else HUSK_L, 1.6)

@functools.lru_cache(maxsize=24)
def husker(look=(0.0, 0.0), cardigan=False, post=True, seed=1):
    """full scarecrow on its post; sprite 900 x 1500; the post's foot at (450, 1480); head centre (450, 300)"""
    c = Canvas(900, 1500)
    if post:
        c.shape([(436, 520), (464, 520), (468, 1480), (432, 1480)], POST, 2.2, smooth=False)
        c.shape([(110, 620), (790, 610), (790, 640), (110, 650)], POST, 2.0, smooth=False)
    # arms: long drooping husk bundles, then thin split fingers
    for side in (-1, 1):
        sx = 450 + side * 110
        L_ = [(sx, 600), (450 + side * 260, 640), (450 + side * 330, 760), (450 + side * 345, 900)]
        Rr = [(sx, 690), (450 + side * 220, 720), (450 + side * 285, 800), (450 + side * 300, 910)]
        _husk_bundle(c, L_, Rr, 5, seed + side)
        c.stroke([(450 + side * 300, 880), (450 + side * 346, 880)], 6, TWINE)
        for j in range(4):   # fingers
            bx = 450 + side * (302 + j * 14); c.shape([(bx - 5, 905), (bx + side * 10 + 4, 905 + 120 + j * 14), (bx + side * 6, 1050 + j * 16), (bx + 6, 905)], HUSK_L, 1.6)
    # torso: husks bundled, tied at the waist, skirt of loose husks below
    _husk_bundle(c, [(330, 580), (300, 760), (350, 940)], [(570, 580), (600, 760), (550, 940)], 9, seed + 5)
    c.stroke([(345, 940), (555, 940)], 7, TWINE)
    r = np.random.default_rng(seed)
    for k in range(13):
        x0 = 350 + k * 16; c.shape([(x0, 935), (x0 + r.uniform(-40, 40), 1180 + r.uniform(-40, 60)), (x0 + 18, 935)], HUSK if k % 2 else HUSK_D, 1.4)
    if cardigan:   # June's yellow cardigan buttoned wrong over the husks, sleeves hanging
        c.shape([(300, 580), (600, 580), (630, 960), (270, 960)], CARDI, 2.4)
        c.shape([(440, 600), (460, 600), (470, 960), (430, 960)], sh(CARDI, 0.82), 1.4, smooth=False)
        for j in range(5): c.ell((455, 650 + j * 60, 471, 666 + j * 60), (240, 230, 200), 1.0)
        for side in (-1, 1): c.shape([(450 + side * 150, 590), (450 + side * 280, 640), (450 + side * 300, 820), (450 + side * 230, 830), (450 + side * 160, 700)], CARDI, 2.0)
    c.stroke([(380, 575), (520, 575)], 8, TWINE)                    # tied at the neck
    _gourd_head(c, 450, 300, 1.0, look, seed=seed + 2)
    if cardigan:   # her bun's hair clip stuck in the husk tufts
        c.shape([(510, 150), (580, 130), (586, 150), (516, 170)], (200, 60, 80), 1.4)
    return c.done()

@functools.lru_cache(maxsize=8)
def husker_face(look=(0.0, 0.0), bg=(150, 168, 130), cardigan=False):
    """1400 x 2400 close-up: head and shoulders against the garden (blurred)"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = bg
    img = (img.astype(np.float32) * np.linspace(1.15, 0.7, 2400)[:, None, None]).clip(0, 255).astype(np.uint8)
    spr = scale_spr(husker(look, cardigan, True, 7), 2.6)
    paste_sprite(img, spr, 700 - 450 * 2.6, 1150 - 300 * 2.6)
    return img

# ---------------------------------------------------------------- the yard (side view: house behind, tomato beds in front)
WIN = {"kitchen": (600, 1260, 800, 1500), "door": (850, 1240, 970, 1700), "living": (1030, 1250, 1320, 1500),
       "spare": (600, 760, 800, 990), "bedroom": (1030, 760, 1320, 990)}
LOOK = {"kitchen": (0.55, 0.1), "living": (0.95, 0.15), "spare": (0.6, -0.55), "bedroom": (0.9, -0.75), "road": (-0.15, 0.1)}
SC_X, SC_FOOT = 330, 2080
def _sky(c, top, bot):
    for k in range(40):
        u = k / 40; col = tuple(int(a + (b - a) * u) for a, b in zip(top, bot)); _rect(c, 0, k * 60, 1400, k * 60 + 62, col, 0)

def _house(c, wall, trim, roof, lit=None, night=False):
    c.shape([(520, 640), (960, 330), (1400, 560), (1400, 1720), (520, 1720)], wall, 2.6, smooth=False)
    c.shape([(480, 660), (960, 300), (1420, 560), (1420, 600), (960, 350), (520, 700)], roof, 2.4, smooth=False)
    for y in range(700, 1720, 34): c.stroke([(522, y), (1398, y)], 1.0, sh(wall, 0.9))
    for k, (x0, y0, x1, y1) in WIN.items():
        if k == "door":
            _rect(c, x0, y0, x1, y1, (110, 70, 52), 2.4); _rect(c, x0 + 20, y0 + 30, x1 - 20, y0 + 190, (150, 170, 180), 1.4)
            c.ell((x1 - 34, 1470, x1 - 16, 1488), (210, 180, 90), 1.2); continue
        _rect(c, x0 - 14, y0 - 14, x1 + 14, y1 + 14, trim, 2.0)
        glass = (250, 214, 140) if (lit and k in lit) else ((40, 50, 74) if night else (120, 146, 170))
        _rect(c, x0, y0, x1, y1, glass, 2.0)
        c.stroke([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], 5, trim); c.stroke([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], 5, trim)
        if not night: c.shape([(x0 + 10, y0 + 10), (x0 + 60, y0 + 10), (x0 + 10, y0 + 70)], (190, 210, 224), 0, smooth=False)
        _rect(c, x0 - 22, y1 + 14, x1 + 22, y1 + 34, trim, 1.8)
    c.shape([(830, 1700), (990, 1700), (1010, 1740), (810, 1740)], (150, 140, 130), 2.0, smooth=False)   # back step

def _tomatoes(c, x, y, s, seed):
    r = np.random.default_rng(seed)
    c.shape([(x - 4 * s, y - 330 * s), (x + 4 * s, y - 330 * s), (x + 4 * s, y), (x - 4 * s, y)], (130, 100, 64), 1.4, smooth=False)
    for k in range(14):
        lx = x + r.uniform(-90, 90) * s; ly = y - r.uniform(20, 320) * s; sz = r.uniform(26, 44) * s
        c.shape([(lx - sz, ly), (lx - sz * 0.3, ly - sz * 0.7), (lx + sz, ly - sz * 0.2), (lx + sz * 0.4, ly + sz * 0.5)], (70 + r.integers(0, 30), 120 + r.integers(0, 30), 64), 1.2)
    for k in range(6):
        tx = x + r.uniform(-70, 70) * s; ty = y - r.uniform(60, 280) * s; tr = r.uniform(14, 22) * s
        c.ell((tx - tr, ty - tr, tx + tr, ty + tr), (200, 56 + r.integers(0, 40), 40), 1.4)

@functools.lru_cache(maxsize=24)
def build_yard(look="kitchen", holes=0, empty=False, night=False, cardigan=False, blue=False, lit=None, post=True):
    c = Canvas(1400, 2400)
    if night: _sky(c, (8, 12, 30), (30, 40, 70))
    else: _sky(c, (176, 170, 214), (250, 196, 160))
    c.shape([(0, 1400), (300, 1300), (600, 1380), (1000, 1290), (1400, 1360), (1400, 1720), (0, 1720)], (110, 130, 110) if not night else (30, 40, 50), 0)   # far hills
    for k in range(9): c.shape([(k * 70 - 20, 1720), (k * 70, 1440 - (k % 3) * 40), (k * 70 + 20, 1720)], (90, 112, 84) if not night else (24, 32, 40), 1.2)  # pines left
    wall = (120, 140, 168) if blue else (236, 214, 138)
    if night: wall = sh(wall, 0.45)
    _house(c, wall, (240, 236, 226) if not night else (110, 110, 120), (120, 70, 60) if not blue else (60, 62, 74), lit, night)
    c.shape([(0, 1700), (1400, 1700), (1400, 2410), (0, 2410)], (104, 128, 84) if not night else (28, 38, 34), 0, smooth=False)   # lawn
    c.shape([(0, 1820), (1400, 1780), (1400, 2410), (0, 2410)], (92, 66, 48) if not night else (30, 24, 22), 2.0, smooth=False)    # tilled bed
    for k in range(10): c.stroke([(0, 1880 + k * 56), (1400, 1850 + k * 60)], 1.2, (78, 56, 40) if not night else (24, 20, 18))
    # fence on the left
    for k in range(6): _rect(c, k * 60, 1560, k * 60 + 40, 1740, (220, 214, 200) if not night else (70, 70, 74), 1.6)
    c.stroke([(0, 1610), (360, 1610)], 8, (200, 194, 180) if not night else (60, 60, 64))
    for (x, y, s, sd) in ((620, 2000, 0.9, 1), (820, 2050, 1.0, 2), (1060, 2010, 0.95, 3), (1280, 2080, 1.05, 4), (90, 2150, 1.05, 5)): _tomatoes(c, x, y, s, sd)
    if holes:   # holes in a straight line from the stake toward the back door
        for k in range(holes):
            u = (k + 1) / 5.0; hx = SC_X + 160 + (900 - SC_X - 160) * u; hy = SC_FOOT + 10 + (1745 - SC_FOOT - 10) * u; rr = 30 - 10 * u
            c.ell((hx - rr * 1.5, hy - rr * 0.6, hx + rr * 1.5, hy + rr * 0.6), (24, 16, 12), 1.4)
            c.ell((hx - rr * 1.9, hy - rr * 0.2, hx - rr * 1.3, hy + rr * 0.3), (110, 82, 58), 0)
    rgb, _ = c.done()
    if night: rgb = light_pool(rgb, 900, 1300, 700, 700, 0.7, 0.5, (20, 16, 6))
    if empty and post:
        pc = Canvas(900, 1500)
        pc.shape([(436, 520), (464, 520), (468, 1480), (432, 1480)], POST, 2.2, smooth=False)
        pc.shape([(110, 620), (790, 610), (790, 640), (110, 650)], POST, 2.0, smooth=False)
        pc.shape([(150, 640), (200, 640), (190, 760), (170, 700)], HUSK_D, 1.2); pc.stroke([(380, 575), (430, 580)], 6, TWINE)   # torn husk + cut twine
        paste_sprite(rgb, pc.done(), SC_X - 450, SC_FOOT - 1480)
    elif not empty:
        lk = LOOK[look] if isinstance(look, str) else look
        paste_sprite(rgb, husker(lk, cardigan), SC_X - 450, SC_FOOT - 1480)
    if holes:   # the stake hole itself, and the base close by the stake
        pass
    return X.enrich_set(rgb, ao=0.16)

# ---------------------------------------------------------------- the kitchen (June at the window over the sink)
@functools.lru_cache(maxsize=12)
def build_kitchen(view="empty_day", night=False):
    """interior: window above the sink in the middle showing the yard; cabinets, kettle, mug, a fern; 1400 x 2400"""
    c = Canvas(1400, 2400)
    WALL = (214, 200, 170) if not night else (150, 130, 104)
    _rect(c, 0, 0, 1400, 2400, WALL, 0)
    for k in range(0, 1400, 70): c.stroke([(k, 1500), (k, 1800)], 1.2, sh(WALL, 0.9))
    for y in range(1500, 1800, 70): c.stroke([(0, y), (1400, y)], 1.2, sh(WALL, 0.9))
    _rect(c, 0, 200, 300, 760, (120, 150, 140), 2.4); _rect(c, 1100, 200, 1400, 760, (120, 150, 140), 2.4)   # cabinets
    for x in (150, 1250): c.ell((x - 10, 600, x + 10, 620), (200, 180, 120), 1.0)
    _rect(c, 380, 520, 1020, 1380, (240, 236, 226), 2.6)                                                  # window frame
    c.shape([(0, 1800), (1400, 1800), (1400, 1880), (0, 1880)], (190, 180, 168), 2.4, smooth=False)        # counter
    _rect(c, 0, 1880, 1400, 2400, (120, 150, 140), 2.4)
    for x in (350, 700, 1050): c.stroke([(x, 1900), (x, 2400)], 2, (90, 116, 108))
    # kettle + mug + fern on the counter
    c.shape([(1100, 1800), (1120, 1660), (1240, 1660), (1260, 1800)], (200, 70, 50), 2.2); c.stroke([(1240, 1690), (1300, 1660)], 8, (40, 30, 30))
    c.shape([(150, 1800), (160, 1560), (300, 1560), (310, 1800)], (190, 100, 70), 2.2)
    for k in range(12):
        a = -math.pi * (0.1 + 0.8 * k / 11); c.shape([(230, 1560), (230 + math.cos(a) * 200, 1560 + math.sin(a) * 220), (240, 1560)], (70, 130, 80), 1.4)
    rgb, _ = c.done()
    # the yard seen through the glass
    if view:
        kind = dict(empty_day=dict(empty=True), garden=dict(empty=True, post=False), day=dict(look="kitchen"), night=dict(look="kitchen", night=True, empty=True))[view]
        y = build_yard(**kind)
        crop = y[700:2300, 0:1400]; crop = cv2.resize(crop, (600, 820)); crop = cv2.GaussianBlur(crop, (0, 0), 1.6)
        rgb[540:1360, 400:1000] = crop
    else:
        rgb[540:1360, 400:1000] = (20, 26, 40)
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    d.line([(700, 540), (700, 1360)], fill=(240, 236, 226), width=16); d.line([(400, 950), (1000, 950)], fill=(240, 236, 226), width=16)
    rgb = np.array(im)
    rgb = X.enrich_set(rgb, ao=0.16)
    rgb = light_pool(rgb, 700, 900, 900, 1100, 0.65, 0.5, (30, 20, 4) if not night else (50, 34, 6))
    return rgb

@functools.lru_cache(maxsize=4)
def husker_glass(k=1.0):
    """scare: the kitchen window close, the gourd face pressed flat against the glass, husk fingers splayed on the pane"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = (120, 130, 140)
    img = (img.astype(np.float32) * np.linspace(1.1, 0.75, 2400)[:, None, None]).clip(0, 255).astype(np.uint8)
    spr = scale_spr(husker((0.0, 0.05), False, False, 9), 3.0 + 0.4 * k)
    paste_sprite(img, spr, 700 - 450 * (3.0 + 0.4 * k), 1050 - 300 * (3.0 + 0.4 * k))
    # fog bloom round the mouth, glass sheen and frame
    h, w = 2400, 1400; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    f = np.exp(-(((xx - 700) / 340) ** 2 + ((yy - 1320) / 200) ** 2))[..., None] * 0.55
    img = (img * (1 - f) + 230 * f).astype(np.uint8)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1400, 2400), outline=(240, 236, 226), width=60); d.line([(700, 0), (700, 300)], fill=(240, 236, 226), width=40)
    d.polygon([(120, 120), (420, 120), (120, 600)], fill=(200, 210, 220)); return np.array(im)

@functools.lru_cache(maxsize=2)
def glass_fog():
    """the window after: only the fog patch where a mouth was, and two seed-shaped marks"""
    img = build_kitchen("empty_day").copy()
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    f = np.exp(-(((xx - 560) / 150) ** 2 + ((yy - 1180) / 80) ** 2))[..., None] * 0.92
    img = (img * (1 - f) + 236 * f).astype(np.uint8)
    for (x, y) in ((520, 1150), (600, 1160), (560, 1210)): cv2.ellipse(img, (x, y), (8, 5), 30, 0, 360, (236, 226, 196), -1)
    return img

# ---------------------------------------------------------------- the farm stand (dusty noon)
@functools.lru_cache(maxsize=6)
def build_stand(scarecrow=True, june=False, grim=False):
    c = Canvas(1400, 2400)
    _sky(c, (150, 190, 214), (236, 226, 196))
    c.shape([(0, 1480), (1400, 1440), (1400, 1760), (0, 1760)], (196, 176, 110), 0, smooth=False)   # dry field
    for k in range(40): c.stroke([(k * 36, 1460), (k * 36 - 20, 1760)], 1.2, (176, 156, 90))
    c.shape([(0, 1760), (1400, 1760), (1400, 2410), (0, 2410)], (170, 150, 120), 0, smooth=False)   # gravel shoulder
    c.shape([(0, 2180), (1400, 2160), (1400, 2410), (0, 2410)], (70, 70, 74), 2.0, smooth=False)    # road edge
    c.stroke([(0, 2300), (1400, 2290)], 6, (220, 200, 90))
    # the row of stakes behind, all facing the road (empty but one when `june`)
    for k in range(7):
        x = 120 + k * 190; y = 1720 - (k % 2) * 16
        c.shape([(x - 8, y - 520), (x + 8, y - 520), (x + 9, y), (x - 9, y)], POST, 1.8, smooth=False)
        c.shape([(x - 120, y - 440), (x + 120, y - 444), (x + 120, y - 428), (x - 120, y - 424)], POST, 1.6, smooth=False)
    # the stand: table, roof, gourds, honesty box, sign
    _rect(c, 300, 1700, 1100, 1760, (140, 100, 64), 2.2)
    for x in (320, 1060): _rect(c, x, 1760, x + 30, 2050, (120, 86, 54), 2.0)
    for x in (320, 1060): _rect(c, x, 1180, x + 30, 1700, (120, 86, 54), 2.0)
    c.shape([(260, 1180), (1140, 1180), (1100, 1100), (300, 1100)], (170, 70, 50), 2.4, smooth=False)
    r = np.random.default_rng(5)
    for k in range(9):
        gx = 380 + k * 76; gr = r.uniform(30, 44); c.ell((gx - gr, 1700 - gr * 1.6, gx + gr, 1700), (200, 140 + r.integers(0, 50), 60), 1.8)
    _rect(c, 860, 1590, 1000, 1700, (110, 80, 50), 2.0); c.stroke([(900, 1600), (960, 1600)], 5, (20, 16, 12))
    rgb, _ = c.done()
    if grim:   # Grim peeks from behind the far fence post at the field's edge
        g = grim_sprite("grim-peek-post.png", 230, (0.86, 0.8, 0.72)); paste_sprite(rgb, g, 262, 1250, 0.95)
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    d.rectangle((560, 1230, 880, 1330), fill=(236, 226, 200), outline=(40, 30, 20), width=4)
    d.text((720, 1280), "HONESTY BOX", font=ImageFont.truetype(F_ANTON, 56), fill=(150, 40, 30), anchor="mm")
    rgb = np.array(im)
    if scarecrow:   # the last one for sale, leaning on the stand's post
        paste_sprite(rgb, rot_spr(scale_spr(husker((0.0, 0.1), False, False, 4), 0.6), 4), 830, 1160)
    if june:   # June, on the middle stake, facing the road
        paste_sprite(rgb, scale_spr(husker((0.0, 0.1), True, True, 11), 0.62), 1260 - 450 * 0.62, 1264 - 620 * 0.62)
    return X.enrich_set(rgb, ao=0.14)

# ---------------------------------------------------------------- the curb at night
@functools.lru_cache(maxsize=2)
def build_curb():
    c = Canvas(1400, 2400)
    _sky(c, (6, 8, 22), (24, 30, 56))
    c.shape([(0, 1300), (1400, 1300), (1400, 1700), (0, 1700)], (34, 42, 40), 0, smooth=False)        # front lawn
    _rect(c, 760, 700, 1400, 1300, (90, 82, 56), 2.4)                                                   # her house front
    for x0 in (820, 1120): _rect(c, x0, 840, x0 + 200, 1060, (250, 214, 140), 2.0)                       # every light on
    c.shape([(0, 1700), (1400, 1700), (1400, 1760), (0, 1760)], (120, 120, 124), 2.0, smooth=False)      # curb
    _rect(c, 0, 1760, 1400, 2400, (40, 40, 46), 0)
    c.shape([(200, 400), (216, 400), (220, 1700), (196, 1700)], (60, 60, 66), 1.8, smooth=False)        # streetlight
    c.shape([(150, 380), (300, 380), (280, 420), (170, 420)], (90, 90, 96), 1.6, smooth=False)
    rgb, _ = c.done()
    rgb = light_pool(rgb, 230, 1500, 520, 900, 0.5, 0.9, (60, 40, 0))
    rgb = light_pool(rgb, 1000, 950, 500, 400, 1.0, 0.25, (40, 26, 0))
    sp = rot_spr(scale_spr(husker((0.3, -0.2), False, False, 13), 0.62), 84)
    paste_sprite(rgb, sp, 360, 1690 - sp[1].shape[0] + 40)
    return X.enrich_set(rgb, ao=0.14)
