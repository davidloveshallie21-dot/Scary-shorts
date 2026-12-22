"""Ep 11 - FLOOR FOUR AND A HALF: cast, sets and the Attendant (official realtoon style, vertical Short, CANDLEGRIM).
Palette: worn brass + walnut elevator car under amber light; 1970s olive-green hallway with burnt-orange carpet;
the 4-1/2 floor = the same hallway washed out in faded pink-beige.

NEW CREATURE (copy into shared/entities.py later): the Attendant
  attendant_head(c, cx, cy, s, tilt, eyes)  - the head on any rt2.Canvas: long gray-green face, black eyes with amber
                                             pinpoints, a glossy red smile PAINTED onto the skin (flaking at the edges,
                                             painted teeth, doll-pink cheek dots), maroon pillbox cap with gold band + strap
  attendant(neck, bend, arms)               - full body sprite: far too tall, maroon tunic with one column of brass buttons,
                                             gold-braid collar/cuffs, white gloves, long arms spread to hold both elevator
                                             doors; `neck` 0..1 lengthens the thin gray neck (it grows when you look away),
                                             `bend` curls the long neck forward so the head hangs under the lintel
  attendant_scare(k)                        - the jump-scare frame: its face jammed in the closing doors, gloved fingers
                                             hooked round both door edges
  paint_smile / uniform_overlay             - the same painted smile / uniform put on a realtoon sprite (Arjun at the end)
It never walks on screen. It only holds the doors, smiles, and says "Going down?"."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K, toonfx as X, realtoon as R, lowbody as LB
from rt2 import Canvas, sh

ST, HC = R.SKIN_TONES, R.HAIR_COLORS
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ---------------------------------------------------------------- cast (inclusive: three skin tones, three builds, three ages)
OLIVE = (96, 104, 56); HOOD = (128, 128, 134)
# Arjun, 15: light-brown South Asian skin, slim, messy black hair, puffy olive jacket over a gray hoodie, backpack
ARJUN = R.Look(female=False, skin=ST["tan"], hair=HC["black"], hair_style="messy", top=OLIVE, top_style="jacket", top2=HOOD,
               build="slim", age=15, iris=(40, 28, 20), shoulder_k=0.9)
ARJUN_LEGS = LB.Legs((58, 72, 104), (52, 52, 58), "jeans", sole=(226, 224, 216), shoe_kind="sneaker")
# the thing that came home as him: same face, gray hoodie only (his olive jacket is on the hook)
ARJUN_HOME = R.Look(female=False, skin=ST["tan"], hair=HC["black"], hair_style="messy", top=HOOD, top_style="hoodie", top2=(110, 110, 116),
                    build="slim", age=15, iris=(40, 28, 20), shoulder_k=0.9)
# Arjun at the end: in the maroon uniform (tunic drawn as a sweater base + uniform_overlay)
MAROON = (118, 26, 38); GOLD = (204, 164, 70); GLOVE = (238, 236, 228)
ARJUN_UNI = R.Look(female=False, skin=ST["tan"], hair=HC["black"], hair_style="messy", top=MAROON, top_style="sweater", top2=MAROON,
                   build="slim", age=15, iris=(40, 28, 20), shoulder_k=0.9)
# Mom, 40s: Indian woman, brown skin, average build, long black braid, blue cardigan over a cream top
MOM = R.Look(female=True, skin=ST["brown"], hair=HC["black"], hair_style="short", top=(64, 92, 132), top_style="coat", top2=(226, 214, 190),
             build="average", age=44, iris=(44, 30, 22), lips=(140, 70, 70))
# Mrs. Duda in 2B: elderly, fair skin, heavy build, gray bun, glasses, mauve sweater
NEIGHBOR = R.Look(female=True, skin=ST["fair"], hair=HC["gray"], hair_style="bun", top=(146, 104, 132), top_style="sweater",
                  build="heavy", age=79, glasses=True, iris=(80, 100, 120))

def mixc(a, b, u): u = min(1, max(0, u)); return tuple(int(x + (y - x) * u) for x, y in zip(a, b))
def _rect(c, x0, y0, x1, y1, col, lw=2.0, line=None):
    if line is None: c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, lw, smooth=False)
    else: c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, lw, smooth=False, line=line)
def comp(dst, layer): rgb, m = layer; return K.blend(dst, rgb, m)
def over(spr, ov):
    """blend an overlay (rgb, mask) on top of a sprite (rgb, mask)"""
    rgb, m = spr; o, om = ov
    return K.blend(rgb, o, om), np.maximum(m, om)

# ---------------------------------------------------------------- sprite touch-ups for the cast
def puffy(spr, col=OLIVE):
    """quilted puffy-jacket look: curved stitch channels across every olive area, a lit bulge between them"""
    rgb, m = spr; f = rgb.astype(np.float32)
    c = np.array(col, np.float32); s = f.sum(2) + 1
    ratio = f / s[..., None]; cr = c / c.sum()
    near = (np.abs(ratio - cr).sum(2) < 0.05) & (s > 60) & (m > 0.5)
    yy, xx = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]].astype(np.float32)
    ph = ((yy + 18 * np.cos((xx - 500) / 160)) % 96) / 96
    k = np.where(ph < 0.05, 0.62, 1.0 + 0.10 * np.sin(ph * math.pi))
    out = f * np.where(near, k, 1.0)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8), m

def backpack(spr, sw=196):
    """two dark backpack straps over the shoulders (sw = shoulder half-width in sprite px)"""
    c = Canvas(spr[0].shape[1], spr[0].shape[0])
    for s in (-1, 1):
        x0 = 500 + s * (sw - 52)
        c.shape([(x0 - 22, 616), (x0 + 22, 616), (x0 + 30 * s + 18, 1000), (x0 + 30 * s - 18, 1000)], (40, 44, 52), 2.0, smooth=False)
        c.stroke([(x0 - 14, 622), (x0 + 30 * s - 10, 994)], 1.0, (70, 76, 86))
        _rect(c, x0 + 22 * s - 22, 840, x0 + 22 * s + 22, 868, (150, 150, 156), 1.4)   # buckle
    return over(spr, c.done())

def braid(spr):
    """long black braid falling over her right shoulder (screen left), drawn as overlapping plaits"""
    c = Canvas(spr[0].shape[1], spr[0].shape[0]); hc = HC["black"]; hl = (70, 64, 68)
    pts = [(372, 420), (352, 520), (338, 620), (330, 720), (326, 820), (330, 900)]
    c.stroke([(380, 300), (370, 420)], 34, hc)
    for k in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        for j in range(3):
            u = j / 3; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; w = 30 - k * 2.4
            c.shape([(x - w, y - 4), (x, y - 22), (x + w, y - 4), (x, y + 30)], hc, 1.6)
            c.stroke([(x - w * 0.6, y - 4), (x, y - 14)], 2, hl)
    c.ell((316, 896, 344, 920), (180, 60, 60), 1.2)          # red hair tie
    c.shape([(320, 916), (340, 916), (346, 960), (330, 976), (314, 958)], hc, 1.4)
    return over(spr, c.done())

def gloves_on(spr, skin):
    """turn the bare hands of a realtoon sprite (pixels below the collar that match the skin hue) into white gloves"""
    rgb, m = spr; f = rgb.astype(np.float32); s = f.sum(2) + 1
    cr = np.array(skin, np.float32) / sum(skin)
    near = (np.abs(f / s[..., None] - cr).sum(2) < 0.06) & (m > 0.3)
    near[:1000] = False                                     # head + neck stay skin
    lum = s / sum(skin)
    g = np.clip(np.array(GLOVE, np.float32)[None, None] * np.clip(lum, 0.55, 1.05)[..., None], 0, 255)
    out = np.where(near[..., None], g, f)
    return out.astype(np.uint8), m

def draw_cap(c, cx, cy, s=1.0, rot=0.0):
    """maroon pillbox cap with a gold band, a little brass button and a gold chin strap (head centre cx, cy)"""
    a = math.radians(rot)
    def T(x, y): return (cx + (x * math.cos(a) - y * math.sin(a)) * s, cy + (x * math.sin(a) + y * math.cos(a)) * s)
    P = lambda pts: [T(x, y) for x, y in pts]
    c.stroke(P([(-104, -120), (-112, 20), (-60, 150), (0, 166), (60, 150), (112, 20), (104, -120)]), 4 * s, GOLD)      # chin strap
    c.shape(P([(-100, -150), (-96, -256), (-60, -272), (60, -272), (96, -256), (100, -150), (60, -136), (-60, -136)]), MAROON, 2.6 * s)
    c.shape(P([(-96, -256), (-60, -276), (60, -276), (96, -256), (60, -240), (-60, -240)]), sh(MAROON, 1.25), 1.6 * s)  # top
    c.shape(P([(-101, -176), (101, -176), (100, -146), (60, -132), (-60, -132), (-101, -146)]), GOLD, 1.8 * s)           # band
    for k in range(9): c.stroke(P([(-90 + k * 22, -172), (-84 + k * 22, -138)]), 1.0 * s, sh(GOLD, 0.7))
    bx, by = T(0, -200); c.ell((bx - 12 * s, by - 12 * s, bx + 12 * s, by + 12 * s), (226, 190, 96), 1.4 * s)
    c.shape(P([(66, -252), (94, -254), (98, -178), (70, -178)]), sh(MAROON, 0.75), 0, smooth=False)                                # shade side

def draw_painted_smile(c, cx, my, s=1.0, rot=0.0, ocx=None, ocy=None, flake=1.0):
    """the Attendant's smile: glossy red paint on the skin, a flat band of painted teeth, flaking edges, doll cheek dots.
    (cx, my) = centre of the mouth; rotation about (ocx, ocy) (the head centre)"""
    ocx = cx if ocx is None else ocx; ocy = my if ocy is None else ocy; a = math.radians(rot)
    def T(x, y):
        px, py = cx + x * s - ocx, my + y * s - ocy
        return (ocx + px * math.cos(a) - py * math.sin(a), ocy + px * math.sin(a) + py * math.cos(a))
    P = lambda pts: [T(x, y) for x, y in pts]
    for sx in (-1, 1):   # painted cheek dots
        x0, y0 = T(sx * 74, -52); c.ell((x0 - 24 * s, y0 - 18 * s, x0 + 24 * s, y0 + 18 * s), (206, 120, 120), 0)
    top = [(-92, -30), (-60, -4), (-30, 6), (0, 8), (30, 6), (60, -4), (92, -30)]
    bot = [(92, -30), (74, 18), (40, 46), (0, 54), (-40, 46), (-74, 18), (-92, -30)]
    c.shape(P(top + bot[1:-1]), (172, 26, 36), 2.2 * s, line=(70, 10, 16))
    tb = [(-70, -2), (-30, 12), (0, 14), (30, 12), (70, -2), (60, 18), (30, 28), (0, 30), (-30, 28), (-60, 18)]
    c.shape(P(tb), (238, 230, 210), 0, smooth=True)
    for k in range(-5, 6): c.stroke(P([(k * 12, 10 - abs(k) * 1.6), (k * 12.4, 28 - abs(k) * 2.2)]), 1.0 * s, (150, 130, 110), smooth=False)
    c.stroke(P([(-64, 2), (-20, 16), (30, 14), (62, 2)]), 1.0 * s, (110, 20, 26))
    c.stroke(P([(-50, 30), (-10, 42), (30, 40)]), 3.2 * s, (236, 120, 120))          # gloss on the paint
    c.stroke(P([(-96, -36), (-100, -44)]), 2.0 * s, (70, 10, 16)); c.stroke(P([(96, -36), (100, -44)]), 2.0 * s, (70, 10, 16))
    r = np.random.default_rng(4)
    for k in range(int(9 * flake)):   # flakes: chips of paint missing at the edge, gray skin beneath
        u = r.uniform(0.05, 0.95); i = int(u * (len(bot) - 2)) + 1; x, y = bot[i]; x += r.uniform(-8, 8); y += r.uniform(-6, 2)
        w = r.uniform(4, 9); c.shape(P([(x - w, y), (x, y - w * 0.6), (x + w, y + 1), (x, y + w * 0.7)]), (150, 152, 136), 0.8 * s, smooth=False, line=(90, 30, 30))

ATT_SKIN = (166, 170, 150)
def attendant_head(c, cx, cy, s=1.0, tilt=0.0, eyes="open", cap=True):
    """the Attendant's head on any rt2 Canvas: head centre (cx, cy); s = scale (1 = 330 px tall); tilt in degrees"""
    a = math.radians(tilt)
    def T(x, y): return (cx + (x * math.cos(a) - y * math.sin(a)) * s, cy + (x * math.sin(a) + y * math.cos(a)) * s)
    P = lambda pts: [T(x, y) for x, y in pts]
    sk = ATT_SKIN; skd = sh(sk, 0.78)
    for sx in (-1, 1):   # small flat ears set too low
        c.shape(P([(sx * 96, -10), (sx * 118, -18), (sx * 122, 20), (sx * 112, 58), (sx * 94, 60)]), sk, 1.8 * s)
    head = [(-100, -150), (-106, -40), (-100, 50), (-86, 110), (-56, 154), (-22, 176), (0, 180), (22, 176), (56, 154), (86, 110), (100, 50), (106, -40), (100, -150), (60, -186), (0, -196), (-60, -186)]
    c.shape(P(head), sk, 2.6 * s)
    c.shape(P([(70, -150), (92, -60), (94, 40), (82, 110), (52, 150), (20, 172), (40, 130), (60, 60), (64, -40), (52, -130)]), skd, 0)   # far side shadow
    c.shape(P([(-76, -120), (-60, -150), (-20, -168), (-40, -130), (-66, -96)]), sh(sk, 1.1), 0)                                      # forehead light
    c.stroke(P([(-40, 70), (-56, 120), (-36, 150)]), 1.2 * s, sh(sk, 0.7)); c.stroke(P([(40, 70), (56, 120), (36, 150)]), 1.2 * s, sh(sk, 0.7))
    # eyes: too far apart, perfectly round, black, an amber pinpoint deep in each; heavy fixed lids; thin painted-on high brows
    for sx in (-1, 1):
        ex, ey = sx * 50, -36
        c.shape(P([(ex - 34, ey + 2), (ex - 16, ey - 20), (ex + 16, ey - 20), (ex + 34, ey + 2), (ex + 14, ey + 22), (ex - 14, ey + 22)]), sh(sk, 0.62), 0)  # sunken socket
        if eyes == "closed":
            c.stroke(P([(ex - 26, ey), (ex, ey + 6), (ex + 26, ey)]), 2.4 * s, (24, 20, 20)); continue
        x0, y0 = T(ex, ey); r_ = 23 * s
        c.ell((x0 - r_, y0 - r_ * 0.92, x0 + r_, y0 + r_ * 0.92), (8, 8, 10), 2.0 * s, line=(20, 14, 14))
        px, py = T(ex + sx * 2, ey + 1); c.ell((px - 3.6 * s, py - 3.6 * s, px + 3.6 * s, py + 3.6 * s), (236, 168, 60), 0)
        hx, hy = T(ex - 8, ey - 10); c.ell((hx - 3 * s, hy - 3 * s, hx + 3 * s, hy + 3 * s), (200, 206, 210), 0)
        c.stroke(P([(ex - 30, ey - 12), (ex, ey - 26), (ex + 30, ey - 12)]), 3.0 * s, (30, 24, 24))
        c.stroke(P([(ex - 26, ey - 82), (ex, ey - 90), (ex + 28, ey - 84)]), 2.2 * s, (70, 60, 56))      # painted brow, too high
    c.stroke(P([(-4, -20), (-8, 40), (-16, 66), (-4, 72), (8, 68)]), 1.6 * s, sh(sk, 0.55))           # long thin nose
    # the smile is placed in head space (y = +106 below the head centre)
    def Tm(x, y): return T(x, y + 106)
    for sx in (-1, 1):
        x0, y0 = T(sx * 70, 54); c.ell((x0 - 22 * s, y0 - 16 * s, x0 + 22 * s, y0 + 16 * s), (206, 122, 122), 0)
    top = [(-88, -28), (-58, -4), (-30, 6), (0, 8), (30, 6), (58, -4), (88, -28)]
    bot = [(88, -28), (72, 16), (40, 42), (0, 50), (-40, 42), (-72, 16), (-88, -28)]
    PM = lambda pts: [Tm(x, y) for x, y in pts]
    c.shape(PM(top + bot[1:-1]), (172, 26, 36), 2.2 * s, line=(70, 10, 16))
    c.shape(PM([(-68, -2), (-30, 12), (0, 14), (30, 12), (68, -2), (58, 16), (30, 26), (0, 28), (-30, 26), (-58, 16)]), (238, 230, 210), 0)
    for k in range(-5, 6): c.stroke(PM([(k * 11.5, 10 - abs(k) * 1.5), (k * 12, 26 - abs(k) * 2.0)]), 1.0 * s, (150, 130, 110), smooth=False)
    c.stroke(PM([(-48, 28), (-10, 38), (28, 36)]), 3.0 * s, (238, 120, 120))
    r = np.random.default_rng(4)
    for k in range(9):
        i = int(r.uniform(0.05, 0.95) * (len(bot) - 2)) + 1; x, y = bot[i]; x += r.uniform(-8, 8); y += r.uniform(-4, 3); w = r.uniform(4, 8)
        c.shape(PM([(x - w, y), (x, y - w * 0.6), (x + w, y + 1), (x, y + w * 0.7)]), (150, 152, 136), 0.8 * s, smooth=False, line=(90, 30, 30))
    for k in range(3):   # hairline cracks running out of the paint at the corners
        sx = 1 if k != 1 else -1; c.stroke(PM([(sx * 88, -28), (sx * (100 + k * 6), -40 - k * 8), (sx * (104 + k * 4), -56 - k * 6)]), 1.0 * s, (90, 94, 82))
    if cap: draw_cap(c, cx, cy, s, tilt)

@functools.lru_cache(maxsize=24)
def attendant(neck=0.0, bend=0.0, arms="doors", reach=640, tilt=0.0):
    """full-body sprite (rgb, mask), 1400 x 3300, feet at y=3250, body centre x=700.
    neck 0..1 = how far the thin neck has grown; bend 0..1 = the long neck curls forward/down so the head hangs lower;
    arms: 'doors' = both long arms spread to the door edges (reach = sprite px from the centre), 'down' = hanging"""
    c = Canvas(1400, 3300); cx = 700; FEET = 3250
    TUN, TUND = MAROON, sh(MAROON, 0.72); PANT = (44, 22, 30)
    # legs: long, thin, dark trousers with a gold side stripe, black shoes
    for sx in (-1, 1):
        x0 = cx + sx * 62
        c.shape([(x0 - 62, 1960), (x0 + 62, 1960), (x0 + sx * 6 + 46, FEET - 70), (x0 + sx * 6 - 46, FEET - 70)], PANT, 2.4, smooth=False)
        c.stroke([(x0 + sx * 44, 1980), (x0 + sx * 40, FEET - 80)], 5, GOLD)
        c.shape([(x0 + sx * 6 - 48, FEET - 80), (x0 + sx * 6 + 48, FEET - 80), (x0 + sx * 40 + 70, FEET - 20), (x0 + sx * 30 + 64, FEET), (x0 + sx * 6 - 54, FEET)], (20, 18, 22), 2.4)
        c.stroke([(x0 + sx * 6 - 20, FEET - 60), (x0 + sx * 30 + 30, FEET - 36)], 3, (110, 110, 120))
    # tunic: long narrow torso, short jacket that ends in a pointed front at the hips
    SHY = 1150; sw = 196
    tor = [(cx - 60, SHY - 40), (cx - sw + 30, SHY - 6), (cx - sw, SHY + 50), (cx - 170, SHY + 300), (cx - 140, SHY + 600), (cx - 156, 1960), (cx, 2010), (cx + 156, 1960), (cx + 140, SHY + 600), (cx + 170, SHY + 300), (cx + sw, SHY + 50), (cx + sw - 30, SHY - 6), (cx + 60, SHY - 40)]
    c.shape(tor, TUN, 2.8)
    c.shape([(cx + 90, SHY + 40), (cx + sw - 8, SHY + 60), (cx + 160, SHY + 320), (cx + 132, SHY + 600), (cx + 148, 1950), (cx + 70, 1984), (cx + 96, SHY + 600)], TUND, 0)
    c.stroke([(cx - 150, 1900), (cx, 1952), (cx + 150, 1900)], 4, GOLD)                                           # gold hem piping
    c.stroke([(cx, SHY - 30), (cx, 2006)], 2.0, sh(TUN, 0.5))
    for k in range(6):   # one column of brass buttons
        by = SHY + 60 + k * 140; c.ell((cx - 20, by - 20, cx + 20, by + 20), (196, 150, 60), 1.8)
        c.ell((cx - 9, by - 12, cx + 2, by - 2), (250, 222, 150), 0); c.stroke([(cx - 12, by + 8), (cx + 12, by + 8)], 1.0, (120, 90, 30))
    for (a_, b_) in (((cx - 120, SHY + 420), (cx - 40, SHY + 470)), ((cx + 40, SHY + 700), (cx + 110, SHY + 660))): c.stroke([a_, b_], 1.4, sh(TUN, 0.55))
    for sx in (-1, 1):   # epaulettes with a gold edge
        c.shape([(cx + sx * 70, SHY - 30), (cx + sx * (sw + 6), SHY + 4), (cx + sx * (sw + 6), SHY + 46), (cx + sx * 80, SHY + 20)], sh(TUN, 1.1), 2.0)
        c.stroke([(cx + sx * (sw + 6), SHY + 4), (cx + sx * (sw + 6), SHY + 46)], 6, GOLD)
    # arms (long): sleeves of the tunic, gold cuff, white gloves
    def sleeve(p0, p1, w0, w1):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        c.shape([(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1), (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)], TUN, 2.6, smooth=False)
    for sx in (-1, 1):
        shp = (cx + sx * (sw - 20), SHY + 40)
        if arms == "doors":
            el = (cx + sx * (sw + reach) * 0.5, SHY + 150); wr = (cx + sx * reach, SHY + 210)
        else:
            el = (cx + sx * (sw + 20), SHY + 470); wr = (cx + sx * (sw + 6), SHY + 900)
        sleeve(shp, el, 44, 40); c.ell((el[0] - 40, el[1] - 40, el[0] + 40, el[1] + 40), TUN, 2.4); sleeve(el, wr, 40, 34)
        c.ell((el[0] - 38, el[1] - 38, el[0] + 38, el[1] + 38), TUN, 0)
        dx, dy = wr[0] - el[0], wr[1] - el[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        cf = [(wr[0] - ux * 34 + nx * 38, wr[1] - uy * 34 + ny * 38), (wr[0] + nx * 38, wr[1] + ny * 38), (wr[0] - nx * 38, wr[1] - ny * 38), (wr[0] - ux * 34 - nx * 38, wr[1] - uy * 34 - ny * 38)]
        c.shape(cf, GOLD, 2.0, smooth=False)
        # gloved hand: long fingers continuing the arm line
        hx, hy = wr[0] + ux * 20, wr[1] + uy * 20
        c.shape([(hx + nx * 34, hy + ny * 34), (hx + ux * 110 + nx * 36, hy + uy * 110 + ny * 36), (hx + ux * 130, hy + uy * 130), (hx + ux * 110 - nx * 30, hy + uy * 110 - ny * 30), (hx - nx * 32, hy - ny * 32)], GLOVE, 2.2)
        for j in range(4):
            o = -24 + j * 17; bx_, by_ = hx + ux * 108 + nx * o, hy + uy * 108 + ny * o
            c.shape([(bx_ + nx * 8, by_ + ny * 8), (bx_ + ux * (100 - abs(j - 1.5) * 18) + nx * 6, by_ + uy * (100 - abs(j - 1.5) * 18) + ny * 6),
                     (bx_ + ux * (112 - abs(j - 1.5) * 18), by_ + uy * (112 - abs(j - 1.5) * 18)), (bx_ + ux * (100 - abs(j - 1.5) * 18) - nx * 6, by_ + uy * (100 - abs(j - 1.5) * 18) - ny * 6), (bx_ - nx * 8, by_ - ny * 8)], GLOVE, 1.6)
        for j in range(3): c.stroke([(hx + ux * 30 + nx * (-14 + j * 14), hy + uy * 30 + ny * (-14 + j * 14)), (hx + ux * 84 + nx * (-14 + j * 14), hy + uy * 84 + ny * (-14 + j * 14))], 1.2, (180, 176, 168))
    # high stand collar with gold braid
    c.shape([(cx - 66, SHY - 90), (cx + 66, SHY - 90), (cx + 74, SHY - 20), (cx - 74, SHY - 20)], TUN, 2.4, smooth=False)
    for y in (SHY - 82, SHY - 30): c.stroke([(cx - 66, y), (cx + 66, y)], 6, GOLD)
    # the neck: thin, gray, tendons; grows (neck) and curls forward (bend)
    L = 120 + 640 * neck
    base = (cx, SHY - 84)
    n_pts = []; ang = 0.0
    steps = 14
    for i in range(steps + 1):
        u = i / steps; ang = bend * 1.9 * max(0, u - 0.35) ** 1.2   # radians of forward curl (drawn as sideways lean + drop)
        if i == 0: n_pts.append(base); continue
        px, py = n_pts[-1]; seg = L / steps
        n_pts.append((px + math.sin(ang) * seg * 0.9, py - math.cos(ang) * seg))
    nw = 30
    left = [(x - nw - (4 if i == 0 else 0), y) for i, (x, y) in enumerate(n_pts)]; right = [(x + nw, y) for (x, y) in n_pts]
    c.shape(left + right[::-1], ATT_SKIN, 2.4)
    for i in range(1, len(n_pts) - 1, 2):
        x, y = n_pts[i]; c.stroke([(x - nw + 6, y), (x - 8, y + 6)], 1.0, sh(ATT_SKIN, 0.7))     # ring creases in the skin
    c.stroke([(x + nw - 8, y) for (x, y) in n_pts[1:-1]], 6, sh(ATT_SKIN, 0.8))
    for sx in (-1, 1): c.stroke([(x + sx * 12, y) for (x, y) in n_pts[:-2]], 1.2, sh(ATT_SKIN, 0.68))
    hx, hy = n_pts[-1]; tdeg = math.degrees(ang) * 0.9 + tilt
    attendant_head(c, hx + math.sin(math.radians(tdeg)) * 150, hy - math.cos(math.radians(tdeg)) * 150, 1.0, tdeg)
    rgb, m = c.done(); return rgb, m

def glove_fingers(c, x, y, s=1.0, side=1, n=4):
    """white-gloved fingertips hooked round a door edge at (x, y): side=1 the hand is to the right of the edge, -1 left"""
    for j in range(n):
        yy = y + j * 36 * s; L = (84 - abs(j - 1.5) * 12) * s
        pts = [(x - side * 6 * s, yy - 13 * s), (x + side * L * 0.55, yy - 15 * s), (x + side * L * 0.8, yy - 6 * s), (x + side * L, yy + 10 * s), (x + side * L * 0.86, yy + 18 * s), (x + side * L * 0.5, yy + 13 * s), (x - side * 6 * s, yy + 13 * s)]
        c.shape(pts, GLOVE, 2.0 * s)
        c.stroke([(x + side * L * 0.45, yy - 12 * s), (x + side * L * 0.5, yy + 11 * s)], 1.2 * s, (190, 186, 178))   # knuckle crease

# ---------------------------------------------------------------- the elevator car: panel close-up (1400 x 2400)
WAL = (104, 66, 40); WAL_D = (70, 44, 28); BRASS = (190, 150, 74); BRASS_D = (128, 96, 44); AMBER = (255, 176, 70)
BTN_Y = {"6": 470, "5": 700, "4½": 930, "4": 1160, "3": 1390, "2": 1620, "L": 1850}
PX = 720
def walnut(c, x0, y0, x1, y1, seed=0, base=WAL):
    r = np.random.default_rng(seed); _rect(c, x0, y0, x1, y1, base, 0)
    for k in range(int((x1 - x0) / 9)):
        x = x0 + r.uniform(0, x1 - x0); w = r.uniform(1.0, 2.6); col = sh(base, r.uniform(0.7, 0.92))
        c.stroke([(x, y0), (x + r.uniform(-14, 14), (y0 + y1) / 2), (x + r.uniform(-10, 10), y1)], w, col)
    for k in range(int((x1 - x0) * (y1 - y0) / 400000) + 1):   # oval knots / figure in the grain
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); c.ell((x - 18, y - 46, x + 18, y + 46), None, 1.4, sh(base, 0.66))

@functools.lru_cache(maxsize=12)
def build_panel(lit=None, glow45=1.0):
    """brass button panel on walnut. lit = the button key that is lit amber (the 4½ button always glows faintly: glow45)"""
    c = Canvas(1400, 2400)
    walnut(c, 0, 0, 1400, 2400, 1)
    for x in (300, 1140): c.shape([(x - 10, 0), (x + 10, 0), (x + 10, 2400), (x - 10, 2400)], BRASS_D, 1.4, smooth=False)   # brass trim strips
    c.shape([(PX - 250, 250), (PX + 250, 250), (PX + 250, 2190), (PX - 250, 2190)], sh(BRASS, 0.95), 3.0, smooth=False)
    c.shape([(PX - 228, 272), (PX + 228, 272), (PX + 228, 2168), (PX - 228, 2168)], BRASS, 1.4, smooth=False)
    r = np.random.default_rng(2)
    for k in range(90):   # brushed + worn brass: scratches and a darker patina where hands go
        x = PX + r.uniform(-220, 220); y = r.uniform(280, 2160); L = r.uniform(20, 90)
        c.stroke([(x, y), (x + L, y + r.uniform(-3, 3))], r.uniform(0.6, 1.4), sh(BRASS, r.uniform(0.82, 1.12)))
    for (x, y) in ((PX - 210, 290), (PX + 210, 290), (PX - 210, 2150), (PX + 210, 2150)):   # screws
        c.ell((x - 12, y - 12, x + 12, y + 12), sh(BRASS, 0.8), 1.4); c.stroke([(x - 8, y - 4), (x + 8, y + 4)], 2, sh(BRASS, 0.5))
    for key, y in BTN_Y.items():
        is45 = key == "4½"
        c.ell((PX - 96, y - 96, PX + 96, y + 96), BRASS_D, 2.4)               # bezel
        c.ell((PX - 86, y - 86, PX + 86, y + 86), sh(BRASS, 1.08), 1.4)
        on = (lit == key)
        face = (255, 214, 140) if on else ((236, 214, 170) if is45 else (226, 220, 204))
        if is45: face = mixc(face, (255, 190, 100), 0.45 * glow45)
        c.ell((PX - 66, y - 66, PX + 66, y + 66), face, 2.2)
        c.ell((PX - 52, y - 58, PX - 20, y - 36), (255, 250, 240), 0)          # shine
    c.shape([(PX - 70, 2010), (PX + 70, 2010), (PX + 70, 2110), (PX - 70, 2110)], BRASS_D, 2.0, smooth=False)   # open / close row
    rgb, _ = c.done(); im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(F_SERIF, 70); f2 = ImageFont.truetype(F_SERIF, 60)
    for key, y in BTN_Y.items():
        d.text((PX, y + 2), key, font=f if key != "4½" else f2, fill=(40, 30, 24) if not (key == "4½") else (90, 30, 20), anchor="mm")
    fs = ImageFont.truetype(F_SANS_B, 30)
    d.text((PX - 120, 1970), "OPEN", font=fs, fill=(70, 50, 24), anchor="mm"); d.text((PX + 120, 1970), "CLOSE", font=fs, fill=(70, 50, 24), anchor="mm")
    for k, x in enumerate((PX - 120, PX + 120)):
        d.ellipse((x - 50, 2010, x + 50, 2110), fill=(226, 220, 204) if lit != ("open", "close")[k] else (255, 214, 140), outline=(80, 60, 30), width=5)
        if k == 0: d.polygon([(x - 30, 2060), (x - 8, 2040), (x - 8, 2080)], fill=(40, 30, 24)); d.polygon([(x + 30, 2060), (x + 8, 2040), (x + 8, 2080)], fill=(40, 30, 24))
        else: d.polygon([(x - 8, 2060), (x - 30, 2040), (x - 30, 2080)], fill=(40, 30, 24)); d.polygon([(x + 8, 2060), (x + 30, 2040), (x + 30, 2080)], fill=(40, 30, 24))
    d.text((PX, 330), "CAR 2  ·  CAPACITY 2000 LBS", font=ImageFont.truetype(F_SANS_B, 26), fill=(96, 70, 30), anchor="mm")
    rgb = X.enrich_set(np.array(im), ao=0.18)
    yy, xx = np.mgrid[0:2400, 0:1400].astype(np.float32)
    pool = np.exp(-(((xx - 640) / 900) ** 2 + ((yy - 700) / 1300) ** 2))[..., None]
    out = rgb.astype(np.float32) * (0.5 + 0.6 * pool) + pool * np.array([40, 24, 0], np.float32)
    for key, y in BTN_Y.items():   # light from the buttons themselves
        g = (1.0 if lit == key else 0.0) + (0.55 * glow45 if key == "4½" else 0.0)
        if g > 0: out += np.exp(-(((xx - PX) / 150) ** 2 + ((yy - y) / 150) ** 2))[..., None] * np.array([90, 50, 6], np.float32) * g
    return np.clip(out, 0, 255).astype(np.uint8)

def hand_point(tip, ang=-28, s=1.0, glove=False, press=0.0):
    """a pointing hand + sleeve as a (rgb, mask) layer of the panel size. tip = finger tip (set px); ang = degrees from vertical"""
    c = Canvas(1400, 2400); a = math.radians(ang)
    def T(x, y): return (tip[0] + (x * math.cos(a) - y * math.sin(a)) * s, tip[1] + (x * math.sin(a) + y * math.cos(a)) * s)
    P = lambda pts: [T(x, y) for x, y in pts]
    skin = GLOVE if glove else ST["tan"]; ink = (24, 22, 24)
    sleeve = MAROON if glove else OLIVE
    # sleeve (comes in from below, off frame)
    c.shape(P([(-120, 430), (130, 410), (170, 1170), (-150, 1170)]), sleeve, 3.0, smooth=False)
    if glove:
        c.shape(P([(-112, 430), (126, 412), (130, 470), (-110, 490)]), GOLD, 2.2, smooth=False)
        for k in range(2): bx, by = T(-60 + k * 70, 590); c.ell((bx - 16 * s, by - 16 * s, bx + 16 * s, by + 16 * s), (196, 150, 60), 1.6 * s)
    else:
        for k in range(4): c.stroke(P([(-136, 540 + k * 150), (0, 526 + k * 150), (150, 510 + k * 150)]), 2.2 * s, sh(OLIVE, 0.6))   # quilting
        c.shape(P([(-112, 410), (124, 392), (130, 450), (-110, 468)]), sh(OLIVE, 0.85), 2.2, smooth=False)                         # cuff
    # fist with three curled fingers + thumb, index finger extended to the tip
    c.shape(P([(-20, 6), (-24, 70), (-32, 250), (26, 250), (24, 70), (18, 6), (0, -6)]), skin, 2.4)                                # index finger
    c.shape(P([(-92, 220), (-30, 190), (60, 200), (110, 240), (120, 350), (90, 420), (-90, 430), (-120, 350)]), skin, 2.6)
    for k in range(3):   # curled finger knuckles
        y0 = 245 + k * 52; c.shape(P([(0, y0), (100, y0 - 6), (124, y0 + 22), (100, y0 + 46), (0, y0 + 44)]), sh(skin, 0.97), 2.0)
    c.shape(P([(-70, 260), (-104, 296), (-90, 332), (-20, 320), (20, 302), (-30, 284)]), sh(skin, 0.95), 2.2)                  # thumb tucked across
    c.stroke(P([(-18, 60), (16, 58)]), 1.2 * s, sh(skin, 0.7)); c.stroke(P([(-22, 110), (20, 108)]), 1.2 * s, sh(skin, 0.7))
    if not glove: c.shape(P([(-14, 2), (14, 2), (12, 30), (-12, 30)]), sh(skin, 1.12), 1.0)                                       # nail
    else:
        for k in range(3): c.stroke(P([(-40 + k * 30, 270), (-40 + k * 30, 390)]), 1.4 * s, (176, 172, 164))                     # glove stitching
    rgb, m = c.done(); return rgb, m

# ---------------------------------------------------------------- the floor dial above the doors (1400 x 2400 close-up)
DIAL_C = (700, 1420); DIAL_R = 470
DIAL_KEYS = ["L", "2", "3", "4", "5", "6"]
def dial_angle(pos):
    """pos in floor units (0 = L, 3 = 4, 3.5 = the scratch, 4 = 5); returns needle angle in degrees from straight left"""
    return 18 + pos * (144 / 5)

@functools.lru_cache(maxsize=4)
def build_dial():
    c = Canvas(1400, 2400); walnut(c, 0, 0, 1400, 2400, 5)
    cx, cy = DIAL_C; R_ = DIAL_R
    c.shape([(cx - R_ - 90, cy + 90), (cx - R_ - 90, cy - 40)] + [(cx + math.cos(math.radians(180 - a)) * (R_ + 90), cy - math.sin(math.radians(180 - a)) * (R_ + 90)) for a in range(0, 181, 10)] + [(cx + R_ + 90, cy - 40), (cx + R_ + 90, cy + 90)], BRASS, 3.2)
    c.shape([(cx - R_ - 20, cy + 20)] + [(cx + math.cos(math.radians(180 - a)) * (R_ + 20), cy - math.sin(math.radians(180 - a)) * (R_ + 20)) for a in range(0, 181, 10)] + [(cx + R_ + 20, cy + 20)], (60, 36, 18), 2.4)
    c.shape([(cx - R_, cy)] + [(cx + math.cos(math.radians(180 - a)) * R_, cy - math.sin(math.radians(180 - a)) * R_) for a in range(0, 181, 10)] + [(cx + R_, cy)], (250, 196, 110), 1.6)
    for i in range(6):   # tick marks
        a = math.radians(dial_angle(i)); c.stroke([(cx - math.cos(a) * (R_ - 20), cy - math.sin(a) * (R_ - 20)), (cx - math.cos(a) * (R_ - 70), cy - math.sin(a) * (R_ - 70))], 6, (70, 40, 20))
    # the scratched-in mark between 4 and 5: gouged by hand, not printed
    a = math.radians(dial_angle(3.5)); ex, ey = cx - math.cos(a) * (R_ - 40), cy - math.sin(a) * (R_ - 40)
    r = np.random.default_rng(3)
    for k in range(5): c.stroke([(ex + r.uniform(-8, 8), ey + r.uniform(-10, -4)), (ex + r.uniform(-30, 30) * math.cos(a) * 0.3 + r.uniform(-6, 6), ey + 70 + r.uniform(-6, 6))], r.uniform(1.6, 3.4), (60, 30, 14))
    c.ell((cx - 60, cy - 60, cx + 60, cy + 60), BRASS_D, 2.4); c.ell((cx - 30, cy - 30, cx + 30, cy + 30), BRASS, 1.6)
    rgb, _ = c.done(); im = Image.fromarray(rgb); d = ImageDraw.Draw(im); f = ImageFont.truetype(F_SERIF, 92)
    for i, k in enumerate(DIAL_KEYS):
        a = math.radians(dial_angle(i)); d.text((cx - math.cos(a) * (R_ - 150), cy - math.sin(a) * (R_ - 150)), k, font=f, fill=(60, 32, 16), anchor="mm")
    d.text((cx, cy + 200), "FLOOR", font=ImageFont.truetype(F_SANS_B, 46), fill=(150, 112, 50), anchor="mm")
    rgb = X.enrich_set(np.array(im), ao=0.18)
    yy, xx = np.mgrid[0:2400, 0:1400].astype(np.float32)
    glow = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy + 250) / 380) ** 2))[..., None]
    out = rgb.astype(np.float32) * (0.45 + 0.7 * glow) + glow * np.array([70, 40, 0], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

def dial(pos):
    fr = build_dial().copy(); cx, cy = DIAL_C; a = math.radians(dial_angle(pos))
    tip = (cx - math.cos(a) * (DIAL_R - 60), cy - math.sin(a) * (DIAL_R - 60)); tail = (cx + math.cos(a) * 80, cy + math.sin(a) * 80)
    nx, ny = -math.sin(a), math.cos(a)
    pts = np.array([tip, (cx + nx * 16, cy + ny * 16), tail, (cx - nx * 16, cy - ny * 16)], np.int32)
    cv2.fillPoly(fr, [pts + np.array([8, 10])], (40, 24, 12), cv2.LINE_AA)
    cv2.fillPoly(fr, [pts], (24, 18, 16), cv2.LINE_AA); cv2.circle(fr, (cx, cy), 26, (200, 160, 80), -1, cv2.LINE_AA)
    return fr

# ---------------------------------------------------------------- the car, seen from the doors (Arjun stands against the back wall)
@functools.lru_cache(maxsize=4)
def build_car_back(dark=0.0):
    c = Canvas(1400, 2400)
    walnut(c, 0, 0, 1400, 2400, 7)
    _rect(c, 0, 0, 1400, 330, (52, 34, 22), 0)                                  # ceiling band
    c.shape([(380, 60), (1020, 60), (1060, 250), (340, 250)], (236, 200, 140), 2.6, smooth=False)   # frosted amber ceiling light
    for k in range(7): c.stroke([(420 + k * 90, 70), (400 + k * 100, 240)], 1.4, (200, 160, 100))
    for y in (330, 1520, 2110): c.shape([(0, y - 10), (1400, y - 10), (1400, y + 10), (0, y + 10)], BRASS_D, 1.4, smooth=False)
    for x in (230, 1170): c.shape([(x - 10, 330), (x + 10, 330), (x + 10, 2110), (x - 10, 2110)], BRASS_D, 1.4, smooth=False)
    c.shape([(300, 420), (1100, 420), (1100, 1400), (300, 1400)], (70, 60, 50), 3.0, smooth=False)      # smoked bronze mirror panel
    for k in range(5): c.stroke([(340 + k * 160, 440), (300 + k * 160 + 120, 1380)], 6, (90, 78, 64))
    c.shape([(-20, 1480), (1420, 1480), (1420, 1520), (-20, 1520)], BRASS, 2.0, smooth=False)            # handrail
    for x in (180, 1220): c.shape([(x - 14, 1520), (x + 14, 1520), (x + 14, 1580), (x - 14, 1580)], BRASS_D, 1.6, smooth=False)
    # inspection certificate in a brass frame, right of the mirror
    c.shape([(1190, 640), (1360, 640), (1360, 900), (1190, 900)], BRASS, 2.2, smooth=False); c.shape([(1204, 654), (1346, 654), (1346, 886), (1204, 886)], (226, 216, 190), 1.0, smooth=False)
    for k in range(8): c.stroke([(1220, 700 + k * 22), (1330 - (k % 3) * 20, 700 + k * 22)], 2, (120, 110, 96))
    # floor: worn brown/cream tiles
    for i in range(9):
        for j in range(4):
            x0 = i * 160; y0 = 2120 + j * 80; col = (120, 92, 66) if (i + j) % 2 == 0 else (196, 176, 140)
            c.shape([(x0, y0), (x0 + 160, y0), (x0 + 160, y0 + 80), (x0, y0 + 80)], col, 1.2, smooth=False)
    rgb, _ = c.done(); im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    d.text((1275, 668), "INSPECTED", font=ImageFont.truetype(F_SANS_B, 20), fill=(80, 70, 60), anchor="mm")
    rgb = X.enrich_set(np.array(im), ao=0.2)
    yy, xx = np.mgrid[0:2400, 0:1400].astype(np.float32)
    pool = np.exp(-(((xx - 700) / 900) ** 2 + ((yy - 300) / 1300) ** 2))[..., None]
    out = rgb.astype(np.float32) * (0.4 + 0.75 * pool) * (1 - dark) + pool * np.array([46, 26, 0], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

def grocery_bag(full=True, tipped=False):
    """brown paper grocery bag (rgb, mask) 300 x 420, handle loops at the top; celery + a milk carton sticking out"""
    c = Canvas(300, 420)
    if full:
        c.shape([(150, 40), (176, 20), (190, 120), (160, 130)], (226, 230, 232), 1.8, smooth=False)                    # milk carton
        c.shape([(150, 40), (176, 20), (164, 6), (140, 26)], (200, 60, 50), 1.4, smooth=False)
        for k in range(3): c.stroke([(100 + k * 10, 130), (80 + k * 14, 20 - k * 6)], 8, (110, 160, 70))              # celery
        c.ell((60, 8, 104, 40), (120, 170, 80), 1.4)
    c.shape([(30, 110), (270, 110), (290, 410), (10, 410)], (186, 146, 98), 2.4, smooth=False)
    c.shape([(30, 110), (270, 110), (264, 140), (36, 140)], (166, 126, 80), 1.6, smooth=False)                           # folded rim
    c.stroke([(150, 140), (150, 400)], 1.2, (150, 112, 70)); c.stroke([(40, 300), (260, 300)], 1.0, (160, 120, 76))
    for x in (70, 230): c.stroke([(x - 30, 120), (x - 24, 60), (x + 24, 60), (x + 30, 120)], 6, (150, 110, 66))      # handle loops
    rgb, m = c.done()
    if tipped:
        M = cv2.getRotationMatrix2D((150, 300), -80, 1.0); rgb = cv2.warpAffine(rgb, M, (300, 420)); m = cv2.warpAffine(m, M, (300, 420))
    return rgb, m

# ---------------------------------------------------------------- hallway in one-point perspective (seen from the elevator door)
HW, HH = 1400, 2400; VP = (700, 1060); FOC = 640      # px per metre at 1 m
EYE, CEIL, DOOR_T = 1.5, 1.1, 0.62                   # metres below/above the eye line: floor, ceiling, door top
def P3(x, y, z):   # x metres right of centre, y metres DOWN from the eye line, z metres away
    return (VP[0] + x * FOC / z, VP[1] + y * FOC / z)
HALL = {"green": dict(wall=(112, 128, 82), wain=(78, 92, 56), carpet=(122, 66, 38), ceil=(196, 192, 166), door=(112, 74, 46), trim=(70, 52, 36)),
        "pink": dict(wall=(206, 170, 158), wain=(178, 138, 130), carpet=(160, 116, 108), ceil=(226, 210, 198), door=(150, 104, 84), trim=(120, 84, 70))}
DOORS_L = (1.6, 4.2, 6.8, 9.4, 12.0); DOORS_R = (1.6, 4.2, 9.4, 12.0); GAP_R = (6.6, 8.2); END_Z = 15.0
LABELS_G = {(-1, 1.6): "4A", (-1, 4.2): "4C", (-1, 6.8): "4E", (-1, 9.4): "4G", (-1, 12.0): "4J", (1, 1.6): "4B", (1, 4.2): "4D", (1, 9.4): "4H", (1, 12.0): "4K"}

def _garland(c, pts_top, z, k=1.0):
    """marigold garland in perspective: a sagging string of orange/yellow blooms across the door top + two hanging strands"""
    (xa, ya), (xb, yb) = pts_top; s = 0.0062 * FOC / z * k
    r = np.random.default_rng(int(z * 10))
    n = 14
    for i in range(n + 1):
        u = i / n; x = xa + (xb - xa) * u; y = ya + (yb - ya) * u + math.sin(u * math.pi) * 10 * s * 2
        col = (236, 140, 30) if i % 2 == 0 else (250, 196, 50)
        c.ell((x - 5 * s, y - 5 * s, x + 5 * s, y + 5 * s), col, 0.6 if s > 0.6 else 0, line=(120, 60, 10))
    for (x, y) in ((xa, ya), (xb, yb)):
        for j in range(5):
            yy = y + j * 9 * s; col = (250, 196, 50) if j % 2 else (236, 130, 26)
            c.ell((x - 4.5 * s, yy - 4.5 * s, x + 4.5 * s, yy + 4.5 * s), col, 0.5 if s > 0.6 else 0, line=(120, 60, 10))
        c.ell((x - 3 * s, y + 46 * s, x + 3 * s, y + 52 * s), (90, 140, 60), 0)

def _door_on_wall(c, side, z0, pal, lbl, garland, peep_lit, texts, seed=0):
    """a door on the left (side=-1) or right (side=1) wall from depth z0 to z0+0.95"""
    z1 = z0 + 0.95; xw = side * 1.0
    p = [P3(xw, -DOOR_T, z0), P3(xw, -DOOR_T, z1), P3(xw, EYE, z1), P3(xw, EYE, z0)]
    f = [P3(xw, -DOOR_T - 0.08, z0 - 0.08), P3(xw, -DOOR_T - 0.08, z1 + 0.08), P3(xw, EYE, z1 + 0.08), P3(xw, EYE, z0 - 0.08)]
    lw = max(0.8, 2.4 * 4 / (z0 + 2))
    c.shape(f, pal["trim"], lw, smooth=False)
    c.shape(p, pal["door"], lw, smooth=False)
    for (ya, yb) in ((-0.5, 0.25), (0.4, 1.35)):   # two recessed panels
        zz0, zz1 = z0 + 0.18, z1 - 0.18
        c.shape([P3(xw, ya, zz0), P3(xw, ya, zz1), P3(xw, yb, zz1), P3(xw, yb, zz0)], sh(pal["door"], 0.9), lw * 0.6, smooth=False)
    kx = z1 - 0.12 if side < 0 else z0 + 0.12   # knob near the hinge-opposite edge
    kx, ky = P3(xw, 0.5, kx); rr = 0.035 * FOC / z0
    c.ell((kx - rr, ky - rr, kx + rr, ky + rr), (200, 166, 80), lw * 0.5)
    zc = (z0 + z1) / 2
    px, py = P3(xw, -0.02, zc); pr = max(1.5, 0.022 * FOC / zc)        # the peephole
    if peep_lit: c.ell((px - pr * 2.4, py - pr * 2.4, px + pr * 2.4, py + pr * 2.4), (255, 224, 150), 0)
    c.ell((px - pr, py - pr, px + pr, py + pr), (255, 244, 200) if peep_lit else (40, 34, 30), lw * 0.4)
    lx, ly = P3(xw, -0.25, zc); texts.append((lx, ly, lbl, 0.13 * FOC / zc))
    if garland: _garland(c, (P3(xw, -DOOR_T + 0.03, z0 + 0.05), P3(xw, -DOOR_T + 0.03, z1 - 0.05)), zc)

@functools.lru_cache(maxsize=4)
def build_hall(kind="green"):
    """1970s apartment corridor from the elevator. kind: green (the real 4th floor) | pink (4½: every door is 4C, every peephole lit)"""
    pal = HALL[kind]; uncanny = kind == "pink"
    c = Canvas(HW, HH); texts = []
    _rect(c, 0, 0, HW, HH, pal["wall"], 0)
    zN, zF = 0.62, END_Z
    # ceiling, floor, walls as quads
    c.shape([P3(-1, -CEIL, zN), P3(1, -CEIL, zN), P3(1, -CEIL, zF), P3(-1, -CEIL, zF)], pal["ceil"], 0, smooth=False)
    c.shape([P3(-1, EYE, zN), P3(1, EYE, zN), P3(1, EYE, zF), P3(-1, EYE, zF)], pal["carpet"], 0, smooth=False)
    for side in (-1, 1):
        c.shape([P3(side, -CEIL, zN), P3(side, -CEIL, zF), P3(side, EYE, zF), P3(side, EYE, zN)], pal["wall"], 0, smooth=False)
        c.shape([P3(side, 0.62, zN), P3(side, 0.62, zF), P3(side, EYE, zF), P3(side, EYE, zN)], pal["wain"], 0, smooth=False)  # wainscot
        c.stroke([P3(side, 0.62, zN), P3(side, 0.62, zF)], 2.0, sh(pal["wain"], 0.7))
        c.stroke([P3(side, EYE - 0.1, zN), P3(side, EYE - 0.1, zF)], 2.4, pal["trim"])                                          # baseboard
        for z in np.arange(1.0, zF, 0.45): c.stroke([P3(side, 0.64, z), P3(side, EYE - 0.12, z)], max(0.6, 2.0 / z ** 0.5), sh(pal["wain"], 0.8))
    # carpet pattern: burnt-orange diamonds receding
    for z in np.arange(0.8, zF, 0.5):
        for xq in (-0.6, 0.0, 0.6):
            a_, b_, c_, d_ = P3(xq, EYE, z), P3(xq + 0.3, EYE, z + 0.25), P3(xq, EYE, z + 0.5), P3(xq - 0.3, EYE, z + 0.25)
            c.shape([a_, b_, c_, d_], sh(pal["carpet"], 1.18), max(0.6, 1.6 / z ** 0.5), smooth=False, line=sh(pal["carpet"], 0.7) + (255,))
    # right-hand side passage (where the corridor branches) - dark opening in the right wall
    if True:
        za, zb = GAP_R
        c.shape([P3(1, -CEIL, za), P3(1, -CEIL, zb), P3(1, EYE, zb), P3(1, EYE, za)], sh(pal["wall"], 0.42), 1.6, smooth=False)
        c.shape([P3(1, -CEIL, zb), P3(1.0, -CEIL, zb), P3(1.0, EYE, zb)], sh(pal["wall"], 0.6), 0, smooth=False)
        c.stroke([P3(1, -CEIL, za), P3(1, EYE, za)], 3.0, sh(pal["trim"], 1.0))
        c.stroke([P3(1, -CEIL, zb), P3(1, EYE, zb)], 2.0, sh(pal["trim"], 1.0))
    # end wall with one more door
    c.shape([P3(-1, -CEIL, zF), P3(1, -CEIL, zF), P3(1, EYE, zF), P3(-1, EYE, zF)], sh(pal["wall"], 0.9), 1.6, smooth=False)
    e = [P3(-0.45, -DOOR_T, zF), P3(0.45, -DOOR_T, zF), P3(0.45, EYE, zF), P3(-0.45, EYE, zF)]
    c.shape(e, pal["door"], 1.2, smooth=False)
    ex, ey = P3(0, -0.02, zF); c.ell((ex - 4, ey - 4, ex + 4, ey + 4), (255, 236, 180) if uncanny else (40, 34, 30), 0)
    if uncanny: _garland(c, (P3(-0.42, -DOOR_T + 0.03, zF), P3(0.42, -DOOR_T + 0.03, zF)), zF)
    texts.append((P3(0, -0.25, zF)[0], P3(0, -0.25, zF)[1], "4C" if uncanny else "4M", 0.13 * FOC / zF))
    # doors, far to near
    items = [(-1, z) for z in DOORS_L] + [(1, z) for z in DOORS_R]
    for side, z in sorted(items, key=lambda q: -q[1]):
        lbl = "4C" if uncanny else LABELS_G[(side, z)]
        is4c = lbl == "4C"
        _door_on_wall(c, side, z, pal, lbl, garland=is4c, peep_lit=uncanny, texts=texts)
    # ceiling dome lights
    for z in (2.8, 5.0, 7.4, 9.8, 12.2, 14.4):
        x, y = P3(0, -CEIL + 0.02, z); w = 0.22 * FOC / z; h = 0.07 * FOC / z
        c.ell((x - w, y - h * 0.2, x + w, y + h * 1.4), (255, 246, 214), max(0.6, 1.6 / z ** 0.5))
    rgb, _ = c.done(); im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    for (x, y, s, sz) in texts:
        if sz < 6: continue
        f = ImageFont.truetype(F_SANS_B, max(6, int(sz))); d.text((x, y), s, font=f, fill=(214, 180, 96), anchor="mm", stroke_width=max(1, int(sz / 14)), stroke_fill=(60, 40, 20))
    rgb = X.enrich_set(np.array(im), ao=0.18)
    yy, xx = np.mgrid[0:HH, 0:HW].astype(np.float32)
    lights = np.zeros((HH, HW), np.float32)
    for z in (1.6, 2.8, 5.0, 7.4, 9.8, 12.2, 14.4):
        x, y = P3(0, -CEIL + 0.3, z); r_ = 1.4 * FOC / z
        lights += np.exp(-(((xx - x) / (r_ * 1.4)) ** 2 + ((yy - y - r_ * 0.6) / (r_ * 1.6)) ** 2))
    lights = np.clip(lights, 0, 1.2)[..., None]
    out = rgb.astype(np.float32) * (0.5 + 0.55 * lights)
    if not uncanny: out += lights * np.array([16, 20, 4], np.float32)
    else:
        out = out * 0.84 + np.array([214, 180, 168], np.float32) * 0.16 + lights * np.array([20, 10, 6], np.float32)
        # the peepholes glow: soft light pools around every one
        for side, z in items:
            px, py = P3(side, -0.02, z + 0.475); rr = 0.12 * FOC / z
            out += np.exp(-(((xx - px) / rr) ** 2 + ((yy - py) / rr) ** 2))[..., None] * np.array([60, 40, 10], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

GRIM_EDGE = P3(1, 0, GAP_R[0])     # screen x of the right wall's corner where the side passage opens (Grim peeks here)

# ---------------------------------------------------------------- the car seen from inside, facing the doors (POV), 1400 x 2400
DOOR_X0, DOOR_X1, DOOR_Y0, DOOR_Y1 = 400, 1000, 560, 2010
@functools.lru_cache(maxsize=2)
def car_front_frame():
    """the car's front wall around the doorway + side walls in perspective, with a hole for the doorway (rgb, mask)"""
    c = Canvas(1400, 2400)
    walnut(c, 0, 0, 1400, 2400, 11, base=sh(WAL, 0.9))
    # side walls in perspective (darker), floor tiles at the bottom
    c.shape([(0, 0), (150, 260), (150, 2160), (0, 2400)], sh(WAL, 0.62), 2.0, smooth=False)
    c.shape([(1400, 0), (1250, 260), (1250, 2160), (1400, 2400)], sh(WAL, 0.62), 2.0, smooth=False)
    for i in range(10):
        c.stroke([(150 + i * 110, 2160), (i * 155 - 10, 2400)], 1.6, (90, 70, 50))
    c.shape([(150, 2160), (1250, 2160), (1400, 2400), (0, 2400)], None, 2.0, smooth=False)
    # brass door frame
    c.shape([(DOOR_X0 - 50, DOOR_Y0 - 60), (DOOR_X1 + 50, DOOR_Y0 - 60), (DOOR_X1 + 50, DOOR_Y1 + 20), (DOOR_X0 - 50, DOOR_Y1 + 20)], BRASS, 3.0, smooth=False)
    # small floor dial above the doorway
    c.shape([(560, 330), (840, 330), (840, 470), (560, 470)], BRASS_D, 2.4, smooth=False); c.shape([(580, 350), (820, 350), (820, 450), (580, 450)], (250, 196, 110), 1.4, smooth=False)
    # button panel on the right wall
    c.shape([(1080, 900), (1180, 880), (1180, 1500), (1080, 1480)], BRASS, 2.2, smooth=False)
    for k in range(7): yy = 950 + k * 74; c.ell((1110, yy, 1150, yy + 40), (236, 214, 170) if k != 2 else (255, 200, 110), 1.2)
    # handrail on the side walls
    for s in (-1, 1):
        x0 = 0 if s < 0 else 1400; x1 = 150 if s < 0 else 1250
        c.shape([(x0, 1640), (x1, 1490), (x1, 1515), (x0, 1675)], BRASS, 1.6, smooth=False)
    rgb, m = c.done()
    mm = m.copy(); mm[DOOR_Y0:DOOR_Y1, DOOR_X0:DOOR_X1] = 0
    rgb = X.enrich_set(rgb, ao=0.18)
    yy, xx = np.mgrid[0:2400, 0:1400].astype(np.float32)
    pool = np.exp(-(((xx - 700) / 1000) ** 2 + ((yy - 200) / 1500) ** 2))[..., None]
    rgb = np.clip(rgb.astype(np.float32) * (0.45 + 0.65 * pool) + pool * np.array([40, 22, 0], np.float32), 0, 255).astype(np.uint8)
    return rgb, mm

@functools.lru_cache(maxsize=40)
def car_doors_panels(open_k):
    """the two brass door panels (rgb, mask) for openness 0..1 (centre-opening)"""
    c = Canvas(1400, 2400); half = (DOOR_X1 - DOOR_X0) / 2; mid = (DOOR_X0 + DOOR_X1) / 2; w = half * (1 - open_k)
    if w > 1:
        for s in (-1, 1):
            x_in = mid - w if s < 0 else mid + w
            x_out = DOOR_X0 if s < 0 else DOOR_X1
            xl, xr = (x_out, x_in) if s < 0 else (x_in, x_out)
            c.shape([(xl, DOOR_Y0), (xr, DOOR_Y0), (xr, DOOR_Y1), (xl, DOOR_Y1)], sh(BRASS, 0.92), 2.4, smooth=False)
            r = np.random.default_rng(int(s + 3))
            for k in range(40):
                y = r.uniform(DOOR_Y0 + 10, DOOR_Y1 - 10); x = r.uniform(xl + 6, max(xl + 7, xr - 60))
                c.stroke([(x, y), (min(xr - 4, x + r.uniform(20, 70)), y)], 0.8, sh(BRASS, r.uniform(0.8, 1.1)))
            c.shape([(xl + 30, DOOR_Y0 + 60), (xr - 30, DOOR_Y0 + 60), (xr - 30, DOOR_Y1 - 60), (xl + 30, DOOR_Y1 - 60)], None, 1.4, smooth=False, line=(120, 90, 40, 255)) if xr - xl > 80 else None
            c.stroke([(x_in, DOOR_Y0), (x_in, DOOR_Y1)], 4, (80, 60, 30))
    rgb, m = c.done(); return rgb, m

def car_pov(open_k, beyond, att=None, frame=True):
    """POV from inside the car toward the doors. beyond: 'pink' | 'green' | 'dark'. att = (rgb, mask, x, feet_y, scale) or None.
    returns the 1400 x 2400 set image"""
    if beyond == "dark": base = np.full((2400, 1400, 3), 10, np.uint8)
    else:
        hall = build_hall(beyond)
        # the hallway seen through the doorway: shift so its vanishing point sits in the doorway at eye height
        base = cv2.warpAffine(hall, np.float32([[0.9, 0, 700 - VP[0] * 0.9], [0, 0.9, 1180 - VP[1] * 0.9]]), (1400, 2400), borderMode=cv2.BORDER_REPLICATE)
    if att is not None:
        rgb, m, x, fy, sc = att[:5]; fr_ = att[5] if len(att) > 5 else 3250
        h, w = m.shape; ws, hs = int(w * sc), int(h * sc)
        r2 = cv2.resize(rgb, (ws, hs), interpolation=cv2.INTER_AREA); m2 = cv2.resize(m, (ws, hs), interpolation=cv2.INTER_AREA)
        x0, y0 = int(x - ws / 2), int(fy - fr_ * sc)
        a0, b0, a1, b1 = max(0, x0), max(0, y0), min(1400, x0 + ws), min(2400, y0 + hs)
        base = base.copy()
        base[b0:b1, a0:a1] = K.blend(base[b0:b1, a0:a1], r2[b0 - y0:b1 - y0, a0 - x0:a1 - x0], m2[b0 - y0:b1 - y0, a0 - x0:a1 - x0])
    if frame:
        base = comp(base, car_doors_panels(round(open_k, 2)))
        base = comp(base, car_front_frame())
    return base

# ---------------------------------------------------------------- hallway wall elevation (a flat wall with a door) 1400 x 2400
APT_WALL = (210, 176, 120)
@functools.lru_cache(maxsize=8)
def build_wall(label="4C", garland=True, open_k=0.0, inside="apt", peep=False):
    """flat view of the green corridor wall with one door (x 520..880). open_k > 0 swings it in; inside: 'apt' (warm Ahmed flat) | 'old' (2B)"""
    pal = HALL["green"]; c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, pal["wall"], 0)
    r = np.random.default_rng(8)
    for k in range(60):   # textured 70s wallpaper: faint vertical flock stripes
        x = k * 24; c.stroke([(x, 0), (x, 1500)], 1.0, sh(pal["wall"], 0.93 if k % 2 else 1.04))
    _rect(c, 0, 1500, 1400, 2080, pal["wain"], 0); c.shape([(0, 1490), (1400, 1490), (1400, 1512), (0, 1512)], pal["trim"], 1.6, smooth=False)
    for x in range(40, 1400, 180): c.shape([(x, 1560), (x + 140, 1560), (x + 140, 2020), (x, 2020)], None, 1.2, smooth=False, line=sh(pal["wain"], 0.7) + (255,))
    _rect(c, 0, 2080, 1400, 2400, pal["carpet"], 0)
    for x in range(0, 1400, 120): c.shape([(x, 2140), (x + 60, 2200), (x, 2260), (x - 60, 2200)], sh(pal["carpet"], 1.15), 1.0, smooth=False, line=sh(pal["carpet"], 0.7) + (255,))
    c.shape([(0, 2070), (1400, 2070), (1400, 2096), (0, 2096)], pal["trim"], 1.6, smooth=False)
    DX0, DX1, DY0, DY1 = 520, 880, 620, 2080
    c.shape([(DX0 - 46, DY0 - 46), (DX1 + 46, DY0 - 46), (DX1 + 46, DY1), (DX0 - 46, DY1)], pal["trim"], 2.6, smooth=False)
    if open_k > 0:
        # the inside of the flat through the doorway
        if inside == "apt":
            _rect(c, DX0, DY0, DX1, DY1, APT_WALL, 0)
            c.shape([(DX0, 1700), (DX1, 1700), (DX1, DY1), (DX0, DY1)], (150, 100, 64), 0, smooth=False)                  # wood floor
            for y in range(1740, DY1, 60): c.stroke([(DX0, y), (DX1, y)], 1.2, (120, 80, 50))
            c.shape([(640, 900), (840, 900), (840, 1700), (640, 1700)], (90, 64, 44), 2.0, smooth=False)                 # inner doorway, dim
            c.shape([(652, 912), (828, 912), (828, 1700), (652, 1700)], (46, 34, 30), 0, smooth=False)
            c.stroke([(560, 830), (620, 830)], 6, (110, 80, 50))                                                          # coat hook rail
            # olive puffy jacket on the hook
            c.shape([(560, 840), (600, 836), (624, 900), (620, 1160), (548, 1170), (540, 900)], OLIVE, 2.0)
            for k in range(4): c.stroke([(546, 930 + k * 60), (620, 924 + k * 60)], 1.6, sh(OLIVE, 0.6))
        else:
            _rect(c, DX0, DY0, DX1, DY1, (196, 170, 150), 0)
            c.shape([(DX0, 1700), (DX1, 1700), (DX1, DY1), (DX0, DY1)], (130, 110, 96), 0, smooth=False)
            c.shape([(560, 760), (700, 760), (700, 940), (560, 940)], (140, 110, 80), 2.0, smooth=False); c.shape([(574, 774), (686, 774), (686, 926), (574, 926)], (200, 190, 170), 0, smooth=False)
            c.shape([(740, 1300), (880, 1300), (880, 1700), (740, 1700)], (120, 84, 60), 2.0, smooth=False)               # little side table
        w = (DX1 - DX0) * (1 - open_k)
        c.shape([(DX0, DY0), (DX0 + w * 0.25 + 4, DY0 - 10), (DX0 + w * 0.25 + 4, DY1 + 10), (DX0, DY1)], pal["door"] if True else None, 2.2, smooth=False)
    else:
        c.shape([(DX0, DY0), (DX1, DY0), (DX1, DY1), (DX0, DY1)], pal["door"], 2.6, smooth=False)
        for (ya, yb) in ((700, 1250), (1330, 1990)):
            c.shape([(DX0 + 50, ya), (DX1 - 50, ya), (DX1 - 50, yb), (DX0 + 50, yb)], sh(pal["door"], 0.9), 1.8, smooth=False)
            c.stroke([(DX0 + 56, ya + 8), (DX1 - 56, ya + 8)], 1.4, sh(pal["door"], 1.2))
        c.ell((DX1 - 70, 1380, DX1 - 40, 1410), (206, 170, 84), 1.6); c.shape([(DX1 - 76, 1360), (DX1 - 34, 1360), (DX1 - 34, 1470), (DX1 - 76, 1470)], (190, 156, 80), 1.4, smooth=False)
        c.ell((688, 1020, 712, 1044), (255, 236, 170) if peep else (40, 32, 28), 1.6)                                 # peephole
        c.shape([(650, 1100), (750, 1100), (750, 1160), (650, 1160)], (196, 160, 80), 1.6, smooth=False)            # number plate
    if garland and open_k == 0:
        _garland(c, ((DX0 - 20, DY0 - 30), (DX1 + 20, DY0 - 30)), 0.62 * 4 / 2.3)
    # doormat + a neat pair of slippers by the door (shoes off at home)
    c.shape([(500, 2110), (900, 2110), (930, 2190), (470, 2190)], (120, 96, 70), 1.8, smooth=False)
    if label == "4C":
        for x in (1000, 1060): c.shape([(x, 2140), (x + 46, 2140), (x + 50, 2210), (x - 4, 2210)], (70, 90, 130), 1.6)
    # sconce light beside the door
    c.shape([(1000, 800), (1080, 800), (1100, 900), (980, 900)], (250, 236, 200), 2.0, smooth=False); c.stroke([(1040, 900), (1040, 940)], 6, pal["trim"])
    rgb, _ = c.done(); im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    if open_k == 0: d.text((700, 1130), label, font=ImageFont.truetype(F_SANS_B, 48), fill=(70, 46, 20), anchor="mm")
    rgb = X.enrich_set(np.array(im), ao=0.2)
    yy, xx = np.mgrid[0:2400, 0:1400].astype(np.float32)
    pool = np.exp(-(((xx - 1040) / 800) ** 2 + ((yy - 900) / 1100) ** 2))[..., None]
    out = rgb.astype(np.float32) * (0.5 + 0.6 * pool) + pool * np.array([30, 24, 0], np.float32)
    if open_k > 0: out[DY0:DY1, DX0:DX1] += np.array([30, 20, 4], np.float32)   # warm light from inside
    if peep and open_k == 0: out += np.exp(-(((xx - 700) / 60) ** 2 + ((yy - 1032) / 60) ** 2))[..., None] * np.array([90, 60, 10], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- the flat, inside: entry with the front door (Mom at the peephole)
@functools.lru_cache(maxsize=4)
def build_entry(jacket=False, dim=0.0):
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, APT_WALL, 0)
    for k in range(40): c.stroke([(k * 36, 0), (k * 36, 1760)], 1.0, sh(APT_WALL, 0.95))
    _rect(c, 0, 1760, 1400, 2400, (150, 100, 64), 0)
    for y in range(1800, 2400, 70): c.stroke([(0, y), (1400, y)], 1.4, (120, 80, 50))
    c.shape([(0, 1750), (1400, 1750), (1400, 1772), (0, 1772)], (120, 90, 60), 1.4, smooth=False)
    # the front door (inside face) on the right, with a chain lock and the peephole
    c.shape([(860, 520), (1300, 520), (1300, 1760), (860, 1760)], (150, 104, 66), 2.6, smooth=False)
    c.shape([(830, 490), (1330, 490), (1330, 1760), (830, 1760)], None, 2.4, smooth=False, line=(90, 64, 40, 255))
    c.ell((1068, 900, 1092, 924), (255, 236, 170), 1.6)
    c.ell((900, 1180, 930, 1210), (206, 170, 84), 1.4); c.stroke([(1180, 1000), (1240, 1040), (1250, 1000)], 3, (180, 180, 186))
    # coat hooks with Arjun's school scarf + Mom's shawl, a shoe rack below
    c.stroke([(120, 700), (520, 700)], 10, (110, 80, 50))
    for x in (170, 300, 430): c.stroke([(x, 700), (x, 740), (x + 16, 760)], 5, (180, 160, 120))
    c.shape([(286, 744), (330, 744), (346, 1100), (276, 1110)], (170, 50, 70), 1.8)       # shawl
    for k in range(5): c.stroke([(282, 800 + k * 60), (338, 800 + k * 60)], 1.2, (210, 160, 60))
    c.shape([(150, 1500), (560, 1500), (560, 1760), (150, 1760)], (110, 80, 54), 2.2, smooth=False)
    for y in (1580, 1670): c.stroke([(150, y), (560, y)], 3, (80, 56, 36))
    for (x, col) in ((180, (40, 40, 44)), (280, (200, 60, 50)), (400, (70, 90, 130))): c.shape([(x, 1535), (x + 80, 1535), (x + 86, 1574), (x - 4, 1574)], col, 1.4)
    if jacket:   # his olive puffy jacket, already hanging on the hook
        c.shape([(410, 744), (452, 740), (478, 800), (474, 1080), (398, 1090), (392, 800)], OLIVE, 2.0)
        for k in range(5): c.stroke([(396, 820 + k * 56), (474, 814 + k * 56)], 1.6, sh(OLIVE, 0.6))
        c.shape([(410, 744), (452, 740), (446, 780), (416, 782)], HOOD, 1.4)
    # framed family photo (Mom + young Arjun) and a wall clock
    c.shape([(560, 760), (780, 760), (780, 1010), (560, 1010)], (90, 64, 40), 2.4, smooth=False); c.shape([(576, 776), (764, 776), (764, 994), (576, 994)], (196, 210, 220), 1.4, smooth=False)
    c.shape([(576, 900), (764, 900), (764, 994), (576, 994)], (120, 150, 100), 0, smooth=False)
    for (px, hh, top, sk) in ((630, 70, (64, 92, 132), ST["brown"]), (710, 46, OLIVE, ST["tan"])):
        c.ell((px - 18, 900 - hh - 30, px + 18, 900 - hh + 8), sk, 1.2); c.shape([(px - 26, 900 - hh + 10), (px + 26, 900 - hh + 10), (px + 30, 994), (px - 30, 994)], top, 1.2)
        c.shape([(px - 19, 900 - hh - 20), (px - 12, 900 - hh - 34), (px + 12, 900 - hh - 34), (px + 19, 900 - hh - 20)], (30, 26, 26), 1.0)
    c.ell((600, 360, 760, 520), (236, 230, 214), 2.4); c.stroke([(680, 440), (680, 384)], 4, (30, 30, 30)); c.stroke([(680, 440), (720, 460)], 4, (30, 30, 30))
    # potted money plant on a little table
    c.shape([(620, 1460), (780, 1460), (760, 1760), (640, 1760)], (120, 84, 56), 2.2, smooth=False)
    c.shape([(650, 1400), (750, 1400), (740, 1460), (660, 1460)], (180, 100, 70), 1.6, smooth=False)
    for k in range(9): a = -1.2 + k * 0.3; c.ell((700 + math.sin(a) * 90 - 20, 1330 - math.cos(a) * 50 - 14, 700 + math.sin(a) * 90 + 20, 1330 - math.cos(a) * 50 + 14), (80, 140, 70), 1.2)
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.2)
    yy, xx = np.mgrid[0:2400, 0:1400].astype(np.float32)
    lamp = np.exp(-(((xx - 500) / 900) ** 2 + ((yy - 700) / 1100) ** 2))[..., None]
    out = (rgb.astype(np.float32) * (0.55 + 0.55 * lamp) + lamp * np.array([40, 26, 4], np.float32)) * (1 - dim)
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- the jump-scare frame (1080 x 1920 close-up)
@functools.lru_cache(maxsize=24)
def attendant_scare(k=1.0, gap=470):
    """its face jammed between the closing doors, right at the lens. k 0..1 = how far it has pushed in"""
    c = Canvas(1080, 1920)
    _rect(c, 0, 0, 1080, 1920, (14, 10, 10), 0)
    s = 2.3 + 0.5 * k; cx, cy = 540, 860 + (1 - k) * 60
    # long neck going down out of frame
    c.shape([(cx - 66 * s * 0.5, cy + 150 * s), (cx + 66 * s * 0.5, cy + 150 * s), (cx + 40 * s * 0.5, 1940), (cx - 40 * s * 0.5, 1940)], ATT_SKIN, 3.0)
    attendant_head(c, cx, cy, s, -6 + 6 * k, "open")
    # the door panels pressing into its cheeks
    g = gap / 2
    for sx in (-1, 1):
        xe = cx + sx * g
        xs = [(xe, -10), (xe + sx * 800, -10), (xe + sx * 800, 1930), (xe, 1930)]
        c.shape(xs, sh(BRASS, 0.85), 3.0, smooth=False)
        c.stroke([(xe, -10), (xe, 1930)], 7, (70, 50, 24))
        for j in range(18):
            y = 60 + j * 104; c.stroke([(xe + sx * 30, y), (xe + sx * (120 + (j % 4) * 60), y + 4)], 1.2, sh(BRASS, 1.1))
        glove_fingers(c, xe, 330 + (sx > 0) * 60, 1.6, sx)      # fingers hooked round each door edge from behind
        glove_fingers(c, xe, 1400 + (sx < 0) * 50, 1.5, sx, 3)
    rgb, _ = c.done()
    yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
    pool = np.exp(-(((xx - 540) / 600) ** 2 + ((yy - 820) / 800) ** 2))[..., None]
    out = rgb.astype(np.float32) * (0.45 + 0.75 * pool) + pool * np.array([40, 20, 0], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- POV: looking down at his own hands (1080 x 1920 close-up)
@functools.lru_cache(maxsize=4)
def pov_hands(k=1.0):
    """his hands held out in front of him: maroon sleeves, brass cuff buttons, white gloves; green-hall carpet + the 4C doormat below"""
    c = Canvas(1080, 1920); pal = HALL["green"]
    _rect(c, 0, 0, 1080, 1920, pal["carpet"], 0)
    for j in range(8):
        for i in range(6):
            x, y = i * 200 + (j % 2) * 100, j * 260
            c.shape([(x, y), (x + 100, y + 130), (x, y + 260), (x - 100, y + 130)], sh(pal["carpet"], 1.15), 1.2, smooth=False, line=sh(pal["carpet"], 0.7) + (255,))
    c.shape([(140, 120), (940, 120), (1000, 560), (80, 560)], (120, 96, 70), 2.4, smooth=False)                       # doormat
    for k_ in range(14): c.stroke([(160 + k_ * 56, 130), (110 + k_ * 62, 550)], 1.4, (100, 80, 58))
    c.shape([(0, 0), (1080, 0), (1080, 90), (0, 90)], pal["trim"], 2.0, smooth=False)                                  # door bottom/threshold
    for sx in (-1, 1):
        bx = 540 + sx * 250
        # forearm sleeve coming from the bottom
        c.shape([(bx - 150, 1940), (bx + 150, 1940), (bx + sx * 10 + 120, 1250), (bx + sx * 10 - 120, 1250)], MAROON, 3.0, smooth=False)
        c.shape([(bx + sx * 10 - 124, 1250), (bx + sx * 10 + 124, 1250), (bx + sx * 10 + 120, 1180), (bx + sx * 10 - 120, 1180)], GOLD, 2.4, smooth=False)
        for j in range(2): c.ell((bx - 40 + j * 70 - 18, 1300, bx - 40 + j * 70 + 18, 1336), (196, 150, 60), 1.8)
        # gloved hand, palm down, fingers spread a little
        hx, hy = bx + sx * 10, 1180
        c.shape([(hx - 120, hy), (hx + 120, hy), (hx + 130, hy - 220), (hx - 130, hy - 220)], GLOVE, 2.6)
        for j in range(4):
            fx = hx - 96 + j * 64; fl = 230 - abs(j - 1.5) * 40
            c.shape([(fx - 26, hy - 210), (fx + 26, hy - 210), (fx + 24 + sx * (j - 1.5) * 6, hy - 210 - fl), (fx + sx * (j - 1.5) * 8, hy - 226 - fl), (fx - 24 + sx * (j - 1.5) * 6, hy - 210 - fl)], GLOVE, 2.4)
            c.stroke([(fx - 18, hy - 210 - fl * 0.5), (fx + 18, hy - 210 - fl * 0.5)], 1.4, (186, 182, 174))
        tx = hx - sx * 120
        c.shape([(tx, hy - 40), (tx - sx * 90, hy - 160), (tx - sx * 120, hy - 260), (tx - sx * 70, hy - 280), (tx - sx * 20, hy - 180), (tx + sx * 20, hy - 120)], GLOVE, 2.4)   # thumb
        for j in range(3): c.stroke([(hx - 60 + j * 60, hy - 40), (hx - 60 + j * 60, hy - 170)], 1.4, (180, 176, 168))           # stitching on the back
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.16)
    yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
    pool = np.exp(-(((xx - 540) / 700) ** 2 + ((yy - 1000) / 1100) ** 2))[..., None]
    out = rgb.astype(np.float32) * (0.5 + 0.6 * pool) + pool * np.array([16, 20, 4], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- uniform + painted smile for a realtoon bust/full sprite
def uniform_overlay(spr, sw=196, cap_on=True, smile=True, neck_add=0):
    """Arjun after the twist: brass buttons, gold collar + epaulettes, white gloves, pillbox cap, the painted smile"""
    rgb, m = gloves_on(spr, ST["tan"])
    c = Canvas(rgb.shape[1], rgb.shape[0]); cx, cy = 500, 400
    for k in range(6):
        by = cy + 280 + k * 104; c.ell((cx - 15, by - 15, cx + 15, by + 15), (196, 150, 60), 1.6); c.ell((cx - 7, by - 9, cx + 1, by - 2), (250, 222, 150), 0)
    c.stroke([(cx, cy + 250), (cx, cy + 960)], 1.6, sh(MAROON, 0.5))
    c.shape([(cx - 74, cy + 186), (cx + 74, cy + 186), (cx + 80, cy + 250), (cx - 80, cy + 250)], MAROON, 2.2, smooth=False)
    for y in (cy + 194, cy + 240): c.stroke([(cx - 74, y), (cx + 74, y)], 5, GOLD)
    for sx in (-1, 1):
        c.shape([(cx + sx * 80, cy + 228), (cx + sx * (sw - 6), cy + 252), (cx + sx * (sw - 4), cy + 290), (cx + sx * 86, cy + 266)], sh(MAROON, 1.12), 1.8)
        c.stroke([(cx + sx * (sw - 6), cy + 252), (cx + sx * (sw - 4), cy + 290)], 6, GOLD)
    if smile:
        sk = ST["tan"]
        c.ell((cx - 40, cy + 82, cx + 40, cy + 130), sk, 0)    # paint over his own mouth
        # painted smile in Arjun's face space (head centre 500,400; mouth y 104 -> attendant head-space +106)
        for sx in (-1, 1): c.ell((cx + sx * 66 - 20, cy + 44, cx + sx * 66 + 20, cy + 72), (206, 122, 122), 0)
        top = [(-82, -26), (-54, -4), (-28, 6), (0, 8), (28, 6), (54, -4), (82, -26)]; bot = [(82, -26), (66, 14), (36, 38), (0, 46), (-36, 38), (-66, 14), (-82, -26)]
        P = lambda pts: [(cx + x, cy + 104 + y) for x, y in pts]
        c.shape(P(top + bot[1:-1]), (172, 26, 36), 2.0, line=(70, 10, 16))
        c.shape(P([(-62, -2), (-28, 11), (0, 13), (28, 11), (62, -2), (52, 14), (28, 23), (0, 25), (-28, 23), (-52, 14)]), (238, 230, 210), 0)
        for k in range(-5, 6): c.stroke(P([(k * 10.5, 9 - abs(k) * 1.4), (k * 11, 23 - abs(k) * 1.8)]), 1.0, (150, 130, 110), smooth=False)
        c.stroke(P([(-44, 26), (-8, 34), (26, 32)]), 2.6, (238, 120, 120))
    if cap_on: draw_cap(c, cx, cy - 14, 0.98)
    return over((rgb, m), c.done())

def paint_smile_only(spr):
    """the boy who came home: Arjun's face with the painted smile (no uniform)"""
    c = Canvas(spr[0].shape[1], spr[0].shape[0]); cx, cy = 500, 400; sk = ST["tan"]
    c.ell((cx - 40, cy + 82, cx + 40, cy + 130), sk, 0)
    for sx in (-1, 1): c.ell((cx + sx * 66 - 20, cy + 44, cx + sx * 66 + 20, cy + 72), (206, 122, 122), 0)
    top = [(-82, -26), (-54, -4), (-28, 6), (0, 8), (28, 6), (54, -4), (82, -26)]; bot = [(82, -26), (66, 14), (36, 38), (0, 46), (-36, 38), (-66, 14), (-82, -26)]
    P = lambda pts: [(cx + x, cy + 104 + y) for x, y in pts]
    c.shape(P(top + bot[1:-1]), (172, 26, 36), 2.0, line=(70, 10, 16))
    c.shape(P([(-62, -2), (-28, 11), (0, 13), (28, 11), (62, -2), (52, 14), (28, 23), (0, 25), (-28, 23), (-52, 14)]), (238, 230, 210), 0)
    return over(spr, c.done())

# ---------------------------------------------------------------- Grim (channel mascot, owner art; scaled + darkened only)
@functools.lru_cache(maxsize=4)
def grim_sprite(name="grim-peek-edge.png", h=220, tint=(0.62, 0.52, 0.5)):
    im = Image.open(f"../shared/mascot/{name}").convert("RGBA"); w = int(im.width * h / im.height)
    a = np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    rgb = np.clip(a[..., :3] * np.array(tint, np.float32), 0, 255).astype(np.uint8); m = a[..., 3] / 255
    return rgb, m

def paste_sprite(dst, spr, x, y, alpha=1.0):
    rgb, m = spr; h, w = m.shape; H_, W_ = dst.shape[:2]; x, y = int(x), int(y)
    a0, b0, a1, b1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if a1 <= a0 or b1 <= b0: return dst
    dst[b0:b1, a0:a1] = K.blend(dst[b0:b1, a0:a1], rgb[b0 - y:b1 - y, a0 - x:a1 - x], m[b0 - y:b1 - y, a0 - x:a1 - x] * alpha)
    return dst
