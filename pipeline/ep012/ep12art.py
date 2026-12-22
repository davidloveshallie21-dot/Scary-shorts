"""Ep 12 - SOMEONE DREW MINE: cast, sets, gifts and the Gift-Giver (official realtoon style, vertical Short, CANDLEGRIM).
Palette: fluorescent office with muted red/green tinsel and warm string lights; Mateo's dim blue apartment hallway at night;
sodium-orange motel walkway.

NEW THREAT (a human, logged as the creature; copy into shared/entities.py later): the Gift-Giver
  gift_giver(turn, hat, hands)   - full-body sprite seen from BEHIND / three-quarter back: very tall and narrow, long gray
                                   wool overcoat (back vent, seams, belt tab), gray scarf, dark gloves, a cream paper party hat
                                   with red + green stripes and a gold pompom, perched a little crooked; the face is never shown
                                   (turn 0..1 only reveals an ear and a shadowed jaw edge). Used out of focus (blur) one desk behind.
  giver_gap(k, blow)             - the scare frame: stooping into a dark door gap, face only shadow, the paper hat lit by the
                                   hallway light, gloved fingers on the door edge, a party blower unrolling at the lens (blow 0..1)
He never walks on screen and never faces the camera straight on."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, lowbody as LB
from rt2 import Canvas, sh

ST, HC = R.SKIN_TONES, R.HAIR_COLORS
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_HAND = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBoldItalic.ttf"

def comp(dst, layer): rgb, m = layer; return K.blend(dst, rgb, m)
def over(spr, ov):
    rgb, m = spr; o, om = ov
    return K.blend(rgb, o, om), np.maximum(m, om)
def _rect(c, x0, y0, x1, y1, col, lw=2.0, line=None):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if line is None: c.shape(pts, col, lw, smooth=False)
    else: c.shape(pts, col, lw, smooth=False, line=line)
def mixc(a, b, u): u = min(1, max(0, u)); return tuple(int(x + (y - x) * u) for x, y in zip(a, b))
def blur(img, s):
    if s <= 0.3: return img
    return cv2.GaussianBlur(img, (0, 0), s)
def blur_spr(spr, s):
    rgb, m = spr
    if s <= 0.3: return spr
    pm = rgb.astype(np.float32) * m[..., None]
    pm = cv2.GaussianBlur(pm, (0, 0), s); mb = cv2.GaussianBlur(m, (0, 0), s)
    return np.clip(pm / np.maximum(mb, 1e-3)[..., None], 0, 255).astype(np.uint8), mb
def tint_spr(spr, k):
    rgb, m = spr; return np.clip(rgb.astype(np.float32) * np.array(k, np.float32), 0, 255).astype(np.uint8), m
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

# ---------------------------------------------------------------- cast (inclusive: four skin tones, four builds, ages 26-60)
SWEATER = (52, 104, 66); WHITE = (236, 234, 226)
# Mateo, 26: Latino, light-brown skin, slim, curly dark hair, thin mustache, ugly green reindeer sweater over a white collar
MATEO = R.Look(female=False, skin=ST["olive"], hair=(36, 26, 24), hair_style="messy", top=SWEATER, top_style="sweater", top2=WHITE,
               build="slim", age=26, iris=(48, 30, 20), shoulder_k=0.92)
MATEO_LEGS = LB.Legs((44, 52, 78), (70, 46, 32), "jeans", sole=(60, 44, 34), shoe_kind="lace")
# Joanne, 60: white, heavy build, silver bob, reading glasses, red cardigan over a cream blouse
RED_CARD = (166, 38, 44)
JOANNE = R.Look(female=True, skin=ST["fair"], hair=(198, 198, 204), hair_style="bob", top=RED_CARD, top_style="coat", top2=(234, 224, 204),
                build="heavy", age=60, glasses=True, iris=(90, 110, 130), lips=(160, 84, 88))
# party coworkers: Darnell (deep-brown skin, buff, navy shirt, trimmed beard) and Priya (brown skin, curvy, long black hair, mustard top)
DARNELL = R.Look(female=False, skin=ST["deep_brown"], hair=HC["black"], hair_style="short", top=(42, 58, 98), top_style="tshirt", top2=(42, 58, 98),
                 build="buff", age=44, iris=(40, 26, 20), beard=(30, 24, 24))
PRIYA = R.Look(female=True, skin=ST["brown"], hair=HC["black"], hair_style="long", top=(196, 150, 54), top_style="sweater", top2=(196, 150, 54),
               build="curvy", age=33, iris=(44, 28, 20), lips=(150, 70, 74))

def _hue_mask(rgb, m, col, tol=0.05, minsum=60):
    f = rgb.astype(np.float32); s = f.sum(2) + 1; c = np.array(col, np.float32)
    return (np.abs(f / s[..., None] - c / c.sum()).sum(2) < tol) & (s > minsum) & (m > 0.5), s / c.sum()

DEER = ["X.X.........", "XXX.........", ".XX.........", ".XXXXXXXXX..", "..XXXXXXXXX.", "..XXXXXXXX..", "..X.X..X.X..", "..X.X..X.X.."]
def _knit_index(cx, cy):
    """stitch pattern of the ugly sweater, by stitch cell (cx right of centre, cy down from the head centre in 11 px cells)"""
    idx = np.zeros(cx.shape, np.uint8)
    # zigzag bands
    for row in (27, 44):
        z = (np.abs((cx % 6) - 3) + row == cy)
        idx[z] = 2
        idx[(cy == row - 1) | (cy == row + 4)] = 1
    # reindeer band
    band = (cy >= 31) & (cy < 39)
    ry = cy - 31; period = 15
    lx = (cx + 300) % period - 1
    flip = ((cx + 300) // period) % 2 == 1
    lxx = np.where(flip, 11 - lx, lx)
    ok = band & (lx >= 0) & (lx < 12)
    deer = np.array([[1 if ch == "X" else 0 for ch in r] for r in DEER], np.uint8)
    yi = np.clip(ry, 0, 7); xi = np.clip(lxx, 0, 11)
    idx[ok & (deer[yi, xi] == 1)] = 1
    # red nose on each reindeer (the first stitch of the head row)
    idx[ok & (ry == 2) & (lxx == 1)] = 2
    # snowflake dots scattered below
    dots = (cy > 48) & ((cx * 7 + cy * 13) % 9 == 0) & (cy % 3 == 0)
    idx[dots] = 1
    return idx

def sweater_knit(spr):
    """turn the plain green sweater into an ugly knit sweater: stitched zigzag bands, a band of invented reindeer, snowflake dots"""
    rgb, m = spr; near, lum = _hue_mask(rgb, m, SWEATER, 0.06, 50)
    h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]
    cell = 11
    cx = (xx - 500) // cell; cy = (yy - 400) // cell
    idx = _knit_index(cx, cy)
    pal = np.array([SWEATER, (232, 226, 210), (176, 40, 46)], np.float32)
    col = pal[idx] * np.clip(lum, 0.45, 1.25)[..., None]
    # stitch texture: tiny v shapes
    fx = (xx % cell) / cell; fy = (yy % cell) / cell
    tex = 0.9 + 0.12 * (np.abs(fx - 0.5) * 2 < (1 - fy)).astype(np.float32)
    col = col * tex[..., None]
    out = np.where(near[..., None], col, rgb.astype(np.float32))
    return np.clip(out, 0, 255).astype(np.uint8), m

def collar(spr):
    """white shirt collar points over the sweater's crew neck"""
    c = Canvas(spr[0].shape[1], spr[0].shape[0]); cx, cy = 500, 400
    for s in (-1, 1):
        c.shape([(cx + s * 8, cy + 214), (cx + s * 64, cy + 190), (cx + s * 86, cy + 214), (cx + s * 50, cy + 270)], WHITE, 2.0, smooth=False)
        c.stroke([(cx + s * 30, cy + 226), (cx + s * 62, cy + 214)], 1.0, (190, 188, 180))
    c.ell((cx - 6, cy + 226, cx + 6, cy + 238), (210, 208, 200), 1.0)
    return over(spr, c.done())

def curls(spr):
    """curly dark hair: round curl bumps along the hairline silhouette + little curl strokes over the mass (head centre 500,400)"""
    c = Canvas(spr[0].shape[1], spr[0].shape[0]); cx, cy = 500, 400; hc = MATEO.hair; hd = sh(hc, 0.55); hl = (92, 72, 62)
    outer = [(-122, -10), (-134, -70), (-132, -120), (-112, -170), (-74, -206), (-26, -226), (24, -228), (72, -212), (112, -178), (136, -126), (140, -70), (130, -10)]
    pts = []
    for (a, b) in zip(outer[:-1], outer[1:]):
        for k in range(3):
            u = k / 3; pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    r = np.random.default_rng(3)
    for (x, y) in pts:   # bumps poking out of the silhouette
        rr = r.uniform(20, 28); ox = x * 0.06; oy = y * 0.05
        c.ell((cx + x + ox - rr, cy + y + oy - rr, cx + x + ox + rr, cy + y + oy + rr), hc, 2.2)
    # fill the inside so only the outer arcs of the bumps keep their ink
    inner = [(-110, -10), (-118, -100), (-96, -164), (-50, -198), (10, -208), (66, -196), (110, -160), (124, -96), (116, -10), (108, -60), (90, -74), (60, -70), (30, -90), (0, -74), (-30, -92), (-62, -76), (-92, -70), (-108, -58)]
    c.shape([(cx + x, cy + y) for x, y in inner], hc, 0)
    # fringe curls over the forehead (a few loose ringlets)
    for (x, y, rr) in ((-80, -78, 18), (-46, -86, 20), (-8, -84, 19), (30, -88, 20), (68, -80, 18), (98, -70, 16)):
        c.ell((cx + x - rr, cy + y - rr, cx + x + rr, cy + y + rr), hc, 1.8)
    for k in range(34):   # curl strokes in the mass
        x = r.uniform(-104, 104); y = r.uniform(-196, -96)
        if (x / 120) ** 2 + ((y + 120) / 110) ** 2 > 1.0: continue
        a = r.uniform(0, 6.28); rr = r.uniform(7, 12)
        arc = [(cx + x + math.cos(a + j * 0.7) * rr, cy + y + math.sin(a + j * 0.7) * rr) for j in range(6)]
        c.stroke(arc, 1.6, hd)
    for k in range(10):
        x = r.uniform(-90, 70); y = r.uniform(-200, -150)
        c.stroke([(cx + x, cy + y), (cx + x + 10, cy + y - 6), (cx + x + 20, cy + y)], 2.4, hl)
    return over(spr, c.done())

def thin_mustache(spr, my=104):
    c = Canvas(spr[0].shape[1], spr[0].shape[0]); cx, cy = 500, 400
    c.shape([(cx - 38, cy + my - 10), (cx - 18, cy + my - 21), (cx, cy + my - 18), (cx + 18, cy + my - 21), (cx + 38, cy + my - 10), (cx + 18, cy + my - 14), (cx, cy + my - 12), (cx - 18, cy + my - 14)], (40, 30, 28), 1.0)
    return over(spr, c.done())

def mateo_fix(spr): return thin_mustache(curls(collar(sweater_knit(spr))))

def paper_hat(spr, col=(236, 226, 196), stripe=(176, 40, 46), stripe2=(52, 110, 66), tilt=-10, cx=500, cy=400, s=1.0):
    """cone-shaped paper party hat with stripes, a gold pompom and an elastic string (on any realtoon sprite)"""
    c = Canvas(spr[0].shape[1], spr[0].shape[0]); a = math.radians(tilt)
    def T(x, y): return (cx + (x * math.cos(a) - y * math.sin(a)) * s, cy + (x * math.sin(a) + y * math.cos(a)) * s)
    base_y = -196
    c.stroke([T(-86, base_y + 6), T(-112, -60), T(-104, 60), T(-60, 150)], 1.2 * s, (200, 196, 190))   # elastic
    cone = [T(-90, base_y + 8), T(0, base_y - 230), T(90, base_y + 8), T(0, base_y + 24)]
    c.shape(cone, col, 2.2 * s, smooth=False)
    for k in range(4):   # diagonal stripes
        y0 = base_y - 30 - k * 52
        u0 = (base_y + 8 - y0) / 238
        c.shape([T(-90 * (1 - u0), y0), T(-90 * (1 - u0 - 0.1), y0 - 22), T(90 * (1 - u0 - 0.2), y0 - 50), T(90 * (1 - u0 - 0.1), y0 - 28)], stripe if k % 2 == 0 else stripe2, 0, smooth=False)
    c.shape([T(30, base_y - 180), T(0, base_y - 230), T(16, base_y - 120), T(60, base_y - 30), T(90, base_y + 8)], sh(col, 0.82), 0, smooth=False)   # shaded side
    c.shape(cone, None, 2.2 * s, smooth=False)
    px, py = T(0, base_y - 236); rr = 22 * s
    for j in range(10):
        an = j * 0.63; c.stroke([(px, py), (px + math.cos(an) * rr, py + math.sin(an) * rr)], 3.2 * s, (226, 186, 70))
    c.ell((px - 9 * s, py - 9 * s, px + 9 * s, py + 9 * s), (240, 206, 90), 1.0 * s)
    return over(spr, c.done())

def hold_prop(spr, prop, x, y):
    """paste a prop sprite (rgb, mask) on a character sprite at (x, y) top-left (sprite px)"""
    rgb, m = spr; h, w = m.shape; ph, pw = prop[1].shape
    big = (np.zeros((h, w, 3), np.uint8), np.zeros((h, w), np.float32))
    paste_sprite(big[0], prop, x, y); mm = big[1]
    pm = np.zeros((h, w), np.float32); x0, y0 = int(x), int(y)
    a0, b0, a1, b1 = max(0, x0), max(0, y0), min(w, x0 + pw), min(h, y0 + ph)
    pm[b0:b1, a0:a1] = prop[1][b0 - y0:b1 - y0, a0 - x0:a1 - x0]
    return K.blend(rgb, big[0], pm), np.maximum(m, pm)

# ---------------------------------------------------------------- props
GIFT_RED = (168, 36, 42); RIBBON = (40, 112, 62); TAG = (244, 240, 228)
@functools.lru_cache(maxsize=8)
def gift_box(open_k=0.0, tag="MATEO", hand=False, w=420, h=300, depth=170):
    """a wrapped gift in 3/4 view (rgb, mask) 900 x 900: red paper with little white trees, green ribbon + bow, white tag.
    open_k 0 = wrapped; 1 = paper torn open + lid off (inside: white tissue)"""
    c = Canvas(900, 900); x0, y0 = 450 - w / 2 - depth * 0.3, 860 - h
    dx, dy = depth * 0.62, -depth * 0.42
    front = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    side = [(x0 + w, y0), (x0 + w + dx, y0 + dy), (x0 + w + dx, y0 + h + dy), (x0 + w, y0 + h)]
    top = [(x0, y0), (x0 + dx, y0 + dy), (x0 + w + dx, y0 + dy), (x0 + w, y0)]
    c.shape(front, GIFT_RED, 2.6, smooth=False); c.shape(side, sh(GIFT_RED, 0.7), 2.6, smooth=False)
    if open_k < 0.5:
        c.shape(top, sh(GIFT_RED, 1.12), 2.6, smooth=False)
    else:
        c.shape(top, (60, 30, 30), 2.6, smooth=False)                                                 # dark inside
        inner = [(x0 + 18, y0 - 4), (x0 + dx + 14, y0 + dy + 10), (x0 + w + dx - 18, y0 + dy + 10), (x0 + w - 14, y0 - 4)]
        c.shape(inner, (244, 242, 236), 1.4)                                                          # tissue paper
        for k in range(5): c.stroke([(x0 + 40 + k * 70, y0 - 8), (x0 + 70 + k * 72, y0 + dy + 18)], 1.2, (200, 198, 192))
    # little white tree pattern on the paper
    r = np.random.default_rng(5)
    for j in range(6):
        for i in range(7):
            tx = x0 + 30 + i * 62 + (j % 2) * 30; ty = y0 + 30 + j * 50
            if tx > x0 + w - 20 or ty > y0 + h - 20: continue
            c.shape([(tx, ty - 14), (tx + 10, ty + 6), (tx - 10, ty + 6)], (236, 226, 214), 0, smooth=False)
    for j in range(5):
        for i in range(2):
            tx = x0 + w + 20 + i * 50 + j * 0; ty = y0 + 40 + j * 56 + dy * (0.3 + i * 0.4)
            c.shape([(tx, ty - 12), (tx + 8, ty + 5), (tx - 8, ty + 5)], (200, 186, 176), 0, smooth=False)
    if open_k < 0.5:
        # ribbon: vertical band on the front, across the top, down the side
        rx = x0 + w * 0.5; c.shape([(rx - 22, y0), (rx + 22, y0), (rx + 22, y0 + h), (rx - 22, y0 + h)], RIBBON, 1.8, smooth=False)
        c.shape([(rx - 22, y0), (rx + 22, y0), (rx + 22 + dx, y0 + dy), (rx - 22 + dx, y0 + dy)], sh(RIBBON, 1.15), 1.6, smooth=False)
        my = y0 + h * 0.5
        c.shape([(x0 + w, my - 18), (x0 + w + dx, my - 18 + dy), (x0 + w + dx, my + 18 + dy), (x0 + w, my + 18)], sh(RIBBON, 0.75), 1.6, smooth=False)
        c.shape([(x0 + dx * 0.5 - 4, y0 + dy * 0.5 - 18), (x0 + w + dx * 0.5, y0 + dy * 0.5 - 18), (x0 + w + dx * 0.5, y0 + dy * 0.5 + 18), (x0 + dx * 0.5 - 4, y0 + dy * 0.5 + 18)], sh(RIBBON, 1.1), 1.4, smooth=False)
        # bow on top
        bx, by = rx + dx * 0.5, y0 + dy * 0.5
        for s_ in (-1, 1):
            c.shape([(bx, by), (bx + s_ * 90, by - 70), (bx + s_ * 120, by - 20), (bx + s_ * 70, by + 20)], RIBBON, 2.2)
            c.shape([(bx + s_ * 30, by - 10), (bx + s_ * 80, by - 46), (bx + s_ * 94, by - 22)], sh(RIBBON, 0.7), 0)
            c.shape([(bx, by + 6), (bx + s_ * 40, by + 90), (bx + s_ * 66, by + 80), (bx + s_ * 16, by + 8)], sh(RIBBON, 0.9), 2.0, smooth=False)
        c.ell((bx - 26, by - 22, bx + 26, by + 22), sh(RIBBON, 1.2), 2.0)
        # tag on a string, hanging over the front
        c.stroke([(bx - 10, by + 10), (x0 + 120, y0 + 70)], 1.6, (220, 210, 190))
        tg = [(x0 + 70, y0 + 60), (x0 + 210, y0 + 54), (x0 + 220, y0 + 120), (x0 + 82, y0 + 128)]
        c.shape(tg, TAG, 2.0, smooth=False)
        c.ell((x0 + 112, y0 + 66, x0 + 128, y0 + 82), (170, 160, 150), 1.0)
    else:
        # torn paper curls on the front edge
        for k in range(4):
            px = x0 + 40 + k * 110
            c.shape([(px, y0), (px + 40, y0 - 30 - k * 6), (px + 80, y0 - 10), (px + 60, y0 + 10)], sh(GIFT_RED, 1.08), 1.6)
    rgb, m = c.done()
    if open_k < 0.5 and tag:
        im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
        txt = Image.new("L", (300, 90), 0); ImageDraw.Draw(txt).text((150, 45), tag, font=ImageFont.truetype(F_SANS_B, 34), fill=255, anchor="mm")
        txt = txt.rotate(2.5, resample=Image.BICUBIC)
        im.paste((50, 40, 36), (int(x0 + 145 - 150), int(y0 + 92 - 45)), txt)
        rgb = np.array(im)
    return rgb, m

def candy(n=9, seed=2):
    """tamarind candies: brown balls twisted in clear wrappers with little red writing (no brand)"""
    c = Canvas(700, 400); r = np.random.default_rng(seed)
    for k in range(n):
        x = 120 + (k % 5) * 110 + r.uniform(-20, 20); y = 140 + (k // 5) * 120 + r.uniform(-20, 20); a = r.uniform(-0.6, 0.6)
        ca, sa = math.cos(a), math.sin(a)
        for s in (-1, 1):   # twisted wrapper ends
            ex, ey = x + s * ca * 70, y + s * sa * 70
            c.shape([(x + s * ca * 30 - sa * 14, y + s * sa * 30 + ca * 14), (ex - sa * 30, ey + ca * 30), (ex + sa * 30, ey - ca * 30), (x + s * ca * 30 + sa * 14, y + s * sa * 30 - ca * 14)], (226, 222, 210), 1.2, smooth=False)
        c.ell((x - 36, y - 32, x + 36, y + 32), (128, 74, 40), 1.8)
        c.ell((x - 22, y - 22, x - 4, y - 8), (200, 150, 110), 0)
        c.stroke([(x - 30, y + 30), (x + 30, y + 26)], 1.0, (220, 230, 236))
        c.stroke([(x - 14, y + 2), (x + 14, y - 4)], 3, (190, 40, 40))
    return c.done()

def spare_key():
    """brass spare key with a green plastic tag ring, soil crumbs on it"""
    c = Canvas(700, 400); BR = (204, 164, 76)
    c.ell((60, 120, 240, 280), BR, 2.4); c.ell((120, 175, 180, 225), (60, 50, 40), 1.6)
    c.shape([(232, 180), (560, 180), (560, 214), (520, 214), (512, 240), (492, 214), (470, 244), (450, 214), (420, 236), (400, 214), (232, 222)], BR, 2.2, smooth=False)
    c.stroke([(250, 198), (550, 198)], 1.2, sh(BR, 0.7))
    c.ell((20, 90, 110, 180), None, 5, (60, 140, 80))                            # green ring tag
    c.shape([(0, 150), (60, 120), (80, 200), (20, 230)], (60, 140, 80), 2.0)
    r = np.random.default_rng(4)
    for k in range(40):   # soil
        x = r.uniform(80, 560); y = r.uniform(150, 260) if x < 250 else r.uniform(178, 230); rr = r.uniform(3, 9)
        c.ell((x - rr, y - rr * 0.7, x + rr, y + rr * 0.7), (70 + r.integers(0, 30), 50, 34), 0)
    return c.done()

# ---------------------------------------------------------------- the Gift-Giver
COAT = (104, 106, 110); COAT_D = (74, 76, 80); SCARF = (130, 128, 126); GLOVE_D = (34, 32, 34)
@functools.lru_cache(maxsize=8)
def gift_giver(turn=0.0, hat=True, hands="down"):
    """full-body sprite (rgb, mask) 1000 x 2700, feet at y=2620, centre x=500, seen from behind (turn 0..1 = head turns
    slightly to screen-left: an ear + a shadowed jaw edge, never the face)"""
    c = Canvas(1000, 2700); cx = 500; FEET = 2620
    # legs + shoes (dark trousers below the coat)
    for s in (-1, 1):
        c.shape([(cx + s * 26, 1980), (cx + s * 110, 1980), (cx + s * 96, FEET - 50), (cx + s * 40, FEET - 50)], (38, 38, 44), 2.4, smooth=False)
        c.shape([(cx + s * 34, FEET - 60), (cx + s * 104, FEET - 60), (cx + s * 112, FEET), (cx + s * 24, FEET)], (22, 20, 22), 2.2)
    # long overcoat: narrow, tall, slight A-line, back vent and centre seam, belt tab
    SH_Y = 640; sw = 190
    coat = [(cx - 70, SH_Y - 40), (cx - sw + 20, SH_Y - 10), (cx - sw, SH_Y + 60), (cx - 176, SH_Y + 500), (cx - 186, 1500), (cx - 206, 2020), (cx + 206, 2020), (cx + 186, 1500), (cx + 176, SH_Y + 500), (cx + sw, SH_Y + 60), (cx + sw - 20, SH_Y - 10), (cx + 70, SH_Y - 40)]
    c.shape(coat, COAT, 2.8)
    c.shape([(cx + 60, SH_Y), (cx + sw - 6, SH_Y + 70), (cx + 172, SH_Y + 500), (cx + 182, 1500), (cx + 200, 2010), (cx + 110, 2016), (cx + 100, 1500), (cx + 96, SH_Y + 500)], COAT_D, 0)
    c.stroke([(cx, SH_Y - 30), (cx, 1640)], 2.0, sh(COAT, 0.55))                          # centre back seam
    c.shape([(cx - 4, 1640), (cx + 4, 1640), (cx + 30, 2016), (cx - 6, 2016)], sh(COAT, 0.62), 1.4, smooth=False)   # vent
    c.shape([(cx - 120, 1230), (cx + 120, 1230), (cx + 120, 1276), (cx - 120, 1276)], sh(COAT, 0.86), 2.0, smooth=False)   # belt tab
    for s in (-1, 1): c.ell((cx + s * 100 - 12, 1240, cx + s * 100 + 12, 1264), (40, 40, 44), 1.2)
    for (a_, b_) in (((cx - 150, 900), (cx - 60, 980)), ((cx + 40, 1420), (cx + 140, 1380)), ((cx - 140, 1700), (cx - 60, 1780))):
        c.stroke([a_, b_], 1.4, sh(COAT, 0.6))
    # arms in coat sleeves hanging, dark gloves
    for s in (-1, 1):
        sh_ = (cx + s * (sw - 14), SH_Y + 30)
        el = (cx + s * (sw + 26), SH_Y + 470); wr = (cx + s * (sw + 18), SH_Y + 900) if hands == "down" else (cx + s * (sw - 60), SH_Y + 760)
        for (p, q, w0, w1) in ((sh_, el, 56, 50), (el, wr, 50, 44)):
            dx_, dy_ = q[0] - p[0], q[1] - p[1]; L_ = math.hypot(dx_, dy_); nx, ny = -dy_ / L_, dx_ / L_
            c.shape([(p[0] + nx * w0, p[1] + ny * w0), (q[0] + nx * w1, q[1] + ny * w1), (q[0] - nx * w1, q[1] - ny * w1), (p[0] - nx * w0, p[1] - ny * w0)], COAT if s < 0 else COAT_D, 2.6, smooth=False)
        c.ell((el[0] - 50, el[1] - 50, el[0] + 50, el[1] + 50), COAT if s < 0 else COAT_D, 0)
        c.stroke([(wr[0] - 46, wr[1] - 10), (wr[0] + 46, wr[1] - 10)], 2.0, sh(COAT, 0.5))
        c.shape([(wr[0] - 40, wr[1]), (wr[0] + 40, wr[1]), (wr[0] + 46, wr[1] + 130), (wr[0] + 10, wr[1] + 170), (wr[0] - 34, wr[1] + 140)], GLOVE_D, 2.2)
    # collar + scarf
    c.shape([(cx - 110, SH_Y - 60), (cx + 110, SH_Y - 60), (cx + 150, SH_Y + 20), (cx, SH_Y + 50), (cx - 150, SH_Y + 20)], SCARF, 2.4)
    for k in range(6): c.stroke([(cx - 120 + k * 46, SH_Y - 50), (cx - 110 + k * 46, SH_Y + 30)], 1.2, sh(SCARF, 0.75))
    # head from behind: short dark hair, neck, ears; turn reveals a little of the jaw in shadow
    hx, hy = cx - 18 * turn, SH_Y - 210
    c.shape([(cx - 46, SH_Y - 130), (cx + 46, SH_Y - 130), (cx + 52, SH_Y - 40), (cx - 52, SH_Y - 40)], (176, 150, 132), 2.0, smooth=False)   # nape
    c.shape([(cx - 46, SH_Y - 120), (cx + 46, SH_Y - 120), (cx + 52, SH_Y - 46), (cx - 52, SH_Y - 46)], (120, 100, 90), 0, smooth=False)
    for s in (-1, 1):   # ears
        ex = hx + s * 98 - turn * 20 * s
        c.shape([(ex, hy - 30), (ex + s * 24, hy - 20), (ex + s * 22, hy + 30), (ex, hy + 46)], (164, 138, 122), 2.0)
    if turn > 0.05:   # the jaw edge turning toward screen-left, in deep shadow
        c.shape([(hx - 96, hy + 10), (hx - 110 - 30 * turn, hy + 60), (hx - 90 - 30 * turn, hy + 130), (hx - 40, hy + 150), (hx - 70, hy + 60)], (92, 76, 70), 2.0)
    c.shape([(hx - 100, hy - 60), (hx - 104, hy + 40), (hx - 80, hy + 120), (hx, hy + 146), (hx + 80, hy + 120), (hx + 104, hy + 40), (hx + 100, hy - 60), (hx + 60, hy - 120), (hx, hy - 136), (hx - 60, hy - 120)], (40, 34, 32), 2.6)   # back of the head (hair)
    for k in range(9): c.stroke([(hx - 80 + k * 20, hy - 110 + abs(k - 4) * 6), (hx - 76 + k * 19, hy + 100 - abs(k - 4) * 8)], 1.0, (64, 56, 52))
    c.stroke([(hx - 70, hy - 96), (hx - 20, hy - 116), (hx + 30, hy - 112)], 4, (78, 70, 66))
    rgb, m = c.done()
    if hat: rgb, m = paper_hat((rgb, m), tilt=14, cx=hx + 10, cy=hy + 70, s=0.85)
    return rgb, m

@functools.lru_cache(maxsize=24)
def giver_gap(k=1.0, blow=1.0, gap=560):
    """jump-scare frame 1080 x 1920: the dark door gap, the Gift-Giver stooping into it, face only shadow, paper hat lit,
    gloved fingers curled round the door edge, a party blower unrolling straight at the lens"""
    c = Canvas(1080, 1920)
    _rect(c, 0, 0, 1080, 1920, (8, 10, 16), 0)
    gx0, gx1 = 540 - gap / 2, 540 + gap / 2
    _rect(c, 0, 0, gx0 - 30, 1920, (44, 56, 78), 0)
    _rect(c, gx0 - 50, 0, gx0, 1920, (70, 80, 100), 2.4)                                             # door frame (jamb)
    s = 0.9 + 0.15 * k; cx, cy = 530, 760 + (1 - k) * 90
    hw, hh = 165 * s, 215 * s
    # coat shoulders + scarf filling the gap
    c.shape([(cx - 420 * s, 1940), (cx - 300 * s, cy + hh + 60), (cx - 110 * s, cy + hh - 10), (cx + 110 * s, cy + hh - 10), (cx + 300 * s, cy + hh + 60), (cx + 420 * s, 1940)], COAT_D, 3.0)
    c.shape([(cx - 150 * s, cy + hh - 30), (cx + 150 * s, cy + hh - 30), (cx + 200 * s, cy + hh + 90), (cx, cy + hh + 130), (cx - 200 * s, cy + hh + 90)], sh(SCARF, 0.55), 2.4)
    # the head: a dark oval, no features; only a faint cold rim on the jaw and cheek from the hallway light
    c.ell((cx - hw, cy - hh, cx + hw, cy + hh), (14, 12, 16), 2.6, line=(30, 30, 40))
    c.stroke([(cx - hw * 0.98, cy - hh * 0.2), (cx - hw * 0.86, cy + hh * 0.5), (cx - hw * 0.4, cy + hh * 0.94)], 5, (86, 98, 120))
    c.shape([(cx - hw * 0.72, cy - hh * 0.28), (cx - hw * 0.2, cy - hh * 0.36), (cx - hw * 0.1, cy - hh * 0.2), (cx - hw * 0.6, cy - hh * 0.12)], (30, 30, 38), 0)   # brow plane, barely lit
    c.shape([(cx - hw * 0.8, cy + hh * 0.05), (cx - hw * 0.45, cy + hh * 0.12), (cx - hw * 0.5, cy + hh * 0.42), (cx - hw * 0.82, cy + hh * 0.3)], (28, 28, 36), 0)   # cheekbone
    c.stroke([(cx - hw * 0.05, cy - hh * 0.2), (cx - hw * 0.12, cy + hh * 0.2), (cx - hw * 0.02, cy + hh * 0.26)], 3, (34, 34, 44))   # the line of a nose
    for sx in (-1, 1):   # the barest glint where eyes would be
        c.ell((cx + sx * 58 * s - 5, cy - 30 * s - 3, cx + sx * 58 * s + 5, cy - 30 * s + 3), (120, 126, 140), 0)
    rgb, m = c.done()
    hs = 1.25 * s
    spr = paper_hat((rgb, m), col=(240, 230, 200), tilt=12, cx=cx + 6, cy=cy - hh + 196 * hs + 18, s=hs)
    c2 = Canvas(1080, 1920)
    if blow > 0:   # party blower: striped paper tube from where the mouth should be, unrolling down toward the lens
        mx, my = cx - 4, cy + hh * 0.45
        n = 16; pts = []
        for j in range(n + 1):
            u = j / n * blow
            pts.append((mx - 70 * u, my + 760 * u ** 1.25))
        for j in range(n):
            u0 = j / n * blow; u1 = (j + 1) / n * blow
            w0 = 14 + 150 * u0 ** 1.7; w1 = 14 + 150 * u1 ** 1.7
            (x0, y0), (x1, y1) = pts[j], pts[j + 1]
            col = (196, 40, 46) if j % 2 == 0 else (236, 230, 206)
            c2.shape([(x0 - w0, y0), (x0 + w0, y0), (x1 + w1, y1), (x1 - w1, y1)], col, 2.0, smooth=False)
        if blow < 0.97:
            ex, ey = pts[-1]; rr = 40 + 190 * blow
            c2.ell((ex - rr, ey - rr * 0.55, ex + rr, ey + rr * 0.55), (236, 230, 206), 2.4); c2.ell((ex - rr * 0.55, ey - rr * 0.3, ex + rr * 0.55, ey + rr * 0.3), (196, 40, 46), 1.6)
        c2.shape([(mx - 22, my - 14), (mx + 22, my - 14), (mx + 18, my + 30), (mx - 18, my + 30)], (226, 186, 70), 1.6, smooth=False)   # mouthpiece
    # the door (swung inward) on the right, its edge in the gap, gloved fingers curled round it
    c2.shape([(gx1, -10), (1090, -10), (1090, 1930), (gx1, 1930)], (44, 62, 96), 2.6, smooth=False)
    c2.stroke([(gx1 + 4, -10), (gx1 + 4, 1930)], 5, (90, 110, 140))
    for j in range(4):
        y = 1060 + j * 62; L_ = 130 - abs(j - 1.5) * 20
        c2.shape([(gx1 - 40, y - 24), (gx1 + L_ * 0.7, y - 26), (gx1 + L_, y), (gx1 + L_ * 0.8, y + 26), (gx1 - 40, y + 24)], GLOVE_D, 2.0, line=(84, 88, 100))
    spr = over(spr, c2.done()); rgb = spr[0]
    yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
    pool = np.exp(-(((xx - 520) / 560) ** 2 + ((yy - 900) / 900) ** 2))[..., None]
    return np.clip(rgb.astype(np.float32) * (0.5 + 0.7 * pool), 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- office (1400 x 2400 sets)
FLUO = (236, 240, 232); WALL_O = (168, 170, 158); CARPET_O = (78, 82, 86); PART = (96, 108, 116); DESK = (176, 150, 116)
def _string_lights(c, pts, n, seed=0, r_=9):
    c.stroke(pts, 1.4, (40, 50, 40))
    rr = np.random.default_rng(seed); cols = [(255, 190, 90), (255, 214, 140), (250, 120, 90), (140, 220, 140), (255, 230, 170)]
    p = np.array(pts, float); seg = np.sqrt(((p[1:] - p[:-1]) ** 2).sum(1)); cm = np.concatenate([[0], np.cumsum(seg)])
    out = []
    for k in range(n):
        u = (k + 0.5) / n * cm[-1]; x = np.interp(u, cm, p[:, 0]); y = np.interp(u, cm, p[:, 1]) + 4
        col = cols[int(rr.integers(0, len(cols)))]
        c.ell((x - r_ * 0.7, y, x + r_ * 0.7, y + r_ * 1.6), col, 1.0); out.append((x, y + r_ * 0.8, col))
    return out
def _tinsel(c, x0, y0, x1, y1, sag, col, seed=0):
    r = np.random.default_rng(seed); n = 40
    for k in range(n + 1):
        u = k / n; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u + sag * math.sin(u * math.pi)
        for j in range(4):
            a = r.uniform(0, 6.28); L_ = r.uniform(8, 18)
            c.stroke([(x, y), (x + math.cos(a) * L_, y + math.sin(a) * L_ + 6)], 2.0, sh(col, r.uniform(0.7, 1.25)))
def _glow(img, lights, rad=60, k=1.0):
    h, w = img.shape[:2]; g = np.zeros((h // 4, w // 4, 3), np.float32)
    for (x, y, col) in lights:
        cv2.circle(g, (int(x / 4), int(y / 4)), max(2, int(rad / 8)), tuple(float(v) for v in col), -1)
    g = cv2.GaussianBlur(g, (0, 0), rad / 10); g = cv2.resize(g, (w, h))
    return np.clip(img.astype(np.float32) + g * 0.5 * k, 0, 255).astype(np.uint8)

@functools.lru_cache(maxsize=4)
def build_office_far(night=True):
    """the far half of the open-plan office: ceiling grid with fluorescent panels, tinsel swags, back wall with night windows,
    a row of desks with monitor backs, a copier and a fake tree. Drawn to be seen out of focus behind the partition."""
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 700, (200, 202, 196), 0)                                                      # ceiling tiles
    for x in range(-200, 1600, 170): c.stroke([(x, 0), (700 + (x - 700) * 0.55, 700)], 2.0, (170, 172, 166))
    for y in (120, 300, 520): c.stroke([(0, y), (1400, y)], 2.0, (170, 172, 166))
    for (x, y, w_) in ((150, 160, 260), (620, 160, 260), (1090, 160, 260), (330, 380, 200), (870, 380, 200), (560, 580, 150)):
        c.shape([(x - w_ / 2, y - w_ * 0.22), (x + w_ / 2, y - w_ * 0.22), (x + w_ / 2, y + w_ * 0.22), (x - w_ / 2, y + w_ * 0.22)], FLUO, 1.6, smooth=False)
    _rect(c, 0, 700, 1400, 1500, WALL_O, 0)                                                              # back wall
    for i in range(4):   # night windows with blinds
        x0 = 60 + i * 340
        _rect(c, x0, 780, x0 + 280, 1200, (26, 36, 64) if night else (150, 170, 190), 3.0)
        r = np.random.default_rng(i)
        for k in range(14): cx_, cy_ = x0 + r.uniform(10, 270), 900 + r.uniform(0, 290); c.ell((cx_ - 4, cy_ - 3, cx_ + 4, cy_ + 3), (250, 210, 140), 0)   # city lights
        for y in range(790, 1200, 24): c.stroke([(x0 + 4, y), (x0 + 276, y)], 2.0, (130, 136, 140))
    _rect(c, 0, 1500, 1400, 2400, CARPET_O, 0)
    # far desk row: monitor backs, desk lamps, mugs
    _rect(c, 0, 1330, 1400, 1520, (120, 126, 128), 2.0)                                                  # far partitions
    for x in range(80, 1400, 260):
        _rect(c, x, 1220, x + 150, 1340, (30, 32, 36), 2.0); c.shape([(x + 60, 1340), (x + 90, 1340), (x + 100, 1380), (x + 50, 1380)], (50, 50, 54), 1.4, smooth=False)
    # copier + fake tree at the right
    _rect(c, 1150, 1180, 1360, 1520, (210, 208, 200), 2.4); _rect(c, 1170, 1150, 1340, 1190, (180, 178, 170), 2.0)
    c.shape([(240, 1020), (330, 1500), (150, 1500)], (40, 92, 58), 2.4, smooth=False)
    lights = []
    for k in range(4):
        y = 1080 + k * 100; w_ = 30 + k * 30
        lights += _string_lights(c, [(240 - w_, y + 30), (240, y), (240 + w_, y + 30)], 5, seed=k, r_=7)
    # tinsel swags across the ceiling (muted red, green, gold)
    for k, (col, y0, sag) in enumerate((((150, 50, 56), 470, 110), ((60, 120, 76), 600, 80), ((196, 160, 80), 300, 140))):
        _tinsel(c, -40, y0, 1440, y0 + 20, sag, col, seed=k)
    lights += _string_lights(c, [(0, 1340), (350, 1360), (700, 1335), (1050, 1360), (1400, 1338)], 22, seed=9, r_=8)
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.16)
    rgb = light_pool(rgb, 700, 300, 1100, 900, 0.62, 0.5, (14, 16, 10))
    return _glow(rgb, lights, 50, 1.2)

PART_TOP = 1240
@functools.lru_cache(maxsize=4)
def partition(papers=True):
    """Mateo's cubicle partition (rgb, mask): fabric panel with an aluminium rail, tinsel + warm string lights on top,
    pinned papers, a little calendar, his monitor at the left edge"""
    c = Canvas(1400, 2400)
    _rect(c, -10, PART_TOP, 1410, 2410, PART, 0)
    r = np.random.default_rng(1)
    for k in range(260):   # fabric weave
        x = r.uniform(0, 1400); y = r.uniform(PART_TOP + 30, 2400); c.stroke([(x, y), (x + r.uniform(6, 20), y)], 1.0, sh(PART, r.uniform(0.85, 1.12)))
    _rect(c, -10, PART_TOP - 26, 1410, PART_TOP + 8, (176, 180, 184), 2.0)                               # rail
    for x in (460, 940): c.stroke([(x, PART_TOP + 8), (x, 2400)], 3, sh(PART, 0.75))
    if papers:
        for (x, y, w_, h_, a) in ((560, 1400, 180, 230, -3), (790, 1430, 160, 200, 4), (1060, 1380, 210, 150, -2)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy) for dx, dy in ((0, 0), (w_, 0), (w_, h_), (0, h_))]
            c.shape(pts, (236, 234, 224), 1.6, smooth=False)
            for k in range(6): c.stroke([(pts[0][0] + 16 - sa * (24 + k * 26), pts[0][1] + 24 + k * 26), (pts[0][0] + w_ * 0.8 - sa * (24 + k * 26), pts[0][1] + 24 + k * 26 + sa * w_ * 0.8)], 1.4, (150, 150, 150))
            c.ell((pts[0][0] + w_ / 2 - 8, pts[0][1] + 2, pts[0][0] + w_ / 2 + 8, pts[0][1] + 18), (200, 50, 50), 1.0)
        # small December calendar
        _rect(c, 1090, 1600, 1290, 1800, (236, 234, 224), 1.8); _rect(c, 1090, 1600, 1290, 1640, (170, 40, 46), 1.4)
        for i in range(5):
            for j in range(4): _rect(c, 1104 + i * 36, 1654 + j * 34, 1130 + i * 36, 1678 + j * 34, (210, 208, 198), 0.8)
    _tinsel(c, -20, PART_TOP - 4, 1420, PART_TOP + 4, 26, (150, 50, 56), seed=4)
    lights = _string_lights(c, [(-10, PART_TOP + 4), (350, PART_TOP + 22), (700, PART_TOP + 2), (1050, PART_TOP + 22), (1410, PART_TOP + 4)], 16, seed=3, r_=11)
    rgb, m = c.done()
    rgb = X.enrich_set(rgb, ao=0.14)
    return _glow(rgb, lights, 60, 1.4), m

def giver_behind(img, x, top_y, sc, s_blur=6.0, turn=0.0, tint=(0.95, 0.97, 1.0)):
    """paste the Gift-Giver standing at the next desk (his head top at top_y), out of focus"""
    spr = tint_spr(blur_spr(scale_spr(gift_giver(round(turn, 2)), sc), s_blur), tint)
    return paste_sprite(img, spr, x - spr[1].shape[1] / 2, top_y)

def office_layer(giver=True, giver_x=980, turn=0.0, blur_bg=7.0, blur_giver=5.0, papers=True):
    """far office (blurred) + the Gift-Giver one desk back (blurred) + the partition (sharp-ish)"""
    img = blur(build_office_far(), blur_bg).copy()
    if giver: giver_behind(img, giver_x, 600, 0.62, blur_giver, turn)
    p = partition(papers)
    return comp(img, blur_spr(p, 1.2))

def desk_front(img, y=2040): return comp(img, _desk_front(y))
@functools.lru_cache(maxsize=4)
def _desk_front(y):
    """Mateo's desk edge across the bottom of the frame (laminate top)"""
    c = Canvas(1400, 2400)
    c.shape([(-10, y), (1410, y), (1410, 2410), (-10, 2410)], DESK, 2.4, smooth=False)
    c.shape([(-10, y), (1410, y), (1410, y + 24), (-10, y + 24)], sh(DESK, 1.1), 1.4, smooth=False)
    for k in range(30): c.stroke([(k * 50, y + 40), (k * 50 + 80, 2400)], 1.0, sh(DESK, 0.92))
    return c.done()

# ---------------------------------------------------------------- desk close-up (the gifts)
@functools.lru_cache(maxsize=4)
def build_desk_top(kind="office", giver=False):
    """close-up desk surface (1400 x 2400): blurred partition/office behind, laminate top in perspective, keyboard and mug"""
    if kind == "office":
        bg = blur(office_layer(giver, 1000, 0.25, 7, 4), 6).copy()
    else:   # under the break-room tree (tree skirt, lights, tinsel) - for the last gift
        bg = blur(build_breakroom(), 10).copy()
    c = Canvas(1400, 2400)
    top = (200, 172, 134) if kind == "office" else (150, 40, 44)
    c.shape([(-10, 1350), (1410, 1350), (1410, 2410), (-10, 2410)], top, 2.0, smooth=False)
    if kind == "office":
        for k in range(40): c.stroke([(k * 40 - 200, 1360), (k * 70 - 700, 2400)], 1.0, sh(top, 0.93))
        c.shape([(60, 1440), (480, 1420), (520, 1560), (40, 1590)], (46, 48, 54), 2.2, smooth=False)    # keyboard (left, cut by the frame)
        for i in range(8):
            for j in range(3): c.shape([(80 + i * 50, 1450 + j * 40 - i * 2), (118 + i * 50, 1448 + j * 40 - i * 2), (120 + i * 50, 1480 + j * 40 - i * 2), (80 + i * 50, 1482 + j * 40 - i * 2)], (70, 72, 80), 1.0, smooth=False)
        c.shape([(1130, 1300), (1290, 1300), (1280, 1500), (1140, 1500)], (230, 228, 218), 2.4, smooth=False)   # mug
        c.ell((1130, 1280, 1290, 1320), (110, 70, 40), 2.0); c.shape([(1280, 1340), (1340, 1350), (1340, 1440), (1280, 1450)], None, 6, smooth=True, line=(230, 228, 218, 255))
    else:
        for k in range(30): c.stroke([(k * 60 - 300, 1360), (k * 90 - 900, 2400)], 2.0, sh(top, 0.8))     # tree skirt folds
        c.shape([(-10, 1350), (1410, 1350), (1410, 1390), (-10, 1390)], (236, 232, 222), 1.6, smooth=False)  # white fur trim
    rgb = comp(bg, c.done()); rgb = X.enrich_set(rgb, ao=0.12)
    return light_pool(rgb, 700, 1500, 900, 900, 0.62, 0.55, (20, 14, 4))

def desk_with(item, open_k=0.0, kind="office", item_sc=1.0, giver=False):
    """the gift (or its contents) on the desk close-up"""
    img = build_desk_top(kind, giver).copy()
    gb = gift_box(round(open_k, 1))
    paste_sprite(img, gb, 700 - 450, 1950 - 860)
    if item is not None:
        spr = scale_spr(item, item_sc); h, w = spr[1].shape
        paste_sprite(img, spr, 700 - w / 2 + 20, 1580 - h / 2)
    return img

# ---------------------------------------------------------------- instant photos
def polaroid(inner, w=620, h=760, rot=-4):
    """an instant photo: white frame, image inner (rgb array), soft shadow - returned as (rgb, mask)"""
    pw = w; ph = h; im = np.full((ph, pw, 3), (240, 238, 230), np.uint8)
    iw = pw - 60; ih = int(iw * 1.0)
    im[30:30 + ih, 30:30 + iw] = cv2.resize(inner, (iw, ih), interpolation=cv2.INTER_AREA)
    m = np.ones((ph, pw), np.float32)
    M = cv2.getRotationMatrix2D((pw / 2, ph / 2), rot, 1.0)
    big = (pw + 200, ph + 200); M[0, 2] += 100; M[1, 2] += 100
    rgb = cv2.warpAffine(im, M, big); mm = cv2.warpAffine(m, M, big)
    return rgb, mm

@functools.lru_cache(maxsize=2)
def photo_door():
    """inside of Tuesday's photo: Mateo's blue apartment door 3F at night, shot from down the hallway with a flash"""
    img = build_hallway(False, pot=True)
    img = cv2.resize(img[500:1900, 0:1400], (800, 800))
    img = np.clip(img.astype(np.float32) * 1.25 + 10, 0, 255).astype(np.uint8)   # flash
    yy, xx = np.mgrid[0:800, 0:800].astype(np.float32); v = np.exp(-(((xx - 400) / 420) ** 2 + ((yy - 400) / 420) ** 2))[..., None]
    return np.clip(img * (0.35 + 0.75 * v), 0, 255).astype(np.uint8)

@functools.lru_cache(maxsize=2)
def photo_asleep():
    """inside of Wednesday's photo: Mateo asleep on his side under a blue blanket, seen from the foot of the bed, flash"""
    c = Canvas(800, 800)
    _rect(c, 0, 0, 800, 800, (36, 44, 64), 0)
    _rect(c, 0, 0, 800, 330, (52, 62, 86), 0)                                                    # wall
    _rect(c, 520, 60, 700, 260, (20, 26, 40), 2.0)                                               # dark window
    c.shape([(30, 300), (770, 300), (790, 380), (10, 380)], (90, 70, 56), 2.4, smooth=False)     # headboard
    c.shape([(60, 330), (380, 310), (420, 420), (90, 440)], (226, 228, 236), 2.2)                # pillow
    rgb, m = c.done()
    head = mateo_fix(R.person(MATEO, "idle", "closed", "closed", (0.0, 0.0), "neutral"))
    head = scale_spr(head, 0.6)
    hr = cv2.rotate(head[0], cv2.ROTATE_90_COUNTERCLOCKWISE); hm = cv2.rotate(head[1], cv2.ROTATE_90_COUNTERCLOCKWISE)
    paste_sprite(rgb, (hr, hm), -20, 70)
    c2 = Canvas(800, 800)   # blanket over him, pulled up to the shoulder
    c2.shape([(300, 470), (330, 250), (460, 200), (640, 215), (810, 260), (810, 820), (0, 820), (0, 600), (220, 560)], (70, 100, 160), 2.6)
    for k in range(5): c2.stroke([(200 + k * 110, 400 + k * 6), (150 + k * 130, 800)], 1.6, (50, 74, 124))
    rgb = comp(rgb, c2.done())
    rgb = np.clip(rgb.astype(np.float32) * 1.3 + 12, 0, 255).astype(np.uint8)
    yy, xx = np.mgrid[0:800, 0:800].astype(np.float32); v = np.exp(-(((xx - 330) / 380) ** 2 + ((yy - 420) / 380) ** 2))[..., None]
    return np.clip(rgb * (0.3 + 0.8 * v), 0, 255).astype(np.uint8)

def tag_close(text="Mateo"):
    """close-up of the last gift's tag: his own handwriting (loopy M), on the red paper"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = GIFT_RED
    c = Canvas(1400, 2400)
    r = np.random.default_rng(7)
    for j in range(12):
        for i in range(8):
            tx = 60 + i * 180 + (j % 2) * 90; ty = 80 + j * 200
            c.shape([(tx, ty - 40), (tx + 30, ty + 18), (tx - 30, ty + 18)], (232, 220, 206), 0, smooth=False)
    c.shape([(240, 820), (1180, 780), (1220, 1360), (270, 1420)], TAG, 3.0, smooth=False)
    c.ell((330, 880, 400, 950), (190, 180, 170), 2.0); c.stroke([(365, 915), (120, 600), (60, 200)], 4, (226, 216, 196))
    # handwriting: a loopy capital M drawn by hand, the rest in a script face
    ink = (34, 32, 52)
    M_ = [(470, 1220), (500, 1060), (520, 960), (500, 930), (470, 960), (520, 1000), (560, 1090), (600, 1000), (640, 950), (650, 1060), (660, 1200)]
    c.stroke(M_, 9, ink)
    c.ell((468, 916, 520, 968), None, 6, ink)    # the loop at the top of the M
    rgb, _ = c.done(); img = comp(img, (rgb, _))
    im = Image.fromarray(img); txt = Image.new("L", (900, 400), 0)
    ImageDraw.Draw(txt).text((20, 200), text[1:], font=ImageFont.truetype(F_HAND, 230), fill=255, anchor="lm")
    txt = txt.rotate(4, resample=Image.BICUBIC); im.paste(ink, (650, 920), txt)
    img = X.enrich_set(np.array(im), ao=0.1)
    return light_pool(img, 700, 1100, 800, 900, 0.55, 0.6, (24, 14, 4))

def card_close():
    """the card from the last gift: a cream card with a holly sprig, the message in the same hand"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = (60, 40, 40)
    c = Canvas(1400, 2400)
    c.shape([(160, 560), (1260, 520), (1300, 1900), (180, 1940)], (240, 234, 216), 3.0, smooth=False)
    c.shape([(200, 600), (1220, 564), (1256, 1856), (220, 1896)], None, 2.0, smooth=False, line=(190, 60, 60, 255))
    for k, (x, y) in enumerate(((330, 700), (400, 680), (365, 760))):   # holly
        c.shape([(x - 60, y), (x - 30, y - 30), (x, y - 10), (x + 30, y - 30), (x + 60, y), (x + 30, y + 26), (x, y + 10), (x - 30, y + 26)], (50, 110, 64), 1.6, smooth=False)
    for (x, y) in ((360, 720), (384, 738), (346, 744)): c.ell((x - 14, y - 14, x + 14, y + 14), (190, 40, 46), 1.2)
    rgb, m = c.done(); img = comp(img, (rgb, m))
    im = Image.fromarray(img); f = ImageFont.truetype(F_HAND, 128)
    txt = Image.new("L", (1200, 900), 0); d = ImageDraw.Draw(txt)
    d.text((600, 250), "Merry Christmas.", font=f, fill=255, anchor="mm"); d.text((600, 520), "I'm already home.", font=f, fill=255, anchor="mm")
    txt = txt.rotate(-1.6, resample=Image.BICUBIC); im.paste((34, 32, 52), (100, 830), txt)
    img = X.enrich_set(np.array(im), ao=0.1)
    return light_pool(img, 700, 1200, 800, 1000, 0.5, 0.65, (24, 16, 6))

def santa_hat_bowl():
    """Joanne's Santa hat used as the draw bowl, full of folded paper slips (prop, rgb+mask) 600 x 420"""
    c = Canvas(600, 420)
    c.shape([(40, 200), (560, 200), (520, 400), (80, 400)], (180, 30, 36), 2.4)
    for k in range(14):
        x = 90 + (k % 7) * 64; y = 150 + (k // 7) * 40
        c.shape([(x, y), (x + 60, y - 8), (x + 64, y + 30), (x + 4, y + 36)], (240, 238, 230), 1.4, smooth=False)
        c.stroke([(x + 4, y + 14), (x + 60, y + 8)], 1.0, (180, 178, 170))
    c.shape([(20, 190), (580, 190), (586, 250), (14, 250)], (240, 236, 228), 2.2)
    r = np.random.default_rng(1)
    for k in range(60): x, y = r.uniform(24, 576), r.uniform(196, 246); c.ell((x - 6, y - 6, x + 6, y + 6), (226, 222, 214), 0)
    return c.done()

def clipboard():
    c = Canvas(420, 560)
    c.shape([(20, 30), (400, 30), (400, 550), (20, 550)], (150, 112, 70), 2.4, smooth=False)
    c.shape([(50, 70), (370, 70), (370, 530), (50, 530)], (240, 238, 230), 1.6, smooth=False)
    c.shape([(150, 10), (270, 10), (280, 60), (140, 60)], (170, 172, 178), 2.0, smooth=False)
    for k in range(16): c.stroke([(80, 110 + k * 26), (300 - (k * 37) % 120, 110 + k * 26)], 2.0, (90, 90, 110))
    return c.done()

def phone_prop():
    c = Canvas(160, 300); c.shape([(10, 10), (150, 10), (150, 290), (10, 290)], (24, 24, 28), 2.2, smooth=False)
    c.shape([(20, 26), (140, 26), (140, 274), (20, 274)], (90, 110, 140), 1.0, smooth=False); return c.done()

# ---------------------------------------------------------------- break room (party)
DOOR_E = 1330   # x of the break-room doorway's right-hand jamb (Grim peeks round it from the dark hallway)
@functools.lru_cache(maxsize=2)
def build_breakroom():
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (184, 170, 144), 0)                                               # warm beige wall
    _rect(c, 0, 0, 1400, 320, (206, 204, 196), 0)                                                # ceiling
    c.shape([(380, 120), (1020, 120), (1020, 220), (380, 220)], FLUO, 2.0, smooth=False)
    _rect(c, 0, 1820, 1400, 2400, (120, 100, 86), 0)                                             # floor
    for x in range(0, 1400, 140): c.stroke([(x, 1820), (x - 80, 2400)], 1.4, (100, 84, 72))
    # counter + upper cabinets + coffee maker at the left
    _rect(c, 0, 420, 520, 760, (150, 120, 90), 2.4)
    for x in (0, 260): _rect(c, x + 20, 440, x + 240, 740, (166, 134, 100), 1.6); c.ell((x + 216, 580, x + 230, 600), (200, 190, 170), 1.0)
    _rect(c, 0, 1300, 560, 1820, (140, 110, 84), 2.4); _rect(c, -10, 1270, 580, 1310, (210, 206, 196), 2.0)
    _rect(c, 80, 1080, 240, 1270, (40, 40, 44), 2.2); c.shape([(110, 1180), (210, 1180), (200, 1260), (120, 1260)], (200, 210, 220), 1.4, smooth=False)
    _rect(c, 330, 1180, 400, 1270, (230, 228, 220), 1.6)
    # fridge with flyers
    _rect(c, 560, 700, 820, 1820, (222, 222, 216), 2.6); c.stroke([(560, 1120), (820, 1120)], 2.0, (160, 160, 156))
    for (x, y, col) in ((600, 780, (240, 220, 120)), (700, 840, (236, 236, 230)), (620, 960, (200, 230, 240))): _rect(c, x, y, x + 90, y + 110, col, 1.2)
    # the break-room door at the right: frame + dark hallway beyond
    _rect(c, 1150, 640, DOOR_E, 1820, (40, 40, 46), 0)
    _rect(c, 1124, 610, 1150, 1820, (230, 226, 216), 2.0); _rect(c, DOOR_E, 610, DOOR_E + 26, 1820, (230, 226, 216), 2.0)
    _rect(c, 1124, 600, DOOR_E + 26, 640, (230, 226, 216), 2.0)
    c.shape([(1150, 1820), (DOOR_E, 1820), (DOOR_E, 1700), (1150, 1760)], (56, 54, 58), 0, smooth=False)
    # tinsel + string lights + paper snowflakes on the wall
    _tinsel(c, -20, 360, 1420, 380, 60, (150, 50, 56), seed=7); _tinsel(c, -20, 400, 1420, 420, 40, (60, 120, 76), seed=8)
    lights = _string_lights(c, [(-10, 330), (350, 400), (700, 340), (1050, 400), (1410, 330)], 20, seed=5, r_=10)
    for (x, y) in ((900, 820), (1020, 1000), (880, 1160)):
        for j in range(6): a = j * 1.047; c.stroke([(x, y), (x + math.cos(a) * 40, y + math.sin(a) * 40)], 3, (240, 240, 236))
    # the little office tree on a side table, gifts under it
    _rect(c, 820, 1560, 1100, 1600, (130, 96, 66), 2.0); c.shape([(860, 1600), (880, 1820), (900, 1820), (900, 1600)], (110, 80, 54), 1.6, smooth=False)
    c.shape([(1050, 1600), (1070, 1820), (1090, 1820), (1090, 1600)], (110, 80, 54), 1.6, smooth=False)
    for k in range(4):
        y = 1200 + k * 90; w_ = 50 + k * 34
        c.shape([(960, y - 70), (960 + w_, y + 30), (960 - w_, y + 30)], (40, 96 + k * 6, 60), 2.0, smooth=False)
    lights += _string_lights(c, [(895, 1250), (1025, 1300), (885, 1400), (1065, 1470), (865, 1540)], 12, seed=6, r_=7)
    c.shape([(945, 1100), (960, 1070), (975, 1100), (1005, 1105), (980, 1125), (987, 1155), (960, 1138), (933, 1155), (940, 1125), (915, 1105)], (230, 190, 70), 1.6, smooth=False)
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.16)
    rgb = light_pool(rgb, 700, 600, 1000, 1100, 0.62, 0.5, (28, 18, 4))
    return _glow(rgb, lights, 60, 1.3)

# ---------------------------------------------------------------- apartment hallway (dim blue)
DOOR3 = (470, 930, 640, 2080)
@functools.lru_cache(maxsize=40)
def build_hallway(lit_light=True, pot=True, open_k=0.0, bolt=0.0, packed=False):
    """flat elevation of Mateo's building hallway at night: blue door 3F, brass number, peephole, the pothos in a terracotta pot
    at the left of the door (spare key under it), doormat, a dim wall sconce. open_k swings the door inward onto black."""
    c = Canvas(1400, 2400)
    WALLB = (70, 84, 108)
    _rect(c, 0, 0, 1400, 2400, WALLB, 0)
    for k in range(48): c.stroke([(k * 30, 0), (k * 30, 1600)], 1.0, sh(WALLB, 0.94 if k % 2 else 1.04))
    _rect(c, 0, 1600, 1400, 2080, sh(WALLB, 0.8), 0); c.shape([(0, 1590), (1400, 1590), (1400, 1612), (0, 1612)], sh(WALLB, 0.6), 1.4, smooth=False)
    _rect(c, 0, 2080, 1400, 2400, (60, 58, 70), 0)
    for x in range(0, 1400, 100): c.stroke([(x, 2090), (x + 40, 2400)], 1.2, (50, 48, 60))
    x0, x1, y0, y1 = DOOR3
    _rect(c, x0 - 40, y0 - 40, x1 + 40, y1, (54, 62, 80), 2.4)                                    # frame
    if open_k <= 0:
        _rect(c, x0, y0, x1, y1, (46, 74, 128), 2.6)
        for (ya, yb) in ((y0 + 70, y0 + 560), (y0 + 640, y1 - 70)): _rect(c, x0 + 50, ya, x1 - 50, yb, (40, 66, 116), 1.6)
        c.ell((x1 - 70, 1440, x1 - 36, 1474), (200, 170, 90), 1.8); _rect(c, x1 - 74, 1360, x1 - 34, 1400, (190, 160, 84), 1.4)   # knob + deadbolt
        c.ell((688, 1110, 712, 1134), (30, 30, 36), 1.4)
        _rect(c, 640, 1180, 760, 1250, (196, 166, 84), 1.6)
    else:
        _rect(c, x0, y0, x1, y1, (6, 8, 12), 0)                                                    # black inside
        w = (x1 - x0) * (1 - open_k)
        c.shape([(x1 - w, y0 - 6), (x1, y0), (x1, y1), (x1 - w, y1 + 6)], (40, 66, 116), 2.6, smooth=False)
        c.stroke([(x1 - w, y0 - 6), (x1 - w, y1 + 6)], 4, (80, 110, 160))
    c.shape([(440, 2100), (960, 2100), (990, 2190), (410, 2190)], (90, 70, 60), 1.8, smooth=False)   # doormat
    if pot:   # terracotta pot + pothos at the left of the door
        px = 260
        c.shape([(px - 130, 1820), (px + 130, 1820), (px + 100, 2110), (px - 100, 2110)], (176, 92, 58), 2.4, smooth=False)
        c.shape([(px - 146, 1790), (px + 146, 1790), (px + 140, 1850), (px - 140, 1850)], (192, 104, 66), 2.2, smooth=False)
        c.ell((px - 132, 1786, px + 132, 1814), (58, 40, 28) if not packed else (66, 46, 32), 1.4)
        r = np.random.default_rng(2)
        for k in range(22):   # pothos leaves: hearts on trailing vines
            a = r.uniform(-2.6, -0.5); d = r.uniform(60, 260); x = px + math.cos(a) * d * 1.1; y = 1790 + math.sin(a) * d * 0.9
            sz = r.uniform(28, 44); g = (56 + r.integers(0, 40), 120 + r.integers(0, 40), 60)
            c.shape([(x, y + sz), (x - sz, y - sz * 0.2), (x - sz * 0.5, y - sz * 0.8), (x, y - sz * 0.4), (x + sz * 0.5, y - sz * 0.8), (x + sz, y - sz * 0.2)], g, 1.4)
        for k in range(5):   # vines trailing down over the pot
            vx = px - 120 + k * 60; c.stroke([(vx, 1800), (vx - 20, 1900), (vx + 10, 2000), (vx - 10, 2060)], 3, (60, 110, 60))
            c.shape([(vx - 10, 2060), (vx - 34, 2040), (vx - 20, 2024), (vx - 8, 2036), (vx + 6, 2024), (vx + 16, 2040)], (70, 130, 70), 1.2)
    # sconce
    c.shape([(1060, 900), (1160, 900), (1180, 1010), (1040, 1010)], (220, 210, 170), 2.0, smooth=False); c.stroke([(1110, 1010), (1110, 1050)], 6, (40, 40, 50))
    rgb, _ = c.done()
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    if open_k <= 0: d.text((700, 1215), "3F", font=ImageFont.truetype(F_SANS_B, 52), fill=(70, 50, 20), anchor="mm")
    rgb = X.enrich_set(np.array(im), ao=0.2)
    rgb = light_pool(rgb, 1110, 980, 760, 1100, 0.45, 0.65, (40, 30, 6))
    return rgb

def pot_close(packed=True):
    """close-up into the pot: the soil packed back down, smooth and neat, four finger-press dimples"""
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (58, 70, 92), 0)
    c.ell((60, 900, 1340, 1500), (192, 104, 66), 3.0)                                            # pot rim
    c.ell((140, 960, 1260, 1440), (60, 42, 30), 2.4)                                             # soil
    r = np.random.default_rng(3)
    if packed:
        for k in range(10): c.stroke([(260 + k * 90, 1100 + (k % 3) * 40), (330 + k * 90, 1300 - (k % 2) * 30)], 2.0, (74, 54, 40))   # smoothed swipe marks
        for j in range(4): x, y = 560 + j * 80, 1150 + abs(j - 1.5) * 26; c.ell((x - 30, y - 22, x + 30, y + 22), (46, 32, 24), 1.4, line=(80, 60, 44))   # finger dimples
    else:
        for k in range(200): x, y = r.uniform(200, 1200), r.uniform(1000, 1400); c.ell((x - 6, y - 4, x + 6, y + 4), (70 + r.integers(0, 20), 50, 36), 0)
    for k in range(10):   # leaves around the edge
        a = r.uniform(-3.1, 0.0); x = 700 + math.cos(a) * 640; y = 1200 + math.sin(a) * 340 - 60; sz = r.uniform(80, 120)
        c.shape([(x, y + sz), (x - sz, y - sz * 0.2), (x - sz * 0.5, y - sz * 0.8), (x, y - sz * 0.4), (x + sz * 0.5, y - sz * 0.8), (x + sz, y - sz * 0.2)], (60, 128, 66), 2.0)
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.16)
    return light_pool(rgb, 700, 1150, 700, 600, 0.4, 0.8, (30, 26, 18))

@functools.lru_cache(maxsize=12)
def bolt_close(bolt=0.0):
    """close-up of the gap between the door edge and the frame: the deadbolt slides back (from the inside). bolt 0 = locked, 1 = open"""
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (54, 62, 80), 0)                                                  # frame
    _rect(c, 660, 0, 1400, 2400, (46, 74, 128), 2.6)                                             # door face
    _rect(c, 640, 0, 664, 2400, (8, 10, 14), 0)                                                  # gap
    _rect(c, 560, 1060, 640, 1340, (170, 150, 90), 2.0)                                          # strike plate
    c.ell((584, 1170, 616, 1230), (30, 30, 34), 0)
    bx = 600 + 80 * bolt
    _rect(c, bx - 60, 1166, 664 if bolt < 0.98 else bx + 10, 1234, (210, 182, 100), 2.0)          # the bolt across the gap
    _rect(c, 900, 1120, 1020, 1280, (190, 160, 84), 2.4); c.ell((930, 1170, 990, 1230), (150, 124, 60), 1.6)   # cylinder outside
    c.stroke([(960, 1180), (960, 1220)], 6, (40, 34, 24))
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.18)
    return light_pool(rgb, 900, 1100, 700, 900, 0.45, 0.6, (20, 18, 10))

# ---------------------------------------------------------------- building exterior (night, light on)
@functools.lru_cache(maxsize=2)
def build_exterior(figure=True):
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (16, 22, 40), 0)
    BR = (90, 58, 52)
    _rect(c, 100, 300, 1300, 2400, BR, 2.4)
    r = np.random.default_rng(5)
    for y in range(310, 2400, 30):
        off = 0 if (y // 30) % 2 else 40
        for x in range(100 + off, 1300, 80): c.stroke([(x, y), (x, y + 30)], 1.0, sh(BR, 0.8))
        c.stroke([(100, y), (1300, y)], 1.0, sh(BR, 0.8))
    WINS = []
    for fl, y in enumerate((460, 900, 1340, 1780)):
        for i, x in enumerate((220, 560, 900)):
            WINS.append((fl, i, x, y))
    for (fl, i, x, y) in WINS:
        lit = (fl == 1 and i == 1)
        _rect(c, x - 10, y - 10, x + 290, y + 330, (170, 160, 150), 2.0)
        _rect(c, x, y, x + 280, y + 320, (255, 214, 140) if lit else (24, 30, 50), 2.0)
        if not lit and (fl, i) in ((2, 0), (0, 2)):   # neighbours' windows with string lights
            for k in range(8): c.ell((x + 20 + k * 34, y + 20 + (k % 2) * 8, x + 30 + k * 34, y + 34 + (k % 2) * 8), (255, 180, 90) if k % 2 else (140, 220, 140), 0)
        c.stroke([(x + 140, y), (x + 140, y + 320)], 3, (170, 160, 150)); c.stroke([(x, y + 160), (x + 280, y + 160)], 3, (170, 160, 150))
    lx, ly = 560, 900
    if figure:   # a tall shape in a paper hat, standing back from the glass (half hidden by the window bar)
        c.shape([(lx + 190, ly + 320), (lx + 196, ly + 150), (lx + 210, ly + 110), (lx + 236, ly + 104), (lx + 250, ly + 150), (lx + 256, ly + 320)], (58, 44, 40), 0)
        c.ell((lx + 204, ly + 54, lx + 242, ly + 106), (58, 44, 40), 0)
        c.shape([(lx + 208, ly + 62), (lx + 224, ly + 2), (lx + 240, ly + 62)], (70, 52, 44), 0, smooth=False)
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.1)
    yy, xx = np.mgrid[0:2400, 0:1400].astype(np.float32)
    glow = np.exp(-(((xx - lx - 140) / 300) ** 2 + ((yy - ly - 160) / 300) ** 2))[..., None]
    out = rgb.astype(np.float32) * 0.85 + glow * np.array([90, 60, 20], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- motel
@functools.lru_cache(maxsize=2)
def build_motel_room():
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (120, 104, 84), 0)
    for k in range(30): c.stroke([(k * 48, 0), (k * 48, 1700)], 2.0, (108, 92, 74))
    _rect(c, 760, 500, 1300, 1300, (160, 76, 40), 2.4)                                           # curtain lit orange from outside
    for k in range(9): c.stroke([(780 + k * 60, 510), (780 + k * 60 + 10, 1290)], 3, (130, 58, 30))
    c.shape([(1010, 500), (1040, 500), (1040, 1300), (1010, 1300)], (255, 170, 80), 0, smooth=False)   # gap in the curtains
    _rect(c, 0, 1500, 1400, 2400, (90, 60, 50), 0)
    c.shape([(-10, 1640), (1410, 1600), (1410, 2410), (-10, 2410)], (110, 70, 90), 2.4, smooth=False)   # bedspread
    for k in range(12): c.stroke([(k * 130, 1650), (k * 130 - 60, 2400)], 3, (130, 90, 110))
    _rect(c, 80, 1200, 340, 1600, (90, 64, 44), 2.2); c.shape([(150, 900), (270, 900), (300, 1100), (120, 1100)], (230, 200, 140), 2.0, smooth=False)
    c.stroke([(210, 1100), (210, 1200)], 6, (60, 50, 40))
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.18)
    rgb = light_pool(rgb, 210, 1000, 600, 700, 0.5, 0.6, (50, 34, 8))
    return rgb

@functools.lru_cache(maxsize=2)
def build_motel_walk():
    """motel second-floor walkway at night (seen low, from the doormat): concrete, railing, a row of doors receding, sodium light"""
    c = Canvas(1400, 2400)
    _rect(c, 0, 0, 1400, 2400, (14, 16, 28), 0)
    c.shape([(0, 1350), (1400, 1350), (1400, 2410), (0, 2410)], (110, 100, 90), 0, smooth=False)       # walkway floor
    for k in range(9): c.stroke([(700 + (k - 4) * 60, 1350), (700 + (k - 4) * 400, 2400)], 1.4, (90, 82, 74))
    c.shape([(0, 300), (900, 900), (900, 1350), (0, 1350)], (150, 126, 100), 0, smooth=False)          # wall with doors (left)
    for (a, b) in ((0.05, 0.25), (0.42, 0.55), (0.66, 0.74)):
        xa, xb = a * 900, b * 900; ya, yb = 300 + 600 * a + 160 * (1 - a), 300 + 600 * b + 160 * (1 - b)
        c.shape([(xa, ya), (xb, yb), (xb, 1350), (xa, 1350)], (100, 60, 44), 1.6, smooth=False)
    c.shape([(1400, 700), (900, 1000), (900, 1060), (1400, 800)], (190, 190, 186), 1.6, smooth=False)    # railing
    for k in range(10): c.stroke([(1400 - k * 55, 760 - k * 0), (1400 - k * 55, 1350)], 2.4, (170, 170, 166))
    c.ell((780, 860, 860, 900), (255, 190, 100), 1.4)                                                    # sodium lamp
    rgb, _ = c.done(); rgb = X.enrich_set(rgb, ao=0.12)
    return light_pool(rgb, 820, 1000, 700, 1000, 0.35, 0.9, (60, 34, 0))

# ---------------------------------------------------------------- Grim (channel mascot, owner art; scaled + darkened only)
@functools.lru_cache(maxsize=4)
def grim_sprite(name="grim-peek-edge.png", h=220, tint=(0.62, 0.52, 0.5)):
    im = Image.open(f"../shared/mascot/{name}").convert("RGBA"); w = int(im.width * h / im.height)
    a = np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    rgb = np.clip(a[..., :3] * np.array(tint, np.float32), 0, 255).astype(np.uint8); m = a[..., 3] / 255
    return rgb, m

def chair_hat():
    """an empty office chair, a paper party hat folded flat on the seat (prop 700 x 1000)"""
    c = Canvas(700, 1000); CH = (40, 42, 48)
    c.shape([(150, 60), (550, 60), (570, 520), (130, 520)], CH, 2.6)                                  # chair back
    for k in range(6): c.stroke([(180, 120 + k * 66), (520, 120 + k * 66)], 1.2, (60, 62, 70))
    c.shape([(90, 560), (610, 560), (640, 680), (60, 680)], sh(CH, 1.15), 2.6)                        # seat
    c.shape([(330, 680), (370, 680), (370, 900), (330, 900)], (110, 112, 118), 2.0, smooth=False)
    for s_ in (-1, 0, 1): c.stroke([(350, 900), (350 + s_ * 220, 960)], 10, (90, 92, 98))
    # the folded hat: a flat paper fan shape with stripes, the elastic tucked neatly under it
    c.shape([(250, 610), (470, 590), (430, 650), (270, 660)], (236, 226, 196), 2.0, smooth=False)
    for k in range(3): c.shape([(280 + k * 60, 608 - k * 4), (306 + k * 60, 606 - k * 4), (294 + k * 56, 656), (268 + k * 56, 658)], (176, 40, 46) if k % 2 == 0 else (52, 110, 66), 0, smooth=False)
    c.ell((452, 584, 484, 610), (226, 186, 70), 1.2)
    return c.done()
