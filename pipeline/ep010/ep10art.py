"""Ep 10 - THE LAST WALK-IN: cast, sets, the client and the Tress (official realtoon style, vertical Short, CANDLEGRIM).
Palette: small night salon, pink neon glow from the front window, teal tile, warm mirror bulbs, a dark street outside.

NEW CREATURE (copy into shared/entities.py later): the Tress
  tress(rise, arms, blades, dressed, seed) - a tall figure made of swept hair clippings of every colour (black, brown, blonde,
        auburn, gray, white, dyed pink/teal/violet) packed into a human shape that flares into a puddle of hair on the floor
        (no legs). rise 0 = just a swept pile in the corner, 0.5 = sitting up, 1 = standing. Long scissor-blade fingers slide
        out of its hands (blades 0..1). dressed=True: it wears the stylist's black apron and gold hoops (the twist).
  drift(fr, x0, y0, x1, y1, t) - loose strands drifting up off it like smoke (draw every frame over its screen box).
  It moves by sliding across the tile like hair pulled down a drain (translate + slight stretch, a trail of strands behind)."""
import math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, lowbody as LB
from rt2 import Canvas, spline, sh, SS, INK

ST, HC = R.SKIN_TONES, R.HAIR_COLORS
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_NEON = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-BoldItalic.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Rosalind, 54: deep brown skin, soft-curvy build, salt-and-pepper locs tied up, gold hoops, black stylist apron over a burgundy top
ROS = R.Look(female=True, skin=ST["deep_brown"], hair=(58, 52, 52), hair_style="locs_up", hair_streak=(150, 146, 142), top=(118, 34, 48),
             top_style="tshirt", build="curvy", age=54, iris=(40, 28, 22), lips=(132, 64, 66), earrings=(222, 176, 60), apron=(30, 30, 34))
ROS_LEGS = LB.Legs((34, 34, 40), (30, 26, 24), "pants", shoe_kind="flat")
# the next stylist in the loop photo: young man, fair skin, blond fade, teal top
NEXT = R.Look(female=False, skin=ST["fair"], hair=HC["blonde"], hair_style="short", top=(50, 120, 120), top_style="tshirt", build="athletic", age=27, iris=(70, 110, 140))

SW, SH = 1400, 2400
TEAL, TEAL_D, CREAM = (62, 146, 142), (38, 100, 100), (214, 214, 196)
PLASTER = (150, 112, 124); NEON = (255, 70, 170); BULB = (255, 228, 172); NIGHT = (14, 18, 34)
CAPE = (26, 24, 30); CL_SKIN = ST["olive"]; CL_HAIR = (16, 14, 18)

def rect(c, x0, y0, x1, y1, col, lw=2.0, line=INK): c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, lw, smooth=False, line=line)
def mixc(a, b, u): u = min(1, max(0, u)); return tuple(int(x + (y - x) * u) for x, y in zip(a, b))
def comp(dst, rgb, a, x, y, alpha=1.0):
    """alpha-paste rgb/a at integer (x, y) into dst (clipped)"""
    h, w = a.shape; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return dst
    m = a[y0 - y:y1 - y, x0 - x:x1 - x, None] * alpha
    dst[y0:y1, x0:x1] = (dst[y0:y1, x0:x1] * (1 - m) + rgb[y0 - y:y1 - y, x0 - x:x1 - x] * m).astype(np.uint8)
    return dst
def scale_spr(rgb, a, s):
    w, h = max(1, int(a.shape[1] * s)), max(1, int(a.shape[0] * s))
    return cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA), cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
def glow(rgb, mask, col, rad, k):
    """add a soft coloured light from a 0..1 mask"""
    g = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), rad)[..., None] * np.array(col, np.float32) * k
    return np.clip(rgb.astype(np.float32) + g, 0, 255).astype(np.uint8)
def light_pool(rgb, cx, cy, rx, ry, col, k=1.0):
    h, w = rgb.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))[..., None] * np.array(col, np.float32) * k
    return np.clip(rgb.astype(np.float32) + g, 0, 255).astype(np.uint8)

def checker_floor(c, y0, y1, vp, w, cols=(TEAL, CREAM), n=12):
    """teal + cream checkerboard tile in perspective (rows get taller toward the camera)"""
    rows = []; z = 1.0
    ys = [y0]
    while ys[-1] < y1: ys.append(ys[-1] + 14 * z); z *= 1.32
    xs = np.linspace(-w * 1.5, w * 2.5, n * 2 + 1)
    for i in range(len(ys) - 1):
        ya, yb = ys[i], min(y1 + 40, ys[i + 1])
        ka, kb = (ya - vp[1]) / (y1 - vp[1]), (yb - vp[1]) / (y1 - vp[1])
        for j in range(len(xs) - 1):
            xa0, xa1 = vp[0] + (xs[j] - vp[0]) * ka, vp[0] + (xs[j + 1] - vp[0]) * ka
            xb0, xb1 = vp[0] + (xs[j] - vp[0]) * kb, vp[0] + (xs[j + 1] - vp[0]) * kb
            c.shape([(xa0, ya), (xa1, ya), (xb1, yb), (xb0, yb)], cols[(i + j) % 2], 1.0, smooth=False, line=(40, 60, 60))
def tile_wall(c, x0, y0, x1, y1, col=TEAL, s=58):
    rect(c, x0, y0, x1, y1, col, 0)
    for x in np.arange(x0, x1, s): c.stroke([(x, y0), (x, y1)], 1.0, (196, 214, 206), smooth=False)
    for y in np.arange(y0, y1, s): c.stroke([(x0, y), (x1, y)], 1.0, (196, 214, 206), smooth=False)
    rect(c, x0, y0 - 14, x1, y0, sh(col, 0.7), 1.6)    # bullnose cap

# ---------------------------------------------------------------- small props
def _street(c, x0, y0, x1, y1, r):
    """the dark street seen through the window: building across, one lit window, streetlamp, a parked car"""
    rect(c, x0, y0, x1, y1, NIGHT, 0)
    rect(c, x0, y0, x1, y0 + (y1 - y0) * 0.55, (22, 24, 42), 0)
    for k in range(3):                                         # building across the street
        bx = x0 + k * (x1 - x0) / 3; rect(c, bx + 6, y0 + 40 + k * 30, bx + (x1 - x0) / 3 - 6, y0 + (y1 - y0) * 0.62, (30, 28, 44), 1.2)
        for wy in range(2):
            col = (230, 196, 120) if (k, wy) == (1, 0) else (40, 40, 58)
            rect(c, bx + 30, y0 + 90 + k * 30 + wy * 120, bx + 80, y0 + 160 + k * 30 + wy * 120, col, 1.2)
    rect(c, x0, y0 + (y1 - y0) * 0.62, x1, y1, (24, 26, 34), 0)       # asphalt
    c.stroke([(x0 + (x1 - x0) * 0.18, y0 + (y1 - y0) * 0.64), (x0 + (x1 - x0) * 0.18, y0 + 40)], 5, (50, 50, 60))   # lamp post
    c.ell((x0 + (x1 - x0) * 0.18 - 22, y0 + 30, x0 + (x1 - x0) * 0.18 + 22, y0 + 60), (250, 220, 150), 1.2)
    cy = y0 + (y1 - y0) * 0.8                                   # parked car silhouette
    c.shape([(x0 + 20, cy + 70), (x0 + 30, cy), (x0 + 110, cy - 10), (x0 + 160, cy - 60), (x0 + 300, cy - 60), (x0 + 350, cy - 6), (x1 - 10, cy + 6), (x1 - 10, cy + 70)], (34, 36, 48), 1.4)
    for wx in (x0 + 90, x0 + 300): c.ell((wx - 34, cy + 40, wx + 34, cy + 108), (12, 12, 16), 1.4)

def poster(c, x0, y0, x1, y1, look, frame=(170, 140, 90), bg=(206, 196, 186)):
    """a real framed hairstyle poster: a realtoon head-and-shoulders portrait"""
    rect(c, x0, y0, x1, y1, frame, 2.4); rect(c, x0 + 14, y0 + 14, x1 - 14, y1 - 14, bg, 1.4)
    return (x0 + 14, y0 + 14, x1 - 14, y1 - 14, look)
def paste_portrait(rgb, box, sat=1.0):
    x0, y0, x1, y1, look = box
    spr, a = R.person(look, "idle", "open", "smile", (0, 0), "neutral")
    crop = spr[150:900, 150:850]; ca = a[150:900, 150:850]
    s = (x1 - x0) / crop.shape[1]; crop, ca = scale_spr(crop, ca, s)
    h = min(crop.shape[0], y1 - y0); comp(rgb, crop[:h], ca[:h], x0, y0)

def neon_sign(rgb, text, cx, cy, size, col=NEON, font=F_NEON, k=1.0):
    im = Image.new("L", (rgb.shape[1], rgb.shape[0]), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(font, size)
    d.text((cx, cy), text, font=f, fill=255, anchor="mm")
    m = np.array(im).astype(np.float32) / 255
    out = glow(rgb, m, col, size * 0.35, 0.9 * k); out = glow(out, m, col, size * 0.09, 0.8 * k)
    core = (m[..., None] * np.array([255, 225, 240], np.float32) * k)
    return np.clip(np.maximum(out.astype(np.float32), core), 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- the salon chair (+ who is in it)
def _chair_back(c, cx, seat_y):
    c.shape([(cx - 190, seat_y - 520), (cx + 190, seat_y - 520), (cx + 205, seat_y - 40), (cx - 205, seat_y - 40)], (110, 30, 44), 2.4)   # burgundy vinyl back
    for k in (-1, 0, 1): c.stroke([(cx + k * 110, seat_y - 500), (cx + k * 118, seat_y - 60)], 1.4, (80, 20, 32))                      # tufted seams
def _chair_front(c, cx, seat_y):
    for s in (-1, 1):   # chrome armrests with burgundy pads
        c.shape([(cx + s * 200, seat_y - 170), (cx + s * 262, seat_y - 176), (cx + s * 268, seat_y - 130), (cx + s * 206, seat_y - 124)], (120, 32, 46), 2.0, smooth=False)
        c.stroke([(cx + s * 236, seat_y - 128), (cx + s * 232, seat_y + 40)], 9, (190, 194, 204))
    c.shape([(cx - 230, seat_y + 30), (cx + 230, seat_y + 30), (cx + 220, seat_y + 90), (cx - 220, seat_y + 90)], (100, 26, 40), 2.2, smooth=False)   # seat front
    c.shape([(cx - 30, seat_y + 90), (cx + 30, seat_y + 90), (cx + 34, seat_y + 330), (cx - 34, seat_y + 330)], (196, 200, 210), 2.0, smooth=False)  # hydraulic column
    c.stroke([(cx - 14, seat_y + 100), (cx - 16, seat_y + 320)], 3, (240, 242, 248))
    c.ell((cx - 210, seat_y + 310, cx + 210, seat_y + 390), (176, 180, 190), 2.2)                                             # round chrome base
    c.ell((cx - 190, seat_y + 316, cx + 190, seat_y + 360), (210, 214, 224), 0)
    c.shape([(cx - 150, seat_y + 220), (cx + 150, seat_y + 220), (cx + 170, seat_y + 250), (cx - 170, seat_y + 250)], (170, 174, 184), 1.8, smooth=False)  # footrest

def _hair_strokes(c, x0, x1, y0, y1, r, n, cols, lw=(1.0, 2.0), wav=8):
    for _ in range(n):
        x = r.uniform(x0, x1); ya = r.uniform(y0, y0 + (y1 - y0) * 0.3); yb = r.uniform(ya + (y1 - y0) * 0.3, y1)
        c.stroke([(x, ya), (x + r.uniform(-wav, wav), (ya + yb) / 2), (x + r.uniform(-wav, wav), yb)], r.uniform(*lw), cols[r.integers(len(cols))])

def _hair_curtain(c, cx, top, bottom, half_top, half_bot, r, gap=0.0, pool=0.0, floor=None):
    """long straight black hair: crown arc then two panels falling to `bottom`, uneven clumped ends; gap = parting showing the face strip"""
    pts_l = [(cx - 6, top), (cx - half_top * 0.7, top + 30), (cx - half_top, top + 140), (cx - half_top * 1.05, top + 320),
             (cx - half_bot, bottom - 60)]
    ends = []
    for k in range(9):   # clumped uneven ends
        u = k / 8; x = cx - half_bot + u * 2 * half_bot; ends.append((x, bottom + (r.uniform(-30, 40) if 0 < k < 8 else -40)))
        if 0 < k < 8: ends.append((x + half_bot / 8, bottom - r.uniform(30, 70)))
    pts_r = [(cx + half_bot, bottom - 60), (cx + half_top * 1.05, top + 320), (cx + half_top, top + 140), (cx + half_top * 0.7, top + 30), (cx + 6, top)]
    c.shape(pts_l + ends + pts_r, CL_HAIR, 2.2)
    _hair_strokes(c, cx - half_bot * 0.9, cx + half_bot * 0.9, top + 40, bottom - 20, r, 70, [(46, 44, 54), (60, 58, 70), (34, 32, 40)], (1.0, 2.4), 6)
    c.stroke([(cx - half_top * 0.6, top + 70), (cx - half_top * 0.75, top + 300), (cx - half_top * 0.7, top + 600)], 5, (84, 82, 98))   # sheen
    c.stroke([(cx + half_top * 0.4, top + 60), (cx + half_top * 0.55, top + 260)], 3, (74, 72, 88))
    if gap > 0:   # parting: a narrow strip of olive face (nose tip, the corner of a mouth) shows through
        g = gap   # a strip of olive face: one wide, unblinking eye, the tip of the nose, a thin smile
        c.shape([(cx - 9 * g, top + 150), (cx + 11 * g, top + 150), (cx + 15 * g, top + 300), (cx + 5 * g, top + 336), (cx - 13 * g, top + 306)], CL_SKIN, 1.6)
        c.shape([(cx - 12 * g, top + 184), (cx + 2 * g, top + 176), (cx + 6 * g, top + 192), (cx - 10 * g, top + 200)], (236, 232, 222), 1.4)
        c.ell((cx - 6 * g - 6, top + 181, cx - 6 * g + 6, top + 195), (20, 16, 18), 0)
        c.stroke([(cx - 13 * g, top + 176), (cx + 6 * g, top + 168)], 2.2, (20, 16, 18))
        c.stroke([(cx + 4, top + 226), (cx + 9 * g, top + 246), (cx + 2, top + 254)], 1.6, sh(CL_SKIN, 0.6))     # nose tip
        c.stroke([(cx - 9 * g, top + 290), (cx + 12 * g, top + 284)], 2.6, (120, 60, 66))                         # a thin smile
        for s in (-1, 1): c.stroke([(cx + s * 12 * g, top + 140), (cx + s * 15 * g, top + 344)], 3, CL_HAIR)
    if pool > 0 and floor is not None:   # hair pooling and spreading on the tile
        w = half_bot + 140 * pool
        c.shape([(cx - half_bot, floor - 30), (cx - w, floor + 20), (cx - w * 0.6, floor + 60 + 30 * pool), (cx, floor + 70 + 40 * pool),
                 (cx + w * 0.6, floor + 60 + 30 * pool), (cx + w, floor + 20), (cx + half_bot, floor - 30)], CL_HAIR, 2.0)
        for k in range(int(30 + 50 * pool)):
            a = r.uniform(-1, 1); c.stroke([(cx + a * half_bot * 0.8, floor - 20), (cx + a * w, floor + 20 + r.uniform(0, 50 * pool))], 1.2, (52, 50, 62))

@functools.lru_cache(maxsize=24)
def chair_sprite(who="client", hl=0.0, photo=False, seed=0, mouth="smile"):
    """1000 x 1700: the salon chair, seat at y 1130; head centre ~(500, 470).
    who: client (long black hair over her face, cape) | copy (Rosalind's face + locs, in the cape) | empty.
    hl: how far the client's hair has grown past the floor (0..1, pools wider)"""
    c = Canvas(1000, 1700); r = np.random.default_rng(seed); cx, seat = 500, 1130; floor = 1500
    _chair_back(c, cx, seat)
    head = None
    if who in ("client", "copy"):
        # the cape: black, snapped at the neck, draped wide over the knees to just above the footrest
        c.shape([(cx - 60, 640), (cx - 230, 720), (cx - 290, 900), (cx - 300, 1230), (cx - 270, 1330), (cx, 1350), (cx + 270, 1330), (cx + 300, 1230), (cx + 290, 900), (cx + 230, 720), (cx + 60, 640)], CAPE, 2.4)
        for pts in ([(cx - 200, 820), (cx - 230, 1100), (cx - 210, 1320)], [(cx + 180, 820), (cx + 220, 1120), (cx + 200, 1320)], [(cx - 60, 900), (cx - 80, 1300)], [(cx + 70, 950), (cx + 90, 1310)]):
            c.stroke(pts, 1.6, (60, 58, 70))
        c.shape([(cx + 90, 700), (cx + 230, 720), (cx + 290, 900), (cx + 300, 1230), (cx + 270, 1330), (cx + 140, 1340), (cx + 160, 1000)], (16, 14, 20), 0)   # cel shadow
        c.shape([(cx - 60, 628), (cx + 60, 628), (cx + 66, 664), (cx - 66, 664)], (40, 38, 46), 1.8, smooth=False)                     # neckband
        c.ell((cx + 34, 636, cx + 52, 654), (190, 190, 200), 1.0)                                                                       # snap
        for s in (-1, 1):   # thin shins under the cape, black pointed shoes on the footrest
            c.shape([(cx + s * 50, 1340), (cx + s * 90, 1340), (cx + s * 86, 1352 + 0), (cx + s * 80, 1352)], (36, 34, 40), 0)
        if who == "client":
            c.ell((cx - 115, 340, cx + 115, 600), CL_SKIN, 2.2)                         # (hidden) head
            _hair_curtain(c, cx, 320, floor - 10, 130, 210, r, gap=2.2, pool=hl, floor=floor)
        if photo:   # long thin olive fingers holding the photo out from under the cape
            c.shape([(cx - 40, 980), (cx + 140, 960), (cx + 150, 1000), (cx - 30, 1030)], CAPE, 1.6)
            c.shape([(cx + 120, 840), (cx + 300, 840), (cx + 300, 1060), (cx + 120, 1060)], (240, 238, 228), 2.0, smooth=False)
            rect(c, cx + 136, 856, cx + 284, 1000, (60, 40, 70), 1.2)
            c.ell((cx + 180, 880, cx + 240, 950), ROS.skin, 1.0); c.ell((cx + 176, 850, cx + 244, 900), (70, 64, 64), 1.0)
            for k in range(4): c.shape([(cx + 110 + k * 4, 960 + k * 18), (cx + 210 + k * 6, 950 + k * 22), (cx + 214 + k * 6, 962 + k * 22), (cx + 110 + k * 4, 976 + k * 18)], CL_SKIN, 1.4)
    _chair_front(c, cx, seat)
    rgb, a = c.done()
    if who == "copy":   # Rosalind's own face and locs, sitting in the cape, calm, smiling up at the mirror
        import dataclasses; spr, sa = R.person(dataclasses.replace(ROS, tired=True), "idle", "half", mouth, (0.0, -0.3), "raised")
        hs, ha = spr[0:640], sa[0:640].copy(); ha[560:640] *= np.linspace(1, 0, 80)[:, None]
        hs, ha = scale_spr(hs, ha, 0.92); comp(rgb, hs, ha, cx - hs.shape[1] / 2, 470 - 400 * 0.92)
        a = np.maximum(a, 0)
        # cape collar on top of the neck
        c2 = Canvas(1000, 1700); c2.shape([(cx - 60, 640), (cx - 230, 720), (cx - 140, 740), (cx, 700), (cx + 140, 740), (cx + 230, 720), (cx + 60, 640)], CAPE, 2.0)
        c2.shape([(cx - 60, 628), (cx + 60, 628), (cx + 66, 664), (cx - 66, 664)], (40, 38, 46), 1.8, smooth=False); r2, a2 = c2.done(); comp(rgb, r2, a2, 0, 0)
        a = np.maximum(a, ha_full(ha, cx - hs.shape[1] / 2, 470 - 400 * 0.92, a.shape))
    return rgb, a
def ha_full(ha, x, y, shape):
    out = np.zeros(shape, np.float32); x, y = int(round(x)), int(round(y)); h, w = ha.shape
    out[max(0, y):y + h, max(0, x):x + w] = ha[max(0, -y):, max(0, -x):][:shape[0] - max(0, y), :shape[1] - max(0, x)]; return out

@functools.lru_cache(maxsize=8)
def client_back(hl=0.0, seed=1):
    """the client seen from behind in the chair (room view): one black curtain of hair over the chair back, to the floor. 1000x1700, seat 1130"""
    c = Canvas(1000, 1700); r = np.random.default_rng(seed); cx, seat, floor = 500, 1130, 1500
    c.shape([(cx - 205, seat - 540), (cx + 205, seat - 540), (cx + 215, seat - 30), (cx - 215, seat - 30)], (110, 30, 44), 2.4)
    for s in (-1, 1): c.shape([(cx + s * 230, 700), (cx + s * 290, 900), (cx + s * 300, 1230), (cx + s * 210, 1240)], CAPE, 2.0)   # cape sides
    _hair_curtain(c, cx, 330, floor - 10, 125, 205, r, 0.0, hl, floor)
    _chair_front(c, cx, seat)
    return c.done()

@functools.lru_cache(maxsize=4)
def client_stand(seed=2):
    """tall, very thin walk-in, standing: long dark coat, floor-length straight black hair hiding the face. 1000 x 2600, head centre (500, 330), feet 2520"""
    c = Canvas(1000, 2600); r = np.random.default_rng(seed); cx = 500
    c.shape([(cx - 70, 520), (cx - 170, 600), (cx - 190, 1100), (cx - 200, 1900), (cx - 120, 1960), (cx + 120, 1960), (cx + 200, 1900), (cx + 190, 1100), (cx + 170, 600), (cx + 70, 520)], (34, 32, 40), 2.4)
    c.shape([(cx + 60, 560), (cx + 170, 600), (cx + 190, 1100), (cx + 200, 1900), (cx + 110, 1950), (cx + 120, 1100)], (24, 22, 30), 0)
    for s in (-1, 1):
        c.shape([(cx + s * 46, 1950), (cx + s * 74, 1950), (cx + s * 70, 2470), (cx + s * 44, 2470)], (40, 36, 44), 1.8)      # very thin legs
        c.shape([(cx + s * 30, 2470), (cx + s * 90, 2470), (cx + s * 120, 2520), (cx + s * 30, 2522)], (18, 16, 20), 1.8)    # pointed shoes
        c.shape([(cx + s * 170, 620), (cx + s * 220, 900), (cx + s * 210, 1420), (cx + s * 170, 1420), (cx + s * 160, 900)], (30, 28, 36), 2.0)   # sleeves
        for k in range(4):   # too-long olive fingers
            c.shape([(cx + s * (172 + k * 11), 1410), (cx + s * (178 + k * 12), 1580 + k * 14 - (k == 3) * 40), (cx + s * (186 + k * 12), 1580 + k * 14 - (k == 3) * 40), (cx + s * (184 + k * 11), 1410)], CL_SKIN, 1.4)
    c.ell((cx - 110, 200, cx + 110, 460), CL_SKIN, 2.2)
    _hair_curtain(c, cx, 180, 2500, 125, 200, r, gap=2.0)
    return c.done()

# ---------------------------------------------------------------- the Tress
HAIR_PAL = [(28, 24, 26)] * 5 + [(52, 36, 28)] * 4 + [(96, 62, 40)] * 3 + [(120, 54, 36)] * 2 + [(200, 168, 108)] * 2 + [(170, 168, 164)] * 2 + \
           [(222, 220, 214), (200, 90, 140), (70, 150, 150), (120, 80, 160), (150, 116, 84)]
NPT = 48
def _tress_outline(rise, lean=0.0):
    """closed outline (NPT points) morphing from a swept mound (rise 0) to a tall, gaunt, hunched standing figure (rise 1); base on y 1750, centre x 600"""
    fig = [(586, 96), (660, 112), (712, 180), (716, 270), (684, 350), (650, 392), (660, 450), (760, 492), (800, 560), (790, 680), (748, 820),
           (712, 960), (726, 1120), (780, 1320), (870, 1520), (980, 1680), (1060, 1740), (900, 1768), (720, 1758), (600, 1772), (470, 1760),
           (300, 1770), (150, 1736), (230, 1670), (340, 1500), (420, 1310), (470, 1120), (486, 960), (450, 820), (410, 680), (400, 560),
           (440, 492), (530, 450), (536, 392), (494, 340), (466, 262), (480, 170), (524, 116)]
    fig = [np.array(p, float) for p in spline(fig, True, 4)]
    idx = np.linspace(0, len(fig), NPT, endpoint=False).astype(int); fig = [fig[i] for i in idx]
    mound = []
    for k in range(NPT):
        a = math.pi * 1.5 + 2 * math.pi * k / NPT
        x = 600 + 400 * math.cos(a) * (1 + 0.03 * math.sin(k * 0.9)); y = 1750 + min(0, 280 * math.sin(a)) * (1 + 0.12 * math.sin(k * 0.55)) + max(0, 20 * math.sin(a))
        mound.append(np.array((x, y)))
    e = min(1, rise) ** 1.1; out = []
    for f, m in zip(fig, mound):
        p = m + (f - m) * e
        p[0] += lean * (1750 - p[1]) * 0.25
        out.append((float(p[0]), float(p[1])))
    return out

def _blade(c, base, ang, L, w=16):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); nx, ny = -sa, ca
    tip = (base[0] + ca * L, base[1] + sa * L)
    c.shape([(base[0] + nx * w, base[1] + ny * w), (base[0] + ca * L * 0.7 + nx * w * 0.55, base[1] + sa * L * 0.7 + ny * w * 0.55), tip,
             (base[0] - nx * w * 0.5, base[1] - ny * w * 0.5)], (206, 210, 220), 2.0, smooth=False)
    c.stroke([(base[0] + nx * w * 0.5, base[1] + ny * w * 0.5), (base[0] + ca * L * 0.9 + nx * 2, base[1] + sa * L * 0.9 + ny * 2)], 2.2, (252, 252, 255), smooth=False)
    c.stroke([(base[0] - nx * w * 0.3, base[1] - ny * w * 0.3), (tip[0], tip[1])], 1.4, (120, 124, 136), smooth=False)
    c.ell((base[0] - 9, base[1] - 9, base[0] + 9, base[1] + 9), (150, 150, 160), 1.6)           # pivot screw at the knuckle

def _textured(c, outline, r, n, pal, seg=(20, 60), lw=(1.2, 2.6), flow=0.4):
    """fill an outline with thousands of hair clippings of mixed colours (clipped to the outline); flow = share of strands that hang downward"""
    xs = [p[0] for p in outline]; ys = [p[1] for p in outline]
    lay = Image.new("RGBA", c.im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x = r.uniform(min(xs), max(xs)); y = r.uniform(min(ys) - 20, max(ys)); down = r.random() < flow
        L = r.uniform(*seg) * (2.2 if down else 1.0); a = r.normal(math.pi / 2, 0.22) if down else r.uniform(0, math.pi * 2)
        bend = r.uniform(-0.6, 0.6); col = pal[r.integers(len(pal))]
        pts = [(x + math.cos(a + bend * q) * L * q, y + math.sin(a + bend * q) * L * q) for q in (0, 0.25, 0.5, 0.75, 1.0)]
        d.line([(px * SS, py * SS) for px, py in pts], fill=col + (255,), width=max(1, int(r.uniform(*lw) * SS)), joint="curve")
    mk = Image.new("L", c.im.size, 0); ImageDraw.Draw(mk).polygon([(x * SS, y * SS) for x, y in spline(outline)], fill=255)
    c.im.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", c.im.size, 0), mk))

def _fringe(c, outline, r, n, pal, L=(14, 46), cen=(600, 900)):
    for _ in range(n):
        k = r.integers(len(outline)); p = np.array(outline[k]); q = np.array(outline[(k + 1) % len(outline)]); u = r.random(); b = p + (q - p) * u
        dirv = b - np.array(cen, float); dirv /= (np.linalg.norm(dirv) + 1e-6); dirv = dirv + r.normal(0, 0.35, 2); l = r.uniform(*L)
        c.stroke([tuple(b - dirv * 6), tuple(b + dirv * l * 0.5 + r.normal(0, 3, 2)), tuple(b + dirv * l)], r.uniform(0.8, 1.6), pal[r.integers(len(pal))])

def _shade_sprite(rgb, a, x0, y0, x1, y1, k=1.0):
    """light from the upper left: brighter top-left, falling into shadow on the right and toward the floor"""
    h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - x0) / max(1, x1 - x0); v = (yy - y0) / max(1, y1 - y0)
    f = np.clip(1.75 - 0.8 * u - 0.4 * v, 0.7, 1.75)
    f = 1 + (f - 1) * k
    return np.clip(rgb.astype(np.float32) * f[..., None], 0, 255).astype(np.uint8)

@functools.lru_cache(maxsize=40)
def tress(rise=1.0, arms=0.0, blades=1.0, dressed=False, lean=0.0, seed=0):
    """1200 x 1800, base on y 1750, centre x 600. arms: 0 = hanging, 1 = reaching forward with the blades spread"""
    c = Canvas(1200, 1800); r = np.random.default_rng(seed)
    out = _tress_outline(rise, lean)
    top = min(p[1] for p in out); hx = 590 + lean * 400; hy = top + 150
    arm_pts = []
    if rise >= 0.85:
        g = (rise - 0.85) / 0.15
        for s in (-1, 1):   # long thin hair-rope arms from the sloping shoulders
            sx, sy = 600 + s * 170 + lean * 300, 520
            hx_, hy_ = 600 + s * (250 + 150 * arms) + lean * 160, (520 + 760 * g) - 800 * arms
            ex, ey = sx + s * (70 + 60 * arms), (sy + hy_) / 2 + 40 * arms
            arm = [(sx - s * 30, sy - 26), (ex + s * 28, ey - 10), (hx_ + s * 24, hy_), (hx_ - s * 24, hy_ + 8), (ex - s * 22, ey + 12), (sx - s * 50, sy + 70)]
            arm_pts.append((s, arm, (hx_, hy_)))
    base_col = (40, 32, 28)
    for s, arm, _ in arm_pts: c.shape(arm, base_col, 2.2)
    c.shape(out, base_col, 2.4)
    fl = 0.15 + 0.6 * rise
    _textured(c, out, r, int(2200 + 3200 * rise), HAIR_PAL, (18, 60), (1.2, 2.8), fl)
    for s, arm, _ in arm_pts: _textured(c, arm, r, 700, HAIR_PAL, (20, 50), (1.2, 2.4), 0.7)
    if rise > 0.55:   # the face: hair parted over two deep, ragged hollows and a long dark split; strands drape from the crown over it
        k = min(1, (rise - 0.55) / 0.35)
        for s in (-1, 1):
            c.shape([(hx + s * 22, hy - 22), (hx + s * 70, hy - 34), (hx + s * 86, hy + 2), (hx + s * 64, hy + 26), (hx + s * 30, hy + 16)], (4, 3, 6), 0)
        c.shape([(hx - 10, hy + 60), (hx + 8, hy + 58), (hx + 14, hy + 70 + 90 * k), (hx - 2, hy + 80 + 100 * k), (hx - 14, hy + 70 + 90 * k)], (6, 4, 8), 0)
        for _ in range(40):
            x = hx + r.uniform(-120, 120); y0 = top + r.uniform(0, 30)
            c.stroke([(hx + (x - hx) * 0.3, y0), (x + r.uniform(-10, 10), hy), (x * 1.0 + (x - hx) * 0.3 + r.uniform(-14, 14), hy + r.uniform(120, 300))], r.uniform(1.0, 2.2), HAIR_PAL[r.integers(len(HAIR_PAL))])
    _fringe(c, out, r, int(200 + 420 * rise), HAIR_PAL, (16, 60), (600, 1000))
    base = [p for p in out if p[1] > 1690]
    for _ in range(160):   # loose clippings scattered on the tile around its base, trailing outward
        x = r.uniform(min(p[0] for p in base) - 60, max(p[0] for p in base) + 60); y = r.uniform(1735, 1790)
        c.stroke([(x, y), (x + r.uniform(-40, 40), y + r.uniform(-4, 6))], r.uniform(0.8, 1.6), HAIR_PAL[r.integers(len(HAIR_PAL))])
    for s, arm, (ax, ay) in arm_pts: _fringe(c, arm, r, 120, HAIR_PAL, (10, 34), ((arm[0][0] + ax) / 2, (arm[0][1] + ay) / 2))
    rgb, a = c.done()
    xs = [p[0] for p in out]; rgb = _shade_sprite(rgb, a, min(xs), top, max(xs), 1760, 1.0)
    # second pass (unshaded): apron, hoops, the hands and their blades
    c = Canvas(1200, 1800)
    if dressed and rise > 0.9:   # it wears Rosalind's black apron and her gold hoops
        ap = [(hx - 60, 640), (hx + 60, 640), (hx + 76, 820), (hx + 86, 960), (hx - 86, 960), (hx - 76, 820)]
        for s in (-1, 1): c.stroke([(hx + s * 56, 650), (hx + s * 50, 440)], 7, (30, 30, 34)); c.stroke([(hx - 80, 820), (hx - 150, 860)], 6, (30, 30, 34))
        c.shape(ap, (30, 30, 34), 2.4); c.shape([(hx - 50, 850), (hx + 50, 850), (hx + 48, 930), (hx - 48, 930)], (30, 30, 34), 1.4, line=(70, 70, 76))
        for k_ in range(7): c.stroke([(hx - 36 + k_ * 6, 822), (hx - 36 + k_ * 6, 852)], 2, (70, 70, 76), smooth=False)
        for s in (-1, 1):
            c.ell((hx + s * 112 - 24, hy + 40, hx + s * 112 + 24, hy + 100), None, 6, (200, 156, 50)); c.ell((hx + s * 112 - 22, hy + 42, hx + s * 112 + 22, hy + 98), None, 3, (240, 200, 90))
    for s, arm, (ax, ay) in arm_pts:   # the hands: knots of hair from which long scissor blades slide out
        knot = [(ax - 44, ay), (ax - 10, ay - 40), (ax + 40, ay - 24), (ax + 44, ay + 20), (ax, ay + 50), (ax - 36, ay + 36)]
        c.shape(knot, base_col, 2.0); _textured(c, knot, r, 160, HAIR_PAL, (10, 26))
        if blades > 0:
            for k in range(4):
                ang = (90 + s * (12 - k * 8)) if arms < 0.5 else (-90 + s * (34 - k * 16) + s * 20)
                _blade(c, (ax + s * (-24 + k * 16), ay + (36 if arms < 0.5 else -30)), ang, 40 + 280 * blades, 12)
    r2, a2 = c.done(); comp(rgb, r2, a2, 0, 0); a = np.maximum(a, a2)
    return rgb, a

_DR = np.random.default_rng(11).random((60, 5)).astype(np.float32)
def drift(fr, x0, y0, x1, y1, t, n=26, k=1.0):
    """loose strands drifting up off the Tress like smoke (each strand: a short wavy line that rises and fades)"""
    lay = fr.copy(); w, h = x1 - x0, y1 - y0
    for i in range(n):
        a, b, c_, d, e = _DR[i]; p = (t * (0.18 + 0.2 * c_) + a) % 1.0
        x = x0 + w * (0.15 + 0.7 * b) + math.sin(t * 1.3 + i) * w * 0.05; y = y0 + h * (0.55 - 0.75 * p)
        L = 26 + 40 * d; col = HAIR_PAL[int(e * len(HAIR_PAL)) % len(HAIR_PAL)]
        pts = np.array([(x + math.sin(q * 3 + t * 2 + i) * 8, y + q * L) for q in np.linspace(0, 1, 6)], np.int32)
        cv2.polylines(lay, [pts], False, col, 2, cv2.LINE_AA)
    al = 0.75 * k
    return cv2.addWeighted(lay, al, fr, 1 - al, 0)

# ---------------------------------------------------------------- SET 1: the MIRROR VIEW (what the station mirror sees: the far side of the salon)
DOOR = (930, 560, 1180, 1560)          # back-room doorway (Grim peeks around its right jamb)
PILE = (1240, 1700)                    # the swept pile in the corner (base centre)
@functools.lru_cache(maxsize=2)
def build_mirror_view(dark=0.0):
    c = Canvas(SW, SH); r = np.random.default_rng(5)
    rect(c, 0, 0, SW, 190, (52, 44, 52), 0)                                             # ceiling
    rect(c, 300, 92, 1100, 132, (240, 246, 236), 2.0)                                   # fluorescent tube fixture
    rect(c, 0, 190, SW, 1100, PLASTER, 0)
    for k in range(40): c.stroke([(r.uniform(0, SW), r.uniform(200, 1080)), (r.uniform(0, SW), r.uniform(200, 1080))], 0.6, sh(PLASTER, 0.94))
    tile_wall(c, 0, 1100, SW, 1580)
    checker_floor(c, 1580, SH, (700, 900), SW)
    # front window (left) with the dark street; the neon sign hangs inside it (reads correctly in the mirror)
    rect(c, 30, 290, 440, 1320, (60, 60, 70), 3.0); _street(c, 52, 312, 418, 1298, r)
    c.stroke([(52, 800), (418, 800)], 6, (60, 60, 70))
    for x in (60, 70): c.stroke([(x, 312), (x + 90, 1298)], 1.0, (60, 70, 100))         # reflections on the glass
    # middle wall: two framed hairstyle posters, a product shelf, a cape rail with two capes
    p1 = poster(c, 500, 300, 690, 560, R.Look(skin=ST["tan"], hair=HC["auburn"], hair_style="bob", top=(60, 110, 120), age=30, lips=(170, 70, 80)))
    p2 = poster(c, 720, 330, 890, 560, R.Look(female=False, skin=ST["dark"], hair=HC["black"], hair_style="short", top=(160, 120, 60), age=36), (90, 90, 96))
    rect(c, 490, 650, 900, 668, (110, 80, 60), 2.0)                                       # shelf
    x = 500
    for (w, h, col) in ((40, 110, (236, 120, 160)), (34, 86, (90, 170, 160)), (46, 130, (220, 210, 190)), (30, 70, (160, 90, 200)), (44, 100, (240, 190, 90)), (36, 120, (70, 70, 80)), (40, 90, (200, 70, 80))):
        c.shape([(x, 650), (x + w, 650), (x + w - 3, 650 - h), (x + w * 0.65, 650 - h - 16), (x + w * 0.35, 650 - h - 16), (x + 3, 650 - h)], col, 1.6, smooth=False)
        rect(c, x + 6, 650 - h * 0.65, x + w - 6, 650 - h * 0.3, (240, 238, 228), 1.0); x += w + 14
    rect(c, 500, 760, 890, 774, (180, 184, 194), 1.6)                                     # cape rail
    for (x0, col) in ((520, CAPE), (700, (110, 30, 44))):
        c.stroke([(x0 + 80, 770), (x0 + 80, 800)], 3, (180, 184, 194))
        c.shape([(x0 + 60, 800), (x0 + 100, 800), (x0 + 170, 1250), (x0 + 120, 1270), (x0 + 80, 1260), (x0 + 30, 1270), (x0 - 10, 1250)], col, 2.2)
        for k in range(3): c.stroke([(x0 + 70 + k * 10, 820), (x0 + 30 + k * 50, 1250)], 1.2, sh(col, 0.6) if sum(col) > 90 else (60, 58, 70))
    # waiting chair under the capes
    c.shape([(520, 1330), (880, 1330), (870, 1480), (530, 1480)], (110, 30, 44), 2.2); rect(c, 520, 1480, 880, 1520, (90, 24, 36), 2.0)
    for x0 in (540, 850): c.stroke([(x0, 1520), (x0, 1640)], 7, (180, 184, 194))
    # back-room doorway: dark storage room, a shelf of towels, a bead curtain pushed aside
    x0, y0, x1, y1 = DOOR
    rect(c, x0 - 22, y0 - 22, x1 + 22, y1, (204, 196, 186), 2.4); rect(c, x0, y0, x1, y1, (22, 18, 26), 2.0)
    rect(c, x0 + 40, y0 + 330, x1 - 20, y0 + 344, (40, 34, 40), 0)
    for k in range(4): c.shape([(x0 + 50 + k * 44, y0 + 330), (x0 + 88 + k * 44, y0 + 330), (x0 + 86 + k * 44, y0 + 290), (x0 + 52 + k * 44, y0 + 290)], (52, 46, 60), 1.0, line=(30, 26, 34))
    for k in range(9):   # bead strands bunched at the left jamb
        xx = x0 + 6 + k * 7; c.stroke([(xx, y0 + 4), (xx + 6 + k * 2, y0 + 500), (xx + k * 3, y1 - 300)], 1.4, (150, 90, 120))
        for yy in range(y0 + 20, y1 - 310, 34): c.ell((xx + (yy - y0) / 900 * (6 + k * 2) - 3, yy - 3, xx + (yy - y0) / 900 * (6 + k * 2) + 3, yy + 3), (200, 120, 160), 0)
    # corner: a broom leaning on the tile, a dustpan
    c.stroke([(1360, 900), (1300, 1640)], 10, (150, 104, 62)); c.shape([(1250, 1620), (1350, 1620), (1370, 1700), (1230, 1700)], (60, 60, 70), 1.8, smooth=False)
    for k in range(10): c.stroke([(1240 + k * 13, 1696), (1236 + k * 14, 1716)], 1.2, (120, 110, 90))
    c.shape([(1120, 1700), (1200, 1700), (1196, 1716), (1124, 1716)], (200, 60, 90), 1.4, smooth=False)
    rgb, _ = c.done()
    for b in (p1, p2): paste_portrait(rgb, b)
    rgb = X.enrich_set(rgb)
    # lighting: pink neon spill from the window, cold tube light above, warm mirror-bulb light on the foreground
    rgb = neon_sign(rgb, "Rosalind's", 236, 420, 92, NEON)
    rgb = neon_sign(rgb, "HAIR  ·  LOCS", 236, 520, 34, (90, 230, 220), F_SANS_B, 0.8)
    rgb = light_pool(rgb, 200, 600, 520, 900, (70, 10, 50), 0.9)
    rgb = light_pool(rgb, 700, 110, 700, 220, (40, 50, 50), 0.8)
    rgb = light_pool(rgb, 700, 1900, 800, 700, (60, 40, 10), 0.6)
    if dark: rgb = (rgb * (1 - dark)).astype(np.uint8)
    return rgb

# ---------------------------------------------------------------- SET 2: the ROOM VIEW (looking at the station wall: mirror, counter, dryer)
MIR = (230, 280, 1170, 1180)
DRYER_HOLD = (1250, 1010)              # the dryer holder ring on the wall right of the mirror
@functools.lru_cache(maxsize=2)
def build_room(dryer=True):
    c = Canvas(SW, SH); r = np.random.default_rng(8)
    rect(c, 0, 0, SW, 150, (52, 44, 52), 0); rect(c, 340, 70, 1060, 106, (240, 246, 236), 2.0)
    rect(c, 0, 150, SW, 1150, PLASTER, 0)
    for k in range(40): c.stroke([(r.uniform(0, SW), r.uniform(160, 1140)), (r.uniform(0, SW), r.uniform(160, 1140))], 0.6, sh(PLASTER, 0.94))
    tile_wall(c, 0, 1150, SW, 1560)
    checker_floor(c, 1560, SH, (700, 1000), SW)
    x0, y0, x1, y1 = MIR
    rect(c, x0 - 70, y0 - 70, x1 + 70, y1 + 40, (236, 230, 220), 2.6)                     # vanity frame
    rect(c, x0, y0, x1, y1, (40, 40, 50), 2.0)
    mv = build_mirror_view(); g = cv2.resize(mv[150:2200, 0:SW], (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    g = cv2.GaussianBlur(g, (0, 0), 1.6); g = (g.astype(np.float32) * 0.62 + np.array([10, 10, 16])).clip(0, 255).astype(np.uint8)
    for k in range(3): cv2.line(g, (120 + k * 60, 20), (20 + k * 60, 300), (190, 190, 200), 2, cv2.LINE_AA)
    c.im.paste(Image.fromarray(g).convert("RGBA").resize(((x1 - x0) * SS, (y1 - y0) * SS)), (x0 * SS, y0 * SS))
    bulbs = [(x, y0 - 36) for x in np.linspace(x0 - 30, x1 + 30, 8)] + [(x0 - 36, y) for y in np.linspace(y0 + 40, y1, 7)] + [(x1 + 36, y) for y in np.linspace(y0 + 40, y1, 7)]
    for (bx, by) in bulbs: c.ell((bx - 22, by - 22, bx + 22, by + 22), BULB, 1.6)
    # a photo tucked in the mirror's corner: Rosalind on the salon's opening day
    rect(c, x0 + 20, y1 - 220, x0 + 170, y1 - 30, (240, 238, 228), 1.6); rect(c, x0 + 32, y1 - 208, x0 + 158, y1 - 70, (150, 120, 100), 1.0)
    # the counter / station
    c.shape([(110, 1200), (1290, 1200), (1290, 1240), (110, 1240)], (226, 218, 200), 2.2, smooth=False)
    c.shape([(130, 1240), (1270, 1240), (1270, 1560), (130, 1560)], (64, 120, 118), 2.2, smooth=False)
    for xx in (410, 700, 990): c.stroke([(xx, 1250), (xx, 1550)], 1.6)
    for xx in (270, 555, 845, 1130): rect(c, xx - 30, 1300, xx + 30, 1312, (200, 190, 160), 1.2)
    # on the counter: blue disinfectant jar with combs, spray bottle, round brush, curling iron, a small radio
    c.shape([(300, 1200), (370, 1200), (366, 1090), (304, 1090)], (60, 120, 220), 2.0, smooth=False)
    for k in range(4): rect(c, 312 + k * 14, 1020 + k * 6, 320 + k * 14, 1140, (30, 30, 34), 0.8)
    c.shape([(420, 1200), (470, 1200), (466, 1110), (424, 1110)], (220, 230, 236), 1.8, smooth=False); rect(c, 432, 1080, 458, 1110, (40, 40, 44), 1.2); c.stroke([(458, 1086), (484, 1100)], 4, (40, 40, 44))
    c.shape([(520, 1196), (640, 1180), (644, 1196), (524, 1212)], (110, 70, 50), 1.6); c.ell((630, 1166, 690, 1210), (60, 50, 50), 1.6)
    c.shape([(760, 1200), (950, 1190), (952, 1202), (762, 1210)], (40, 40, 44), 1.4)
    rect(c, 1000, 1110, 1150, 1200, (150, 110, 70), 2.0); c.ell((1016, 1130, 1066, 1180), (60, 50, 44), 1.2)          # little radio (the lounge music)
    for k in range(5): c.stroke([(1080, 1130 + k * 12), (1136, 1130 + k * 12)], 1.0, (90, 66, 44))
    c.stroke([(1130, 1110), (1170, 1040)], 2, (180, 180, 190))
    # dryer holder ring + coiled cord down to an outlet
    hx, hy = DRYER_HOLD
    c.ell((hx - 40, hy - 14, hx + 40, hy + 14), None, 6, (190, 194, 204)); c.stroke([(hx, hy), (hx + 10, hy - 50)], 6, (190, 194, 204))
    rect(c, hx - 18, 1120, hx + 18, 1160, (230, 226, 216), 1.2)
    rgb, _ = c.done()
    pa, pb = R.person(ROS, "idle", "open", "smile", (0, 0), "neutral"); crop = cv2.resize(pa[200:900, 200:800], (126, 138)); ca = cv2.resize(pb[200:900, 200:800], (126, 138))
    comp(rgb, crop, ca, x0 + 32, y1 - 208)
    rgb = X.enrich_set(rgb)
    bm = np.zeros(rgb.shape[:2], np.float32)
    for (bx, by) in bulbs: cv2.circle(bm, (int(bx), int(by)), 18, 1.0, -1)
    rgb = glow(rgb, bm, (255, 200, 120), 26, 0.9)
    rgb = light_pool(rgb, 700, 800, 800, 900, (60, 40, 12), 0.7)
    rgb = light_pool(rgb, 0, 900, 400, 1200, (60, 10, 44), 0.7)       # pink neon spill from the front window (off screen left)
    return rgb

@functools.lru_cache(maxsize=2)
def dryer_sprite():
    """a pink-and-black hand dryer with a coiled cord stub; 360 x 360, handle grip at (180, 250)"""
    c = Canvas(360, 360)
    c.shape([(60, 110), (250, 90), (300, 110), (300, 170), (250, 190), (60, 170)], (40, 38, 46), 2.4)
    c.ell((280, 96, 330, 184), (60, 58, 66), 2.0); c.ell((292, 112, 320, 168), (20, 20, 24), 0)
    for k in range(4): c.stroke([(300, 118 + k * 14), (318, 118 + k * 14)], 1.2, (90, 90, 100))
    c.shape([(140, 170), (200, 170), (210, 320), (160, 330)], (220, 90, 140), 2.2)
    rect(c, 166, 200, 190, 230, (240, 240, 240), 1.2)
    c.ell((40, 110, 80, 170), (60, 58, 66), 2.0)
    return c.done()

# ---------------------------------------------------------------- EXTERIOR: the salon front at night (kind 0 = Rosalind's, 1 = another salon)
@functools.lru_cache(maxsize=2)
def build_exterior(kind=0):
    c = Canvas(SW, SH); r = np.random.default_rng(20 + kind)
    brick = (96, 50, 46) if kind == 0 else (70, 70, 84)
    rect(c, 0, 0, SW, 1900, brick, 0)
    for y in range(0, 1900, 46):
        c.stroke([(0, y), (SW, y)], 1.0, sh(brick, 0.7), smooth=False)
        for x in range(-((y // 46) % 2) * 50, SW, 100): c.stroke([(x, y), (x, y + 46)], 1.0, sh(brick, 0.7), smooth=False)
    win = (120, 620, 940, 1700)
    rect(c, win[0] - 26, win[1] - 26, win[2] + 26, win[3] + 30, (40, 40, 46), 2.6)
    inner = (120, 84, 96) if kind == 0 else (78, 92, 124)
    rect(c, *win, inner, 2.0)
    tile_wall(c, win[0], 1300, win[2], win[3], TEAL if kind == 0 else (110, 120, 170))
    for k in range(3):   # glimpse inside: mirrors with bulbs, chairs
        mx = win[0] + 60 + k * 270; rect(c, mx, 820, mx + 180, 1180, (70, 70, 84), 1.8)
        for by in np.linspace(830, 1170, 5): c.ell((mx - 18, by - 9, mx - 2, by + 9), BULB, 1.0); c.ell((mx + 182, by - 9, mx + 198, by + 9), BULB, 1.0)
        c.shape([(mx + 30, 1360), (mx + 150, 1360), (mx + 160, 1560), (mx + 20, 1560)], (110, 30, 44) if kind == 0 else (40, 60, 110), 1.8)
        c.stroke([(mx + 90, 1560), (mx + 90, 1680)], 8, (190, 194, 204))
    door = (1010, 760, 1290, 1880)
    rect(c, door[0] - 20, door[1] - 20, door[2] + 20, door[3], (40, 40, 46), 2.4); rect(c, *door, (30, 30, 40), 2.0)
    rect(c, door[0] + 30, door[1] + 30, door[2] - 30, door[1] + 760, inner, 1.6)
    rect(c, door[0] + 30, door[1] + 790, door[2] - 30, door[3] - 30, (36, 36, 46), 1.4)
    c.stroke([(door[0] + 40, door[1] + 520), (door[0] + 40, door[1] + 640)], 8, (200, 200, 210))
    rect(c, 0, 1880, SW, 2080, (70, 70, 76), 2.0)                                   # sidewalk
    for x in range(0, SW, 260): c.stroke([(x, 1880), (x - 40, 2080)], 1.4, (50, 50, 56))
    rect(c, 0, 2080, SW, 2120, (110, 110, 116), 2.0); rect(c, 0, 2120, SW, SH, (20, 22, 30), 0)   # curb + wet asphalt
    rgb, _ = c.done(); rgb = X.enrich_set(rgb)
    col = NEON if kind == 0 else (80, 170, 255)
    rgb = neon_sign(rgb, "Rosalind's" if kind == 0 else "Studio Nine", 530, 720, 120, col)
    rgb = neon_sign(rgb, "OPEN", 1150, 940, 56, (255, 90, 70) if kind == 0 else (90, 240, 200), F_SANS_B, 0.9)
    m = np.zeros(rgb.shape[:2], np.float32); m[2160:2400, 300:800] = 1; rgb = glow(rgb, m, col, 60, 0.25)   # neon on the wet street
    rgb = light_pool(rgb, 530, 1150, 600, 700, (70, 40, 20), 0.6)
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32); night = np.clip(1 - ((yy - 1200) / 1600) ** 2, 0.55, 1)[..., None]
    return (rgb * night).astype(np.uint8)

# ---------------------------------------------------------------- close-up pieces
@functools.lru_cache(maxsize=4)
def photo_card(who="ros"):
    """a glossy instant photo: the stylist seen through her own front window at night, neon letters across the glass. 420 x 500"""
    c = Canvas(420, 500); c.shape([(0, 0), (420, 0), (420, 500), (0, 500)], (242, 240, 232), 2.0, smooth=False)
    rect(c, 26, 26, 394, 394, (40, 30, 50), 1.4); rgb, a = c.done()
    look = ROS if who == "ros" else NEXT
    spr, sa = R.person(look, "cut", "down", "closed", (0.2, 0.6), "neutral")
    crop, ca = spr[0:1100, 0:1000], sa[0:1100, 0:1000]; crop, ca = scale_spr(crop, ca, 330 / 1000)
    bg = rgb[26:394, 26:394].copy(); bg[:] = (70, 54, 76) if who == "ros" else (50, 70, 96)
    bg = light_pool(bg, 180, 120, 260, 260, (90, 60, 30), 1.0); comp(bg, crop, ca, 19, 24)
    bg = neon_sign(bg, "s'dnilasoR" if who == "ros" else "eniN oidutS", 184, 36, 44, NEON if who == "ros" else (80, 170, 255))   # seen from outside: backwards
    for k in range(2): cv2.line(bg, (20 + k * 30, 368), (120 + k * 30, 0), (200, 200, 220), 1, cv2.LINE_AA)
    rgb[26:394, 26:394] = (bg.astype(np.float32) * 0.9).astype(np.uint8)
    return rgb, a

@functools.lru_cache(maxsize=4)
def hand_photo(who="ros"):
    """close-up layer 1200 x 2000: long thin olive fingers holding the photo out; the client's black hair and cape fill the background"""
    bgl = build_mirror_view() if who == "ros" else build_mirror_view(0.25)
    bg = cv2.GaussianBlur(cv2.resize(bgl[600:2000, 200:1200], (1200, 2000)), (0, 0), 9)
    if who != "ros": bg = (bg.astype(np.float32) * np.array([0.7, 0.85, 1.25])).clip(0, 255).astype(np.uint8)
    c = Canvas(1200, 2000); r = np.random.default_rng(31)
    # the client looming behind: hair curtain on the left, cape below
    c.shape([(-40, 1300), (700, 1300), (820, 2000), (-40, 2000)], CAPE, 2.4)
    _hair_curtain(c, 300, -60, 2040, 260, 330, r, gap=0.0)
    rgb, a = c.done(); out = bg.copy(); comp(out, rgb, a, 0, 0)
    pr, pa = photo_card(who); pr, pa = scale_spr(pr, pa, 1.45); px, py = 430, 640
    out = comp(out, (pr * 0 + 0).astype(np.uint8), cv2.GaussianBlur(pa, (0, 0), 14) * 0.5, px + 26, py + 34)   # soft shadow
    comp(out, pr, pa, px, py)
    c = Canvas(1200, 2000)   # the hand: a black sleeve from the lower right, a thin olive hand, a too-long thumb across the white border, fingertips curling round the edge
    pw, ph = int(420 * 1.45), int(500 * 1.45); bx, by = px + pw, py + ph
    c.shape([(1260, 2040), (1260, 1500), (bx + 120, by - 10), (bx - 40, by + 120), (bx + 60, 2040)], CAPE, 2.4)                     # sleeve
    c.shape([(bx + 120, by - 10), (bx + 40, by - 150), (bx - 90, by - 120), (bx - 150, by - 30), (bx - 40, by + 120)], CL_SKIN, 2.2)   # back of the hand
    c.stroke([(bx + 20, by - 110), (bx - 60, by - 60)], 1.4, sh(CL_SKIN, 0.7)); c.stroke([(bx + 50, by - 60), (bx - 30, by - 10)], 1.4, sh(CL_SKIN, 0.7))
    th = [(bx - 120, by - 60), (bx - 260, by - 120), (bx - 420, by - 150), (bx - 450, by - 130), (bx - 430, by - 108), (bx - 270, by - 76), (bx - 150, by - 6)]
    c.shape(th, CL_SKIN, 2.2); c.shape([(bx - 452, by - 132), (bx - 410, by - 146), (bx - 404, by - 118), (bx - 434, by - 108)], (70, 34, 44), 1.2)   # dark nail
    c.stroke([(bx - 300, by - 110), (bx - 296, by - 90)], 1.2, sh(CL_SKIN, 0.65)); c.stroke([(bx - 200, by - 92), (bx - 196, by - 66)], 1.2, sh(CL_SKIN, 0.65))
    for k in range(3):   # fingertips curling round the right edge from behind
        y = by - 330 + k * 70
        c.shape([(bx - 6, y), (bx + 40, y - 6), (bx + 60, y + 20), (bx + 30, y + 46), (bx - 6, y + 40)], sh(CL_SKIN, 0.9), 2.0)
        c.shape([(bx - 30, y + 6), (bx - 4, y + 2), (bx - 2, y + 36), (bx - 28, y + 38)], (70, 34, 44), 1.2)
    rgb, a = c.done(); comp(out, rgb, a, 0, 0)
    return out

@functools.lru_cache(maxsize=8)
def cut_close(grow=0.0, op=1.0):
    """close-up 1200 x 2000: a curtain of black hair, Rosalind's deep-brown hand with the shears closing across it; grow = hair lower again"""
    c = Canvas(1200, 2000); r = np.random.default_rng(41)
    rect(c, 0, 0, 1200, 2000, (90, 70, 80), 0)
    bottom = 1250 + 500 * grow
    c.shape([(140, -40), (1060, -40), (1080, bottom - 40), (980, bottom + 10), (880, bottom - 30), (760, bottom + 30), (640, bottom - 20), (520, bottom + 20), (400, bottom - 40), (280, bottom + 10), (120, bottom - 30)], CL_HAIR, 2.4)
    _hair_strokes(c, 150, 1050, -40, bottom - 30, r, 260, [(50, 48, 60), (64, 62, 76), (36, 34, 42), (80, 78, 94)], (1.0, 3.0), 4)
    for k in range(5): c.stroke([(260 + k * 170, -40), (270 + k * 170, bottom - 100)], 4, (96, 94, 112))
    rect(c, 0, 1500, 1200, 2000, CAPE, 0)
    rgb, a = c.done()
    # the hand + shears (from the right)
    c = Canvas(1200, 2000); sx, sy = 640, 1150
    ang = math.radians(180); s = 3.2
    for k, sg in ((0, 1), (1, -1)):
        b = ang + sg * math.radians(14 * op); ca, sa = math.cos(b), math.sin(b); nx, ny = -sa, ca
        tip = (sx + ca * 130 * s, sy + sa * 130 * s)
        c.shape([(sx + nx * 9 * s, sy + ny * 9 * s), tip, (sx - nx * 6 * s, sy - ny * 6 * s)], (206, 210, 220), 2.4, smooth=False)
        c.stroke([(sx + nx * 4 * s, sy + ny * 4 * s), (tip[0] - ca * 20, tip[1] - sa * 20)], 2.6, (252, 252, 255), smooth=False)
    c.ell((sx - 16, sy - 16, sx + 16, sy + 16), (120, 120, 130), 2.0)
    for k, dy in ((0, -70), (1, 80)):
        c.stroke([(sx, sy), (sx + 150, sy + dy)], 14, (190, 194, 204)); c.ell((sx + 130, sy + dy - 40, sx + 220, sy + dy + 40), None, 12, (190, 194, 204))
    SKN = ROS.skin
    c.shape([(1240, 1000), (900, 1040), (820, 1110), (840, 1260), (930, 1300), (1240, 1320)], SKN, 2.4)                    # hand
    for k in range(3): c.shape([(880, 1050 + k * 50), (770 - k * 8, 1062 + k * 54), (762 - k * 8, 1092 + k * 54), (880, 1094 + k * 50)], SKN, 2.0)
    c.shape([(900, 1240), (800, 1250), (796, 1280), (900, 1292)], SKN, 2.0)
    c.shape([(1240, 1240), (1040, 1260), (1060, 1330), (1240, 1360)], (118, 34, 48), 2.2)                                     # burgundy sleeve
    for k in range(3): c.stroke([(900, 1080 + k * 50), (930, 1100 + k * 50)], 1.6, sh(SKN, 0.6))
    c.stroke([(1000, 1060), (1060, 1180), (1010, 1290)], 1.4, sh(SKN, 0.7))
    hr, ha = c.done(); comp(rgb, hr, ha, 0, 0)
    return rgb

@functools.lru_cache(maxsize=8)
def blade_close(ext=0.0):
    """close-up 1200 x 2000: the Tress's hand, a knot of every colour of hair, scissor blades sliding out of it (ext 0..1)"""
    bg = cv2.GaussianBlur(cv2.resize(build_mirror_view()[900:1900, 700:1400], (1200, 2000)), (0, 0), 12)
    bg = (bg * 0.55).astype(np.uint8)
    c = Canvas(1200, 2000); r = np.random.default_rng(51)
    arm = [(-40, 200), (300, 360), (560, 760), (700, 1000), (560, 1160), (420, 920), (200, 620), (-40, 520)]
    c.shape(arm, (44, 34, 30), 2.4); _textured(c, arm, r, 2600, HAIR_PAL, (30, 90), (1.6, 3.6))
    knot = [(480, 900), (640, 860), (760, 980), (720, 1140), (560, 1180), (450, 1060)]
    c.shape(knot, (44, 34, 30), 2.4); _textured(c, knot, r, 1200, HAIR_PAL, (20, 60), (1.6, 3.4)); _fringe(c, knot, r, 160, HAIR_PAL, (20, 60))
    for k in range(4):
        _blade(c, (560 + k * 50, 1120 + k * 6), 100 - k * 12, 90 + 640 * ext, 34)
    _fringe(c, arm, r, 260, HAIR_PAL, (20, 70))
    rgb, a = c.done(); comp(bg, rgb, a, 0, 0)
    return bg

@functools.lru_cache(maxsize=12)
def hands_turn(p=0.0, seed=0):
    """close-up 1200 x 2000: Rosalind's open hands, palms up; from the fingertips the skin is coming apart into loose hair (p 0..1)"""
    bg = cv2.GaussianBlur(cv2.resize(build_room()[900:2100, 0:1400], (1200, 2000)), (0, 0), 14); bg = (bg * 0.6).astype(np.uint8)
    c = Canvas(1200, 2000); SKN = ROS.skin
    hands = []
    for s in (-1, 1):
        cx = 600 + s * 230
        palm = [(cx - 150, 1300), (cx + 150, 1300), (cx + 170, 1080), (cx + 120, 980), (cx - 120, 980), (cx - 170, 1080)]
        c.shape([(cx - 140, 1280), (cx + 140, 1280), (cx + 150, 2040), (cx - 150, 2040)], (118, 34, 48), 2.4)        # sleeves
        c.shape(palm, SKN, 2.4); c.shape([(cx - 60, 1060), (cx + 60, 1040), (cx + 40, 1180), (cx - 50, 1190)], sh(SKN, 1.15), 0)
        fings = []
        for k in range(4):
            fx = cx - 105 + k * 70; ln = 260 - abs(k - 1.5) * 40
            f = [(fx - 28, 990), (fx - 24, 990 - ln), (fx, 990 - ln - 26), (fx + 24, 990 - ln), (fx + 28, 990)]; c.shape(f, SKN, 2.2); fings.append(f)
        th = [(cx - s * 150, 1130), (cx - s * 250, 1000), (cx - s * 270, 960), (cx - s * 230, 950), (cx - s * 140, 1040)]; c.shape(th, SKN, 2.2)
        c.stroke([(cx - 110, 1180), (cx + 30, 1110), (cx + 120, 1150)], 1.6, sh(SKN, 0.6))
        hands.append((palm, fings, th))
    rgb, a = c.done(); out = bg.copy(); comp(out, rgb, a, 0, 0)
    if p > 0:   # hair texture eats the hands from the fingertips down; loose strands lift off
        c = Canvas(1200, 2000); r = np.random.default_rng(seed)
        ylim = 640 + 720 * p
        for palm, fings, th in hands:
            for f in fings + [th, palm]:
                cl = [(x, y) for x, y in f]
                _textured(c, cl, r, 260, HAIR_PAL[:12], (16, 44), (1.4, 3.0))
        hr, ha = c.done(); yy = np.arange(2000)[:, None]; ha = ha * np.clip((ylim - yy) / 120, 0, 1); comp(out, hr, ha, 0, 0)
    return out
