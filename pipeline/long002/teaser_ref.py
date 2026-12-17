"""20-second teaser: THE EMPTY CHAIR (supernatural / séance). Official realtoon style, landscape.
Cast: Maya Brooks (skeptic, deep brown skin, curvy), Mrs. Halloran (elderly medium, fair, heavy), Teo (tan, buff), Jun (olive, slim)."""
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R
from rt2 import Canvas, spline, sh

TL, SUBS = K.build_subs("vo/timeline.json")
DUR = 20.6
SW, SH = 2400, 1350
ST = R.SKIN_TONES; HC = R.HAIR_COLORS
MAYA = R.Look(female=True, skin=ST["deep_brown"], hair=HC["black"], hair_style="long", top=(70, 60, 92), top_style="sweater", lips=(132, 62, 70), build="curvy", iris=(70, 46, 30))
MAYA_G = R.Look(female=True, skin=(170, 176, 180), hair=HC["black"], hair_style="long", top=(70, 60, 92), top_style="sweater", build="curvy", monster=True)
MED = R.Look(female=True, skin=ST["porcelain"], hair=HC["white"], hair_style="long", top=(40, 34, 40), top_style="coat", top2=(120, 30, 40), age=74, build="heavy", lips=(150, 90, 96), tired=True, iris=(120, 140, 150))
TEO = R.Look(female=False, skin=ST["tan"], hair=HC["dark_brown"], hair_style="short", top=(54, 70, 62), top_style="tshirt", build="buff")
JUN = R.Look(female=False, skin=ST["olive"], hair=HC["black"], hair_style="messy", top=(150, 130, 100), top_style="jacket", top2=(220, 216, 206), build="slim")

# ---------------------------------------------------------------- sets
def build_house():
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (20, 24, 40), 0, smooth=False)
    for k in range(40): c.ell(((k * 263) % SW, (k * 97) % 500, (k * 263) % SW + 4, (k * 97) % 500 + 4), (200, 200, 214))
    c.ell((1820, 120, 1980, 280), (226, 224, 206), 1.5)
    c.shape([(0, 1040), (SW, 1000), (SW, SH), (0, SH)], (30, 34, 34), 1.5, smooth=False)                    # lawn
    HSE, TRIM = (58, 54, 62), (120, 112, 110)
    c.shape([(700, 1060), (700, 520), (960, 300), (1220, 520), (1220, 1060)], HSE, 2.6, smooth=False)        # main gable
    c.shape([(1220, 1060), (1220, 600), (1640, 600), (1640, 1060)], HSE, 2.6, smooth=False)                  # wing
    c.shape([(1180, 610), (1430, 420), (1680, 610)], (44, 40, 48), 2.6, smooth=False)
    c.shape([(520, 1060), (520, 440), (640, 440), (640, 1060)], HSE, 2.6, smooth=False)                      # turret
    c.shape([(500, 450), (580, 250), (660, 450)], (44, 40, 48), 2.6, smooth=False); c.stroke([(580, 250), (580, 200)], 3)
    for y in range(560, 1060, 26): c.stroke([(700, y), (1220, y)], 0.8, (50, 46, 54)); c.stroke([(1220, y + 13), (1640, y + 13)], 0.8, (50, 46, 54))
    c.shape([(700, 520), (960, 300), (1220, 520)], None, 2.6, smooth=False)
    for k in range(9): c.stroke([(720 + k * 28, 506 - k * 22), (728 + k * 28, 520 - k * 22)], 1.2, TRIM)     # gingerbread trim
    def window(x, y, w, h, lit=False):
        c.shape([(x - 8, y - 8), (x + w + 8, y - 8), (x + w + 8, y + h + 8), (x - 8, y + h + 8)], TRIM, 1.8, smooth=False)
        c.shape([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], (236, 190, 110) if lit else (24, 28, 40), 1.4, smooth=False)
        c.stroke([(x + w / 2, y), (x + w / 2, y + h)], 2, TRIM); c.stroke([(x, y + h / 2), (x + w, y + h / 2)], 2, TRIM)
    window(860, 560, 200, 220, True); window(1320, 700, 120, 160); window(1480, 700, 120, 160); window(545, 560, 70, 140); window(545, 780, 70, 140)
    c.shape([(780, 860), (1140, 860), (1160, 900), (760, 900)], (70, 64, 70), 2, smooth=False)               # porch roof
    for x in (790, 960, 1130): c.stroke([(x, 900), (x, 1060)], 4, TRIM)
    c.shape([(900, 920), (1020, 920), (1020, 1060), (900, 1060)], (40, 28, 26), 1.8, smooth=False)            # door
    for x in range(0, SW, 60): c.stroke([(x, 1120), (x, 1050)], 3, (24, 24, 26)); c.stroke([(x - 6, 1050), (x, 1036), (x + 6, 1050)], 2, (24, 24, 26))
    c.stroke([(0, 1080), (SW, 1080)], 3, (24, 24, 26))
    for bx in (220, 2100):  # bare trees
        c.stroke([(bx, 1100), (bx + 10, 700), (bx - 30, 500)], 14, (22, 20, 22)); c.stroke([(bx + 8, 820), (bx + 120, 640), (bx + 180, 600)], 8, (22, 20, 22))
        c.stroke([(bx, 740), (bx - 120, 600)], 7, (22, 20, 22)); c.stroke([(bx - 20, 560), (bx + 40, 430)], 5, (22, 20, 22))
    rgb, _ = c.done()
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    glow = np.exp(-(((xx - 960) / 260) ** 2 + ((yy - 670) / 220) ** 2))[..., None] * np.array([60, 40, 12], np.float32)
    fog = np.clip((yy - 900) / 450, 0, 1)[..., None] * np.array([40, 44, 52], np.float32)
    return np.clip(rgb.astype(np.float32) + glow + fog, 0, 255).astype(np.uint8)

def build_parlor():
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (40, 52, 44), 0, smooth=False)                             # green damask wall
    for x in range(40, SW, 120):
        for y in range(40, 760, 120): c.shape([(x, y - 24), (x + 16, y), (x, y + 24), (x - 16, y)], (50, 64, 54), 0, smooth=False)
    c.shape([(0, 760), (SW, 760), (SW, SH), (0, SH)], (66, 42, 30), 2, smooth=False)                          # wood panelling
    for x in range(0, SW, 160): c.shape([(x + 16, 790), (x + 144, 790), (x + 144, 1000), (x + 16, 1000)], (74, 48, 34), 1.2, smooth=False)
    c.shape([(0, 750), (SW, 750), (SW, 772), (0, 772)], (90, 60, 40), 1.6, smooth=False)
    # oval portrait of a woman (old painting)
    c.ell((260, 140, 560, 520), (96, 72, 40), 2.6); c.ell((286, 168, 534, 492), (60, 54, 50), 1.6)
    c.shape([(330, 492), (360, 380), (410, 350), (460, 380), (490, 492)], (40, 34, 40), 1.4); c.ell((372, 236, 448, 336), (190, 172, 150), 1.4)
    c.shape([(368, 260), (380, 210), (440, 210), (452, 260), (446, 330), (464, 380), (356, 380), (374, 330)], (40, 30, 30), 1.2)
    # heavy curtains with tassels
    for x0 in (1700, 2180):
        c.shape([(x0 - 110, 60), (x0 + 110, 60), (x0 + 130, 900), (x0 + 60, 880), (x0, 905), (x0 - 60, 880), (x0 - 130, 900)], (98, 28, 34), 2.2, smooth=False)
        for k in range(5): c.stroke([(x0 - 80 + k * 40, 70), (x0 - 90 + k * 45, 890)], 1.4, (70, 18, 24))
        c.stroke([(x0 - 120, 520), (x0 + 120, 540)], 5, (170, 140, 70)); c.ell((x0 + 110, 530, x0 + 140, 580), (170, 140, 70), 1.2)
    c.shape([(1810, 80), (2070, 80), (2070, 860), (1810, 860)], (18, 22, 36), 2, smooth=False)                # window between them
    # grandfather clock
    c.shape([(760, 200), (900, 200), (900, 980), (760, 980)], (60, 36, 26), 2.2, smooth=False); c.ell((774, 220, 886, 332), (220, 210, 186), 1.6)
    c.stroke([(830, 276), (830, 240)], 2.4); c.stroke([(830, 276), (856, 290)], 2.0)
    c.shape([(800, 420), (860, 420), (860, 860), (800, 860)], (40, 24, 18), 1.4, smooth=False); c.stroke([(830, 430), (830, 760)], 2, (190, 160, 90)); c.ell((812, 750, 848, 786), (200, 170, 90), 1.4)
    # chandelier (unlit)
    c.stroke([(1200, 0), (1200, 120)], 3); c.shape([(1080, 120), (1320, 120), (1280, 170), (1120, 170)], (110, 90, 50), 1.8, smooth=False)
    for x in (1100, 1160, 1240, 1300): c.stroke([(x, 120), (x, 90)], 4, (220, 216, 200))
    rgb, _ = c.done(); return rgb

def build_table():
    """round table with lace cloth, three candles, the spirit board - drawn as a foreground sprite over the seated cast"""
    c = Canvas(SW, 520); y0 = 120
    c.shape([(-60, y0 + 40), (300, y0), (2100, y0), (2460, y0 + 40), (2460, 520), (-60, 520)], (176, 166, 150), 2.4)
    for x in range(-40, SW + 40, 60): c.shape([(x, 470), (x + 30, 500), (x + 60, 470)], (176, 166, 150), 1.4)
    for x in range(0, SW, 60): c.ell((x + 20, 380, x + 40, 400), (200, 192, 176), 0)
    # board
    c.shape([(900, y0 + 30), (1500, y0 + 30), (1540, y0 + 200), (860, y0 + 200)], (150, 112, 70), 2, smooth=False)
    for k in range(13): c.stroke([(940 + k * 38, y0 + 80 + abs(k - 6) * 3), (950 + k * 38, y0 + 88 + abs(k - 6) * 3)], 1.6, (50, 30, 20))
    c.shape([(1160, y0 + 120), (1200, y0 + 100), (1240, y0 + 120), (1200, y0 + 170)], (220, 206, 176), 1.6); c.ell((1188, y0 + 116, 1212, y0 + 140), (120, 150, 160), 1.0)
    CAND = []
    for x in (560, 1200, 1840):
        c.shape([(x - 26, y0 - 120), (x + 26, y0 - 120), (x + 26, y0 + 10), (x - 26, y0 + 10)], (236, 230, 210), 1.8, smooth=False)
        c.shape([(x - 40, y0 + 10), (x + 40, y0 + 10), (x + 50, y0 + 30), (x - 50, y0 + 30)], (150, 120, 60), 1.6, smooth=False)
        c.shape([(x - 26, y0 - 120), (x - 10, y0 - 110), (x - 12, y0 - 90), (x - 26, y0 - 96)], (236, 230, 210), 0); CAND.append((x, y0 - 120))
    rgb, m = c.done(); return rgb, m, CAND

def build_board():
    """close-up of the spirit board (fictional, generic)"""
    c = Canvas(SW, SH); WOOD = (156, 116, 72)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (70, 50, 36), 0, smooth=False)
    c.shape([(120, 100), (2280, 100), (2280, 1250), (120, 1250)], WOOD, 3, smooth=False)
    for k in range(30): c.stroke([(120, 130 + k * 38), (2280, 140 + k * 38 + (k % 3) * 4)], 1, sh(WOOD, 0.9))
    F = ImageFont.truetype(K.FONT_SB, 120 * 3); Fs = ImageFont.truetype(K.FONT_SB, 90 * 3)
    POS = {}
    def arc(letters, cy, rad):
        n = len(letters)
        for i, ch in enumerate(letters):
            a = math.pi * (0.82 - 0.64 * i / (n - 1)); x = 1200 + rad * math.cos(a); y = cy - rad * 0.32 * math.sin(a)
            c.d.text((x * 3, y * 3), ch, font=F, fill=(40, 24, 16, 255), anchor="mm"); POS[ch] = (x, y)
    arc("ABCDEFGHIJKLM", 640, 820); arc("NOPQRSTUVWXYZ", 850, 760)
    for i, ch in enumerate("1234567890"): c.d.text(((560 + i * 140) * 3, 980 * 3), ch, font=Fs, fill=(40, 24, 16, 255), anchor="mm")
    c.d.text((330 * 3, 230 * 3), "YES", font=F, fill=(40, 24, 16, 255), anchor="mm"); c.d.text((2070 * 3, 230 * 3), "NO", font=F, fill=(40, 24, 16, 255), anchor="mm")
    c.d.text((1200 * 3, 1150 * 3), "GOOD BYE", font=Fs, fill=(40, 24, 16, 255), anchor="mm")
    c.ell((180, 300, 300, 420), (220, 190, 100), 2); c.ell((2100, 300, 2220, 420), (200, 200, 190), 2); c.ell((2126, 296, 2236, 406), WOOD, 0)   # sun + moon
    rgb, _ = c.done(); return rgb, POS

def build_planchette():
    c = Canvas(420, 460)
    c.shape([(210, 20), (360, 150), (400, 320), (300, 440), (120, 440), (20, 320), (60, 150)], (230, 216, 190), 3)
    c.ell((150, 110, 270, 230), (120, 150, 160), 2.4); c.ell((170, 128, 200, 158), (220, 236, 240), 0)
    for (x, y) in ((110, 400), (310, 400), (210, 60)): c.ell((x - 14, y - 14, x + 14, y + 14), (60, 50, 40), 1.4)
    return c.done()

def build_chair():
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (30, 26, 28), 0, smooth=False)
    c.shape([(860, 180), (1540, 180), (1500, 900), (900, 900)], (80, 30, 34), 3)                       # tall upholstered back
    for k in range(4):
        for j in range(5): c.ell((960 + j * 110, 280 + k * 150, 980 + j * 110, 300 + k * 150), (60, 20, 24), 1)
    c.shape([(820, 900), (1580, 900), (1620, 980), (780, 980)], (70, 44, 30), 3, smooth=False)       # seat
    for x in (820, 1560): c.stroke([(x, 980), (x, 1300)], 16, (60, 38, 26))
    c.shape([(1080, 1010), (1320, 1010), (1320, 1100), (1080, 1100)], (236, 230, 214), 2, smooth=False)   # place card on the table edge
    c.d.text((1200 * 3, 1055 * 3), "MAYA", font=ImageFont.truetype(R.FONT if hasattr(R, "FONT") else K.FONT_SB, 54 * 3), fill=(40, 30, 30, 255), anchor="mm")
    rgb, _ = c.done(); return rgb

HOUSE, PARLOR = build_house(), build_parlor()
def _chair_spr():
    c = Canvas(680, 820)
    c.shape([(40, 0), (640, 0), (600, 720), (80, 720)], (80, 30, 34), 3)
    for k in range(4):
        for j in range(5): c.ell((120 + j * 110, 90 + k * 150, 140 + j * 110, 110 + k * 150), (60, 20, 24), 1)
    c.shape([(0, 720), (680, 720), (680, 800), (0, 800)], (70, 44, 30), 3, smooth=False)
    return c.done()
CHAIR_SPR = _chair_spr()
TAB_RGB, TAB_M, CANDLES = build_table(); BOARD, POS = build_board(); PLAN = build_planchette(); CHAIR = build_chair()
PARLOR, HOUSE, BOARD, CHAIR = (X.enrich_set(v) for v in (PARLOR, HOUSE, BOARD, CHAIR))
SPEECH = X.Speech(np.load("vo/vo.npy"))
LN = TL["lines"]

def V(lay, c): return K.cam(lay, *c)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def person(lay, look, hx, hy, sc, t, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", ph=0.0, alpha=1.0, blink=True):
    e = X.blink_eyes(eyes, t, ph) if blink else eyes
    spr = R.person(look, pose, e, mouth, X.eye_darts(lk, t, ph, 0.15), brows)
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph), alpha)

def candles(lay, t, lit=1.0, yoff=0):
    if lit <= 0: return lay
    for i, (x, y) in enumerate(CANDLES):
        fl = 1 + 0.12 * math.sin(t * 13 + i * 2) + 0.06 * math.sin(t * 31 + i)
        yy = y + yoff
        cv2.ellipse(lay, (int(x), int(yy - 26 * fl)), (int(12 * fl), int(30 * fl)), 0, 0, 360, (255, 210, 120), -1, cv2.LINE_AA)
        cv2.ellipse(lay, (int(x), int(yy - 20 * fl)), (5, 14), 0, 0, 360, (255, 250, 230), -1, cv2.LINE_AA)
    return lay

def candle_light(fr, t, cx, cy, strength=1.0):
    fl = 1 + 0.08 * math.sin(t * 9) + 0.05 * math.sin(t * 23)
    h, w = fr.shape[:2]; yy, xx = np.mgrid[0:h // 4, 0:w // 4].astype(np.float32)
    m = np.exp(-(((xx - cx / 4) / (w / 4 * 0.42 * fl)) ** 2 + ((yy - cy / 4) / (h / 4 * 0.6 * fl)) ** 2))
    m = cv2.resize(m, (w, h))[..., None]
    return np.clip(fr.astype(np.float32) * (0.35 + 0.75 * m * strength) + m * np.array([46, 26, 4], np.float32) * strength, 0, 255).astype(np.uint8)

SEAT = [(MED, 1200, 560, 0.62, 3.1), (TEO, 600, 600, 0.6, 1.7), (JUN, 1800, 600, 0.58, 0.9)]
def parlor(t, lit=1.0, maya_x=None):
    lay = PARLOR.copy()
    for (lk, x, y, sc, ph) in SEAT:
        e = "half" if lk is MED else "open"
        person(lay, lk, x, y, sc, t, e, "closed", (0, 0.3) if lk is MED else (0.5 if x < 1200 else -0.5, 0), ph=ph)
    if maya_x is not None: person(lay, MAYA, maya_x, 600, 0.6, t, "open", "smile", (0.3, 0), ph=2.2)
    X.put_actor(lay, CHAIR_SPR, 2120 - 340 * 0.5, 300, 0.5, (1, 1, 0, 0), shadow=0.3)   # the empty chair
    TAB = (TAB_RGB, TAB_M); X.put_actor(lay, TAB, 0, SH - 520, 1.0, (1, 1, 0, 0), shadow=0.0)
    return candles(lay, t, lit, SH - 520)

def render(t):
    tint = (0.9, 0.88, 0.95); red = 0.0; cl = None
    if t < 3.75:   # the house on Hollow Street
        u = t / 3.75; fr = V(HOUSE, mv((1200, 640, 2400), (960, 660, 1500), u)); tint = (0.82, 0.86, 1.0)
        if t < 0.5: fr = fade(fr, t / 0.5)
    elif t < 6.6:  # the séance table: four of them + one empty chair
        u = (t - 3.75) / 2.85; lay = parlor(t, maya_x=240)
        fr = V(lay, mv((1200, 700, 2400), (1250, 700, 2150), u)); cl = (0.5, 0.62)
    elif t < 9.3:  # Maya, smug, hidden camera in her hand
        u = (t - 6.6) / 2.7; lay = PARLOR.copy(); lay = X.dof(lay, 900)
        person(lay, MAYA, 1200, 640, 1.0, t, "half", "smile", (0.6, 0.2), "raised", pose="idle", ph=2.2)
        fr = V(lay, mv((1200, 720, 1250), (1220, 700, 1050), u)); cl = (0.5, 0.55)
    elif t < 11.9:  # the planchette spells M-A-Y-A
        u = (t - 9.3) / 2.6; lay = BOARD.copy(); seq = "MAYA"; k = min(3, int(u * 4.2)); su = ease(min(1, (u * 4.2 - k) * 1.6))
        p0 = POS[seq[max(0, k - 1)]] if k > 0 else (1200, 1000); p1 = POS[seq[k]]
        px, py = lerp(p0[0], p1[0], su), lerp(p0[1], p1[1], su)
        X.put_actor(lay, PLAN, px - 210 * 0.9, py - 190 * 0.9, 0.9, (1, 1, 0, 0), rot=6 * math.sin(t * 3), shadow=0.6)
        for hx in (-120, 120): pass
        fr = V(lay, mv((1200, 640, 2400), (1200, 600, 2150), u)); cl = (0.5, 0.45)
    elif t < 13.95:  # the medium speaks - candles gutter and die
        u = (t - 11.9) / 2.05; lay = PARLOR.copy(); lay = X.dof(lay, 900)
        person(lay, MED, 1200, 600, 1.0, t, "half" if t < 12.6 else "wide", "talk" if SPEECH.level(t) > 0.14 else "closed", (0, 0), "worried", ph=3.1, blink=False)
        fr = V(lay, mv((1200, 660, 1200), (1200, 600, 900), u)); cl = (0.5, 0.5); tint = (0.86, 0.84, 0.95)
        if t > 13.4: fr = fade(fr, 1 - 0.75 * ease((t - 13.4) / 0.5))
    elif t < 16.25:  # darkness: something behind Maya
        u = (t - 13.95) / 2.3; lay = PARLOR.copy(); lay = (lay * 0.35).astype(np.uint8)
        ga = ease((t - 14.6) / 1.0) * 0.75 if t < 15.4 else 0.9
        person(lay, MAYA_G, 1420, 520, 1.0, t, "open", "closed", (0, 0), alpha=ga, ph=0.3, blink=False)
        person(lay, MAYA, 1100, 640, 1.0, t, "wide", "gasp" if t > 15.4 else "closed", (1, 0), "worried", ph=2.2)
        fr = V(lay, mv((1240, 640, 1500), (1260, 600, 1200), u)); tint = (0.7, 0.74, 0.9); cl = (0.45, 0.5)
        if 15.4 <= t < 15.47: fr = cv2.add(fr, np.full_like(fr, 170))
        if t > 15.4: fr = K.shake and cv2.warpAffine(fr, np.float32([[1, 0, 14 * math.sin(t * 80)], [0, 1, 10 * math.cos(t * 70)]]), (W, H))
    elif t < 17.95:  # the empty chair, set for her
        u = (t - 16.25) / 1.7; lay = CHAIR.copy()
        fr = V(lay, mv((1200, 760, 1600), (1200, 860, 1100), u)); tint = (0.85, 0.8, 0.86); cl = (0.5, 0.55)
    else:          # title card
        u = t - 17.95; im = Image.new("RGB", (W, H), (8, 6, 10)); d = ImageDraw.Draw(im)
        d.text((W / 2, 360), "THE EMPTY CHAIR", font=ImageFont.truetype(K.FONT_SB, 130), fill=(226, 220, 214), anchor="mm")
        d.text((W / 2, 520), "a new Night Shift Tales story", font=ImageFont.truetype(K.FONT_B, 48), fill=(200, 30, 30), anchor="mm")
        d.text((W / 2, 610), "coming soon", font=ImageFont.truetype(K.FONT_B, 40), fill=(170, 166, 160), anchor="mm")
        fr = np.array(im); fr = fade(fr, min(1, u / 0.5)) if u < 0.5 else fr
        if t > DUR - 0.4: fr = fade(fr, (DUR - t) / 0.4)
        return K.finish(fr, t)
    fr = K.grade(fr, tint=tint, red=red)
    if cl and t < 13.95: fr = candle_light(fr, t, cl[0] * W, cl[1] * H, 1.0)
    fr = X.film(fr); fr = X.moody(fr, dark=0.4)
    if t > 13.95 and t < 16.25: pass
    fr = X.bloom(fr)
    for s0 in (3.75, 6.6, 9.3, 11.9, 16.25):
        if s0 <= t < s0 + 0.18: fr = fade(fr, 0.3 + 0.7 * (t - s0) / 0.18)
    if 17.6 < t < 17.95: fr = fade(fr, (17.95 - t) / 0.35)
    show = not (15.35 <= t < 15.9)
    return K.finish(fr, t, SUBS if show else None)

def audio():
    from mix import Mix
    m = Mix(DUR, 13); t = m.t
    m.drone(46, 0.4, gaps=[(17.95, DUR, 0.5)]); m.wind(0, 3.9, 0.3)
    m.ticks(3.8, 13.9, 1.0, 0.22)                                   # the grandfather clock
    m.add(m.bp(m.noise(), 400, 1200) * m.env(3.8, 13.9, 0.5, 0.3), 0.02)   # candle hiss
    for i, s in enumerate((9.5, 10.1, 10.7, 11.3)): m.knock(s, 1, 0, 0.18)   # planchette taps
    m.whisper_tex(9.4, 13.9, 0.14); m.heartbeat(13.95, 15.4, 0.5); m.riser(14.2, 15.4, 0.1)
    m.whoosh(13.6, 0.5, 0.4)                                        # candles blown out
    m.sting(15.4, 16.9, 0.45, (1180, 1251, 1663, 1777)); m.boom(15.4, 0.8)
    m.creak(16.4, 1.3, 0.3); m.boom(17.95, 0.6); m.sting(17.95, 19.8, 0.18, (220, 233, 311))
    m.write("vo/vo.npy", "audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "stills": K.contact(render, sys.argv[2:], "contact.jpg")
    else:
        audio(); K.encode(render, [(0, 6.6), (6.6, 13.95), (13.95, DUR)], "work", "/tmp/claude-0/the-empty-chair-teaser.mp4", "audio.wav")
