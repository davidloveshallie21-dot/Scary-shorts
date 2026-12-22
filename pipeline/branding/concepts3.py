"""Round 3 mascot concepts: The Peeker, The Eyeless Smiler, The Tall Neighbor, Under the Bed.
Drawn with soft shading (blurred light/shadow layers) instead of flat fills. usage: python3 concepts3.py outdir"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from rt2 import spline

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
S, K = 800, 2
Z = S * K
INK = (10, 8, 10)
rng = np.random.default_rng(11)

def P(pts): return [(x * K, y * K) for x, y in pts]
def new(col): return Image.new("RGB", (Z, Z), col)

def radial(cx, cy, r, inner, outer):
    yy, xx = np.mgrid[0:Z, 0:Z].astype(np.float32) / K
    t = np.clip(np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1)[..., None]
    return Image.fromarray((np.array(inner) * (1 - t) + np.array(outer) * t).astype(np.uint8))

def soft(im, pts, col, blur, alpha=1.0, ell=False):
    """paint a blurred shape (for shading / glow)"""
    m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
    (d.ellipse if ell else d.polygon)(P(spline(pts, True, 10) if len(pts) > 3 else pts) if not ell else [p * K for p in pts], fill=int(255 * alpha))
    m = m.filter(ImageFilter.GaussianBlur(blur * K))
    im.paste(Image.new("RGB", im.size, col), (0, 0), m)

def shape(im, pts, col, w=3, ell=False, smooth=None):
    d = ImageDraw.Draw(im)
    if ell: d.ellipse([p * K for p in pts], fill=col, outline=INK, width=w * K); return
    if smooth is None: smooth = len(pts) > 4          # rectangles and triangles stay crisp; organic shapes get curves
    q = spline(pts, True, 12) if smooth else pts
    d.polygon(P(q), fill=col, outline=INK if w else None, width=max(w, 1) * K if w else 0)

def line(im, pts, col, w):
    ImageDraw.Draw(im).line(P(pts), fill=col, width=int(w * K), joint="curve")

def done(im, grain=5, vign=0.55):
    a = np.array(im.resize((S, S), Image.LANCZOS)).astype(np.float32)
    yy, xx = np.mgrid[0:S, 0:S]; v = 1 - vign * np.clip(((xx - 400) / 540) ** 2 + ((yy - 400) / 540) ** 2, 0, 1)
    a = a * v[..., None] + rng.normal(0, grain, a.shape[:2])[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

SKIN, SKIN_S, SKIN_D = (206, 208, 200), (150, 154, 150), (96, 100, 100)

# 1. THE PEEKER: half a long pale face + four long fingers around a door frame ---------------
def peeker():
    im = radial(250, 380, 620, (40, 38, 46), (8, 8, 12))                       # dim hallway light falling from the left
    shape(im, [(470, 0), (800, 0), (800, 800), (470, 800)], (20, 16, 18), 0)    # the dark room behind the door
    # the face (left half visible, the rest hidden behind the frame)
    face = [(520, 180), (470, 210), (436, 290), (428, 400), (440, 520), (470, 600), (520, 640), (560, 640), (560, 180)]
    shape(im, face, SKIN, 3)
    soft(im, [(520, 190), (560, 190), (560, 640), (510, 630), (530, 400)], SKIN_D, 30, 0.85)      # shadow toward the frame
    soft(im, [(450, 260), (480, 230), (490, 420), (456, 440)], (236, 238, 230), 18, 0.6)        # cheek highlight
    # one huge black eye, glint, faint brow ridge
    shape(im, [(452, 344), (474, 306), (520, 292), (562, 310), (562, 372), (520, 400), (474, 392)], (6, 6, 8), 2)
    shape(im, [484, 318, 500, 334], (230, 232, 236), 0, ell=True)
    soft(im, [(450, 300), (560, 280), (560, 300), (452, 316)], SKIN_D, 8, 0.8)
    # thin, too-long mouth slit starting to smile
    line(im, [(468, 520), (500, 532), (540, 536), (560, 534)], (40, 20, 22), 4)
    # door frame (painted wood) in front of the face
    shape(im, [(560, 0), (610, 0), (610, 800), (560, 800)], (92, 72, 58), 3)
    line(im, [(574, 0), (574, 800)], (120, 96, 78), 3); line(im, [(600, 0), (600, 800)], (60, 46, 38), 3)
    # four long fingers curling around the frame, too many knuckles
    for k, (y, L) in enumerate(((150, 120), (190, 150), (232, 140), (274, 104))):
        x0 = 610
        f = [(x0, y - 10), (x0 - L * 0.4, y - 16), (x0 - L * 0.75, y - 10), (x0 - L, y - 2), (x0 - L - 8, y + 6), (x0 - L, y + 13),
             (x0 - L * 0.75, y + 8), (x0 - L * 0.4, y + 9), (x0, y + 12)]
        shape(im, [(px, py) for px, py in f], SKIN, 3)
        for kn in (0.3, 0.55, 0.8): line(im, [(x0 - L * kn, y - 6), (x0 - L * kn - 2, y + 6)], SKIN_S, 1.6)
        shape(im, [(x0 - L - 4, y - 1), (x0 - L - 14, y + 4), (x0 - L - 4, y + 9)], (60, 56, 54), 1)    # dark nail
    return done(im)

# 2. THE EYELESS SMILER: a smooth face whose only feature is sharp teeth ---------------------
def smiler():
    im = radial(400, 380, 560, (34, 24, 28), (6, 5, 7))
    soft(im, [190, 120, 610, 720], (60, 40, 44), 60, 1, ell=True)                                  # aura
    shape(im, [(400, 120), (530, 150), (600, 280), (596, 450), (548, 600), (470, 690), (400, 710), (330, 690), (252, 600), (204, 450), (200, 280), (270, 150)], SKIN, 3)   # head
    soft(im, [(214, 400), (330, 160), (250, 130), (214, 300)], SKIN_D, 40, 0.5)
    soft(im, [(560, 420), (586, 300), (586, 560), (520, 680)], SKIN_D, 40, 0.8)
    soft(im, [(300, 200), (390, 170), (400, 300), (310, 330)], (240, 242, 236), 30, 0.55)
    # faint sockets where eyes should be (just smooth skin dents)
    for ex in (330, 470): soft(im, [ex - 50, 310, ex + 50, 370], SKIN_S, 14, 0.9, ell=True)
    # the mouth: stretched far too wide, full of thin needle teeth
    mouth = [(236, 470), (300, 450), (400, 444), (500, 450), (564, 470), (540, 540), (470, 590), (400, 604), (330, 590), (260, 540)]
    shape(im, mouth, (40, 6, 10), 3)
    soft(im, [(270, 470), (530, 470), (500, 560), (300, 560)], (90, 14, 20), 26, 0.6)
    for k in range(16):                                                                          # upper needles
        x = 250 + k * 19.5; y = 452 + abs(x - 400) * 0.1; L = 36 + (k * 13 % 23)
        shape(im, [(x - 7, y), (x + 7, y), (x + 1, y + L)], (242, 238, 226), 1)
    for k in range(14):                                                                          # lower needles
        x = 280 + k * 18; y = 590 - abs(x - 400) * 0.25; L = 30 + (k * 11 % 19)
        shape(im, [(x - 6, y), (x + 6, y), (x, y - L)], (220, 214, 200), 1)
    return done(im)

# 3. THE TALL NEIGHBOR: far too tall, head tilted, under a streetlight ------------------------
def neighbor():
    im = radial(400, 300, 700, (30, 34, 44), (6, 7, 10))
    shape(im, [(0, 640), (800, 640), (800, 800), (0, 800)], (22, 22, 24), 0)                     # road
    line(im, [(0, 700), (800, 700)], (70, 66, 50), 3)
    # streetlight + cone of light
    soft(im, [(560, 140), (720, 640), (380, 640)], (120, 110, 80), 30, 0.55)
    shape(im, [(586, 120), (598, 120), (598, 640), (586, 640)], (40, 40, 42), 2)
    shape(im, [(530, 110), (600, 104), (600, 124), (530, 128)], (50, 50, 52), 2)
    soft(im, [524, 112, 556, 140], (255, 230, 160), 10, 1, ell=True)
    # the figure: very tall, thin, old dark suit, arms too long, head tilted sideways
    cx = 360
    shape(im, [(cx - 30, 640), (cx - 26, 420), (cx + 26, 420), (cx + 30, 640)], (18, 18, 22), 2)   # legs
    shape(im, [(cx - 44, 430), (cx - 52, 230), (cx - 30, 200), (cx + 30, 200), (cx + 52, 230), (cx + 44, 430)], (24, 24, 30), 2)   # jacket
    shape(im, [(cx - 10, 204), (cx + 10, 204), (cx + 6, 300), (cx - 6, 300)], (200, 196, 186), 1)   # shirt
    for sx in (-1, 1):                                                                              # long arms past the knees
        shape(im, [(cx + sx * 46, 236), (cx + sx * 62, 240), (cx + sx * 66, 560), (cx + sx * 52, 560)], (24, 24, 30), 2)
        shape(im, [(cx + sx * 50, 556), (cx + sx * 68, 556), (cx + sx * 70, 620), (cx + sx * 60, 630), (cx + sx * 50, 610)], SKIN, 1)
    # neck bent at a wrong angle, smooth tilted face, two small black eyes
    shape(im, [(cx - 8, 204), (cx + 8, 204), (cx + 30, 170), (cx + 18, 160)], SKIN, 1)
    shape(im, [(cx + 4, 120), (cx + 40, 96), (cx + 80, 100), (cx + 96, 140), (cx + 74, 182), (cx + 30, 190), (cx + 2, 160)], SKIN, 2)
    soft(im, [(cx + 50, 110), (cx + 90, 140), (cx + 60, 180)], SKIN_D, 12, 0.7)
    shape(im, [cx + 22, 132, cx + 32, 144], (8, 8, 10), 0, ell=True); shape(im, [cx + 52, 124, cx + 62, 136], (8, 8, 10), 0, ell=True)
    # a small house + lit window to show the scale
    shape(im, [(60, 470), (220, 470), (220, 640), (60, 640)], (28, 26, 30), 2)
    shape(im, [(40, 470), (140, 400), (240, 470)], (34, 30, 34), 2)
    shape(im, [(100, 520), (150, 520), (150, 570), (100, 570)], (220, 190, 110), 2)
    soft(im, [(100, 520), (150, 520), (150, 570), (100, 570)], (160, 120, 50), 30, 0.5)
    return done(im)

# 4. UNDER THE BED: two eyes and long fingers sliding out of the dark under a bed ------------
def underbed():
    im = radial(400, 200, 700, (44, 40, 52), (10, 10, 14))
    shape(im, [(0, 600), (800, 600), (800, 800), (0, 800)], (40, 30, 26), 0)                      # floorboards
    for y in (640, 690, 750): line(im, [(0, y), (800, y)], (30, 22, 20), 2)
    shape(im, [(40, 300), (760, 300), (760, 470), (40, 470)], (120, 128, 150), 3)                   # mattress/blanket
    soft(im, [(40, 420), (760, 420), (760, 470), (40, 470)], (70, 74, 90), 12, 0.9)
    for x in range(80, 760, 90): line(im, [(x, 470), (x + 20, 520)], (100, 106, 126), 3)           # blanket fringe
    shape(im, [(40, 470), (760, 470), (760, 600), (40, 600)], (4, 4, 6), 0)                         # the dark gap
    shape(im, [(40, 470), (64, 470), (64, 640), (40, 640)], (70, 52, 40), 2); shape(im, [(736, 470), (760, 470), (760, 640), (736, 640)], (70, 52, 40), 2)
    # two pale eyes in the dark
    for ex in (330, 430):
        soft(im, [ex - 30, 520, ex + 30, 556], (200, 210, 190), 10, 0.7, ell=True)
        shape(im, [ex - 20, 528, ex + 20, 548], (236, 240, 226), 0, ell=True)
        shape(im, [ex - 4, 530, ex + 4, 546], (10, 10, 10), 0, ell=True)
    # long fingers reaching out across the floor
    for k, (y, L) in enumerate(((600, 150), (622, 190), (646, 176), (670, 130))):
        x0 = 470 + k * 6
        f = [(x0, y - 8), (x0 + L * 0.4, y - 12), (x0 + L * 0.75, y - 6), (x0 + L, y + 2), (x0 + L + 8, y + 8), (x0 + L, y + 14),
             (x0 + L * 0.75, y + 10), (x0 + L * 0.4, y + 10), (x0, y + 10)]
        shape(im, f, SKIN, 2)
        shape(im, [(x0 + L + 2, y + 2), (x0 + L + 14, y + 8), (x0 + L + 2, y + 14)], (60, 56, 54), 1)
    # a small child's slipper left on the floor for scale/story
    shape(im, [(200, 660), (290, 650), (300, 680), (210, 692)], (190, 80, 90), 2)
    return done(im)

panels = [("1  THE PEEKER", peeker()), ("2  THE EYELESS SMILER", smiler()), ("3  THE TALL NEIGHBOR", neighbor()), ("4  UNDER THE BED", underbed())]
sheet = Image.new("RGB", (2 * S + 60, 2 * S + 180), (12, 12, 14)); d = ImageDraw.Draw(sheet); f = ImageFont.truetype(ANTON, 46)
for i, (lab, im) in enumerate(panels):
    x, y = 20 + (i % 2) * (S + 20), 20 + (i // 2) * (S + 80)
    sheet.paste(im, (x, y + 60)); d.text((x + 10, y), lab, font=f, fill=(236, 230, 214))
    im.save(f"{OUT}/mascot3-{lab[0]}.png")
sheet.save(f"{OUT}/mascot-round3.jpg", quality=90)
print("ok")
