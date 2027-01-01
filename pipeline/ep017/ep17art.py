"""Ep 17 - THE LAST WASH: cast, sets and the Mitter (official realtoon style, vertical Short, CANDLEGRIM).
Palette: gray-lilac winter dusk outside; inside the wash tunnel cold cyan/blue under LED strips, then emergency RED;
white-pink foam; the creature is slate blue-gray felt with a pale rubber face.

NEW CREATURE (copied into shared/entities.py): the Mitter
  mitter(reach, face, seed)   - a tall hunched thing made of hanging car-wash cloth strips (slate-blue felt, soaked, foam
                                clumps caught in it), dozens of strips hanging like a curtain for a body, two long arms that
                                are bundles of strips ending in long flat strip-fingers; in the middle of the curtain a long
                                pale rubbery face: two round drain-grate eyes (dark holes with a cross of bars, a wet glint)
                                and a wide flat smile that is a black squeegee blade stretched from cheek to cheek, water
                                dripping off it. It slides its strips over glass slowly, like hands; it writes in foam.
  mitter_scare(k)             - the scare frame: the face lunging between the front seats at the camera, strips everywhere."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R
from rt2 import Canvas

ST, HC = R.SKIN_TONES, R.HAIR_COLORS
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_HAND = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBoldItalic.ttf"
FUB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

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
def light_pool(img, cx, cy, rx, ry, base=0.5, gain=0.6, col=(30, 20, 0)):
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    p = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))[..., None]
    return np.clip(img.astype(np.float32) * (base + gain * p) + p * np.array(col, np.float32), 0, 255).astype(np.uint8)
def glow_at(img, pts, r, col, k=1.0):
    g = np.zeros(img.shape[:2], np.float32)
    for (x, y) in pts: cv2.circle(g, (int(x), int(y)), int(r), 1.0, -1)
    g = cv2.GaussianBlur(g, (0, 0), r * 0.9) * k
    return np.clip(img.astype(np.float32) + g[..., None] * np.array(col, np.float32), 0, 255).astype(np.uint8)
def tintk(img, k): return np.clip(img.astype(np.float32) * np.array(k, np.float32), 0, 255).astype(np.uint8)
@functools.lru_cache(maxsize=6)
def grim_sprite(name="grim-peek-edge.png", h=220, tint=(0.62, 0.52, 0.5)):
    im = Image.open(f"../shared/mascot/{name}").convert("RGBA"); w = int(im.width * h / im.height)
    a = np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    return np.clip(a[..., :3] * np.array(tint, np.float32), 0, 255).astype(np.uint8), a[..., 3] / 255

# ---------------------------------------------------------------- cast
# Teresa, 61: Filipino-American, olive skin, average build with soft curves, short silver pixie hair, lilac scarf, denim jacket
TERESA = R.Look(female=True, skin=ST["olive"], hair=HC["gray"], hair_style="short", top=(70, 92, 128), top_style="jacket",
                top2=(176, 140, 190), build="curvy", chest_k=0.9, hip_k=1.0, age=61, iris=(52, 36, 26), lips=(150, 80, 96), glasses=True)
# Ray, 64 (photo): deep brown skin, heavy build, white goatee/beard, gray flat cap, brown cardigan
RAY = R.Look(female=False, skin=ST["dark"], hair=HC["white"], hair_style="short", top=(120, 84, 56), top_style="sweater",
             top2=(220, 210, 190), build="heavy", age=64, iris=(40, 28, 20), beard=(222, 220, 214), cap=(96, 96, 100))
# the booth kid, 17: porcelain skin, freckles implied, slim, ginger, red work polo
KID = R.Look(female=False, skin=ST["porcelain"], hair=HC["auburn"], hair_style="messy", top=(170, 40, 40), top_style="tshirt",
             top2=(170, 40, 40), build="slim", age=17, iris=(70, 110, 90), polo=True)

CAR = (110, 34, 44); CAR_D = (70, 20, 28)          # Ray's old maroon sedan
FELT = (78, 92, 112); FELT_D = (52, 62, 78); FELT_L = (110, 124, 142)
FOAM = (236, 230, 236); FOAM_D = (196, 188, 200)

def foam_layer(w, h, seed, density=1.0, hole=None, text=None, text_k=1.0):
    """white-pink foam sheet (RGB, alpha): clumped bubbles; `hole` (x, y, r) wiped clear; `text` drawn as wiped letters"""
    r = np.random.default_rng(seed); a = np.zeros((h, w), np.float32)
    for q in range(int(900 * density)):
        x, y = r.uniform(0, w), r.uniform(0, h) ** 1.0; rr = r.uniform(20, 90)
        cv2.circle(a, (int(x), int(y)), int(rr), float(r.uniform(0.5, 1.0)), -1)
    a = cv2.GaussianBlur(a, (0, 0), 9); a = np.clip(a * 1.3, 0, 1)
    rgb = np.zeros((h, w, 3), np.float32) + np.array(FOAM, np.float32)
    shade_ = cv2.GaussianBlur(r.random((h // 8, w // 8)).astype(np.float32), (0, 0), 2); shade_ = cv2.resize(shade_, (w, h))[..., None]
    rgb = rgb * (0.82 + 0.2 * shade_)
    bub = np.zeros((h, w), np.uint8)
    for q in range(int(500 * density)):   # bubble rims
        x, y, rr = int(r.uniform(0, w)), int(r.uniform(0, h)), int(r.uniform(5, 22)); cv2.circle(bub, (x, y), rr, 255, 2)
    rgb[bub > 0] *= 0.86
    if hole is not None:
        hx, hy, hr = hole; m = np.zeros((h, w), np.float32); cv2.circle(m, (int(hx), int(hy)), int(hr), 1, -1)
        m = cv2.GaussianBlur(m, (0, 0), max(2, hr * 0.15)); a *= (1 - m)
    if text is not None:
        tx, ty, s, size = text; im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
        d.text((tx, ty), s, font=ImageFont.truetype(F_HAND, size), fill=255, anchor="mm", stroke_width=6, stroke_fill=255)
        m = np.array(im.filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255 * text_k; a *= (1 - m * 0.95)
    return rgb.astype(np.uint8), a

def strips(c, x0, x1, y0, y1, n, seed, sway=0.0, col=FELT, lw=2.0, wob=30):
    """a curtain of hanging cloth strips (car-wash mitter curtain)"""
    r = np.random.default_rng(seed); wdt = (x1 - x0) / n
    for j in range(n):
        x = x0 + j * wdt + r.uniform(-8, 8); L_ = (y1 - y0) * r.uniform(0.8, 1.0)
        bend = sway * r.uniform(0.6, 1.2) + r.uniform(-wob, wob) * 0.3
        k = r.uniform(0.85, 1.15); cc = tuple(int(v * k) for v in col)
        pts = [(x, y0), (x + wdt * 0.92, y0), (x + wdt * 0.9 + bend * 0.5, y0 + L_ * 0.5), (x + wdt * 0.88 + bend, y0 + L_),
               (x + bend, y0 + L_ + r.uniform(-10, 10)), (x + bend * 0.5, y0 + L_ * 0.5)]
        c.shape(pts, cc, lw, smooth=False)
        c.stroke([(x + wdt * 0.5, y0 + 20), (x + wdt * 0.5 + bend * 0.7, y0 + L_ * 0.8)], 1.0, tuple(int(v * 0.75) for v in cc))

# ---------------------------------------------------------------- the driver's view: windshield full of foam and strips
@functools.lru_cache(maxsize=40)
def windshield(mode="wash", foam=1.0, hole=0.0, letters=0, nstrips=10, sway=0.0, red=False, photo=True, eye=False):
    """1400 x 2400 POV from the driver's seat. mode: wash (blue LED, brushes) | stopped. letters: how many of 'MISS YOU T'"""
    c = Canvas(1400, 2400)
    out = (26, 40, 60) if not red else (60, 14, 18)
    _rect(c, 0, 0, 1400, 2400, out, 0)
    # tunnel wall beyond the glass: ribbed steel panels, LED strip
    for k in range(9): c.stroke([(k * 175, 0), (k * 175 + 40, 1500)], 2.0, tuple(int(v * 1.4) for v in out))
    c.stroke([(0, 240), (1400, 200)], 14, (120, 220, 255) if not red else (255, 60, 60))
    rgb, _ = c.done()
    # foam on the glass (inside the windshield outline)
    tx = "MISS YOU, T"[:letters]
    f_rgb, f_a = foam_layer(1400, 1300, 5, foam, (700, 650, 60 + 170 * hole) if hole > 0 else None,
                            (700, 1000, tx, 170) if letters else None)
    f_a *= foam
    if eye:   # a drain-grate eye looking in through the wiped hole
        e = rgb[200:1500].copy(); cv2.circle(e, (700, 650), 95, (200, 196, 190), -1); cv2.circle(e, (700, 650), 95, (30, 26, 30), 5)
        cv2.circle(e, (700, 650), 58, (10, 10, 14), -1); cv2.line(e, (642, 650), (758, 650), (120, 126, 136), 9); cv2.line(e, (700, 592), (700, 708), (120, 126, 136), 9)
        cv2.circle(e, (722, 628), 9, (255, 255, 255), -1); rgb[200:1500] = e
    sub = rgb[200:1500]
    sub[:] = (sub * (1 - f_a[..., None]) + f_rgb * f_a[..., None]).astype(np.uint8)
    # the wet cloth strips sliding over the glass (on top of the foam), swaying
    cs = Canvas(1400, 2400); strips(cs, -60, 1460, 200, 900 if nstrips < 16 else 1020, nstrips, 7 + nstrips, sway, FELT, 2.0, 40)
    s_rgb, s_m = cs.done()
    if hole > 0:   # nothing covers the wiped hole
        hm = np.ones(s_m.shape, np.float32); cv2.circle(hm, (700, 850), int(60 + 170 * hole), 0, -1); s_m = s_m * cv2.GaussianBlur(hm, (0, 0), 12)
    rgb = K.blend(rgb, s_rgb, s_m * 0.92)
    # car interior frame: A-pillars, roof liner, dashboard, wheel
    c2 = Canvas(1400, 2400)
    c2.shape([(0, 0), (1400, 0), (1400, 190), (1280, 240), (120, 240), (0, 190)], (70, 64, 66), 2.6, smooth=False)     # headliner
    c2.shape([(0, 160), (170, 230), (60, 1500), (0, 1560)], (54, 50, 54), 2.6, smooth=False)                         # pillars
    c2.shape([(1400, 160), (1230, 230), (1340, 1500), (1400, 1560)], (54, 50, 54), 2.6, smooth=False)
    c2.shape([(0, 1440), (1400, 1440), (1400, 2400), (0, 2400)], (46, 40, 44), 2.6, smooth=False)                  # dash
    c2.shape([(0, 1440), (1400, 1440), (1400, 1520), (0, 1540)], (66, 58, 62), 2.0, smooth=False)
    for (x0, x1) in ((180, 360), (1040, 1220)): c2.shape([(x0, 1560), (x1, 1560), (x1 - 10, 1640), (x0 + 10, 1640)], (24, 22, 26), 2.0, smooth=False)   # vents
    c2.ell((240, 1650, 1000, 2410), None, 30, line=(22, 20, 24, 255))         # steering wheel rim
    c2.ell((270, 1680, 970, 2380), None, 6, line=(60, 54, 58, 255))
    c2.shape([(560, 1950), (680, 1930), (700, 2400), (540, 2400)], (30, 28, 32), 2.2, smooth=False)
    c2.ell((520, 1940, 720, 2080), (36, 32, 38), 2.4)
    c2.shape([(560, 0), (840, 0), (830, 110), (570, 110)], (40, 38, 42), 2.0, smooth=False)      # mirror stalk + mirror
    c2.shape([(430, 90), (970, 80), (960, 250), (440, 256)], (30, 28, 32), 2.6)
    frame_rgb, frame_m = c2.done()
    rgb = K.blend(rgb, frame_rgb, frame_m)
    # mirror glass: dark reflection of the back seat
    cv2.rectangle(rgb, (462, 110), (938, 228), (38, 40, 50), -1)
    if photo:   # Ray's photo tucked in the dash by the vent, a FOR SALE card on the dash
        ph = ray_photo_small(); paste_sprite(rgb, ph, 1050, 1620)
        cv2.rectangle(rgb, (140, 1462), (430, 1530), (236, 226, 90), -1)
        im = Image.fromarray(rgb); ImageDraw.Draw(im).text((285, 1496), "FOR SALE", font=ImageFont.truetype(FUB, 44), fill=(160, 20, 20), anchor="mm"); rgb = np.array(im)
    rgb = X.enrich_set(rgb, ao=0.14)
    if red: rgb = light_pool(rgb, 700, 200, 900, 700, 0.5, 0.6, (70, 0, 0))
    else: rgb = light_pool(rgb, 700, 200, 900, 800, 0.5, 0.6, (0, 30, 50))
    return rgb

@functools.lru_cache(maxsize=2)
def ray_photo_small():
    spr = R.person(RAY, "idle", "open", "closed", (0.0, 0.0), "neutral")
    ph = np.zeros((300, 240, 3), np.uint8); ph[:] = (236, 230, 216); cv2.rectangle(ph, (14, 14), (226, 236), (160, 180, 196), -1)
    s = scale_spr(spr, 0.3); paste_sprite(ph, s, 120 - s[1].shape[1] / 2, 20)
    cv2.rectangle(ph, (0, 0), (239, 299), (40, 36, 34), 2)
    rgb = ph; m = np.ones((300, 240), np.float32)
    M = cv2.getRotationMatrix2D((120, 150), 8, 1.0)
    return cv2.warpAffine(rgb, M, (240, 300), borderValue=(0, 0, 0)), cv2.warpAffine(m, M, (240, 300))

@functools.lru_cache(maxsize=2)
def ray_photo_close():
    """1400 x 2400: Ray's photo (beach, laughing) in Teresa's hand over the steering wheel"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = (40, 38, 44)
    cv2.rectangle(img, (230, 520), (1170, 1700), (238, 232, 218), -1); cv2.rectangle(img, (280, 570), (1120, 1520), (170, 196, 214), -1)
    cv2.rectangle(img, (280, 1240), (1120, 1520), (214, 196, 160), -1)      # sand
    cv2.rectangle(img, (280, 1120), (1120, 1240), (90, 130, 160), -1)       # sea
    spr = R.person(RAY, "idle", "open", "open", (0.0, 0.0), "happy" if False else "neutral")
    s = scale_spr(spr, 0.9); paste_sprite(img, s, 700 - s[1].shape[1] / 2, 600)
    cv2.rectangle(img, (280, 1520), (1120, 1700), (238, 232, 218), -1)
    im = Image.fromarray(img); ImageDraw.Draw(im).text((700, 1610), "Ray - Pismo, '09", font=ImageFont.truetype(F_HAND, 76), fill=(50, 60, 110), anchor="mm"); img = np.array(im)
    # her fingers holding the corner (simple thumb + knuckles, skin)
    sk = TERESA.skin
    for j in range(3): cv2.ellipse(img, (1160, 1520 + j * 70), (70, 34), 0, 0, 360, sk, -1); cv2.ellipse(img, (1160, 1520 + j * 70), (70, 34), 0, 0, 360, (60, 44, 36), 3)
    cv2.ellipse(img, (1110, 1430), (40, 80), -20, 0, 360, sk, -1); cv2.ellipse(img, (1110, 1430), (40, 80), -20, 0, 360, (60, 44, 36), 3)
    img = X.enrich_set(img, ao=0.12)
    return light_pool(img, 700, 1100, 800, 900, 0.5, 0.6, (30, 20, 10))

# ---------------------------------------------------------------- the back window (dust writing) seen from outside, and from inside
def _dust_text(img, s, xy, size, k=1.0, mirror=False, col=(150, 140, 130)):
    w = img.shape[1]; im = Image.new("L", (img.shape[1], img.shape[0]), 0); d = ImageDraw.Draw(im)
    d.text(xy, s, font=ImageFont.truetype(F_HAND, size), fill=255, anchor="mm")
    m = np.array(im.filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255 * k
    if mirror: m = m[:, ::-1]
    return (img * (1 - m[..., None]) + m[..., None] * np.array(col, np.float32)).astype(np.uint8)

@functools.lru_cache(maxsize=8)
def back_window(state="dusty"):
    """1400 x 2400 outside view of the sedan's rear window in the driveway at dusk. state: dusty (Ray's words) | """
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (120, 112, 130), 0)
    c.shape([(0, 700), (1400, 650), (1400, 1100), (0, 1150)], (92, 86, 98), 0, smooth=False)   # garage door behind
    for k in range(6): c.stroke([(0, 720 + k * 70), (1400, 672 + k * 70)], 1.6, (80, 74, 86))
    c.shape([(-100, 1000), (180, 760), (1220, 760), (1500, 1000), (1500, 2400), (-100, 2400)], CAR, 3.0)   # car body
    c.shape([(230, 820), (1170, 820), (1350, 1500), (50, 1500)], (54, 58, 70), 2.6)                       # rear glass
    c.shape([(-100, 1520), (1500, 1520), (1500, 1620), (-100, 1620)], CAR_D, 2.0, smooth=False)
    for x in (120, 1280): c.shape([(x - 110, 1680), (x + 110, 1680), (x + 110, 1800), (x - 110, 1800)], (200, 40, 40), 2.2, smooth=False)   # tail lights
    c.shape([(560, 1700), (840, 1700), (840, 1800), (560, 1800)], (222, 214, 160), 2.0, smooth=False)    # plate
    rgb, _ = c.done()
    g = rgb[820:1500].astype(np.float32); r_ = np.random.default_rng(3).random(g.shape[:2]).astype(np.float32)
    dust = cv2.GaussianBlur(r_, (0, 0), 6)[..., None] * 0.5 + 0.35
    rgb[820:1500] = (g * (1 - dust * 0.6) + dust * 0.6 * np.array([150, 140, 128])).astype(np.uint8)
    if state == "dusty":
        rgb = _dust_text(rgb, "Miss you, T", (700, 1140), 200, 1.0, False, (46, 50, 62))
        cv2.ellipse(rgb, (1020, 1250), (36, 30), 0, 0, 360, (60, 62, 72), -1)   # a little heart-dot fingerprint
    im = Image.fromarray(rgb); ImageDraw.Draw(im).text((700, 1752), "7KTR 219", font=ImageFont.truetype(FUB, 56), fill=(40, 40, 80), anchor="mm"); rgb = np.array(im)
    rgb = X.enrich_set(rgb, ao=0.14)
    return light_pool(rgb, 700, 900, 900, 900, 0.55, 0.5, (30, 16, 30))

@functools.lru_cache(maxsize=24)
def rear_inside(fog=0.0, text=0.0, strips_=False, clean=True):
    """1400 x 2400 from the front seat looking back: headrests, back seat, the clean rear window (gray dusk lot beyond),
    fogged on the inside, with 'Don't sell me, T' written in the fog (reads correctly from inside)"""
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (50, 44, 50), 0)
    c.shape([(160, 500), (1240, 500), (1340, 1240), (60, 1240)], (150, 146, 162), 2.6)   # rear glass (gray dusk)
    c.shape([(160, 1000), (1240, 1000), (1300, 1240), (100, 1240)], (110, 104, 116), 0, smooth=False)   # lot + wash building
    c.shape([(0, 1240), (1400, 1240), (1400, 2400), (0, 2400)], (72, 60, 66), 2.6, smooth=False)        # back seat
    for x0 in (120, 760): c.shape([(x0, 1300), (x0 + 520, 1300), (x0 + 540, 1900), (x0 - 20, 1900)], (96, 82, 88), 2.4)
    c.shape([(-40, 1900), (1440, 1900), (1440, 2400), (-40, 2400)], (84, 70, 76), 2.4, smooth=False)
    if strips_:   # something of hanging wet strips sitting in the middle seat
        strips(c, 420, 980, 1000, 2050, 14, 91, 0.0, FELT, 2.2, 10)
    rgb, _ = c.done()
    g = rgb[500:1240].astype(np.float32)
    f = np.zeros(g.shape[:2], np.float32) + 0.55 * fog
    rgb[500:1240] = (g * (1 - f[..., None]) + f[..., None] * np.array([200, 200, 210])).astype(np.uint8)
    if text > 0:
        s = "Don't sell me, T"; n = max(1, int(len(s) * min(1, text)))
        rgb = _dust_text(rgb, s[:n] + " " * (len(s) - n), (700, 870), 150, 0.95, False, (70, 66, 78))
    if strips_:   # its face in the middle seat, low, only eyes + blade smile readable
        fx, fy = 700, 1300
        cv2.ellipse(rgb, (fx, fy), (120, 170), 0, 0, 360, (206, 200, 196), -1); cv2.ellipse(rgb, (fx, fy), (120, 170), 0, 0, 360, (30, 26, 30), 5)
        for ex in (fx - 52, fx + 52):
            cv2.circle(rgb, (ex, fy - 40), 30, (10, 10, 14), -1); cv2.line(rgb, (ex - 30, fy - 40), (ex + 30, fy - 40), (110, 116, 126), 5); cv2.line(rgb, (ex, fy - 70), (ex, fy - 10), (110, 116, 126), 5)
        cv2.line(rgb, (fx - 105, fy + 60), (fx + 105, fy + 60), (14, 14, 16), 16)
    rgb = X.enrich_set(rgb, ao=0.16)
    return light_pool(rgb, 700, 800, 800, 700, 0.55, 0.55, (20, 16, 30))

@functools.lru_cache(maxsize=4)
def mirror_close(which="clean", grim=False):
    """1400 x 2400: the rear-view mirror big, reflecting the back window. which: clean | words | thing"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = (26, 24, 30)
    # windshield beyond (dusk lot) top half
    img[:1400] = (120, 112, 130); cv2.rectangle(img, (0, 900), (1400, 1400), (96, 92, 104), -1)
    for x in range(0, 1400, 240): cv2.rectangle(img, (x + 40, 980), (x + 170, 1040), (230, 214, 150), -1)   # lot lamps far off
    c = Canvas(1400, 2400)
    c.shape([(580, 0), (820, 0), (810, 400), (590, 400)], (40, 38, 42), 2.0, smooth=False)
    c.shape([(90, 380), (1310, 360), (1290, 1020), (110, 1040)], (30, 28, 32), 3.0)
    c.shape([(0, 1700), (1400, 1700), (1400, 2400), (0, 2400)], (46, 40, 44), 2.6, smooth=False)
    fr, m = c.done(); img = K.blend(img, fr, m)
    ref = rear_inside(0.8 if which != "clean" else 0.0, 1.0 if which != "clean" else 0.0, which == "thing")
    ref = cv2.resize(ref[300:1900], (1120, 580))[:, ::-1]               # mirrored reflection
    img[420:1000, 140:1260] = (ref * 0.85).astype(np.uint8)
    img = X.enrich_set(img, ao=0.12)
    return light_pool(img, 700, 700, 900, 700, 0.6, 0.5, (20, 16, 28))

# ---------------------------------------------------------------- exterior: the wash entrance at dusk, the exit
WASH_NAME = "GLEAMWAY"
@functools.lru_cache(maxsize=4)
def entrance(grim=False, shutter=1.0):
    """1400 x 2400 the tunnel entrance at dusk: block building, arch with hanging strip curtain, pay booth with the kid,
    OPEN TIL 7 sign; Grim in the dark office doorway beside the booth"""
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (112, 100, 128), 0)                                  # lilac dusk sky
    c.shape([(0, 700), (1400, 650), (1400, 1950), (0, 1950)], (170, 166, 160), 2.6, smooth=False)   # block building
    for y in range(700, 1950, 60): c.stroke([(0, y), (1400, y - 30)], 1.0, (150, 146, 140))
    c.shape([(380, 1000), (1120, 980), (1120, 1950), (380, 1950)], (22, 32, 46), 3.0, smooth=False)   # tunnel mouth
    strips(c, 390, 1110, 1000, 1700, 16, 3, 0.0, FELT, 2.0)
    c.shape([(300, 760), (1200, 740), (1200, 940), (300, 960)], (40, 90, 150), 3.0, smooth=False)     # sign
    c.shape([(0, 1950), (1400, 1950), (1400, 2400), (0, 2400)], (74, 72, 78), 2.4, smooth=False)      # wet concrete
    for k in range(3): c.stroke([(560 + k * 140, 1950), (400 + k * 300, 2400)], 3, (230, 200, 60))
    # pay booth on the right
    c.shape([(1130, 1320), (1400, 1300), (1400, 1950), (1130, 1950)], (200, 196, 186), 2.6, smooth=False)
    c.shape([(1160, 1380), (1380, 1370), (1380, 1620), (1160, 1630)], (60, 80, 100), 2.2, smooth=False)   # booth window
    # office doorway (dark) left of the tunnel
    c.shape([(120, 1420), (300, 1410), (300, 1950), (120, 1950)], (16, 14, 18), 2.6, smooth=False)
    rgb, _ = c.done()
    kid = R.person(KID, "idle", "open", "closed", (-0.4, 0.0), "neutral"); s = scale_spr(kid, 0.34)
    tmp = rgb.copy(); paste_sprite(tmp, s, 1275 - s[1].shape[1] / 2, 1400)
    rgb[1380:1620, 1165:1378] = tmp[1380:1620, 1165:1378]   # the kid only shows through the booth window
    if shutter > 0:   # the roll-down shutter over the booth window
        y1 = int(1375 + 255 * shutter); cv2.rectangle(rgb, (1160, 1372), (1380, y1), (150, 150, 156), -1)
        for y in range(1380, y1, 22): cv2.line(rgb, (1160, y), (1380, y), (110, 110, 116), 3)
    if grim:
        g = grim_sprite("grim-peek-edge.png", 260, (0.58, 0.54, 0.6)); paste_sprite(rgb, g, 300 - g[1].shape[1], 1560, 0.9)
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    d.text((750, 850), WASH_NAME + " AUTO WASH", font=ImageFont.truetype(F_ANTON, 96), fill=(235, 245, 255), anchor="mm")
    d.rounded_rectangle((1170, 1180, 1370, 1290), 12, fill=(30, 20, 24))
    d.text((1270, 1215), "OPEN", font=ImageFont.truetype(FUB, 40), fill=(255, 80, 60), anchor="mm")
    d.text((1270, 1262), "TIL 7", font=ImageFont.truetype(FUB, 36), fill=(255, 80, 60), anchor="mm")
    rgb = np.array(im)
    rgb = glow_at(rgb, [(750, 850)], 120, (20, 60, 120), 0.5)
    rgb = X.enrich_set(rgb, ao=0.14)
    return light_pool(rgb, 750, 1300, 900, 1100, 0.6, 0.5, (10, 20, 40))

def sedan_rear(c, cx, by, s=1.0):
    """the maroon sedan seen from behind (simple but detailed) - bottom centre (cx, by)"""
    X_ = lambda x: cx + x * s; Y_ = lambda y: by + y * s
    c.shape([(X_(-330), Y_(0)), (X_(-340), Y_(-220)), (X_(-250), Y_(-300)), (X_(-190), Y_(-470)), (X_(190), Y_(-470)), (X_(250), Y_(-300)), (X_(340), Y_(-220)), (X_(330), Y_(0))], CAR, 2.6)
    c.shape([(X_(-170), Y_(-450)), (X_(170), Y_(-450)), (X_(225), Y_(-310)), (X_(-225), Y_(-310))], (50, 54, 66), 2.2)
    for sx in (-1, 1): c.shape([(X_(sx * 250), Y_(-250)), (X_(sx * 320), Y_(-250)), (X_(sx * 320), Y_(-190)), (X_(sx * 250), Y_(-190))], (220, 40, 40), 1.8, smooth=False)
    c.shape([(X_(-70), Y_(-180)), (X_(70), Y_(-180)), (X_(70), Y_(-130)), (X_(-70), Y_(-130))], (222, 214, 160), 1.6, smooth=False)
    for sx in (-1, 1): c.shape([(X_(sx * 300 - 50), Y_(0)), (X_(sx * 300 + 50), Y_(0)), (X_(sx * 300 + 50), Y_(50)), (X_(sx * 300 - 50), Y_(50))], (20, 18, 20), 1.6, smooth=False)

@functools.lru_cache(maxsize=16)
def entrance_car(grim=False, shutter=1.0, k=0.0):
    """the entrance with Ray's sedan rolling into the tunnel (k 0..1 = deeper)"""
    img = entrance(grim, shutter).copy()
    c = Canvas(1400, 2400); sedan_rear(c, 750, 2250 - 250 * k, 1.35 - 0.45 * k); fr, m = c.done()
    return K.blend(img, fr, m)

@functools.lru_cache(maxsize=16)
def tunnel(red=False, spin=0.0, car=True):
    """1400 x 2400 inside the tunnel from behind the car: two big brush rollers, spray arch, LED strip; red = emergency"""
    base = (20, 36, 52) if not red else (50, 12, 16)
    c = Canvas(1400, 2400); _rect(c, 0, 0, 1400, 2400, base, 0)
    for k in range(8): c.shape([(k * 200, 0), (k * 200 + 160, 0), (k * 200 + 160, 1900), (k * 200, 1900)], tuple(int(v * 1.25) for v in base), 1.4, smooth=False)
    c.stroke([(0, 300), (1400, 300)], 18, (120, 220, 255) if not red else (255, 50, 50))
    c.shape([(0, 1900), (1400, 1900), (1400, 2400), (0, 2400)], (40, 44, 52) if not red else (50, 30, 34), 2.4, smooth=False)
    c.stroke([(560, 1900), (420, 2400)], 14, (120, 120, 126)); c.stroke([(840, 1900), (980, 2400)], 14, (120, 120, 126))   # conveyor rails
    for sx in (190, 1210):   # tall spinning brush rollers (many strips around a post)
        c.stroke([(sx, 380), (sx, 1860)], 12, (140, 140, 150))
        r = np.random.default_rng(int(spin * 10) + sx)
        for j in range(26):
            y = 420 + j * 55; w_ = 150 + 30 * math.sin(j + spin * 6)
            c.shape([(sx - w_, y), (sx + w_, y + r.uniform(-14, 14)), (sx + w_ * 0.9, y + 48), (sx - w_ * 0.9, y + 44)], (40, 110, 190) if not red else (120, 40, 60), 1.4)
    c.shape([(0, 360), (1400, 360), (1400, 420), (0, 420)], (150, 150, 160), 2.0, smooth=False)   # spray arch bar
    strips(c, 330, 1070, 420, 1300, 14, 21, 0.0, FELT, 2.0)
    if car: sedan_rear(c, 700, 2050, 1.0)
    rgb, _ = c.done()
    if not red:
        r = np.random.default_rng(int(spin * 100)); m = np.zeros(rgb.shape[:2], np.float32)
        for q in range(400): x = r.uniform(0, 1400); cv2.line(m, (int(x), 420), (int(x + r.uniform(-40, 40)), int(r.uniform(700, 1900))), 1, 2)
        m = cv2.GaussianBlur(m, (0, 0), 2)[..., None] * 0.35
        rgb = (rgb * (1 - m) + m * 230).astype(np.uint8)
    rgb = X.enrich_set(rgb, ao=0.14)
    return light_pool(rgb, 700, 400, 900, 900, 0.55, 0.55, (0, 30, 50) if not red else (80, 0, 0))

@functools.lru_cache(maxsize=16)
def exit_shot(k=0.0):
    """1400 x 2400 the tunnel EXIT from the lot: the sedan bursting out into gray dusk, water spraying off, dryer blowers"""
    c = Canvas(1400, 2400); _rect(c, 0, 0, 1400, 2400, (128, 122, 138), 0)
    c.shape([(0, 600), (1400, 560), (1400, 1700), (0, 1700)], (160, 156, 152), 2.6, smooth=False)
    c.shape([(360, 860), (1040, 840), (1040, 1700), (360, 1700)], (24, 36, 50), 3.0, smooth=False)
    for x in (400, 1000): c.shape([(x - 30, 860), (x + 30, 860), (x + 30, 1100), (x - 30, 1100)], (120, 120, 130), 2.0, smooth=False)   # dryer nozzles
    c.shape([(0, 1700), (1400, 1700), (1400, 2400), (0, 2400)], (84, 82, 90), 2.4, smooth=False)
    # sedan front
    cx, by, s = 700, 1700 + 600 * k, 0.8 + 0.7 * k
    X_ = lambda x: cx + x * s; Y_ = lambda y: by + y * s
    c.shape([(X_(-330), Y_(0)), (X_(-340), Y_(-220)), (X_(-250), Y_(-300)), (X_(-190), Y_(-470)), (X_(190), Y_(-470)), (X_(250), Y_(-300)), (X_(340), Y_(-220)), (X_(330), Y_(0))], CAR, 2.6)
    c.shape([(X_(-180), Y_(-450)), (X_(180), Y_(-450)), (X_(235), Y_(-300)), (X_(-235), Y_(-300))], (70, 80, 96), 2.2)
    for sx in (-1, 1): c.ell((X_(sx * 250 - 45), Y_(-220), X_(sx * 250 + 45), Y_(-170)), (255, 246, 210), 1.8)
    c.shape([(X_(-140), Y_(-150)), (X_(140), Y_(-150)), (X_(140), Y_(-90)), (X_(-140), Y_(-90))], (40, 38, 44), 1.6, smooth=False)
    rgb, _ = c.done()
    rgb = glow_at(rgb, [(X_(-250), Y_(-195)), (X_(250), Y_(-195))], 50 * s, (255, 230, 170), 1.2)
    r = np.random.default_rng(int(k * 20)); m = np.zeros(rgb.shape[:2], np.float32)
    for q in range(300):
        a = r.uniform(-math.pi, 0); d = r.uniform(100, 500) * s
        cv2.circle(m, (int(cx + math.cos(a) * d * 1.3), int(by - 250 * s + math.sin(a) * d * 0.5)), int(r.uniform(2, 7)), 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None] * 0.8; rgb = (rgb * (1 - m) + m * 235).astype(np.uint8)
    rgb = X.enrich_set(rgb, ao=0.14)
    return light_pool(rgb, 700, 1300, 900, 1000, 0.6, 0.45, (20, 16, 30))

@functools.lru_cache(maxsize=4)
def door_locks(up=0):
    """1400 x 2400 close-up: the driver's door panel, window full of foam and strips, the lock post popping up (up 0..1)"""
    c = Canvas(1400, 2400); _rect(c, 0, 0, 1400, 2400, (26, 30, 40), 0)
    strips(c, -40, 1440, 0, 1100, 9, 41, 20.0, FELT, 2.0)
    c.shape([(0, 1100), (1400, 1080), (1400, 2400), (0, 2400)], (60, 54, 58), 2.8, smooth=False)   # door panel
    c.shape([(0, 1100), (1400, 1080), (1400, 1180), (0, 1200)], (80, 72, 76), 2.0, smooth=False)   # sill
    c.shape([(200, 1500), (900, 1480), (900, 1640), (200, 1660)], (44, 40, 44), 2.2)              # armrest
    c.ell((980, 1350, 1240, 1500), (140, 140, 146), 2.2)                                             # handle
    py = 1100 - 150 * up
    c.shape([(620, py), (680, py), (684, 1120), (616, 1120)], (190, 186, 176), 2.0)                  # lock post
    c.ell((606, py - 30, 694, py + 30), (200, 196, 186), 2.0)
    rgb, _ = c.done()
    f_rgb, f_a = foam_layer(1400, 1060, 9, 0.9); sub = rgb[0:1060]; sub[:] = (sub * (1 - f_a[..., None] * 0.8) + f_rgb * f_a[..., None] * 0.8).astype(np.uint8)
    rgb = X.enrich_set(rgb, ao=0.14)
    return light_pool(rgb, 650, 1100, 700, 700, 0.5, 0.7, (60, 0, 0))

@functools.lru_cache(maxsize=4)
def car_interior_side(light="dusk"):
    """1400 x 2400 background behind Teresa's bust: the passenger-side view of the driver's seat, window beside her.
    light: dusk | tunnel | red | out"""
    bg = {"dusk": (120, 110, 132), "tunnel": (24, 44, 66), "red": (70, 14, 20), "out": (128, 122, 138)}[light]
    c = Canvas(1400, 2400); _rect(c, 0, 0, 1400, 2400, (50, 46, 52), 0)
    c.shape([(80, 500), (1320, 460), (1320, 1500), (80, 1500)], bg, 2.6, smooth=False)    # driver window behind her
    if light in ("tunnel", "red"): strips(c, 80, 1320, 470, 1500, 11, 61, 10.0, FELT if light == "tunnel" else (90, 50, 60), 2.0)
    c.shape([(360, 900), (1040, 900), (1080, 2400), (320, 2400)], (84, 72, 78), 2.6)       # seat back
    c.shape([(480, 620), (920, 620), (940, 900), (460, 900)], (90, 78, 84), 2.6)           # headrest
    c.shape([(0, 1500), (1400, 1500), (1400, 1600), (0, 1600)], (60, 54, 58), 2.0, smooth=False)
    rgb, _ = c.done()
    if light in ("tunnel", "red"):
        f_rgb, f_a = foam_layer(1240, 1040, 13, 0.55); sub = rgb[470:1510, 80:1320]; sub[:] = (sub * (1 - f_a[..., None] * 0.7) + f_rgb * f_a[..., None] * 0.7).astype(np.uint8)
    rgb = X.enrich_set(rgb, ao=0.14)
    col = {"dusk": (30, 20, 30), "tunnel": (0, 30, 50), "red": (80, 0, 0), "out": (20, 16, 30)}[light]
    return light_pool(rgb, 500, 900, 900, 900, 0.55, 0.6, col)

# ---------------------------------------------------------------- the Mitter
@functools.lru_cache(maxsize=16)
def mitter(reach=0.0, face=1.0, seed=1):
    """sprite 1000 x 1800, face centre (500, 470). reach 0..1 = the strip-arms lift toward the camera"""
    r = np.random.default_rng(seed); c = Canvas(1000, 1800)
    # the body: a hunched, rounded curtain of soaked strips hanging from a humped 'shoulder' bar
    top = [(500 + math.cos(a) * 420, 360 + math.sin(a) * 240) for a in np.linspace(math.pi, 2 * math.pi, 14)]
    for j in range(34):
        q = j / 33; x = 80 + q * 840; ytop = 360 - math.sin(q * math.pi) * 250 + 40
        L_ = r.uniform(1150, 1400) - abs(q - 0.5) * 300; w = r.uniform(34, 48); bend = r.uniform(-40, 40)
        k = r.uniform(0.82, 1.15); col = tuple(int(v * k) for v in (FELT if j % 3 else FELT_D))
        c.shape([(x - w / 2, ytop), (x + w / 2, ytop), (x + w / 2 + bend, ytop + L_), (x - w / 2 + bend + r.uniform(-8, 8), ytop + L_ + r.uniform(-20, 20))], col, 1.8, smooth=False)
        c.stroke([(x, ytop + 30), (x + bend * 0.8, ytop + L_ * 0.9)], 1.0, FELT_L)
    # arms: bundles of strips reaching forward, long flat strip-fingers
    for side in (-1, 1):
        sh_ = (500 + side * 360, 420); el = (500 + side * (470 - 120 * reach), 900 - 300 * reach); wr = (500 + side * (390 - 160 * reach), 1250 - 650 * reach)
        for (a, b) in ((sh_, el), (el, wr)):
            for j in range(5):
                o = (j - 2) * 16
                c.stroke([(a[0] + o, a[1]), ((a[0] + b[0]) / 2 + o + side * 10, (a[1] + b[1]) / 2), (b[0] + o * 0.8, b[1])], 14, FELT_D if j % 2 else FELT)
        for j in range(5):
            ang = math.radians(90 - side * (j - 2) * 14 - 180 * reach * 0.6 * 0); L_ = 300 + 40 * (2 - abs(j - 2))
            tip = (wr[0] + side * (j - 2) * 30 + math.cos(ang) * 30, wr[1] + (L_ if reach < 0.5 else -L_ * 0.8))
            mid = ((wr[0] + tip[0]) / 2 + side * 12, (wr[1] + tip[1]) / 2)
            c.shape([(wr[0] - 11, wr[1]), (wr[0] + 11, wr[1]), (mid[0] + 10, mid[1]), (tip[0] + 6, tip[1]), (tip[0] - 6, tip[1]), (mid[0] - 10, mid[1])], FELT_L, 1.6)
    # face: long pale rubbery oval set into the curtain
    fx, fy = 500, 470
    if face > 0:
        fp = [(fx + math.cos(a) * 170, fy + math.sin(a) * 250) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
        c.shape(fp, (212, 206, 200), 3.0)
        c.stroke([(fx - 120, fy - 190), (fx, fy - 228), (fx + 120, fy - 190)], 1.4, (170, 164, 160))
        for ex in (fx - 78, fx + 78):   # drain-grate eyes
            c.ell((ex - 52, fy - 112, ex + 52, fy - 8), (26, 24, 28), 3.0)
            c.ell((ex - 40, fy - 100, ex + 40, fy - 20), (8, 8, 10), 0)
            c.stroke([(ex - 40, fy - 60), (ex + 40, fy - 60)], 7, (120, 126, 136), smooth=False)
            c.stroke([(ex, fy - 100), (ex, fy - 20)], 7, (120, 126, 136), smooth=False)
        c.stroke([(fx - 10, fy - 10), (fx - 18, fy + 50), (fx + 8, fy + 56)], 1.8, (150, 144, 140))
        # the squeegee smile: a black rubber blade stretched cheek to cheek, with its metal channel
        c.shape([(fx - 150, fy + 90), (fx, fy + 124), (fx + 150, fy + 90), (fx + 150, fy + 122), (fx, fy + 160), (fx - 150, fy + 122)], (14, 14, 16), 2.6)
        c.shape([(fx - 156, fy + 80), (fx, fy + 112), (fx + 156, fy + 80), (fx + 156, fy + 92), (fx, fy + 124), (fx - 156, fy + 92)], (150, 154, 162), 2.0)
    rgb, m = c.done()
    # foam caught in the strips + drips
    f_rgb, f_a = foam_layer(1000, 1800, seed + 30, 0.045); f_a *= m * 0.75
    rgb = (rgb * (1 - f_a[..., None]) + f_rgb * f_a[..., None]).astype(np.uint8)
    if face > 0:
        for ex in (fx - 78, fx + 78): cv2.circle(rgb, (ex + 18, fy - 80), 8, (240, 250, 255), -1)
        for j in range(7):
            x = int(fx - 140 + j * 46); y = int(fy + 130 + 20 * math.sin(j)); cv2.line(rgb, (x, y), (x, y + int(r.uniform(30, 90))), (170, 200, 220), 4); cv2.circle(rgb, (x, y + 95), 6, (190, 220, 240), -1)
    return rgb, m

@functools.lru_cache(maxsize=12)
def mitter_scare(k=1.0):
    """the scare frame: between the two front headrests, the Mitter's face lunging at the camera, strips flying"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = (30, 26, 34)
    sc = 2.4 + 0.7 * k
    spr = mitter(1.0, 1.0, 4); spr = scale_spr(spr, sc)
    paste_sprite(img, spr, 700 - 500 * sc, 1150 - 470 * sc)
    c = Canvas(1400, 2400)   # the front headrests/seat backs in the near foreground, framing it
    for x0, x1 in ((-120, 330), (1070, 1520)):
        c.shape([(x0, 900), (x1, 900), (x1 + 20, 2400), (x0 - 20, 2400)], (70, 58, 64), 3.0)
        c.shape([(x0 + 40, 560), (x1 - 40, 560), (x1 - 20, 900), (x0 + 20, 900)], (80, 66, 72), 3.0)
    fr, m = c.done(); img = K.blend(img, fr, m)
    r = np.random.default_rng(int(k * 10) + 3); d = np.zeros(img.shape[:2], np.float32)
    for q in range(260): cv2.circle(d, (int(r.uniform(0, 1400)), int(r.uniform(0, 2400))), int(r.uniform(3, 12)), 1, -1)
    d = cv2.GaussianBlur(d, (0, 0), 2)[..., None] * 0.55
    return (img * (1 - d) + d * np.array([200, 220, 235])).astype(np.uint8)
