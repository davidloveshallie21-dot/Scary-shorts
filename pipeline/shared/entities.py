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


# ---------------------------------------------------------------- long003: the Lodger (jointed paper puppet; sideways it becomes a line)
import functools as _ft, math as _m
from rt2 import Canvas, INK
import cv2
def rect(c, x0, y0, x1, y1, fill, lw=2.0, line=INK):
    c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, lw, smooth=False, line=line)
# ================================================================ THE LODGER (new creature: a jointed paper puppet)
PAPER_BLACK, PAPER_EDGE, PINK, CHEEK, BRASS = (34, 32, 36), (196, 186, 160), (236, 186, 170), (200, 54, 50), (206, 168, 72)
def _pin(c, x, y, r=11):
    c.ell((x - r, y - r, x + r, y + r), BRASS, 1.6); c.ell((x - r * 0.35, y - r * 0.35, x + r * 0.35, y + r * 0.35), (120, 92, 30)); c.stroke([(x - r * 0.5, y - r * 0.5), (x - r * 0.1, y - r * 0.7)], 1.4, (250, 230, 160))
def _card(c, pts, fill=PAPER_BLACK, edge=True):
    """a flat card piece: black paint with a paler torn card edge showing"""
    if edge: c.shape([(x + 5, y + 5) for x, y in pts], PAPER_EDGE, 1.2, smooth=False)
    c.shape(pts, fill, 2.4, smooth=False)
def _limb(c, a, b, w, fill=PAPER_BLACK):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay; L = _m.hypot(dx, dy) or 1; nx, ny = -dy / L * w / 2, dx / L * w / 2
    _card(c, [(ax + nx, ay + ny), (bx + nx * 0.85, by + ny * 0.85), (bx - nx * 0.85, by - ny * 0.85), (ax - nx, ay - ny)], fill)
    for k in range(1, 4):  # painted crease lines
        q = k / 4; c.stroke([(ax + dx * q + nx * 0.6, ay + dy * q + ny * 0.6), (ax + dx * q - nx * 0.2, ay + dy * q - ny * 0.2)], 1.0, (70, 68, 74))
def _paddle(c, wrist, ang, k=1.0, curl=0.0):
    """a long flat paddle hand with four jointed card fingers"""
    x, y = wrist; ca, sa = _m.cos(_m.radians(ang)), _m.sin(_m.radians(ang))
    def P(u, v): return (x + (u * ca - v * sa) * k, y + (u * sa + v * ca) * k)
    _card(c, [P(-34, 0), P(34, 0), P(40, 120), P(-40, 120)], (40, 38, 42))
    for i, off in enumerate((-30, -10, 10, 30)):
        L1, L2 = 90 + (i in (1, 2)) * 20, 70
        a2 = curl * (1 + i * 0.1)
        b0 = P(off, 118); b1 = P(off + a2 * 30, 118 + L1); b2 = P(off + a2 * 80, 118 + L1 + L2 * (1 - abs(a2) * 0.3))
        _limb(c, b0, b1, 16 * k, (40, 38, 42)); _limb(c, b1, b2, 14 * k, (40, 38, 42)); _pin(c, *b1, r=5 * k)
    _pin(c, *P(0, 8), r=9 * k)

@_ft.lru_cache(maxsize=60)
def lodger(face="smile", ex=0.0, ey=0.0, arms="down", tilt=0, curl=0.0):
    """1000 x 2000 sprite, head center (500, 330), feet at y 1960.
    face: smile | grin (mouth wider, teeth) | faces (cracked: older painted faces show through) | wide (eyes huge)
    ex, ey: where the painted eye-dots have slid to (-1..1); arms: down | knock | reach | wide"""
    c = Canvas(1000, 2000)
    # legs (behind the coat): thin card strips, pins at hip + knee, white painted spats
    for s, kx in ((-1, 430), (1, 570)):
        hip, knee, ank = (kx, 1180), (kx + s * 14, 1560), (kx + s * 6, 1900)
        _limb(c, hip, knee, 54); _limb(c, knee, ank, 48); _pin(c, *knee, r=10)
        _card(c, [(ank[0] - 34, 1880), (ank[0] + 34 + s * 30, 1880), (ank[0] + 46 + s * 40, 1960), (ank[0] - 40, 1960)], (40, 38, 42))
        rect(c, ank[0] - 30, 1860, ank[0] + 34, 1900, (226, 220, 204), 1.4)
    # long black coat: layered card panel, torn hem, painted lapels, gold buttons
    coat = [(372, 470), (628, 470), (668, 560), (700, 1000), (740, 1360), (660, 1340), (612, 1384), (540, 1350), (470, 1390), (400, 1340), (330, 1372), (262, 1360), (300, 1000), (332, 560)]
    c.shape([(x + 7, y + 7) for x, y in coat], PAPER_EDGE, 1.2, smooth=False)
    c.shape(coat, PAPER_BLACK, 2.6, smooth=False)
    c.shape([(500, 480), (600, 480), (640, 560), (560, 860), (500, 900)], (46, 44, 50), 1.4, smooth=False)       # right panel (a second layer of card)
    for y in (560, 700, 840, 980):                                                                              # painted gold buttons
        c.ell((482, y - 14, 510, y + 14), (190, 150, 60), 1.4); c.ell((490, y - 4, 500, y + 4), (120, 90, 30))
    for (x0, y0, x1, y1) in ((330, 700, 400, 1200), (600, 620, 690, 1260), (420, 1010, 470, 1330)):             # creases + glue seams
        c.stroke([(x0, y0), (x1, y1)], 1.2, (74, 70, 76))
    for k in range(9):                                                                                         # cracked old paint
        x = 320 + (k * 53) % 380; y = 620 + (k * 97) % 660
        c.stroke([(x, y), (x + 14, y + 20), (x + 6, y + 44), (x + 22, y + 60)], 1.0, (96, 90, 84))
    # white painted collar + red bow
    c.shape([(420, 450), (500, 520), (440, 540)], (236, 230, 214), 1.6, smooth=False); c.shape([(580, 450), (500, 520), (560, 540)], (236, 230, 214), 1.6, smooth=False)
    c.shape([(468, 486), (500, 500), (532, 486), (532, 520), (500, 508), (468, 520)], (176, 40, 40), 1.6, smooth=False)
    # arms on pins
    def arm(s, pose):
        sx = 500 + s * 140; sy = 520
        if pose == "down": el, wr, ang = (sx + s * 40, sy + 330), (sx + s * 50, sy + 640), 0 - s * 4
        elif pose == "knock": el, wr, ang = (sx + s * 120, sy + 180), (sx + s * 140, sy - 120) if s > 0 else (sx + s * 50, sy + 640), (180 if s > 0 else 0)
        elif pose == "reach": el, wr, ang = (sx + s * 160, sy + 140), (sx + s * 330, sy + 120), (-90 * s)
        else: el, wr, ang = (sx + s * 200, sy + 60), (sx + s * 380, sy - 40), (-120 * s)
        _limb(c, (sx, sy), el, 62); _limb(c, el, wr, 54); _pin(c, sx, sy, 12); _pin(c, *el, r=11)
        _paddle(c, wr, ang, 1.0, curl * s)
    arm(-1, "down" if arms in ("down", "knock") else arms); arm(1, arms)
    # neck strip + head: flat round pink painted disc
    _card(c, [(482, 400), (518, 400), (522, 470), (478, 470)], (210, 170, 156))
    hx, hy, r = 500, 330, 118
    c.ell((hx - r + 6, hy - r + 8, hx + r + 6, hy + r + 8), PAPER_EDGE)
    c.ell((hx - r, hy - r, hx + r, hy + r), PINK, 2.6)
    c.ell((hx - 92, hy + 6, hx - 40, hy + 58), CHEEK); c.ell((hx + 40, hy + 6, hx + 92, hy + 58), CHEEK)          # red circle cheeks
    # tall black hat (card), white band
    hat = [(hx - 92, hy - 104), (hx + 92, hy - 104), (hx + 80, hy - 330), (hx - 80, hy - 330)]
    _card(c, [(hx - 150, hy - 120), (hx + 150, hy - 120), (hx + 140, hy - 92), (hx - 140, hy - 92)])
    _card(c, hat); rect(c, hx - 88, hy - 170, hx + 88, hy - 140, (200, 190, 170), 1.4)
    c.stroke([(hx - 40, hy - 320), (hx - 30, hy - 200)], 1.2, (80, 76, 80))
    # painted eyes: black dots with a white glint, free to slide over the paint
    big = 1.7 if face == "wide" else 1.0
    for s in (-1, 1):
        ox = hx + s * 46 + ex * 34; oy = hy - 26 + ey * 22
        c.ell((ox - 15 * big, oy - 17 * big, ox + 15 * big, oy + 17 * big), (20, 18, 22)); c.ell((ox - 8 * big + 4, oy - 10 * big, ox - 1 * big + 4, oy - 3 * big), (250, 250, 250))
        c.stroke([(hx + s * 22, hy - 62), (hx + s * 70, hy - 70)], 2.6, (60, 40, 40))                         # painted brows
    # the smile: a wide flat painted crescent full of small square teeth
    wm = 84 if face != "grin" else 100; dep = 44 if face != "grin" else 64
    mouth = [(hx - wm, hy + 46), (hx, hy + 54), (hx + wm, hy + 46), (hx + wm - 14, hy + 46 + dep * 0.6), (hx, hy + 46 + dep), (hx - wm + 14, hy + 46 + dep * 0.6)]
    c.shape(mouth, (60, 14, 18), 2.0)
    n = 9
    for k in range(n):
        x0 = hx - wm + 14 + k * (2 * wm - 28) / n; c.shape([(x0 + 2, hy + 52), (x0 + (2 * wm - 28) / n - 2, hy + 52), (x0 + (2 * wm - 28) / n - 2, hy + 66), (x0 + 2, hy + 66)], (236, 232, 214), 0.8, smooth=False)
    c.stroke([(hx - wm - 8, hy + 40), (hx - wm + 4, hy + 50)], 2, (60, 40, 40)); c.stroke([(hx + wm + 8, hy + 40), (hx + wm - 4, hy + 50)], 2, (60, 40, 40))
    # cracks in the old paint across the face
    for pts in (((hx - 60, hy - 100), (hx - 44, hy - 70), (hx - 58, hy - 40)), ((hx + 90, hy - 50), (hx + 70, hy - 10), (hx + 98, hy + 20)), ((hx - 20, hy + 110), (hx - 6, hy + 86), (hx + 14, hy + 104))):
        c.stroke(list(pts), 1.2, (150, 110, 100))
    if face == "faces":  # peeled flakes: older faces painted underneath (a child's eye, a soldier's mouth, an old woman's eye)
        for (x, y, kind) in ((hx - 64, hy - 70, "eye"), (hx + 72, hy + 2, "eye2"), (hx - 30, hy + 98, "mouth"), (hx + 40, hy - 84, "eye3")):
            c.shape([(x - 28, y - 18), (x + 26, y - 22), (x + 30, y + 16), (x - 4, y + 24), (x - 30, y + 12)], (214, 190, 150), 1.2)
            if kind.startswith("eye"):
                c.ell((x - 14, y - 7, x + 14, y + 7), (240, 236, 226), 1.0); c.ell((x - 5, y - 6, x + 5, y + 6), {"eye": (70, 110, 150), "eye2": (90, 60, 40), "eye3": (110, 120, 120)}[kind])
                c.ell((x - 2, y - 3, x + 2, y + 1), (20, 20, 20))
            else: c.shape([(x - 14, y - 2), (x + 14, y - 2), (x + 8, y + 8), (x - 8, y + 8)], (150, 70, 70), 1.0)
    return c.done()

def lodger_flat(spr, turn):
    """turning sideways: the card narrows to a line (turn 0..1)"""
    rgb, m = spr; k = max(0.012, _m.cos(turn * _m.pi / 2)); h, w = m.shape; nw = max(3, int(w * k))
    r2 = cv2.resize(rgb, (nw, h)); m2 = cv2.resize(m, (nw, h)); out_r = np.zeros_like(rgb); out_m = np.zeros_like(m); x0 = (w - nw) // 2
    out_r[:, x0:x0 + nw] = (r2 * (0.55 + 0.45 * k)).astype(np.uint8); out_m[:, x0:x0 + nw] = m2
    if k < 0.06: out_r[:, x0:x0 + nw] = 20; out_m[:, x0:x0 + nw] = m2 > 0.1
    return out_r, out_m

def lodger_unfold(spr, u):
    """pop-up book unfold: legs first, then coat, arms, head; each band folds up from flat (u 0..1)"""
    rgb, m = spr; h, w = m.shape; out_r = np.zeros_like(rgb); out_m = np.zeros_like(m)
    bands = [(1180, 2000, 0.0, 0.3), (460, 1400, 0.2, 0.55), (0, 470, 0.45, 0.85)]
    for (y0, y1, a, b) in bands:
        k = min(1, max(0, (u - a) / (b - a)));
        if k <= 0: continue
        k = 1 - (1 - k) ** 3; hh = max(2, int((y1 - y0) * k))
        out_r[y1 - hh:y1] = np.maximum(out_r[y1 - hh:y1], cv2.resize(rgb[y0:y1], (w, hh)))
        out_m[y1 - hh:y1] = np.maximum(out_m[y1 - hh:y1], cv2.resize(m[y0:y1], (w, hh)))
    return out_r, out_m



# ================================================================ ep008: THE CAIRN KEEPER (new creature: a giant walking stack of trail stones)
SLATES = [(96, 104, 112), (120, 124, 122), (84, 90, 98), (132, 128, 118), (106, 100, 96), (74, 80, 88)]
MOSS, LICHEN, RIVER = (84, 112, 64), (196, 184, 120), (222, 216, 202)
def flat_stone(c, cx, cy, w, h, col, rng, moss=0.3, lw=2.2):
    """one flat trail stone (irregular lumpy ellipse) with a top highlight, chips, moss and lichen"""
    n = 12; pts = []
    for k in range(n):
        a = 2 * _m.pi * k / n; j = rng.uniform(0.86, 1.08)
        pts.append((cx + w / 2 * _m.cos(a) * j, cy + h / 2 * _m.sin(a) * j * (0.85 if _m.sin(a) < 0 else 1.0)))
    c.shape(pts, col, lw)
    c.shape([(cx - w * 0.36, cy - h * 0.18), (cx, cy - h * 0.36), (cx + w * 0.34, cy - h * 0.2), (cx + w * 0.1, cy - h * 0.1), (cx - w * 0.2, cy - h * 0.08)], sh(col, 1.18), 0)
    c.stroke([(cx - w * 0.44, cy + h * 0.12), (cx - w * 0.1, cy + h * 0.3), (cx + w * 0.4, cy + h * 0.16)], 1.0, sh(col, 0.7))
    if rng.random() < moss:
        mx = cx + rng.uniform(-0.3, 0.3) * w
        c.shape([(mx - w * 0.16, cy - h * 0.3), (mx + w * 0.14, cy - h * 0.34), (mx + w * 0.18, cy - h * 0.12), (mx - w * 0.12, cy - h * 0.1)], MOSS, 0)
    for _ in range(int(rng.integers(0, 4))):
        lx, ly = cx + rng.uniform(-0.38, 0.38) * w, cy + rng.uniform(-0.2, 0.25) * h
        c.ell((lx - 4, ly - 3, lx + 4, ly + 3), LICHEN, 0)

def _pale_head(c, cx, cy, rw, rh, crack, rng):
    """round pale river stone with a hairline crack that opens into a jagged smile (crack 0..1)"""
    c.ell((cx - rw, cy - rh, cx + rw, cy + rh), RIVER, 2.6)
    c.shape([(cx - rw * 0.7, cy - rh * 0.55), (cx - rw * 0.1, cy - rh * 0.86), (cx + rw * 0.5, cy - rh * 0.6), (cx, cy - rh * 0.5)], (238, 234, 224), 0)
    c.shape([(cx - rw * 0.9, cy + rh * 0.2), (cx - rw * 0.6, cy + rh * 0.8), (cx + rw * 0.6, cy + rh * 0.82), (cx + rw * 0.95, cy + rh * 0.18), (cx + rw * 0.4, cy + rh * 0.6), (cx - rw * 0.4, cy + rh * 0.6)], (192, 186, 172), 0)
    for _ in range(14):
        x, y = cx + rng.uniform(-0.7, 0.7) * rw, cy + rng.uniform(-0.7, 0.7) * rh; c.ell((x - 2, y - 2, x + 2, y + 2), (170, 164, 150), 0)
    # the crack: a zigzag across the lower half curving up at both ends like a smile
    xs = np.linspace(-0.82, 0.82, 15)
    top = [(cx + x * rw, cy + rh * (0.28 - 0.32 * x * x) + (8 if i % 2 else -8) * (0.4 + crack)) for i, x in enumerate(xs)]
    if crack < 0.08:
        c.stroke(top, 2.0, (40, 36, 34), smooth=False)
    else:
        bot = [(x, y + crack * rh * 0.42 * (1 - abs(xs[i]) ** 2) + (6 if i % 2 == 0 else -4)) for i, (x, y) in enumerate(top)]
        c.shape(top + bot[::-1], (10, 8, 10), 2.2, smooth=False)
        for i in range(1, 14, 2):   # tiny pebble teeth along the top edge
            x, y = top[i]; tw = rw * 0.05; c.shape([(x - tw, y - 2), (x + tw, y - 2), (x, y + crack * rh * 0.14)], (210, 204, 188), 1.2, smooth=False)
    # two drilled hollows for eyes; a pale pinprick deep inside once the smile is open
    for sd in (-1, 1):
        ex, ey = cx + sd * rw * 0.38, cy - rh * 0.12
        c.ell((ex - rw * 0.12, ey - rh * 0.09, ex + rw * 0.12, ey + rh * 0.09), (24, 22, 24), 2.0)
        c.ell((ex - rw * 0.12, ey - rh * 0.09, ex + rw * 0.12, ey - rh * 0.02), (60, 56, 54), 0)
        if crack > 0.4: c.ell((ex - 4, ey - 3, ex + 4, ey + 5), (236, 232, 214), 0)
    # hairline fractures branching from the smile
    for sd in (-1, 1):
        x0, y0 = top[0 if sd < 0 else -1]
        c.stroke([(x0, y0), (x0 + sd * rw * 0.1, y0 - rh * 0.2), (x0 + sd * rw * 0.06, y0 - rh * 0.42)], 1.2, (90, 84, 78), smooth=False)

@_ft.lru_cache(maxsize=40)
def cairn_keeper(crack=0.0, frame=0, arms="down"):
    """the Cairn Keeper: a very tall figure built like a trail cairn. Two legs of stacked flat slate, a torso of wide slabs,
    arms that are long chains of pebbles ending in three splinter-stone fingers, a round pale river-stone head with a crack
    that opens into a smile. Things lost hikers carried are wedged between its stones (a faded cap, a glove, a carabiner).
    1000 x 2200 sprite, feet at y 2160, head centre about (500, 640). frame jitters the stones (it is always re-settling).
    arms: down | reach"""
    c = Canvas(1000, 2200); r = np.random.default_rng(11); j = np.random.default_rng(100 + frame)
    J = lambda: j.uniform(-3, 3)
    # legs: two stacks
    for lx in (400, 600):
        y = 2130
        for k in range(9):
            w = 150 - k * 3 + r.uniform(-18, 18); h = 52 + r.uniform(-8, 10)
            flat_stone(c, lx + r.uniform(-10, 10) + J(), y + J(), w, h, SLATES[int(r.integers(0, 6))], r); y -= h * 0.8
    # pelvis + torso slabs (widening to the shoulders)
    y = 1745
    for k in range(9):
        w = 300 + k * 22 + r.uniform(-20, 20); h = 70 + r.uniform(-8, 12)
        flat_stone(c, 500 + r.uniform(-12, 12) + J(), y + J(), w, h, SLATES[int(r.integers(0, 6))], r, 0.45); y -= h * 0.78
    shoulder_y = y + 30
    flat_stone(c, 500, shoulder_y, 560, 74, (90, 94, 100), r, 0.6)
    # wedged belongings: a faded blue cap, a yellow work glove hanging out, a carabiner on a red strap
    D = 300
    c.shape([(380, 1060 + D), (470, 1046 + D), (480, 1090 + D), (372, 1098 + D)], (90, 120, 150), 1.8); c.shape([(470, 1080 + D), (520, 1086 + D), (476, 1100 + D)], (70, 100, 130), 1.4)
    c.shape([(600, 1250 + D), (640, 1240 + D), (650, 1330 + D), (632, 1380 + D), (612, 1360 + D), (596, 1300 + D)], (206, 170, 70), 1.6)
    for f in range(3): c.stroke([(612 + f * 12, 1340 + D), (608 + f * 14, 1385 + D)], 1.0, (150, 120, 40))
    c.stroke([(560, 1150 + D), (566, 1240 + D)], 6, (170, 40, 40)); c.ell((548, 1236 + D, 584, 1290 + D), None, 4, (180, 180, 186))
    # neck pebbles + head
    for k, (w, h) in enumerate(((120, 40), (90, 36))):
        flat_stone(c, 500 + J(), shoulder_y - 40 - k * 32, w, h, SLATES[k + 2], r, 0)
    hy = shoulder_y - 230
    _pale_head(c, 500 + J() * 0.5, hy, 150, 165, crack, np.random.default_rng(5))
    # arms: chains of pebbles hanging far too low, three long splinter fingers
    for sd in (-1, 1):
        x0, y0 = 500 + sd * 270, shoulder_y + 10
        if arms == "reach": pts = [(x0 + sd * (30 + 20 * k - 0.6 * k * k), y0 + k * 30 - 0.5 * k * k) for k in range(12)]
        else: pts = [(x0 + sd * (14 * k - 0.8 * k * k), y0 + k * 58) for k in range(13)]
        for k, (x, y) in enumerate(pts):
            s = 66 - k * 2.0; flat_stone(c, x + J(), y + J(), s * 1.25, s * 0.85, SLATES[(k + (sd > 0)) % 6], r, 0.2, 1.8)
        hx, hy2 = pts[-1]
        for f in (-1, 0, 1):
            ang = _m.radians(90 + f * 16 - (sd * 55 if arms == "reach" else 0)); L = 150 + (f == 0) * 40
            tip = (hx + L * _m.cos(ang) * (1 if arms != "reach" else 1), hy2 + L * _m.sin(ang))
            c.shape([(hx + f * 14 - 9, hy2 + 10), (hx + f * 14 + 9, hy2 + 10), tip], (110, 112, 116), 1.8, smooth=False)
    return c.done()

@_ft.lru_cache(maxsize=80)
def trail_cairn(n=6, seed=0, face=0.0, items=(), names=False):
    """an ordinary-looking trail cairn of n flat stones (700 x 2000 sprite, base at y 1960). face>0 = the top stone is a round
    pale river stone with the crack-smile (face = crack amount, 0.01 = hairline). items: 'cap', 'glove', 'carabiner', 'red'
    (a strip of red jacket under the top stone). names: invented names scratched into the bottom stones."""
    c = Canvas(700, 2000); r = np.random.default_rng(seed); y = 1930; tops = []
    for k in range(n):
        w = max(70, 300 - k * (200 / max(n, 4)) + r.uniform(-30, 30)); h = 70 + r.uniform(-12, 16)
        x = 350 + r.uniform(-14, 14); flat_stone(c, x, y, w, h, SLATES[int(r.integers(0, 6))], r, 0.35); tops.append((x, y, w, h)); y -= h * 0.8
    if face > 0:
        rw = 78; _pale_head(c, 350, y - 60, rw, rw * 1.05, face if face > 0.02 else 0.0, np.random.default_rng(seed + 3)); y -= 140
    else:
        flat_stone(c, 350, y + 6, 80, 40, SLATES[2], r, 0); y -= 30
    mid = tops[len(tops) // 2]
    if "cap" in items:
        x, yy = mid[0] - mid[2] * 0.3, mid[1] - mid[3] * 0.4
        c.shape([(x - 60, yy + 10), (x - 40, yy - 40), (x + 30, yy - 46), (x + 50, yy + 4)], (96, 126, 150), 1.8); c.shape([(x + 30, yy - 6), (x + 110, yy + 6), (x + 50, yy + 16)], (80, 108, 132), 1.6)
        c.ell((x - 8, yy - 50, x + 4, yy - 40), (80, 108, 132), 1.0)
    if "glove" in items and len(tops) > 1:
        x, yy = tops[1][0] + tops[1][2] * 0.32, tops[1][1]
        c.shape([(x - 30, yy - 10), (x + 30, yy - 16), (x + 40, yy + 70), (x + 26, yy + 120), (x - 24, yy + 116), (x - 34, yy + 60)], (206, 170, 70), 1.8)
        for f in range(3): c.stroke([(x - 14 + f * 16, yy + 90), (x - 16 + f * 18, yy + 120)], 1.0, (150, 120, 40))
        c.stroke([(x - 30, yy + 20), (x + 34, yy + 16)], 1.2, (150, 120, 40))
    if "carabiner" in items and len(tops) > 2:
        x, yy = tops[2][0] - tops[2][2] * 0.4, tops[2][1]
        c.stroke([(x, yy - 20), (x - 6, yy + 70)], 8, (60, 90, 70)); c.ell((x - 34, yy + 60, x + 22, yy + 140), None, 6, (188, 190, 196))
        c.stroke([(x - 2, yy + 64), (x + 18, yy + 100)], 3, (120, 122, 128))
    if "red" in items:
        x, yy = 350, tops[-1][1]
        c.shape([(x - 20, yy - 30), (x + 60, yy - 26), (x + 90, yy + 90), (x + 70, yy + 150), (x + 40, yy + 60), (x - 10, yy + 10)], (176, 44, 40), 1.8)
        c.stroke([(x + 20, yy - 20), (x + 56, yy + 100)], 1.0, (120, 30, 28))
    rgb, m = c.done()
    if names:
        from PIL import Image, ImageDraw, ImageFont
        im = Image.fromarray(rgb); d = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf", 34)
        for (x, yy, w, h), nm in zip(tops[:3], names if isinstance(names, tuple) else ("DANA", "LUIS", "M. OKAFOR")):
            d.text((x + 1, yy + 3), nm, font=f, fill=(150, 150, 146), anchor="mm"); d.text((x, yy + 1), nm, font=f, fill=(34, 32, 34), anchor="mm")
        rgb = np.array(im)
    return rgb, m


# ==== (ep015) the Husker: corn-husk scarecrow with a carved bottle-gourd head (from pipeline/ep015/ep15art.py) ====
import toonkit as _K
CARDI = (226, 184, 62)
def _h_paste(dst, spr, x, y, alpha=1.0):
    rgb, m = spr; h, w = m.shape; H_, W_ = dst.shape[:2]; x, y = int(x), int(y)
    a0, b0, a1, b1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if a1 <= a0 or b1 <= b0: return dst
    dst[b0:b1, a0:a1] = _K.blend(dst[b0:b1, a0:a1], rgb[b0 - y:b1 - y, a0 - x:a1 - x], m[b0 - y:b1 - y, a0 - x:a1 - x] * alpha); return dst
def _h_scale(spr, sc):
    rgb, m = spr; h, w = m.shape; nw, nh = max(2, int(w * sc)), max(2, int(h * sc)); it = cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR
    return cv2.resize(rgb, (nw, nh), interpolation=it), cv2.resize(m, (nw, nh), interpolation=it)
# ---------------------------------------------------------------- the Husker
HUSK = (214, 190, 130); HUSK_D = (168, 140, 86); HUSK_L = (236, 220, 170); TWINE = (120, 86, 52)
GOURD = (176, 156, 84); GOURD_D = (128, 112, 58); SEED = (236, 226, 196); POST = (108, 104, 98)

def _husk_bundle(c, pts_l, pts_r, n, seed, col=HUSK):
    """a bundle of husk strips between a left edge polyline and a right edge polyline (same length)"""
    r = np.random.default_rng(seed)
    poly = list(pts_l) + list(reversed(pts_r)); c.shape(poly, col, 2.4)
    for k in range(n):
        u = (k + 0.5) / n; line = [(a[0] + (b[0] - a[0]) * u + r.uniform(-4, 4), a[1] + (b[1] - a[1]) * u) for a, b in zip(pts_l, pts_r)]
        c.stroke(line, 1.3, HUSK_D if k % 2 else HUSK_L)

def _gourd_head(c, cx, cy, s, look, mouth=1.0, fog=0.0, seed=3):
    """bottle gourd: round bulb (the face) on a long neck going down; look=(dx,dy) slides the carved features"""
    dx, dy = look
    r = np.random.default_rng(seed)
    c.shape([(cx - 70 * s, cy + 150 * s), (cx - 60 * s, cy + 260 * s), (cx + 60 * s, cy + 260 * s), (cx + 70 * s, cy + 150 * s)], GOURD_D, 2.4)   # neck
    bulb = [(cx + math.cos(a) * (150 + 8 * math.sin(a * 5)) * s, cy + math.sin(a) * (175 + 6 * math.cos(a * 3)) * s) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    c.shape(bulb, GOURD, 2.8)
    c.stroke([(cx + 128 * s, cy - 90 * s), (cx + 146 * s, cy), (cx + 128 * s, cy + 100 * s)], 14 * s, sh(GOURD, 0.82))   # soft shade on the right edge
    for k in range(26):   # warts
        a = r.uniform(0, 2 * math.pi); d = r.uniform(0.2, 0.9); x = cx + math.cos(a) * 140 * d * s; y = cy + math.sin(a) * 160 * d * s
        rr = r.uniform(5, 11) * s; c.ell((x - rr, y - rr, x + rr, y + rr), sh(GOURD, 0.9 + r.uniform(0, 0.25)), 1.0)
    for k in range(4): c.stroke([(cx + (-120 + k * 80) * s, cy - 165 * s + abs(k - 1.5) * 20 * s), (cx + (-110 + k * 75) * s + dx * 20 * s, cy + 150 * s)], 1.2, GOURD_D)
    fx, fy = cx + dx * 70 * s, cy + dy * 55 * s; sq = 1 - 0.45 * abs(dx)
    for side in (-1, 1):   # carved eyes, ringed with stuck seeds
        ex = fx + side * 58 * s * sq; ey = fy - 30 * s; er = 30 * s
        c.ell((ex - er * sq * 1.1, ey - er, ex + er * sq * 1.1, ey + er), (14, 10, 8), 2.0)
        pr = 5 * s; c.ell((ex + dx * 8 * s - pr, ey - pr, ex + dx * 8 * s + pr, ey + pr), (250, 236, 200), 0)   # a pinprick of light deep in each hole
        for j in range(9):
            a = j / 9 * 2 * math.pi; sx = ex + math.cos(a) * er * sq * 1.25; sy = ey + math.sin(a) * er * 1.25
            c.shape([(sx - 5 * s, sy), (sx, sy - 8 * s), (sx + 5 * s, sy), (sx, sy + 8 * s)], SEED, 1.0)
    # split crack mouth with seed teeth
    mw = 92 * s * sq; my = fy + 70 * s; mh = 26 * s * mouth
    pts = [(fx - mw, my), (fx - mw * 0.5, my + mh * 0.6), (fx, my + mh), (fx + mw * 0.5, my + mh * 0.6), (fx + mw, my - 4 * s), (fx + mw * 0.4, my - mh * 0.3), (fx - mw * 0.4, my - mh * 0.3)]
    c.shape(pts, (16, 10, 8), 2.0)
    for j in range(8):
        tx = fx - mw * 0.8 + j * mw * 0.23; c.shape([(tx - 7 * s, my - mh * 0.25), (tx + 7 * s, my - mh * 0.25), (tx, my + mh * 0.45)], SEED, 1.0)
    for k in range(9):   # husk tufts on top
        a = -math.pi / 2 + (k - 4) * 0.22; x0 = cx + math.cos(a) * 100 * s; y0 = cy - 150 * s
        c.shape([(x0 - 10 * s, y0), (x0 + math.cos(a) * 110 * s, y0 + math.sin(a) * 120 * s - 30 * s), (x0 + 12 * s, y0)], HUSK if k % 2 else HUSK_L, 1.6)

@functools.lru_cache(maxsize=24)
def husker(look=(0.0, 0.0), cardigan=False, post=True, seed=1):
    """full scarecrow on its post; sprite 900 x 1500; the post's foot at (450, 1480); head centre (450, 300)"""
    c = Canvas(900, 1500)
    if post:
        c.shape([(436, 520), (464, 520), (468, 1480), (432, 1480)], POST, 2.2, smooth=False)
        c.shape([(110, 620), (790, 610), (790, 640), (110, 650)], POST, 2.0, smooth=False)
    # arms: long drooping husk bundles, then thin split fingers
    for side in (-1, 1):
        sx = 450 + side * 110
        L_ = [(sx, 600), (450 + side * 260, 640), (450 + side * 330, 760), (450 + side * 345, 900)]
        Rr = [(sx, 690), (450 + side * 220, 720), (450 + side * 285, 800), (450 + side * 300, 910)]
        _husk_bundle(c, L_, Rr, 5, seed + side)
        c.stroke([(450 + side * 300, 880), (450 + side * 346, 880)], 6, TWINE)
        for j in range(4):   # fingers
            bx = 450 + side * (302 + j * 14); c.shape([(bx - 5, 905), (bx + side * 10 + 4, 905 + 120 + j * 14), (bx + side * 6, 1050 + j * 16), (bx + 6, 905)], HUSK_L, 1.6)
    # torso: husks bundled, tied at the waist, skirt of loose husks below
    _husk_bundle(c, [(330, 580), (300, 760), (350, 940)], [(570, 580), (600, 760), (550, 940)], 9, seed + 5)
    c.stroke([(345, 940), (555, 940)], 7, TWINE)
    r = np.random.default_rng(seed)
    for k in range(13):
        x0 = 350 + k * 16; c.shape([(x0, 935), (x0 + r.uniform(-40, 40), 1180 + r.uniform(-40, 60)), (x0 + 18, 935)], HUSK if k % 2 else HUSK_D, 1.4)
    if cardigan:   # June's yellow cardigan buttoned wrong over the husks, sleeves hanging
        c.shape([(300, 580), (600, 580), (630, 960), (270, 960)], CARDI, 2.4)
        c.shape([(440, 600), (460, 600), (470, 960), (430, 960)], sh(CARDI, 0.82), 1.4, smooth=False)
        for j in range(5): c.ell((455, 650 + j * 60, 471, 666 + j * 60), (240, 230, 200), 1.0)
        for side in (-1, 1): c.shape([(450 + side * 150, 590), (450 + side * 280, 640), (450 + side * 300, 820), (450 + side * 230, 830), (450 + side * 160, 700)], CARDI, 2.0)
    c.stroke([(380, 575), (520, 575)], 8, TWINE)                    # tied at the neck
    _gourd_head(c, 450, 300, 1.0, look, seed=seed + 2)
    if cardigan:   # her bun's hair clip stuck in the husk tufts
        c.shape([(510, 150), (580, 130), (586, 150), (516, 170)], (200, 60, 80), 1.4)
    return c.done()

@functools.lru_cache(maxsize=8)
def husker_face(look=(0.0, 0.0), bg=(150, 168, 130), cardigan=False):
    """1400 x 2400 close-up: head and shoulders against the garden (blurred)"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = bg
    img = (img.astype(np.float32) * np.linspace(1.15, 0.7, 2400)[:, None, None]).clip(0, 255).astype(np.uint8)
    spr = _h_scale(husker(look, cardigan, True, 7), 2.6)
    _h_paste(img, spr, 700 - 450 * 2.6, 1150 - 300 * 2.6)
    return img



# ---- added for ep016 (The Wish Tin): the Answerer - a tall thing folded out of charred paper that answers burned wishes in ash
# answerer(unfold, glow, seed): sprite 1000x1800, head centre (500, 380); unfold < 0.3 = folded small like a burnt paper square
# answerer_scare(k): 1400x2400 scare frame, the head bursting out of a stove door at the camera
import toonkit as _K
from rt2 import Canvas, sh
def _a_paste_sprite(dst, spr, x, y, alpha=1.0):
    rgb, m = spr; h, w = m.shape; H_, W_ = dst.shape[:2]; x, y = int(x), int(y)
    a0, b0, a1, b1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if a1 <= a0 or b1 <= b0: return dst
    dst[b0:b1, a0:a1] = _K.blend(dst[b0:b1, a0:a1], rgb[b0 - y:b1 - y, a0 - x:a1 - x], m[b0 - y:b1 - y, a0 - x:a1 - x] * alpha)
    return dst
def _a_scale_spr(spr, sc):
    rgb, m = spr; h, w = m.shape; nw, nh = max(2, int(w * sc)), max(2, int(h * sc))
    it = cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR
    return cv2.resize(rgb, (nw, nh), interpolation=it), cv2.resize(m, (nw, nh), interpolation=it)
def _a_glow_at(img, pts, r, col, k=1.0):
    """additive ember glow around points"""
    g = np.zeros(img.shape[:2], np.float32)
    for (x, y) in pts: cv2.circle(g, (int(x), int(y)), int(r), 1.0, -1)
    g = cv2.GaussianBlur(g, (0, 0), r * 0.9) * k
    return np.clip(img.astype(np.float32) + g[..., None] * np.array(col, np.float32), 0, 255).astype(np.uint8)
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
        out = _a_glow_at(rgb, pts, 26, EMBER, 1.3 * glow)
        out = _a_glow_at(out, [(cx - 60, cy - 30), (cx + 70, cy - 40)], 12, EMBER, 0.8 * glow)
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
    rgb = _a_glow_at(rgb, embers, 10, EMBER, 0.9 * glow)
    rgb = _a_glow_at(rgb, eyes, 16, EMBER, 1.6 * glow)
    for (x, y) in eyes: cv2.circle(rgb, (x + 4, y + 2), 7, (255, 220, 160), -1)
    rgb = _a_glow_at(rgb, [(400, 478), (470, 480), (540, 476), (600, 474)], 12, EMBER, 0.9 * glow)
    return rgb, m

@functools.lru_cache(maxsize=12)
def answerer_scare(k=1.0):
    """the scare: stove door frame filling the screen, the burnt-paper head bursting out of it at the camera, fingers hooked
    round the iron frame, soot blowing out"""
    img = np.zeros((2400, 1400, 3), np.uint8); img[:] = (14, 12, 12)
    sc = 2.9 + 0.5 * k
    spr = _a_scale_spr(answerer(1.0, 1.4, 5), sc)
    _a_paste_sprite(img, spr, 700 - 500 * sc, 1150 - 380 * sc)
    # iron door frame around everything (the opening), fingers wrapping it at the sides
    cv2.rectangle(img, (0, 0), (1400, 2400), (46, 46, 52), 120)
    for side, x in ((-1, 120), (1, 1280)):
        for j in range(4):
            y = 900 + j * 110; cv2.line(img, (x, y), (x - side * 140, y + 30), (24, 22, 22), 30); cv2.circle(img, (x - side * 140, y + 30), 16, (255, 150, 60), -1)
    img = _a_glow_at(img, [(x, 900 + j * 110 + 30) for x in (260, 1140) for j in range(4)], 22, EMBER, 1.0)
    r = np.random.default_rng(int(k * 10))
    soot = np.zeros(img.shape[:2], np.float32)
    for q in range(500): cv2.circle(soot, (int(r.uniform(0, 1400)), int(r.uniform(0, 2400))), int(r.uniform(2, 9)), 1, -1)
    soot = cv2.GaussianBlur(soot, (0, 0), 2)[..., None] * 0.6
    img = (img * (1 - soot) + soot * np.array([60, 56, 54])).astype(np.uint8)
    return img



# ================================================================ (long005) THE BRIGHT MAN (copied from long005/long5art.py; see LIBRARY.md)
import functools, math, numpy as np, cv2
from rt2 import Canvas, sh, INK
def _bm_rect(c, x0, y0, x1, y1, fill, lw=2.0, line=INK):
    c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, lw, smooth=False, line=line)
GLASS, GLASS_D, GLASS_L = (170, 214, 204), (112, 156, 150), (226, 246, 240)
BRASS, BRASS_D = (184, 146, 70), (120, 90, 40)
OILSKIN, OILSKIN_D = (196, 166, 64), (134, 110, 40)
LIGHT = (255, 248, 214)
BW, BFLOOR, BHEAD = 1000, 2160, (500, 320)

def glow_at(rgb, pts, rad, col=LIGHT, k=1.0):
    """additive soft glow at points (works on any rgb image)"""
    h, w = rgb.shape[:2]; g = np.zeros((h // 4 + 1, w // 4 + 1), np.float32)
    for (x, y) in pts:
        if -rad * 3 < x < w + rad * 3 and -rad * 3 < y < h + rad * 3: cv2.circle(g, (int(x / 4), int(y / 4)), max(1, int(rad / 4)), 1.0, -1)
    g = cv2.GaussianBlur(g, (0, 0), max(1.0, rad / 6)); g = cv2.resize(g, (w, h))
    return np.clip(rgb.astype(np.float32) + g[..., None] * np.array(col, np.float32) * k, 0, 255).astype(np.uint8)

def _ring(c, cx, cy, rx, ry, fill=GLASS, lw=2.2):
    c.ell((cx - rx, cy - ry, cx + rx, cy + ry), fill, lw)
    c.ell((cx - rx * 0.78, cy - ry * 0.55, cx + rx * 0.78, cy + ry * 0.55), sh(fill, 0.86), 1.2)
    c.stroke([(cx - rx * 0.6, cy - ry * 0.35), (cx, cy - ry * 0.62), (cx + rx * 0.5, cy - ry * 0.4)], 2.2, GLASS_L)

def lens_face(c, cx, cy, s=1.0, face=0.0):
    """round faceted lens head: concentric glass ridges in a brass rim, one white burning point; face>0 cracks it into a radial smile"""
    R0 = 150 * s
    c.ell((cx - R0 - 14 * s, cy - R0 - 14 * s, cx + R0 + 14 * s, cy + R0 + 14 * s), BRASS, 2.6)
    for k in range(6):
        r = R0 * (1 - k * 0.15); col = [GLASS, GLASS_D, GLASS, GLASS_L, GLASS, GLASS_D][k]
        c.ell((cx - r, cy - r * 1.02, cx + r, cy + r * 1.02), col, 1.6)
        c.stroke([(cx - r * 0.7, cy - r * 0.62), (cx - r * 0.1, cy - r * 0.92)], 2.0 * s, GLASS_L)
    for a in range(0, 360, 45):   # rim bolts
        x = cx + math.cos(math.radians(a)) * (R0 + 7 * s); y = cy + math.sin(math.radians(a)) * (R0 + 7 * s); c.ell((x - 5 * s, y - 5 * s, x + 5 * s, y + 5 * s), BRASS_D, 0)
    if face > 0.02:   # jagged radial crack opening like a grin below the point
        pts = []
        for j, a in enumerate(np.linspace(math.radians(15), math.radians(165), 11)):
            rr = R0 * (0.82 if j % 2 == 0 else 0.5 + 0.1 * face)
            pts.append((cx + math.cos(a) * rr * (0.5 + 0.5 * face), cy + 20 * s + math.sin(a) * rr * (0.35 + 0.55 * face)))
        c.shape([(cx - R0 * 0.42 * (0.5 + 0.5 * face), cy + 30 * s)] + pts + [(cx + R0 * 0.42 * (0.5 + 0.5 * face), cy + 30 * s)], (255, 252, 236), 2.0, smooth=False)
        for a in np.linspace(0, 2 * math.pi, 9, endpoint=False):
            c.stroke([(cx + math.cos(a) * 20 * s, cy + math.sin(a) * 20 * s), (cx + math.cos(a + 0.2) * R0 * 0.95, cy + math.sin(a + 0.2) * R0 * 0.95)], 1.6, (40, 46, 44))
    c.ell((cx - 26 * s, cy - 26 * s, cx + 26 * s, cy + 26 * s), (255, 255, 250), 0)

def _rod(c, a, b, w):
    dx, dy = b[0] - a[0], b[1] - a[1]; L_ = math.hypot(dx, dy) + 1e-6; nx, ny = -dy / L_ * w, dx / L_ * w
    c.shape([(a[0] + nx, a[1] + ny), (b[0] + nx * 0.8, b[1] + ny * 0.8), (b[0] - nx * 0.8, b[1] - ny * 0.8), (a[0] - nx, a[1] - ny)], BRASS, 2.0, smooth=False)
    c.stroke([(a[0] + nx * 0.5, a[1] + ny * 0.5), (b[0] + nx * 0.4, b[1] + ny * 0.4)], 2.4, (230, 200, 130), smooth=False)

def prism_hand(c, wr, ang, L=1.0, spread=1.0, n=4):
    """splinter-of-prism fingers: long thin glass shards fanning from a brass cuff"""
    c.ell((wr[0] - 22, wr[1] - 22, wr[0] + 22, wr[1] + 22), BRASS_D, 2.0)
    tips = []
    for j in range(n):
        a = math.radians(ang + (j - (n - 1) / 2) * 16 * spread); Lj = (230 + 50 * (1 - abs(j - (n - 1) / 2) / 2)) * L
        tip = (wr[0] + math.cos(a) * Lj, wr[1] + math.sin(a) * Lj); p = (-math.sin(a) * 11, math.cos(a) * 11)
        mid = (wr[0] + math.cos(a) * Lj * 0.45, wr[1] + math.sin(a) * Lj * 0.45)
        c.shape([(wr[0] + p[0], wr[1] + p[1]), (mid[0] + p[0] * 1.3, mid[1] + p[1] * 1.3), tip, (mid[0] - p[0] * 1.1, mid[1] - p[1] * 1.1), (wr[0] - p[0], wr[1] - p[1])], GLASS_L, 1.6, smooth=False)
        c.stroke([mid, tip], 1.4, (255, 190, 200)); c.stroke([(mid[0] + p[0] * 0.6, mid[1] + p[1] * 0.6), tip], 1.2, (170, 200, 255))   # rainbow edge
        tips.append(tip)
    return tips

@functools.lru_cache(maxsize=48)
def bright_man(face=0.0, reach=0.0, glow_k=1.0, rags=True, lean=0.0, seed=1):
    """sprite BW x 2300 (RGBA): feet floor at y BFLOOR, head centre BHEAD. face 0 = a single burning point, 1 = cracked radial grin.
    reach 0 = arms hanging, 1 = both arms forward/up, fingers spread toward camera."""
    r = np.random.default_rng(seed); c = Canvas(BW, 2300); cx = 500
    hot = []
    # legs: two tall columns of stacked glass rings, brass-banded, ending in points (it never quite stands on the floor)
    for s_ in (-1, 1):
        x0 = cx + s_ * 80
        for k in range(14):
            y = 1300 + k * 60; rx = 46 - k * 1.2
            _ring(c, x0 + s_ * k * 3, y, rx, 24, GLASS if k % 3 else GLASS_D, 1.8)
            if k % 4 == 3: _bm_rect(c, x0 + s_ * k * 3 - rx - 4, y - 6, x0 + s_ * k * 3 + rx + 4, y + 6, BRASS, 1.4)
        c.shape([(x0 + s_ * 42 - 34, 2130), (x0 + s_ * 42 + 34, 2130), (x0 + s_ * 42, 2175)], BRASS, 1.8, smooth=False)
        hot += [(x0 + s_ * 20, 1500), (x0 + s_ * 30, 1800)]
    # torso: a lens-like ribcage of wide glass rings stacked, narrowing to a waist, brass bands; light burning between the ribs
    for k in range(13):
        y = 560 + k * 60; rx = 230 - abs(k - 3.5) * 14 - max(0, k - 7) * 10
        _ring(c, cx + lean * k * 4, y, rx, 40, [GLASS, GLASS_D, GLASS_L][k % 3], 2.2)
        if k % 3 == 2: _bm_rect(c, cx + lean * k * 4 - rx - 6, y - 8, cx + lean * k * 4 + rx + 6, y + 8, BRASS, 1.6)
        hot.append((cx + lean * k * 4, y))
    c.stroke([(cx, 540), (cx + lean * 50, 1320)], 6, (255, 250, 230))          # the bright core
    # oilskin rags over the shoulders (the keeper's coat it took)
    if rags:   # narrow, filthy, shredded: hangs from the shoulders in long uneven strips, open down the front so the glass ribs show
        OS, OSD = (150, 128, 56), (96, 80, 34)
        for s_ in (-1, 1):
            strips = []
            for j in range(5):
                x0 = cx + s_ * (70 + j * 46); L_ = 380 + r.uniform(0, 520) * (1 if j % 2 else 0.6)
                c.shape([(x0 - 22, 470 + j * 12), (x0 + 24, 470 + j * 12), (x0 + s_ * 14 + 18, 470 + L_), (x0 + s_ * 10, 470 + L_ + 40), (x0 + s_ * 8 - 20, 470 + L_)], OS if j % 2 else OSD, 1.8, smooth=False)
                c.stroke([(x0, 500 + j * 12), (x0 + s_ * 10, 440 + L_)], 1.2, (70, 60, 28))
            c.shape([(cx + s_ * 60, 455), (cx + s_ * 250, 500), (cx + s_ * 280, 620), (cx + s_ * 150, 600), (cx + s_ * 80, 540)], OS, 2.0, smooth=False)   # shoulder yoke
            for k in range(3): c.ell((cx + s_ * (140 + k * 40) - 9, 560 + k * 30 - 9, cx + s_ * (140 + k * 40) + 9, 560 + k * 30 + 9), (16, 16, 18), 0)   # holes
    # arms: long brass rods with glass-ring joints, prism fingers
    for s_ in (-1, 1):
        sho = (cx + s_ * 250, 540)
        k = reach
        el = (cx + s_ * (320 + 60 * k), 940 - 320 * k); wr = (cx + s_ * (330 + 40 * k), 1340 - 700 * k)
        a_dn, a_up = 90 - s_ * 8, (-60 if s_ > 0 else 240)
        ang = a_dn + (a_up - a_dn) * k
        _rod(c, sho, el, 18); _ring(c, el[0], el[1], 30, 22, GLASS, 1.8); _rod(c, el, wr, 15)
        hot += prism_hand(c, wr, ang, 1.0 + 0.2 * reach, 1.0 + 0.6 * reach)
    # neck + head
    for k in range(3): _ring(c, cx, 470 - k * 30, 50 - k * 6, 16, GLASS_D, 1.6)
    lens_face(c, BHEAD[0], BHEAD[1], 1.0, face)
    rgb, m = c.done()
    # glow: light burning inside + a halo around the whole figure (it is made of light)
    rgb = glow_at(rgb, hot, 40, LIGHT, 0.4 * glow_k)
    rgb = glow_at(rgb, [BHEAD], 90, LIGHT, 1.2 * glow_k)
    halo = cv2.GaussianBlur(m, (0, 0), 26) * 0.55 * glow_k
    m2 = np.maximum(m, halo)
    add = np.clip(halo - m, 0, 1)[..., None]
    rgb = np.clip(rgb.astype(np.float32) * (1 - add) + add * np.array(LIGHT, np.float32), 0, 255).astype(np.uint8)
    return rgb, m2



# ================================================================ (ep017 THE LAST WASH) the Mitter - a thing of hanging car-wash cloth strips
import functools, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from rt2 import Canvas
import toonkit as _mt_K
F_HAND_MT = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBoldItalic.ttf"
FELT = (78, 92, 112); FELT_D = (52, 62, 78); FELT_L = (110, 124, 142)
FOAM = (236, 230, 236)
def _mt_paste(dst, spr, x, y, alpha=1.0):
    rgb, m = spr; h, w = m.shape; H_, W_ = dst.shape[:2]; x, y = int(x), int(y)
    a0, b0, a1, b1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if a1 <= a0 or b1 <= b0: return dst
    dst[b0:b1, a0:a1] = _mt_K.blend(dst[b0:b1, a0:a1], rgb[b0 - y:b1 - y, a0 - x:a1 - x], m[b0 - y:b1 - y, a0 - x:a1 - x] * alpha)
    return dst
def _mt_scale(spr, sc):
    rgb, m = spr; h, w = m.shape; nw, nh = max(2, int(w * sc)), max(2, int(h * sc))
    it = cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR
    return cv2.resize(rgb, (nw, nh), interpolation=it), cv2.resize(m, (nw, nh), interpolation=it)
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
        d.text((tx, ty), s, font=ImageFont.truetype(F_HAND_MT, size), fill=255, anchor="mm", stroke_width=6, stroke_fill=255)
        m = np.array(im.filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255 * text_k; a *= (1 - m * 0.95)
    return rgb.astype(np.uint8), a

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
    spr = mitter(1.0, 1.0, 4); spr = _mt_scale(spr, sc)
    _mt_paste(img, spr, 700 - 500 * sc, 1150 - 470 * sc)
    c = Canvas(1400, 2400)   # the front headrests/seat backs in the near foreground, framing it
    for x0, x1 in ((-120, 330), (1070, 1520)):
        c.shape([(x0, 900), (x1, 900), (x1 + 20, 2400), (x0 - 20, 2400)], (70, 58, 64), 3.0)
        c.shape([(x0 + 40, 560), (x1 - 40, 560), (x1 - 20, 900), (x0 + 20, 900)], (80, 66, 72), 3.0)
    fr, m = c.done(); img = _mt_K.blend(img, fr, m)
    r = np.random.default_rng(int(k * 10) + 3); d = np.zeros(img.shape[:2], np.float32)
    for q in range(260): cv2.circle(d, (int(r.uniform(0, 1400)), int(r.uniform(0, 2400))), int(r.uniform(3, 12)), 1, -1)
    d = cv2.GaussianBlur(d, (0, 0), 2)[..., None] * 0.55
    return (img * (1 - d) + d * np.array([200, 220, 235])).astype(np.uint8)
