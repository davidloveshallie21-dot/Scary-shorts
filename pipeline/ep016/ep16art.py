"""Ep 16 - THE WISH TIN: cast, sets, forum UI and the Answerer (official realtoon style, vertical Short, CANDLEGRIM).
Palette: warm amber attic under one bare bulb with a cold blue round window; New Year's Eve living room (deep teal walls,
string lights, snow at the window, a black cast-iron wood stove); cream paper slips with blue ballpoint and gray-black ash;
ember orange only for the creature.

NEW CREATURE (copy into shared/entities.py): the Answerer
  answerer(unfold, glow, seed)  - a tall thin thing folded out of charred paper: overlapping burnt sheets like feathers for a
                                  body (edges curled, glowing ember-orange), long arms of rolled black paper ending in five long
                                  matchstick fingers whose tips glow; the head is a crumpled burnt page with two holes burned
                                  through for eyes (ember glow inside) and a torn slit of a mouth glowing like a cigarette edge;
                                  soot drifting off it. `unfold` 0 = folded small like a paper square inside the stove, 1 = open.
  answerer_scare(k)             - the scare frame: the head bursting out of the stove door, fingers hooked on the iron frame.
  It writes its answers in ash on the back of every wish it is fed. It never burns them."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, lowbody as LB
from rt2 import Canvas, sh

ST, HC = R.SKIN_TONES, R.HAIR_COLORS
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_HAND = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBoldItalic.ttf"
FU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; FUB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def _rect(c, x0, y0, x1, y1, col, lw=2.0): c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, lw, smooth=False)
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
def glow_at(img, pts, r, col, k=1.0):
    """additive ember glow around points"""
    g = np.zeros(img.shape[:2], np.float32)
    for (x, y) in pts: cv2.circle(g, (int(x), int(y)), int(r), 1.0, -1)
    g = cv2.GaussianBlur(g, (0, 0), r * 0.9) * k
    return np.clip(img.astype(np.float32) + g[..., None] * np.array(col, np.float32), 0, 255).astype(np.uint8)
@functools.lru_cache(maxsize=6)
def grim_sprite(name="grim-peek-edge.png", h=220, tint=(0.62, 0.52, 0.5)):
    im = Image.open(f"../shared/mascot/{name}").convert("RGBA"); w = int(im.width * h / im.height)
    a = np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    return np.clip(a[..., :3] * np.array(tint, np.float32), 0, 255).astype(np.uint8), a[..., 3] / 255

# ---------------------------------------------------------------- cast
# Graham, 52: light skin, heavy build, short auburn hair going gray at the temples, auburn beard, forest-green sweater over a cream collar
GRAHAM = R.Look(female=False, skin=ST["light"], hair=HC["auburn"], hair_style="short", top=(54, 88, 62), top_style="sweater",
                top2=(222, 214, 196), build="heavy", age=52, iris=(70, 96, 84), beard=(132, 64, 40), temples=(170, 160, 150))
GRAHAM_LEGS = LB.Legs((62, 58, 54), (70, 50, 36), "pants", sole=(40, 32, 28), shoe_kind="boot")
# Imani, 49: deep brown skin, slim, black bob with a silver streak, burgundy wrap top, gold hoops implied by the warm light
IMANI = R.Look(female=True, skin=ST["deep_brown"], hair=HC["black"], hair_style="bob", hair_streak=(190, 188, 186), top=(122, 34, 48),
               top_style="sweater", top2=(30, 26, 30), build="slim", age=49, iris=(46, 30, 22), lips=(120, 52, 58))
# Dad in the 1998 photo, 41: tan skin, average build, dark brown hair, mustache, denim work shirt
DAD = R.Look(female=False, skin=ST["tan"], hair=HC["dark_brown"], hair_style="short", top=(70, 96, 132), top_style="jacket",
             top2=(210, 200, 180), build="average", age=41, iris=(60, 44, 30), mustache=(52, 36, 28))

# ---------------------------------------------------------------- paper + ash lettering
PAPER = (236, 226, 202); PAPER_D = (206, 192, 160); INKBLUE = (36, 52, 120); ASH = (52, 48, 46)
def ash_text(img, xy, s, size, rng, smear=0.0, rot=0.0):
    """write `s` in soot: gray-black, grainy, blurred edges, a few smudge streaks; returns img"""
    h, w = img.shape[:2]; mk = Image.new("L", (w, h), 0); d = ImageDraw.Draw(mk)
    d.text(xy, s, font=ImageFont.truetype(F_ANTON, size), fill=255, anchor="mm")
    if rot: mk = mk.rotate(rot, center=xy, resample=Image.BICUBIC)
    m = np.array(mk).astype(np.float32) / 255
    m = cv2.GaussianBlur(m, (0, 0), 1.6) * (0.75 + 0.25 * rng.random((h, w)).astype(np.float32))
    grain = (rng.random((h, w)) > 0.18).astype(np.float32); m *= grain
    if smear > 0:   # dragged fingertip smears: soot pulled to the lower right
        sm = m.copy()
        for k in range(1, 18): sm = np.maximum(sm, np.roll(np.roll(m, int(k * 2.4 * smear), 1), int(k * 1.2 * smear), 0) * (1 - k / 18) * 0.6)
        m = np.maximum(m, cv2.GaussianBlur(sm, (0, 0), 3))
    m = np.clip(m, 0, 1)[..., None]
    return (img.astype(np.float32) * (1 - 0.88 * m) + np.array(ASH, np.float32) * 0.88 * m).astype(np.uint8)

def _paper_slip(w, h, seed, folds=True):
    """a torn cream paper slip, faint ruled lines, soft creases; returns RGBA sprite"""
    r = np.random.default_rng(seed); c = Canvas(w, h)
    pts = [(8, 10), (w * 0.3, 4), (w * 0.62, 12), (w - 6, 6), (w - 10, h * 0.4), (w - 4, h - 10), (w * 0.5, h - 4), (12, h - 8), (4, h * 0.5)]
    pts = [(x + r.uniform(-3, 3), y + r.uniform(-3, 3)) for x, y in pts]
    c.shape(pts, PAPER, 1.6, smooth=False, line=(150, 136, 110, 255))
    for k in range(1, 6): c.stroke([(24, h * k / 6.5 + 16), (w - 24, h * k / 6.5 + 14)], 1.0, (190, 200, 214))
    if folds:
        c.stroke([(w * 0.5, 6), (w * 0.49, h - 6)], 1.2, PAPER_D); c.stroke([(8, h * 0.5), (w - 8, h * 0.52)], 1.2, PAPER_D)
    return c.done()

@functools.lru_cache(maxsize=32)
def wish_card(key, side="front", smear=0.0, warm=False):
    """1400 x 2400 layer: one wish slip large on a dark wood floorboard (attic) or stone hearth (warm) background"""
    img = np.zeros((2400, 1400, 3), np.uint8)
    if warm: img[:] = (92, 84, 78)
    else: img[:] = (78, 56, 40)
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    if warm:
        for y in range(0, 2400, 230):
            for x in range((y // 230) % 2 * -150, 1400, 300): d.rectangle((x + 6, y + 6, x + 294, y + 224), fill=(104 + (x * 7 + y) % 18, 96, 88), outline=(60, 54, 50), width=5)
    else:
        for x in range(0, 1400, 175): d.rectangle((x, 0, x + 170, 2400), fill=(84 + (x // 175) % 3 * 6, 60, 42), outline=(50, 34, 24), width=4)
    img = np.array(im)
    W_, H_ = 1100, 720; slip = _paper_slip(W_, H_, hash(key) % 97)
    rgb, m = slip; sl = rgb.copy()
    r = np.random.default_rng(abs(hash(key + side)) % 9999)
    year, wish, back = CARDS[key]
    if side == "front":
        p = Image.fromarray(sl); d = ImageDraw.Draw(p)
        d.text((W_ - 70, 70), year, font=ImageFont.truetype(F_HAND, 84), fill=INKBLUE, anchor="ra")
        fh = ImageFont.truetype(F_HAND, 150 if len(wish) < 22 else 112); y = 330 if len(wish) < 22 else 260
        words, lines, cur = wish.split(), [], ""
        for wd in words:
            if d.textlength((cur + " " + wd).strip(), font=fh) > W_ - 160 and cur: lines.append(cur); cur = wd
            else: cur = (cur + " " + wd).strip()
        lines.append(cur)
        for ln in lines: d.text((W_ / 2, y), ln, font=fh, fill=INKBLUE, anchor="mm"); y += 150
        sl = np.array(p)
    else:
        lines = back.split("|"); y = H_ * (0.5 if len(lines) == 1 else 0.36)
        for i, ln in enumerate(lines):
            sz = 300 if i == 0 else 92
            sl = ash_text(sl, (W_ / 2, y), ln, sz, r, smear if i == 0 else 0.0, r.uniform(-4, 4)); y += 250 if i == 0 else 120
        if smear:   # fingerprints of soot round the edges
            for (x, y) in ((140, 560), (960, 150), (900, 600)):
                fp = np.zeros((H_, W_), np.float32); cv2.ellipse(fp, (x, y), (46, 60), 30, 0, 360, 1, -1)
                fp = cv2.GaussianBlur(fp, (0, 0), 9) * 0.5; sl = (sl * (1 - fp[..., None]) + np.array(ASH) * fp[..., None]).astype(np.uint8)
    spr = rot_spr((sl, m), {"dad": -4, "mom": 3, "mine": -2, "tonight": 2}.get(key, 1))
    paste_sprite(img, (spr[0], spr[1]), 700 - spr[1].shape[1] / 2 + 8, 1200 - spr[1].shape[0] / 2 + 14, 0.5)   # contact shadow
    img = cv2.GaussianBlur(img, (0, 0), 0.1)
    sh_ = (np.zeros_like(spr[0]), spr[1]); paste_sprite(img, sh_, 700 - spr[1].shape[1] / 2 + 14, 1200 - spr[1].shape[0] / 2 + 22, 0.45)
    paste_sprite(img, spr, 700 - spr[1].shape[1] / 2, 1200 - spr[1].shape[0] / 2)
    img = X.enrich_set(img, ao=0.12)
    return light_pool(img, 700, 1150, 900, 1000, 0.55, 0.6, (34, 22, 4) if not warm else (40, 20, 0))

CARDS = {   # key: (year, the wish on the front, the ash answer on the back; '|' = next line)
    "dad": ("1998", "a better job", "YES"),
    "mom": ("2009", "Keep Graham close", "YES"),
    "tonight": ("Dec 31 2026", "I wish I knew who answers.", "YES|now it's my turn to wish."),
    "snow": ("2004", "snow for Christmas", "NO"),
}

@functools.lru_cache(maxsize=4)
def card_fan():
    """the backs of many slips fanned out on the floor: YES, NO, SOON, YES, YES"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = (78, 56, 40)
    for x in range(0, 1400, 175): cv2.rectangle(img, (x, 0), (x + 170, 2400), (84 + (x // 175) % 3 * 6, 60, 42), -1); cv2.line(img, (x, 0), (x, 2400), (50, 34, 24), 4)
    r = np.random.default_rng(4)
    for i, (word, x, y, a) in enumerate((("NO", 380, 760, -14), ("SOON", 1010, 820, 9), ("YES", 420, 1420, 6), ("YES", 1000, 1530, -8), ("YES", 710, 1130, -2))):
        rgb, m = _paper_slip(620, 420, 30 + i); sl = ash_text(rgb.copy(), (310, 210), word, 170 if len(word) < 4 else 140, r, 0.0, r.uniform(-5, 5))
        spr = rot_spr((sl, m), a)
        paste_sprite(img, (np.zeros_like(spr[0]), spr[1]), x - spr[1].shape[1] / 2 + 12, y - spr[1].shape[0] / 2 + 18, 0.45)
        paste_sprite(img, spr, x - spr[1].shape[1] / 2, y - spr[1].shape[0] / 2)
    img = X.enrich_set(img, ao=0.12)
    return light_pool(img, 700, 1150, 900, 1000, 0.55, 0.6, (34, 22, 4))

# ---------------------------------------------------------------- the tin
@functools.lru_cache(maxsize=4)
def tin_close(lid=True):
    """the open cookie tin, heaped with folded wish slips, on a box lid in the attic (1400 x 2400)"""
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (60, 44, 34), 0)
    c.shape([(0, 1500), (1400, 1460), (1400, 2400), (0, 2400)], (150, 116, 76), 2.4, smooth=False)    # cardboard box top
    c.stroke([(0, 1820), (1400, 1790)], 3, (120, 90, 56)); c.stroke([(700, 1480), (700, 2400)], 3, (120, 90, 56))
    TIN, TIN_D, GOLD = (52, 86, 132), (34, 58, 94), (200, 168, 92)
    c.ell((260, 1260, 1140, 1640), TIN_D, 3)                                                              # tin body (seen from above)
    c.ell((280, 1250, 1120, 1600), GOLD, 3); c.ell((300, 1268, 1100, 1584), (30, 24, 22), 2)
    r = np.random.default_rng(7)
    for k in range(34):   # heaped folded slips
        x = r.uniform(350, 1050); y = r.uniform(1290, 1560); w = r.uniform(70, 130); h = r.uniform(40, 70); a = r.uniform(0, math.pi)
        if ((x - 700) / 400) ** 2 + ((y - 1426) / 150) ** 2 > 0.85: continue
        pts = [(x + math.cos(a + q) * w * (1 if j % 2 == 0 else 0.6), y + math.sin(a + q) * h) for j, q in enumerate(np.linspace(0, 2 * math.pi, 4, endpoint=False))]
        c.shape(pts, (236 - r.integers(0, 30), 224 - r.integers(0, 30), 196 - r.integers(0, 30)), 1.4, smooth=False)
        if r.random() < 0.45: c.stroke([(x - w * 0.3, y), (x + w * 0.2, y + 4)], 1.6, INKBLUE)
    for k in range(12):   # snowflake pattern on the tin wall
        a = k / 12 * 2 * math.pi; x = 700 + math.cos(a) * 430; y = 1450 + math.sin(a) * 180
        if y < 1460: continue
        for j in range(3): c.stroke([(x - 18 * math.cos(j), y - 18 * math.sin(j)), (x + 18 * math.cos(j), y + 18 * math.sin(j))], 2.0, (230, 230, 236))
    if lid:   # the lid leaning against the box, same blue + gold, a painted sleigh scene worn away
        c.ell((820, 520, 1380, 1240), TIN, 3); c.ell((850, 550, 1350, 1210), sh(TIN, 1.15), 2)
        c.ell((900, 600, 1300, 1160), None, 4, line=GOLD + (255,))
        for (x, y) in ((1000, 760), (1180, 820), (1080, 980), (960, 1060), (1220, 1040)):
            for j in range(3): c.stroke([(x - 30 * math.cos(j * 1.05), y - 30 * math.sin(j * 1.05)), (x + 30 * math.cos(j * 1.05), y + 30 * math.sin(j * 1.05))], 3.0, (230, 230, 236))
    rgb, _ = c.done()
    rgb = X.enrich_set(rgb, ao=0.14)
    return light_pool(rgb, 700, 1300, 800, 900, 0.5, 0.7, (40, 26, 4))

# ---------------------------------------------------------------- the attic (one bare bulb, chimney stack, round cold window)
CHIM = (330, 520)   # chimney x0, x1 (Grim peeks from its left edge)
@functools.lru_cache(maxsize=4)
def build_attic(grim=False):
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (70, 52, 40), 0)
    for k in range(-6, 8):   # roof boards slanting down both sides
        c.stroke([(700, -200), (700 + k * 240, 2400)], 2.2, (52, 38, 30))
    c.shape([(0, 0), (700, -300), (1400, 0), (1400, 300), (700, 40), (0, 300)], (58, 42, 32), 2.4, smooth=False)
    for k in range(5):  # rafters
        y = 320 + k * 260; c.shape([(0, y), (1400, y - 40), (1400, y - 6), (0, y + 34)], (92, 66, 46), 2.0, smooth=False)
    # round window, cold blue night, snow on the sill
    c.ell((930, 520, 1250, 840), (120, 96, 70), 3); c.ell((960, 550, 1220, 810), (52, 76, 120), 2)
    c.stroke([(1090, 550), (1090, 810)], 8, (120, 96, 70)); c.stroke([(960, 680), (1220, 680)], 8, (120, 96, 70))
    c.shape([(960, 790), (1220, 790), (1200, 815), (980, 815)], (230, 236, 244), 1.2)
    # brick chimney stack from the stove below, through the attic
    _rect(c, CHIM[0], 300, CHIM[1], 2050, (130, 66, 50), 2.6)
    for y in range(320, 2050, 44):
        off = 0 if (y // 44) % 2 else 46
        c.stroke([(CHIM[0], y), (CHIM[1], y)], 1.4, (90, 44, 34))
        for x in range(CHIM[0] + off, CHIM[1], 92): c.stroke([(x, y), (x, y + 44)], 1.4, (90, 44, 34))
    c.shape([(0, 2000), (1400, 1960), (1400, 2400), (0, 2400)], (96, 70, 48), 2.4, smooth=False)   # floor
    for k in range(8): c.stroke([(k * 200 - 100, 2400), (k * 180, 1990)], 1.6, (70, 50, 34))
    # boxes stacked on the right, labelled in marker
    for (x0, y0, x1, y1, lab) in ((820, 1500, 1180, 1990, "XMAS"), (1150, 1620, 1400, 1990, "DAD"), (880, 1180, 1140, 1500, "TAXES 04"), (560, 1700, 800, 1990, "")):
        _rect(c, x0, y0, x1, y1, (164, 126, 82), 2.2); c.stroke([(x0, y0 + 40), (x1, y0 + 40)], 2.0, (130, 98, 60))
    # a sheet-draped chair on the left, a lamp without shade
    c.shape([(40, 1990), (60, 1500), (150, 1400), (280, 1420), (300, 1990)], (196, 196, 186), 2.2)
    for k in range(4): c.stroke([(80 + k * 50, 1520), (70 + k * 60, 1980)], 1.2, (160, 160, 150))
    rgb, _ = c.done()
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im); fm = ImageFont.truetype(FUB, 40)
    for (x, y, lab) in ((1000, 1640, "XMAS"), (1275, 1720, "DAD"), (1010, 1300, "TAXES 04")): d.text((x, y), lab, font=fm, fill=(40, 30, 26), anchor="mm")
    # bulb cord + bulb
    d.line([(700, 0), (700, 700)], fill=(20, 18, 16), width=4); d.ellipse((672, 690, 728, 760), fill=(255, 240, 190), outline=(60, 50, 40), width=2)
    rgb = np.array(im)
    if grim:   # Grim, dim, peeking round the chimney's left edge (his right edge lines up with the bricks)
        g = grim_sprite("grim-peek-edge.png", 300, (0.5, 0.42, 0.38)); paste_sprite(rgb, g, CHIM[0] - g[1].shape[1], 1420, 0.92)
    rgb = X.enrich_set(rgb, ao=0.16)
    rgb = light_pool(rgb, 700, 760, 700, 900, 0.42, 0.75, (60, 40, 8))
    return glow_at(rgb, [(700, 725)], 40, (255, 220, 150), 0.8)

# ---------------------------------------------------------------- the old photo of Dad (1998, outside the mill)
@functools.lru_cache(maxsize=2)
def dad_photo():
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = (64, 48, 38)
    ph = np.zeros((1100, 900, 3), np.uint8); ph[:] = (150, 156, 160)
    c = Canvas(900, 1100)   # the mill behind him: corrugated wall, a tall stack
    _rect(c, 0, 0, 900, 1100, (170, 178, 186), 0)
    _rect(c, 0, 380, 900, 1100, (120, 116, 108), 2.0)
    for x in range(0, 900, 30): c.stroke([(x, 380), (x, 1100)], 1.2, (96, 92, 86))
    _rect(c, 620, 60, 700, 380, (110, 100, 96), 2.0)
    ph = c.done()[0]
    spr = R.person(DAD, "idle", "open", "smile", (0.0, 0.0), "raised")
    X.put_actor(ph, spr, 450 - 500 * 0.95, 460 - 400 * 0.95, 0.95, shadow=0.0)
    g = cv2.cvtColor(ph, cv2.COLOR_RGB2GRAY)[..., None].astype(np.float32)
    ph = np.clip(g * np.array([1.06, 0.94, 0.76]) + 10, 0, 255).astype(np.uint8)     # sepia
    ph = cv2.copyMakeBorder(ph, 40, 140, 40, 40, cv2.BORDER_CONSTANT, value=(236, 228, 210))
    im = Image.fromarray(ph); ImageDraw.Draw(im).text((490, 1210), "Dad - first day, '98", font=ImageFont.truetype(F_HAND, 64), fill=INKBLUE, anchor="mm")
    ph = np.array(im)
    spr = rot_spr((ph, np.ones(ph.shape[:2], np.float32)), -3)
    paste_sprite(img, (np.zeros_like(spr[0]), spr[1]), 700 - spr[1].shape[1] / 2 + 16, 1150 - spr[1].shape[0] / 2 + 22, 0.5)
    paste_sprite(img, spr, 700 - spr[1].shape[1] / 2, 1150 - spr[1].shape[0] / 2)
    img = X.enrich_set(img, ao=0.12)
    return light_pool(img, 700, 1100, 800, 900, 0.5, 0.65, (36, 22, 4))

# ---------------------------------------------------------------- the living room on New Year's Eve, the wood stove
STOVE = (380, 1180, 1020, 1880)   # body box in the living-room layer
def _stove(c, x0, y0, x1, y1, door=0.0, s=1.0):
    IRON, IRON_L = (36, 36, 40), (70, 70, 78)
    c.shape([(x0 + 90 * s, y0 - 760 * s), (x0 + 150 * s, y0 - 760 * s), (x0 + 150 * s, y0), (x0 + 90 * s, y0)], IRON, 2.4, smooth=False)   # stovepipe
    for k in range(3): c.stroke([(x0 + 86 * s, y0 - 200 * s - k * 220 * s), (x0 + 154 * s, y0 - 200 * s - k * 220 * s)], 3, IRON_L)
    _rect(c, x0 - 20 * s, y0 - 40 * s, x1 + 20 * s, y0, IRON_L, 2.4)                                         # top plate
    _rect(c, x0, y0, x1, y1 - 80 * s, IRON, 2.6)                                                               # body
    for k in range(6): c.stroke([(x0 + 20 * s, y0 + 40 * s + k * 18 * s), (x0 + 40 * s, y0 + 40 * s + k * 18 * s)], 1.2, IRON_L)
    for xx in (x0 + 30 * s, x1 - 70 * s): _rect(c, xx, y1 - 80 * s, xx + 40 * s, y1, IRON, 2.0)                 # legs
    dx0, dy0, dx1, dy1 = x0 + 90 * s, y0 + 110 * s, x1 - 90 * s, y1 - 170 * s
    _rect(c, dx0 - 14 * s, dy0 - 14 * s, dx1 + 14 * s, dy1 + 14 * s, IRON_L, 2.0)                             # door frame
    _rect(c, dx0, dy0, dx1, dy1, (12, 10, 10), 2.0)                                                             # the dark opening
    if door < 0.99:   # the door, hinged on the left, swinging toward camera (foreshortened)
        w = (dx1 - dx0) * (1 - door)
        c.shape([(dx0, dy0), (dx0 + w, dy0 + 20 * s * door), (dx0 + w, dy1 - 20 * s * door), (dx0, dy1)], IRON, 2.4, smooth=False)
        if w > 60 * s:
            c.shape([(dx0 + w * 0.12, dy0 + 40 * s), (dx0 + w * 0.88, dy0 + 40 * s), (dx0 + w * 0.88, dy1 - 40 * s), (dx0 + w * 0.12, dy1 - 40 * s)], None, 2.0, smooth=False, line=(80, 80, 88, 255))
            c.stroke([(dx0 + w * 0.8, (dy0 + dy1) / 2), (dx0 + w * 0.8 + 60 * s * (1 - door), (dy0 + dy1) / 2 + 30 * s)], 7 * s, (150, 150, 156))   # latch handle
    return dx0, dy0, dx1, dy1

@functools.lru_cache(maxsize=12)
def build_living(door=0.0, clock="11:59", lit_fire=False, sepia=False):
    c = Canvas(1400, 2400)
    WALL = (40, 74, 78)
    _rect(c, 0, 0, 1400, 2400, WALL, 0)
    for x in range(0, 1400, 60): c.stroke([(x, 0), (x, 1500)], 1.0, sh(WALL, 0.9))
    _rect(c, 0, 1500, 1400, 1560, (100, 74, 54), 2.0)                                                        # chair rail
    _rect(c, 0, 1560, 1400, 2400, (64, 46, 36), 0)
    c.shape([(140, 1880), (1260, 1880), (1320, 2100), (80, 2100)], (120, 114, 108), 2.4, smooth=False)       # stone hearth
    for x in range(140, 1260, 140): c.stroke([(x, 1880), (x - 20, 2100)], 1.6, (90, 84, 80))
    # window right with snow falling outside
    _rect(c, 1080, 420, 1400, 1180, (210, 200, 180), 2.6); _rect(c, 1100, 440, 1400, 1160, (30, 44, 70), 2.0)
    c.stroke([(1250, 440), (1250, 1160)], 10, (210, 200, 180)); c.stroke([(1100, 800), (1400, 800)], 10, (210, 200, 180))
    r = np.random.default_rng(3)
    for k in range(40):
        x = r.uniform(1110, 1390); y = r.uniform(450, 1150); s_ = r.uniform(3, 7); c.ell((x - s_, y - s_, x + s_, y + s_), (220, 226, 236), 0)
    # wall clock, left, showing 11:59
    c.ell((90, 380, 370, 660), (220, 212, 190), 3); c.ell((110, 400, 350, 640), (240, 236, 222), 1.4)
    for k in range(12):
        a = k / 12 * 2 * math.pi; c.stroke([(230 + math.cos(a) * 100, 520 + math.sin(a) * 100), (230 + math.cos(a) * 112, 520 + math.sin(a) * 112)], 3, (40, 36, 34))
    hh, mm = (int(clock.split(":")[0]) % 12, int(clock.split(":")[1]))
    ah = (hh + mm / 60) / 12 * 2 * math.pi - math.pi / 2; am = mm / 60 * 2 * math.pi - math.pi / 2
    c.stroke([(230, 520), (230 + math.cos(ah) * 60, 520 + math.sin(ah) * 60)], 7, (30, 28, 28)); c.stroke([(230, 520), (230 + math.cos(am) * 92, 520 + math.sin(am) * 92)], 4, (30, 28, 28))
    # framed family photo + a mantel shelf with two glasses and a paper party hat
    _rect(c, 600, 380, 840, 620, (150, 110, 70), 2.4); _rect(c, 620, 400, 820, 600, (150, 140, 128), 1.4)
    _rect(c, 60, 1090, 340, 1120, (100, 74, 54), 2.0)
    for x in (120, 190): c.shape([(x - 18, 1000), (x + 18, 1000), (x + 4, 1060), (x + 4, 1090), (x - 4, 1090), (x - 4, 1060)], (226, 220, 180), 1.4)
    c.shape([(250, 1090), (290, 960), (330, 1090)], (190, 60, 120), 1.6); c.ell((282, 948, 298, 964), (240, 210, 80), 0)
    dx0, dy0, dx1, dy1 = _stove(c, *STOVE, door=door)
    rgb, _ = c.done()
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    rgb = np.array(im)
    # string lights along the top and down the window frame
    pts = [(x, 300 + 40 * math.sin(x / 140)) for x in range(20, 1400, 70)] + [(1070, y) for y in range(420, 1180, 80)]
    cols = [(255, 190, 90), (255, 120, 80), (140, 220, 160), (130, 170, 255)]
    for i, (x, y) in enumerate(pts): cv2.circle(rgb, (int(x), int(y)), 9, cols[i % 4], -1)
    cv2.polylines(rgb, [np.int32([(x, y - 6) for x, y in pts[:20]])], False, (20, 20, 20), 2)
    rgb = X.enrich_set(rgb, ao=0.16)
    rgb = light_pool(rgb, 700, 1000, 900, 1100, 0.5, 0.55, (30, 18, 6))
    for i, (x, y) in enumerate(pts): rgb = glow_at(rgb, [(x, y)], 18, tuple(v * 0.5 for v in cols[i % 4]), 0.6) if i % 3 == 0 else rgb
    if lit_fire:   # flashback: fire roaring behind the open door, a paper slip curling in the flames
        fl = np.zeros(rgb.shape[:2], np.float32)
        for k in range(14):
            x = dx0 + (dx1 - dx0) * (k + 0.5) / 14; hgt = (dy1 - dy0) * (0.35 + 0.4 * abs(math.sin(k * 1.7)))
            cv2.ellipse(fl, (int(x), int(dy1 - hgt / 2)), (int((dx1 - dx0) / 12), int(hgt / 2)), 0, 0, 360, 1, -1)
        fl = cv2.GaussianBlur(fl, (0, 0), 12)[..., None]
        rgb = np.clip(rgb * (1 - fl * 0.9) + fl * np.array([255, 150, 40]), 0, 255).astype(np.uint8)
        cv2.fillConvexPoly(rgb, np.int32([(dx0 + 160, dy1 - 200), (dx0 + 300, dy1 - 240), (dx0 + 320, dy1 - 160), (dx0 + 170, dy1 - 130)]), (236, 226, 202))
        rgb = light_pool(rgb, (dx0 + dx1) / 2, dy1, 700, 600, 1.0, 0.6, (90, 40, 0))
    if sepia:
        g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)[..., None].astype(np.float32)
        rgb = np.clip(rgb * 0.4 + g * np.array([0.72, 0.6, 0.44]), 0, 255).astype(np.uint8)
    return rgb

# ---------------------------------------------------------------- stove close-ups
@functools.lru_cache(maxsize=12)
def stove_close(state="closed", unfold=0.0, eyes=0.0, paper=False):
    """1400 x 2400: the stove front big. state: closed | open | ajar ; unfold: the Answerer folded small inside (0..0.2);
    eyes: two ember points inside the dark (hook/loop); paper: a slip on the hearth in front"""
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (34, 62, 66), 0)
    c.shape([(0, 2000), (1400, 2000), (1400, 2400), (0, 2400)], (120, 114, 108), 2.4, smooth=False)
    for x in range(0, 1400, 175): c.stroke([(x, 2000), (x - 40, 2400)], 1.6, (90, 84, 80))
    door = {"closed": 0.0, "open": 1.0, "ajar": 0.2}[state]
    dx0, dy0, dx1, dy1 = _stove(c, 120, 800, 1280, 2080, door=door, s=1.8)
    rgb, _ = c.done()
    rgb = X.enrich_set(rgb, ao=0.16)
    rgb = light_pool(rgb, 700, 1300, 900, 1100, 0.45, 0.55, (24, 16, 6))
    if door > 0.1:
        ow = dx0 + (dx1 - dx0) * (1 - door) if door < 0.99 else dx0
        if unfold > 0:   # the folded paper thing on the cold ash bed
            spr = scale_spr(answerer(unfold, 0.6, 3), 0.8)
            paste_sprite(rgb, spr, (ow + dx1) / 2 - spr[1].shape[1] / 2 + 40, dy1 - spr[1].shape[0] - 20)
        cv2.rectangle(rgb, (int(ow), int(dy1 - 40)), (int(dx1), int(dy1)), (60, 58, 56), -1)    # gray ash bed
        if eyes > 0:
            ex = (ow + dx1) / 2 + 30; ey = (dy0 + dy1) / 2 + 40
            rgb = glow_at(rgb, [(ex - 60, ey), (ex + 60, ey)], 24, (255, 120, 30), 1.5 * eyes)
            for x in (ex - 60, ex + 60): cv2.ellipse(rgb, (int(x), int(ey)), (11, 8), 0, 0, 360, tuple(int(v * min(1, eyes * 1.5)) + int(14 * (1 - min(1, eyes * 1.5))) for v in (255, 214, 150)), -1)
    if paper:
        rgb2, m = _paper_slip(380, 230, 12); sl = ash_text(rgb2.copy(), (190, 115), "YES", 120, np.random.default_rng(2))
        spr = rot_spr((sl, m), -12); paste_sprite(rgb, spr, 470, 2080)
        rgb = glow_at(rgb, [(650, 2180)], 90, (60, 30, 0), 0.4)
    return rgb

# ---------------------------------------------------------------- the Answerer
EMBER = (255, 132, 40); CHAR = (34, 30, 30); CHAR_L = (70, 62, 58)
@functools.lru_cache(maxsize=24)
def answerer(unfold=1.0, glow=1.0, seed=1):
    """sprite 1000 x 1800; head centre (500, 380). unfold<0.3 = a crumpled folded square of burnt paper"""
    r = np.random.default_rng(seed); c = Canvas(1000, 1800); u = unfold
    embers = []
    if u < 0.3:   # folded small: a lumpy square of charred paper with glowing edges, two holes hinting a face
        cx, cy = 500, 1500
        pts = [(cx - 300, cy - 120), (cx - 120, cy - 260), (cx + 200, cy - 220), (cx + 320, cy - 40), (cx + 260, cy + 260), (cx - 60, cy + 280), (cx - 320, cy + 160)]
        c.shape(pts, (104, 94, 82), 2.4, smooth=False)
        for k in range(9): c.stroke([(cx + r.uniform(-280, 280), cy + r.uniform(-220, 240)), (cx + r.uniform(-280, 280), cy + r.uniform(-220, 240))], 1.4, (150, 136, 112))
        c.shape([(p[0] * 0.92 + cx * 0.08, p[1] * 0.92 + cy * 0.08) for p in pts], None, 10, smooth=False, line=CHAR + (255,))
        for (x, y) in ((cx - 60, cy - 30), (cx + 70, cy - 40)): c.ell((x - 30, y - 20, x + 30, y + 20), (14, 10, 10), 0)
        c.shape([(cx - 90, cy + 70), (cx + 10, cy + 60), (cx + 110, cy + 80), (cx, cy + 96)], (14, 10, 10), 2.0, smooth=False)
        for k in range(len(pts)):   # jagged burnt edges along every side
            p, q = pts[k], pts[(k + 1) % len(pts)]
            zz = [(p[0] + (q[0] - p[0]) * j / 8 + r.uniform(-14, 14), p[1] + (q[1] - p[1]) * j / 8 + r.uniform(-14, 14)) for j in range(9)]
            c.stroke(zz, 14, (30, 26, 24), smooth=False)
        for k in range(5): c.stroke([(cx + r.uniform(-260, 0), cy + r.uniform(-200, 200)), (cx + r.uniform(0, 260), cy + r.uniform(-200, 200))], 6, (60, 52, 46))
        rgb, m = c.done()
        out = glow_at(rgb, pts, 26, EMBER, 1.3 * glow)
        out = glow_at(out, [(cx - 60, cy - 30), (cx + 70, cy - 40)], 12, EMBER, 0.8 * glow)
        return out, m
    # body: overlapping charred sheets, like feathers, tapering down
    for k in range(16):
        y = 640 + k * 62; w = 220 - abs(k - 5) * 10
        x = 500 + r.uniform(-30, 30)
        pts = [(x - w, y), (x - w * 0.4, y - 40), (x + w * 0.5, y - 30), (x + w, y + 10), (x + w * 0.7, y + 150), (x - w * 0.6, y + 160)]
        c.shape(pts, CHAR if k % 2 else CHAR_L, 2.0, smooth=False)
        c.stroke([(x - w * 0.9, y + 150), (x + w * 0.6, y + 160)], 3, (120, 60, 30))
        embers += [(x - w * 0.9, y + 150), (x + w * 0.65, y + 158)]
    # arms: long rolled black paper, bent, ending in matchstick fingers
    for side in (-1, 1):
        sx, sy = 500 + side * 170, 640
        el = (500 + side * (300 + 120 * u), 900 - 80 * u); wr = (500 + side * (250 + 190 * u), 1200 - 380 * u)
        for (a, b, w) in ((( sx, sy), el, 46), (el, wr, 38)):
            dx, dy = b[0] - a[0], b[1] - a[1]; L_ = math.hypot(dx, dy); nx, ny = -dy / L_, dx / L_
            c.shape([(a[0] + nx * w, a[1] + ny * w), (b[0] + nx * w * 0.8, b[1] + ny * w * 0.8), (b[0] - nx * w * 0.8, b[1] - ny * w * 0.8), (a[0] - nx * w, a[1] - ny * w)], CHAR, 2.2)
            for j in range(4):
                q = (j + 0.5) / 4; c.stroke([(a[0] + dx * q + nx * w * 0.9, a[1] + dy * q + ny * w * 0.9), (a[0] + dx * q - nx * w * 0.7, a[1] + dy * q - ny * w * 0.7 + 14)], 1.4, CHAR_L)
        for j in range(5):   # long matchstick fingers, glowing tips
            ang = math.radians(-90 + side * (30 + j * 16) - (20 if u > 0.6 else 0)); L_ = 230 + 30 * (2 - abs(j - 2))
            tip = (wr[0] + math.cos(ang) * L_ * side * 0.6 + side * 30, wr[1] + math.sin(ang) * L_)
            c.stroke([wr, ((wr[0] + tip[0]) / 2 + side * 14, (wr[1] + tip[1]) / 2), tip], 11, (22, 20, 20))
            c.stroke([((wr[0] + tip[0]) / 2 + side * 14, (wr[1] + tip[1]) / 2), tip], 3, (96, 84, 76))
            embers.append(tip)
    # neck + head: crumpled burnt page
    c.shape([(460, 520), (540, 520), (556, 660), (444, 660)], CHAR, 2.2, smooth=False)
    hp = [(500 + math.cos(a) * (190 + r.uniform(-22, 22)), 380 + math.sin(a) * (230 + r.uniform(-22, 22))) for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)]
    c.shape(hp, (196, 184, 160), 2.6, smooth=False)
    for k in range(14):   # crumple creases
        a = r.uniform(0, 2 * math.pi); b = a + r.uniform(0.6, 1.6)
        c.stroke([(500 + math.cos(a) * r.uniform(40, 170), 380 + math.sin(a) * r.uniform(40, 200)), (500 + math.cos(b) * r.uniform(60, 180), 380 + math.sin(b) * r.uniform(60, 210))], 1.4, (140, 126, 104))
    # charring creeping in from the edge
    c.shape([(p[0] * 0.86 + 500 * 0.14, p[1] * 0.86 + 380 * 0.14) for p in hp], None, 26, smooth=False, line=(40, 34, 32, 255))
    for k in range(6):   # faint ruled lines still on the page, and old ink
        c.stroke([(380, 300 + k * 44), (620, 296 + k * 44)], 1.2, (170, 176, 190))
    eyes = [(425, 335), (585, 318)]
    for i, (x, y) in enumerate(eyes):
        q = [(x + math.cos(a) * (34 + 16 * i + r.uniform(-12, 12)), y + math.sin(a) * (30 + r.uniform(-12, 12))) for a in np.linspace(0, 2 * math.pi, 11, endpoint=False)]
        c.shape(q, (16, 10, 8), 3.0, smooth=False, line=(120, 50, 16, 255))
    for k in range(7):   # small burn holes scattered over the page
        x, y = 500 + r.uniform(-150, 150), 380 + r.uniform(-190, 200)
        if min(math.hypot(x - ex, y - ey) for ex, ey in eyes) < 80 or 420 < y < 520: continue
        rr = r.uniform(8, 18); c.ell((x - rr, y - rr, x + rr, y + rr), (20, 14, 10), 2.0, line=(150, 70, 20, 255))
    top = [(360 + j * 34, 452 + (12 if j % 2 else -6) + r.uniform(-6, 6)) for j in range(9)]
    bot = [(632 - j * 34, 500 + (-14 if j % 2 else 6) + r.uniform(-6, 6)) for j in range(9)]
    mouth = top + bot
    c.shape(mouth, (16, 10, 8), 3.0, smooth=False, line=(140, 60, 16, 255))
    rgb, m = c.done()
    rgb = glow_at(rgb, embers, 10, EMBER, 0.9 * glow)
    rgb = glow_at(rgb, eyes, 16, EMBER, 1.6 * glow)
    for (x, y) in eyes: cv2.circle(rgb, (x + 4, y + 2), 7, (255, 220, 160), -1)
    rgb = glow_at(rgb, [(400, 478), (470, 480), (540, 476), (600, 474)], 12, EMBER, 0.9 * glow)
    return rgb, m

@functools.lru_cache(maxsize=12)
def answerer_scare(k=1.0):
    """the scare: stove door frame filling the screen, the burnt-paper head bursting out of it at the camera, fingers hooked
    round the iron frame, soot blowing out"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = (14, 12, 12)
    sc = 2.9 + 0.5 * k
    spr = scale_spr(answerer(1.0, 1.4, 5), sc)
    paste_sprite(img, spr, 700 - 500 * sc, 1150 - 380 * sc)
    # iron door frame around everything (the opening), fingers wrapping it at the sides
    cv2.rectangle(img, (0, 0), (1400, 2400), (46, 46, 52), 120)
    for side, x in ((-1, 120), (1, 1280)):
        for j in range(4):
            y = 900 + j * 110; cv2.line(img, (x, y), (x - side * 140, y + 30), (24, 22, 22), 30); cv2.circle(img, (x - side * 140, y + 30), 16, (255, 150, 60), -1)
    img = glow_at(img, [(x, 900 + j * 110 + 30) for x in (260, 1140) for j in range(4)], 22, EMBER, 1.0)
    r = np.random.default_rng(int(k * 10))
    soot = np.zeros(img.shape[:2], np.float32)
    for q in range(500): cv2.circle(soot, (int(r.uniform(0, 1400)), int(r.uniform(0, 2400))), int(r.uniform(2, 9)), 1, -1)
    soot = cv2.GaussianBlur(soot, (0, 0), 2)[..., None] * 0.6
    img = (img * (1 - soot) + soot * np.array([60, 56, 54])).astype(np.uint8)
    return img

# ---------------------------------------------------------------- the invented forum UI ("NIGHTLEDGER", /confess)
UI_BG, UI_CARD, UI_TXT, UI_DIM, UI_ACC = (16, 14, 18), (232, 226, 214), (30, 28, 30), (118, 112, 106), (196, 96, 30)
def _wrap(d, txt, font, w):
    out, cur = [], ""
    for word in txt.split():
        if d.textlength((cur + " " + word).strip(), font=font) > w and cur: out.append(cur); cur = word
        else: cur = (cur + " " + word).strip()
    if cur: out.append(cur)
    return out
def logo(d, x, y, s=1.0):
    """invented logo: an open ledger with a flame mark"""
    d.rounded_rectangle((x, y + 14 * s, x + 72 * s, y + 66 * s), 8, outline=UI_ACC, width=int(6 * s)); d.line((x + 36 * s, y + 14 * s, x + 36 * s, y + 66 * s), fill=UI_ACC, width=int(5 * s))
    d.polygon([(x + 36 * s, y - 12 * s), (x + 48 * s, y + 6 * s), (x + 36 * s, y + 12 * s), (x + 24 * s, y + 6 * s)], fill=UI_ACC)
USER = "ash_and_wishes"
POSTS = {
    "op": (USER, "posted Dec 31  ·  9:40 PM", "My family burned our wishes every New Year's. I just found all of them.",
           "Throwaway. I've never told anyone this..."),
    "u1": (USER, "UPDATE 1  ·  10:52 PM", "UPDATE 1: it's ash",
           "It's not anybody's handwriting. It comes off on your fingers."),
    "u2": (USER, "UPDATE 2  ·  11:59 PM", "UPDATE 2: opening the stove",
           "Imani says burn the whole tin. Doing it now."),
    "u3": (USER, "UPDATE 3  ·  posted 12:00 AM", "UPDATE 3",
           "happy new year. tell me your wish in the comments. i answer every one."),
}
REPLIES = [("tallgrass_jo", "graham? where are you"), ("quietwick", "i wish my brother would call me"), ("ruth_at_4am", "why is your stove in the photo glowing")]

@functools.lru_cache(maxsize=96)
def forum(key, chars=999, replies=0):
    im = Image.new("RGB", (1080, 1920), UI_BG); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1080, 170), fill=(26, 22, 26)); logo(d, 50, 54)
    d.text((146, 62), "NIGHTLEDGER", font=ImageFont.truetype(FUB, 46), fill=(232, 226, 214))
    d.text((146, 116), "/confess  ·  say it once, then let it go", font=ImageFont.truetype(FU, 26), fill=UI_DIM)
    user, when, title, body = POSTS[key]
    y = 230; d.rounded_rectangle((36, y, 1044, 1240), 26, fill=UI_CARD)
    d.ellipse((76, y + 40, 146, y + 110), fill=(80, 64, 56)); d.ellipse((98, y + 54, 124, y + 80), fill=(170, 150, 130)); d.chord((86, y + 78, 136, y + 128), 180, 360, fill=(170, 150, 130))
    d.text((170, y + 44), user, font=ImageFont.truetype(FUB, 34), fill=UI_TXT)
    d.text((170, y + 88), when, font=ImageFont.truetype(FU, 26), fill=UI_ACC if key == "u3" else UI_DIM)
    ft = ImageFont.truetype(FUB, 54 if key != "u3" else 64); yy = y + 170
    for ln in _wrap(d, title, ft, 900): d.text((76, yy), ln, font=ft, fill=UI_TXT); yy += 70
    yy += 26; fb = ImageFont.truetype(FU, 42 if key != "u3" else 50)
    shown = body[:chars]; wl = _wrap(d, shown, fb, 900) if shown else []
    for ln in wl: d.text((76, yy), ln, font=fb, fill=(50, 46, 48) if key != "u3" else (60, 56, 54)); yy += 62
    if chars < len(body):
        x = 76 + (d.textlength(wl[-1], font=fb) if wl else 0); d.rectangle((x + 4, yy - 58, x + 14, yy - 10), fill=UI_TXT)
    d.text((76, 1160), "◆ 2.1k     ✉ 846 replies     ⚑ save", font=ImageFont.truetype(FUB, 30), fill=UI_DIM)
    ry = 1290
    for k in range(replies):
        u_, t_ = REPLIES[k]
        d.rounded_rectangle((60, ry, 1020, ry + 110), 18, fill=(40, 36, 40))
        d.text((90, ry + 14), u_, font=ImageFont.truetype(FUB, 28), fill=(200, 194, 186)); d.text((90, ry + 54), t_, font=ImageFont.truetype(FU, 32), fill=(232, 226, 214)); ry += 130
    out = np.array(im)
    if key == "u3":   # the post is written in ash: smudge the body text area slightly
        reg = out[y + 260:y + 900, 60:1030].astype(np.float32); out[y + 260:y + 900, 60:1030] = np.clip(cv2.GaussianBlur(reg, (0, 0), 0.8) * 1.0, 0, 255).astype(np.uint8)
    return out
