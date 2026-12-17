"""Long #3 art: The Winter House. Sets 2400x1350 (detailed props), the cast (realtoon), the Lodger (new paper-puppet creature),
the Winter House countdown calendar and its 24 tiny paintings."""
import functools, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
import realtoon as R
import toonfx as X
from rt2 import Canvas, spline, sh, SS, INK

SW, SH = 2400, 1350
ST, HC = R.SKIN_TONES, R.HAIR_COLORS
FB = K.FONT_SB
HAND = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf"

# ---------------------------------------------------------------- cast (inclusive: skin tones, builds, ages)
MARCUS = R.Look(female=False, skin=ST["dark"], hair=HC["black"], hair_style="short", top=(150, 66, 46), top_style="jacket", top2=(96, 96, 104),
                mustache=(30, 26, 26), build="heavy", age=44, iris=(70, 46, 30), shoulder_k=1.04)
ZOE = R.Look(female=True, skin=ST["brown"], hair=HC["black"], hair_style="messy", top=(40, 112, 116), top_style="hoodie", build="average",
             lips=(140, 72, 76), age=17, iris=(80, 54, 34))
THEO = R.Look(female=False, skin=ST["tan"], hair=HC["dark_brown"], hair_style="messy", top=(206, 116, 52), top_style="sweater", build="slim", age=13)
VARGA = R.Look(female=False, skin=ST["porcelain"], hair=HC["white"], hair_style="short", top=(58, 54, 60), top_style="coat", top2=(200, 196, 186),
               mustache=(226, 224, 218), build="slim", age=84, iris=(120, 130, 136))
RENEE = R.Look(female=True, skin=ST["olive"], hair=HC["brown"], hair_style="long", top=(120, 44, 54), top_style="coat", top2=(220, 214, 206),
               build="curvy", age=43, lips=(150, 70, 76))
NEIGHBOR = R.Look(female=True, skin=ST["light"], hair=HC["gray"], hair_style="bob", top=(176, 128, 140), top_style="sweater", build="heavy", age=67, lips=(150, 96, 100))
SHOPPER = R.Look(female=True, skin=ST["deep_brown"], hair=HC["black"], hair_style="bun", top=(70, 96, 140), top_style="coat", top2=(220, 216, 206), build="athletic", age=35, lips=(120, 60, 66))
ROSIE = R.Look(female=True, skin=ST["fair"], hair=HC["blonde"], hair_style="bob", top=(226, 190, 60), top_style="sweater", build="slim", age=10, lips=(196, 120, 120))
SOLDIER = R.Look(female=False, skin=ST["olive"], hair=HC["dark_brown"], hair_style="short", top=(88, 92, 62), top_style="jacket", top2=(150, 150, 130), build="athletic", age=22)
OLDWOMAN = R.Look(female=True, skin=ST["fair"], hair=HC["white"], hair_style="bun", top=(110, 70, 90), top_style="sweater", build="average", age=82, lips=(150, 100, 104))
PAINTED_MARCUS = MARCUS

def _txt(c, xy, s, size, col=(40, 30, 30), font=FB, anchor="mm"):
    c.d.text((xy[0] * SS, xy[1] * SS), s, font=ImageFont.truetype(font, int(size * SS)), fill=tuple(col) + (255,), anchor=anchor)

def glow(rgb, pts, col=(70, 46, 14), rad=(420, 360)):
    h, w = rgb.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); g = np.zeros((h, w), np.float32)
    for (x, y) in pts: g += np.exp(-(((xx - x) / rad[0]) ** 2 + ((yy - y) / rad[1]) ** 2))
    return np.clip(rgb.astype(np.float32) + g[..., None] * np.array(col, np.float32), 0, 255).astype(np.uint8)

def rect(c, x0, y0, x1, y1, fill, lw=2.0, line=INK):
    c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, lw, smooth=False, line=line)

# ================================================================ THE LODGER (new creature: a jointed paper puppet)
PAPER_BLACK, PAPER_EDGE, PINK, CHEEK, BRASS = (34, 32, 36), (196, 186, 160), (236, 186, 170), (200, 54, 50), (206, 168, 72)
def _pin(c, x, y, r=11):
    c.ell((x - r, y - r, x + r, y + r), BRASS, 1.6); c.ell((x - r * 0.35, y - r * 0.35, x + r * 0.35, y + r * 0.35), (120, 92, 30)); c.stroke([(x - r * 0.5, y - r * 0.5), (x - r * 0.1, y - r * 0.7)], 1.4, (250, 230, 160))
def _card(c, pts, fill=PAPER_BLACK, edge=True):
    """a flat card piece: black paint with a paler torn card edge showing"""
    if edge: c.shape([(x + 5, y + 5) for x, y in pts], PAPER_EDGE, 1.2, smooth=False)
    c.shape(pts, fill, 2.4, smooth=False)
def _limb(c, a, b, w, fill=PAPER_BLACK):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * w / 2, dx / L * w / 2
    _card(c, [(ax + nx, ay + ny), (bx + nx * 0.85, by + ny * 0.85), (bx - nx * 0.85, by - ny * 0.85), (ax - nx, ay - ny)], fill)
    for k in range(1, 4):  # painted crease lines
        q = k / 4; c.stroke([(ax + dx * q + nx * 0.6, ay + dy * q + ny * 0.6), (ax + dx * q - nx * 0.2, ay + dy * q - ny * 0.2)], 1.0, (70, 68, 74))
def _paddle(c, wrist, ang, k=1.0, curl=0.0):
    """a long flat paddle hand with four jointed card fingers"""
    x, y = wrist; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def P(u, v): return (x + (u * ca - v * sa) * k, y + (u * sa + v * ca) * k)
    _card(c, [P(-34, 0), P(34, 0), P(40, 120), P(-40, 120)], (40, 38, 42))
    for i, off in enumerate((-30, -10, 10, 30)):
        L1, L2 = 90 + (i in (1, 2)) * 20, 70
        a2 = curl * (1 + i * 0.1)
        b0 = P(off, 118); b1 = P(off + a2 * 30, 118 + L1); b2 = P(off + a2 * 80, 118 + L1 + L2 * (1 - abs(a2) * 0.3))
        _limb(c, b0, b1, 16 * k, (40, 38, 42)); _limb(c, b1, b2, 14 * k, (40, 38, 42)); _pin(c, *b1, r=5 * k)
    _pin(c, *P(0, 8), r=9 * k)

@functools.lru_cache(maxsize=60)
def lodger(face="smile", ex=0.0, ey=0.0, arms="down", tilt=0, curl=0.0):
    """1000 x 2000 sprite, head center (500, 330), feet at y 1960.
    face: smile | grin (mouth wider, teeth) | faces (cracked: older painted faces show through) | wide (eyes huge)
    ex, ey: where the painted eye-dots have slid to (-1..1); arms: down | knock | reach | wide"""
    c = Canvas(1000, 2000)
    # legs (behind the coat): thin card strips, pins at hip + knee, white painted spats
    for s, kx in ((-1, 430), (1, 570)):
        hip, knee, ank = (kx, 1180), (kx + s * 14, 1560), (kx + s * 6, 1900)
        _limb(c, hip, knee, 54); _limb(c, knee, ank, 48); _pin(c, *knee, r=10)
        _card(c, [(ank[0] - 34, 1880), (ank[0] + 34 + s * 30, 1880), (ank[0] + 46 + s * 40, 1960), (ank[0] - 40, 1960)], (40, 38, 42))
        rect(c, ank[0] - 30, 1860, ank[0] + 34, 1900, (226, 220, 204), 1.4)
    # long black coat: layered card panel, torn hem, painted lapels, gold buttons
    coat = [(372, 470), (628, 470), (668, 560), (700, 1000), (740, 1360), (660, 1340), (612, 1384), (540, 1350), (470, 1390), (400, 1340), (330, 1372), (262, 1360), (300, 1000), (332, 560)]
    c.shape([(x + 7, y + 7) for x, y in coat], PAPER_EDGE, 1.2, smooth=False)
    c.shape(coat, PAPER_BLACK, 2.6, smooth=False)
    c.shape([(500, 480), (600, 480), (640, 560), (560, 860), (500, 900)], (46, 44, 50), 1.4, smooth=False)       # right panel (a second layer of card)
    for y in (560, 700, 840, 980):                                                                              # painted gold buttons
        c.ell((482, y - 14, 510, y + 14), (190, 150, 60), 1.4); c.ell((490, y - 4, 500, y + 4), (120, 90, 30))
    for (x0, y0, x1, y1) in ((330, 700, 400, 1200), (600, 620, 690, 1260), (420, 1010, 470, 1330)):             # creases + glue seams
        c.stroke([(x0, y0), (x1, y1)], 1.2, (74, 70, 76))
    for k in range(9):                                                                                         # cracked old paint
        x = 320 + (k * 53) % 380; y = 620 + (k * 97) % 660
        c.stroke([(x, y), (x + 14, y + 20), (x + 6, y + 44), (x + 22, y + 60)], 1.0, (96, 90, 84))
    # white painted collar + red bow
    c.shape([(420, 450), (500, 520), (440, 540)], (236, 230, 214), 1.6, smooth=False); c.shape([(580, 450), (500, 520), (560, 540)], (236, 230, 214), 1.6, smooth=False)
    c.shape([(468, 486), (500, 500), (532, 486), (532, 520), (500, 508), (468, 520)], (176, 40, 40), 1.6, smooth=False)
    # arms on pins
    def arm(s, pose):
        sx = 500 + s * 140; sy = 520
        if pose == "down": el, wr, ang = (sx + s * 40, sy + 330), (sx + s * 50, sy + 640), 0 - s * 4
        elif pose == "knock": el, wr, ang = (sx + s * 120, sy + 180), (sx + s * 140, sy - 120) if s > 0 else (sx + s * 50, sy + 640), (180 if s > 0 else 0)
        elif pose == "reach": el, wr, ang = (sx + s * 160, sy + 140), (sx + s * 330, sy + 120), (-90 * s)
        else: el, wr, ang = (sx + s * 200, sy + 60), (sx + s * 380, sy - 40), (-120 * s)
        _limb(c, (sx, sy), el, 62); _limb(c, el, wr, 54); _pin(c, sx, sy, 12); _pin(c, *el, r=11)
        _paddle(c, wr, ang, 1.0, curl * s)
    arm(-1, "down" if arms in ("down", "knock") else arms); arm(1, arms)
    # neck strip + head: flat round pink painted disc
    _card(c, [(482, 400), (518, 400), (522, 470), (478, 470)], (210, 170, 156))
    hx, hy, r = 500, 330, 118
    c.ell((hx - r + 6, hy - r + 8, hx + r + 6, hy + r + 8), PAPER_EDGE)
    c.ell((hx - r, hy - r, hx + r, hy + r), PINK, 2.6)
    c.ell((hx - 92, hy + 6, hx - 40, hy + 58), CHEEK); c.ell((hx + 40, hy + 6, hx + 92, hy + 58), CHEEK)          # red circle cheeks
    # tall black hat (card), white band
    hat = [(hx - 92, hy - 104), (hx + 92, hy - 104), (hx + 80, hy - 330), (hx - 80, hy - 330)]
    _card(c, [(hx - 150, hy - 120), (hx + 150, hy - 120), (hx + 140, hy - 92), (hx - 140, hy - 92)])
    _card(c, hat); rect(c, hx - 88, hy - 170, hx + 88, hy - 140, (200, 190, 170), 1.4)
    c.stroke([(hx - 40, hy - 320), (hx - 30, hy - 200)], 1.2, (80, 76, 80))
    # painted eyes: black dots with a white glint, free to slide over the paint
    big = 1.7 if face == "wide" else 1.0
    for s in (-1, 1):
        ox = hx + s * 46 + ex * 34; oy = hy - 26 + ey * 22
        c.ell((ox - 15 * big, oy - 17 * big, ox + 15 * big, oy + 17 * big), (20, 18, 22)); c.ell((ox - 8 * big + 4, oy - 10 * big, ox - 1 * big + 4, oy - 3 * big), (250, 250, 250))
        c.stroke([(hx + s * 22, hy - 62), (hx + s * 70, hy - 70)], 2.6, (60, 40, 40))                         # painted brows
    # the smile: a wide flat painted crescent full of small square teeth
    wm = 84 if face != "grin" else 100; dep = 44 if face != "grin" else 64
    mouth = [(hx - wm, hy + 46), (hx, hy + 54), (hx + wm, hy + 46), (hx + wm - 14, hy + 46 + dep * 0.6), (hx, hy + 46 + dep), (hx - wm + 14, hy + 46 + dep * 0.6)]
    c.shape(mouth, (60, 14, 18), 2.0)
    n = 9
    for k in range(n):
        x0 = hx - wm + 14 + k * (2 * wm - 28) / n; c.shape([(x0 + 2, hy + 52), (x0 + (2 * wm - 28) / n - 2, hy + 52), (x0 + (2 * wm - 28) / n - 2, hy + 66), (x0 + 2, hy + 66)], (236, 232, 214), 0.8, smooth=False)
    c.stroke([(hx - wm - 8, hy + 40), (hx - wm + 4, hy + 50)], 2, (60, 40, 40)); c.stroke([(hx + wm + 8, hy + 40), (hx + wm - 4, hy + 50)], 2, (60, 40, 40))
    # cracks in the old paint across the face
    for pts in (((hx - 60, hy - 100), (hx - 44, hy - 70), (hx - 58, hy - 40)), ((hx + 90, hy - 50), (hx + 70, hy - 10), (hx + 98, hy + 20)), ((hx - 20, hy + 110), (hx - 6, hy + 86), (hx + 14, hy + 104))):
        c.stroke(list(pts), 1.2, (150, 110, 100))
    if face == "faces":  # peeled flakes: older faces painted underneath (a child's eye, a soldier's mouth, an old woman's eye)
        for (x, y, kind) in ((hx - 64, hy - 70, "eye"), (hx + 72, hy + 2, "eye2"), (hx - 30, hy + 98, "mouth"), (hx + 40, hy - 84, "eye3")):
            c.shape([(x - 28, y - 18), (x + 26, y - 22), (x + 30, y + 16), (x - 4, y + 24), (x - 30, y + 12)], (214, 190, 150), 1.2)
            if kind.startswith("eye"):
                c.ell((x - 14, y - 7, x + 14, y + 7), (240, 236, 226), 1.0); c.ell((x - 5, y - 6, x + 5, y + 6), {"eye": (70, 110, 150), "eye2": (90, 60, 40), "eye3": (110, 120, 120)}[kind])
                c.ell((x - 2, y - 3, x + 2, y + 1), (20, 20, 20))
            else: c.shape([(x - 14, y - 2), (x + 14, y - 2), (x + 8, y + 8), (x - 8, y + 8)], (150, 70, 70), 1.0)
    return c.done()

def lodger_flat(spr, turn):
    """turning sideways: the card narrows to a line (turn 0..1)"""
    rgb, m = spr; k = max(0.012, math.cos(turn * math.pi / 2)); h, w = m.shape; nw = max(3, int(w * k))
    r2 = cv2.resize(rgb, (nw, h)); m2 = cv2.resize(m, (nw, h)); out_r = np.zeros_like(rgb); out_m = np.zeros_like(m); x0 = (w - nw) // 2
    out_r[:, x0:x0 + nw] = (r2 * (0.55 + 0.45 * k)).astype(np.uint8); out_m[:, x0:x0 + nw] = m2
    if k < 0.06: out_r[:, x0:x0 + nw] = 20; out_m[:, x0:x0 + nw] = m2 > 0.1
    return out_r, out_m

def lodger_unfold(spr, u):
    """pop-up book unfold: legs first, then coat, arms, head; each band folds up from flat (u 0..1)"""
    rgb, m = spr; h, w = m.shape; out_r = np.zeros_like(rgb); out_m = np.zeros_like(m)
    bands = [(1180, 2000, 0.0, 0.3), (460, 1400, 0.2, 0.55), (0, 470, 0.45, 0.85)]
    for (y0, y1, a, b) in bands:
        k = min(1, max(0, (u - a) / (b - a)));
        if k <= 0: continue
        k = 1 - (1 - k) ** 3; hh = max(2, int((y1 - y0) * k))
        out_r[y1 - hh:y1] = np.maximum(out_r[y1 - hh:y1], cv2.resize(rgb[y0:y1], (w, hh)))
        out_m[y1 - hh:y1] = np.maximum(out_m[y1 - hh:y1], cv2.resize(m[y0:y1], (w, hh)))
    return out_r, out_m

# ================================================================ SETS
WALLP, WALLP2 = (58, 82, 70), (66, 92, 78)
def wallpaper(c, x0, y0, x1, y1, base=WALLP, motif=WALLP2, step=90):
    rect(c, x0, y0, x1, y1, base, 0)
    for j, y in enumerate(range(y0 + 30, y1, step)):
        for x in range(x0 + (45 if j % 2 else 0), x1, step):
            c.shape([(x, y - 18), (x + 12, y), (x, y + 18), (x - 12, y)], motif, 0); c.ell((x - 4, y + 24, x + 4, y + 32), motif)
def planks(c, y0, y1, col=(96, 66, 46), n=7):
    rect(c, 0, y0, SW, y1, col, 0)
    for k in range(n): y = y0 + (y1 - y0) * (k + 1) / (n + 1) * (1 + k * 0.08) ** 0.5; c.stroke([(0, y), (SW, y)], 1.4, sh(col, 0.72))
    for k in range(30): x = (k * 337) % SW; yy = y0 + (k * 53) % (y1 - y0); c.stroke([(x, yy), (x, yy + 40)], 1.0, sh(col, 0.78))

def landscape(c, x0, y0, x1, y1, kind, line=False):
    """the house's old framed paintings (real little landscapes), optionally with a thin black figure-line"""
    rect(c, x0 - 18, y0 - 18, x1 + 18, y1 + 18, (150, 116, 60), 2.4); rect(c, x0 - 8, y0 - 8, x1 + 8, y1 + 8, (110, 82, 40), 1.4)
    w, h = x1 - x0, y1 - y0
    if kind == "lake":
        rect(c, x0, y0, x1, y0 + h * 0.55, (150, 170, 180), 0); c.shape([(x0, y0 + h * 0.55), (x0 + w * 0.3, y0 + h * 0.3), (x0 + w * 0.55, y0 + h * 0.5), (x0 + w * 0.8, y0 + h * 0.28), (x1, y0 + h * 0.5), (x1, y0 + h * 0.6), (x0, y0 + h * 0.6)], (80, 100, 96), 0)
        rect(c, x0, y0 + h * 0.6, x1, y1, (90, 120, 140), 0)
        for k in range(5): c.stroke([(x0 + w * 0.1 + k * w * 0.17, y0 + h * (0.7 + k % 2 * 0.1)), (x0 + w * 0.2 + k * w * 0.17, y0 + h * (0.7 + k % 2 * 0.1))], 1.4, (170, 190, 200))
    elif kind == "barn":
        rect(c, x0, y0, x1, y1, (180, 170, 140), 0); rect(c, x0, y0 + h * 0.7, x1, y1, (110, 120, 70), 0)
        c.shape([(x0 + w * 0.25, y0 + h * 0.72), (x0 + w * 0.25, y0 + h * 0.4), (x0 + w * 0.45, y0 + h * 0.22), (x0 + w * 0.65, y0 + h * 0.4), (x0 + w * 0.65, y0 + h * 0.72)], (150, 50, 40), 1.4, smooth=False)
        rect(c, x0 + w * 0.4, y0 + h * 0.52, x0 + w * 0.5, y0 + h * 0.72, (70, 30, 26), 1.0)
    else:
        rect(c, x0, y0, x1, y0 + h * 0.45, (190, 196, 200), 0); rect(c, x0, y0 + h * 0.45, x1, y1, (200, 168, 90), 0)
        for k in range(16): x = x0 + 8 + k * (w - 16) / 15; c.stroke([(x, y1 - 6), (x + 4, y0 + h * 0.5 + (k % 3) * 6)], 1.2, (160, 128, 60))
    if line:
        lx = x0 + w * (0.72 if kind != "barn" else 0.82); c.stroke([(lx, y0 + h * 0.36), (lx, y0 + h * 0.62)], 2.2, (14, 12, 14), smooth=False)

def tree(c, x, y, h=780, lean=-6):
    """the leaning Christmas tree with lights + a few ornaments"""
    tip = (x + lean * 8, y - h)
    for k in range(6):
        u = (k + 1) / 6; yy = y - h + h * u; w = 60 + 300 * u
        c.shape([(tip[0] * (1 - u) + x * u - w, yy), (tip[0] * (1 - u * 0.8) + x * u * 0.8 + lean, yy - h / 6 - 40), (tip[0] * (1 - u) + x * u + w, yy)], (34, 70, 46), 2.0, smooth=False)
    rect(c, x - 26, y, x + 26, y + 60, (90, 60, 40), 1.6); c.shape([(x - 90, y + 50), (x + 90, y + 50), (x + 70, y + 130), (x - 70, y + 130)], (150, 40, 40), 2.0, smooth=False)
    c.shape([(tip[0] - 30, tip[1] - 10), (tip[0], tip[1] - 50), (tip[0] + 30, tip[1] - 10), (tip[0], tip[1] + 14)], (230, 196, 90), 1.6, smooth=False)
    r = np.random.default_rng(5)
    for k in range(46):
        u = r.uniform(0.08, 1); yy = y - h + h * u; w = (60 + 300 * u) * r.uniform(-0.85, 0.85); xx = tip[0] * (1 - u) + x * u + w
        col = [(250, 220, 140), (240, 120, 100), (140, 200, 240), (250, 240, 200)][k % 4]
        c.ell((xx - 7, yy - 7, xx + 7, yy + 7), col)
    for k in range(10):
        u = r.uniform(0.2, 1); yy = y - h + h * u + 20; w = (40 + 280 * u) * r.uniform(-0.8, 0.8); xx = tip[0] * (1 - u) + x * u + w
        c.ell((xx - 18, yy - 18, xx + 18, yy + 18), [(170, 40, 40), (200, 170, 70), (60, 90, 140)][k % 3], 1.4)
    return [(tip[0] * (1 - u) + x * u, y - h + h * u) for u in (0.3, 0.6, 0.9)]

MANTEL_Y, CAL_X = 540, 1000          # the Winter House stands on the mantel at (CAL_X, MANTEL_Y)
COUCH_SEATS = {"marcus": (1850, 560, 0.37), "theo": (2030, 585, 0.33), "zoe": (2205, 568, 0.35)}
def build_living(night=True, lines=False, wall=WALLP, motif=WALLP2, tree_on=True, new_family=False):
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1000, wall, motif)
    rect(c, 0, 760, SW, 1000, (70, 50, 38), 0)
    for x in range(0, SW, 160): rect(c, x + 14, 790, x + 146, 970, (78, 56, 42), 1.2)
    rect(c, 0, 752, SW, 768, (96, 70, 50), 1.4)
    planks(c, 1000, SH)
    rect(c, 0, 0, SW, 40, (40, 36, 34), 0); rect(c, 0, 40, SW, 56, (96, 74, 56), 1.4)          # crown molding
    # fireplace: brick surround, wooden mantel shelf, iron grate, hearth
    rect(c, 740, 570, 1260, 1000, (120, 64, 50), 2.4)
    for j, y in enumerate(range(586, 1000, 34)):
        for x in range(740 + (28 if j % 2 else 0), 1260, 56): c.stroke([(x, y), (x, y + 34)], 1.0, (92, 46, 38))
        c.stroke([(740, y), (1260, y)], 1.0, (92, 46, 38))
    c.shape([(830, 1000), (830, 760), (870, 716), (1130, 716), (1170, 760), (1170, 1000)], (22, 16, 16), 2.4, smooth=False)
    for x in range(860, 1150, 30): c.stroke([(x, 900), (x, 990)], 3, (60, 56, 56))
    c.stroke([(850, 900), (1150, 900)], 4, (60, 56, 56))
    c.shape([(880, 960), (1120, 960), (1100, 990), (900, 990)], (70, 46, 34), 1.4, smooth=False)          # logs
    rect(c, 700, MANTEL_Y, 1300, MANTEL_Y + 32, (110, 78, 52), 2.4); rect(c, 720, MANTEL_Y + 32, 1280, MANTEL_Y + 48, (86, 60, 42), 1.6)
    rect(c, 700, 1000, 1300, 1036, (96, 90, 86), 2.0)
    # mantel things: brass candlesticks + a small clock
    for x in (760, 1240):
        rect(c, x - 10, MANTEL_Y - 110, x + 10, MANTEL_Y - 10, (226, 220, 200), 1.4); c.shape([(x - 26, MANTEL_Y), (x + 26, MANTEL_Y), (x + 10, MANTEL_Y - 16), (x - 10, MANTEL_Y - 16)], BRASS, 1.4, smooth=False)
    c.ell((1150, MANTEL_Y - 90, 1220, MANTEL_Y - 20), (190, 160, 90), 1.8); c.ell((1160, MANTEL_Y - 80, 1210, MANTEL_Y - 30), (236, 230, 210), 1.2)
    c.stroke([(1185, MANTEL_Y - 55), (1185, MANTEL_Y - 74)], 1.6); c.stroke([(1185, MANTEL_Y - 55), (1198, MANTEL_Y - 50)], 1.6)
    # window with curtains (night snow or day)
    rect(c, 1480, 190, 1800, 690, (200, 194, 180), 2.4)
    sky = (26, 34, 58) if night else (170, 184, 200)
    rect(c, 1500, 210, 1780, 670, sky, 1.6)
    if night:
        for k in range(30): x = 1500 + (k * 97) % 280; y = 210 + (k * 61) % 460; c.ell((x - 3, y - 3, x + 3, y + 3), (220, 226, 236))
    c.shape([(1500, 560), (1580, 520), (1680, 545), (1780, 510), (1780, 670), (1500, 670)], (220, 226, 236) if not night else (120, 130, 150), 0)
    c.stroke([(1640, 210), (1640, 670)], 6, (200, 194, 180), smooth=False); c.stroke([(1500, 440), (1780, 440)], 6, (200, 194, 180), smooth=False)
    for s, x in ((-1, 1470), (1, 1810)):
        c.shape([(x - 50, 160), (x + 50, 160), (x + 40 + s * 10, 720), (x - 40 + s * 30, 730)], (120, 44, 44), 2.0)
        for k in range(3): c.stroke([(x - 30 + k * 30, 170), (x - 26 + k * 30 + s * 10, 720)], 1.0, (96, 34, 34))
    c.stroke([(1400, 160), (1880, 160)], 8, (110, 80, 50))
    # the house's old paintings
    landscape(c, 470, 220, 670, 380, "barn", lines); landscape(c, 1880, 240, 2200, 450, "lake", lines); landscape(c, 1330, 270, 1430, 420, "wheat", lines)
    # couch (back part; the front cushions are COUCH_FRONT)
    c.shape([(1700, 640), (2380, 640), (2390, 900), (1690, 900)], (110, 60, 52), 2.4)
    for x in (1700, 1930, 2160): c.shape([(x + 10, 660), (x + 220, 660), (x + 220, 880), (x + 10, 880)], (124, 70, 60), 1.4)
    # floor lamp
    c.stroke([(1600, 1000), (1600, 520)], 6, (60, 50, 40), smooth=False); c.shape([(1530, 520), (1670, 520), (1640, 430), (1560, 430)], (220, 196, 150), 2.0, smooth=False)
    for k in range(5): c.stroke([(1570 + k * 15, 432), (1546 + k * 26, 518)], 1.0, (196, 170, 126))
    c.shape([(1540, 1000), (1660, 1000), (1640, 984), (1560, 984)], (60, 50, 40), 1.4, smooth=False)
    # rug
    c.shape([(500, 1080), (1500, 1080), (1700, 1300), (300, 1300)], (110, 50, 46), 2.0, smooth=False)
    c.shape([(560, 1100), (1450, 1100), (1620, 1280), (380, 1280)], None, 1.4, line=(170, 130, 80, 255), smooth=False)
    lights = tree(c, 300, 1000) if tree_on else []
    if new_family:  # a different family's things: stockings, a toy truck
        for k, col in enumerate(((170, 40, 40), (40, 110, 70), (200, 170, 70))):
            x = 790 + k * 140; c.shape([(x, MANTEL_Y + 40), (x + 50, MANTEL_Y + 40), (x + 50, MANTEL_Y + 150), (x + 90, MANTEL_Y + 190), (x + 60, MANTEL_Y + 220), (x, MANTEL_Y + 170)], col, 1.8, smooth=False)
        c.shape([(1400, 1150), (1560, 1150), (1560, 1210), (1400, 1210)], (200, 60, 50), 1.8, smooth=False); c.ell((1410, 1196, 1450, 1236), (30, 30, 30)); c.ell((1510, 1196, 1550, 1236), (30, 30, 30))
    rgb, _ = c.done()
    pts = [(1600, 470), (1000, 880)] + lights
    return glow(rgb, pts, (70, 48, 16), (380, 320))

def couch_front():
    c = Canvas(760, 360)
    c.shape([(20, 140), (740, 140), (750, 340), (10, 340)], (120, 66, 56), 2.4)
    for x in (30, 260, 490): c.shape([(x + 4, 120), (x + 236, 120), (x + 236, 210), (x + 4, 210)], (136, 78, 66), 2.0)
    c.shape([(0, 60), (70, 60), (80, 340), (0, 340)], (104, 56, 48), 2.4); c.shape([(690, 60), (760, 60), (760, 340), (680, 340)], (104, 56, 48), 2.4)
    for x in (40, 720): rect(c, x - 14, 330, x + 14, 358, (50, 36, 30), 1.4)
    return c.done()
COUCH = None

def build_estate():
    """the farmhouse estate sale: cold daylight, plank walls, tagged things, stopped clocks"""
    c = Canvas(SW, SH)
    rect(c, 0, 0, SW, 1020, (120, 112, 100), 0)
    for x in range(0, SW, 70): c.stroke([(x, 0), (x, 1020)], 1.4, (100, 92, 84))
    planks(c, 1020, SH, (110, 90, 70))
    rect(c, 1500, 160, 1900, 640, (220, 216, 206), 2.4); rect(c, 1520, 180, 1880, 620, (196, 210, 222), 1.6)
    c.shape([(1520, 520), (1640, 480), (1760, 500), (1880, 470), (1880, 620), (1520, 620)], (236, 238, 240), 0)
    c.stroke([(1700, 180), (1700, 620)], 6, (220, 216, 206), smooth=False); c.stroke([(1520, 400), (1880, 400)], 6, (220, 216, 206), smooth=False)
    # stopped clocks, all different times
    for i, (x, y, r, hh, mm) in enumerate(((300, 220, 70, 2, 40), (500, 300, 50, 9, 15), (700, 200, 60, 6, 5), (900, 290, 44, 11, 50), (1150, 230, 66, 4, 25))):
        c.ell((x - r - 10, y - r - 10, x + r + 10, y + r + 10), (120, 84, 50), 2.0); c.ell((x - r, y - r, x + r, y + r), (236, 230, 214), 1.6)
        for k in range(12): a = k * math.pi / 6; c.stroke([(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8), (x + math.cos(a) * r * 0.92, y + math.sin(a) * r * 0.92)], 1.2)
        a = (hh + mm / 60) * math.pi / 6 - math.pi / 2; c.stroke([(x, y), (x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5)], 3)
        a = mm * math.pi / 30 - math.pi / 2; c.stroke([(x, y), (x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8)], 2)
    # shelves with tagged dishes, jars, a lamp
    for y in (520, 760):
        rect(c, 120, y, 1300, y + 22, (120, 90, 60), 2.0)
        for k in range(9):
            x = 160 + k * 125; col = [(200, 196, 184), (120, 150, 170), (170, 120, 80), (150, 160, 120)][k % 4]
            if k % 3 == 0: c.ell((x - 40, y - 90, x + 40, y), col, 1.8)
            elif k % 3 == 1: rect(c, x - 30, y - 110, x + 30, y, col, 1.8); c.ell((x - 30, y - 120, x + 30, y - 100), sh(col, 0.9), 1.4)
            else: c.shape([(x - 20, y), (x - 34, y - 60), (x - 14, y - 120), (x + 14, y - 120), (x + 34, y - 60), (x + 20, y)], col, 1.8)
            c.stroke([(x + 30, y - 60), (x + 54, y - 20)], 1.0, (90, 80, 70)); rect(c, x + 44, y - 26, x + 76, y - 6, (236, 226, 196), 1.0)   # paper tag
    # coats on hooks
    for k, col in enumerate(((60, 66, 80), (110, 80, 60), (90, 40, 40))):
        x = 2000 + k * 120; c.ell((x - 8, 300, x + 8, 316), BRASS, 1.2)
        c.shape([(x - 10, 310), (x + 10, 310), (x + 70, 400), (x + 60, 800), (x - 60, 800), (x - 70, 400)], col, 2.0)
        rect(c, x + 30, 600, x + 62, 624, (236, 226, 196), 1.0)
    # long table with dishes + a box of things
    c.shape([(300, 900), (1500, 900), (1540, 950), (260, 950)], (120, 90, 64), 2.2, smooth=False)
    for xl in (300, 1500): c.stroke([(xl, 950), (xl, 1200)], 12, (96, 70, 50), smooth=False)
    for k in range(6): c.ell((360 + k * 180, 870, 460 + k * 180, 910), (220, 216, 206), 1.6)
    rgb, _ = c.done()
    return glow(rgb, [(1700, 400)], (40, 44, 52), (700, 500))

CAL_SHELF = (1100, 520)   # the Winter House on the back shelf (x, base y)

def build_exterior(kind="night"):
    """the tall narrow house on Wren Street: crooked mailbox, tire swing on one rope, fence, gate, path, porch"""
    c = Canvas(SW, SH)
    sky = {"night": (20, 26, 46), "day": (150, 164, 184), "storm": (70, 76, 92), "morning": (180, 176, 190)}[kind]
    rect(c, 0, 0, SW, SH, sky, 0)
    if kind == "morning":
        for y in range(0, 700, 10): c.d.rectangle((0, y * SS, SW * SS, (y + 10) * SS), fill=(int(160 + y * 0.1), int(160 + y * 0.06), int(196 - y * 0.03), 255))
    if kind == "night":
        for k in range(50): c.ell(((k * 263) % SW, (k * 97) % 520, (k * 263) % SW + 4, (k * 97) % 520 + 4), (200, 200, 214))
        c.ell((240, 110, 400, 270), (230, 228, 210), 1.5)
    # far hills + pines
    c.shape([(0, 860), (500, 760), (1100, 820), (1700, 740), (SW, 820), (SW, 1000), (0, 1000)], sh(sky, 1.3), 0)
    for k in range(14):
        x = 60 + k * 175; y = 840 - (k % 3) * 30; c.shape([(x - 50, y), (x, y - 170), (x + 50, y)], (30, 44, 40) if kind != "day" else (60, 80, 70), 1.4, smooth=False)
    snow = (214, 220, 232) if kind != "night" else (150, 160, 186)
    c.shape([(0, 1000), (SW, 980), (SW, SH), (0, SH)], snow, 1.5, smooth=False)
    # the house: tall + narrow, steep gable, porch
    HSE = (84, 70, 62) if kind != "night" else (52, 48, 56); TRIM = (220, 214, 200) if kind != "night" else (130, 126, 124)
    c.shape([(1360, 1060), (1360, 420), (1650, 160), (1940, 420), (1940, 1060)], HSE, 2.6, smooth=False)
    c.shape([(1330, 430), (1650, 140), (1970, 430), (1940, 450), (1650, 190), (1360, 450)], TRIM, 2.0, smooth=False)
    for y in range(460, 1060, 24): c.stroke([(1360, y), (1940, y)], 0.8, sh(HSE, 0.85))
    c.shape([(1340, 140), (1380, 140), (1380, 300), (1340, 300)], (110, 60, 50), 2.0, smooth=False)   # chimney
    def win(x, y, w, h, lit=False):
        rect(c, x - 10, y - 10, x + w + 10, y + h + 10, TRIM, 1.8)
        rect(c, x, y, x + w, y + h, (236, 196, 120) if lit else (26, 30, 44), 1.4)
        c.stroke([(x + w / 2, y), (x + w / 2, y + h)], 2, TRIM, smooth=False); c.stroke([(x, y + h / 2), (x + w, y + h / 2)], 2, TRIM, smooth=False)
    lit = kind == "night"
    win(1590, 300, 120, 110, False); win(1430, 520, 150, 200, lit); win(1720, 520, 150, 200, False); win(1440, 800, 120, 150, lit)
    win(1800, 610, 70, 80, False)                                                                  # little bathroom window
    # porch, roof, posts, door, steps
    c.shape([(1300, 760), (2000, 760), (2030, 800), (1270, 800)], sh(HSE, 1.25), 2.2, smooth=False)
    for x in (1320, 1660, 1980): c.stroke([(x, 800), (x, 1010)], 6, TRIM, smooth=False)
    rect(c, 1700, 830, 1820, 1010, (70, 30, 30), 2.0); c.ell((1796, 916, 1810, 930), BRASS)
    rect(c, 1730, 940, 1790, 952, BRASS, 1.0)                                                      # mail slot
    rect(c, 1280, 1010, 2010, 1040, sh(HSE, 1.2), 2.0, line=INK)
    for k in range(3): rect(c, 1680 - k * 20, 1040 + k * 30, 1840 + k * 20, 1070 + k * 30, (150, 146, 150), 1.8)
    # path to the gate
    c.shape([(1660, 1130), (1860, 1130), (1500, SH), (1080, SH)], sh(snow, 0.88), 1.2, smooth=False)
    # fence + gate
    FN = (40, 36, 40) if kind == "night" else (230, 226, 216)
    for x in range(0, SW, 56):
        if 1060 < x < 1340: continue
        c.shape([(x, 1240), (x, 1120), (x + 14, 1100), (x + 28, 1120), (x + 28, 1240)], FN, 1.6, smooth=False)
    c.stroke([(0, 1150), (1060, 1150)], 6, FN, smooth=False); c.stroke([(1340, 1150), (SW, 1150)], 6, FN, smooth=False)
    c.stroke([(0, 1210), (1060, 1210)], 6, FN, smooth=False); c.stroke([(1340, 1210), (SW, 1210)], 6, FN, smooth=False)
    c.shape([(1080, 1240), (1080, 1130), (1120, 1120), (1160, 1240)], FN, 2.0, smooth=False)       # gate, standing a little open
    # crooked mailbox
    c.shape([(950, 1240), (962, 1040), (978, 1040), (972, 1240)], (70, 54, 44), 1.8, smooth=False)
    c.shape([(900, 990), (1030, 1010), (1024, 1080), (894, 1060)], (60, 70, 90) if kind != "night" else (44, 50, 64), 2.0, smooth=False)
    c.shape([(1012, 996), (1028, 960), (1036, 1000)], (180, 40, 40), 1.4, smooth=False)
    # the bare tree with the tire swing hanging by ONE rope
    c.shape([(560, 1060), (590, 600), (540, 380), (600, 380), (640, 600), (630, 1060)], (40, 34, 34), 2.2)
    c.stroke([(600, 560), (800, 440), (960, 430)], 16, (40, 34, 34)); c.stroke([(590, 500), (420, 380), (330, 330)], 12, (40, 34, 34)); c.stroke([(610, 420), (680, 280)], 9, (40, 34, 34))
    c.stroke([(860, 438), (858, 760)], 2.4, (150, 130, 100), smooth=False)
    c.shape([(780, 820), (840, 752), (900, 774), (930, 850), (880, 900), (800, 880)], (30, 30, 34), 2.2)
    c.shape([(820, 820), (850, 796), (880, 806), (890, 840), (862, 860), (830, 850)], snow, 1.4)
    for (x0, y0, x1, y1) in ((560, 600, 650, 600), (800, 440, 960, 430)): c.stroke([(x0, y0 - 6), (x1, y1 - 6)], 5, snow)   # snow on branches
    rgb, _ = c.done()
    if kind == "night": rgb = glow(rgb, [(1505, 620), (1500, 875)], (60, 40, 12), (200, 200))
    if kind == "storm":
        r = np.random.default_rng(2); fl = (r.random((SH, SW)) > 0.9985).astype(np.float32); fl = cv2.GaussianBlur(fl, (0, 0), 2) * 900
        rgb = np.clip(rgb.astype(np.float32) * 0.8 + 40 + fl[..., None], 0, 255).astype(np.uint8)
    return rgb
YARD_SPOTS = {"swing": (700, 1110), "gate": (1180, 1210), "path": (1560, 1180), "steps": (1700, 1110), "porch": (1650, 1010), "fence": (300, 1130)}

def build_hall(ironing=False, bulbs=True):
    """the narrow front hall: front door with mail slot, coat hooks, stairs climbing to the right"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1000, (84, 70, 58), (96, 80, 66), 80)
    rect(c, 0, 780, SW, 1000, (66, 46, 36), 0); rect(c, 0, 772, SW, 788, (96, 70, 50), 1.4)
    planks(c, 1000, SH, (88, 62, 44))
    # front door (left)
    rect(c, 260, 220, 680, 1000, (170, 160, 146), 2.6); rect(c, 290, 250, 650, 1000, (80, 36, 32), 2.4)
    for (x0, y0) in ((320, 290), (480, 290), (320, 600), (480, 600)): rect(c, x0, y0, x0 + 140, y0 + 260 if y0 < 500 else y0 + 340, (90, 42, 36), 1.4)
    rect(c, 400, 560, 540, 584, BRASS, 1.6); rect(c, 410, 566, 530, 578, (40, 30, 20), 0)          # mail slot
    c.ell((600, 640, 630, 670), BRASS, 1.4); c.shape([(270, 990), (670, 990), (700, 1040), (240, 1040)], (110, 90, 70), 1.8, smooth=False)   # doormat
    # coat hooks + Marcus's scarf
    rect(c, 760, 360, 1000, 384, (110, 80, 56), 1.8)
    for x in (800, 880, 960): c.ell((x - 8, 380, x + 8, 396), BRASS, 1.2)
    c.shape([(872, 392), (892, 392), (900, 640), (870, 650)], (150, 40, 40), 1.6)
    # small table + lamp
    c.shape([(760, 760), (1000, 760), (990, 784), (770, 784)], (110, 78, 52), 1.8, smooth=False)
    for x in (790, 970): c.stroke([(x, 784), (x, 1000)], 6, (96, 66, 46), smooth=False)
    c.shape([(830, 620), (930, 620), (950, 700), (810, 700)], (210, 190, 150), 1.6, smooth=False); rect(c, 872, 700, 888, 760, (120, 100, 60), 1.2)
    # stairs climbing to the right with banister + spindles
    for k in range(12):
        x = 1060 + k * 100; y = 1000 - k * 62
        c.shape([(x, y), (x + 100, y), (x + 100, y + 62), (x, y + 62)] if k else [(x, y), (x + 100, y), (x + 100, 1000), (x, 1000)], (110, 76, 52), 1.6, smooth=False)
        rect(c, x, y - 10, x + 104, y + 4, (130, 92, 62), 1.4)
        c.shape([(x + 20, y), (x + 80, y), (x + 80, y - 6), (x + 20, y - 6)], (120, 40, 40), 0, smooth=False)   # runner
    c.shape([(1060, 1000), (2260, 256), (2400, 256), (2400, 1000)], (74, 52, 38), 2.0, smooth=False)
    for k in range(12): x = 1060 + k * 100; y = 1000 - k * 62; c.shape([(x, y), (x + 100, y), (x + 100, y + 62)], (110, 76, 52), 0, smooth=False)
    for k in range(13): x = 1070 + k * 100; y = 990 - k * 62; c.stroke([(x, y), (x, y - 260)], 5, (220, 210, 190), smooth=False)
    c.stroke([(1040, 700), (2300, -80)], 14, (110, 70, 44), smooth=False); c.stroke([(1040, 1000), (1040, 690)], 22, (110, 70, 44), smooth=False)
    c.ell((1022, 668, 1058, 704), (130, 86, 54), 1.6)
    if bulbs:
        for x in (500, 1300, 2000): c.stroke([(x, 0), (x, 70)], 2, (40, 40, 40), smooth=False); c.ell((x - 22, 70, x + 22, 114), (250, 236, 190), 1.4)
    if ironing:  # the folded ironing board against the wall with Marcus's long black coat hanging on it: a tall thin silhouette
        c.shape([(722, 260), (770, 260), (790, 1000), (740, 1000)], (150, 150, 156), 2.0, smooth=False)
        c.shape([(706, 300), (790, 300), (830, 360), (850, 960), (680, 960), (690, 360)], (30, 30, 34), 2.4)
        c.stroke([(748, 300), (748, 960)], 1.2, (60, 60, 66)); c.ell((736, 250, 760, 274), (60, 60, 66), 1.4)
    rgb, _ = c.done()
    return glow(rgb, [(880, 660)], (60, 44, 18), (300, 260))
HALL_STEP1 = (1110, 1000)    # foot of the stairs (feet position)

def build_upstairs(scratch=False):
    """upstairs hall in one-point perspective: doors both sides, landing banister on the left, Marcus's door at the far end"""
    c = Canvas(SW, SH)
    vx, vy = 1200, 560
    wallpaper(c, 0, 0, SW, SH, (70, 76, 90), (80, 86, 100), 70)
    c.shape([(0, SH), (SW, SH), (1480, 860), (920, 860)], (90, 64, 46), 2.0, smooth=False)   # floor
    for k in range(9): c.stroke([(920 + k * 70, 860), (-200 + k * 350, SH)], 1.0, (70, 50, 36), smooth=False)
    c.shape([(0, 0), (SW, 0), (1480, 240), (920, 240)], (60, 56, 60), 2.0, smooth=False)      # ceiling
    c.stroke([(0, SH), (920, 860)], 2.4); c.stroke([(SW, SH), (1480, 860)], 2.4); c.stroke([(0, 0), (920, 240)], 2.4); c.stroke([(SW, 0), (1480, 240)], 2.4)
    rect(c, 920, 240, 1480, 860, (76, 82, 96), 2.0)                                            # far wall
    rect(c, 1060, 380, 1340, 860, (210, 204, 190), 2.4); rect(c, 1080, 400, 1320, 860, (196, 188, 172), 1.6)   # Marcus's bedroom door (far end)
    for (y0, y1) in ((430, 610), (640, 830)): rect(c, 1110, y0, 1290, y1, (186, 178, 162), 1.2)
    c.ell((1280, 630, 1300, 650), BRASS, 1.2)
    def side_door(x0, x1, left=True):
        # door on a side wall, in perspective
        def wy(x, y): k = (x - vx) / ((0 if left else SW) - vx) if x != vx else 0; return vy + (y - vy) * (1 + 0 * k)
        if left:
            ya0, yb0 = 240 + (920 - x0) * (240 / 920) * -1, 0; pts = [(x0, 240 - (920 - x0) * 0.26 + 140), (x1, 240 - (920 - x1) * 0.26 + 140), (x1, 860 + (920 - x1) * 0.53), (x0, 860 + (920 - x0) * 0.53)]
        else:
            pts = [(x0, 240 - (x0 - 1480) * 0.26 + 140), (x1, 240 - (x1 - 1480) * 0.26 + 140), (x1, 860 + (x1 - 1480) * 0.53), (x0, 860 + (x0 - 1480) * 0.53)]
        c.shape(pts, (200, 192, 176), 2.2, smooth=False)
        cx = (pts[0][0] + pts[1][0]) / 2 + (30 if left else -30); cy = (pts[0][1] + pts[3][1]) / 2
        c.ell((cx - 10, cy - 10, cx + 10, cy + 10), BRASS, 1.2)
    side_door(560, 780, True); side_door(1620, 1840, False); side_door(2000, 2300, False)
    # landing banister on the left near
    for k in range(7): x = 40 + k * 70; c.stroke([(x, 1350 - k * 30), (x + 10, 880 - k * 18)], 6, (220, 210, 190), smooth=False)
    c.stroke([(0, 860), (520, 740)], 16, (110, 70, 44), smooth=False)
    # a picture + a hall light
    landscape(c, 1700, 420, 1840, 540, "lake", False)
    c.ell((1170, 250, 1230, 290), (250, 236, 190), 1.4)
    if scratch: c.stroke([(1500, 300), (2380, 60)], 2.0, (30, 26, 26), smooth=False); c.stroke([(1500, 304), (2380, 64)], 1.0, (150, 150, 160), smooth=False)
    rgb, _ = c.done()
    return glow(rgb, [(1200, 290)], (50, 44, 20), (360, 300))
UP_SPOTS = {"landing": (380, 1300, 0.42), "far": (900, 900, 0.2), "mid": (1500, 1080, 0.3), "door": (1380, 870, 0.2)}

def build_bathroom(ext):
    """bathroom at night: tiles, sink, towel; the small window looks down on the yard (a crop of the exterior)"""
    c = Canvas(SW, SH)
    rect(c, 0, 0, SW, SH, (170, 180, 176), 0)
    for y in range(0, SH, 60): c.stroke([(0, y), (SW, y)], 1.0, (150, 160, 156))
    for x in range(0, SW, 60): c.stroke([(x, 0), (x, SH)], 1.0, (150, 160, 156))
    rect(c, 700, 200, 1700, 960, (220, 214, 200), 2.6)
    rect(c, 1900, 300, 2100, 900, (150, 60, 50), 2.0); rect(c, 1880, 280, 2120, 300, (190, 180, 160), 1.6)   # towel
    c.shape([(200, 1050), (620, 1050), (580, 1150), (240, 1150)], (230, 230, 226), 2.2, smooth=False)       # sink
    c.stroke([(410, 1050), (410, 1000), (450, 1000)], 6, (180, 180, 186), smooth=False)
    rgb, _ = c.done()
    crop = cv2.resize(ext[375:1350, 0:1300], (960, 720))
    rgb[220:940, 720:1680] = crop[:720, :960]
    cv2.rectangle(rgb, (720, 220), (1680, 940), (220, 214, 200), 10); cv2.line(rgb, (1200, 220), (1200, 940), (220, 214, 200), 14); cv2.line(rgb, (720, 580), (1680, 580), (220, 214, 200), 14)
    return rgb
BATH_YARD = (720, 220, 1300 / 960)    # window origin in the set + exterior px per set px  (yard spot (x,y) -> set coords)
def bath_xy(p): return (720 + p[0] * 960 / 1300, 220 + (p[1] - 375) * 960 / 1300)

def build_kitchen(morning=True):
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1000, (196, 190, 160), (206, 200, 172), 70)
    planks(c, 1000, SH, (120, 96, 70))
    for x in range(0, 900, 300): rect(c, x + 20, 120, x + 280, 420, (150, 120, 84), 2.0); c.ell((x + 250, 260, x + 266, 276), BRASS)
    rect(c, 0, 600, 900, 640, (180, 176, 170), 2.0); rect(c, 0, 640, 900, 1000, (150, 120, 84), 2.0)
    for x in range(0, 900, 300): rect(c, x + 20, 670, x + 280, 980, (160, 128, 90), 1.4)
    rect(c, 1000, 160, 1500, 600, (236, 232, 220), 2.4); rect(c, 1020, 180, 1480, 580, (200, 214, 226) if morning else (30, 36, 56), 1.6)
    c.shape([(1020, 480), (1180, 440), (1340, 470), (1480, 430), (1480, 580), (1020, 580)], (236, 240, 244), 0)
    c.stroke([(1250, 180), (1250, 580)], 6, (236, 232, 220), smooth=False)
    rect(c, 1950, 200, 2300, 1000, (226, 226, 220), 2.4); c.stroke([(1950, 480), (2300, 480)], 2.0); rect(c, 2260, 300, 2276, 420, (160, 160, 160), 1.0)
    for k, col in enumerate(((200, 60, 60), (60, 120, 180), (230, 190, 60))): rect(c, 2010 + k * 80, 560, 2070 + k * 80, 620, col, 1.2)   # kids' drawings on the fridge
    # table + mugs
    c.shape([(900, 860), (1700, 860), (1760, 920), (840, 920)], (130, 96, 64), 2.4, smooth=False)
    for x in (880, 1720): c.stroke([(x, 920), (x, 1220)], 14, (100, 72, 50), smooth=False)
    for k, col in enumerate(((180, 60, 50), (60, 110, 160), (220, 200, 120))): rect(c, 1060 + k * 200, 800, 1120 + k * 200, 860, col, 1.8)
    rgb, _ = c.done()
    return glow(rgb, [(1250, 380)], (50, 48, 40) if morning else (20, 20, 30), (600, 500))

def build_farm_boarded():
    c = Canvas(SW, SH)
    rect(c, 0, 0, SW, SH, (150, 156, 168), 0)
    c.shape([(0, 900), (SW, 860), (SW, SH), (0, SH)], (222, 226, 234), 1.4, smooth=False)
    c.shape([(500, 980), (500, 520), (900, 280), (1300, 520), (1300, 980)], (120, 110, 100), 2.6, smooth=False)
    c.shape([(470, 530), (900, 260), (1330, 530), (1300, 550), (900, 310), (500, 550)], (200, 196, 190), 2.0, smooth=False)
    for y in range(560, 980, 26): c.stroke([(500, y), (1300, y)], 0.8, (100, 92, 84))
    for (x, y) in ((600, 600), (1060, 600), (600, 780), (1060, 780)):
        rect(c, x, y, x + 140, y + 130, (176, 150, 110), 2.0)
        for k in range(3): c.stroke([(x - 10, y + 20 + k * 40), (x + 150, y + 30 + k * 40)], 1.0, (130, 110, 80))
    rect(c, 840, 780, 960, 980, (176, 150, 110), 2.0); c.shape([(760, 980), (1040, 980), (1000, 920), (900, 880), (800, 920)], (236, 238, 244), 1.2)   # boarded door, drift
    c.shape([(1700, 920), (1700, 700), (1900, 600), (2100, 700), (2100, 920)], (150, 110, 90), 2.2, smooth=False)   # neighbor's house
    rect(c, 1860, 780, 1940, 920, (80, 50, 40), 1.6); rect(c, 1960, 740, 2040, 820, (236, 200, 130), 1.4)
    for k in range(9): x = 100 + k * 260; c.stroke([(x, 1000), (x + 4, 940)], 3, (60, 50, 44), smooth=False)
    rgb, _ = c.done(); return rgb

def build_thrift():
    c = Canvas(SW, SH)
    rect(c, 0, 0, SW, 1020, (176, 170, 150), 0); planks(c, 1020, SH, (140, 126, 104))
    for y in (300, 560, 820):
        rect(c, 100, y, 1500, y + 22, (120, 90, 60), 2.0)
        for k in range(10):
            x = 150 + k * 136; col = [(160, 80, 70), (80, 120, 150), (190, 170, 110), (110, 140, 100), (150, 120, 170)][k % 5]
            if k % 2: rect(c, x - 40, y - 140, x + 40, y, col, 1.6)
            else: c.shape([(x - 34, y), (x - 44, y - 70), (x, y - 120), (x + 44, y - 70), (x + 34, y)], col, 1.6)
    rect(c, 1600, 700, 2400, 760, (130, 96, 64), 2.4); rect(c, 1600, 760, 2400, 1050, (110, 80, 54), 2.0)    # counter
    rect(c, 1700, 560, 1900, 700, (60, 60, 64), 2.0); rect(c, 1720, 580, 1880, 640, (90, 140, 110), 1.2)
    _txt(c, (2050, 200), "EVERYTHING $1", 60, (150, 40, 40))
    rgb, _ = c.done(); return glow(rgb, [(1800, 300)], (40, 40, 30), (700, 500))

# ================================================================ the Winter House (countdown calendar)
CW, CH = 1200, 1700
WIN_W, WIN_H = 190, 168
def win_rect(i):
    """window i (1..24): 4 columns x 6 rows on the house front"""
    k = i - 1; col, row = k % 4, k // 4
    x0 = 150 + col * 240; y0 = 520 + row * 196
    return x0, y0, x0 + WIN_W, y0 + WIN_H

@functools.lru_cache(maxsize=2)
def winter_house_base():
    c = Canvas(CW, CH)
    GREEN, GREEN_D = (36, 70, 52), (26, 52, 40)
    c.shape([(80, 1660), (80, 470), (600, 60), (1120, 470), (1120, 1660)], GREEN, 3.0, smooth=False)
    c.shape([(40, 490), (600, 30), (1160, 490), (1120, 500), (600, 90), (80, 500)], (226, 228, 232), 2.4, smooth=False)       # snowy roof trim
    for k in range(14): x = 120 + k * 70; y = 60 + abs(x - 600) * (410 / 520) + 34; c.shape([(x - 10, y), (x + 10, y), (x, y + 26)], (226, 228, 232), 1.0, smooth=False)   # icicles
    for y in range(510, 1660, 30): c.stroke([(84, y), (1116, y)], 1.0, GREEN_D)
    c.ell((520, 220, 680, 380), (24, 30, 30), 2.4); c.ell((540, 240, 660, 360), (210, 180, 110), 1.4)                         # round attic window
    c.stroke([(600, 240), (600, 360)], 3, (60, 50, 30)); c.stroke([(540, 300), (660, 300)], 3, (60, 50, 30))
    rect(c, 50, 1640, 1150, 1700, (90, 64, 44), 2.4)
    for i in range(1, 25):
        x0, y0, x1, y1 = win_rect(i)
        rect(c, x0 - 14, y0 - 14, x1 + 14, y1 + 14, (190, 160, 90), 2.0)
    rgb, m = c.done()
    for k in range(40):  # wear + cracks
        r = np.random.default_rng(k); x = int(r.uniform(100, 1100)); y = int(r.uniform(500, 1640))
        cv2.line(rgb, (x, y), (x + int(r.uniform(-20, 20)), y + int(r.uniform(10, 40))), (22, 40, 30), 1, cv2.LINE_AA)
    return rgb, m

@functools.lru_cache(maxsize=40)
def shutters(i, painted_shut=False):
    """closed shutter pair with gold number (or Zoe's green paint over them)"""
    c = Canvas(WIN_W, WIN_H)
    col = (112, 84, 50) if not painted_shut else (40, 110, 60)
    for s in (0, 1):
        x0 = s * WIN_W / 2; rect(c, x0 + 2, 2, x0 + WIN_W / 2 - 2, WIN_H - 2, col, 1.8)
        for k in range(4): c.stroke([(x0 + 10, 26 + k * 36), (x0 + WIN_W / 2 - 10, 26 + k * 36)], 1.0, sh(col, 0.75))
        c.ell((x0 + (WIN_W / 2 - 22 if s == 0 else 14), WIN_H / 2 - 6, x0 + (WIN_W / 2 - 10 if s == 0 else 26), WIN_H / 2 + 6), BRASS)
    if not painted_shut:
        c.ell((WIN_W / 2 - 34, WIN_H / 2 - 34, WIN_W / 2 + 34, WIN_H / 2 + 34), (40, 30, 20), 1.4)
        _txt(c, (WIN_W / 2, WIN_H / 2), str(i), 44, (226, 190, 100))
    else:
        for k in range(10):
            y = 10 + k * 16; c.stroke([(6, y), (WIN_W - 6, y + 6)], 7, (54, 130, 74))
    return c.done()

def winter_house(opened, paintings, glowing=False, scale=1.0, shut24=False, all_open=False):
    """opened: set of window numbers open; paintings: dict i -> painting key"""
    return _winter_house(tuple(sorted(opened)), tuple(sorted(paintings.items())), glowing, shut24)

@functools.lru_cache(maxsize=24)
def _winter_house(opened, paintings, glowing, shut24):
    rgb, m = winter_house_base(); rgb = rgb.copy(); m = m.copy(); P = dict(paintings)
    for i in range(1, 25):
        x0, y0, x1, y1 = win_rect(i)
        if i in opened:
            pimg = painting(P.get(i, "blank")); th = cv2.resize(pimg, (WIN_W, WIN_H), interpolation=cv2.INTER_AREA)
            rgb[y0:y1, x0:x1] = th
            for s in (-1, 1):  # open shutter flaps at the sides
                xa = x0 - 46 if s < 0 else x1 + 2; cv2.rectangle(rgb, (xa, y0 + 4), (xa + 44, y1 - 4), (112, 84, 50), -1); cv2.rectangle(rgb, (xa, y0 + 4), (xa + 44, y1 - 4), (24, 22, 24), 2)
                m[y0 + 4:y1 - 4, xa:xa + 44] = 1
        else:
            s_rgb, s_m = shutters(i, shut24 and i == 24)
            rgb[y0:y1, x0:x1] = (rgb[y0:y1, x0:x1] * (1 - s_m[..., None]) + s_rgb * s_m[..., None]).astype(np.uint8)
    if glowing: rgb = glow(rgb, [win_rect(k)[:2] for k in range(1, 25)], (60, 30, 6), (260, 200))
    return rgb, m

def cal_bg():
    """close-up background: the mantel top + green wallpaper, soft lamp light"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1160, WALLP, WALLP2)
    rect(c, 0, 1160, SW, 1240, (110, 78, 52), 2.4); rect(c, 0, 1240, SW, SH, (86, 60, 42), 1.6)
    for x in (300, 2100): rect(c, x - 22, 900, x + 22, 1160, (226, 220, 200), 1.6); c.shape([(x - 50, 1160), (x + 50, 1160), (x + 20, 1130), (x - 20, 1130)], BRASS, 1.6, smooth=False)
    rgb, _ = c.done(); return glow(rgb, [(1200, 600)], (40, 30, 14), (900, 600))
CAL_IN_CLOSE = (1200 - CW * 0.68 / 2, 1160 - CH * 0.68, 0.68)    # where the house sits in the close-up set (x0, y0, scale)
def win_center_close(i):
    x0, y0, x1, y1 = win_rect(i); X0, Y0, s = CAL_IN_CLOSE
    return X0 + (x0 + x1) / 2 * s, Y0 + (y0 + y1) / 2 * s

# ================================================================ the tiny paintings
PW, PH = 800, 600
def _stylize(img, zoe=False):
    img = cv2.resize(img, (PW, PH), interpolation=cv2.INTER_AREA)
    out = cv2.stylization(img, sigma_s=45 if not zoe else 70, sigma_r=0.32 if not zoe else 0.5)
    out = np.clip(out.astype(np.float32) * np.array([1.06, 0.98, 0.84]) * 0.95 + np.array([12, 8, 0]), 0, 255).astype(np.uint8)   # old varnish
    r = np.random.default_rng(7)
    for k in range(70):  # craquelure
        x, y = int(r.uniform(0, PW)), int(r.uniform(0, PH)); pts = [(x, y)]
        for j in range(4): x += int(r.uniform(-30, 30)); y += int(r.uniform(-30, 30)); pts.append((x, y))
        cv2.polylines(out, [np.array(pts)], False, (60, 48, 36), 1, cv2.LINE_AA)
    if zoe:  # Zoe's newer, rougher paint
        out = cv2.addWeighted(out, 0.85, cv2.medianBlur(out, 9), 0.15, 0)
    return out

def _put_lodger(img, x, y_feet, sc, face="smile", arms="down", ex=0, ey=0, turn=0.0):
    spr = lodger(face, ex, ey, arms)
    if turn: spr = lodger_flat(spr, turn)
    X.put_actor(img, spr, x - 500 * sc, y_feet - 1960 * sc, sc, shadow=0.3)

def _put_person(img, look, hx, hy, sc, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", alpha=1.0):
    X.put_actor(img, R.person(look, pose, eyes, mouth, lk, brows), hx - 500 * sc, hy - 400 * sc, sc, alpha=alpha, shadow=0.3)

def _crop(img, x0, y0, x1, y1): return cv2.resize(np.ascontiguousarray(img[y0:y1, x0:x1]), (PW * 2, PH * 2))

PAINT_SETS = {}
def _sets():
    if not PAINT_SETS:
        PAINT_SETS["ext"] = build_exterior("night"); PAINT_SETS["hall"] = build_hall(); PAINT_SETS["up"] = build_upstairs()
        PAINT_SETS["kitchen"] = build_kitchen(False); PAINT_SETS["living"] = build_living(True)
    return PAINT_SETS

@functools.lru_cache(maxsize=64)
def painting(key):
    """key -> 800x600 painted miniature (RGB)"""
    S = _sets()
    if key == "blank": return np.full((PH, PW, 3), 60, np.uint8)
    zoe = key.startswith("z_")
    k = key[2:] if zoe else key
    if k in ("yard", "yard_l", "gate", "path", "steps", "porch", "yard_far", "fire_yard"):
        img = S["ext"].copy()
        spot = {"yard_l": ("swing", 0.2), "gate": ("gate", 0.22), "path": ("path", 0.24), "steps": ("steps", 0.25), "porch": ("porch", 0.26), "yard_far": ("fence", 0.1), "fire_yard": ("swing", 0.2)}.get(k)
        if spot: _put_lodger(img, YARD_SPOTS[spot[0]][0], YARD_SPOTS[spot[0]][1], spot[1], arms="knock" if k == "porch" else "down")
        out = _stylize(img[300:1350, 300:2100], zoe)
    elif k in ("hall_step", "hall_door", "hall_empty"):
        img = S["hall"].copy()
        if k == "hall_step": _put_lodger(img, 1150, 1000, 0.52)
        if k == "hall_door": _put_lodger(img, 560, 1010, 0.46)
        out = _stylize(img[100:1350, 200:2200], zoe)
    elif k == "kitchen_door":
        img = S["kitchen"].copy(); _put_lodger(img, 1820, 1040, 0.5); out = _stylize(img[100:1350, 400:2400], zoe)
    elif k in ("landing", "up_far", "up_mid", "bed_door"):
        img = S["up"].copy()
        x, y, sc = {"landing": (380, 1300, 0.62), "up_far": (980, 900, 0.3), "up_mid": (1500, 1100, 0.44), "bed_door": (1460, 880, 0.3)}[k]
        _put_lodger(img, x, y, sc)
        out = _stylize(img[100:1350, 0:2400] if k != "bed_door" else img[260:930, 860:1760], zoe)
    elif k in ("living_family", "fire_lodger"):
        img = S["living"].copy()
        if k == "living_family":
            for (look, hx, sc) in ((MARCUS, 1150, 0.36), (ZOE, 1330, 0.33), (THEO, 1470, 0.3)): _put_person(img, look, hx, 700, sc)
            _put_lodger(img, 1300, 1060, 0.48, "grin")
        else:
            _put_lodger(img, 1000, 1000, 0.32)
        out = _stylize(img[150:1350, 300:2100], zoe)
        if k == "fire_lodger":
            fl = np.zeros_like(out); yy, xx = np.mgrid[0:PH, 0:PW]
            out = np.clip(out * 0.6 + np.exp(-(((xx - 400) / 300.0) ** 2 + ((yy - 420) / 260.0) ** 2))[..., None] * np.array([255, 120, 20]), 0, 255).astype(np.uint8)
    elif k == "tree":
        img = S["living"].copy(); out = _stylize(img[150:1150, 0:1340], zoe)
    elif k == "kitchen_cozy":
        img = build_kitchen(True); out = _stylize(img[100:1100, 700:2400], zoe)
    elif k in ("cat", "cat_m"):
        c = Canvas(PW, PH); rect(c, 0, 0, PW, PH, (70, 54, 50), 0); rect(c, 420, 60, 760, 420, (40, 46, 70), 2.0)
        for j in range(14): c.ell((440 + (j * 53) % 300, 80 + (j * 41) % 320, 446 + (j * 53) % 300, 86 + (j * 41) % 320), (230, 230, 240))
        c.stroke([(590, 60), (590, 420)], 5, (150, 120, 80)); rect(c, 380, 420, 800, 460, (150, 120, 80), 2.0)
        c.shape([(470, 420), (480, 370), (540, 350), (620, 356), (660, 380), (690, 420)], (24, 22, 26), 2.0)      # cat body
        c.ell((430, 360, 500, 420), (24, 22, 26), 2.0); c.shape([(440, 372), (446, 340), (462, 364)], (24, 22, 26), 1.4, smooth=False); c.shape([(470, 364), (486, 338), (492, 366)], (24, 22, 26), 1.4, smooth=False)
        c.stroke([(690, 420), (740, 440), (760, 410)], 7, (24, 22, 26))
        rect(c, 0, 520, PW, PH, (90, 64, 50), 0)
        rgb, _ = c.done()
        _put_person(rgb, SOLDIER, 190, 300, 0.3, "wide" if k == "cat_m" else "open", "closed", (0.6, 0), "worried" if k == "cat_m" else "neutral")
        rgb[:, :360] = (rgb[:, :360] * 0.55).astype(np.uint8)                                                  # he sits in the shadow
        out = _stylize(rgb)
    elif k in ("rosie", "rosie_frost", "rosie_look"):
        c = Canvas(PW, PH); rect(c, 0, 0, PW, PH, (60, 50, 60), 0); rect(c, 140, 40, 660, 600, (230, 226, 210), 2.4); rect(c, 170, 70, 630, 600, (150, 170, 196), 1.6)
        rgb, _ = c.done()
        _put_person(rgb, ROSIE, 400, 300, 0.45, "open", "closed", (0, 0) if k != "rosie_look" else (0, 0.0), "worried" if k != "rosie" else "neutral")
        frost = np.random.default_rng(1).random((PH, PW)).astype(np.float32); frost = cv2.GaussianBlur(frost, (0, 0), 6)
        fm = np.zeros((PH, PW), np.float32); fm[70:600, 170:630] = 1
        rgb = np.clip(rgb * (1 - 0.22 * fm[..., None]) + fm[..., None] * (frost[..., None] * 50 + 30), 0, 255).astype(np.uint8)
        cv2.line(rgb, (400, 70), (400, 600), (230, 226, 210), 12); cv2.line(rgb, (170, 330), (630, 330), (230, 226, 210), 12)
        out = _stylize(rgb)
        if k == "rosie_frost":
            im = Image.fromarray(out); d = ImageDraw.Draw(im); f = ImageFont.truetype(HAND, 34)
            for j, s in enumerate(("HE TAKES THE ONE", "WHO OPENS", "THE DOORS")): d.text((400, 440 + j * 46), s, font=f, fill=(250, 252, 255), anchor="mm", stroke_width=3, stroke_fill=(60, 70, 90))
            out = np.array(im)
    elif k in ("fire", "fire_w"):
        c = Canvas(PW, PH); rect(c, 0, 0, PW, PH, (80, 44, 36), 0); rect(c, 220, 160, 700, 600, (120, 64, 50), 2.0); rect(c, 300, 260, 620, 600, (20, 14, 12), 2.0)
        for j in range(5): c.shape([(330 + j * 60, 600), (360 + j * 60, 380 - (j % 2) * 60), (390 + j * 60, 600)], (250, 150, 40), 0)
        for j in range(4): c.shape([(350 + j * 70, 600), (370 + j * 70, 470), (390 + j * 70, 600)], (255, 230, 120), 0)
        rect(c, 180, 130, 740, 166, (110, 78, 52), 2.0)
        rgb, _ = c.done(); rgb = glow(rgb, [(460, 480)], (120, 60, 10), (260, 200))
        _put_person(rgb, OLDWOMAN, 95, 330, 0.28, "wide" if k == "fire_w" else "half", "closed", (0.5, 0), "worried", "scared" if k == "fire_w" else "idle")
        out = _stylize(rgb)
    elif k == "room_locked":   # Zoe's painted little room with the door + the lock (the Lodger inside, behind it)
        c = Canvas(PW, PH); rect(c, 0, 0, PW, PH, (90, 60, 50), 0); wallpaper(c, 0, 0, PW, 470, (110, 70, 60), (124, 80, 68), 60); rect(c, 0, 470, PW, PH, (70, 50, 36), 0)
        rect(c, 280, 120, 520, 470, (60, 110, 70), 2.4); rect(c, 300, 140, 500, 470, (50, 96, 60), 1.6); c.ell((470, 300, 490, 320), BRASS, 1.2)
        rect(c, 450, 330, 510, 400, (200, 170, 70), 2.0); c.ell((462, 300, 498, 344), None, 4, (200, 170, 70, 255))   # padlock
        rgb, _ = c.done(); out = _stylize(rgb, True)
    elif k == "room_open":
        c = Canvas(PW, PH); rect(c, 0, 0, PW, PH, (90, 60, 50), 0); wallpaper(c, 0, 0, PW, 470, (110, 70, 60), (124, 80, 68), 60); rect(c, 0, 470, PW, PH, (70, 50, 36), 0)
        rect(c, 280, 120, 520, 470, (10, 8, 10), 2.4); c.shape([(300, 120), (200, 90), (200, 500), (300, 470)], (50, 96, 60), 2.0, smooth=False)
        rect(c, 220, 480, 260, 520, (200, 170, 70), 1.6)
        rgb, _ = c.done(); out = _stylize(rgb, True)
    else:
        out = np.full((PH, PW, 3), 60, np.uint8)
    return out

def window_view(key, frame_col=(112, 84, 50)):
    """a single window of the Winter House filling the frame: the painting + carved frame + open shutters (2400x1350)"""
    img = np.zeros((SH, SW, 3), np.uint8); img[:] = (36, 70, 52)
    for y in range(0, SH, 30): cv2.line(img, (0, y), (SW, y), (28, 56, 42), 2)
    p = cv2.resize(painting(key), (1440, 1080), interpolation=cv2.INTER_LINEAR)
    x0, y0 = 480, 135; img[y0:y0 + 1080, x0:x0 + 1440] = p
    cv2.rectangle(img, (x0 - 40, y0 - 40), (x0 + 1480, y0 + 1120), (190, 160, 90), 40); cv2.rectangle(img, (x0 - 60, y0 - 60), (x0 + 1500, y0 + 1140), (24, 22, 24), 4)
    for s in (-1, 1):
        xa = x0 - 420 if s < 0 else x0 + 1500
        cv2.rectangle(img, (xa, y0), (xa + 360, y0 + 1080), frame_col, -1); cv2.rectangle(img, (xa, y0), (xa + 360, y0 + 1080), (24, 22, 24), 4)
        for k in range(8): cv2.line(img, (xa + 30, y0 + 100 + k * 120), (xa + 330, y0 + 100 + k * 120), (84, 62, 36), 3)
    return img

# ================================================================ title card
def title_card(u, title="THE WINTER HOUSE"):
    im = Image.new("RGB", (K.W, K.H), (8, 6, 10)); d = ImageDraw.Draw(im)
    d.text((K.W / 2, 330), "DREAD ARCHIVE  ·  FILE #003", font=ImageFont.truetype(K.FONT_B, 40), fill=(200, 30, 30), anchor="mm")
    d.text((K.W / 2, 480), title, font=ImageFont.truetype(FB, 140), fill=(226, 220, 214), anchor="mm")
    d.text((K.W / 2, 640), "an original animated horror story", font=ImageFont.truetype(K.FONT_B, 40), fill=(170, 166, 160), anchor="mm")
    fr = np.array(im); return K.fade(fr, min(1, u / 0.5))
