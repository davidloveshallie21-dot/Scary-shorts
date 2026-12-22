"""Four upgraded hooded-storyteller concepts for the Candlegrim mascot, on one labelled sheet.
usage: python3 concepts.py outdir"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from rt2 import Canvas

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
S = 800
CLOAK, CLOAK_L, VOID = (46, 40, 46), (74, 64, 70), (8, 7, 9)
BONE, WAX = (214, 206, 190), (232, 220, 190)

def glow(arr, pts, col, rad):
    yy, xx = np.mgrid[0:S, 0:S]; out = arr.astype(np.float32)
    for (x, y) in pts:
        out += np.exp(-(((xx - x) / rad[0]) ** 2 + ((yy - y) / rad[1]) ** 2))[..., None] * np.array(col, np.float32)
    return out.clip(0, 255)

def hood(c, cx, cy, s, opening=True):
    P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    c.shape(P([(-230, 420), (-250, 300), (-200, 170), (-120, 110), (120, 110), (200, 170), (250, 300), (230, 420)]), CLOAK, 2.6)        # shoulders/cloak
    c.shape(P([(-160, 150), (-176, 10), (-150, -120), (-74, -206), (4, -256), (72, -206), (150, -112), (176, 16), (162, 150), (60, 176), (-60, 176)]), CLOAK, 2.8)
    c.stroke(P([(-134, -112), (-64, -192), (4, -238)]), 4, CLOAK_L); c.stroke(P([(134, -104), (154, 4), (154, 124)]), 3, CLOAK_L)
    if opening:
        c.shape(P([(-96, 124), (-104, -2), (-76, -92), (-14, -132), (46, -112), (90, -32), (98, 124), (40, 140), (-40, 140)]), VOID, 2.0)
    return P

def candle_hand(c, P, x0, y0, bony=True):
    """a hand (bony or gloved) holding a short dripping candle; returns flame point in canvas coords"""
    c.shape(P([(x0 - 26, y0), (x0 - 30, y0 - 80), (x0 + 30, y0 - 80), (x0 + 26, y0)]), WAX, 2.0, smooth=False)
    for dx, ln in ((-18, 30), (14, 44)): c.stroke(P([(x0 + dx, y0 - 76), (x0 + dx, y0 - 76 + ln)]), 4, WAX)
    hand = BONE if bony else (40, 36, 40)
    c.shape(P([(x0 - 60, y0 - 4), (x0 + 60, y0 - 4), (x0 + 66, y0 + 34), (x0 + 24, y0 + 56), (x0 - 24, y0 + 56), (x0 - 66, y0 + 34)]), hand, 1.8)
    for k in range(4):
        x = x0 - 40 + k * 26; c.shape(P([(x - 9, y0 + 30), (x - 10, y0 - 10), (x, y0 - 22), (x + 10, y0 - 10), (x + 9, y0 + 30)]), hand, 1.4)
    c.stroke(P([(x0, y0 - 80), (x0, y0 - 94)]), 2, (30, 26, 22))
    c.shape(P([(x0, y0 - 160), (x0 + 17, y0 - 118), (x0 + 12, y0 - 98), (x0, y0 - 92), (x0 - 12, y0 - 98), (x0 - 17, y0 - 118)]), (255, 196, 104), 0)
    c.shape(P([(x0, y0 - 134), (x0 + 8, y0 - 110), (x0, y0 - 98), (x0 - 8, y0 - 110)]), (255, 246, 214), 0)
    return P([(x0, y0 - 120)])[0]

def finish(c, lights):
    a = np.array(c.im.resize((S, S), Image.LANCZOS))[..., :3].astype(np.float32)
    for pts, col, rad in lights: a = glow(a, pts, col, rad)
    return Image.fromarray(a.astype(np.uint8))

def bg(c, col=(20, 18, 22)):
    c.shape([(0, 0), (S, 0), (S, S), (0, S)], col, 0, smooth=False)

# A: porcelain-masked lantern keeper ------------------------------------------------------
def concept_a():
    c = Canvas(S, S); bg(c, (16, 20, 22)); cx, cy, s = 400, 360, 1.35
    P = hood(c, cx, cy, s)
    # cracked porcelain mask, carved thin smile
    c.shape(P([(-70, -96), (0, -118), (70, -96), (80, 0), (56, 92), (0, 118), (-56, 92), (-80, 0)]), (236, 232, 222), 2.0)
    for ex in (-34, 34): c.shape(P([(ex - 20, -22), (ex + 20, -26), (ex + 16, -6), (ex - 18, -4)]), VOID, 1.4)
    c.stroke(P([(-40, 52), (-14, 64), (14, 64), (40, 52)]), 2.4, (30, 26, 26))
    c.stroke(P([(20, -110), (8, -70), (30, -40), (14, -6)]), 1.6, (60, 56, 56), smooth=False)   # crack
    # iron lantern with cold green flame
    c.stroke(P([(170, 150), (170, 220)]), 3, (30, 30, 30))
    c.shape(P([(130, 220), (210, 220), (220, 330), (120, 330)]), (34, 36, 36), 2.2, smooth=False)
    c.shape(P([(140, 232), (200, 232), (206, 318), (134, 318)]), (120, 200, 170), 1.2, smooth=False)
    c.shape(P([(170, 250), (182, 280), (178, 300), (170, 306), (162, 300), (158, 280)]), (220, 255, 230), 0)
    fl = P([(170, 280)])[0]; eye = P([(-34, -14), (34, -16)])
    return finish(c, [([fl], (40, 120, 90), (260, 260)), (eye, (70, 140, 120), (30, 20))])

# B: skull in the hood --------------------------------------------------------------------
def concept_b():
    c = Canvas(S, S); bg(c); cx, cy, s = 400, 340, 1.35
    P = hood(c, cx, cy, s)
    c.shape(P([(-58, -86), (0, -108), (58, -86), (70, -20), (52, 40), (30, 70), (-30, 70), (-52, 40), (-70, -20)]), BONE, 2.0)
    for ex in (-28, 28): c.shape(P([(ex - 20, -36), (ex + 20, -36), (ex + 16, -4), (ex - 16, -4)]), VOID, 1.4)
    c.shape(P([(-8, 10), (8, 10), (0, 28)]), VOID, 1.0)
    c.shape(P([(-34, 72), (34, 72), (30, 98), (-30, 98)]), BONE, 1.6, smooth=False)
    for x in range(-24, 30, 12): c.stroke(P([(x, 72), (x, 98)]), 1.4, (60, 54, 50), smooth=False)
    fl = candle_hand(c, P, 0, 330, bony=True); eyes = P([(-28, -20), (28, -20)])
    return finish(c, [([fl], (160, 96, 40), (300, 260)), (eyes, (200, 70, 30), (22, 16))])

# C: the grin ---------------------------------------------------------------------------
def concept_c():
    c = Canvas(S, S); bg(c, (22, 16, 20)); cx, cy, s = 400, 340, 1.35
    P = hood(c, cx, cy, s)
    for (ex, ey) in ((-40, -40), (40, -44)):
        c.shape(P([(ex - 24, ey), (ex - 6, ey - 12), (ex + 18, ey - 7), (ex + 24, ey + 3), (ex + 4, ey + 10), (ex - 14, ey + 8)]), (236, 238, 226), 0)
    teeth = []
    for k in range(11):
        x = -78 + k * 15.6; y = 34 + 0.0042 * x * x * -1 + 22
        teeth += [(x, y), (x + 7.8, y + 16)]
    c.shape(P([(-84, 46)] + teeth + [(86, 46), (60, 92), (0, 108), (-60, 92)]), (236, 232, 220), 1.6)
    fl = candle_hand(c, P, -150, 330, bony=True); eyes = P([(-40, -40), (40, -44)])
    grin = P([(0, 70)])
    return finish(c, [([fl], (150, 90, 40), (260, 240)), (eyes, (90, 110, 100), (34, 22)), (grin, (40, 40, 36), (110, 40))])

# D: crown of melting candles + book of tales ---------------------------------------------
def concept_d():
    c = Canvas(S, S); bg(c); cx, cy, s = 400, 470, 1.05
    P = hood(c, cx, cy, s)
    flames = []
    for k, (x, h) in enumerate(((-100, 90), (-52, 130), (0, 160), (52, 120), (100, 84))):
        base = -248 + abs(x) * 0.9 if x else -256
        c.shape(P([(x - 16, base), (x - 16, base - h), (x + 16, base - h), (x + 16, base)]), WAX, 1.8, smooth=False)
        c.stroke(P([(x + 8, base - h + 4), (x + 10, base + 40 + k * 8)]), 5, WAX)          # wax running down the hood
        c.shape(P([(x, base - h - 56), (x + 11, base - h - 26), (x, base - h - 12), (x - 11, base - h - 26)]), (255, 196, 104), 0)
        flames.append(P([(x, base - h - 30)])[0])
    for (ex, ey) in ((-40, -12), (40, -16)):
        c.shape(P([(ex - 22, ey), (ex - 6, ey - 11), (ex + 16, ey - 7), (ex + 22, ey + 3), (ex + 4, ey + 9), (ex - 14, ey + 7)]), (240, 200, 120), 0)
    # old book of tales held in front
    c.shape(P([(-120, 250), (0, 230), (120, 250), (120, 380), (0, 360), (-120, 380)]), (90, 30, 30), 2.2, smooth=False)
    c.stroke(P([(0, 230), (0, 360)]), 2.4, (40, 14, 14), smooth=False)
    c.shape(P([(-30, 280), (30, 280), (30, 320), (-30, 320)]), (200, 160, 70), 1.4, smooth=False)
    for x in (-110, 110): c.shape(P([(x - 18, 300), (x + 18, 300), (x + 18, 360), (x - 18, 360)]), BONE, 1.4)
    eyes = P([(-40, -12), (40, -16)])
    return finish(c, [(flames, (110, 70, 30), (120, 120)), (eyes, (120, 90, 40), (30, 20))])

panels = [("A  PORCELAIN MASK + LANTERN", concept_a()), ("B  SKULL IN THE HOOD", concept_b()),
          ("C  THE GRIN", concept_c()), ("D  CROWN OF CANDLES + BOOK", concept_d())]
sheet = Image.new("RGB", (2 * S + 60, 2 * S + 180), (12, 12, 14)); d = ImageDraw.Draw(sheet); f = ImageFont.truetype(ANTON, 46)
for i, (lab, im) in enumerate(panels):
    x, y = 20 + (i % 2) * (S + 20), 20 + (i // 2) * (S + 80)
    sheet.paste(im, (x, y + 60)); d.text((x + 10, y), lab, font=f, fill=(236, 230, 214))
    im.save(f"{OUT}/concept-{lab[0].lower()}.png")
sheet.save(f"{OUT}/mascot-concepts.jpg", quality=90)
print("ok")
