"""Long #2 art: The Empty Chair. Sets 2400x1350 (detailed props), the cast (realtoon), the Guest (new wax creature)."""
import functools, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
import realtoon as R
from rt2 import Canvas, spline, sh, SS, INK

SW, SH = 2400, 1350
ST, HC = R.SKIN_TONES, R.HAIR_COLORS
FB = K.FONT_SB
HAND = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf"

# ---------------------------------------------------------------- cast (inclusive: skin tones, builds, ages)
YOUNG_RUTH = R.Look(female=True, skin=ST["porcelain"], hair=HC["brown"], hair_style="bob", top=(50, 40, 50), top_style="sweater", age=24, build="average", lips=(160, 90, 96))
SOLDIER = R.Look(female=False, skin=ST["fair"], hair=HC["dark_brown"], hair_style="short", cap=(70, 76, 52), top=(80, 86, 60), top_style="jacket", top2=(150, 150, 130), mustache=(60, 46, 36), build="athletic")
GIRL = R.Look(female=True, skin=ST["fair"], hair=HC["auburn"], hair_style="bob", top=(200, 196, 180), top_style="sweater", build="slim", lips=(186, 110, 110))
OLD_MAN = R.Look(female=False, skin=ST["fair"], hair=(200, 200, 196), hair_style="short", top=(60, 56, 52), top_style="jacket", top2=(210, 206, 196), mustache=(210, 210, 206), age=78, build="average")
ANCESTOR = R.Look(female=False, skin=ST["porcelain"], hair=(50, 40, 34), hair_style="short", top=(30, 28, 30), top_style="jacket", top2=(220, 216, 206), mustache=(50, 40, 34), age=60, build="average")
LENA = R.Look(female=True, skin=ST["fair"], hair=HC["auburn"], hair_style="long", top=(48, 82, 74), top_style="sweater", build="curvy", lips=(170, 90, 96), hip_k=1.05)
MAYA = R.Look(female=True, skin=ST["deep_brown"], hair=HC["black"], hair_style="long", top=(70, 60, 92), top_style="sweater", lips=(132, 62, 70), build="curvy", iris=(70, 46, 30))
RUTH = R.Look(female=True, skin=ST["porcelain"], hair=HC["white"], hair_style="long", top=(40, 34, 40), top_style="coat", top2=(120, 30, 40), age=74, build="heavy", lips=(150, 90, 96), tired=True, iris=(120, 140, 150))
TEO = R.Look(female=False, skin=ST["tan"], hair=HC["dark_brown"], hair_style="short", top=(54, 70, 62), top_style="tshirt", build="buff")
JUN = R.Look(female=False, skin=ST["olive"], hair=HC["black"], hair_style="messy", top=(150, 130, 100), top_style="jacket", top2=(220, 216, 206), build="slim")
PRICE = R.Look(female=True, skin=ST["dark"], hair=HC["black"], hair_style="short", cap=(30, 36, 56), top=(36, 44, 66), top_style="jacket", top2=(200, 204, 210), badge=True, build="average", lips=(120, 60, 66), age=46)
JUN_GHOST = R.Look(female=False, skin=(168, 176, 180), hair=HC["black"], hair_style="messy", top=(130, 124, 110), top_style="jacket", top2=(200, 200, 196), build="slim")

# ---------------------------------------------------------------- helpers
def _txt(c, xy, s, size, col=(40, 30, 30), font=FB):
    c.d.text((xy[0] * SS, xy[1] * SS), s, font=ImageFont.truetype(font, int(size * SS)), fill=tuple(col) + (255,), anchor="mm")

def glow(rgb, pts, col=(70, 46, 14), rad=(420, 360)):
    h, w = rgb.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); g = np.zeros((h, w), np.float32)
    for (x, y) in pts: g += np.exp(-(((xx - x) / rad[0]) ** 2 + ((yy - y) / rad[1]) ** 2))
    return np.clip(rgb.astype(np.float32) + g[..., None] * np.array(col, np.float32), 0, 255).astype(np.uint8)

def candle(c, x, y, h=130, lit=True):
    c.shape([(x - 26, y - h), (x + 26, y - h), (x + 26, y), (x - 26, y)], (236, 230, 210), 1.8, smooth=False)
    c.shape([(x - 26, y - h), (x - 10, y - h + 10), (x - 12, y - h + 30), (x - 26, y - h + 24)], (236, 230, 210), 0)
    c.shape([(x - 40, y), (x + 40, y), (x + 50, y + 20), (x - 50, y + 20)], (150, 120, 60), 1.6, smooth=False)
    c.stroke([(x, y - h), (x, y - h - 14)], 2, (40, 30, 30))

# ---------------------------------------------------------------- the Guest (new creature: living candle wax)
WAX, WAXS, WAXD = (226, 214, 180), (190, 176, 140), (150, 136, 104)
@functools.lru_cache(maxsize=40)
def guest(face="slide", eyes=1.0, lean=0, part="all", reach=0.0):
    """face: slide (melting, no fixed features) | maya (briefly wearing Maya's face) | scream ; 1000 x 1600, head center (500, 330)"""
    c = Canvas(1000, 1600)
    if part in ("upper", "fore"):   # the hug: upper arms (behind her) / forearms + hands (over her shoulders, in front)
        _hug(c, reach, part); return c.done()
    # tablecloth shawl (stained lace) + wax body
    body = [(380, 470), (300, 620), (280, 1000), (240, 1600), (760, 1600), (720, 1000), (700, 620), (620, 470)]
    c.shape(body, WAX, 2.4)
    c.shape([(560, 500), (700, 620), (720, 1000), (760, 1600), (650, 1600), (620, 1000)], WAXS, 0)
    for k in range(9):  # drips running down the body
        x = 300 + k * 50; y0 = 600 + (k * 37) % 200
        c.shape([(x - 10, y0), (x + 10, y0), (x + 12, y0 + 180 + (k % 3) * 60), (x, y0 + 210 + (k % 3) * 60), (x - 12, y0 + 180 + (k % 3) * 60)], WAXS, 1.2)
    shawl = [(330, 480), (500, 440), (670, 480), (720, 640), (660, 760), (560, 700), (500, 760), (440, 700), (340, 760), (280, 640)]
    c.shape(shawl, (200, 190, 170), 2.2)
    for k in range(14): c.ell((300 + k * 30, 640 + (k % 2) * 20, 314 + k * 30, 654 + (k % 2) * 20), (170, 160, 140))
    for (x, y) in ((380, 560), (600, 600), (470, 690)): c.ell((x - 30, y - 18, x + 30, y + 18), (150, 120, 90))   # old wax stains
    for s in ((-1, 1) if reach <= 0 else ()):  # long dripping arms + fingers (hanging); when reaching they are drawn by _reach_arms
        c.shape([(500 + s * 170, 520), (500 + s * 240, 700), (500 + s * 270, 1120), (500 + s * 230, 1130), (500 + s * 200, 720)], WAX, 2.2)
        for f in range(4):
            x0 = 500 + s * (228 + f * 12); c.shape([(x0 - 7, 1120), (x0 + 7, 1120), (x0 + 5 + s * f * 4, 1290 + f * 10), (x0 + s * f * 4, 1310 + f * 10), (x0 - 5 + s * f * 4, 1290 + f * 10)], WAX, 1.2)
    # head: a slumped candle top with burning wicks for hair
    head = [(400, 220), (430, 160), (500, 140), (570, 160), (600, 220), (610, 340), (590, 430), (560, 500), (500, 520), (440, 500), (410, 430), (390, 340)]
    c.shape(head, WAX, 2.4)
    c.shape([(560, 170), (600, 220), (610, 340), (590, 430), (560, 500), (570, 340)], WAXS, 0)
    for k in range(7):  # wicks
        x = 430 + k * 24; c.stroke([(x, 160 - abs(k - 3) * 6), (x + (k - 3) * 3, 120 - abs(k - 3) * 6)], 3, (40, 30, 26))
    if face == "maya":  # wearing her face for a moment (wax-colored, too smooth)
        for x in (458, 542): c.shape([(x - 26, 320), (x, 306), (x + 26, 320), (x, 334)], (246, 240, 226), 1.6); c.ell((x - 7, 313, x + 7, 327), (20, 14, 10))
        c.stroke([(470, 360), (464, 400), (484, 408)], 1.6, WAXD)
        c.shape([(462, 436), (500, 428), (538, 436), (500, 452)], (170, 120, 110), 1.4)
        c.shape([(400, 230), (500, 200), (600, 230), (610, 330), (590, 300), (500, 250), (410, 300), (390, 330)], (40, 34, 36), 1.6)   # her hair, in wax
    else:
        sag = 30 if face == "scream" else 0
        for x in (456, 544):  # hollow eye pits
            c.shape([(x - 30, 310), (x + 30, 310), (x + 26, 372 + sag), (x, 392 + sag), (x - 26, 372 + sag)], (30, 22, 18), 1.8)
        c.shape([(470, 430), (530, 430), (540, 470 + sag * 3), (500, 500 + sag * 3), (460, 470 + sag * 3)], (40, 26, 22), 1.6)   # sagging mouth
        # (face drips are drawn live by wick_flames(): they run, swell and fall)
    rgb, m = c.done()
    if face != "maya" and eyes > 0:  # flame eyes (additive glow)
        for x in (456, 544):
            cv2.ellipse(rgb, (x, 352), (9, 16), 0, 0, 360, (255, int(170 * eyes), 70), -1, cv2.LINE_AA)
            cv2.ellipse(rgb, (x, 356), (4, 8), 0, 0, 360, (255, 250, 220), -1, cv2.LINE_AA)
    return rgb, m

def _limb(c, pts, widths, col=None, lw=2.4):
    """a smooth tapered limb through pts (sprite coords) with given widths at each point"""
    import math as _m
    col = col or WAX
    L_, R_ = [], []
    for i, (p, w) in enumerate(zip(pts, widths)):
        q = pts[min(i + 1, len(pts) - 1)]; o = pts[max(i - 1, 0)]
        dx, dy = q[0] - o[0], q[1] - o[1]; n = _m.hypot(dx, dy) or 1
        L_.append((p[0] - dy / n * w / 2, p[1] + dx / n * w / 2)); R_.append((p[0] + dy / n * w / 2, p[1] - dx / n * w / 2))
    c.shape(L_ + R_[::-1], col, lw)
    return L_, R_

def _wax_hand(c, wrist, ang, k=1.0):
    """a long, bony wax hand: palm, four jointed fingers curling down, a thumb, drips off the fingertips. ang = direction (deg) the hand points"""
    import math as _m
    a = _m.radians(ang); ux, uy = _m.cos(a), _m.sin(a); px, py = -uy, ux
    P = lambda u, v: (wrist[0] + ux * u * k + px * v * k, wrist[1] + uy * u * k + py * v * k)
    c.shape([P(-6, -26), P(46, -34), P(66, -8), P(66, 22), P(44, 34), P(-6, 26)], WAX, 2.2)                      # palm
    for f, (v, ln) in enumerate(((-26, 70), (-9, 82), (8, 78), (24, 62))):                                          # fingers: two segments, curling
        bend = _m.radians(22 + f * 4)
        base = P(60, v * 0.9); mid = P(60 + ln * 0.55, v * 1.15)
        ca, sa = _m.cos(bend), _m.sin(bend)
        du, dv = ln * 0.5 * ca, ln * 0.5 * sa
        tip = (mid[0] + (ux * du + px * dv) * k, mid[1] + (uy * du + py * dv) * k)
        _limb(c, [base, mid, tip], (15 * k, 12 * k, 7 * k), WAX, 1.6)
        c.stroke([mid, (mid[0] + px * 4, mid[1] + py * 4)], 1, WAXD)                                                # knuckle crease
        c.shape([(tip[0] - 3, tip[1]), (tip[0] + 3, tip[1]), (tip[0] + 2, tip[1] + 18 + 6 * f), (tip[0], tip[1] + 22 + 6 * f), (tip[0] - 2, tip[1] + 18 + 6 * f)], WAXS, 0.8)   # drip
    tb = P(14, -28); tm = P(40, -52); tt = P(60, -56)
    _limb(c, [tb, tm, tt], (16 * k, 12 * k, 7 * k), WAX, 1.6)                                                       # thumb

# the hug from behind (owner: arms must go OVER her shoulders, not through her). Sprite coords, final pose with the
# Guest standing right behind Ruth: Ruth's shoulders at (210, 765) and (495, 770), her chest centre (355, 910).
HUG_SH = ((210, 765), (495, 772)); HUG_HAND = ((420, 905), (285, 935))
def _hug(c, r, part):
    """part 'upper': upper arms behind her (guest shoulders -> over her shoulders); part 'fore': forearms + hands in front,
    sliding forward over her shoulders onto her chest as r goes 0 -> 1"""
    if part == "upper":
        _limb(c, [(330, 520), (250, 640), HUG_SH[0]], (66, 56, 50))
        _limb(c, [(670, 520), (590, 650), HUG_SH[1]], (66, 56, 50))
        return
    for i, s in enumerate(HUG_SH):
        h = HUG_HAND[i]; hx, hy = s[0] + (h[0] - s[0]) * r, s[1] + (h[1] - s[1]) * r
        c.ell((s[0] - 30, s[1] - 30, s[0] + 30, s[1] + 30), WAX, 2.2)                     # elbow hooked over the shoulder
        if r > 0.05:
            import math as _m
            _limb(c, [s, ((s[0] + hx) / 2, (s[1] + hy) / 2 - 6), (hx, hy)], (52, 46, 38))
            c.ell((s[0] - 27, s[1] - 27, s[0] + 27, s[1] + 27), WAX, 0)
            c.stroke([((s[0] + hx) / 2, (s[1] + hy) / 2 + 14), (hx, hy + 12)], 3, WAXS)
            ang = _m.degrees(_m.atan2(hy - s[1], hx - s[0]))
            _wax_hand(c, (hx, hy), ang + (25 if i == 0 else -25), 0.95)

FACE_DRIPS = ((444, 386, 100, 30, 0.0), (548, 386, 135, 34, 0.45), (472, 474, 85, 28, 0.7), (524, 478, 110, 26, 0.2), (566, 250, 150, 24, 0.85))
def face_drips(lay, x0, y0, sc, t, sag=0):
    """live wax running down the Guest's face: each drip is wide where it leaves the surface, tapers, swells into a glossy
    bead at the tip, then lets a drop fall. No outline across the top, so it melts out of the face instead of sitting on it."""
    out, fill, shade, hi = (120, 104, 76), (232, 220, 188), (196, 182, 146), (255, 250, 236)
    for (x, y, mx, w0, off) in FACE_DRIPS:
        y = y + (sag if y < 450 else sag * 3)
        cyc = (t * 0.3 + off) % 1.0; g = min(1, cyc / 0.8); ln = mx * (0.3 + 0.7 * g)
        wob = lambda k: 4 * math.sin(k * 1.3 + off * 7)
        L_, R_ = [], []
        for k in range(9):
            f = k / 8; yy = y + ln * f; ww = w0 * (1 - f) ** 1.6 * 0.5 + 4
            L_.append((x + wob(f * 4) - ww, yy)); R_.append((x + wob(f * 4) + ww, yy))
        bead = 7 + 6 * g; tip = (x + wob(4), y + ln + bead * 0.6)
        W = lambda p: (int(x0 + p[0] * sc), int(y0 + p[1] * sc))
        poly = np.array([W(p) for p in L_ + R_[::-1]], np.int32)
        sh = np.array([W((p[0] - (p[0] - q[0]) * 0.45, p[1])) for p, q in zip(R_, L_)] + [W(p) for p in R_[::-1]], np.int32)
        lw = max(1, int(2 * sc))
        cv2.fillPoly(lay, [poly], fill, cv2.LINE_AA); cv2.fillPoly(lay, [sh], shade, cv2.LINE_AA)
        cv2.circle(lay, W(tip), max(2, int(bead * sc)) + lw, out, -1, cv2.LINE_AA); cv2.circle(lay, W(tip), max(2, int(bead * sc)), fill, -1, cv2.LINE_AA)
        cv2.polylines(lay, [np.array([W(p) for p in L_[2:]], np.int32)], False, out, lw, cv2.LINE_AA)
        cv2.polylines(lay, [np.array([W(p) for p in R_[2:]], np.int32)], False, out, lw, cv2.LINE_AA)
        cv2.circle(lay, W((tip[0] - bead * 0.35, tip[1] - bead * 0.35)), max(1, int(bead * 0.3 * sc)), hi, -1, cv2.LINE_AA)   # gloss
        if cyc > 0.8:   # the bead lets go and falls
            fy = tip[1] + bead + (cyc - 0.8) / 0.2 * 180
            cv2.ellipse(lay, W((tip[0], fy)), (max(2, int(5 * sc)), max(3, int(8 * sc))), 0, 0, 360, fill, -1, cv2.LINE_AA)
    return lay

def wick_flames(lay, x0, y0, sc, t, face="slide"):
    """little burning wicks on the Guest's head (call after pasting the sprite at top-left x0,y0 with scale sc)"""
    face_drips(lay, x0, y0, sc, t, 30 if face == "scream" else 0)
    for k in range(7):
        if k % 2: continue
        x = x0 + (430 + k * 24 + (k - 3) * 3) * sc; y = y0 + (116 - abs(k - 3) * 6) * sc; fl = 1 + 0.25 * math.sin(t * 17 + k)
        cv2.ellipse(lay, (int(x), int(y - 10 * sc * fl)), (max(1, int(6 * sc)), max(2, int(14 * sc * fl))), 0, 0, 360, (255, 190, 90), -1, cv2.LINE_AA)
    return lay

# ---------------------------------------------------------------- sets
def build_studio():
    """Maya's apartment studio: desk with mic + monitor + ring light, shelves, posters, window with city lights"""
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, 1000), (0, 1000)], (62, 64, 74), 0, smooth=False)
    for x in range(0, SW, 80): c.stroke([(x, 0), (x, 1000)], 1, (56, 58, 68))
    c.shape([(0, 1000), (SW, 1000), (SW, SH), (0, SH)], (70, 56, 46), 0, smooth=False)
    c.shape([(1650, 140), (2250, 140), (2250, 700), (1650, 700)], (90, 90, 100), 2.4, smooth=False); c.shape([(1680, 170), (2220, 170), (2220, 670), (1680, 670)], (24, 30, 52), 2, smooth=False)
    r = np.random.default_rng(3)
    for k in range(14):  # city skyline + lit windows
        x = 1680 + k * 40; hgt = r.uniform(120, 360); c.shape([(x, 670), (x, 670 - hgt), (x + 36, 670 - hgt), (x + 36, 670)], (34, 40, 60), 0, smooth=False)
        for j in range(4):
            if r.random() < 0.5: c.shape([(x + 8, 680 - hgt + 30 + j * 50), (x + 18, 680 - hgt + 30 + j * 50), (x + 18, 696 - hgt + 30 + j * 50), (x + 8, 696 - hgt + 30 + j * 50)], (240, 200, 120), 0, smooth=False)
    c.stroke([(1950, 170), (1950, 670)], 6, (90, 90, 100))
    # posters
    # her channel's logo poster (magnifying glass) + a framed 100K-subscriber plaque from better days
    x = 180
    c.shape([(x, 160), (x + 220, 160), (x + 220, 460), (x, 460)], (170, 40, 40), 2.2, smooth=False); _txt(c, (x + 110, 226), "DEBUNKED", 31, (240, 236, 220))
    c.ell((x + 56, 280, x + 146, 370), (230, 220, 200), 2.4); c.ell((x + 72, 296, x + 130, 354), (170, 40, 40), 1.2)
    c.stroke([(x + 136, 360), (x + 178, 412)], 12, (230, 220, 200), smooth=False)
    x = 470
    c.shape([(x, 170), (x + 220, 170), (x + 220, 450), (x, 450)], (70, 50, 36), 2.4, smooth=False)
    c.shape([(x + 22, 192), (x + 198, 192), (x + 198, 428), (x + 22, 428)], (190, 194, 200), 1.6, smooth=False)
    c.stroke([(x + 34, 206), (x + 90, 206)], 3, (236, 240, 244), smooth=False)
    _txt(c, (x + 110, 290), "100K", 52, (60, 62, 70)); _txt(c, (x + 110, 360), "SUBSCRIBERS", 20, (70, 72, 80))
    # shelf with camera gear + books
    c.shape([(820, 380), (1400, 380), (1400, 400), (820, 400)], (110, 84, 60), 2, smooth=False)
    c.shape([(840, 290), (960, 290), (960, 380), (840, 380)], (40, 40, 44), 1.8, smooth=False); c.ell((870, 300, 930, 360), (90, 110, 130), 1.6)   # camera
    x = 1000
    for w, h, col in ((26, 100, (140, 60, 50)), (30, 120, (60, 80, 100)), (24, 90, (90, 110, 70)), (34, 110, (150, 130, 80)), (28, 96, (80, 60, 90))):
        c.shape([(x, 380 - h), (x + w, 380 - h), (x + w, 380), (x, 380)], col, 1.6, smooth=False); x += w + 4
    # desk, monitor, mic, ring light
    c.shape([(300, 880), (1500, 880), (1500, 920), (300, 920)], (120, 90, 64), 2.2, smooth=False)
    for xl in (340, 1460): c.stroke([(xl, 920), (xl, 1200)], 10, (90, 66, 48))
    c.shape([(700, 600), (1100, 600), (1100, 840), (700, 840)], (26, 28, 32), 2.4, smooth=False); c.shape([(720, 620), (1080, 620), (1080, 820), (720, 820)], (60, 90, 120), 1.4, smooth=False)
    _txt(c, (900, 700), "DEBUNKED  ep. 201", 30, (230, 230, 236)); c.stroke([(900, 840), (900, 880)], 8, (40, 40, 44))
    c.shape([(1240, 640), (1300, 640), (1300, 760), (1240, 760)], (40, 40, 44), 1.8); c.stroke([(1270, 760), (1270, 880)], 5, (40, 40, 44))   # mic
    c.ell((1500, 420, 1700, 620), None, 10, (230, 230, 226, 255)); c.stroke([(1600, 620), (1600, 1000)], 4, (40, 40, 44))                   # ring light
    rgb, _ = c.done()
    return glow(rgb, [(900, 720), (1600, 520)], (30, 40, 56), (500, 380))

def build_letter():
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (110, 84, 60), 0, smooth=False)
    for k in range(14): c.stroke([(0, 40 + k * 100), (SW, 60 + k * 100)], 2, (100, 76, 54))
    c.shape([(560, 140), (1860, 120), (1880, 1240), (540, 1260)], (240, 232, 214), 2.6, smooth=False)
    f = ImageFont.truetype(HAND, 64 * SS)
    for i, s in enumerate(("Come to thirteen Hollow Street,", "Friday, at midnight.", "", "Your chair is ready.", "", "                    - Ruth Halloran")):
        c.d.text((640 * SS, (300 + i * 110) * SS), s, font=f, fill=(50, 30, 30, 255))
    c.ell((1500, 980, 1700, 1180), (150, 24, 30), 2.4); c.ell((1530, 1010, 1670, 1150), (120, 18, 24), 1.4)                # wax seal with a hand print
    c.shape([(1580, 1030), (1620, 1030), (1630, 1110), (1570, 1110)], (100, 14, 20), 0)
    rgb, _ = c.done(); return glow(rgb, [(1200, 600)], (30, 26, 14), (900, 600))

def build_envelope():
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (110, 84, 60), 0, smooth=False)
    c.shape([(500, 300), (1900, 300), (1900, 1100), (500, 1100)], (232, 222, 200), 2.6, smooth=False)
    c.stroke([(500, 300), (1200, 760), (1900, 300)], 1.6, (190, 180, 160))
    f = ImageFont.truetype(HAND, 76 * SS)
    c.d.text((1200 * SS, 820 * SS), "Miss Maya Halloran", font=f, fill=(50, 30, 30, 255), anchor="mm")
    c.ell((1140, 560, 1260, 680), (150, 24, 30), 2.2); c.ell((1166, 586, 1234, 654), (120, 18, 24), 1.2)
    rgb, _ = c.done(); return rgb

def build_house(morning=False):
    c = Canvas(SW, SH)
    sky = (20, 24, 40) if not morning else (120, 120, 150)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], sky, 0, smooth=False)
    if morning:
        for y in range(0, 700, 10): c.d.rectangle((0, y * SS, SW * SS, (y + 10) * SS), fill=(int(120 + y * 0.14), int(120 + y * 0.08), int(150 - y * 0.03), 255))
    else:
        for k in range(40): c.ell(((k * 263) % SW, (k * 97) % 500, (k * 263) % SW + 4, (k * 97) % 500 + 4), (200, 200, 214))
        c.ell((1820, 120, 1980, 280), (226, 224, 206), 1.5)
    c.shape([(0, 1040), (SW, 1000), (SW, SH), (0, SH)], (30, 34, 34) if not morning else (70, 80, 70), 1.5, smooth=False)
    HSE, TRIM = ((58, 54, 62), (120, 112, 110)) if not morning else ((110, 104, 112), (170, 164, 160))
    c.shape([(700, 1060), (700, 520), (960, 300), (1220, 520), (1220, 1060)], HSE, 2.6, smooth=False)
    c.shape([(1220, 1060), (1220, 600), (1640, 600), (1640, 1060)], HSE, 2.6, smooth=False)
    c.shape([(1180, 610), (1430, 420), (1680, 610)], sh(HSE, 0.8), 2.6, smooth=False)
    c.shape([(520, 1060), (520, 440), (640, 440), (640, 1060)], HSE, 2.6, smooth=False)
    c.shape([(500, 450), (580, 250), (660, 450)], sh(HSE, 0.8), 2.6, smooth=False); c.stroke([(580, 250), (580, 200)], 3)
    for y in range(560, 1060, 26): c.stroke([(700, y), (1220, y)], 0.8, sh(HSE, 0.86)); c.stroke([(1220, y + 13), (1640, y + 13)], 0.8, sh(HSE, 0.86))
    for k in range(9): c.stroke([(720 + k * 28, 506 - k * 22), (728 + k * 28, 520 - k * 22)], 1.2, TRIM)
    def window(x, y, w, h, lit=False):
        c.shape([(x - 8, y - 8), (x + w + 8, y - 8), (x + w + 8, y + h + 8), (x - 8, y + h + 8)], TRIM, 1.8, smooth=False)
        c.shape([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], (236, 190, 110) if lit else (24, 28, 40), 1.4, smooth=False)
        c.stroke([(x + w / 2, y), (x + w / 2, y + h)], 2, TRIM); c.stroke([(x, y + h / 2), (x + w, y + h / 2)], 2, TRIM)
    window(860, 560, 200, 220, not morning); window(1320, 700, 120, 160); window(1480, 700, 120, 160); window(545, 560, 70, 140); window(545, 780, 70, 140)
    c.shape([(780, 860), (1140, 860), (1160, 900), (760, 900)], sh(HSE, 1.2), 2, smooth=False)
    for x in (790, 960, 1130): c.stroke([(x, 900), (x, 1060)], 4, TRIM)
    c.shape([(900, 920), (1020, 920), (1020, 1060), (900, 1060)], (40, 28, 26), 1.8, smooth=False)
    _txt(c, (1080, 940), "13", 30, TRIM)
    for x in range(0, SW, 60): c.stroke([(x, 1120), (x, 1050)], 3, (24, 24, 26)); c.stroke([(x - 6, 1050), (x, 1036), (x + 6, 1050)], 2, (24, 24, 26))
    c.stroke([(0, 1080), (SW, 1080)], 3, (24, 24, 26))
    for bx in (220, 2100):
        c.stroke([(bx, 1100), (bx + 10, 700), (bx - 30, 500)], 14, (22, 20, 22)); c.stroke([(bx + 8, 820), (bx + 120, 640), (bx + 180, 600)], 8, (22, 20, 22))
        c.stroke([(bx, 740), (bx - 120, 600)], 7, (22, 20, 22)); c.stroke([(bx - 20, 560), (bx + 40, 430)], 5, (22, 20, 22))
    if morning:  # police car at the curb
        c.shape([(1700, 1180), (2160, 1180), (2200, 1260), (1660, 1260)], (230, 230, 232), 2.4, smooth=False); c.shape([(1780, 1120), (2060, 1120), (2120, 1180), (1740, 1180)], (230, 230, 232), 2.4, smooth=False)
        c.shape([(1660, 1210), (2200, 1210), (2200, 1236), (1660, 1236)], (30, 40, 80), 0, smooth=False); _txt(c, (1930, 1222), "POLICE", 22, (236, 236, 240))
        for x in (1760, 2100): c.ell((x - 40, 1240, x + 40, 1320), (24, 24, 26), 2)
        c.shape([(1890, 1100), (1930, 1100), (1930, 1120), (1890, 1120)], (220, 40, 40), 1.2, smooth=False); c.shape([(1930, 1100), (1970, 1100), (1970, 1120), (1930, 1120)], (40, 80, 220), 1.2, smooth=False)
    rgb, _ = c.done()
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    fog = np.clip((yy - 900) / 450, 0, 1)[..., None] * np.array([40, 44, 52], np.float32)
    if not morning: rgb = glow(rgb, [(960, 670)], (60, 40, 12), (260, 220))
    return np.clip(rgb.astype(np.float32) + fog, 0, 255).astype(np.uint8)

def build_door():
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (52, 48, 56), 0, smooth=False)
    for y in range(0, SH, 34): c.stroke([(0, y), (SW, y)], 1, (44, 40, 48))
    c.shape([(780, 120), (1620, 120), (1620, 1350), (780, 1350)], (110, 100, 96), 2.6, smooth=False)
    c.shape([(860, 200), (1540, 200), (1540, 1350), (860, 1350)], (54, 30, 26), 2.6, smooth=False)
    for (x0, y0) in ((910, 640), (1220, 640), (910, 1000), (1220, 1000)): c.shape([(x0, y0), (x0 + 270, y0), (x0 + 270, y0 + 300), (x0, y0 + 300)], (62, 36, 30), 1.6, smooth=False)
    c.shape([(940, 260), (1460, 260), (1460, 560), (940, 560)], (30, 26, 40), 2, smooth=False)                       # stained glass
    cols = [(120, 30, 40), (40, 70, 60), (150, 120, 50), (60, 50, 100)]
    for i in range(6):
        for j in range(3): c.shape([(940 + i * 86 + 4, 264 + j * 98 + 4), (940 + (i + 1) * 86 - 4, 264 + j * 98 + 4), (940 + (i + 1) * 86 - 4, 264 + (j + 1) * 98 - 4), (940 + i * 86 + 4, 264 + (j + 1) * 98 - 4)], cols[(i + j) % 4], 1.2, smooth=False)
    c.ell((1140, 760, 1260, 880), (170, 140, 70), 2.2); c.ell((1170, 790, 1230, 850), (52, 30, 26), 1.4)              # knocker
    c.ell((1460, 960, 1500, 1000), (170, 140, 70), 1.6)
    _txt(c, (1200, 160), "13", 54, (190, 170, 120))
    rgb, _ = c.done(); return glow(rgb, [(1200, 400)], (50, 34, 14), (360, 260))

def portrait_head(rgb, look, box, bg=(70, 76, 70), eyes="open", mouth="closed", sepia=0.0, oval=False, extra=None):
    """paste a real realtoon head-and-shoulders into a picture frame (no blob faces). sepia 0..1 = old photograph"""
    x0, y0, x1, y1 = box
    spr, m = R.person(look, "idle", eyes, mouth, (0, 0), "neutral")
    cy0 = 150; cy1 = cy0 + int(440 * (y1 - y0) / (x1 - x0))
    crop = spr[cy0:cy1, 280:720].astype(np.float32); mk = m[cy0:cy1, 280:720][..., None]
    crop = cv2.resize(crop, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA); mk = cv2.resize(mk, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)[..., None]
    base = np.zeros_like(crop) + np.array(bg, np.float32)
    gy = np.linspace(1.0, 0.7, y1 - y0)[:, None, None]
    out = (crop * mk + base * gy * (1 - mk)) * np.array([1.0, 0.95, 0.85])        # old varnish tint
    if extra is not None: out = extra(out)
    if sepia:
        g = out.mean(axis=2, keepdims=True); sp = g * np.array([1.08, 0.94, 0.74])
        out = out * (1 - sepia) + sp * sepia
    if oval:
        h, w = out.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
        om = (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2 <= 1.0)[..., None]
        out = np.where(om, out, rgb[y0:y1, x0:x1].astype(np.float32))
    rgb[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)
    return rgb

def melt_region(rgb, box, seed=0, amount=1.0):
    """the picture inside box slides down the glass in pale wax drips"""
    x0, y0, x1, y1 = box; reg = rgb[y0:y1, x0:x1].astype(np.float32); h, w = reg.shape[:2]
    r = np.random.default_rng(seed)
    col = np.convolve(r.random(w + 40), np.ones(40) / 40, "same")[20:20 + w]               # smooth per-column drip length
    col = (col - col.min()) / (np.ptp(col) + 1e-6)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    k = np.clip((yy / h - 0.15) / 0.85, 0, 1) ** 1.3
    d = amount * h * 0.32 * k * (0.35 + 0.65 * col[None, :])
    src_y = np.clip(yy - d, 0, h - 1).astype(np.float32)
    out = cv2.remap(np.ascontiguousarray(reg), np.ascontiguousarray(xx.astype(np.float32)), np.ascontiguousarray(src_y), cv2.INTER_LINEAR)
    wax = np.array([226, 214, 190], np.float32)
    streak = np.clip(d / (h * 0.32 * amount + 1e-6), 0, 1)[..., None] * 0.35
    out = out * (1 - streak) + wax * streak
    drip = out.copy()
    for _ in range(6):                                                                     # pale drips running down from the face
        cx = int(r.integers(int(w * 0.25), int(w * 0.75))); top = int(h * r.uniform(0.42, 0.6)); bot = min(h - 6, top + int(h * r.uniform(0.15, 0.35))); wd = int(r.integers(3, 6))
        cv2.line(drip, (cx, top), (cx, bot), tuple(float(v) for v in wax), wd, cv2.LINE_AA); cv2.circle(drip, (cx, bot), wd + 2, tuple(float(v) for v in wax), -1, cv2.LINE_AA)
    out = out * 0.35 + drip * 0.65
    out = cv2.GaussianBlur(out, (0, 0), 0.8)
    rgb[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)
    return rgb

def build_parlor(dark=False):
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (40, 52, 44), 0, smooth=False)
    for x in range(40, SW, 120):
        for y in range(40, 760, 120): c.shape([(x, y - 24), (x + 16, y), (x, y + 24), (x - 16, y)], (50, 64, 54), 0, smooth=False)
    c.shape([(0, 760), (SW, 760), (SW, SH), (0, SH)], (66, 42, 30), 2, smooth=False)
    for x in range(0, SW, 160): c.shape([(x + 16, 790), (x + 144, 790), (x + 144, 1000), (x + 16, 1000)], (74, 48, 34), 1.2, smooth=False)
    c.shape([(0, 750), (SW, 750), (SW, 772), (0, 772)], (90, 60, 40), 1.6, smooth=False)
    # fireplace + portrait of young Lena above it
    c.shape([(1000, 420), (1400, 420), (1400, 760), (1000, 760)], (90, 80, 76), 2.4, smooth=False); c.shape([(1080, 520), (1320, 520), (1320, 760), (1080, 760)], (20, 16, 16), 2, smooth=False)
    c.shape([(960, 400), (1440, 400), (1440, 430), (960, 430)], (110, 84, 60), 2, smooth=False)
    c.shape([(1080, 60), (1320, 60), (1320, 360), (1080, 360)], (110, 84, 50), 2.6, smooth=False); c.shape([(1104, 84), (1296, 84), (1296, 336), (1104, 336)], (70, 76, 70), 1.4, smooth=False)
    # old oval portrait (left)
    c.ell((260, 140, 560, 520), (96, 72, 40), 2.6); c.ell((286, 168, 534, 492), (60, 54, 50), 1.6)
    # heavy curtains with tassels + window
    c.shape([(1810, 80), (2070, 80), (2070, 860), (1810, 860)], (18, 22, 36), 2, smooth=False)
    for x0 in (1700, 2180):
        c.shape([(x0 - 110, 60), (x0 + 110, 60), (x0 + 130, 900), (x0 + 60, 880), (x0, 905), (x0 - 60, 880), (x0 - 130, 900)], (98, 28, 34), 2.2, smooth=False)
        for k in range(5): c.stroke([(x0 - 80 + k * 40, 70), (x0 - 90 + k * 45, 890)], 1.4, (70, 18, 24))
        c.stroke([(x0 - 120, 520), (x0 + 120, 540)], 5, (170, 140, 70)); c.ell((x0 + 110, 530, x0 + 140, 580), (170, 140, 70), 1.2)
    # grandfather clock
    c.shape([(700, 200), (840, 200), (840, 980), (700, 980)], (60, 36, 26), 2.2, smooth=False); c.ell((714, 220, 826, 332), (220, 210, 186), 1.6)
    c.stroke([(770, 276), (770, 240)], 2.4); c.stroke([(770, 276), (796, 290)], 2.0)
    c.shape([(740, 420), (800, 420), (800, 860), (740, 860)], (40, 24, 18), 1.4, smooth=False); c.stroke([(770, 430), (770, 760)], 2, (190, 160, 90)); c.ell((752, 750, 788, 786), (200, 170, 90), 1.4)
    c.stroke([(1200, 0), (1200, 40)], 3)
    rgb, _ = c.done(); rgb = portrait_head(rgb, LENA, (1104, 84, 1296, 336)); rgb = portrait_head(rgb, ANCESTOR, (288, 170, 532, 490), (74, 66, 58), "half", sepia=0.6, oval=True)
    if dark: rgb = (rgb * 0.32).astype(np.uint8)
    return rgb

@functools.lru_cache(maxsize=4)
def table_sprite():
    """round table with lace cloth + spirit board (candles are drawn live). 2400 x 520"""
    c = Canvas(SW, 520); y0 = 120
    c.shape([(-60, y0 + 40), (300, y0), (2100, y0), (2460, y0 + 40), (2460, 520), (-60, 520)], (176, 166, 150), 2.4)
    for x in range(-40, SW + 40, 60): c.shape([(x, 470), (x + 30, 500), (x + 60, 470)], (176, 166, 150), 1.4)
    for x in range(0, SW, 60): c.ell((x + 20, 380, x + 40, 400), (150, 142, 128), 0)
    c.shape([(900, y0 + 30), (1500, y0 + 30), (1540, y0 + 200), (860, y0 + 200)], (150, 112, 70), 2, smooth=False)
    for k in range(13): c.stroke([(940 + k * 38, y0 + 80 + abs(k - 6) * 3), (950 + k * 38, y0 + 88 + abs(k - 6) * 3)], 1.6, (50, 30, 20))
    c.shape([(1160, y0 + 120), (1200, y0 + 100), (1240, y0 + 120), (1200, y0 + 170)], (220, 206, 176), 1.6); c.ell((1188, y0 + 116, 1212, y0 + 140), (120, 150, 160), 1.0)
    for x in (380, 2020): c.shape([(x - 50, y0 + 20), (x + 50, y0 + 20), (x + 40, y0 + 70), (x - 40, y0 + 70)], (236, 232, 220), 1.6)   # cups
    for x in (560, 1200, 1840): c.shape([(x - 40, y0 + 10), (x + 40, y0 + 10), (x + 50, y0 + 30), (x - 50, y0 + 30)], (150, 120, 60), 1.6, smooth=False)
    return c.done()
CANDLE_X = (560, 1200, 1840)

@functools.lru_cache(maxsize=4)
def chair_sprite(card=""):
    c = Canvas(680, 900)
    c.shape([(40, 0), (640, 0), (600, 720), (80, 720)], (80, 30, 34), 3)
    for k in range(4):
        for j in range(5): c.ell((120 + j * 110, 90 + k * 150, 140 + j * 110, 110 + k * 150), (60, 20, 24), 1)
    c.shape([(0, 720), (680, 720), (680, 800), (0, 800)], (70, 44, 30), 3, smooth=False)
    if card is not None:
        c.shape([(230, 600), (450, 600), (450, 700), (230, 700)], (236, 230, 214), 2, smooth=False)
        if card: c.d.text((340 * SS, 650 * SS), card, font=ImageFont.truetype(HAND, 46 * SS), fill=(40, 30, 30, 255), anchor="mm")
    return c.done()

def build_board():
    c = Canvas(SW, SH); WOOD = (156, 116, 72)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (70, 50, 36), 0, smooth=False)
    c.shape([(120, 100), (2280, 100), (2280, 1250), (120, 1250)], WOOD, 3, smooth=False)
    for k in range(30): c.stroke([(120, 130 + k * 38), (2280, 140 + k * 38 + (k % 3) * 4)], 1, sh(WOOD, 0.9))
    F = ImageFont.truetype(FB, 120 * SS); Fs = ImageFont.truetype(FB, 90 * SS); POS = {}
    def arc(letters, cy, rad):
        n = len(letters)
        for i, ch in enumerate(letters):
            a = math.pi * (0.82 - 0.64 * i / (n - 1)); x = 1200 + rad * math.cos(a); y = cy - rad * 0.32 * math.sin(a)
            c.d.text((x * SS, y * SS), ch, font=F, fill=(40, 24, 16, 255), anchor="mm"); POS[ch] = (x, y)
    arc("ABCDEFGHIJKLM", 640, 820); arc("NOPQRSTUVWXYZ", 850, 760)
    for i, ch in enumerate("1234567890"): c.d.text(((560 + i * 140) * SS, 1000 * SS), ch, font=Fs, fill=(40, 24, 16, 255), anchor="mm")
    c.d.text((330 * SS, 230 * SS), "YES", font=F, fill=(40, 24, 16, 255), anchor="mm"); POS["YES"] = (330, 230)
    c.d.text((2070 * SS, 230 * SS), "NO", font=F, fill=(40, 24, 16, 255), anchor="mm")
    c.d.text((1200 * SS, 1150 * SS), "GOOD BYE", font=Fs, fill=(40, 24, 16, 255), anchor="mm")
    c.ell((180, 300, 300, 420), (220, 190, 100), 2); c.ell((2100, 300, 2220, 420), (200, 200, 190), 2); c.ell((2126, 296, 2236, 406), WOOD, 0)
    rgb, _ = c.done(); return rgb, POS

@functools.lru_cache(maxsize=2)
def planchette():
    c = Canvas(420, 460)
    c.shape([(210, 20), (360, 150), (400, 320), (300, 440), (120, 440), (20, 320), (60, 150)], (230, 216, 190), 3)
    c.ell((150, 110, 270, 230), (120, 150, 160), 2.4); c.ell((170, 128, 200, 158), (220, 236, 240), 0)
    for (x, y) in ((110, 400), (310, 400), (210, 60)): c.ell((x - 14, y - 14, x + 14, y + 14), (60, 50, 40), 1.4)
    return c.done()

def build_hallway(melted=False):
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (60, 46, 44), 0, smooth=False)
    for x in range(0, SW, 70): c.stroke([(x, 0), (x, 860)], 1.2, (54, 40, 40))
    c.shape([(0, 860), (SW, 860), (SW, SH), (0, SH)], (70, 46, 34), 2, smooth=False)
    for k in range(-8, 9): c.stroke([(1200 + k * 60, 860), (1200 + k * 260, SH)], 1.2, (58, 38, 28))
    c.shape([(500, 1000), (1900, 1000), (2200, SH), (200, SH)], (110, 34, 40), 2, smooth=False)                       # runner carpet
    for x in range(260, 2140, 120): c.stroke([(x, 1020), (x + 40, 1340)], 1, (90, 26, 30))
    c.shape([(0, 840), (SW, 840), (SW, 866), (0, 866)], (90, 64, 46), 1.6, smooth=False)
    FR = []
    for i in range(5):
        x0 = 160 + i * 440; y0 = 180 + (i % 2) * 60
        c.shape([(x0, y0), (x0 + 300, y0), (x0 + 300, y0 + 400), (x0, y0 + 400)], (100, 76, 46), 2.6, smooth=False)
        c.shape([(x0 + 24, y0 + 24), (x0 + 276, y0 + 24), (x0 + 276, y0 + 376), (x0 + 24, y0 + 376)], (180, 164, 132), 1.4, smooth=False)
        FR.append((x0 + 26, y0 + 26, x0 + 274, y0 + 374))
    # side table with a vase of dead flowers
    c.shape([(2000, 760), (2300, 760), (2300, 790), (2000, 790)], (90, 62, 44), 2, smooth=False); c.stroke([(2030, 790), (2030, 1000)], 8, (90, 62, 44)); c.stroke([(2270, 790), (2270, 1000)], 8, (90, 62, 44))
    c.shape([(2120, 640), (2180, 640), (2190, 760), (2110, 760)], (70, 90, 100), 1.6)
    for k in range(5): c.stroke([(2150, 640), (2100 + k * 25, 560 - (k % 2) * 30)], 2, (90, 80, 50))
    rgb, _ = c.done()
    def swing(o):   # a girl on a swing: ropes either side + a tree branch line
        h, w = o.shape[:2]
        for x in (int(w * 0.12), int(w * 0.88)): cv2.line(o, (x, 0), (x, h), (70, 56, 40), 4, cv2.LINE_AA)
        return o
    def porch(o):   # porch railing behind her, bright sky (squinting into the sun)
        h, w = o.shape[:2]; o[: int(h * 0.45)] = o[: int(h * 0.45)] * 0.5 + np.array([230, 226, 210]) * 0.5
        return o
    pics = [(YOUNG_RUTH, "open", "smile", (120, 120, 110), None), (SOLDIER, "open", "closed", (110, 112, 100), None), (GIRL, "open", "smile", (150, 170, 150), swing),
            (LENA, "half", "closed", (170, 160, 140), porch), (OLD_MAN, "half", "closed", (100, 96, 90), None)]
    for i, (lk, e, mo, bg, ex) in enumerate(pics):
        portrait_head(rgb, lk, FR[i], bg, e, mo, sepia=0.85, extra=ex)
        if melted: melt_region(rgb, FR[i], seed=i + 3)
    return rgb

def build_nursery():
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (70, 76, 96), 0, smooth=False)
    for x in range(60, SW, 160):  # faded moon + star wallpaper
        for y in range(60, 860, 160):
            c.shape([(x, y - 22), (x + 6, y - 6), (x + 22, y), (x + 6, y + 6), (x, y + 22), (x - 6, y + 6), (x - 22, y), (x - 6, y - 6)], (90, 96, 116), 0, smooth=False)
            c.ell((x + 64, y + 60, x + 96, y + 92), (90, 96, 116)); c.ell((x + 74, y + 56, x + 104, y + 86), (70, 76, 96))
    c.shape([(0, 860), (SW, 860), (SW, SH), (0, SH)], (80, 64, 54), 2, smooth=False)
    for y in (920, 1010, 1120, 1250): c.stroke([(0, y), (SW, y)], 1.2, (66, 52, 44))
    c.shape([(1500, 160), (1960, 160), (1960, 700), (1500, 700)], (110, 104, 100), 2.4, smooth=False); c.shape([(1530, 190), (1930, 190), (1930, 670), (1530, 670)], (20, 24, 40), 2, smooth=False)
    c.stroke([(1730, 190), (1730, 670)], 6, (110, 104, 100)); c.shape([(1480, 700), (1980, 700), (1990, 730), (1470, 730)], (130, 120, 114), 2, smooth=False)
    # crib
    c.shape([(500, 620), (1100, 620), (1100, 660), (500, 660)], (150, 116, 80), 2, smooth=False); c.shape([(500, 940), (1100, 940), (1100, 980), (500, 980)], (150, 116, 80), 2, smooth=False)
    for x in range(520, 1100, 46): c.stroke([(x, 660), (x, 940)], 6, (150, 116, 80))
    for x in (500, 1100): c.stroke([(x, 560), (x, 1100)], 12, (130, 98, 66))
    c.shape([(560, 860), (1040, 860), (1060, 940), (540, 940)], (220, 190, 100), 1.8)                                    # yellow blanket
    _txt(c, (960, 910), "Maya", 26, (60, 80, 150))
    # rocking chair
    c.shape([(240, 560), (420, 560), (400, 900), (260, 900)], (100, 70, 50), 2.2, smooth=False)
    c.shape([(220, 900), (440, 900), (440, 930), (220, 930)], (100, 70, 50), 2, smooth=False); c.stroke([(180, 1100), (300, 1130), (420, 1130), (500, 1090)], 8, (100, 70, 50))
    for x in (240, 420): c.stroke([(x, 930), (x - 10, 1110)], 7, (100, 70, 50))
    # mobile hanging over the crib
    c.stroke([(800, 0), (800, 380)], 2); c.stroke([(680, 380), (920, 380)], 3)
    for x in (690, 800, 910): c.stroke([(x, 380), (x, 460)], 1.4); c.ell((x - 20, 460, x + 20, 500), (220, 200, 140), 1.4)
    rgb, _ = c.done(); return rgb

def build_kitchen(two_chairs=False, letters=""):
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (150, 156, 150), 0, smooth=False)
    for y in range(400, 760, 50):
        for x in range(0, SW, 100): c.shape([(x + (25 if (y // 50) % 2 else 0), y), (x + 96 + (25 if (y // 50) % 2 else 0), y), (x + 96 + (25 if (y // 50) % 2 else 0), y + 46), (x + (25 if (y // 50) % 2 else 0), y + 46)], (200, 204, 198), 1.0, smooth=False)  # subway tile
    c.shape([(0, 760), (SW, 760), (SW, 800), (0, 800)], (90, 90, 96), 2, smooth=False)
    c.shape([(0, 800), (900, 800), (900, 1350), (0, 1350)], (120, 100, 80), 2, smooth=False)                           # counters + cabinets
    for x in (60, 480): c.shape([(x, 860), (x + 360, 860), (x + 360, 1300), (x, 1300)], (130, 110, 88), 1.6, smooth=False); c.ell((x + 300, 1060, x + 320, 1080), (60, 60, 64))
    c.shape([(60, 100), (800, 100), (800, 360), (60, 360)], (130, 110, 88), 2, smooth=False)
    c.shape([(400, 560), (520, 560), (520, 760), (400, 760)], (220, 220, 224), 1.8, smooth=False)                      # kettle-ish appliance
    c.shape([(1000, 1000), (SW, 1000), (SW, SH), (1000, SH)], (184, 176, 160), 0, smooth=False)                       # floor
    # small round table
    c.ell((1250, 900, 1850, 1000), (150, 120, 90), 2.4); c.stroke([(1550, 1000), (1550, 1300)], 12, (110, 86, 64)); c.ell((1440, 1280, 1660, 1320), (110, 86, 64), 1.6)
    c.ell((1380, 930, 1440, 950), (236, 232, 222), 1.2)                                                               # a mug
    # her own chair: a plain light-wood kitchen chair (spindle back, seat with thickness, four legs + stretchers)
    W1, W1d = (178, 140, 98), (140, 106, 72)
    for x in (1096, 1234): c.shape([(x - 7, 1000), (x + 7, 1000), (x + 6, 1250), (x - 6, 1250)], W1d, 1.6, smooth=False)            # back legs (behind)
    c.shape([(1084, 640), (1256, 640), (1250, 960), (1090, 960)], None, 0, smooth=False)
    for x in (1092, 1248): c.shape([(x - 9, 650), (x + 9, 650), (x + 9, 970), (x - 9, 970)], W1, 1.8, smooth=False)                  # back posts
    c.shape([(1078, 636), (1262, 636), (1262, 690), (1078, 690)], W1, 2.0, smooth=False)                                           # top rail
    c.stroke([(1086, 650), (1254, 650)], 2, sh(W1, 1.15), smooth=False)
    for x in (1130, 1170, 1210): c.shape([(x - 6, 690), (x + 6, 690), (x + 5, 950), (x - 5, 950)], W1, 1.2, smooth=False)            # spindles
    c.shape([(1060, 950), (1280, 950), (1300, 1000), (1040, 1000)], W1, 2.0, smooth=False)                                         # seat
    c.shape([(1040, 1000), (1300, 1000), (1300, 1020), (1040, 1020)], W1d, 1.6, smooth=False)                                      # seat edge
    for x in (1056, 1284): c.shape([(x - 9, 1020), (x + 9, 1020), (x + 7, 1300), (x - 7, 1300)], W1, 1.8, smooth=False)            # front legs
    c.stroke([(1060, 1180), (1280, 1180)], 6, W1d, smooth=False)                                                                     # stretcher
    c.shape([(1020, 1296), (1320, 1296), (1310, 1312), (1030, 1312)], (150, 144, 132), 0, smooth=False)                             # floor shadow
    if two_chairs:  # the heavy carved séance chair from Hollow Street: tufted velvet back in a carved dark frame, turned legs
        WD, WDd, VEL, VELd = (74, 46, 30), (52, 32, 22), (96, 30, 36), (66, 20, 26)
        for x in (1906, 2174): c.shape([(x - 10, 1040), (x + 10, 1040), (x + 8, 1250), (x - 8, 1250)], WDd, 1.6, smooth=False)        # back legs
        c.shape([(1890, 600), (1940, 520), (2040, 494), (2140, 520), (2190, 600), (2196, 1000), (1884, 1000)], WD, 3)                  # carved frame
        c.shape([(2010, 500), (2040, 470), (2070, 500), (2040, 512)], WD, 2)                                                           # crest
        c.shape([(1914, 610), (1956, 548), (2040, 528), (2124, 548), (2166, 610), (2170, 990), (1910, 990)], VEL, 2)                  # velvet panel
        for k in range(3):
            for j in range(3):
                bx, by = 1972 + j * 68, 640 + k * 110; c.ell((bx - 8, by - 8, bx + 8, by + 8), VELd, 1)
                if j < 2: c.stroke([(bx + 8, by + 4), (bx + 60, by + 4)], 1, VELd)
        c.shape([(1856, 990), (2224, 990), (2250, 1046), (1830, 1046)], VEL, 2.4)                                                      # cushion
        c.shape([(1830, 1046), (2250, 1046), (2250, 1072), (1830, 1072)], WD, 2, smooth=False)                                         # seat rail
        for x in (1850, 2230):                                                                                                         # turned front legs
            c.shape([(x - 12, 1072), (x + 12, 1072), (x + 18, 1110), (x + 10, 1140), (x + 14, 1200), (x + 8, 1300), (x - 8, 1300), (x - 14, 1200), (x - 10, 1140), (x - 18, 1110)], WD, 2)
        c.shape([(1800, 1296), (2280, 1296), (2270, 1314), (1810, 1314)], (150, 144, 132), 0, smooth=False)
        c.shape([(1950, 990), (2130, 990), (2130, 1066), (1950, 1066)], (236, 230, 214), 2, smooth=False)                             # place card on the cushion
        if letters: c.d.text((2040 * SS, 1030 * SS), letters, font=ImageFont.truetype(HAND, 40 * SS), fill=(40, 30, 30, 255), anchor="mm")
    c.shape([(1100, 0), (1300, 0), (1280, 60), (1120, 60)], (230, 230, 220), 1.6, smooth=False)                        # ceiling light
    rgb, _ = c.done(); return glow(rgb, [(1200, 200)], (40, 40, 30), (900, 700))

def build_phone_frame():
    """phone held in a hand, screen rect returned for live footage"""
    c = Canvas(SW, SH)
    c.shape([(0, 0), (SW, 0), (SW, SH), (0, SH)], (26, 22, 24), 0, smooth=False)
    c.shape([(560, 120), (1840, 120), (1840, 1260), (560, 1260)], (20, 20, 22), 3, smooth=False)
    c.shape([(600, 160), (1800, 160), (1800, 1220), (600, 1220)], (0, 0, 0), 1.4, smooth=False)
    SK = ST["deep_brown"]
    c.shape([(380, 1350), (420, 900), (560, 820), (620, 900), (620, 1350)], SK, 2.2)                                     # thumb + hand
    c.shape([(1780, 1350), (1840, 980), (1960, 940), (2020, 1020), (2000, 1350)], SK, 2.2)
    rgb, _ = c.done(); return rgb, (600, 160, 1800, 1220)

def build_flashback():
    """34 years ago: the parlor in daylight-sepia with young Lena and Ruth at the table"""
    return build_parlor()

def title_card(u, title="THE EMPTY CHAIR"):
    im = Image.new("RGB", (K.W, K.H), (8, 6, 10)); d = ImageDraw.Draw(im)
    d.text((K.W / 2, 330), "DREAD ARCHIVE  ·  FILE #002", font=ImageFont.truetype(K.FONT_B, 40), fill=(200, 30, 30), anchor="mm")
    d.text((K.W / 2, 480), title, font=ImageFont.truetype(FB, 140), fill=(226, 220, 214), anchor="mm")
    d.text((K.W / 2, 640), "an original animated horror story", font=ImageFont.truetype(K.FONT_B, 40), fill=(170, 166, 160), anchor="mm")
    fr = np.array(im); return K.fade(fr, min(1, u / 0.5))
