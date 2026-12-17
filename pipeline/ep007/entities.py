"""Original supernatural entities (owner request: ghosts must NOT all be 'a pale person').
Each returns (rgb, mask) 1000 x 1500, head center ~(500, 380), drawn in the official style (curves, thin ink, crisp shadows).
  shadow_man(glow)        - hatted silhouette made of smoke, two pinprick eyes
  veiled_bride(smile)     - lace veil hides the face; only a smile shows through when she turns
  drowned(lift)           - soaked, hair hanging over the whole face, pond weed, dripping (lift raises the hair)
  porcelain(crack)        - a doll-faced woman whose glazed face cracks open onto darkness
  horned(glow)            - goat-skull head, tattered robe, a burning sigil on the chest (fictional)
  many_eyes(opened)       - a gaunt figure whose skin opens into eyes, one after another
fx helpers: smoke_edges(spr, t), drips(lay, x, y, t), sigil(...)"""
import functools, math, numpy as np, cv2
from PIL import Image, ImageDraw
from rt2 import Canvas, spline, sh, SS, INK

W_, H_ = 1000, 1500

def _clip(c, outline, fn):
    lay = Image.new("RGBA", c.im.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(lay))
    mk = Image.new("L", c.im.size, 0); ImageDraw.Draw(mk).polygon([(x * SS, y * SS) for x, y in spline(outline)], fill=255)
    c.im.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", c.im.size, 0), mk))

def _S(pts): return [(x * SS, y * SS) for x, y in spline(pts)]

@functools.lru_cache(maxsize=8)
def shadow_man(glow=1.0):
    c = Canvas(W_, H_); B = (10, 10, 14)
    body = [(360, 520), (300, 700), (250, 1100), (220, 1500), (780, 1500), (750, 1100), (700, 700), (640, 520)]
    c.shape(body, B, 0)
    for s in (-1, 1): c.shape([(500 + s * 140, 540), (500 + s * 230, 760), (500 + s * 250, 1180), (500 + s * 200, 1200), (500 + s * 170, 800)], B, 0)   # long arms
    c.ell((400, 270, 600, 520), B); c.shape([(380, 300), (620, 300), (600, 160), (400, 160)], B, 0, smooth=False)          # head + hat crown
    c.shape([(260, 290), (740, 290), (760, 320), (240, 320)], B, 0, smooth=False)                                        # brim
    for (x, y) in ((455, 395), (545, 395)):
        c.ell((x - 9, y - 6, x + 9, y + 6), (255, int(220 * glow), int(200 * glow)))
    return c.done()

def smoke_edges(spr, t, k=1.0):
    """eat away the silhouette edge with moving noise so the figure looks like smoke"""
    rgb, m = spr; h, w = m.shape
    r = np.random.default_rng(int(t * 6)); n = cv2.resize(r.random((h // 24 + 2, w // 24 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    edge = cv2.GaussianBlur(m, (0, 0), 14)
    m2 = np.clip(m * (edge * 1.6 - 0.3 + 0.5 * n * k), 0, 1)
    wisps = np.clip(cv2.GaussianBlur(m, (0, 0), 30) - m * 0.9, 0, 1) * n * 0.6 * k
    return rgb, np.clip(np.maximum(m2, wisps), 0, 1)

@functools.lru_cache(maxsize=8)
def veiled_bride(smile=False):
    c = Canvas(W_, H_); GOWN, GOWN_S = (196, 192, 184), (150, 146, 140); SK = (210, 206, 202)
    gown = [(380, 560), (330, 760), (300, 1000), (220, 1500), (780, 1500), (700, 1000), (670, 760), (620, 560)]
    c.shape(gown, GOWN, 2.4)
    c.shape([(560, 600), (660, 760), (690, 1000), (780, 1500), (640, 1500), (600, 1000)], GOWN_S, 0)
    for k in range(6): c.stroke([(360 + k * 56, 900), (300 + k * 80, 1490)], 1.2, GOWN_S)
    c.shape([(400, 560), (600, 560), (610, 620), (500, 660), (390, 620)], (220, 216, 208), 1.6)                          # lace bodice
    for k in range(9): c.ell((404 + k * 22, 586, 414 + k * 22, 596), GOWN_S)
    c.shape([(440, 470), (560, 470), (566, 560), (434, 560)], SK, 2)                                                    # neck
    c.ell((400, 250, 600, 500), SK, 2.4)
    if smile:  # smile visible through the veil
        c.shape([(436, 430), (470, 446), (500, 450), (530, 446), (564, 430), (540, 456), (500, 466), (460, 456)], (120, 30, 40), 1.4)
    # dead bouquet
    c.shape([(450, 860), (550, 860), (520, 980), (480, 980)], (90, 110, 80), 1.6)
    for (x, y) in ((450, 830), (500, 810), (550, 830), (475, 860), (525, 860)): c.ell((x - 30, y - 26, x + 30, y + 26), (110, 82, 66), 1.4)
    c.shape([(430, 860), (570, 860), (600, 900), (400, 900)], (220, 216, 208), 1.2)
    # long veil (semi-opaque lace) over head and shoulders
    veil = Image.new("RGBA", c.im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(veil)
    vp = [(500, 200), (640, 260), (690, 520), (760, 1000), (700, 1300), (300, 1300), (240, 1000), (310, 520), (360, 260)]
    d.polygon(_S(vp), fill=(236, 234, 228, 200))
    for k in range(60):
        x, y = 320 + (k * 53) % 380, 300 + (k * 97) % 900; d.ellipse([x * SS, y * SS, (x + 14) * SS, (y + 10) * SS], fill=(236, 234, 228, 120))   # lace holes
    c.im.alpha_composite(veil)
    c.shape(vp, None, 1.6); c.stroke([(400, 300), (380, 700), (360, 1200)], 1.0, (200, 196, 190)); c.stroke([(600, 300), (620, 700), (640, 1200)], 1.0, (200, 196, 190))
    c.shape([(420, 230), (580, 230), (560, 260), (440, 260)], (200, 190, 170), 1.4)                                      # headpiece
    return c.done()

@functools.lru_cache(maxsize=8)
def drowned(lift=0.0):
    c = Canvas(W_, H_); SK, SKS = (128, 146, 150), (96, 112, 118); HR = (16, 18, 20); CL = (60, 72, 74)
    body = [(400, 540), (320, 640), (300, 900), (280, 1500), (720, 1500), (700, 900), (680, 640), (600, 540)]
    c.shape(body, CL, 2.4)
    c.shape([(560, 560), (680, 640), (700, 900), (720, 1500), (620, 1500), (610, 900)], sh(CL, 0.72), 0)
    for k in range(7): c.stroke([(330 + k * 50, 1050 + (k % 3) * 40), (320 + k * 54, 1490)], 1.2, sh(CL, 0.6))          # soaked folds
    for s in (-1, 1):  # hanging arms, long fingers
        c.shape([(500 + s * 150, 560), (500 + s * 210, 700), (500 + s * 230, 1100), (500 + s * 190, 1110), (500 + s * 160, 720)], CL, 2.2)
        for f in range(4): c.stroke([(500 + s * (195 + f * 10), 1100), (500 + s * (190 + f * 12), 1200 + f * 8)], 7, SK)
    c.ell((410, 260, 590, 500), SK, 2.4)
    if lift > 0:  # a glimpse of the face under the lifted hair: no eyes, just dark hollows
        for x in (460, 540): c.ell((x - 22, 360, x + 22, 396), (20, 24, 26), 1.4)
        c.shape([(470, 440), (500, 436), (530, 440), (500, 470)], (40, 20, 26), 1.2)
    hy = 520 - 200 * lift
    hair = [(400, 300), (430, 230), (500, 210), (570, 230), (600, 300), (620, hy + 260), (590, hy + 300), (560, hy + 230), (520, hy + 320), (490, hy + 240), (450, hy + 310), (420, hy + 240), (380, hy + 280)]
    c.shape(hair, HR, 2.2)
    for k in range(8): c.stroke([(430 + k * 20, 240), (420 + k * 24, hy + 200 + (k % 3) * 30)], 1.0, (44, 48, 52))
    for (x, y) in ((340, 700), (650, 760), (420, 980), (600, 1100), (360, 1250)):  # pond weed
        c.stroke([(x, y), (x + 20, y + 60), (x - 10, y + 120), (x + 14, y + 170)], 4, (64, 90, 54))
    return c.done()

def drips(lay, pts, t, rate=1.2, col=(150, 180, 190)):
    for i, (x, y) in enumerate(pts):
        p = (t * rate + i * 0.37) % 1.0
        cv2.ellipse(lay, (int(x), int(y + p * 260)), (5, 9), 0, 0, 360, col, -1, cv2.LINE_AA)
    return lay

@functools.lru_cache(maxsize=8)
def porcelain(crack=0.0):
    c = Canvas(W_, H_); DR, DRS = (34, 26, 32), (22, 16, 20); GL = (238, 232, 226)
    dress = [(380, 540), (320, 680), (300, 1000), (240, 1500), (760, 1500), (700, 1000), (680, 680), (620, 540)]
    c.shape(dress, DR, 2.4); c.shape([(560, 560), (680, 680), (700, 1000), (760, 1500), (640, 1500), (600, 1000)], DRS, 0)
    for k in range(12): c.shape([(400 + k * 18, 540), (409 + k * 18, 520), (418 + k * 18, 540)], (220, 214, 206), 1.0, smooth=False)   # lace collar
    c.shape([(380, 540), (620, 540), (600, 600), (400, 600)], (220, 214, 206), 1.4)
    c.shape([(450, 460), (550, 460), (556, 540), (444, 540)], GL, 2)
    c.ell((396, 230, 604, 480), GL, 2.4)
    c.shape([(560, 250), (600, 340), (596, 420), (560, 470), (580, 380)], (214, 208, 204), 0)                          # glaze shading
    c.stroke([(440, 270), (470, 256)], 4, (255, 255, 255))                                                                 # glaze highlight
    for x in (456, 544):   # painted doll eyes
        c.ell((x - 26, 332, x + 26, 372), (250, 250, 250), 1.6); c.ell((x - 14, 340, x + 14, 368), (60, 90, 120), 1.0); c.ell((x - 6, 348, x + 6, 360), (10, 10, 12))
        for k in range(4): c.stroke([(x - 24 + k * 14, 330), (x - 28 + k * 16, 314)], 1.6)
    for x in (430, 570): c.ell((x - 28, 400, x + 28, 430), (230, 170, 170))                                               # painted cheeks
    c.shape([(486, 438), (500, 432), (514, 438), (500, 448)], (170, 40, 50), 1.0)                                         # tiny painted mouth
    c.shape([(380, 270), (420, 210), (500, 196), (580, 210), (620, 270), (640, 420), (600, 400), (600, 300), (560, 240), (440, 240), (400, 300), (400, 400), (360, 420)], (80, 54, 38), 2.2)   # ringlets
    for x in (370, 630):
        for k in range(4): c.ell((x - 22, 420 + k * 40, x + 22, 460 + k * 40), (80, 54, 38), 1.2)
    if crack > 0:  # cracks spread from the left eye, opening onto darkness
        r = np.random.default_rng(5); segs = [((456, 352), (420, 300)), ((456, 352), (400, 380)), ((456, 352), (470, 430)), ((544, 352), (590, 320))]
        n = max(1, int(len(segs) * crack + 0.5))
        for (a, b) in segs[:n]:
            pts = [a]
            for k in range(1, 5): pts.append((a[0] + (b[0] - a[0]) * k / 4 + r.uniform(-12, 12), a[1] + (b[1] - a[1]) * k / 4 + r.uniform(-12, 12)))
            c.stroke(pts, 2.4 + 4 * crack, (10, 8, 10), smooth=False)
        if crack > 0.6: c.shape([(440, 330), (472, 334), (480, 380), (450, 392), (426, 370)], (6, 4, 6), 1.2)              # a shard falls out: darkness
    return c.done()

@functools.lru_cache(maxsize=8)
def horned(glow=1.0):
    c = Canvas(W_, H_); ROBE, ROBES = (26, 22, 24), (14, 12, 14); BONE, BONES = (222, 214, 196), (170, 160, 142)
    robe = [(380, 560), (290, 700), (250, 1000), (200, 1500), (800, 1500), (750, 1000), (710, 700), (620, 560)]
    c.shape(robe, ROBE, 2.4)
    for k in range(9): c.shape([(220 + k * 64, 1500), (252 + k * 64, 1420), (284 + k * 64, 1500)], ROBES, 0, smooth=False)   # tattered hem
    c.shape([(560, 580), (710, 700), (750, 1000), (800, 1500), (660, 1500), (620, 1000)], ROBES, 0)
    c.shape([(340, 560), (500, 470), (660, 560), (640, 640), (500, 560), (360, 640)], ROBE, 2.2)                          # hood folds
    for s in (-1, 1):  # gaunt hands
        for f in range(4): c.stroke([(500 + s * 230, 1060), (500 + s * (220 + f * 14), 1160 + f * 6)], 8, (150, 140, 130))
    # goat skull
    c.shape([(430, 250), (570, 250), (600, 330), (580, 420), (540, 520), (500, 560), (460, 520), (420, 420), (400, 330)], BONE, 2.4)
    c.shape([(540, 260), (600, 330), (580, 420), (540, 520), (560, 400)], BONES, 0)
    for x in (456, 544): c.shape([(x - 26, 330), (x + 26, 330), (x + 20, 380), (x - 20, 380)], (12, 10, 12), 1.6)
    for x in (456, 544): c.ell((x - 5, 350, x + 5, 360), (255, int(140 * glow), int(60 * glow)))
    c.shape([(486, 470), (514, 470), (508, 520), (492, 520)], (40, 36, 34), 1.2)
    for s in (-1, 1):  # curling horns
        c.stroke([(500 + s * 50, 260), (500 + s * 120, 170), (500 + s * 210, 160), (500 + s * 250, 230), (500 + s * 220, 290)], 26, (24, 22, 22))
        c.stroke([(500 + s * 50, 260), (500 + s * 120, 170), (500 + s * 210, 160), (500 + s * 250, 230), (500 + s * 220, 290)], 20, (150, 136, 112))
        for k in range(5): c.stroke([(500 + s * (100 + k * 30), 190 - k * 4), (500 + s * (110 + k * 30), 168 - k * 2)], 1.4, (90, 80, 66))
    # invented sigil burning on the chest (not a real religious symbol): ringed eye over a broken triangle with three hooks
    cx, cy, r = 500, 820, 90; col = (255, int(120 + 80 * glow), 60)
    c.ell((cx - r, cy - r, cx + r, cy + r), None, 3, col + (255,)); c.ell((cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7), None, 2, col + (255,))
    c.stroke([(cx - 60, cy + 40), (cx, cy - 64), (cx + 60, cy + 40)], 3, col, smooth=False); c.stroke([(cx - 46, cy + 40), (cx - 10, cy + 40)], 3, col, smooth=False); c.stroke([(cx + 10, cy + 40), (cx + 46, cy + 40)], 3, col, smooth=False)
    c.shape([(cx - 26, cy), (cx, cy - 16), (cx + 26, cy), (cx, cy + 16)], None, 2.4, line=col + (255,)); c.ell((cx - 6, cy - 6, cx + 6, cy + 6), col)
    for k in range(3):
        a_ = -math.pi / 2 + k * 2 * math.pi / 3; x0, y0 = cx + r * math.cos(a_), cy + r * math.sin(a_)
        c.stroke([(x0, y0), (x0 + 30 * math.cos(a_), y0 + 30 * math.sin(a_)), (x0 + 30 * math.cos(a_ + 1.2), y0 + 30 * math.sin(a_ + 1.2))], 3, col, smooth=False)
    return c.done()

@functools.lru_cache(maxsize=16)
def many_eyes(opened=0):
    """gaunt, gray, eyes open across the skin one after another (opened = 0..8)"""
    c = Canvas(W_, H_); SK, SKS = (150, 146, 150), (112, 108, 114)
    body = [(410, 540), (330, 640), (310, 1000), (290, 1500), (710, 1500), (690, 1000), (670, 640), (590, 540)]
    c.shape(body, (40, 36, 40), 2.4); c.shape([(560, 560), (670, 640), (690, 1000), (710, 1500), (620, 1500)], (26, 24, 28), 0)
    c.shape([(450, 450), (550, 450), (560, 560), (440, 560)], SK, 2)
    c.ell((396, 220, 604, 500), SK, 2.4); c.shape([(560, 240), (604, 360), (590, 450), (550, 490), (570, 360)], SKS, 0)
    spots = [(452, 350), (548, 350), (500, 274), (420, 436), (580, 436), (500, 420), (446, 500), (556, 500)]
    for i, (x, y) in enumerate(spots):
        s = 1.5 if i < 2 else 1.15
        if i < opened or i < 2:
            c.shape([(x - 30 * s, y), (x, y - 18 * s), (x + 30 * s, y), (x, y + 18 * s)], (236, 230, 210), 1.6)
            for v in (-1, 1): c.stroke([(x - 26 * s, y + v * 2), (x - 14 * s, y + v * 6 * s)], 1.0, (200, 80, 80))
            c.ell((x - 8 * s, y - 8 * s, x + 8 * s, y + 8 * s), (30, 10, 10)); c.ell((x - 3 * s, y - 5 * s, x, y - 2 * s), (255, 255, 255))
            c.stroke([(x - 32 * s, y + 2), (x, y - 20 * s), (x + 32 * s, y + 2)], 2.4)
        else:
            c.stroke([(x - 24 * s, y), (x, y + 6 * s), (x + 24 * s, y)], 1.6, SKS)   # closed slit waiting to open
    c.stroke([(470, 470), (500, 476), (530, 470)], 1.6) if opened < 6 else None
    return c.done()

# ---------------------------------------------------------------- added for ep007 (The Extra Guest)
def moth(c, x, y, s=1.0, rot=0.0, col=(206, 196, 172), spots=True, open_=1.0):
    """one pale moth drawn on a Canvas: two pairs of furry wings with eyespots, dark body; open_ 0..1 = wing spread"""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    def P(pts): return [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts]
    w = 0.45 + 0.55 * open_; dk = sh(col, 0.72)
    for sd in (-1, 1):
        c.shape(P([(0, -4), (sd * 30 * w, -22), (sd * 44 * w, -6), (sd * 34 * w, 6), (sd * 6, 4)]), col, 1.0)           # fore wing
        c.shape(P([(0, 4), (sd * 26 * w, 10), (sd * 24 * w, 24), (sd * 8 * w, 22)]), dk, 1.0)                              # hind wing
        c.stroke(P([(sd * 6, -2), (sd * 34 * w, -8)]), 0.7, sh(col, 0.55))
        if spots: c.ell(tuple(v for v in (x + (sd * 26 * w * ca) * s - 5 * s, y + (sd * 26 * w * sa) * s - 5 * s - 4 * s * ca, x + (sd * 26 * w * ca) * s + 5 * s, y + (sd * 26 * w * sa) * s + 5 * s - 4 * s * ca)), (40, 30, 28))
    c.shape(P([(0, -16), (5, -6), (4, 18), (0, 24), (-4, 18), (-5, -6)]), (70, 58, 48), 0.8)
    c.stroke(P([(-2, -16), (-10, -28)]), 0.8); c.stroke(P([(2, -16), (10, -28)]), 0.8)

@functools.lru_cache(maxsize=24)
def moth_groom(frame=0, spread=0.0, lean=0.0):
    """the Moth Groom: a gaunt figure in an old-fashioned black wedding tailcoat (high wing collar, wilted white boutonniere,
    long gray-gloved fingers) whose head is a packed swarm of pale moths. Two big moths sit where eyes should be, their
    eyespots staring. frame = animation frame (moths shuffle and flutter), spread 0..1 = the head bursts apart."""
    c = Canvas(W_, H_); r = np.random.default_rng(frame); r0 = np.random.default_rng(1)
    COAT, COAT_S, SHIRT = (22, 20, 26), (12, 10, 14), (214, 206, 190)
    cx = 500 + lean * 30
    # tailcoat: narrow shoulders sloping too far down, long tails
    c.shape([(cx - 150, 600), (cx - 210, 690), (cx - 215, 1000), (cx - 205, 1500), (cx + 205, 1500), (cx + 215, 1000), (cx + 210, 690), (cx + 150, 600), (cx + 60, 560), (cx - 60, 560)], COAT, 2.6)
    c.shape([(cx + 60, 600), (cx + 210, 690), (cx + 240, 1000), (cx + 250, 1500), (cx + 150, 1500), (cx + 140, 1000)], COAT_S, 0)
    c.shape([(cx - 60, 560), (cx + 60, 560), (cx + 40, 900), (cx, 960), (cx - 40, 900)], SHIRT, 2)                       # shirt front
    for k in range(4): c.ell((cx - 6, 640 + k * 70, cx + 6, 652 + k * 70), (40, 36, 40))                              # studs
    c.shape([(cx - 66, 548), (cx - 20, 600), (cx - 70, 610)], SHIRT, 1.6, smooth=False); c.shape([(cx + 66, 548), (cx + 20, 600), (cx + 70, 610)], SHIRT, 1.6, smooth=False)   # wing collar
    c.shape([(cx - 40, 596), (cx, 610), (cx + 40, 596), (cx + 40, 626), (cx, 614), (cx - 40, 626)], (30, 26, 30), 1.4)   # bow tie
    for sd in (-1, 1):   # lapels
        c.shape([(cx + sd * 60, 560), (cx + sd * 150, 620), (cx + sd * 110, 760), (cx + sd * 50, 900), (cx + sd * 44, 700)], (30, 28, 36), 1.8)
        c.stroke([(cx + sd * 120, 640), (cx + sd * 80, 820)], 1.2, (46, 42, 52))
    # wilted boutonniere (dead white flower, petals drooping)
    bx, by = cx - 120, 700
    for k in range(5): a = math.radians(60 + k * 30); c.shape([(bx, by), (bx + 34 * math.cos(a) - 8, by + 40 * math.sin(a)), (bx + 34 * math.cos(a) + 8, by + 44 * math.sin(a))], (196, 190, 168), 1.2)
    c.stroke([(bx, by), (bx + 10, by + 60)], 2, (70, 80, 50))
    # arms hanging too long, gray gloves with long fingers
    for sd in (-1, 1):
        c.shape([(cx + sd * 200, 680), (cx + sd * 250, 900), (cx + sd * 262, 1180), (cx + sd * 214, 1190), (cx + sd * 200, 920), (cx + sd * 160, 760)], COAT, 2.2)
        hx, hy = cx + sd * 240, 1190
        c.shape([(hx - 30, hy), (hx + 30, hy), (hx + 28, hy + 50), (hx - 28, hy + 50)], (150, 146, 140), 1.6)
        for f in range(4): c.shape([(hx - 26 + f * 16, hy + 44), (hx - 18 + f * 16, hy + 44), (hx - 15 + f * 16 + sd * 6, hy + 130 + (f % 2) * 22), (hx - 20 + f * 16 + sd * 6, hy + 150 + (f % 2) * 22), (hx - 27 + f * 16 + sd * 6, hy + 128 + (f % 2) * 22)], (150, 146, 140), 1.2, smooth=True)
    c.shape([(cx - 40, 470), (cx + 40, 470), (cx + 46, 566), (cx - 46, 566)], (60, 54, 50), 1.8)                          # neck: dark, dry, covered in clinging moths
    # the head: a packed, lumpy swarm of moths in the shape of a head (darker ones underneath)
    c.shape([(cx - 110, 380), (cx - 96, 280), (cx - 40, 236), (cx + 40, 236), (cx + 96, 280), (cx + 110, 380), (cx + 80, 470), (cx, 500), (cx - 80, 470)], (52, 46, 40), 0)
    pts = []
    for k in range(140):
        a = r0.uniform(0, 2 * math.pi); d = math.sqrt(r0.uniform(0, 1))
        pts.append((cx + 88 * d * math.cos(a), 368 + 112 * d * math.sin(a), r0.uniform(0, 360), r0.uniform(0.55, 0.95)))
    pts.sort(key=lambda p: p[3])
    for (x, y, rot, s) in pts:
        jx, jy = r.uniform(-4, 4), r.uniform(-4, 4); dx, dy = x - cx, y - 370
        x2, y2 = x + jx + dx * spread * 2.4, y + jy + dy * spread * 2.4
        tone = int(150 + 70 * s); col = (tone, int(tone * 0.95), int(tone * 0.83))
        moth(c, x2, y2, s * (1 + spread * 0.8), rot + r.uniform(-25, 25), col, True, r.uniform(0.6, 1.0) if spread < 0.1 else r.uniform(0.2, 1.0))
    # the "eyes": two large moths whose eyespots stare out of the swarm
    if spread < 0.5:
        for sd in (-1, 1):
            ex, ey = cx + sd * 44 + r.uniform(-2, 2), 360 + r.uniform(-2, 2)
            moth(c, ex, ey, 1.45, 90 * sd, (226, 214, 186), False, 1.0)
            c.ell((ex - 13, ey - 13, ex + 13, ey + 13), (236, 226, 196), 1.4); c.ell((ex - 8, ey - 8, ex + 8, ey + 8), (10, 8, 8)); c.ell((ex - 4, ey - 6, ex, ey - 2), (250, 250, 250))
    # loose moths escaping around the head
    for k in range(10 + int(spread * 40)):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(150, 230) + spread * 380
        moth(c, cx + d * math.cos(a), 370 + d * 0.9 * math.sin(a), r.uniform(0.5, 0.9) * (1 + spread), r.uniform(0, 360), (200, 192, 168), True, r.uniform(0.2, 1))
    return c.done()
