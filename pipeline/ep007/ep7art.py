"""Ep 7 - THE EXTRA GUEST: cast, sets and props (official realtoon style, vertical Short)."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K, toonfx as X, realtoon as R, entities as E
from rt2 import Canvas, sh

ST, HC = R.SKIN_TONES, R.HAIR_COLORS
# Denise (narrator, 52, wedding photographer): deep brown skin, heavy build, gray hair in a bun, round glasses, maroon cardigan
DEN = R.Look(female=True, skin=ST["deep_brown"], hair=HC["gray"], hair_style="bun", top=(110, 40, 52), top_style="sweater", lips=(120, 60, 64), build="heavy", age=52, glasses=True, iris=(60, 40, 28))
# the bride: fair, curvy, long auburn hair, ivory dress
BRIDE = R.Look(female=True, skin=ST["fair"], hair=HC["auburn"], hair_style="long", top=(236, 232, 224), top_style="sweater", build="curvy", lips=(170, 80, 90), iris=(80, 110, 90))
# the groom: tan, athletic, short black hair, navy suit
GROOM = R.Look(female=False, skin=ST["tan"], hair=HC["black"], hair_style="short", top=(40, 46, 64), top_style="jacket", top2=(230, 228, 220), build="athletic")
# the groom's grandmother: olive skin, 84, slim, white bob, plum coat
GRAN = R.Look(female=True, skin=ST["olive"], hair=HC["white"], hair_style="bob", top=(60, 40, 70), top_style="coat", top2=(200, 190, 170), build="slim", age=84, lips=(150, 96, 100), iris=(70, 60, 50))
# two guests for the dance-floor photo
G1 = R.Look(female=False, skin=ST["dark"], hair=HC["black"], hair_style="messy", top=(120, 96, 60), top_style="jacket", top2=(220, 214, 200), build="heavy")
G2 = R.Look(female=True, skin=ST["light"], hair=HC["blonde"], hair_style="bob", top=(60, 100, 110), top_style="sweater", build="average")

SW, SH = 1400, 2400
WARM = (255, 214, 140)

def _rect(c, x0, y0, x1, y1, col, lw=2.0): c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, lw, smooth=False)

def string_lights(c, pts, n=14, droop=40, bulbs=None):
    """a sagging wire between points with warm bulbs; records bulb centres in bulbs"""
    for (a, b) in zip(pts[:-1], pts[1:]):
        wire = [(a[0] + (b[0] - a[0]) * k / 20, a[1] + (b[1] - a[1]) * k / 20 + droop * math.sin(math.pi * k / 20)) for k in range(21)]
        c.stroke(wire, 1.6, (30, 26, 24))
        for k in range(1, n):
            u = k / n; x = a[0] + (b[0] - a[0]) * u; y = a[1] + (b[1] - a[1]) * u + droop * math.sin(math.pi * u)
            c.ell((x - 7, y, x + 7, y + 18), (255, 226, 160), 1.0)
            if bulbs is not None: bulbs.append((x, y + 9))

def glow_at(img, pts, rad, col=(70, 46, 12), k=1.0):
    """additive warm glow around light sources"""
    h, w = img.shape[:2]; g = np.zeros((h // 4, w // 4), np.float32)
    for (x, y) in pts: cv2.circle(g, (int(x / 4), int(y / 4)), max(1, int(rad / 12)), 1.0, -1)
    g = cv2.resize(cv2.GaussianBlur(g, (0, 0), rad / 4 / 2.2), (w, h))[..., None]
    return np.clip(img.astype(np.float32) + g * np.array(col, np.float32) * 3 * k, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- kitchen (front view: Denise behind her laptop)
def build_kitchen(dark=False):
    c = Canvas(SW, SH)
    WALL, WAIN = (54, 66, 72), (70, 56, 46)
    _rect(c, 0, 0, SW, SH, WALL, 0)
    for x in range(0, SW, 70): c.stroke([(x, 0), (x, 1500)], 1.0, sh(WALL, 0.92))              # striped wallpaper
    _rect(c, 0, 1500, SW, SH, WAIN, 2)
    for x in range(20, SW, 230): _rect(c, x, 1540, x + 200, 1900, sh(WAIN, 1.08), 1.4)
    _rect(c, 0, 1490, SW, 1514, (96, 76, 60), 1.6)
    # upper cabinets (left)
    for x in (0, 230):
        _rect(c, x, 0, x + 220, 520, (120, 104, 84), 2.2); _rect(c, x + 22, 30, x + 198, 490, (132, 116, 94), 1.4)
        c.ell((x + 180, 300, x + 194, 314), (190, 170, 120), 1.0)
    _rect(c, 0, 520, 460, 540, (90, 76, 60), 1.6)
    # wall clock (shows 2:10)
    c.ell((560, 140, 760, 340), (60, 44, 36), 2.4); c.ell((576, 156, 744, 324), (232, 226, 210), 1.6)
    for k in range(12):
        a = k * math.pi / 6; c.stroke([(660 + 70 * math.sin(a), 240 - 70 * math.cos(a)), (660 + 78 * math.sin(a), 240 - 78 * math.cos(a))], 2)
    c.stroke([(660, 240), (660 + 40 * math.sin(math.radians(65)), 240 - 40 * math.cos(math.radians(65)))], 4)        # hour hand ~2
    c.stroke([(660, 240), (660 + 64 * math.sin(math.radians(60)), 240 - 64 * math.cos(math.radians(60)))], 2.4)     # minute hand :10
    # window with night orchard, moon, curtains
    _rect(c, 900, 120, 1300, 620, (90, 80, 70), 2.4); _rect(c, 920, 140, 1280, 600, (18, 24, 40), 1.6)
    c.ell((1160, 180, 1240, 260), (220, 220, 200), 1.2)
    for k in range(5): c.stroke([(940 + k * 80, 600), (950 + k * 80, 470), (930 + k * 80, 420)], 5, (14, 16, 20))
    c.stroke([(1100, 140), (1100, 600)], 4, (90, 80, 70)); c.stroke([(920, 370), (1280, 370)], 4, (90, 80, 70))
    for x0, s in ((880, 1), (1320, -1)):
        c.shape([(x0, 100), (x0 + s * 120, 100), (x0 + s * 90, 420), (x0 + s * 130, 700), (x0, 700)], (150, 120, 96), 2, smooth=False)
        for k in range(3): c.stroke([(x0 + s * (20 + k * 30), 110), (x0 + s * (20 + k * 34), 690)], 1, (120, 94, 74))
    c.stroke([(860, 100), (1340, 100)], 6, (60, 48, 40))
    # doorway behind her (right) into a dark hall
    _rect(c, 960, 760, 1300, 1500, (90, 74, 60), 2.4); _rect(c, 984, 784, 1276, 1500, (14, 14, 18), 1.4)
    c.shape([(984, 1500), (1276, 1500), (1240, 1380), (1020, 1380)], (22, 20, 24), 0)
    # framed photos of her work (two wedding portraits) on the left wall
    for (x, y) in ((60, 700), (300, 760)):
        _rect(c, x, y, x + 200, y + 250, (40, 30, 24), 2.2); _rect(c, x + 16, y + 16, x + 184, y + 234, (200, 190, 170), 1.2)
        c.shape([(x + 40, y + 234), (x + 60, y + 150), (x + 90, y + 140), (x + 100, y + 234)], (236, 232, 224), 1.0)     # bride's dress
        c.ell((x + 62, y + 90, x + 96, y + 132), (214, 186, 160), 1.0); c.shape([(x + 58, y + 96), (x + 78, y + 72), (x + 100, y + 96), (x + 104, y + 150), (x + 54, y + 150)], (120, 54, 36), 1.0)
        c.ell((x + 62, y + 90, x + 96, y + 132), (214, 186, 160), 1.0)
        c.shape([(x + 100, y + 234), (x + 108, y + 150), (x + 140, y + 140), (x + 166, y + 234)], (40, 46, 64), 1.0)     # groom
        c.ell((x + 116, y + 86, x + 150, y + 130), (186, 148, 112), 1.0); c.shape([(x + 114, y + 98), (x + 132, y + 80), (x + 152, y + 98), (x + 150, y + 86), (x + 132, y + 76), (x + 116, y + 88)], (28, 24, 26), 1.0)
    # calendar
    _rect(c, 560, 420, 760, 640, (236, 232, 220), 1.6); _rect(c, 560, 420, 760, 470, (160, 40, 44), 1.2)
    for r_ in range(4):
        for k in range(6): _rect(c, 574 + k * 30, 486 + r_ * 36, 596 + k * 30, 510 + r_ * 36, (210, 206, 196), 0.6)
    c.ell((662, 518, 694, 550), None, 2.4, (200, 40, 40))          # Saturday circled
    # pleated lamp shade (stem/base are on the table sprite)
    c.shape([(110, 1020), (250, 1020), (300, 1240), (60, 1240)], (236, 206, 150), 2.4, smooth=False)
    for k in range(7): c.stroke([(110 + k * 23, 1020), (60 + k * 40, 1240)], 1.0, (206, 172, 116))
    rgb, _ = c.done()
    if dark: rgb = (rgb * 0.55).astype(np.uint8)
    return glow_at(X.enrich_set(rgb), [(180, 1130)], 300, (60, 42, 12), 0.6 if dark else 1.0)

def build_table(camera=True):
    """foreground: kitchen table (top edge at sprite y=520) with the back of the laptop, lamp base, mug, the camera, SD card"""
    c = Canvas(SW, 1300); TOP = (104, 74, 52); o = 400
    c.shape([(-20, 120 + o), (SW + 20, 120 + o), (SW + 20, 1300), (-20, 1300)], TOP, 2.4, smooth=False)
    for k in range(9): c.stroke([(-20, 160 + o + k * 80), (SW + 20, 150 + o + k * 82)], 1.0, sh(TOP, 0.86))
    c.shape([(-20, 110 + o), (SW + 20, 110 + o), (SW + 20, 134 + o), (-20, 134 + o)], sh(TOP, 1.15), 1.6, smooth=False)
    # laptop lid (back), lit edge
    c.shape([(440, 300), (840, 300), (860, 140 + o), (420, 140 + o)], (170, 174, 180), 2.4, smooth=False)
    c.stroke([(442, 302), (838, 302)], 3, (200, 225, 245))
    c.shape([(420, 140 + o), (860, 140 + o), (880, 170 + o), (400, 170 + o)], (120, 124, 130), 2, smooth=False)
    c.ell((620, 400, 660, 440), (200, 204, 210), 1.2)
    # lamp base + stem (the shade is on the wall set)
    c.shape([(110, 100 + o), (250, 100 + o), (270, 150 + o), (90, 150 + o)], (60, 54, 48), 2, smooth=False); c.stroke([(180, 100 + o), (180, 200)], 8, (60, 54, 48))
    # mug
    c.shape([(270, 40 + o), (350, 40 + o), (344, 150 + o), (276, 150 + o)], (220, 210, 190), 2, smooth=False); c.ell((340, 70 + o, 380, 120 + o), None, 2.4)
    c.ell((272, 32 + o, 348, 50 + o), (70, 44, 30), 1.4)
    if camera: cam_sprite(c, 1080, 40 + o, 0.8)
    else: c.shape([(980, 100 + o), (1190, 100 + o), (1190, 150 + o), (980, 150 + o)], sh(TOP, 1.12), 1.0, smooth=False)
    _rect(c, 900, 130 + o, 940, 160 + o, (40, 60, 120), 1.2)   # SD card
    return c.done()

def cam_sprite(c, x, y, s=1.0, led=False):
    """generic DSLR-like camera with a flash unit (no brand)"""
    B, G = (34, 34, 38), (60, 60, 66)
    P = lambda pts: [(x + px * s, y + py * s) for px, py in pts]
    c.shape(P([(-130, -60), (130, -60), (140, 80), (-140, 80)]), B, 2.4, smooth=False)                    # body
    c.shape(P([(-50, -60), (-30, -100), (30, -100), (50, -60)]), B, 2.2, smooth=False)                     # prism hump
    c.shape(P([(-60, -110), (60, -110), (60, -190), (-60, -190)]), G, 2.2, smooth=False)                   # flash unit
    c.shape(P([(-54, -184), (54, -184), (54, -150), (-54, -150)]), (220, 220, 214), 1.4, smooth=False)     # flash window
    c.shape(P([(-110, -40), (-60, -40), (-60, 70), (-110, 70)]), (24, 24, 26), 1.2, smooth=False)         # grip
    c.ell(tuple(v for v in (x - 70 * s, y - 50 * s, x + 90 * s, y + 110 * s)), (20, 20, 24), 2.4)        # lens barrel
    c.ell(tuple(v for v in (x - 46 * s, y - 26 * s, x + 66 * s, y + 86 * s)), (40, 50, 70), 1.6)
    c.ell(tuple(v for v in (x - 20 * s, y + 0 * s, x + 20 * s, y + 40 * s)), (90, 120, 160), 0)
    c.ell(tuple(v for v in (x - 10 * s, y + 6 * s, x, y + 16 * s)), (230, 240, 250), 0)
    c.ell(tuple(v for v in (x + 96 * s, y - 40 * s, x + 112 * s, y - 24 * s)), (230, 40, 30) if led else (80, 30, 30), 1.0)

# ---------------------------------------------------------------- the orchard barn (one big set; photos are crops of it)
BULBS = []
def build_barn():
    BW, BH = 2400, 2400; c = Canvas(BW, BH); WOOD = (92, 60, 40)
    _rect(c, 0, 0, BW, BH, WOOD, 0)
    for x in range(0, BW, 90): c.stroke([(x, 0), (x + 4, 1800)], 2.0, sh(WOOD, 0.75)); c.stroke([(x + 40, 300), (x + 46, 330)], 1, sh(WOOD, 0.7))
    for (x0, x1) in ((0, 2400),): c.shape([(x0, 260), (x1, 260), (x1, 320), (x0, 320)], (70, 44, 30), 2.4, smooth=False)   # tie beam
    for x in (300, 1200, 2100): c.shape([(x - 34, 0), (x + 34, 0), (x + 34, 1800), (x - 34, 1800)], (78, 50, 34), 2.4, smooth=False)   # posts
    c.shape([(266, 320), (600, 320), (266, 600)], (70, 44, 30), 2, smooth=False); c.shape([(1234, 320), (900, 320), (1234, 600)], (70, 44, 30), 2, smooth=False)
    c.shape([(1166, 320), (1500, 320), (1166, 600)], (70, 44, 30), 2, smooth=False); c.shape([(2066, 320), (1800, 320), (2066, 600)], (70, 44, 30), 2, smooth=False)
    # the open back doors onto the dark orchard (where HE stands)
    _rect(c, 1420, 560, 1900, 1500, (14, 18, 26), 2.4)
    for k in range(6): c.stroke([(1440 + k * 90, 1500), (1450 + k * 90, 1100), (1420 + k * 90, 980)], 9, (8, 10, 14))
    for k in range(6): c.ell((1430 + k * 90, 940, 1490 + k * 90, 1010), (16, 22, 20), 0)
    c.shape([(1300, 560), (1420, 560), (1420, 1500), (1300, 1520)], (110, 74, 50), 2.2, smooth=False); c.shape([(1900, 560), (2020, 560), (2020, 1520), (1900, 1500)], (110, 74, 50), 2.2, smooth=False)
    for (a, b) in (((1300, 560), (1420, 1500)), ((1420, 560), (1300, 1500)), ((1900, 560), (2020, 1500)), ((2020, 560), (1900, 1500))): c.stroke([a, b], 6, (90, 58, 38))
    # floor
    c.shape([(0, 1800), (BW, 1800), (BW, BH), (0, BH)], (116, 84, 58), 2, smooth=False)
    for k in range(8): c.stroke([(0, 1830 + k * 72), (BW, 1830 + k * 72)], 1.2, (96, 68, 46))
    c.shape([(0, 1500), (BW, 1500), (BW, 1800), (0, 1800)], (84, 56, 38), 0, smooth=False)
    # stacked apple crates with apples (left)
    for (x, y) in ((60, 1500), (330, 1500), (60, 1260), (190, 1020)):
        _rect(c, x, y, x + 250, y + 240, (150, 110, 70), 2.2)
        for k in range(3): c.stroke([(x, y + 60 + k * 70), (x + 250, y + 60 + k * 70)], 1.4, (110, 80, 50))
        for k in range(5): c.ell((x + 16 + k * 46, y - 30, x + 62 + k * 46, y + 14), (170, 34, 34) if k % 2 else (190, 60, 40), 1.4)
    # round tables with white cloths + jars of wildflowers
    for (x, y) in ((620, 1560), (1000, 1620), (2150, 1600)):
        c.shape([(x - 170, y), (x + 170, y), (x + 190, y + 200), (x - 190, y + 200)], (230, 226, 216), 2)
        c.shape([(x - 20, y - 70), (x + 20, y - 70), (x + 24, y), (x - 24, y)], (170, 200, 210), 1.4)
        for k in range(5): c.ell((x - 36 + k * 16, y - 110 + (k % 2) * 16, x - 16 + k * 16, y - 90 + (k % 2) * 16), (230, 220, 120) if k % 2 else (220, 230, 240), 1)
    # string lights zig-zag across the beams
    string_lights(c, [(0, 380), (600, 520), (1200, 360), (1800, 520), (2400, 380)], 12, 60, BULBS)
    string_lights(c, [(0, 700), (800, 820), (1600, 700), (2400, 820)], 12, 40, BULBS)
    rgb, _ = c.done(); rgb = X.enrich_set(rgb)
    return glow_at(rgb, BULBS, 160, (40, 28, 8))

def build_barn_ext():
    """the barn at dusk among orchard rows, lit from inside"""
    c = Canvas(SW, SH)
    for k in range(30): _rect(c, 0, k * 40, SW, k * 40 + 42, (40 + k, 36 + k // 2, 60 - k // 2), 0)        # dusk sky gradient
    c.ell((980, 300, 1080, 400), (240, 220, 190), 0)
    c.shape([(0, 1300), (SW, 1260), (SW, SH), (0, SH)], (34, 44, 34), 1.6, smooth=False)
    # orchard rows: apple trees, rounded canopies with red dots
    for row, (y, s) in enumerate(((1280, 0.6), (1500, 0.85), (1900, 1.2))):
        for k in range(-1, 6):
            x = k * 300 * s + (row % 2) * 120
            if 300 < x < 1100 and row == 0: continue
            c.stroke([(x, y + 160 * s), (x + 6, y)], 12 * s, (40, 30, 24))
            c.ell((x - 120 * s, y - 180 * s, x + 130 * s, y + 40 * s), (40 + row * 6, 62 + row * 6, 40), 2)
            for j in range(6): ax, ay = x - 80 * s + (j * 37 % 160) * s, y - 140 * s + (j * 53 % 150) * s; c.ell((ax, ay, ax + 18 * s, ay + 18 * s), (160, 40, 36), 0.8)
    # barn
    c.shape([(360, 1300), (360, 900), (700, 640), (1040, 900), (1040, 1300)], (120, 36, 30), 2.6, smooth=False)
    for x in range(380, 1040, 34): c.stroke([(x, 900 if abs(x - 700) > 330 else 640 + abs(x - 700) * 0.78), (x, 1300)], 1.0, (96, 28, 24))
    c.shape([(340, 910), (700, 620), (1060, 910), (1040, 930), (700, 656), (360, 930)], (210, 200, 186), 2, smooth=False)
    _rect(c, 560, 1000, 840, 1300, (255, 210, 130), 2.4)          # open doors, warm inside
    for x in (580, 640, 700, 760, 820): c.ell((x - 8, 1030, x + 8, 1050), (255, 240, 200), 0)
    _rect(c, 470, 1000, 560, 1300, (140, 44, 36), 2); _rect(c, 840, 1000, 930, 1300, (140, 44, 36), 2)
    _rect(c, 660, 760, 740, 840, (255, 210, 130), 2)              # loft window
    b = []; string_lights(c, [(0, 1180), (470, 1010)], 8, 30, b); string_lights(c, [(930, 1010), (SW, 1180)], 8, 30, b)
    rgb, _ = c.done(); rgb = X.enrich_set(rgb)
    rgb = glow_at(rgb, b + [(700, 1150), (700, 800)], 220, (60, 40, 10))
    return rgb

def build_cake():
    """three-tier cake on a crate table (foreground sprite for the grandmother scene)"""
    c = Canvas(700, 900)
    _rect(c, 0, 600, 700, 900, (150, 110, 70), 2.2)
    for k in range(3): c.stroke([(0, 660 + k * 80), (700, 660 + k * 80)], 1.4, (110, 80, 50))
    c.shape([(140, 450), (560, 450), (570, 600), (130, 600)], (244, 238, 226), 2.2); c.shape([(200, 320), (500, 320), (510, 450), (190, 450)], (244, 238, 226), 2.2)
    c.shape([(260, 210), (440, 210), (450, 320), (250, 320)], (244, 238, 226), 2.2)
    for y in (450, 320, 210):
        for x in range(150 + (450 - y) // 2, 560 - (450 - y) // 2, 30): c.ell((x, y - 8, x + 20, y + 10), (250, 246, 236), 1)
    for (x, y) in ((300, 200), (340, 190), (380, 200), (220, 440), (480, 440)): c.ell((x - 18, y - 18, x + 18, y + 18), (200, 60, 70), 1.2)
    return c.done()

# ---------------------------------------------------------------- lamp close-up (moth shadows inside the shade)
def build_lamp():
    c = Canvas(SW, SH)
    _rect(c, 0, 0, SW, SH, (40, 46, 52), 0)
    for x in range(0, SW, 70): c.stroke([(x, 0), (x, SH)], 1.4, (36, 42, 48))
    c.shape([(380, 700), (1020, 700), (1240, 1400), (160, 1400)], (236, 206, 150), 3, smooth=False)             # pleated shade
    for k in range(17): c.stroke([(380 + k * 40, 700), (160 + k * 67.5, 1400)], 1.4, (206, 172, 116))
    c.shape([(150, 1390), (1250, 1390), (1250, 1420), (150, 1420)], (180, 150, 100), 2, smooth=False); c.shape([(370, 690), (1030, 690), (1030, 712), (370, 712)], (180, 150, 100), 2, smooth=False)
    c.stroke([(700, 1420), (700, 2400)], 30, (60, 54, 48)); c.stroke([(690, 1420), (690, 2400)], 6, (90, 84, 76))
    rgb, _ = c.done()
    return glow_at(rgb, [(700, 1050), (700, 1300)], 500, (70, 50, 16))
SHADE_POLY = np.array([(380, 700), (1020, 700), (1240, 1400), (160, 1400)], np.int32)

# ---------------------------------------------------------------- camera close-up on the table
def build_camera_close(led=False, gone=False):
    c = Canvas(SW, SH); TOP = (104, 74, 52)
    _rect(c, 0, 0, SW, 900, (30, 34, 40), 0)
    _rect(c, 0, 900, SW, SH, TOP, 2)
    for k in range(14): c.stroke([(0, 960 + k * 110), (SW, 940 + k * 112)], 1.2, sh(TOP, 0.86))
    c.shape([(-40, 200), (520, 200), (560, 980), (-40, 980)], (170, 174, 180), 2.4, smooth=False)            # laptop side, glowing screen edge
    c.shape([(-40, 230), (490, 230), (520, 950), (-40, 950)], (200, 220, 240), 1.6, smooth=False)
    if gone:
        c.shape([(620, 1380), (1240, 1380), (1260, 1560), (600, 1560)], sh(TOP, 1.14), 1.0, smooth=False)    # clean shape in the dust
        for k in range(40): x, y = 560 + (k * 97) % 760, 1300 + (k * 53) % 340; c.ell((x, y, x + 4, y + 4), (150, 120, 96), 0)
    else:
        cam_sprite(c, 900, 1300, 2.2, led)
    _rect(c, 300, 1500, 400, 1580, (40, 60, 120), 1.6)   # SD card
    rgb, _ = c.done(); return glow_at(rgb, [(200, 600)], 500, (20, 30, 50))

# ---------------------------------------------------------------- the photo-editing screen
F_UI = ImageFont.truetype(K.FONT_B, 30); F_UI_S = ImageFont.truetype(K.FONT, 26); F_BIG = ImageFont.truetype(K.FONT_B, 64)
def screen(photo, label, count="600 photos", thumbs=None, highlight=-1, meta=None):
    """vertical 1080x1920 view of the laptop screen: dark editor UI, the photo big in the middle, filmstrip below"""
    im = Image.new("RGB", (1080, 1920), (26, 28, 32)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1080, 120), fill=(38, 40, 46)); d.text((40, 44), "SAT_ORCHARD_WEDDING", font=F_UI, fill=(200, 204, 210))
    d.text((1040, 46), count, font=F_UI_S, fill=(150, 156, 164), anchor="ra")
    fr = np.array(im)
    if photo is not None:
        p = cv2.resize(photo, (1040, 694), interpolation=cv2.INTER_AREA); fr[300:994, 20:1060] = p
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.rectangle((20, 300, 1060, 994), outline=(80, 84, 90), width=2)
    d.text((40, 1020), label, font=F_UI, fill=(230, 232, 236))
    if meta: d.text((40, 1070), meta, font=F_UI_S, fill=(240, 120, 110))
    if thumbs:
        for i, th in enumerate(thumbs):
            x = 20 + i * 210; y = 1300
            im.paste(Image.fromarray(cv2.resize(th, (196, 130), interpolation=cv2.INTER_AREA)), (x, y))
            d.rectangle((x, y, x + 196, y + 130), outline=(255, 200, 80) if i == highlight else (70, 72, 78), width=5 if i == highlight else 2)
    for k in range(6): d.rounded_rectangle((40 + k * 170, 1780, 180 + k * 170, 1830), 10, fill=(44, 46, 52))
    return np.array(im)

# ---------------------------------------------------------------- photo 601: the back of Denise's head, from the doorway
def build_photo601():
    c = Canvas(1500, 1000)
    _rect(c, 0, 0, 1500, 1000, (40, 46, 50), 0)
    for x in range(0, 1500, 52): c.stroke([(x, 0), (x, 640)], 1.0, (36, 42, 46))
    _rect(c, 0, 640, 1500, 1000, (90, 64, 46), 2)                                     # table
    _rect(c, 1060, 120, 1360, 470, (90, 80, 70), 2); _rect(c, 1076, 136, 1344, 454, (16, 20, 34), 1.2)   # window
    c.shape([(560, 330), (940, 330), (960, 640), (540, 640)], (190, 214, 236), 2.4, smooth=False)        # laptop screen glowing
    _rect(c, 580, 360, 920, 560, (120, 96, 70), 1.2)                                  # a photo on that screen
    c.shape([(120, 300), (300, 300), (340, 520), (80, 520)], (236, 206, 150), 2.2, smooth=False)        # lamp shade
    # Denise from behind: maroon cardigan shoulders, back of the head with the gray bun
    c.shape([(380, 1000), (420, 760), (560, 700), (940, 700), (1080, 760), (1120, 1000)], (110, 40, 52), 2.6)
    c.shape([(560, 700), (940, 700), (900, 740), (600, 740)], (90, 30, 42), 0)
    c.shape([(690, 720), (690, 640), (810, 640), (810, 720)], (100, 70, 52), 2)       # neck
    c.ell((620, 400, 880, 690), (170, 168, 164), 2.4)                                 # back of the head (gray hair, pulled back)
    for k in range(7): c.stroke([(650 + k * 34, 430), (700 + k * 16, 660)], 1.2, (130, 128, 124))
    c.ell((690, 340, 810, 450), (170, 168, 164), 2.2); c.stroke([(700, 400), (800, 380)], 1.2, (130, 128, 124))
    for s in (-1, 1): c.ell((750 + s * 134 - 18, 530, 750 + s * 134 + 18, 590), (110, 76, 56), 1.6)   # ears
    for s in (-1, 1): c.stroke([(750 + s * 120, 520), (750 + s * 150, 530)], 2.4, (60, 44, 36))        # glasses arms
    # moths on the wall near the lamp
    for (x, y, r_) in ((330, 260, 20), (420, 180, -40), (200, 220, 70)): E.moth(c, x, y, 0.8, r_)
    rgb, _ = c.done()
    rgb = glow_at(rgb, [(750, 480), (210, 420)], 260, (30, 40, 50))
    return rgb

def photo_stamp(img, text):
    """camera date stamp in the corner (orange digits)"""
    im = Image.fromarray(img); d = ImageDraw.Draw(im); f = ImageFont.truetype(K.FONT_B, int(img.shape[1] * 0.03))
    d.text((img.shape[1] * 0.96, img.shape[0] * 0.94), text, font=f, fill=(255, 150, 60), anchor="rb"); return np.array(im)
