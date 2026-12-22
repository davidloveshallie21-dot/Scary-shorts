"""Round 2: three upgraded versions of 'The Grin' mascot with distinctive features. usage: python3 concepts2.py outdir"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
from rt2 import Canvas

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
S = 800
CLOAK, CLOAK_D, CLOAK_L, VOID = (44, 38, 46), (30, 26, 32), (78, 68, 76), (6, 5, 7)
WAX, WAX_S = (236, 226, 198), (196, 180, 150)
rng = np.random.default_rng(7)

def glow(arr, pts, col, rad):
    yy, xx = np.mgrid[0:S, 0:S]; out = arr.astype(np.float32)
    for (x, y) in pts:
        out += np.exp(-(((xx - x) / rad[0]) ** 2 + ((yy - y) / rad[1]) ** 2))[..., None] * np.array(col, np.float32)
    return out.clip(0, 255)

def finish(c, lights, vign=0.5):
    a = np.array(c.im.resize((S, S), Image.LANCZOS))[..., :3].astype(np.float32)
    for pts, col, rad in lights: a = glow(a, pts, col, rad)
    yy, xx = np.mgrid[0:S, 0:S]; v = 1 - vign * np.clip(((xx - 400) / 520) ** 2 + ((yy - 400) / 520) ** 2, 0, 1)
    a = a * v[..., None] + rng.normal(0, 4, a.shape[:2])[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def tattered_hood(c, P, patches=True):
    """hood + shoulders with ragged edges, fold lines, stitched patches"""
    hem = [(-260, 470)]
    for k in range(14):
        x = -260 + k * 40; hem += [(x + 20, 430 + (k % 3) * 14), (x + 40, 470 - (k % 2) * 22)]
    c.shape(P([(-250, 300), (-200, 170), (-120, 110), (120, 110), (200, 170), (250, 300)] + hem[::-1]), CLOAK, 2.6)
    for x in (-170, -90, 80, 170): c.stroke(P([(x * 0.7, 150), (x, 440)]), 1.8, CLOAK_D)
    c.shape(P([(-166, 150), (-182, 6), (-156, -126), (-80, -214), (-8, -262), (10, -300), (24, -258), (80, -206), (156, -114), (182, 18), (168, 150), (60, 180), (-60, 180)]), CLOAK, 2.8)   # pointed tip
    c.stroke(P([(-140, -116), (-70, -196), (0, -244)]), 4, CLOAK_L); c.stroke(P([(140, -108), (160, 4), (160, 126)]), 3, CLOAK_L)
    # ragged hood opening
    c.shape(P([(-104, 132), (-110, 0), (-96, -60), (-80, -98), (-50, -126), (-14, -138), (24, -132), (56, -112), (86, -66), (100, 0), (104, 132), (70, 124), (40, 146), (10, 128), (-20, 148), (-52, 126)]), VOID, 2.0)
    if patches:
        c.shape(P([(110, -40), (156, -50), (160, 6), (114, 14)]), (58, 46, 50), 1.6, smooth=False)                   # patch
        for t in range(5): y = -44 + t * 12; c.stroke(P([(106, y), (118, y + 4)]), 1.4, (170, 150, 120), smooth=False)   # stitches
        c.shape(P([(-200, 260), (-150, 250), (-146, 300), (-196, 306)]), (54, 42, 48), 1.6, smooth=False)
        for t in range(4): x = -198 + t * 14; c.stroke(P([(x, 252), (x + 4, 262)]), 1.4, (170, 150, 120), smooth=False)

def wax_grin(c, P, cx=0, cy=56, w=92, drip=True, crooked=0.0):
    """a wide grin whose teeth are drips of candle wax"""
    top = []; n = 12
    for k in range(n + 1):
        x = cx - w + 2 * w * k / n; y = cy - 10 + 0.0028 * (x - cx) ** 2 * -1 + crooked * (x - cx) * 0.18
        top.append((x, y))
    c.shape(P(top + [(cx + w * 0.7, cy + 46), (cx, cy + 62), (cx - w * 0.7, cy + 46)]), (24, 8, 10), 1.8)       # mouth cavity
    for k in range(n):                                                                                                 # dripping wax teeth
        (x0, y0), (x1, y1) = top[k], top[k + 1]; xm = (x0 + x1) / 2; ln = 24 + (k * 7 % 13) + (10 if drip and k % 3 == 1 else 0)
        c.shape(P([(x0 + 1, y0), (x1 - 1, y1), (xm + 4, y0 + ln * 0.7), (xm, y0 + ln), (xm - 4, y0 + ln * 0.7)]), WAX, 1.2)
    for k in range(n):                                                                                                 # bottom teeth
        x = cx - w * 0.68 + k * (w * 1.36 / (n - 1)); y = cy + 44 - 0.0016 * (x - cx) ** 2
        if k % 2 == 0: c.shape(P([(x - 5, y + 6), (x + 5, y + 6), (x, y - 12)]), WAX_S, 1.0)

def fangs(c, P, cx=0, cy=50, w=96, gap=14, tilt=0.0):
    """sparse, uneven, curved needle fangs in an open dark mouth: two long canines, gaps between teeth"""
    open_h = 70 + gap
    # mouth: a dark wedge, slightly open
    c.shape(P([(cx - w, cy + tilt * -w), (cx - w * 0.4, cy - 8), (cx + w * 0.4, cy - 8 + tilt * w * 0.4), (cx + w, cy + tilt * w),
               (cx + w * 0.7, cy + open_h * 0.8), (cx, cy + open_h), (cx - w * 0.7, cy + open_h * 0.8)]), (34, 6, 8), 0)
    def tooth(x, y, L, wd, down, bend, col):
        sgn = 1 if down else -1
        c.shape(P([(x - wd, y), (x + wd, y), (x + wd * 0.3 + bend * 0.5, y + sgn * L * 0.6), (x + bend, y + sgn * L), (x - wd * 0.3 + bend * 0.5, y + sgn * L * 0.6)]), col, 1.4)
        c.stroke(P([(x - wd * 0.4, y + sgn * 4), (x - wd * 0.1 + bend * 0.4, y + sgn * L * 0.55)]), 1, (255, 255, 250))
    # upper row: (x offset, length, half width, bend) - long canines at about +-0.45w, gaps between
    for fx, L, wd, b in ((-0.86, 22, 6, 2), (-0.68, 30, 7, -3), (-0.45, 70, 11, 6), (-0.22, 26, 7, 0), (-0.05, 34, 8, -2),
                         (0.14, 28, 7, 2), (0.3, 22, 6, 0), (0.47, 76, 12, -6), (0.7, 32, 7, 3), (0.87, 20, 6, -2)):
        x = cx + fx * w; tooth(x, cy - 4 + tilt * fx * w + abs(fx) * 6, L, wd, True, b, (242, 238, 224))
    # lower row, pointing up, between the upper teeth
    yb = cy + open_h * 0.78
    for fx, L, wd, b in ((-0.6, 26, 7, 3), (-0.33, 40, 9, -3), (-0.12, 22, 6, 2), (0.06, 30, 8, 0), (0.24, 44, 9, 3), (0.58, 24, 7, -2)):
        x = cx + fx * w; tooth(x, yb + tilt * fx * w - abs(fx) * 10, L, wd, False, b, (218, 212, 196))

def flame_eye(c, P, x, y, s=1.0):
    c.shape(P([(x, y - 30 * s), (x + 11 * s, y - 8 * s), (x + 8 * s, y + 6 * s), (x, y + 10 * s), (x - 8 * s, y + 6 * s), (x - 11 * s, y - 8 * s)]), (255, 170, 70), 0)
    c.shape(P([(x, y - 14 * s), (x + 5 * s, y), (x, y + 7 * s), (x - 5 * s, y)]), (255, 246, 214), 0)

def spider_hand(c, P, x0, y0, side=1):
    bone = (206, 198, 184)
    c.shape(P([(x0 - 30, y0 + 40), (x0 - 34, y0), (x0 + 34, y0), (x0 + 30, y0 + 40)]), bone, 1.8)
    for k in range(4):
        x = x0 - 26 + k * 17; L = 70 + (k in (1, 2)) * 22
        c.stroke(P([(x, y0 + 4), (x - 4 * side, y0 - L * 0.55), (x + 2 * side, y0 - L)]), 7, bone)
        c.stroke(P([(x - 4 * side, y0 - L * 0.55), (x + 2, y0 - L * 0.55 - 2)]), 1, (120, 112, 100), smooth=False)

# G1: flame eyes + wax-drip grin ------------------------------------------------------------
def g1():
    c = Canvas(S, S); c.shape([(0, 0), (S, 0), (S, S), (0, S)], (18, 14, 18), 0, smooth=False)
    cx, cy, s = 400, 350, 1.3; P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    tattered_hood(c, P)
    flame_eye(c, P, -42, -30); flame_eye(c, P, 42, -34, 0.9)
    fangs(c, P)
    for x in (-30, 34):                                                                                               # smoke curling up from the flames
        c.stroke(P([(x, -64), (x - 10, -84), (x + 6, -104), (x - 4, -126)]), 2.2, (90, 84, 86))
    eyes = P([(-42, -26), (42, -30)]); grin = P([(0, 70)])
    return finish(c, [(eyes, (170, 96, 30), (70, 60)), (grin, (60, 50, 34), (120, 50))])

# G2: crooked grin, one side stitched shut ---------------------------------------------------
def g2():
    c = Canvas(S, S); c.shape([(0, 0), (S, 0), (S, S), (0, S)], (16, 16, 20), 0, smooth=False)
    cx, cy, s = 400, 350, 1.3; P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    tattered_hood(c, P)
    # one huge glowing eye, one pinprick
    c.shape(P([(-70, -36), (-48, -58), (-14, -52), (-6, -30), (-28, -14), (-58, -18)]), (236, 240, 226), 0)
    c.ell(P([(-40, -44), (-28, -32)])[0] + P([(-28, -32)])[0], (20, 16, 18), 0)
    c.ell(P([(40, -40)])[0] + P([(52, -28)])[0], (236, 240, 226), 0)
    fangs(c, P, cx=14, cy=44, w=84, tilt=0.12)
    eyes = P([(-38, -36), (46, -34)])
    return finish(c, [(eyes[:1], (100, 120, 110), (60, 40)), (eyes[1:], (100, 120, 110), (16, 16)), (P([(24, 70)]), (50, 50, 44), (100, 44))])

# G3: wide-brim hat over the hood + lantern on a long finger ---------------------------------
def g3():
    c = Canvas(S, S); c.shape([(0, 0), (S, 0), (S, S), (0, S)], (20, 16, 16), 0, smooth=False)
    cx, cy, s = 400, 380, 1.2; P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    tattered_hood(c, P, patches=False)
    c.shape(P([(-250, -150), (-120, -186), (0, -196), (120, -186), (250, -150), (230, -126), (0, -150), (-230, -126)]), (34, 28, 30), 2.4)  # brim
    c.shape(P([(-110, -170), (-96, -270), (-30, -300), (40, -296), (100, -262), (110, -170)]), (38, 32, 34), 2.4)                        # crown
    c.shape(P([(-108, -196), (108, -196), (108, -176), (-108, -176)]), (110, 30, 34), 1.4, smooth=False)                                   # red band
    c.ell(P([(-46, -40)])[0] + P([(-22, -24)])[0], (236, 238, 226), 0); c.ell(P([(22, -42)])[0] + P([(46, -26)])[0], (236, 238, 226), 0)
    fangs(c, P, w=104, gap=18)
    c.stroke(P([(170, 140), (190, 180), (196, 230)]), 7, (206, 198, 184))
    c.stroke(P([(196, 230), (196, 262)]), 2, (30, 30, 30))
    c.shape(P([(164, 262), (228, 262), (236, 350), (156, 350)]), (34, 34, 34), 2.0, smooth=False)
    c.shape(P([(172, 272), (220, 272), (226, 340), (166, 340)]), (255, 196, 110), 1.2, smooth=False)
    flame_eye(c, P, 196, 318, 1.1)
    lan = P([(196, 306)]); eyes = P([(-34, -32), (34, -34)])
    return finish(c, [(lan, (160, 100, 40), (230, 230)), (eyes, (90, 110, 100), (40, 26))])

panels = [("1  FLAME EYES + FANGS", g1()), ("2  ODD EYES + CROOKED FANGS", g2()), ("3  HAT + LANTERN + FANGS", g3())]
sheet = Image.new("RGB", (3 * S + 80, S + 100), (12, 12, 14)); d = ImageDraw.Draw(sheet); f = ImageFont.truetype(ANTON, 44)
for i, (lab, im) in enumerate(panels):
    x = 20 + i * (S + 20); sheet.paste(im, (x, 80)); d.text((x + 10, 18), lab, font=f, fill=(236, 230, 214))
    im.save(f"{OUT}/fangs-{lab[0]}.png")
sheet.save(f"{OUT}/fang-concepts.jpg", quality=90)
print("ok")
