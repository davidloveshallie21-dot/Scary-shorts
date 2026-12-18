"""Ep 8 - DON'T KNOCK THEM DOWN: cast, sets and props (official realtoon style, vertical Short).
Palette: sage + gold afternoon at the trailhead, rust-orange late afternoon on the climb, slate-blue fog at dusk."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K, toonfx as X, realtoon as R, entities as E, lowbody as LB
from rt2 import Canvas, sh

ST, HC = R.SKIN_TONES, R.HAIR_COLORS
# Kenji (narrator, 34, solo hiker): light skin, athletic, short black hair under an olive cap, red rain jacket over a charcoal shirt
KEN = R.Look(female=False, skin=ST["light"], hair=HC["black"], hair_style="short", top=(176, 46, 42), top_style="jacket", top2=(60, 62, 68),
             build="athletic", age=34, iris=(50, 36, 28))
KEN_LEGS = LB.Legs((104, 98, 78), (70, 52, 40), "pants", shoe_kind="boot", belt=(40, 36, 34))
# the next hiker (final scene): dark skin, heavy build, 46, long black hair, teal parka
HIKER = R.Look(female=True, skin=ST["dark"], hair=HC["black"], hair_style="long", top=(40, 100, 96), top_style="coat", top2=(220, 200, 150),
               build="heavy", age=46, lips=(120, 66, 70), iris=(50, 34, 26))
HIKER_LEGS = LB.Legs((52, 56, 74), (60, 44, 34), "jeans", shoe_kind="boot")

SW, SH = 1400, 2400
F_HAND = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf"
F_HAND_R = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf"
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"

def _rect(c, x0, y0, x1, y1, col, lw=2.0): c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, lw, smooth=False)

MOODS = {   # sky top, sky bottom, far ridge, mid ridge, ground, path, light colour for glow
    "day":  ((150, 178, 196), (226, 214, 170), (128, 146, 160), (82, 104, 92), (112, 132, 90), (164, 140, 106), (60, 50, 20)),
    "dusk": ((70, 74, 108), (214, 132, 84), (110, 96, 118), (66, 74, 80), (96, 104, 76), (150, 118, 88), (70, 36, 10)),
    "fog":  ((84, 96, 110), (140, 150, 156), (110, 122, 132), (76, 88, 96), (78, 92, 80), (118, 112, 100), (20, 26, 34)),
}

def pine(c, x, y, h, col):
    """a layered pine silhouette with ink outline"""
    for k in range(5):
        w = h * (0.34 - k * 0.055); yy = y - k * h * 0.19
        c.shape([(x - w, yy), (x, yy - h * 0.32), (x + w, yy)], sh(col, 1 + k * 0.04), 1.6, smooth=False)
    c.stroke([(x, y), (x, y + h * 0.08)], max(2, h * 0.03), (50, 40, 34))

def sky(c, top, bot, y1=1100, steps=30):
    for k in range(steps):
        u = k / (steps - 1); col = tuple(int(a + (b - a) * u) for a, b in zip(top, bot))
        _rect(c, 0, k * y1 / steps, SW, (k + 1) * y1 / steps + 2, col, 0)

# ---------------------------------------------------------------- the trail (main set): path winding up a slope between boulders
def build_trail(mood="day"):
    st, sb, far, mid, gr, path, lc = MOODS[mood]
    c = Canvas(SW, SH); r = np.random.default_rng(4)
    sky(c, st, sb)
    if mood == "day": c.ell((1020, 260, 1140, 380), (250, 240, 210), 0)
    if mood == "dusk": c.ell((180, 820, 380, 1020), (244, 190, 120), 0)
    c.shape([(0, 980), (200, 780), (420, 880), (640, 700), (900, 860), (1120, 740), (SW, 900), (SW, 1300), (0, 1300)], far, 2.0)
    c.shape([(0, 1160), (260, 1020), (520, 1100), (760, 980), (1040, 1080), (SW, 1000), (SW, 1500), (0, 1500)], mid, 2.2)
    for k in range(16): pine(c, 30 + k * 92 + r.uniform(-20, 20), 1150 + 60 * math.sin(k) + r.uniform(0, 40), 160 + r.uniform(-30, 40), sh(mid, 0.8))
    c.shape([(0, 1340), (400, 1290), (700, 1310), (1000, 1280), (SW, 1320), (SW, SH), (0, SH)], gr, 2.2)
    # scree + grass
    for k in range(70):
        x, y = r.uniform(0, SW), r.uniform(1340, SH); s = 6 + (y - 1300) / 60
        c.ell((x - s * 1.6, y - s, x + s * 1.6, y + s), sh((128, 126, 120), r.uniform(0.8, 1.1)), 1.0)
    for k in range(110):
        x, y = r.uniform(0, SW), r.uniform(1360, SH); s = 4 + (y - 1300) / 50
        for j in (-1, 0, 1): c.stroke([(x, y), (x + j * s * 0.6, y - s * 2.2)], 1.0, sh(gr, 0.7))
    for k in range(40):
        x, y = r.uniform(0, SW), r.uniform(1500, SH); s = 3 + (y - 1300) / 120
        c.ell((x - s, y - s, x + s, y + s), (200, 110, 60) if k % 3 else (230, 200, 90), 0)
    # the path: winds from the bottom up to the ridge
    L = [(310, SH), (420, 2100), (600, 1860), (560, 1640), (640, 1460), (680, 1330)]
    Rr = [(1110, SH), (980, 2100), (880, 1860), (760, 1640), (720, 1460), (708, 1330)]
    c.shape(L + Rr[::-1], path, 2.0)
    for k in range(60):
        u = r.uniform(0, 1); i = min(4, int(u * 5)); f = u * 5 - i
        y = L[i][1] + (L[i + 1][1] - L[i][1]) * f
        xl = L[i][0] + (L[i + 1][0] - L[i][0]) * f; xr = Rr[i][0] + (Rr[i + 1][0] - Rr[i][0]) * f
        x = r.uniform(xl, xr); s = 2 + (y - 1300) / 160; c.ell((x - s * 2, y - s, x + s * 2, y + s), sh(path, 0.78), 0)
    for side in (L, Rr):
        for (a, b) in zip(side[:-1], side[1:]):
            for k in range(5):
                u = k / 5; x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; s = 5 + (y - 1300) / 70
                c.ell((x - s * 1.5, y - s, x + s * 1.5, y + s * 0.8), sh((120, 118, 112), 0.9), 1.2)
    # big boulders framing the shot
    for (x, y, w, h) in ((60, 1900, 360, 260), (1180, 1760, 420, 300), (120, 1480, 220, 130), (1240, 1420, 200, 110)):
        c.shape([(x - w / 2, y + h / 2), (x - w / 2 + 20, y - h / 3), (x - w / 8, y - h / 2), (x + w / 3, y - h / 2.4), (x + w / 2, y), (x + w / 2 - 10, y + h / 2)], (118, 116, 112), 2.4)
        c.shape([(x - w / 3, y - h / 3), (x - w / 8, y - h / 2 + 8), (x + w / 4, y - h / 2.6), (x, y - h / 5)], (146, 144, 136), 0)
        c.ell((x - w / 5, y - h / 4, x - w / 12, y - h / 6), (84, 112, 64), 0)
    rgb, _ = c.done(); rgb = X.enrich_set(rgb)
    return rgb

# ---------------------------------------------------------------- the switchback: looking down the slope at the trail below
def build_switchback():
    st, sb, far, mid, gr, path, lc = MOODS["dusk"]
    c = Canvas(SW, SH); r = np.random.default_rng(9)
    _rect(c, 0, 0, SW, SH, (100, 104, 76), 0)
    for k in range(120):
        x, y = r.uniform(0, SW), r.uniform(0, SH); s = r.uniform(8, 22)
        c.ell((x - s * 1.5, y - s, x + s * 1.5, y + s), sh((130, 126, 118), r.uniform(0.8, 1.1)), 1.0)
    for k in range(18):   # pines seen from above: dark round crowns with shadow side
        x, y, s = r.uniform(0, SW), r.uniform(0, SH), r.uniform(50, 90)
        c.ell((x - s + 20, y - s + 26, x + s + 20, y + s + 26), (50, 58, 44), 0); c.ell((x - s, y - s, x + s, y + s), (60, 84, 58), 2.0)
        c.ell((x - s * 0.6, y - s * 0.6, x + s * 0.2, y + s * 0.1), (80, 106, 70), 0)
    for (y0, d) in ((700, 1), (1500, -1)):   # two zig-zag legs of trail far below
        pts = [(-50, y0 + d * 100), (700, y0), (SW + 50, y0 - d * 120)]
        for w, col in ((70, sh(path, 0.85)), (56, path)): c.stroke(pts, w, col)
    c.stroke([(SW + 50, 580), (1300, 1000), (1350, 1500)], 56, path)
    # Kenji's boots + the edge he's standing on (bottom of frame)
    c.shape([(0, 2050), (500, 1980), (900, 2020), (SW, 1960), (SW, SH), (0, SH)], (116, 100, 80), 2.6)
    for k in range(20): x = r.uniform(0, SW); y = r.uniform(2050, SH); c.ell((x - 18, y - 10, x + 18, y + 10), (140, 130, 116), 1.2)
    rgb, _ = c.done(); return X.enrich_set(rgb)
SWITCH_CAIRN = (700, 1500)   # where the rebuilt cairn stands on the lower trail

# ---------------------------------------------------------------- the trailhead: wooden kiosk, map board, register box, sign
def build_trailhead():
    st, sb, far, mid, gr, path, lc = MOODS["day"]
    c = Canvas(SW, SH); r = np.random.default_rng(2)
    sky(c, st, sb, 1300)
    c.shape([(0, 1100), (300, 860), (600, 1000), (900, 820), (SW, 1000), (SW, 1500), (0, 1500)], far, 2)
    for k in range(18): pine(c, k * 82 + r.uniform(-10, 10), 1320 + r.uniform(0, 60), 260 + r.uniform(-40, 60), sh(mid, 0.9))
    c.shape([(0, 1420), (SW, 1400), (SW, SH), (0, SH)], (150, 136, 110), 2)          # gravel lot
    for k in range(220): x, y = r.uniform(0, SW), r.uniform(1420, SH); s = 2 + (y - 1400) / 200; c.ell((x - s, y - s * 0.6, x + s, y + s * 0.6), sh((150, 136, 110), r.uniform(0.75, 1.15)), 0)
    # kiosk: two posts, shingled roof, map board
    for x in (260, 1140): _rect(c, x - 30, 900, x + 30, 1900, (110, 76, 50), 2.4)
    c.shape([(160, 960), (700, 740), (1240, 960), (1240, 1000), (160, 1000)], (84, 56, 44), 2.6, smooth=False)
    for k in range(6): c.stroke([(200 + k * 10, 970 - k * 30 + 120 - 120), (1200 - k * 10, 970 - k * 30)], 1.2, (60, 40, 30), smooth=False)
    _rect(c, 300, 1020, 1100, 1560, (120, 84, 56), 2.6); _rect(c, 330, 1050, 1070, 1530, (226, 216, 188), 1.6)
    # invented map: contour lines, a red dashed trail, "you are here"
    for k in range(7): c.stroke([(350, 1500 - k * 50), (500, 1420 - k * 60), (700, 1460 - k * 55), (900, 1380 - k * 50), (1050, 1420 - k * 48)], 1.2, (150, 140, 110))
    tr = [(420, 1480), (520, 1400), (620, 1360), (700, 1260), (820, 1220), (900, 1120), (980, 1090)]
    for (a, b) in zip(tr[:-1], tr[1:]): c.stroke([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)], 4, (190, 50, 40))
    c.ell((404, 1466, 436, 1498), (200, 40, 40), 1.4)
    for k in range(9): x, y = tr[k % 7][0] + 20, tr[k % 7][1] - 30; c.shape([(x - 8, y + 10), (x, y - 8), (x + 8, y + 10)], (90, 90, 96), 1.0, smooth=False)   # tiny cairn symbols on the map
    # register box on its own post (right)
    _rect(c, 1220, 1300, 1250, 1900, (110, 76, 50), 2.2)
    _rect(c, 1150, 1180, 1330, 1320, (90, 96, 90), 2.4); c.shape([(1140, 1180), (1340, 1180), (1320, 1150), (1160, 1150)], (70, 76, 70), 2, smooth=False)
    # trail sign (left post)
    c.shape([(40, 1180), (420, 1180), (470, 1230), (420, 1280), (40, 1280)], (120, 84, 56), 2.4, smooth=False)
    _rect(c, 60, 1280, 90, 1900, (110, 76, 50), 2.2)
    # little cairns at the trailhead edge
    r2 = np.random.default_rng(3)
    for (x, y, n) in ((560, 1900, 4), (900, 1960, 5), (180, 2080, 3)):
        yy = y
        for k in range(n): w = 90 - k * 16; E.flat_stone(c, x, yy, w, 30, E.SLATES[k % 6], r2, 0.3, 1.4); yy -= 24
    rgb, _ = c.done(); rgb = X.enrich_set(rgb)
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    d.text((230, 1230), "GRAY HOLLOW TRAIL  4.2", font=ImageFont.truetype(K.FONT_B, 26), fill=(236, 226, 200), anchor="mm")
    d.text((1240, 1250), "REGISTER", font=ImageFont.truetype(K.FONT_B, 24), fill=(230, 230, 220), anchor="mm")
    d.text((700, 1090), "GRAY HOLLOW  ·  RIDGE LOOP", font=ImageFont.truetype(K.FONT_B, 30), fill=(70, 56, 40), anchor="mm")
    d.text((470, 1510), "YOU ARE HERE", font=ImageFont.truetype(K.FONT_B, 20), fill=(170, 40, 40), anchor="lm")
    return np.array(im)

# ---------------------------------------------------------------- the register logbook (1080 x 1920, drawn straight to frame size)
def build_logbook(msg_u=1.0):
    """open logbook in its metal box; older pen entries, then the pencil message (msg_u 0..1 = how much is visible)"""
    im = Image.new("RGB", (1080, 1920), (60, 66, 60)); d = ImageDraw.Draw(im)
    d.rectangle((40, 200, 1040, 1760), fill=(80, 88, 82), outline=(20, 20, 20), width=6)
    d.rectangle((90, 250, 990, 1710), fill=(232, 226, 206), outline=(30, 28, 26), width=4)
    for y in range(340, 1700, 64): d.line((110, y, 970, y), fill=(170, 190, 210), width=2)
    d.line((190, 260, 190, 1700), fill=(210, 140, 140), width=3)
    fp = ImageFont.truetype(F_HAND_R, 34); r = np.random.default_rng(6)
    rows = ["6/3  R. Tate + 1    summit, great views!", "6/4  the Alvarez family   lake loop", "6/7  J. Brandt   solo   ridge", "6/7  Dana W.   solo   summit"]
    for i, s in enumerate(rows): d.text((200, 300 + i * 64), s, font=fp, fill=(40, 60, 130))
    if msg_u > 0:
        fh = ImageFont.truetype(F_HAND, 64); lines = ["DON'T KNOCK", "THEM DOWN.", "they're not markers.", "THEY'RE COUNTING."]
        txt = "\n".join(lines); n = int(len(txt) * min(1, msg_u)); shown = txt[:n].split("\n")
        for i, s in enumerate(shown):
            y = 640 + i * 130; x = 170 + (i % 2) * 20
            for k, ch in enumerate(s):   # pencil: dark gray, each letter slightly off its line, pressed hard (embossed)
                xx = x + d.textlength(s[:k], font=fh) * (1.0 if i != 2 else 0.95); yy = y + r.uniform(-6, 6)
                d.text((xx + 2, yy + 3), ch, font=fh, fill=(190, 184, 166)); d.text((xx, yy), ch, font=fh, fill=(58, 58, 62))
        if msg_u >= 1: # the tear where the pencil went through
            d.polygon([(640, 1150), (700, 1140), (760, 1170), (820, 1150), (812, 1162), (760, 1186), (700, 1158), (646, 1166)], fill=(24, 24, 22))
    d.line((1000, 300, 1040, 1300), fill=(200, 170, 80), width=14)       # the pencil on its string
    d.polygon([(996, 280), (1010, 236), (1012, 290)], fill=(60, 50, 40))
    return np.array(im)

# ---------------------------------------------------------------- hand close-up: fingers turning into stacked flat stones
def build_hand(u=0.0):
    """Kenji's hand held up in front of him on the trail (1080 x 1920 frame), u 0..1 = fingers turning to stacked slate"""
    st, sb, far, mid, gr, path, lc = MOODS["fog"]
    c = Canvas(1080, 1920)
    for k in range(24): col = tuple(int(a + (b - a) * k / 23) for a, b in zip((76, 88, 100), (100, 110, 104))); _rect(c, 0, k * 80, 1080, k * 80 + 82, col, 0)
    c.shape([(0, 1500), (1080, 1440), (1080, 1920), (0, 1920)], sh(path, 0.8), 0)
    # red jacket sleeve + cuff from the bottom
    c.shape([(260, 1920), (330, 1360), (700, 1330), (820, 1920)], (176, 46, 42), 3)
    c.shape([(320, 1380), (700, 1350), (690, 1440), (330, 1470)], (140, 34, 32), 2.4)
    sk = KEN.skin; skd = sh(sk, 0.82); r = np.random.default_rng(8)
    palm = [(350, 1390), (330, 1180), (360, 1000), (680, 980), (720, 1180), (690, 1380)]
    c.shape(palm, sk, 3)
    c.stroke([(400, 1220), (520, 1260), (640, 1210)], 1.6, skd); c.stroke([(420, 1120), (560, 1150)], 1.4, skd)
    # thumb
    c.shape([(680, 1200), (800, 1060), (850, 980), (880, 1000), (840, 1110), (720, 1270)], sk, 3)
    fingers = [(395, 1000, 0.92), (490, 990, 1.05), (585, 990, 1.0), (665, 1000, 0.82)]
    for i, (fx, fy, L) in enumerate(fingers):
        stone = min(1, max(0, u * 1.6 - i * 0.18))           # fingers turn one after another
        top = fy - 360 * L
        if stone < 1:
            c.shape([(fx - 42, fy + 20), (fx - 40, top + 40), (fx - 26, top), (fx + 26, top), (fx + 40, top + 40), (fx + 42, fy + 20)], sk, 3)
            for k in (0.33, 0.66): c.stroke([(fx - 30, fy - 360 * L * k), (fx + 30, fy - 360 * L * k)], 1.2, skd)
            c.ell((fx - 22, top + 6, fx + 22, top + 46), (232, 210, 196), 1.4)
        if stone > 0:   # stacked flat gray pebbles replace the finger from the tip down
            nst = 5; hh = 360 * L / nst
            for k in range(nst):
                if k / nst > stone: break
                cy = top + hh * (k + 0.5); E.flat_stone(c, fx + r.uniform(-6, 6), cy, 104 - k * 2 + r.uniform(-8, 8), hh * 1.15, E.SLATES[(i + k) % 6], r, 0.25, 2.2)
    if u > 0.55:   # gray creeping into the palm
        a = min(1, (u - 0.55) / 0.45)
        for k in range(int(10 * a)):
            x, y = r.uniform(380, 660), r.uniform(1000, 1100 + 200 * a); c.stroke([(x, y), (x + r.uniform(-30, 30), y + r.uniform(20, 60))], 1.6, (110, 114, 120))
    rgb, _ = c.done(); return X.enrich_set(rgb)

# ---------------------------------------------------------------- fog: drifting soft bands laid over a frame
_FOG = None
def fog(fr, t, k=0.5, col=(168, 176, 182), low=0.35):
    global _FOG
    h, w = fr.shape[:2]
    if _FOG is None:
        r = np.random.default_rng(21); n = r.random((40, 80)).astype(np.float32)
        n = cv2.GaussianBlur(cv2.resize(n, (w * 2 // 6, h // 6), interpolation=cv2.INTER_CUBIC), (0, 0), 6)
        _FOG = (n - n.min()) / (n.max() - n.min())
    sx = int(t * 14) % (_FOG.shape[1] // 2)
    m = cv2.resize(_FOG[:, sx:sx + w // 6], (w, h), interpolation=cv2.INTER_LINEAR)
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    m = np.clip((m * 0.8 + 0.25) * (low + (1 - low) * yy ** 0.7) * k, 0, 0.92)[..., None]
    return (fr.astype(np.float32) * (1 - m) + np.array(col, np.float32) * m).astype(np.uint8)
