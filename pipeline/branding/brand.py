"""Channel branding in the official style: profile picture (800x800) + banner (2560x1440, text inside the 1546x423 safe area).
usage: python3 brand.py "CANDLEGRIM" outdir   (one-word names split as CANDLE + GRIM, GRIM in red) """
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from rt2 import Canvas

NAME = sys.argv[1] if len(sys.argv) > 1 else "CANDLEGRIM"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/home/claude"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
rng = np.random.default_rng(13)

def glow(rgb, pts, col, rad):
    h, w = rgb.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; out = rgb.astype(np.float32)
    for (x, y) in pts:
        g = np.exp(-(((xx - x) / rad[0]) ** 2 + ((yy - y) / rad[1]) ** 2))[..., None]
        out += g * np.array(col, np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

def archivist(c, cx, cy, s, candle=True):
    """hooded keeper of the archive: deep hood with only two pale eyes, ragged cloak, bony hand holding a candle"""
    P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    cloak = (46, 40, 44); cloak_l = (70, 60, 62); void = (8, 7, 9)
    # cloak body, ragged hem
    c.shape(P([(-120, 60), (-210, 260), (-260, 520), (-230, 560), (-200, 530), (-170, 572), (-130, 540), (-90, 580), (-40, 548), (0, 584), (40, 548), (90, 580), (130, 540), (170, 572), (200, 530), (230, 560), (260, 520), (210, 260), (120, 60)]), cloak, 2.4)
    for x in (-150, -70, 60, 150): c.stroke(P([(x * 0.6, 120), (x, 540)]), 1.6, (32, 28, 30))
    # hood
    c.shape(P([(-156, 140), (-172, 0), (-146, -128), (-70, -214), (6, -262), (70, -214), (146, -118), (172, 10), (158, 140), (60, 170), (-60, 170)]), cloak, 2.6)
    c.shape(P([(-92, 118), (-100, -6), (-74, -96), (-14, -136), (44, -116), (86, -36), (94, 118), (40, 134), (-40, 134)]), void, 2.0)   # opening
    c.stroke(P([(-130, -120), (-62, -200), (6, -246)]), 4, cloak_l); c.stroke(P([(130, -110), (150, 0), (150, 120)]), 3, cloak_l)
    for x in (-110, 110): c.stroke(P([(x, 150), (x * 1.5, 260)]), 1.6, (30, 26, 28))                                                                               # rim light
    # eyes: pale, a little uneven, no pupils
    for (ex, ey, r) in ((-44, -10, 1.0), (44, -14, 0.92)):
        c.shape(P([(ex - 26 * r, ey), (ex - 8, ey - 13 * r), (ex + 18 * r, ey - 8 * r), (ex + 26 * r, ey + 3), (ex + 6, ey + 11 * r), (ex - 16 * r, ey + 8)]), (226, 232, 220), 0)
    if candle:
        # bony hand + candle
        c.shape(P([(-30, 300), (-36, 230), (36, 230), (30, 300)]), (226, 214, 186), 2.0, smooth=False)
        c.shape(P([(-30, 232), (-14, 222), (0, 234), (14, 222), (30, 232), (26, 244), (-26, 244)]), (210, 196, 168), 1.4)   # wax drips at the top
        for x in (-22, 22): c.stroke(P([(x, 240), (x + 2, 262)]), 3, (210, 196, 168))
        c.shape(P([(-70, 300), (-40, 284), (40, 284), (70, 300), (60, 330), (-60, 330)]), (60, 46, 34), 2.0)   # brass holder
        bone = (200, 194, 180)
        c.shape(P([(-62, 326), (62, 326), (70, 360), (30, 384), (-30, 384), (-70, 360)]), bone, 1.8)                 # palm under the holder
        for k in range(4):                                                                                            # long thin fingers curling up over the front
            x = -42 + k * 26; c.shape(P([(x - 9, 350), (x - 10, 318), (x - 4, 306), (x + 4, 306), (x + 10, 318), (x + 9, 350)]), bone, 1.4)
            c.stroke(P([(x - 6, 322), (x + 6, 322)]), 1, (150, 144, 132), smooth=False)
        c.shape(P([(70, 352), (92, 330), (100, 312), (90, 306), (78, 322), (60, 336)]), bone, 1.4)                   # thumb
        c.stroke(P([(0, 226), (0, 214)]), 2, (30, 26, 22))
        c.shape(P([(0, 150), (16, 190), (12, 212), (0, 218), (-12, 212), (-16, 190)]), (255, 200, 110), 0)
        c.shape(P([(0, 176), (8, 198), (0, 212), (-8, 198)]), (255, 244, 210), 0)
    return (cx, cy + 190 * s), [(cx - 44 * s, cy - 12 * s), (cx + 44 * s, cy - 16 * s)]   # flame, eyes

def shelves(c, W, H, x0, x1):
    """tall archive shelving: file boxes with labels, drawers, loose papers"""
    wood, wood_d = (58, 42, 32), (40, 28, 22)
    sw = 520
    for sx in range(x0, x1, sw):
        c.shape([(sx, 0), (sx + sw, 0), (sx + sw, H), (sx, H)], wood_d, 2.4, smooth=False)
        for r, sy in enumerate(range(80, H, 300)):
            c.shape([(sx, sy + 240), (sx + sw, sy + 240), (sx + sw, sy + 262), (sx, sy + 262)], wood, 2.0, smooth=False)
            x = sx + 18
            while x < sx + sw - 90:
                bw = int(rng.integers(70, 130)); bh = int(rng.integers(150, 230))
                tone = rng.integers(0, 3)
                col = [(150, 132, 104), (122, 108, 88), (96, 88, 80)][tone]
                c.shape([(x, sy + 240 - bh), (x + bw, sy + 240 - bh), (x + bw, sy + 240), (x, sy + 240)], col, 2.0, smooth=False)
                c.shape([(x + bw * 0.2, sy + 240 - bh * 0.7), (x + bw * 0.8, sy + 240 - bh * 0.7), (x + bw * 0.8, sy + 240 - bh * 0.5), (x + bw * 0.2, sy + 240 - bh * 0.5)], (222, 214, 194), 1.2, smooth=False)
                c.stroke([(x + bw * 0.3, sy + 240 - bh * 0.62), (x + bw * 0.7, sy + 240 - bh * 0.62)], 1.4, (90, 80, 70), smooth=False)
                c.ell((x + bw / 2 - 7, sy + 240 - bh * 0.28 - 7, x + bw / 2 + 7, sy + 240 - bh * 0.28 + 7), (40, 34, 30), 1)
                x += bw + int(rng.integers(4, 14))

FLAMES = []
def candle_wall(c, W, H):
    """old stone wall with wooden ledges full of melted candles at different heights (flames collected in FLAMES for glow)"""
    stone, mortar = (44, 40, 42), (28, 25, 27)
    c.shape([(0, 0), (W, 0), (W, H), (0, H)], mortar, 0, smooth=False)
    for r, y in enumerate(range(0, H, 110)):
        off = 0 if r % 2 == 0 else 120
        for x in range(-240 + off, W, 240):
            t = int(rng.integers(-8, 9)); col = tuple(int(v + t) for v in stone)
            c.shape([(x + 6, y + 6), (x + 234, y + 6), (x + 234, y + 104), (x + 6, y + 104)], col, 1.6, smooth=False)
    for ly in (430, 860, 1250):
        c.shape([(0, ly), (W, ly), (W, ly + 34), (0, ly + 34)], (64, 46, 34), 2.2, smooth=False)
        c.shape([(0, ly + 34), (W, ly + 34), (W, ly + 46), (0, ly + 46)], (34, 24, 18), 0, smooth=False)
        x = int(rng.integers(20, 120))
        while x < W - 60:
            n = int(rng.integers(1, 4))
            for k in range(n):
                cw = int(rng.integers(26, 46)); ch = int(rng.integers(60, 230)); cx0 = x + k * (cw + 6)
                wax = [(222, 210, 182), (200, 186, 160), (176, 160, 138)][int(rng.integers(0, 3))]
                c.shape([(cx0, ly - ch), (cx0 + cw, ly - ch), (cx0 + cw, ly), (cx0, ly)], wax, 1.6, smooth=False)
                for dpos in rng.integers(0, cw, 2):                                   # drips
                    dl = int(rng.integers(14, 60)); c.stroke([(cx0 + dpos, ly - ch), (cx0 + dpos, ly - ch + dl)], 5, wax)
                c.shape([(cx0 - 8, ly), (cx0 + cw + 8, ly), (cx0 + cw + 14, ly + 10), (cx0 - 14, ly + 10)], wax, 1.2)   # puddle
                fx, fy = cx0 + cw / 2, ly - ch
                c.stroke([(fx, fy), (fx, fy - 10)], 2, (30, 26, 22))
                if rng.random() < 0.82:                                                # a few are blown out
                    c.shape([(fx, fy - 46), (fx + 9, fy - 22), (fx + 6, fy - 10), (fx, fy - 7), (fx - 6, fy - 10), (fx - 9, fy - 22)], (255, 196, 104), 0)
                    c.shape([(fx, fy - 30), (fx + 4, fy - 16), (fx, fy - 9), (fx - 4, fy - 16)], (255, 246, 214), 0)
                    FLAMES.append((fx, fy - 22))
                else:
                    c.stroke([(fx, fy - 12), (fx + 6, fy - 40), (fx - 4, fy - 70)], 3, (90, 86, 84))   # smoke wisp
            x += n * 52 + int(rng.integers(60, 200))

def title(im, text, cx, cy, size, sub=None):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(ANTON, size)
    words = text.split(" ")
    if len(words) == 1 and text.upper().startswith("CANDLE"):
        first, rest = text[:6], text[6:]
    else:
        first, rest = words[0], " ".join(words[1:])
    sep = "" if " " not in text else " "
    wf = d.textlength(first + sep, font=f); wr = d.textlength(rest, font=f); x = cx - (wf + wr) / 2; y = cy - size * 0.62
    sh = Image.new("L", im.size, 0); sd = ImageDraw.Draw(sh); sd.text((x + 10, y + 14), first + sep + rest, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    c1, c2 = ((236, 230, 214), (200, 30, 34)) if sep == "" else ((196, 28, 32), (236, 230, 214))
    d.text((x, y), first, font=f, fill=c1, stroke_width=7, stroke_fill=(10, 8, 8))
    d.text((x + wf, y), rest, font=f, fill=c2, stroke_width=7, stroke_fill=(10, 8, 8))
    if sub:
        fs = ImageFont.truetype(ANTON, int(size * 0.24)); ws = d.textlength(sub, font=fs)
        d.text((cx - ws / 2, cy + size * 0.58), sub, font=fs, fill=(200, 190, 170), stroke_width=3, stroke_fill=(10, 8, 8))

def grain(a, k=7):
    n = rng.normal(0, k, a.shape[:2])[..., None]; return np.clip(a.astype(np.float32) + n, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ banner 2560 x 1440 (safe area 1546 x 423 in the middle)
W, H = 2560, 1440
c = Canvas(W, H)
candle_wall(c, W, H)
rgb = (np.array(c.im.resize((W, H), Image.LANCZOS))[..., :3].astype(np.float32) * 0.42)
for f in FLAMES:
    rgb = glow(rgb, [f], (70, 42, 16), (150, 120))
    fx, fy = int(f[0]), int(f[1]); rgb[max(fy - 50, 0):fy + 30, max(fx - 14, 0):fx + 14] = np.maximum(rgb[max(fy - 50, 0):fy + 30, max(fx - 14, 0):fx + 14], np.array(c.im.resize((W, H)))[max(fy - 50, 0):fy + 30, max(fx - 14, 0):fx + 14, :3])
cf = Canvas(W, H); fl, eyes = archivist(cf, 1770, 640, 1.18)
fa = np.array(cf.im.resize((W, H), Image.LANCZOS)).astype(np.float32); fm = fa[..., 3:] / 255
rgb = (rgb * (1 - fm) + fa[..., :3] * 0.9 * fm).astype(np.uint8)
rgb = glow(rgb, eyes, (90, 110, 100), (40, 26))
rgb = glow(rgb, [fl], (150, 96, 40), (560, 420)); rgb = glow(rgb, [fl], (120, 90, 50), (120, 110))
yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.55 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2, 0, 1)
rgb = grain((rgb * vig[..., None]).astype(np.uint8))
im = Image.fromarray(rgb)
title(im, NAME, 1120, 690, 210, "ANIMATED HORROR  ·  NEW SHORT DAILY  ·  FULL STORY FRIDAYS")
im.save(f"{OUT}/candlegrim-banner.png")
# safe-area preview
pv = np.array(im).copy(); x0, y0 = (W - 1546) // 2, (H - 423) // 2
cv2.rectangle(pv, (x0, y0), (x0 + 1546, y0 + 423), (0, 255, 0), 3)
Image.fromarray(pv).resize((1280, 720)).save(f"{OUT}/banner-safe-area-preview.jpg", quality=88)

# ------------------------------------------------------------------ profile picture 800 x 800 (shown as a circle)
S = 800
c = Canvas(S, S)
c.shape([(0, 0), (S, 0), (S, S), (0, S)], (20, 18, 22), 0, smooth=False)
fl, eyes = archivist(c, 400, 360, 1.45)
rgb = np.array(c.im.resize((S, S), Image.LANCZOS))[..., :3]
rgb = (rgb.astype(np.float32) * 0.8).astype(np.uint8)
rgb = glow(rgb, eyes, (110, 130, 120), (60, 40))
rgb = glow(rgb, [fl], (170, 104, 40), (300, 260)); rgb = glow(rgb, [fl], (130, 96, 50), (70, 70))
rgb = grain(rgb, 5)
Image.fromarray(rgb).save(f"{OUT}/candlegrim-profile-picture.png")
yy, xx = np.mgrid[0:S, 0:S]; circ = ((xx - S / 2) ** 2 + (yy - S / 2) ** 2) < (S / 2) ** 2
pv = rgb.copy(); pv[~circ] = (255, 255, 255)
Image.fromarray(np.hstack([cv2.resize(pv, (400, 400)), np.full((400, 40, 3), 255, np.uint8), np.pad(cv2.resize(pv, (88, 88)), ((156, 156), (0, 0), (0, 0)), constant_values=255)])).save(f"{OUT}/profile-preview.jpg")
print("ok")
