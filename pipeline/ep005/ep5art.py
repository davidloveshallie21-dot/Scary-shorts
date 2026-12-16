"""Episode 5 art: the night janitor, the Returner (hand + tall figure), library sets."""
import functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
from toonkit import Toon, INK, LW, shade

rng = np.random.default_rng(5)
HAND_F = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBoldItalic.ttf"
NOTE_F = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf"

def done_dark(t, k=0.35, glow_k=60):
    a = np.array(t.im.resize((t.w, t.h), Image.LANCZOS)).astype(np.float32) * k
    g = np.array(t.glow.resize((t.w // 4, t.h // 4), Image.BILINEAR))
    g = cv2.resize(cv2.GaussianBlur(g, (0, 0), glow_k / 4), (t.w, t.h)).astype(np.float32)
    return np.clip(a + g, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- the night janitor (new protagonist)
JSK, JSK_D = (132, 88, 62), (100, 64, 44)
GRAY, GRAY_D = (196, 194, 188), (150, 148, 144)
OLV, OLV_D = (86, 104, 74), (62, 78, 54)
JW, JH = 760, 1300  # head center at (380, 420)

@functools.lru_cache(maxsize=48)
def janitor(pose="idle", eyes="open", mouth="closed", look=(0, 0)):
    """pose: idle | mop | book | watch ; eyes: open | wide | half | closed ; mouth: closed | open | gasp"""
    t = Toon(JW, JH, sprite=True); cx, cy = 380, 420
    X = lambda x: cx + x; Y = lambda y: cy + y; pt = lambda pts: [(X(x), Y(y)) for x, y in pts]
    if pose == "mop":  # stick behind the body
        t.line(pt([(230, -60), (-120, 880)]), INK, 18); t.line(pt([(230, -60), (-120, 880)]), (150, 110, 66), 12)
    # coveralls
    t.poly(pt([(-250, 320), (250, 320), (330, 880), (-330, 880)]), OLV)
    t.poly(pt([(60, 330), (250, 320), (330, 880), (120, 880)]), OLV_D, 0)
    t.poly(pt([(-250, 320), (250, 320), (330, 880), (-330, 880)]), None)
    t.poly(pt([(-70, 300), (0, 400), (70, 300), (40, 880), (-40, 880)]), (210, 206, 196))  # undershirt
    t.line(pt([(0, 410), (0, 880)]), INK, 3)
    for k in (-1, 1): t.poly(pt([(k * 75, 296), (k * 8, 420), (k * 120, 520), (k * 190, 320)]), OLV_D)
    t.rect((X(-200), Y(560), X(-90), Y(660)), OLV_D, 2)
    for i, c in enumerate(((40, 60, 140), (170, 40, 40))): t.line([(X(-185 + i * 22), Y(540)), (X(-185 + i * 22), Y(590))], c, 7)
    t.rect((X(100), Y(570), X(210), Y(610)), (220, 214, 190), 2)
    # neck + head
    t.poly(pt([(-62, 170), (62, 170), (75, 320), (0, 370), (-75, 320)]), JSK_D)
    head = pt([(-155, -140), (-165, 0), (-148, 110), (-100, 200), (-40, 245), (40, 245), (100, 200), (148, 110), (165, 0), (155, -140), (100, -220), (0, -245), (-100, -220)])
    t.poly(head, JSK); t.poly(pt([(80, -200), (155, -140), (165, 0), (148, 110), (100, 200), (40, 245), (85, 120), (115, -20)]), JSK_D, 0); t.poly(head, None)
    t.ell((X(-90), Y(-215), X(-10), Y(-160)), (164, 118, 90), 0)  # bald shine
    for k in (-1, 1): t.ell((X(k * 165 - 28), Y(-40), X(k * 165 + 28), Y(70)), JSK if k < 0 else JSK_D)
    for k in (-1, 1):  # gray fringe
        t.poly(pt([(k * 168, -40), (k * 160, -130), (k * 128, -170), (k * 140, -80), (k * 150, 20)]), GRAY)
    # beard + mustache
    t.poly(pt([(-150, 30), (-130, 150), (-80, 225), (0, 262), (80, 225), (130, 150), (150, 30), (115, 95), (60, 120), (0, 112), (-60, 120), (-115, 95)]), GRAY)
    t.poly(pt([(60, 120), (115, 95), (150, 30), (130, 150), (80, 225), (20, 258)]), GRAY_D, 0)
    for k in range(7): t.line(pt([(-100 + k * 33, 150 + (k % 2) * 20), (-94 + k * 33, 190 + (k % 2) * 20)]), GRAY_D, 3)
    worried = eyes == "wide"; by = -112 if worried else -98
    t.line(pt([(-125, by + 14), (-80, by - 2), (-35, by + (4 if worried else 10))]), GRAY, 12)
    t.line(pt([(35, by + (4 if worried else 10)), (80, by - 2), (125, by + 14)]), GRAY, 12)
    for ex in (-78, 78):
        if eyes == "closed":
            t.arc((X(ex - 44), Y(-60), X(ex + 44), Y(-12)), 20, 160, INK, 5); continue
        top = {"half": -50, "wide": -84}.get(eyes, -74)
        t.ell((X(ex - 44), Y(top), X(ex + 44), Y(-8)), (240, 234, 222))
        pr = 8 if worried else 11; px, py = ex + look[0] * 20, (top - 8) / 2 - 2 + look[1] * 13
        t.ell((X(px - pr), Y(py - pr), X(px + pr), Y(py + pr)), (30, 20, 18), 0)
        if eyes == "half":
            t.poly(pt([(ex - 46, top - 2), (ex + 46, top - 2), (ex + 46, top + 12), (ex - 46, top + 12)]), JSK, 0); t.line(pt([(ex - 44, top + 10), (ex + 44, top + 10)]), INK, 4)
        else: t.arc((X(ex - 46), Y(top - 6), X(ex + 46), Y(-12)), 200, 340, INK, 5)
    for ex in (-78, 78): t.ell((X(ex - 60), Y(-100), X(ex + 60), Y(15)), None, 5, (36, 30, 28))  # glasses
    t.line(pt([(-18, -50), (18, -50)]), (36, 30, 28), 5)
    t.line(pt([(-10, -30), (-28, 55), (-12, 76), (24, 70)]), shade(JSK_D, 0.8), 4)
    t.poly(pt([(-62, 98), (0, 86), (62, 98), (50, 122), (0, 112), (-50, 122)]), GRAY_D)
    if mouth == "closed": t.line(pt([(-34, 140), (0, 136), (34, 140)]), (90, 40, 40), 6)
    elif mouth == "open": t.poly(pt([(-38, 130), (0, 124), (38, 130), (26, 156), (0, 162), (-26, 156)]), (80, 30, 34))
    else: t.ell((X(-26), Y(122), X(26), Y(184)), (70, 24, 30))
    # arms / props
    if pose in ("idle", "mop", "watch"):
        t.poly(pt([(-250, 330), (-320, 380), (-350, 880), (-280, 880), (-250, 520)]), OLV_D)
    if pose in ("idle", "mop", "book"):
        t.poly(pt([(250, 330), (320, 380), (350, 880), (280, 880), (250, 520)]), OLV_D)
    if pose == "mop":
        t.ell((X(150), Y(200), X(250), Y(290)), JSK); t.ell((X(-10), Y(560), X(90), Y(650)), JSK)
    if pose == "book":
        t.poly(pt([(-150, 380), (150, 380), (170, 600), (-170, 600)]), (28, 26, 32))
        t.line(pt([(-148, 386), (148, 386)]), (226, 214, 184), 6)
        for k in (-1, 1): t.ell((X(k * 160 - 50), Y(440), X(k * 160 + 50), Y(540)), JSK)
    if pose == "watch":
        t.poly(pt([(170, 360), (270, 330), (290, 160), (210, 150)]), OLV_D)
        t.ell((X(200), Y(40), X(300), Y(150)), JSK)
        t.rect((X(196), Y(140), X(296), Y(178)), (24, 24, 28), 2); t.rect((X(225), Y(128), X(268), Y(188)), (40, 44, 40), 2, 6)
    return t.done()

# ---------------------------------------------------------------- the Returner
GR, GR_D = (150, 154, 146), (108, 112, 106)
def _finger(t, pts, w=46):
    t.line(pts, INK, w + 8); t.line(pts, GR, w)
    for (x, y) in pts[1:-1]: t.arc((x - w * 0.4, y - 10, x + w * 0.4, y + 10), 200, 340, GR_D, 3)
    x, y = pts[-1]; t.ell((x - w * 0.42, y - w * 0.42, x + w * 0.42, y + w * 0.42), (20, 18, 22))

@functools.lru_cache(maxsize=4)
def big_hand():
    t = Toon(1000, 1400, sprite=True)
    t.poly([(380, 1400), (640, 1400), (660, 860), (360, 860)], GR); t.poly([(540, 1400), (640, 1400), (660, 860), (560, 860)], GR_D, 0)
    t.poly([(380, 1400), (640, 1400), (660, 860), (360, 860)], None)
    for k in range(4): t.line([(400 + k * 60, 1380), (420 + k * 55, 900)], GR_D, 3)
    t.poly([(300, 880), (720, 880), (760, 620), (700, 540), (280, 540), (250, 640)], GR)
    fingers = [[(300, 600), (210, 430), (150, 250), (110, 60)], [(400, 560), (360, 330), (340, 140), (330, -40)],
               [(510, 550), (520, 310), (530, 100), (540, -90)], [(610, 560), (660, 340), (700, 160), (740, 0)],
               [(700, 640), (810, 520), (890, 410), (960, 300)]]
    for f in fingers: _finger(t, [(x, y + 100) for x, y in f], 44)
    for k in range(5): t.line([(330 + k * 70, 700), (350 + k * 66, 860)], GR_D, 3)
    return t.done()

FW, FH = 640, 2000
@functools.lru_cache(maxsize=4)
def figure():
    t = Toon(FW, FH, sprite=True); cx = 300; BODY, BODY_D = (44, 42, 50), (30, 28, 36)
    t.poly([(cx - 70, 2000), (cx - 60, 1350), (cx - 10, 1350), (cx - 20, 2000)], BODY_D); t.poly([(cx + 20, 2000), (cx + 10, 1350), (cx + 60, 1350), (cx + 70, 2000)], BODY_D)
    t.poly([(cx - 90, 1380), (cx - 110, 520), (cx - 70, 440), (cx + 70, 440), (cx + 110, 520), (cx + 90, 1380)], BODY)
    t.poly([(cx - 22, 300), (cx + 22, 300), (cx + 26, 450), (cx - 26, 450)], BODY_D)
    t.poly([(cx - 105, 470), (cx - 140, 500), (cx - 160, 1250), (cx - 130, 1255), (cx - 100, 700)], BODY_D)  # left arm hangs
    for f in range(4): t.line([(cx - 146, 1250), (cx - 170 + f * 14, 1400 + f * 8)], GR, 5)
    t.ell((cx - 75, 110, cx + 75, 320), (60, 58, 66))
    for ex in (-28, 28): t.ell((cx + ex - 16, 190, cx + ex + 16, 214), (8, 6, 10), 2); t.ell((cx + ex - 7, 195, cx + ex + 7, 209), (236, 236, 226), 0)
    t.line([(cx - 40, 270), (cx + 40, 266)], (20, 16, 22), 4)
    return t.done()

@functools.lru_cache(maxsize=4)
def figure_arm():
    """long arm with shoulder at the sprite center (600, 600), reaching up-right, holding a book"""
    t = Toon(1200, 1200, sprite=True)
    t.poly([(590, 590), (620, 610), (900, 300), (875, 280)], (40, 38, 46))
    t.poly([(860, 250), (980, 150), (1010, 190), (900, 300)], (36, 34, 42))
    t.rect((960, 60, 1060, 200), (120, 40, 40), LW, 4)
    for f in range(3): t.line([(990, 200), (1010 + f * 18, 120 + f * 10)], GR, 6)
    return t.done()

# ---------------------------------------------------------------- props
@functools.lru_cache(maxsize=4)
def book_sprite():
    t = Toon(340, 440, sprite=True)
    t.rect((10, 10, 330, 430), (30, 28, 34), LW, 10); t.rect((300, 16, 324, 424), (222, 210, 180), 2)
    t.line([(40, 14), (40, 426)], (50, 46, 56), 4)
    return t.done()

@functools.lru_cache(maxsize=4)
def flap_sprite():
    t = Toon(420, 110, sprite=True)
    t.rect((4, 4, 416, 106), (176, 140, 70), LW, 6); t.rect((20, 18, 400, 92), None, 2, ink=(120, 92, 40))
    t.text((210, 34), "BOOK RETURN", 32, (96, 70, 30), anchor="ma")
    return t.done()

@functools.lru_cache(maxsize=4)
def fingers_sprite():
    t = Toon(300, 90, sprite=True)
    for k in range(4): t.ell((20 + k * 66, 10, 80 + k * 66, 80), JSK)
    return t.done()

# ---------------------------------------------------------------- sets
RW, RH = 1620, 2880
PEND = (300, 810, 1320)
def build_hall(lit=True):
    t = Toon(RW, RH, (46, 70, 58))
    t.vgrad((52, 78, 64), (34, 52, 44), 0, 1700)
    for x in range(0, RW, 60): t.line([(x, 0), (x, 1700)], (42, 64, 52), 3)
    t.rect((-10, 1700, RW + 10, 2060), (84, 54, 36)); t.rect((-10, 1690, RW + 10, 1720), (100, 66, 44))
    for x in range(0, RW, 180): t.rect((x + 20, 1750, x + 160, 2020), None, 3, ink=(60, 38, 26))
    for r in range(8):
        for c in range(14):
            col = (150, 140, 120) if (r + c) % 2 else (70, 64, 60)
            t.rect((c * 120 - 20, 2060 + r * 110, c * 120 + 100, 2170 + r * 110), col, 2)
    # window
    t.rect((600, 520, 1020, 1200), (30, 40, 76)); t.ell((600, 310, 1020, 730), (30, 40, 76))
    t.rect((604, 520, 1016, 700), (30, 40, 76), 0)
    t.ell((860, 420, 950, 510), (230, 226, 200), 2); t.lit("ellipse", (780, 340, 1030, 590), (40, 46, 70))
    t.line([(810, 330), (810, 1200)], INK, 8); t.line([(600, 760), (1020, 760)], INK, 8)
    t.lit("polygon", [(600, 1200), (1020, 1200), (1180, 2600), (440, 2600)], (20, 26, 44))
    # exit sign
    t.rect((710, 170, 910, 250), (20, 60, 30), LW, 6); t.text((810, 180), "EXIT", 52, (120, 255, 150), anchor="ma")
    t.lit("ellipse", (640, 100, 980, 320), (20, 90, 40))
    # shelves
    for x0 in (30, 1130):
        t.rect((x0, 420, x0 + 460, 2080), (70, 44, 30))
        for s in range(7):
            y = 520 + s * 222; t.rect((x0 + 20, y - 100, x0 + 440, y + 100), (40, 26, 20), 0); x = x0 + 24
            while x < x0 + 430:
                w = int(rng.integers(22, 46)); h = int(rng.integers(130, 190)); c = tuple(int(v) for v in rng.choice([(130, 50, 50), (50, 80, 120), (150, 120, 60), (60, 100, 70), (110, 80, 110), (180, 160, 130)]))
                c = shade(c, rng.uniform(0.7, 1.0)); t.rect((x, y + 100 - h, min(x + w, x0 + 436), y + 100), c, 2)
                t.line([(x + 6, y + 100 - h + 20), (x + w - 6, y + 100 - h + 20)], shade(c, 1.3), 3); x += w
            t.rect((x0 + 10, y + 100, x0 + 450, y + 122), (96, 62, 42), 2)
    # desk
    t.rect((480, 1700, 1140, 2200), (100, 66, 44)); t.rect((460, 1660, 1160, 1710), (120, 80, 52))
    for b in ((520, 1760, 800, 2160), (840, 1760, 1100, 2160)): t.rect(b, None, 3, ink=(70, 46, 30))
    t.rect((560, 1620, 760, 1665), (230, 226, 210), 2); t.rect((900, 1580, 1000, 1662), (60, 60, 66), 2)
    t.rect((690, 1520, 710, 1662), (170, 140, 70), 2); t.poly([(600, 1530), (800, 1530), (770, 1460), (630, 1460)], (40, 110, 70) if lit else (30, 60, 44))
    # mop bucket
    t.poly([(1180, 2300), (1420, 2300), (1390, 2560), (1210, 2560)], (210, 180, 40)); t.rect((1170, 2280, 1430, 2310), (180, 150, 30), 2)
    # pendants
    for x in PEND:
        t.line([(x, 0), (x, 300)], INK, 4)
        t.poly([(x - 110, 400), (x + 110, 400), (x + 50, 300), (x - 50, 300)], (60, 90, 70))
        if lit:
            t.ell((x - 40, 380, x + 40, 430), (255, 240, 190), 2)
            t.lit("polygon", [(x - 110, 400), (x + 110, 400), (x + 360, 1700), (x - 360, 1700)], (60, 54, 30))
            t.lit("ellipse", (x - 160, 300, x + 160, 520), (170, 150, 90))
    if lit:
        t.lit("polygon", [(600, 1530), (800, 1530), (900, 1680), (500, 1680)], (150, 140, 70)); t.lit("ellipse", (520, 1440, 880, 1720), (80, 90, 50))
        return t.done(70)
    return done_dark(t, 0.3)
HALL_L = build_hall(True); HALL_D = build_hall(False)
_yy, _xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
ZONES = [np.clip(1.4 - np.abs(_xx - x) / 520, 0, 1) for x in PEND]
s = sum(ZONES); ZONES = [z / np.maximum(s, 1e-3) for z in ZONES]

def hall_lights(n_off):
    """n_off in [0..3] (fractional allowed): how many pendant zones are dark"""
    m = np.zeros((RH, RW), np.float32)
    for i, z in enumerate(ZONES): m += z * float(np.clip(n_off - i, 0, 1))
    return K.blend(HALL_L, HALL_D, m)

def build_doorc():
    t = Toon(1296, 2304, (100, 66, 44)); t.vgrad((110, 72, 48), (84, 54, 36))
    t.rect((120, 120, 1176, 2304), (110, 72, 48))
    t.rect((260, 200, 1036, 820), (60, 70, 96)); t.vgrad((70, 80, 110), (40, 46, 70), 210, 810)
    t.rect((260, 200, 1036, 820), None, 6)
    for k in range(9): t.line([(300 + k * 80, 220), (260 + k * 90, 800)], (76, 88, 118), 3)
    t.rect((260, 1500, 1036, 2200), None, 4, ink=(70, 46, 30))
    t.rect((400, 1160, 900, 1340), (150, 116, 56), LW, 8); t.rect((440, 1195, 860, 1305), (6, 4, 8))
    t.rect((-10, 2200, 1306, 2304), (70, 64, 60))
    # the note
    t.poly([(380, 890), (920, 870), (930, 1120), (390, 1140)], (236, 232, 214))
    t.text((655, 905), "DO NOT OPEN", 58, (170, 30, 30), font=NOTE_F, anchor="ma")
    t.text((655, 975), "THE SLOT AFTER", 50, (170, 30, 30), font=NOTE_F, anchor="ma")
    t.text((655, 1040), "MIDNIGHT!", 58, (170, 30, 30), font=NOTE_F, anchor="ma")
    for (x, y) in ((380, 880), (900, 862)): t.rect((x - 30, y - 14, x + 50, y + 20), (220, 214, 170), 0)
    return t.done()
DOORC = build_doorc()
SLOT = (440, 1195, 860, 1305)

def build_clock():
    t = Toon(1296, 2304, (52, 78, 64)); t.vgrad((52, 78, 64), (30, 46, 38))
    for x in range(0, 1296, 60): t.line([(x, 0), (x, 2304)], (44, 66, 54), 3)
    cx, cy, r = 648, 1050, 420
    t.ell((cx - r - 40, cy - r - 40, cx + r + 40, cy + r + 40), (70, 50, 34), 6); t.ell((cx - r, cy - r, cx + r, cy + r), (238, 232, 214), 4)
    for k in range(12):
        a = np.radians(k * 30); x, y = cx + np.sin(a) * (r - 70), cy - np.cos(a) * (r - 70)
        t.text((x, y - 36), str(k or 12), 64, (40, 34, 30), font=K.FONT_SB, anchor="ma")
    for (ang, ln, w) in ((60, 220, 22), (0, 320, 14)):
        a = np.radians(ang); t.line([(cx, cy), (cx + np.sin(a) * ln, cy - np.cos(a) * ln)], (30, 26, 24), w)
    t.ell((cx - 22, cy - 22, cx + 22, cy + 22), (30, 26, 24))
    t.lit("ellipse", (cx - r, cy - r, cx + r, cy + r), (30, 26, 14))
    return t.done()
CLOCK = build_clock()

def build_floor():
    t = Toon(RW, RH, (100, 66, 44))
    t.vgrad((110, 72, 48), (90, 58, 40), 0, 1100); t.rect((200, 0, 1420, 1100), (110, 72, 48))
    t.rect((540, 560, 1080, 740), (150, 116, 56), LW, 8); t.rect((580, 600, 1040, 700), (6, 4, 8))
    t.rect((-10, 1060, RW + 10, 1110), (60, 40, 28))
    for r in range(12):
        for c in range(9):
            col = (150, 140, 120) if (r + c) % 2 else (70, 64, 60); x0 = c * 190 - 40; y0 = 1110 + r * 160
            t.rect((x0, y0, x0 + 190, y0 + 160), col, 2)
    t.lit("ellipse", (100, 1200, 1500, 2600), (36, 34, 30))
    return t.done()
FLOOR = build_floor()

def build_bookc():
    t = Toon(1296, 2304, (120, 110, 96))
    for r in range(6):
        for c in range(4):
            col = (150, 140, 120) if (r + c) % 2 else (70, 64, 60); t.rect((c * 380 - 100, r * 420 - 60, c * 380 + 280, r * 420 + 360), col, 3)
    t.poly([(330, 620), (980, 560), (1040, 1620), (380, 1700)], (30, 28, 34))
    t.poly([(980, 560), (1020, 572), (1084, 1610), (1040, 1620)], (222, 210, 180))
    t.line([(390, 640), (440, 1690)], (52, 48, 58), 5)
    for k in range(4): t.ell((640 + k * 46 - 20, 900 + k * 30, 640 + k * 46 + 24, 980 + k * 34), (66, 66, 70), 0)
    t.lit("ellipse", (200, 400, 1100, 1900), (24, 22, 20))
    return t.done()
BOOKC = build_bookc()

def build_page():
    t = Toon(1296, 2304, (40, 30, 24)); t.vgrad((50, 38, 30), (26, 20, 16))
    t.rect((70, 260, 1226, 2060), (50, 34, 26), LW, 20)
    t.rect((110, 290, 648, 2030), (232, 220, 188), 2); t.rect((648, 290, 1186, 2030), (226, 214, 182), 2)
    t.poly([(600, 290), (648, 290), (648, 2030), (600, 2030)], (200, 186, 152), 0); t.poly([(648, 290), (690, 290), (690, 2030), (648, 2030)], (196, 182, 148), 0)
    t.line([(648, 290), (648, 2030)], INK, 3)
    for y in range(420, 2000, 80):
        t.line([(150, y), (610, y)], (200, 190, 170), 2); t.line([(690, y), (1150, y)], (196, 186, 166), 2)
    return t.done()
PAGE = build_page()

HF = ImageFont.truetype(HAND_F, 60)
ENTRIES = [  # (page x, y, text, color)
    (150, 380, "10:14 PM. He mops the children's room.", (60, 40, 30)),
    (150, 700, "1:52 AM. He eats his sandwich at the front desk.", (60, 40, 30)),
    (150, 1100, "2:03 AM. He reads this. He doesn't know he already let me in.", (90, 20, 20)),
    (690, 380, "2:05 AM. The lights go out, so he doesn't have to see me.", (12, 10, 12)),
    (690, 1180, "2:59 AM. He thinks this door locks from the inside.", (12, 10, 12)),
]
def _wrap(txt, width=450):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); lines, cur = [], ""
    for w in txt.split():
        if d.textlength((cur + " " + w).strip(), font=HF) > width and cur: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return lines + [cur]

@functools.lru_cache(maxsize=512)
def entry_img(i, n=None):
    x, y, txt, col = ENTRIES[i]; lines = _wrap(txt); n = len(txt) if n is None else n
    img = Image.new("RGBA", (500, 84 * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img); left = n
    for k, ln in enumerate(lines):
        if left <= 0: break
        d.text((4, 10 + k * 84), ln[:left], font=HF, fill=col); left -= len(ln) + 1
    a = np.array(img); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255

def page_with(entries, alpha=None, partial=None):
    lay = PAGE.copy()
    for i in entries:
        rgb, m = entry_img(i); x, y = ENTRIES[i][:2]; a = 1.0 if alpha is None else alpha.get(i, 1.0)
        lay[y:y + m.shape[0], x:x + m.shape[1]] = K.blend(lay[y:y + m.shape[0], x:x + m.shape[1]], rgb, m * a)
    if partial:
        i, n = partial; rgb, m = entry_img(i, n); x, y = ENTRIES[i][:2]
        lay[y:y + m.shape[0], x:x + m.shape[1]] = K.blend(lay[y:y + m.shape[0], x:x + m.shape[1]], rgb, m)
    return lay

def build_watch():
    t = Toon(1296, 2304, (30, 40, 34)); t.vgrad((40, 56, 46), (20, 26, 22))
    t.poly([(-100, 1700), (300, 2400), (1000, 1500), (700, 1000)], JSK); t.poly([(-100, 1700), (300, 2400), (220, 2400), (-100, 1880)], JSK_D, 0)
    t.poly([(-200, 1880), (200, 2500), (-200, 2500)], OLV)
    t.poly([(380, 1300), (900, 900), (1100, 1180), (580, 1580)], (24, 24, 28))
    t.rect((440, 940, 960, 1460), (34, 34, 40), LW, 60); t.rect((500, 1010, 900, 1390), (120, 150, 120), LW, 20)
    t.text((700, 1110), "2:03", 140, (24, 30, 24), font=K.FONT_B, anchor="ma"); t.text((840, 1300), "AM", 50, (24, 30, 24), anchor="ma")
    t.lit("ellipse", (420, 950, 980, 1450), (40, 60, 40))
    return t.done()
WATCH = build_watch()

def build_aisle():
    t = Toon(1296, 2304, (30, 30, 36)); vx, vy = 648, 1000
    t.rect((400, 500, 896, 1300), (40, 54, 46)); t.rect((-10, 1300, 1306, 2304), (60, 56, 52))
    for k in range(10): t.line([(vx + (k - 4.5) * 40, 1300), (vx + (k - 4.5) * 400, 2304)], (48, 44, 40), 3)
    for side in (-1, 1):
        xo, xi = (0, 400) if side < 0 else (1296, 896)
        t.poly([(xo, 0), (xi, 500), (xi, 1300), (xo, 2304)], (64, 42, 30))
        for s in range(8):
            f = s / 8; yo = 80 + s * 270; yi = 520 + s * 98
            t.line([(xo, yo), (xi, yi)], (90, 60, 40), 8)
            for b in range(14):
                u = b / 14; x = xo + (xi - xo) * u; y_top = (yo + (yi - yo) * u); hgt = (220 - 150 * u)
                c = tuple(int(v) for v in rng.choice([(120, 50, 50), (50, 76, 110), (140, 110, 60), (60, 96, 66), (100, 76, 100)]))
                t.poly([(x, y_top - hgt), (x + side * -(26 - 18 * u), y_top - hgt + 4), (x + side * -(26 - 18 * u), y_top), (x, y_top)], c, 1)
    t.rect((568, 560, 728, 620), (20, 60, 30), 2); t.text((648, 566), "EXIT", 40, (120, 255, 150), anchor="ma")
    t.lit("ellipse", (380, 380, 916, 900), (20, 110, 50)); t.lit("polygon", [(420, 620), (876, 620), (1100, 1600), (200, 1600)], (10, 40, 18))
    return done_dark(t, 0.4, 80)
AISLE = build_aisle()

def build_closet():
    t = Toon(1296, 2304, (60, 58, 54)); t.vgrad((64, 62, 58), (40, 38, 36), 0, 1700)
    t.rect((-10, 1700, 1306, 2304), (70, 66, 60))
    for s in range(4):
        y = 360 + s * 330; t.rect((60, y, 940, y + 26), (110, 90, 66), 2)
        x = 90
        while x < 900:
            w = int(rng.integers(70, 140)); h = int(rng.integers(120, 260)); c = tuple(int(v) for v in rng.choice([(180, 60, 60), (60, 120, 170), (220, 210, 190), (90, 150, 90), (200, 170, 60)]))
            if rng.random() < 0.5: t.rect((x, y - h, x + w, y), c, LW, 10); t.rect((x + w * 0.3, y - h - 30, x + w * 0.7, y - h), (40, 40, 44), 2)
            else: t.rect((x, y - h * 0.7, x + w * 1.2, y), (170, 130, 80), LW); t.line([(x, y - h * 0.4), (x + w * 1.2, y - h * 0.4)], (130, 96, 56), 3)
            x += w + 30
    t.rect((980, 120, 1296, 2000), (100, 66, 44)); t.rect((960, 100, 990, 2000), (80, 52, 34), 2)
    t.ell((1010, 1090, 1080, 1160), (170, 140, 70))
    t.poly([(700, 1820), (980, 1820), (950, 2100), (730, 2100)], (210, 180, 40))
    t.line([(820, 1820), (900, 600)], (150, 110, 66), 12)
    t.lit("ellipse", (100, 700, 1000, 2100), (90, 70, 40))
    return done_dark(t, 0.55, 90)
CLOSET = build_closet()

def build_knob():
    t = Toon(1296, 2304, (90, 60, 40)); t.vgrad((96, 64, 42), (60, 40, 28))
    for x in range(0, 1296, 160): t.line([(x, 0), (x + 30, 2304)], (80, 52, 36), 4)
    t.rect((460, 700, 836, 1500), (150, 120, 60), LW, 30); t.ell((558, 1100, 738, 1280), (6, 4, 8), 2)
    t.lit("ellipse", (100, 500, 1100, 1700), (70, 50, 20))
    return done_dark(t, 0.6, 80)
KNOBSET = build_knob()

@functools.lru_cache(maxsize=4)
def knob_sprite():
    t = Toon(600, 600, sprite=True)
    t.ell((40, 40, 560, 560), (180, 146, 70)); t.ell((80, 60, 360, 300), (220, 190, 120), 0)
    t.ell((40, 40, 560, 560), None)
    t.rect((260, 70, 340, 530), (150, 118, 54), 2, 20)
    return t.done()
