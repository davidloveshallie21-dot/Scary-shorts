"""Long #4 art: THE LAST LOAD. Sets 2400x1350 (detailed props), the cast (realtoon), the Tenant (new creature: a very tall thing
made of hanging coats on wire hangers, wire-hanger fingers, a porcelain door-plate face, shoes that never touch the floor),
the box truck, the family photos, the clipboard, the journal, the phone texts."""
import functools, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
import realtoon as R
import toonfx as X
from rt2 import Canvas, spline, sh, SS, INK

SW, SH = 2400, 1350
_shape0 = Canvas.shape
def _shape(self, pts, fill, lw=2.2, closed=True, smooth=None, line=INK):
    """(long4) shapes with 5 or fewer points are drawn with straight edges unless smooth=True is asked for (boxes, panels, blankets)"""
    if smooth is None: smooth = len(pts) > 5
    return _shape0(self, pts, fill, lw, closed, smooth, line)
Canvas.shape = _shape
ST, HC = R.SKIN_TONES, R.HAIR_COLORS
FB = K.FONT_SB
HAND = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
import glob as _g
_cands = [p for p in _g.glob("/usr/share/fonts/truetype/google-fonts/ofl/*/*.ttf") if any(k in p.lower() for k in ("homemade", "lacrimo", "kalam", "caveat", "shadowsinto", "indieflower", "reenie", "nothing"))]
OLDHAND = sorted(_cands)[0] if _cands else HAND

# ---------------------------------------------------------------- cast (inclusive: skin tones, builds, ages)
NAVY = (38, 56, 92); VEST = (196, 214, 58)
LOU = R.Look(female=True, skin=(198, 160, 124), hair=(96, 92, 92), hair_style="undercut", temples=(176, 174, 170), top=NAVY, top_style="tshirt", polo=True,
             vest=VEST, build="heavy", age=47, lips=(150, 92, 86), iris=(60, 40, 30))
BENNY = R.Look(female=False, skin=ST["tan"], hair=(30, 26, 26), hair_style="buzz", top=(44, 46, 52), top_style="hoodie", top2=NAVY, build="athletic", age=20, iris=(60, 40, 30))
BENNY_COAT = R.Look(female=False, skin=ST["tan"], hair=(30, 26, 26), hair_style="buzz", top=(112, 86, 62), top_style="coat", top2=NAVY, build="athletic", age=20, iris=(60, 40, 30))
WENDELL = R.Look(female=False, skin=ST["dark"], hair=(170, 168, 164), hair_style="short", beard=(178, 174, 168), cap=(92, 70, 50), top=(150, 108, 60), top_style="jacket",
                 top2=(70, 74, 82), build="slim", age=63, iris=(60, 40, 30), shoulder_k=1.02)
KASIA = R.Look(female=True, skin=ST["fair"], hair=(168, 64, 36), hair_style="braid", top=(84, 96, 62), top_style="jacket", top2=NAVY, build="curvy", age=29,
               lips=(170, 84, 84), iris=(70, 110, 90))
# Edda Hollis + family (photos only)
EDDA_CHILD = R.Look(female=True, skin=ST["porcelain"], hair=(150, 120, 80), hair_style="bob", top=(236, 232, 222), top_style="sweater", build="slim", age=6)
EDDA_YOUNG = R.Look(female=True, skin=ST["porcelain"], hair=(60, 44, 34), hair_style="bun", top=(120, 110, 120), top_style="coat", top2=(230, 226, 216), build="slim", age=24)
EDDA_MID = R.Look(female=True, skin=ST["porcelain"], hair=(90, 70, 56), hair_style="bob", top=(150, 90, 70), top_style="sweater", build="average", age=48)
EDDA_GRAY = R.Look(female=True, skin=ST["porcelain"], hair=(176, 174, 170), hair_style="bun", top=(90, 110, 130), top_style="sweater", build="average", age=72)
EDDA_OLD = R.Look(female=True, skin=ST["porcelain"], hair=(226, 224, 220), hair_style="bun", top=(120, 90, 110), top_style="sweater", build="slim", age=88, glasses=True)
EDDA_MA = R.Look(female=True, skin=ST["fair"], hair=(70, 50, 40), hair_style="bun", top=(70, 60, 70), top_style="coat", top2=(220, 216, 206), build="average", age=34)
EDDA_PA = R.Look(female=False, skin=ST["fair"], hair=(60, 46, 36), hair_style="short", mustache=(60, 46, 36), top=(60, 58, 62), top_style="jacket", top2=(226, 222, 214), build="average", age=38)
HUSBAND = R.Look(female=False, skin=ST["light"], hair=(40, 34, 30), hair_style="short", top=(70, 70, 80), top_style="jacket", top2=(230, 228, 222), build="athletic", age=27)
KID1 = R.Look(female=False, skin=ST["porcelain"], hair=(120, 90, 60), hair_style="messy", top=(170, 80, 60), top_style="sweater", build="slim", age=8)
KID2 = R.Look(female=True, skin=ST["porcelain"], hair=(90, 64, 46), hair_style="bob", top=(90, 130, 150), top_style="sweater", build="slim", age=6)

def _txt(c, xy, s, size, col=(40, 30, 30), font=FB, anchor="mm"):
    c.d.text((xy[0] * SS, xy[1] * SS), s, font=ImageFont.truetype(font, int(size * SS)), fill=tuple(col) + (255,), anchor=anchor)

def glow(rgb, pts, col=(70, 46, 14), rad=(420, 360)):
    h, w = rgb.shape[:2]; yy, xx = np.mgrid[0:h:2, 0:w:2].astype(np.float32); g = np.zeros(yy.shape, np.float32)
    for (x, y) in pts: g += np.exp(-(((xx - x) / rad[0]) ** 2 + ((yy - y) / rad[1]) ** 2))
    g = cv2.resize(g, (w, h))
    return np.clip(rgb.astype(np.float32) + g[..., None] * np.array(col, np.float32), 0, 255).astype(np.uint8)

def rect(c, x0, y0, x1, y1, fill, lw=2.0, line=INK):
    c.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, lw, smooth=False, line=line)

# ================================================================ THE TENANT (new creature)
WOOL, WOOL_D = (34, 34, 40), (24, 24, 30)
HERR, HERR_D = (104, 80, 58), (78, 60, 44)
OIL, OIL_D = (56, 66, 52), (40, 48, 38)
FUR, FUR_D = (150, 146, 140), (110, 106, 100)
WIRE, WIRE_HI, WIRE_D = (150, 154, 160), (236, 238, 242), (70, 72, 78)
PORC, PORC_D, GOLD = (238, 236, 226), (196, 198, 196), (176, 148, 84)

def wire(c, pts, w=7.0, smooth=True):
    """a bent wire-hanger line: dark ink edge, steel body, bright specular streak"""
    c.stroke(pts, w + 3.2, INK[:3], smooth); c.stroke(pts, w, WIRE, smooth)
    c.stroke([(x - w * 0.18, y - w * 0.22) for x, y in pts], max(1.2, w * 0.3), WIRE_HI, smooth)

def hanger(c, cx, y, half=250, drop=70, hook=True):
    """an old wire coat hanger: a triangle shoulder with a twisted neck and a question-mark hook"""
    neck = (cx, y - drop)
    wire(c, [(cx - half, y), (cx - half * 0.6, y - drop * 0.4), neck], 7, False)
    wire(c, [neck, (cx + half * 0.6, y - drop * 0.4), (cx + half, y)], 7, False)
    wire(c, [(cx - half, y), (cx + half, y)], 6, False)
    for k in range(3): wire(c, [(cx - 7, neck[1] - k * 9), (cx + 7, neck[1] - k * 9 - 5)], 4, False)   # the twist
    if hook: wire(c, [(cx, neck[1] - 26), (cx, neck[1] - 60), (cx + 18, neck[1] - 92), (cx + 44, neck[1] - 84), (cx + 46, neck[1] - 58)], 6.5)

def _coat(c, cx, top, hem, half_top, half_hem, col, dk, lapel=True, buttons=4, pockets=True, belt=False, sway=0.0, ragged=0, void=0.0):
    """one long coat hanging straight off its shoulders: front panels, lapels, buttons, pockets, folds.
    ragged: number of torn tatters along the hem; void: width of the open front showing pitch black (nobody inside)"""
    sx = sway * 30
    hemline = [(cx + half_hem + sx, hem)]
    if ragged:
        rr = np.random.default_rng(int(cx + top))
        for k in range(1, ragged * 2):
            u = k / (ragged * 2); x = cx + half_hem + sx - u * 2 * half_hem
            hemline.append((x, hem + (rr.uniform(30, 90) if k % 2 else rr.uniform(-20, 10))))
    else: hemline += [(cx + half_hem * 0.4 + sx, hem + 12), (cx - half_hem * 0.3 + sx, hem + 6)]
    hemline.append((cx - half_hem + sx, hem - 6))
    body = [(cx - half_top, top), (cx - half_top * 0.4, top - 14), (cx + half_top * 0.4, top - 14), (cx + half_top, top), (cx + half_top * 1.04, top + 90)] + hemline + [(cx - half_top * 1.04, top + 90)]
    c.shape(body, col, 2.6, smooth=not ragged)
    c.shape([(cx + 6, top + 40), (cx + half_top * 0.9, top + 60), (cx + half_hem * 0.93 + sx, hem - 40), (cx + 30 + sx, hem - 30)], dk, 0, smooth=False)   # shadow side
    if void:
        c.shape([(cx - 10, top + 20), (cx + 10, top + 20), (cx + void * 0.5 + sx, hem - 20), (cx + void * 0.2 + sx, hem + 30), (cx - void * 0.4 + sx, hem + 24), (cx - void * 0.5 + sx, hem - 20)], (6, 5, 8), 1.6)
    c.stroke([(cx + 4, top + 30), (cx + 10 + sx * 0.6, hem + 8)], 2.0)                                       # front opening
    for k in range(5):                                                                                       # long hanging folds
        fx = cx - half_hem * 0.75 + k * half_hem * 0.36
        c.stroke([(cx - half_top * 0.7 + k * half_top * 0.34, top + 160), (fx + sx * 0.8, hem - 20)], 1.2, sh(col, 0.62))
    if lapel:
        c.shape([(cx - 20, top - 8), (cx - half_top * 0.62, top + 10), (cx - half_top * 0.5, top + 120), (cx - 6, top + 320)], sh(col, 1.18), 1.8)
        c.shape([(cx + 20, top - 8), (cx + half_top * 0.62, top + 10), (cx + half_top * 0.5, top + 120), (cx + 14, top + 320)], sh(col, 0.9), 1.8)
    for k in range(buttons):
        by = top + 340 + k * 150; c.ell((cx - 26, by - 13, cx - 2, by + 13), (40, 34, 30), 1.4); c.ell((cx - 20, by - 6, cx - 13, by + 1), (120, 110, 96))
    if pockets:
        for s_ in (-1, 1):
            px = cx + s_ * half_top * 0.62; py = top + (hem - top) * 0.55
            c.shape([(px - 60, py), (px + 60, py - 6), (px + 62, py + 22), (px - 58, py + 28)], sh(col, 0.85), 1.6, smooth=False)
    if belt:
        by = top + (hem - top) * 0.42; c.shape([(cx - half_top * 1.06, by), (cx + half_top * 1.06, by), (cx + half_top * 1.08, by + 30), (cx - half_top * 1.08, by + 30)], sh(col, 0.8), 1.8, smooth=False)
        rect(c, cx - 30, by - 4, cx + 30, by + 34, (150, 130, 80), 1.6)

def _sleeve(c, sh_pt, cuff, w0, w1, col):
    (ax, ay), (bx, by) = sh_pt, cuff; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    mid = ((ax + bx) / 2 + nx * 10, (ay + by) / 2 + 20)
    c.shape([(ax + nx * w0 / 2, ay + ny * w0 / 2), (mid[0] + nx * (w0 + w1) / 4, mid[1] + ny * (w0 + w1) / 4), (bx + nx * w1 / 2, by + ny * w1 / 2),
             (bx - nx * w1 / 2, by - ny * w1 / 2), (mid[0] - nx * (w0 + w1) / 4, mid[1] - ny * (w0 + w1) / 4), (ax - nx * w0 / 2, ay - ny * w0 / 2)], col, 2.4)
    for k in range(3):   # crumpled empty-sleeve folds
        q = 0.3 + 0.2 * k; c.stroke([(ax + dx * q - nx * w0 * 0.3, ay + dy * q - ny * w0 * 0.3), (ax + dx * q + nx * w0 * 0.2, ay + dy * q + ny * w0 * 0.2 + 16)], 1.4, sh(col, 0.6))
    c.shape([(bx + nx * w1 * 0.6, by + ny * w1 * 0.6 - 6), (bx - nx * w1 * 0.6, by - ny * w1 * 0.6 - 6), (bx - nx * w1 * 0.58, by - ny * w1 * 0.58 + 22), (bx + nx * w1 * 0.58, by + ny * w1 * 0.58 + 22)], sh(col, 0.78), 1.8)   # cuff

def wire_hand(c, cuff, ang, L=1.0, curl=0.0, spread=1.0, n=4):
    """long fingers bent out of coat hangers coming out of an empty cuff: each one a wire with two bends and a little hooked tip"""
    x, y = cuff; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def P(u, v): return (x + (u * ca - v * sa), y + (u * sa + v * ca))
    for i in range(n):
        off = (i - (n - 1) / 2) * 26 * spread; ln = (150 + (i in (1, 2)) * 40) * L
        k1 = curl * (0.6 + 0.15 * i); k2 = curl * 1.3
        p0 = P(off * 0.4, 0); p1 = P(off, ln * 0.42); p2 = P(off + k1 * 60 + off * 0.2, ln * 0.78 - k1 * 30); p3 = P(off + k2 * 120 + off * 0.3, ln * (1.0 - 0.5 * curl) - k2 * 40)
        tip = P(off + k2 * 150 + off * 0.3 - 18, ln * (1.0 - 0.5 * curl) - k2 * 80 + 14)
        wire(c, [p0, p1, p2, p3], 6.5)
        wire(c, [p3, tip], 5.5, False)
        for q in (p1, p2): c.ell((q[0] - 6, q[1] - 6, q[0] + 6, q[1] + 6), WIRE_D, 1.2)              # little kinks where the wire was bent
    for k in range(3): wire(c, [P(-14, -10 - k * 8), P(14, -16 - k * 8)], 4, False)                       # twisted wire knot at the wrist

def _shoe(c, x, y, s=1, ang=0.0):
    """an old black lace-up shoe, hanging (toe tipped down a little)"""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def P(u, v): return (x + (s * u * ca - v * sa), y + (s * u * sa + v * ca))
    c.shape([P(-30, -40), P(30, -44), P(40, 0), P(86, 18), P(92, 40), P(40, 48), P(-36, 46), P(-40, 10)], (26, 24, 26), 2.4)
    c.shape([P(-38, 38), P(92, 34), P(92, 46), P(-36, 50)], (60, 54, 50), 1.2)                        # sole
    for k in range(3): c.stroke([P(-4 + k * 14, -18 + k * 6), P(14 + k * 14, -24 + k * 6)], 1.6, (180, 176, 170))   # laces
    c.stroke([P(40, 6), P(80, 22)], 2.0, (90, 88, 92))                                                 # shine
    c.ell((P(-10, -46)[0] - 8, P(-10, -46)[1] - 4, P(-10, -46)[0] + 8, P(-10, -46)[1] + 4), (14, 12, 14))   # empty opening

def face_plate(c, cx, cy, s=1.0, mouth=0.0, tilt=0.0, crack=0.0, eyes=1.0):
    """the face: a long narrow porcelain door-handle plate (escutcheon), mothball white, worn gold rim, crackle glaze,
    two screw holes for eyes, a keyhole for a mouth (mouth 0..1 stretches the keyhole open long and black)"""
    a = math.radians(tilt); ca, sa = math.cos(a), math.sin(a)
    def P(u, v): return (cx + (u * ca - v * sa) * s, cy + (u * sa + v * ca) * s)
    outline = [(0, -230), (34, -214), (52, -170), (46, -120), (60, -60), (62, 40), (52, 120), (62, 170), (44, 214), (0, 236), (-44, 214), (-62, 170), (-52, 120), (-62, 40), (-60, -60), (-46, -120), (-52, -170), (-34, -214)]
    c.shape([P(u + 8, v + 10) for u, v in outline], (40, 40, 44), 0)                                  # its shadow
    c.shape([P(u * 1.08, v * 1.04) for u, v in outline], GOLD, 2.6)                                   # gold rim
    c.shape([P(u * 0.96, v * 0.97) for u, v in outline], PORC, 1.6)
    c.shape([P(u * 0.9 + 6, v * 0.92) for u, v in outline[2:9]] + [P(30, 200), P(20, -180)], PORC_D, 0)   # side shading
    c.stroke([P(-34, -180), P(-40, -40), P(-36, 120)], 5 * s, (252, 252, 248))                      # glaze highlight
    for pts in (((-20, -150), (-6, -120), (-18, -96), (-4, -70)), ((30, -40), (16, -10), (34, 20)), ((-40, 60), (-24, 84), (-38, 120)), ((10, 150), (26, 176), (14, 200))):
        c.stroke([P(u, v) for u, v in pts], 1.2, (170, 168, 160))                                    # crackle
    if crack > 0:
        c.stroke([P(-6, -230), P(4, -150), P(-10, -90), P(8, -30), P(-2, 20)][:2 + int(crack * 3)], 2.2, (60, 56, 56))
    for s_ in (-1, 1):                                                                                # screw-hole eyes
        ex, ey = P(s_ * 24, -112); r = 13 * s
        c.ell((ex - r - 3, ey - r - 3, ex + r + 3, ey + r + 3), (150, 140, 120), 1.2)
        c.ell((ex - r, ey - r, ex + r, ey + r), (10, 8, 10), 1.0)
        if eyes > 0: c.ell((ex - r * 0.3 - 2, ey - r * 0.5, ex - r * 0.3 + 3, ey - r * 0.5 + 5), (230, 230, 226))
    # keyhole mouth: round top + flared slot; stretches long when it opens
    top = P(0, 50); rr = (22 + 6 * mouth) * s
    c.ell((top[0] - rr, top[1] - rr, top[0] + rr, top[1] + rr), (8, 6, 8), 1.4)
    ln = 80 + 170 * mouth; wb = 22 + 18 * mouth
    c.shape([P(-11 - 4 * mouth, 56), P(11 + 4 * mouth, 56), P(wb, 56 + ln), P(-wb, 56 + ln)], (8, 6, 8), 1.4, smooth=False)
    if mouth > 0.3:
        c.stroke([P(-wb - 6, 60 + ln * 0.5), P(-wb - 10, 56 + ln)], 1.4, (120, 110, 100)); c.stroke([P(wb + 6, 60 + ln * 0.5), P(wb + 10, 56 + ln)], 1.4, (120, 110, 100))

TW, TH, TFLOOR = 1000, 2600, 2580   # tenant sprite box; floor line (the shoes hang ~60-90 px above it)
@functools.lru_cache(maxsize=24)
def tenant(face=0.0, arms="down", curl=0.2, tilt=0.0, sway=0.0, lean=0.0, crack=0.0):
    """the Tenant, standing (feet hang above y=TFLOOR). face: keyhole mouth 0..1. arms: down | reach | wide | door (one hand curled around an edge)
    head center ~(500, 300). It never visibly moves; between cuts it is somewhere closer."""
    c = Canvas(TW, TH); cx = 500
    # shoes first (behind the hems): hanging a hand's width above the floor, toes tipped down
    _shoe(c, cx - 66, 2470 + 6 * sway, -1, 16 + 6 * sway); _shoe(c, cx + 60, 2482 - 4 * sway, 1, 22 - 5 * sway)
    wire(c, [(cx - 60, 2150), (cx - 70, 2420)], 3); wire(c, [(cx + 56, 2150), (cx + 66, 2432)], 3)      # thin wires the shoes dangle from
    # back layer: the long black wool overcoat, torn hem, hanging open over nothing
    _coat(c, cx, 560, 2230, 240, 300, WOOL, WOOL_D, buttons=0, sway=sway, ragged=7, void=170)
    # sleeves of the back coat, hanging empty
    lean_x = lean * 40
    if arms == "down":
        cuffs = [((cx - 260, 600), (cx - 310, 1720), 112, 86), ((cx + 260, 600), (cx + 310 + lean_x, 1720), 112, 86)]
    elif arms == "reach":
        cuffs = [((cx - 260, 600), (cx - 310, 1720), 112, 86), ((cx + 260, 600), (cx + 460, 1260), 112, 86)]
    elif arms == "wide":
        cuffs = [((cx - 260, 600), (cx - 440, 1300), 112, 86), ((cx + 260, 600), (cx + 440, 1300), 112, 86)]
    else:  # door: right sleeve reaching forward and down, hand curling around an edge
        cuffs = [((cx - 260, 600), (cx - 310, 1720), 112, 86), ((cx + 260, 600), (cx + 420, 1380), 112, 86)]
    for sp, cf, w0, w1 in cuffs: _sleeve(c, sp, cf, w0, w1, WOOL)
    # middle layer: brown herringbone coat (shorter), herringbone texture
    _coat(c, cx - 6, 590, 1900, 214, 250, HERR, HERR_D, buttons=0, belt=True, sway=sway * 0.8, ragged=5, void=130)
    for k in range(26):
        x0 = cx - 200 + (k % 13) * 32; y0 = 760 + (k // 13) * 520
        for j in range(8): c.stroke([(x0 + (j % 2) * 10, y0 + j * 40), (x0 + 10 - (j % 2) * 10, y0 + j * 40 + 30)], 1.0, sh(HERR, 0.8))
    # front layer: green oilcloth raincoat, open, with a fur collar around the "neck"
    _coat(c, cx + 4, 610, 1480, 196, 214, OIL, OIL_D, buttons=0, lapel=False, pockets=True, sway=sway * 0.6, void=150)
    c.stroke([(cx - 160, 900), (cx - 150, 1600)], 3, (110, 130, 100)); c.stroke([(cx + 110, 760), (cx + 150, 1500)], 2, (100, 118, 92))   # oilcloth sheen
    for k in range(18):                                                                                      # fur collar tufts
        a_ = math.pi * (0.05 + 0.9 * k / 17); fx = cx - math.cos(a_) * 230; fy = 620 - math.sin(a_) * 60
        c.shape([(fx - 34, fy + 20), (fx - 10, fy - 40), (fx + 8, fy - 14), (fx + 30, fy - 46), (fx + 36, fy + 24), (fx, fy + 44)], FUR if k % 2 else FUR_D, 1.6)
    # the hangers that make its shoulders (three stacked, slightly offset)
    for k, (dy, hw) in enumerate(((0, 300), (-22, 280), (-44, 262))):
        hanger(c, cx + (k - 1) * 8, 560 + dy, hw, 80, hook=(k == 2))
    # neck: the top hanger's hook runs up into the back of the face plate
    wire(c, [(cx + 8, 450), (cx + 4, 400), (cx - 2, 360)], 8)
    face_plate(c, cx + lean_x * 0.5, 300, 1.15, face, tilt + lean * 4 - 5, crack)
    # wire hands out of the empty cuffs
    for (sp, cf, w0, w1), side in zip(cuffs, (-1, 1)):
        ang = math.degrees(math.atan2(cf[1] - sp[1], cf[0] - sp[0])) - 90
        if arms == "door" and side > 0: wire_hand(c, (cf[0], cf[1] + 18), ang - 20, 1.5, 0.9, 0.8)
        else: wire_hand(c, (cf[0], cf[1] + 18), ang, 1.6 + 0.1 * (arms != "down"), curl, 0.9)
    return c.done()

@functools.lru_cache(maxsize=6)
def tenant_folded(face=0.0, typing=0.0, phone=True):
    """folded in three inside the wardrobe: face plate on top, hanger shoulders hunched, coats bunched in thick folds,
    wire fingers curled over its 'knees', the shoes tucked at the bottom; Edda's flowered phone glowing in its fingers. 900 x 1500"""
    c = Canvas(900, 1500); cx = 450
    _shoe(c, cx - 90, 1420, -1, 10); _shoe(c, cx + 70, 1430, 1, 6)
    # bunched coats: three stacked folds (black, herringbone, oilcloth) like a man packed in a suitcase
    for k, (col, y0, y1, hw) in enumerate(((WOOL, 520, 1390, 330), (HERR, 760, 1330, 300), (OIL, 980, 1300, 280))):
        c.shape([(cx - hw, y0 + 40), (cx - hw * 0.5, y0), (cx + hw * 0.5, y0 + 10), (cx + hw, y0 + 50), (cx + hw * 1.05, y1 - 60), (cx + hw * 0.6, y1), (cx - hw * 0.6, y1 - 10), (cx - hw * 1.04, y1 - 70)], col, 2.6)
        for j in range(4): c.stroke([(cx - hw * 0.8 + j * hw * 0.5, y0 + 60), (cx - hw * 0.7 + j * hw * 0.5, y1 - 40)], 1.3, sh(col, 0.62))
        c.stroke([(cx - hw * 0.95, (y0 + y1) / 2), (cx + hw * 0.95, (y0 + y1) / 2 + 20)], 1.8, sh(col, 0.55))   # the fold crease
    for s_ in (-1, 1):   # knees: two long folded coat-legs pressed up against the chest
        c.shape([(cx + s_ * 40, 1300), (cx + s_ * 60, 860), (cx + s_ * 150, 800), (cx + s_ * 250, 860), (cx + s_ * 240, 1300)], WOOL_D, 2.4)
        c.stroke([(cx + s_ * 80, 900), (cx + s_ * 150, 1260)], 1.3, (60, 60, 68))
    c.shape([(cx - 30, 620), (cx + 30, 620), (cx + 40, 800), (cx - 40, 800)], (6, 5, 8), 1.4)
    for k in range(14):
        a_ = math.pi * (0.08 + 0.84 * k / 13); fx = cx - math.cos(a_) * 250; fy = 560 - math.sin(a_) * 50
        c.shape([(fx - 30, fy + 20), (fx - 8, fy - 36), (fx + 8, fy - 12), (fx + 28, fy - 40), (fx + 32, fy + 22), (fx, fy + 40)], FUR if k % 2 else FUR_D, 1.5)
    for k, hw in enumerate((300, 280)): hanger(c, cx + (k - 0.5) * 10, 520 - k * 20, hw, 70, hook=k == 1)
    wire(c, [(cx + 6, 430), (cx, 360), (cx - 4, 320)], 8)
    face_plate(c, cx, 230, 1.05, 0.0, -8, 0.0)
    # sleeves curled forward over the folds, wire fingers wrapped over the "knees", holding the phone
    for s_ in (-1, 1):
        _sleeve(c, (cx + s_ * 300, 580), (cx + s_ * 150, 1040), 110, 90, WOOL)
    if phone:
        px, py = cx, 1050
        c.shape([(px - 80, py - 130), (px + 80, py - 130), (px + 80, py + 130), (px - 80, py + 130)], (220, 160, 170), 2.2, smooth=False)
        for (fx, fy, col) in ((-50, -100, (240, 230, 120)), (40, -60, (120, 170, 220)), (-30, 60, (240, 240, 240)), (50, 100, (200, 90, 110))):
            c.ell((px + fx - 16, py + fy - 16, px + fx + 16, py + fy + 16), col, 1.0)          # the flowered case
        c.shape([(px - 64, py - 114), (px + 64, py - 114), (px + 64, py + 114), (px - 64, py + 114)], (200, 228, 255), 1.6, smooth=False)
        for k in range(4): rect(c, px - 50 + (k % 2) * 30, py - 90 + k * 44, px + 20 + (k % 2) * 30, py - 66 + k * 44, (90, 150, 230) if k % 2 else (230, 230, 236), 0.8)
    for s_ in (-1, 1):
        wire_hand(c, (cx + s_ * 150, 1056), s_ * 70 - (10 if s_ > 0 else -10) + (typing * 12 * s_), 0.75, 0.95, 0.8)
    return c.done()

@functools.lru_cache(maxsize=8)
def fingers_close(curl=0.6, n=4):
    """close-up insert: an empty black wool cuff and four long wire fingers curling round the edge of a door. 1400 x 1000"""
    c = Canvas(1400, 1000)
    _sleeve(c, (-200, 300), (380, 520), 360, 300, WOOL)
    x, y = 520, 520; fs = 2.6
    for i in range(n):
        off = (i - 1.5) * 64
        p0 = (x - 40, y + off * 0.5); p1 = (x + 220, y + off - 30); p2 = (x + 420 + curl * 60, y + off * 1.1 - 10 + curl * 40)
        p3 = (x + 520 + curl * 40, y + off * 1.2 + 80 * curl + 30); tip = (x + 500 + curl * 20, y + off * 1.2 + 150 * curl + 60)
        wire(c, [p0, p1, p2, p3], 18 * fs / 2.6)
        wire(c, [p3, tip], 15 * fs / 2.6, False)
        for q in (p1, p2): c.ell((q[0] - 14, q[1] - 14, q[0] + 14, q[1] + 14), WIRE_D, 2)
    for k in range(4): wire(c, [(x - 70, y - 50 + k * 26), (x - 20, y - 40 + k * 26)], 10, False)
    return c.done()

@functools.lru_cache(maxsize=4)
def coat_rack(peek=0.0):
    """an old brass coat rack piled with coats (the Tenant hiding as a coat rack). peek>0: the porcelain plate shows between the coats. 800 x 2200"""
    c = Canvas(800, 2200); cx = 400
    c.stroke([(cx, 300), (cx, 2080)], 22, INK[:3], False); c.stroke([(cx, 300), (cx, 2080)], 16, (176, 140, 66), False); c.stroke([(cx - 4, 300), (cx - 4, 2080)], 4, (236, 208, 130), False)
    for s_ in (-1, 0, 1): c.stroke([(cx, 2060), (cx + s_ * 200 + (s_ == 0) * 60, 2160)], 14, (150, 116, 50))
    c.ell((cx - 30, 260, cx + 30, 320), (196, 160, 80), 2)
    for k, (col, hw, hem, dx) in enumerate(((WOOL, 200, 1640, -30), (HERR, 170, 1460, 40), (OIL, 160, 1300, -10), (FUR, 120, 900, 20))):
        _coat(c, cx + dx, 420 + k * 30, hem, hw, hw * 1.25, col, sh(col, 0.7), buttons=3 if k < 3 else 0, lapel=k < 3, pockets=k < 3)
    for s_ in (-1, 1): c.stroke([(cx, 380), (cx + s_ * 140, 330), (cx + s_ * 160, 300)], 10, (176, 140, 66))
    if peek > 0:
        face_plate(c, cx + 10, 560, 0.62, 0.15, 4, 0)
        c.shape([(cx - 90, 420), (cx - 20, 470), (cx - 60, 760), (cx - 120, 700)], WOOL, 2.2); c.shape([(cx + 100, 430), (cx + 40, 470), (cx + 70, 760), (cx + 130, 700)], HERR, 2.2)
    return c.done()

# ================================================================ PROPS
WAL, WAL_D, WAL_L = (92, 60, 40), (64, 42, 28), (122, 84, 56)
BLANKET, BLANKET_D = (60, 84, 140), (42, 60, 104)
CARD, CARD_D = (186, 146, 96), (150, 114, 72)
TAPE = (214, 196, 150)

def wallpaper(c, x0, y0, x1, y1, base, motif, step=84, kind="damask"):
    rect(c, x0, y0, x1, y1, base, 0)
    for yy in range(y0 + step // 2, y1, step):
        for xx in range(x0 + ((yy // step) % 2) * step // 2, x1, step):
            if kind == "damask":
                c.shape([(xx, yy - 22), (xx + 12, yy - 4), (xx, yy + 22), (xx - 12, yy - 4)], motif, 0)
                c.ell((xx - 5, yy - 34, xx + 5, yy - 26), motif)
            else:
                c.stroke([(xx - 10, yy), (xx + 10, yy)], 2, motif)
    for xx in range(x0, x1, step * 2): c.stroke([(xx, y0), (xx, y1)], 0.8, sh(base, 0.9))

def planks(c, y0, y1, col=(96, 66, 46), n=7, x0=0, x1=SW):
    rect(c, x0, y0, x1, y1, col, 0)
    for k in range(n):
        y = y0 + (y1 - y0) * (k / n) ** 1.3; c.stroke([(x0, y), (x1, y)], 1.4, sh(col, 0.7), False)
        for j in range(6): xx = x0 + ((j * 397 + k * 211) % (x1 - x0)); c.stroke([(xx, y), (xx, y0 + (y1 - y0) * ((k + 1) / n) ** 1.3)], 1.0, sh(col, 0.75), False)

def box(c, x, y, w, h, label=None, hand=False, taped=True, seed=0):
    """a cardboard moving box, front face + top, tape strip, marker label (hand=True: thin old-fashioned handwriting)"""
    d = h * 0.18
    c.shape([(x, y), (x + w, y), (x + w + d * 0.6, y - d), (x + d * 0.6, y - d)], sh(CARD, 1.1), 1.6, smooth=False)
    rect(c, x, y, x + w, y + h, CARD, 1.8)
    c.shape([(x + w, y), (x + w + d * 0.6, y - d), (x + w + d * 0.6, y + h - d), (x + w, y + h)], CARD_D, 1.6, smooth=False)
    if taped:
        c.shape([(x + w * 0.42, y), (x + w * 0.58, y), (x + w * 0.58 + d * 0.6, y - d), (x + w * 0.42 + d * 0.6, y - d)], TAPE, 0.8, smooth=False)
        rect(c, x + w * 0.42, y, x + w * 0.58, y + h * 0.3, TAPE, 0.8)
    if label:
        f = OLDHAND if hand else K.FONT_B
        _txt(c, (x + w / 2, y + h * 0.62), label, min(w / (len(label) * 0.62 + 1), h * 0.28), (60, 40, 36) if hand else (30, 30, 34), f)

def hung_coat(c, x, y, col, L=380, w=90, seed=0, fur=False):
    """a coat hanging from a hook by its collar"""
    c.ell((x - 8, y - 8, x + 8, y + 8), (176, 140, 66), 1.2)
    c.shape([(x - 14, y + 4), (x + 14, y + 4), (x + w * 0.6, y + 60), (x + w * 0.66 + (seed % 3) * 6, y + L), (x - w * 0.62, y + L - 8), (x - w * 0.56, y + 60)], col, 2.0)
    c.stroke([(x, y + 20), (x + 4, y + L - 6)], 1.2, sh(col, 0.6)); c.stroke([(x - w * 0.3, y + 90), (x - w * 0.36, y + L - 10)], 1.0, sh(col, 0.7))
    c.shape([(x - 12, y + 6), (x - w * 0.4, y + 30), (x - 6, y + 130)], sh(col, 1.15), 1.2)
    if fur:
        for k in range(5): c.ell((x - 40 + k * 18, y + 6 - (k % 2) * 6, x - 16 + k * 18, y + 30), FUR, 1.0)

def frame_pic(c, x0, y0, x1, y1, inner=(120, 110, 96), gold=True):
    rect(c, x0 - 14, y0 - 14, x1 + 14, y1 + 14, (150, 120, 60) if gold else (60, 44, 32), 2.0)
    rect(c, x0, y0, x1, y1, inner, 1.4)

def chair(c, x, y, s=1.0, col=(110, 74, 46), back=True):
    """a wooden dining chair (front view), seat at y"""
    if back:
        for k in (-1, 1): c.stroke([(x + k * 70 * s, y), (x + k * 66 * s, y - 230 * s)], 10 * s, col, False)
        rect(c, x - 70 * s, y - 230 * s, x + 70 * s, y - 196 * s, sh(col, 1.1), 1.4); rect(c, x - 60 * s, y - 150 * s, x + 60 * s, y - 130 * s, col, 1.2)
    rect(c, x - 86 * s, y - 10 * s, x + 86 * s, y + 18 * s, sh(col, 1.15), 1.6)
    for k in (-1, 1): c.stroke([(x + k * 76 * s, y + 18 * s), (x + k * 80 * s, y + 200 * s)], 11 * s, sh(col, 0.85), False)

def lamp(c, x, y_floor, h=520, shade=(222, 196, 150), lit=True):
    c.stroke([(x, y_floor), (x, y_floor - h)], 6, (60, 50, 40), False)
    c.shape([(x - 74, y_floor - h), (x + 74, y_floor - h), (x + 46, y_floor - h - 96), (x - 46, y_floor - h - 96)], shade, 2.0, smooth=False)
    for k in range(5): c.stroke([(x - 36 + k * 18, y_floor - h - 94), (x - 60 + k * 30, y_floor - h - 2)], 1.0, sh(shade, 0.88))
    c.shape([(x - 60, y_floor), (x + 60, y_floor), (x + 40, y_floor - 16), (x - 40, y_floor - 16)], (60, 50, 40), 1.4, smooth=False)

def clock(c, x, y, r, hh, mm, rim=(120, 84, 50)):
    c.ell((x - r - 10, y - r - 10, x + r + 10, y + r + 10), rim, 2.0); c.ell((x - r, y - r, x + r, y + r), (236, 230, 214), 1.6)
    for k in range(12): a = k * math.pi / 6; c.stroke([(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8), (x + math.cos(a) * r * 0.92, y + math.sin(a) * r * 0.92)], 1.2)
    a = (hh + mm / 60) * math.pi / 6 - math.pi / 2; c.stroke([(x, y), (x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5)], 3)
    a = mm * math.pi / 30 - math.pi / 2; c.stroke([(x, y), (x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8)], 2)

def couch(c, x, y, w=760, col=(64, 104, 70)):
    """green velvet couch (front), seat line at y"""
    c.shape([(x, y - 250), (x + w, y - 250), (x + w + 10, y + 60), (x - 10, y + 60)], col, 2.4)
    for k in range(3): c.shape([(x + 30 + k * (w - 60) / 3, y - 230), (x + 30 + (k + 1) * (w - 60) / 3 - 10, y - 230), (x + 30 + (k + 1) * (w - 60) / 3 - 10, y - 20), (x + 30 + k * (w - 60) / 3, y - 20)], sh(col, 1.1), 1.4)
    for k in range(3): c.shape([(x + 20 + k * (w - 40) / 3, y - 30), (x + 20 + (k + 1) * (w - 40) / 3 - 6, y - 30), (x + 20 + (k + 1) * (w - 40) / 3 - 4, y + 40), (x + 22 + k * (w - 40) / 3, y + 40)], sh(col, 1.18), 1.6)
    for s_, xx in ((-1, x - 30), (1, x + w + 30)): c.shape([(xx - 50, y - 120), (xx + 50, y - 120), (xx + 56, y + 70), (xx - 56, y + 70)], sh(col, 0.9), 2.2)
    for xx in (x + 20, x + w - 20): rect(c, xx - 14, y + 60, xx + 14, y + 100, (60, 40, 30), 1.4)
    for k in range(10): c.ell((x + 40 + k * (w - 80) / 9 - 4, y - 246, x + 40 + k * (w - 80) / 9 + 4, y - 238), sh(col, 0.6))   # tufting

@functools.lru_cache(maxsize=12)
def wardrobe(state="closed", nails=True, straps=False, tenant_in=False, face_gap=False, push=0.0):
    """the tall walnut wardrobe (720 x 1460, feet at bottom). state: closed | inch | open | open_empty
    nails: iron nails all round both doors; straps: orange ratchet straps x3; face_gap: white porcelain sliver low in the inch gap"""
    c = Canvas(720, 1460); x0, x1, y0, y1 = 40, 680, 120, 1390
    c.shape([(10, 120), (710, 120), (690, 40), (30, 40)], WAL_L, 2.4, smooth=False)                    # crown
    rect(c, 0, 100, 720, 140, WAL, 2.2); c.shape([(300, 40), (420, 40), (400, 0), (320, 0)], WAL, 2.0, smooth=False)
    rect(c, x0, y0, x1, y1, WAL, 2.6)
    for s_ in (0, 1): c.shape([(x0 + 20 + s_ * 40, y1), (x0 + 60 + s_ * 40, y1), (x0 + 50 + s_ * 40, y1 + 60), (x0 + 24 + s_ * 40, y1 + 60)], WAL_D, 1.6, smooth=False)
    for s_ in (0, 1): c.shape([(x1 - 60 - s_ * 40, y1), (x1 - 20 - s_ * 40, y1), (x1 - 24 - s_ * 40, y1 + 60), (x1 - 50 - s_ * 40, y1 + 60)], WAL_D, 1.6, smooth=False)
    mid = 360
    def door(xa, xb, open_=0.0):
        if open_ <= 0:
            rect(c, xa, y0 + 20, xb, y1 - 20, WAL_L if xa < mid else WAL, 2.2)
            for (ya, yb) in ((y0 + 70, y0 + 560), (y0 + 620, y1 - 70)):
                rect(c, xa + 36, ya, xb - 36, yb, sh(WAL, 0.92), 1.6); rect(c, xa + 52, ya + 16, xb - 52, yb - 16, sh(WAL, 1.06), 1.0)
            for k in range(7):  # grain
                gx = xa + 30 + k * (xb - xa - 60) / 6; c.stroke([(gx, y0 + 40), (gx + 10 * math.sin(k), (y0 + y1) / 2), (gx - 6, y1 - 40)], 1.0, sh(WAL, 0.78))
    if state == "closed" or state == "inch":
        door(x0, mid); door(mid, x1)
        c.ell((mid - 22, 700, mid - 6, 724), (40, 34, 26), 1.2); c.shape([(mid - 18, 718), (mid - 10, 718), (mid - 8, 744), (mid - 20, 744)], (20, 16, 14), 0, smooth=False)   # keyhole
        c.ell((mid - 40, 690, mid - 26, 704), (176, 140, 66), 1.0)
        if state == "inch":
            c.shape([(mid - 4, y0 + 24), (mid + 22, y0 + 24), (mid + 22, y1 - 24), (mid - 4, y1 - 24)], (8, 6, 8), 1.4, smooth=False)
            for k in range(5): c.stroke([(mid + 6 + k * 3, y0 + 120 + k * 160), (mid + 8 + k * 3, y0 + 300 + k * 160)], 3, (40, 40, 46))     # coats inside
            if face_gap: c.shape([(mid + 2, 980), (mid + 20, 970), (mid + 21, 1080), (mid + 4, 1090)], PORC, 0.8)
    else:
        rect(c, x0 + 20, y0 + 20, x1 - 20, y1 - 20, (10, 8, 12), 2.0)                                     # the dark inside
        c.stroke([(x0 + 30, y0 + 90), (x1 - 30, y0 + 90)], 8, (110, 100, 90), False)                    # hanging rod
        for k in range(26):  # tally scratches inside the right door frame (Edda counting nights)
            c.stroke([(x1 - 60 + (k % 5) * 7, y0 + 200 + (k // 5) * 50), (x1 - 58 + (k % 5) * 7, y0 + 236 + (k // 5) * 50)], 1.2, (90, 80, 70))
        if state == "open_empty":
            for k in range(4): c.stroke([(x0 + 120 + k * 120, y0 + 92), (x0 + 120 + k * 120 - 30, y0 + 150), (x0 + 120 + k * 120 + 30, y0 + 150), (x0 + 120 + k * 120, y0 + 92)], 4, (150, 154, 160))
        door(mid, x1)
        c.shape([(x0, y0 + 10), (x0 - 40, y0 - 10), (x0 - 40, y1 + 10), (x0, y1 - 10)], WAL_D, 2.2, smooth=False)   # left door swung open (edge-on)
    if nails:
        rr = np.random.default_rng(3)
        pts = []
        for xa, xb in ((x0, mid), (mid, x1)) if state in ("closed", "inch") else ((mid, x1),):
            for x in np.arange(xa + 14, xb - 6, 26): pts += [(x, y0 + 30), (x, y1 - 30)]
            for y in np.arange(y0 + 56, y1 - 30, 26): pts += [(xa + 14, y), (xb - 14, y)]
        for (x, y) in pts:
            dx, dy = rr.uniform(-2, 2), rr.uniform(-2, 2)
            c.shape([(x - 5 + dx, y - 5 + dy), (x + 5 + dx, y - 5 + dy), (x + 5 + dx, y + 5 + dy), (x - 5 + dx, y + 5 + dy)], (24, 22, 24), 0.6, smooth=False)
            c.ell((x - 2 + dx, y - 3 + dy, x + 1 + dx, y + dy), (120, 116, 112))
    if straps:
        for yy in (330, 760, 1180):
            c.shape([(x0 - 14, yy), (x1 + 14, yy - 6), (x1 + 14, yy + 34), (x0 - 14, yy + 40)], (226, 110, 30), 1.6, smooth=False)
            for k in range(14): c.stroke([(x0 + k * 46, yy + 4), (x0 + k * 46 + 6, yy + 34)], 0.8, (190, 86, 20))
        rect(c, mid - 40, 746, mid + 40, 806, (150, 150, 156), 1.8); c.stroke([(mid - 30, 776), (mid + 30, 776)], 3, (90, 90, 96))   # ratchet
    rgb, m = c.done()
    if tenant_in and state == "open":
        tr, tm = tenant_folded(); s_ = (x1 - x0 - 40) / tr.shape[1]
        tr = cv2.resize(tr, (int(tr.shape[1] * s_), int(tr.shape[0] * s_))); tm = cv2.resize(tm, (tr.shape[1], tr.shape[0]))
        tr = (tr * 0.82).astype(np.uint8)
        yy = y1 - 30 - tr.shape[0]; xx = x0 + 20
        hh = min(tr.shape[0], y1 - yy); yy0 = max(yy, y0 + 30); cut = yy0 - yy
        rgb[yy0:yy + hh, xx:xx + tr.shape[1]] = K.blend(rgb[yy0:yy + hh, xx:xx + tr.shape[1]], tr[cut:hh], tm[cut:hh])
    return rgb, m

def dolly(c, x, y, ang=0.0, s=1.0, load_w=0):
    """a red hand truck (dolly): two wheels at (x, y), frame tilted back by ang degrees, handle at top"""
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def P(u, v): return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    for u in (-90, 90): c.stroke([P(u, -40), P(u * 0.9, -900)], 12 * s, (180, 40, 36), False)
    for k in range(4): c.stroke([P(-90, -200 - k * 200), P(90, -200 - k * 200)], 7 * s, (160, 36, 32), False)
    c.stroke([P(-80, -900), P(-40, -960), P(40, -960), P(80, -900)], 12 * s, (40, 40, 44))
    c.shape([P(-110, -30), P(110, -30), P(110, 10), P(-110, 10)], (120, 124, 130), 1.6, smooth=False)   # nose plate
    for u in (-110, 110):
        wx, wy = P(u, -20); r = 46 * s; c.ell((wx - r, wy - r, wx + r, wy + r), (24, 24, 26), 2.0); c.ell((wx - r * 0.4, wy - r * 0.4, wx + r * 0.4, wy + r * 0.4), (150, 150, 156), 1.2)

# ================================================================ SETS
def _ice_trees(c, y_base, n=18, seed=1, col=(22, 28, 36), h=(500, 900), x0=0, x1=SW, ice=True):
    rr = np.random.default_rng(seed)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + rr.uniform(-0.3, 0.3)) / n; hh = rr.uniform(*h); w = hh * 0.28
        pts = [(x, y_base - hh)]
        for j in range(1, 7):
            yy = y_base - hh + hh * j / 7; ww = w * j / 7
            pts += [(x + ww, yy), (x + ww * 0.55, yy - 10)]
        pts += [(x + 10, y_base), (x - 10, y_base)]
        for j in range(6, 0, -1):
            yy = y_base - hh + hh * j / 7; ww = w * j / 7
            pts += [(x - ww * 0.55, yy - 10), (x - ww, yy)]
        c.shape(pts, col, 1.2, smooth=False, line=(12, 14, 18, 255))
        if ice:
            for j in range(1, 7):
                yy = y_base - hh + hh * j / 7; ww = w * j / 7
                c.stroke([(x - ww, yy), (x - ww * 0.3, yy - 8)], 1.6, (170, 190, 210)); c.stroke([(x + ww * 0.3, yy - 8), (x + ww, yy)], 1.0, (140, 160, 180))

def truck_side(c, x0, y_ground, door_open=True, lit=True, scale=1.0):
    """the Ocampo & Son box truck from the rear three-quarter: rear face with roll door (left), long side receding right, cab at far right"""
    s = scale; rx0, rx1 = x0, x0 + 520 * s; top = y_ground - 760 * s; bot = y_ground - 110 * s
    # long side (perspective)
    side = [(rx1, top), (rx1 + 900 * s, top + 120 * s), (rx1 + 900 * s, bot - 40 * s), (rx1, bot)]
    c.shape(side, (226, 228, 230), 2.4, smooth=False)
    c.shape([(rx1 + 900 * s, top + 200 * s), (rx1 + 1120 * s, top + 260 * s), (rx1 + 1160 * s, bot - 20 * s), (rx1 + 900 * s, bot - 40 * s)], (210, 212, 216), 2.2, smooth=False)   # cab
    c.shape([(rx1 + 930 * s, top + 240 * s), (rx1 + 1080 * s, top + 280 * s), (rx1 + 1090 * s, top + 400 * s), (rx1 + 930 * s, top + 380 * s)], (40, 50, 64), 1.6, smooth=False)   # cab window
    _txt(c, (rx1 + 450 * s, top + 290 * s), "OCAMPO & SON", 74 * s, (50, 84, 150), ANTON)
    _txt(c, (rx1 + 450 * s, top + 380 * s), "MOVING  ·  WE MOVE FAMILIES", 30 * s, (60, 90, 150), K.FONT_B)
    _txt(c, (rx1 + 450 * s, top + 450 * s), "(555) 014-7731", 40 * s, (120, 140, 176), K.FONT_B)
    for k in range(6): c.stroke([(rx1 + 260 * s + k * 50 * s, top + 470 * s), (rx1 + 270 * s + k * 50 * s, top + 476 * s)], 2, (226, 228, 230))   # peeling paint flecks over the number
    # rear face
    rect(c, rx0, top, rx1, bot, (214, 216, 220), 2.6)
    if door_open:
        rect(c, rx0 + 30 * s, top + 40 * s, rx1 - 30 * s, bot - 10 * s, (70, 56, 40) if lit else (24, 22, 24), 2.0)
        if lit:   # warm work-light interior: blankets, boxes, a mattress
            box(c, rx0 + 60 * s, bot - 190 * s, 150 * s, 170 * s); box(c, rx0 + 220 * s, bot - 150 * s, 130 * s, 130 * s)
            rect(c, rx0 + 360 * s, top + 120 * s, rx0 + 470 * s, bot - 20 * s, (200, 196, 176), 1.6)
            c.shape([(rx0 + 50 * s, top + 160 * s), (rx0 + 260 * s, top + 140 * s), (rx0 + 250 * s, bot - 200 * s), (rx0 + 60 * s, bot - 210 * s)], BLANKET, 1.6)
        rect(c, rx0 + 30 * s, top + 20 * s, rx1 - 30 * s, top + 60 * s, (190, 192, 196), 1.4)            # rolled-up door
        c.shape([(rx0 + 60 * s, bot), (rx1 - 60 * s, bot), (rx1 - 20 * s, y_ground + 40 * s), (rx0 + 20 * s, y_ground + 40 * s)], (150, 156, 164), 2.0, smooth=False)   # ramp
        for k in range(6): c.stroke([(rx0 + 50 * s + k * 6 * s, bot + k * 26 * s), (rx1 - 50 * s - k * 6 * s, bot + k * 26 * s)], 1.2, (110, 116, 124), False)
    else:
        rect(c, rx0 + 30 * s, top + 40 * s, rx1 - 30 * s, bot - 10 * s, (196, 198, 202), 2.0)
        for k in range(1, 12): c.stroke([(rx0 + 30 * s, top + 40 * s + k * 52 * s), (rx1 - 30 * s, top + 40 * s + k * 52 * s)], 1.6, (150, 152, 158), False)
        rect(c, (rx0 + rx1) / 2 - 40 * s, bot - 60 * s, (rx0 + rx1) / 2 + 40 * s, bot - 36 * s, (60, 60, 64), 1.4)
    rect(c, rx0 - 10 * s, bot, rx1 + 10 * s, bot + 40 * s, (60, 62, 66), 2.0)                             # bumper
    for xx in (rx0 + 20 * s, rx1 - 60 * s): rect(c, xx, bot - 120 * s, xx + 40 * s, bot - 60 * s, (200, 40, 36), 1.4)   # tail lights
    for xx in (rx1 + 160 * s, rx1 + 760 * s, rx1 + 1040 * s):
        r = 74 * s; yy = y_ground - r; c.ell((xx - r, yy - r, xx + r, yy + r), (22, 22, 24), 2.0); c.ell((xx - r * 0.45, yy - r * 0.45, xx + r * 0.45, yy + r * 0.45), (130, 134, 140), 1.4)

def worklight(c, x, y_ground, h=420, ang=-20):
    c.stroke([(x, y_ground), (x, y_ground - h)], 7, (40, 40, 44), False)
    for s_ in (-1, 1): c.stroke([(x, y_ground - 60), (x + s_ * 80, y_ground)], 6, (40, 40, 44), False)
    a = math.radians(ang); hx, hy = x, y_ground - h
    c.shape([(hx - 50, hy - 40), (hx + 50, hy - 40), (hx + 56, hy + 40), (hx - 56, hy + 40)], (230, 180, 40), 2.0, smooth=False)
    rect(c, hx - 40, hy - 30, hx + 40, hy + 30, (255, 250, 220), 1.4)

def build_exterior(kind="night", door_open=True):
    """the Hollis house in the woods in freezing rain, the truck backed up to the porch. kind: arrive | night | locked | dawn"""
    c = Canvas(SW, SH)
    sky = {"arrive": ((14, 18, 30), (34, 40, 56)), "night": ((16, 20, 32), (40, 46, 62)), "locked": ((14, 16, 28), (34, 38, 52)), "dawn": ((120, 118, 140), (200, 170, 160))}[kind]
    for y in range(0, 900, 10): rect(c, 0, y, SW, y + 10, tuple(int(a + (b - a) * y / 900) for a, b in zip(*sky)), 0)
    tcol = (18, 22, 30) if kind != "dawn" else (60, 66, 80)
    _ice_trees(c, 920, 22, 3, sh(tcol, 1.25), (500, 820)); _ice_trees(c, 960, 14, 5, tcol, (700, 1000))
    planks(c, 960, SH, (52, 50, 50) if kind != "dawn" else (100, 96, 96), 6)                                   # gravel drive
    rr = np.random.default_rng(2)
    for _ in range(500): x, y = rr.uniform(0, SW), rr.uniform(970, SH); c.ell((x - 3, y - 2, x + 3, y + 2), (80, 80, 84) if kind != "dawn" else (140, 136, 132))
    # the house (left): 3 stories, gable, wraparound porch
    hx0, hx1, hy0 = 120, 1260, 160
    c.shape([(hx0 - 30, 420), ((hx0 + hx1) / 2, hy0 - 60), (hx1 + 30, 420)], (40, 40, 46), 2.6, smooth=False)   # roof
    for k in range(10): c.stroke([(hx0 + k * 60, 420 - k * 26), (hx1 - k * 60, 420 - k * 26)], 1.0, (54, 54, 60), False)
    rect(c, hx0, 420, hx1, 960, (118, 120, 124) if kind != "dawn" else (150, 150, 156), 2.6)
    for y in range(440, 960, 22): c.stroke([(hx0, y), (hx1, y)], 1.0, (96, 98, 104), False)                    # shingles
    lit_win = kind in ("night", "locked")
    for (wx, wy) in ((260, 470), (560, 470), (860, 470), (1100, 470), (260, 640), (1100, 640)):
        rect(c, wx - 60, wy - 80, wx + 60, wy + 80, (220, 216, 206), 2.0)
        rect(c, wx - 48, wy - 68, wx + 48, wy + 68, ((200, 160, 90) if lit_win and (wx, wy) in ((560, 470), (260, 640)) else (20, 22, 28)), 1.4)
        c.stroke([(wx, wy - 68), (wx, wy + 68)], 4, (220, 216, 206), False); c.stroke([(wx - 48, wy), (wx + 48, wy)], 4, (220, 216, 206), False)
    c.shape([((hx0 + hx1) / 2 - 80, 300), ((hx0 + hx1) / 2 + 80, 300), ((hx0 + hx1) / 2 + 80, 400), ((hx0 + hx1) / 2 - 80, 400)], (20, 22, 28), 2.0, smooth=False)   # attic window
    # porch roof + posts + rail + steps + door
    c.shape([(hx0 - 60, 720), (hx1 + 60, 720), (hx1 + 90, 780), (hx0 - 90, 780)], (70, 70, 76), 2.4, smooth=False)
    rect(c, hx0 - 60, 780, hx1 + 60, 800, (200, 198, 192), 1.6)
    for x in range(hx0 - 40, hx1 + 60, 180): rect(c, x, 800, x + 22, 960, (210, 208, 202), 1.6)
    c.stroke([(hx0 - 60, 880), (580, 880)], 8, (210, 208, 202), False); c.stroke([(820, 880), (hx1 + 60, 880)], 8, (210, 208, 202), False)
    for x in list(range(hx0 - 50, 580, 26)) + list(range(830, hx1 + 60, 26)): c.stroke([(x, 880), (x, 960)], 3, (190, 188, 182), False)
    for k in range(4): rect(c, 560 + k * 0 - k * 20, 960 + k * 26, 840 + k * 20, 986 + k * 26, (150, 146, 140), 1.6)
    rect(c, 640, 800, 760, 960, (220, 216, 206), 2.0); rect(c, 652, 812, 748, 960, (70, 34, 30) if kind != "dawn" else (90, 46, 40), 1.6)
    c.ell((734, 880, 744, 890), (176, 140, 66))
    if kind in ("night", "locked"): c.ell((780, 820, 800, 840), (255, 236, 170), 1.2)                         # porch bulb
    if kind == "locked": rect(c, 744, 870, 776, 884, (60, 60, 64), 1.2)                                       # the bolt on the outside of the door
    for k in range(30):                                                                                          # icicles on the porch roof
        x = hx0 - 70 + k * 46; L_ = 20 + (k * 37) % 50; c.shape([(x - 5, 780), (x + 5, 780), (x, 780 + L_)], (190, 210, 228), 0.8, smooth=False)
    # the truck backed up to the steps (right)
    truck_side(c, 1300, 1150, door_open=(kind in ("arrive", "night", "dawn")) and door_open, lit=(kind == "night"))
    if kind in ("night", "locked"):
        worklight(c, 1220, 1170, 460); worklight(c, 2280, 1220, 380)
    rgb, _ = c.done()
    if kind in ("night", "locked"): return glow(rgb, [(1220, 720), (1560, 800), (790, 830), (2280, 840)], (90, 70, 30), (320, 280))
    if kind == "arrive": return glow(rgb, [(1560, 1000)], (60, 60, 60), (500, 200))
    return glow(rgb, [(1800, 300)], (60, 40, 30), (900, 500))

def build_truck_int(state="quarter", lit=True):
    """inside the box: looking in from the roll door. state: quarter | room | half | empty"""
    c = Canvas(SW, SH)
    vx, vy = 1200, 560; bx0, bx1, by0, by1 = 760, 1640, 260, 860                                                 # back wall
    c.shape([(0, 0), (SW, 0), (bx1, by0), (bx0, by0)], (120, 104, 84), 2.0, smooth=False)                      # ceiling
    c.shape([(0, 0), (bx0, by0), (bx0, by1), (0, SH)], (150, 122, 86), 2.0, smooth=False)                      # left wall plywood
    c.shape([(SW, 0), (bx1, by0), (bx1, by1), (SW, SH)], (140, 114, 80), 2.0, smooth=False)
    c.shape([(0, SH), (SW, SH), (bx1, by1), (bx0, by1)], (110, 86, 60), 2.0, smooth=False)                       # floor
    rect(c, bx0, by0, bx1, by1, (130, 106, 76), 2.0)
    for k in range(1, 9): c.stroke([(k * SW / 9, SH), (bx0 + k * (bx1 - bx0) / 9, by1)], 1.2, (86, 66, 46), False)   # floor boards
    for k in range(1, 6):                                                                                        # plywood seams + E-track rails
        q = k / 6
        c.stroke([(bx0 * q, by0 * q), (bx0 * q, SH - (SH - by1) * q)], 1.0, (110, 88, 60), False); c.stroke([(SW - (SW - bx1) * q, by0 * q), (SW - (SW - bx1) * q, SH - (SH - by1) * q)], 1.0, (110, 88, 60), False)
    for yy in (0.38, 0.62):
        c.shape([(0, SH * yy - 20), (bx0, by0 + (by1 - by0) * yy - 6), (bx0, by0 + (by1 - by0) * yy + 6), (0, SH * yy + 20)], (150, 154, 160), 1.4, smooth=False)
        c.shape([(SW, SH * yy - 20), (bx1, by0 + (by1 - by0) * yy - 6), (bx1, by0 + (by1 - by0) * yy + 6), (SW, SH * yy + 20)], (150, 154, 160), 1.4, smooth=False)
    c.ell((1140, 120, 1260, 170), (255, 246, 210) if lit else (90, 90, 80), 1.6)                                # dome light
    if state == "quarter":
        c.shape([(800, 860), (800, 330), (1000, 320), (1000, 860)], (206, 200, 180), 2.0)                        # mattresses standing (the coat rack goes behind/beside)
        c.shape([(1010, 860), (1010, 360), (1180, 350), (1180, 860)], (196, 190, 172), 2.0)
        for k in range(6): c.stroke([(810 + k * 30, 340), (810 + k * 30, 850)], 1.0, (170, 160, 140))
        for i, (x, y, w, h, lab) in enumerate(((1300, 860, 160, 150, "KITCHEN"), (1300, 710, 150, 130, "KITCHEN"), (1470, 860, 150, 170, "BOOKS"), (300, 1180, 260, 220, "KITCHEN"), (580, 1180, 220, 200, "LAMPS"))):
            box(c, x, y - h, w, h, lab)
        c.shape([(1700, 1300), (1700, 700), (2000, 640), (2050, 1300)], BLANKET, 2.0); c.stroke([(1760, 760), (1780, 1280)], 1.2, BLANKET_D); c.stroke([(1900, 720), (1940, 1290)], 1.2, BLANKET_D)
        chair(c, 1880, 1050, 1.1); chair(c, 2150, 1100, 1.2)
    elif state == "room":   # the uncanny room: chairs set round the table, mattress made on the floor, lamp upright
        c.shape([(780, 860), (1230, 860), (1250, 980), (760, 980)], (206, 200, 180), 2.0); c.shape([(780, 880), (1230, 880), (1250, 980), (760, 980)], BLANKET, 1.6)
        c.shape([(760, 840), (900, 820), (920, 870), (780, 890)], (236, 234, 226), 1.6)                      # pillow
        c.shape([(1150, 1000), (1650, 1000), (1720, 1080), (1080, 1080)], (130, 92, 60), 2.0, smooth=False)    # table top
        for xl in (1100, 1700): c.stroke([(xl, 1080), (xl, 1260)], 12, (100, 70, 46), False)
        chair(c, 1250, 990, 0.8); chair(c, 1550, 990, 0.8); chair(c, 1020, 1130, 1.0); chair(c, 1800, 1130, 1.0)
        lamp(c, 1560, 860, 400)
    elif state == "half":
        for i in range(14):
            x = 780 + (i % 5) * 170; y = 860 - (i // 5) * 160
            box(c, x, y - 150, 160, 150, ["DISHES", "SILVER", "LINENS", "BOOKS", "KITCHEN"][i % 5], hand=(i % 5) < 3)
        couch(c, 260, 1150, 700); c.shape([(1700, 1300), (1700, 600), (2100, 560), (2150, 1300)], BLANKET, 2.0)
    rgb, _ = c.done()
    return glow(rgb, [(1200, 200), (1200, 700)], (80, 64, 30), (700, 500)) if lit else rgb

def build_cab():
    """inside the cab at night: windshield (gravel road, iced woods, headlights in the rain) + dashboard foreground sprite"""
    c = Canvas(SW, SH)
    for y in range(0, SH, 10): rect(c, 0, y, SW, y + 10, (10 + y // 60, 14 + y // 60, 22 + y // 50), 0)
    _ice_trees(c, 760, 16, 8, (26, 30, 38), (300, 600), ice=True)
    c.shape([(900, 760), (1500, 760), (2400, 1350), (0, 1350)], (60, 58, 56), 0, smooth=False)                       # road
    for k in range(8): c.stroke([(1180 + k * 2, 780 + k * 60), (1190 + k * 4, 810 + k * 60)], 3, (150, 140, 110))
    rgb, _ = c.done(); bg = glow(rgb, [(1200, 900)], (90, 90, 80), (700, 260))
    f = Canvas(SW, SH)
    f.shape([(0, 0), (SW, 0), (SW, 160), (2200, 140), (200, 140), (0, 160)], (24, 24, 28), 2.0, smooth=False)          # roof liner
    f.shape([(0, 160), (160, 140), (300, 1350), (0, 1350)], (30, 30, 34), 2.0, smooth=False); f.shape([(SW, 160), (2240, 140), (2100, 1350), (SW, 1350)], (30, 30, 34), 2.0, smooth=False)   # pillars
    f.shape([(0, 1040), (SW, 1000), (SW, SH), (0, SH)], (38, 38, 42), 2.4)                                             # dashboard
    f.shape([(200, 1040), (900, 1010), (920, 1100), (220, 1130)], (30, 30, 34), 1.6)
    for xx in (420, 560): f.ell((xx - 60, 1030, xx + 60, 1150), (16, 16, 18), 1.6); f.ell((xx - 44, 1046, xx + 44, 1134), (60, 140, 120) , 1.0)   # gauges
    f.ell((300, 980, 700, 1380), None, 26, (20, 20, 22, 255)); f.stroke([(500, 1180), (500, 1350)], 30, (20, 20, 22))           # steering wheel
    f.stroke([(1300, 1010), (2000, 960)], 3, (60, 60, 64))
    # clipboard on the dash + a coffee cup
    f.shape([(1500, 960), (1760, 940), (1770, 1000), (1510, 1016)], (200, 180, 140), 1.6, smooth=False)
    frgb, fm = f.done()
    return bg, (frgb, fm)

HALLW, HALLW2 = (74, 62, 58), (86, 72, 66)
def _wainscot(c, y0, y1, col=(70, 48, 36)):
    rect(c, 0, y0, SW, y1, col, 0)
    for x in range(0, SW, 150): rect(c, x + 14, y0 + 26, x + 136, y1 - 20, sh(col, 1.08), 1.2)
    rect(c, 0, y0 - 8, SW, y0 + 8, sh(col, 1.3), 1.4)

def build_foyer(variant="plain"):
    """front hall: front door (left) with transom + sidelights, a rail of overloaded coat hooks, the 'Room to let' card, a stopped
    grandfather clock, the dark parlor doorway (center), the foot of the stairs (right). variant: plain | packed | open | piled"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1000, HALLW, HALLW2); _wainscot(c, 700, 1000); planks(c, 1000, SH, (86, 60, 42))
    rect(c, 0, 0, SW, 40, (40, 34, 32), 0); rect(c, 0, 40, SW, 58, (96, 74, 56), 1.4)
    # front door
    rect(c, 140, 160, 600, 1000, (190, 180, 166), 2.6)
    rect(c, 170, 300, 570, 1000, (74, 36, 30) if variant != "open" else (20, 26, 36), 2.4)
    rect(c, 170, 180, 570, 280, (40, 48, 66), 1.6)                                                     # transom (night)
    for k in range(5): c.stroke([(170 + k * 100, 180), (170 + k * 100, 280)], 3, (190, 180, 166), False)
    if variant != "open":
        for (x0, y0, y1) in ((200, 330, 620), (390, 330, 620), (200, 660, 980), (390, 660, 980)): rect(c, x0, y0, x0 + 150, y1, (82, 40, 34), 1.4)
        c.ell((520, 640, 550, 670), (176, 140, 66), 1.4); rect(c, 520, 600, 548, 616, (60, 56, 52), 1.0)
    else:   # door wide open on the night: freezing rain, the porch, the truck's lights out there
        for k in range(40): x = 180 + (k * 53) % 380; y = 320 + (k * 97) % 660; c.stroke([(x, y), (x - 8, y + 40)], 1.4, (130, 150, 170))
        c.shape([(570, 300), (700, 260), (700, 1080), (570, 1000)], (74, 36, 30), 2.2, smooth=False)
    # coat hooks overloaded (left wall)
    rect(c, 640, 330, 1180, 356, (110, 80, 56), 1.8)
    cols = [WOOL, HERR, OIL, (110, 40, 40), (70, 70, 80), FUR, (150, 130, 100), WOOL, (60, 80, 70)]
    for k, col in enumerate(cols):
        hung_coat(c, 680 + k * 60, 352, col, 300 + (k * 37) % 120, 90, k, fur=(k == 5))
    # the framed card
    rect(c, 640, 470, 760, 600, (60, 44, 32), 2.0); rect(c, 652, 482, 748, 588, (226, 212, 170), 1.2)
    for k, w in enumerate(("Room", "to let", "Tenant", "wanted")): _txt(c, (700, 500 + k * 24), w, 18, (70, 40, 30), OLDHAND)
    # grandfather clock
    rect(c, 1240, 260, 1400, 1000, (80, 50, 32), 2.4); c.shape([(1220, 260), (1420, 260), (1380, 200), (1260, 200)], (90, 58, 38), 2.0, smooth=False)
    clock(c, 1320, 360, 60, 2, 47, (150, 120, 60)); rect(c, 1270, 470, 1370, 900, (40, 26, 18), 1.6)
    c.stroke([(1320, 470), (1320, 800)], 3, (176, 140, 66)); c.ell((1290, 790, 1350, 850), (176, 140, 66), 1.4)
    # parlor doorway (dark) - Grim can peek around its frame
    rect(c, 1460, 260, 1780, 1000, (196, 186, 170), 2.4); rect(c, 1484, 284, 1756, 1000, (16, 14, 18), 1.6)
    # foot of the stairs (right): newel post + first steps rising off right
    for k in range(6):
        x = 1880 + k * 90; y = 1000 - k * 60; c.shape([(x, y), (SW, y), (SW, y + 60), (x, y + 60)] if k else [(x, y), (SW, y), (SW, 1000), (x, 1000)], (110, 76, 52), 1.6, smooth=False)
        rect(c, x, y - 10, SW, y + 4, (130, 92, 62), 1.4)
    rect(c, 1840, 560, 1900, 1000, (110, 70, 44), 2.2); c.ell((1830, 520, 1910, 580), (130, 86, 54), 1.6)
    c.stroke([(1870, 560), (SW, 200)], 14, (110, 70, 44), False)
    # hall table + lamp
    c.shape([(900, 780), (1160, 780), (1150, 806), (910, 806)], (110, 78, 52), 1.8, smooth=False)
    for x in (930, 1130): c.stroke([(x, 806), (x, 1000)], 6, (96, 66, 46), False)
    c.shape([(970, 650), (1080, 650), (1100, 730), (950, 730)], (210, 190, 150), 1.6, smooth=False); rect(c, 1016, 730, 1034, 780, (120, 100, 60), 1.2)
    # rug + ceiling fixture
    c.shape([(500, 1080), (1900, 1080), (2050, 1300), (350, 1300)], (110, 50, 46), 2.0, smooth=False)
    c.shape([(560, 1100), (1850, 1100), (1980, 1280), (420, 1280)], None, 1.4, line=(170, 130, 80, 255), smooth=False)
    c.stroke([(1200, 58), (1200, 120)], 2, (40, 40, 40), False); c.ell((1160, 110, 1240, 170), (250, 236, 190), 1.4)
    if variant == "packed":   # the dining chairs stacked by the door, table legs wrapped in blankets along the wall
        for k in range(4): chair(c, 760 + k * 6, 900 - k * 70, 0.9, (110, 74, 46))
        for k in range(4): c.shape([(820 + k * 110, 1000), (860 + k * 110, 1000), (880 + k * 110, 760), (840 + k * 110, 760)], BLANKET, 1.6)
    if variant == "piled":    # dawn: everything carried back in, under blankets
        for k in range(5): c.shape([(700 + k * 300, 1100), (960 + k * 300, 1100), (940 + k * 300, 760 - (k % 2) * 80), (720 + k * 300, 760)], BLANKET if k % 2 else BLANKET_D, 2.0)
        for k in range(3): box(c, 800 + k * 420, 1290 - 180, 200, 180, ["DISHES", "SILVER", "LINENS"][k], hand=True)
    rgb, _ = c.done()
    return glow(rgb, [(1025, 690), (1200, 140)], (70, 50, 20), (360, 300))

STAIR0, STAIR1 = (260, 1230), (1620, 640)      # foot (x, y floor) and top (landing floor) of the side-view staircase
NSTEP = 14
def stair_y(x):
    """floor height of the stairs at x (side view), stepped"""
    if x <= STAIR0[0]: return STAIR0[1]
    if x >= STAIR1[0]: return STAIR1[1]
    run = (STAIR1[0] - STAIR0[0]) / NSTEP; rise = (STAIR0[1] - STAIR1[1]) / NSTEP; k = int((x - STAIR0[0]) / run)
    return STAIR0[1] - (k + 1) * rise
def build_stairs(dark=False):
    """the staircase in side view climbing left->right to the landing (upper right) where the wardrobe stands (sprite added later);
    the family photos climb the wall above the steps"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, SH, (70, 64, 70), (82, 74, 80), 80)
    run = (STAIR1[0] - STAIR0[0]) / NSTEP; rise = (STAIR0[1] - STAIR1[1]) / NSTEP
    # wainscot following the stairs
    pts = [(0, 1000), (STAIR0[0], 1000), (STAIR1[0], STAIR1[1] - 230), (SW, STAIR1[1] - 230), (SW, SH), (0, SH)]
    c.shape(pts, (66, 46, 34), 1.6, smooth=False); c.stroke([(0, 1000), (STAIR0[0], 1000), (STAIR1[0], STAIR1[1] - 230), (SW, STAIR1[1] - 230)], 10, (110, 80, 56), False)
    planks(c, STAIR0[1], SH, (80, 56, 40), 3, 0, STAIR0[0] + 40)
    for k in range(NSTEP):
        x = STAIR0[0] + k * run; y = STAIR0[1] - (k + 1) * rise
        c.shape([(x, y), (x + run + 2, y), (x + run + 2, SH), (x, SH)], (104, 72, 50), 1.6, smooth=False)
        rect(c, x - 6, y - 8, x + run + 4, y + 6, (134, 94, 64), 1.4)
        c.shape([(x + 6, y + 6), (x + run - 4, y + 6), (x + run - 4, y + 14), (x + 6, y + 14)], (120, 40, 40), 0, smooth=False)   # runner
    rect(c, STAIR1[0], STAIR1[1], SW, SH, (96, 66, 46), 1.6)                                               # landing
    rect(c, STAIR1[0] - 6, STAIR1[1] - 8, SW, STAIR1[1] + 8, (134, 94, 64), 1.4)
    c.stroke([(STAIR0[0] - 40, STAIR0[1] - 300), (STAIR1[0], STAIR1[1] - 300)], 10, (110, 70, 44), False)          # wall handrail
    for k in range(5): c.ell((STAIR0[0] + k * 320 - 10, STAIR0[1] - 310 - k * 320 * rise / run, STAIR0[0] + k * 320 + 10, STAIR0[1] - 290 - k * 320 * rise / run), (176, 140, 66), 1.0)
    # photo frames up the wall (contents painted in at render: PHOTO_SLOTS)
    for (x, y, w, h) in PHOTO_SLOTS: frame_pic(c, x, y, x + w, y + h, (150, 136, 112))
    # landing window (right of the wardrobe) and a sconce
    rect(c, 2180, 180, 2380, 560, (200, 194, 180), 2.2); rect(c, 2196, 196, 2364, 544, (30, 38, 54), 1.4)
    c.stroke([(2280, 196), (2280, 544)], 5, (200, 194, 180), False)
    c.ell((1100, 240, 1150, 300), (250, 230, 180), 1.4); rect(c, 1116, 300, 1134, 340, (176, 140, 66), 1.0)
    rgb, _ = c.done()
    if dark: return (rgb * 0.62).astype(np.uint8)
    return glow(rgb, [(1125, 280), (700, 900)], (60, 44, 20), (420, 360))
PHOTO_SLOTS = [(330, 640, 190, 150), (620, 520, 170, 210), (880, 420, 200, 150), (1140, 300, 170, 200), (1380, 200, 180, 150)]
WARD_STAIRS = (1790, STAIR1[1], 0.42)   # wardrobe on the landing: x (left), feet y, scale

def build_landing(dawn=False):
    """close on the landing: wallpaper, the landing window (left) where dawn comes in, the top banister post (right), runner; wardrobe sprite placed at render
    (center x 1200, feet y 1220)"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, SH, (70, 64, 70), (82, 74, 80), 90)
    _wainscot(c, 860, 1220, (66, 46, 34)); planks(c, 1220, SH, (96, 66, 46), 4)
    rect(c, 160, 160, 560, 840, (200, 194, 180), 2.6)
    rect(c, 186, 186, 534, 814, (40, 46, 62) if not dawn else (200, 190, 196), 1.6)
    c.stroke([(360, 186), (360, 814)], 8, (200, 194, 180), False); c.stroke([(186, 500), (534, 500)], 8, (200, 194, 180), False)
    if not dawn:
        for k in range(30): x = 196 + (k * 61) % 330; y = 196 + (k * 37) % 600; c.stroke([(x, y), (x - 6, y + 30)], 1.2, (130, 150, 170))
        for k in range(12): c.shape([(190 + k * 28, 186), (200 + k * 28, 186), (195 + k * 28, 210 + (k * 13) % 30)], (190, 210, 228), 0.6, smooth=False)
    rect(c, 2050, 700, 2130, 1240, (110, 70, 44), 2.2); c.ell((2036, 650, 2144, 720), (130, 86, 54), 1.6)
    for k in range(3): c.stroke([(2160 + k * 80, 1240), (2160 + k * 80, 940)], 8, (220, 210, 190), False)
    c.stroke([(2090, 700), (SW, 900)], 14, (110, 70, 44), False)
    c.shape([(600, 1240), (1800, 1240), (1900, 1350), (500, 1350)], (120, 40, 40), 1.4, smooth=False)
    rgb, _ = c.done()
    return glow(rgb, [(360, 500)], (90, 70, 60) if dawn else (30, 34, 46), (500, 600))
WARD_LAND = (1200, 1232, 0.86)   # wardrobe center x, feet y, scale in the landing set

def build_parlor(empty=False):
    """the parlor: green velvet couch, Edda's armchair with her folded reading glasses, the dried teacup, a floor lamp,
    coats over chair backs, stopped mantel clock, curtains drawn, paintings"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1000, (66, 80, 70), (76, 92, 80), 88); _wainscot(c, 740, 1000, (72, 50, 38)); planks(c, 1000, SH)
    rect(c, 0, 0, SW, 40, (40, 36, 34), 0)
    rect(c, 1700, 160, 2100, 720, (200, 194, 180), 2.4)
    for s_, x in ((-1, 1700), (1, 2100)):
        c.shape([(x - 90, 130), (x + 90, 130), (x + 90 + s_ * 10, 780), (x - 90 + s_ * 20, 790)], (120, 44, 44), 2.0)
        for k in range(4): c.stroke([(x - 60 + k * 40, 140), (x - 56 + k * 40 + s_ * 8, 780)], 1.0, (96, 34, 34))
    c.shape([(1790, 160), (2010, 160), (2010, 720), (1790, 720)], (100, 40, 40), 1.6, smooth=False)                  # drawn curtains meet
    frame_pic(c, 400, 230, 700, 450, (110, 120, 100)); frame_pic(c, 900, 260, 1100, 420, (120, 100, 90))
    # mantel clock on a shelf
    rect(c, 1180, 520, 1560, 548, (110, 78, 52), 2.0); clock(c, 1370, 460, 46, 9, 12)
    if not empty:
        couch(c, 420, 920, 780)
        for k, col in enumerate((WOOL, HERR, (110, 40, 40))): c.shape([(500 + k * 230, 690), (640 + k * 230, 690), (660 + k * 230, 900), (480 + k * 230, 900)], col, 1.8)   # coats over the couch back
        # armchair + glasses + tea
        c.shape([(1380, 1050), (1380, 700), (1460, 640), (1640, 640), (1720, 700), (1720, 1050)], (120, 80, 70), 2.4)
        c.shape([(1360, 880), (1740, 880), (1760, 1060), (1340, 1060)], (130, 88, 76), 2.2)
        for s_ in (1350, 1730): c.shape([(s_ - 30, 820), (s_ + 30, 820), (s_ + 34, 1060), (s_ - 34, 1060)], (110, 74, 64), 2.0)
        c.ell((1660, 790, 1700, 812), None, 2, (40, 36, 36, 255)); c.ell((1700, 790, 1740, 812), None, 2, (40, 36, 36, 255)); c.stroke([(1700, 800), (1700, 800)], 2)
        c.shape([(1790, 900), (1900, 900), (1890, 920), (1800, 920)], (110, 78, 52), 1.6, smooth=False); c.stroke([(1845, 920), (1845, 1060)], 6, (96, 66, 46), False)
        c.shape([(1820, 870), (1868, 870), (1862, 900), (1826, 900)], (230, 226, 216), 1.4, smooth=False); c.ell((1826, 864, 1862, 876), (110, 70, 40), 1.0)
        lamp(c, 1260, 1000, 480)
    else:
        for k in range(4): box(c, 400 + k * 260, 1180 - 200, 220, 200, ["BOOKS", "PARLOR", "LAMPS", "PARLOR"][k])
        lamp(c, 1260, 1000, 480)
    c.shape([(300, 1080), (2000, 1080), (2150, 1320), (150, 1320)], (90, 60, 50), 2.0, smooth=False)
    rgb, _ = c.done()
    return glow(rgb, [(1260, 470)], (80, 56, 20), (420, 360))

def build_dining(packed=False):
    """dining room: long table + 8 chairs, china cabinet, chandelier, window. packed: cabinet empty and open, boxes labeled in old handwriting, chairs gone"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1000, (88, 66, 62), (100, 76, 70), 80, "stripe"); _wainscot(c, 720, 1000, (70, 48, 36)); planks(c, 1000, SH, (90, 62, 44))
    rect(c, 0, 0, SW, 40, (40, 36, 34), 0)
    # china cabinet (left)
    rect(c, 160, 220, 640, 1000, (90, 58, 38), 2.6); c.shape([(140, 220), (660, 220), (640, 170), (160, 170)], (110, 74, 48), 2.0, smooth=False)
    for k in range(3):
        y = 280 + k * 160; rect(c, 190, y, 610, y + 150, (40, 30, 26), 1.6)
        if not packed:
            for j in range(5): c.ell((210 + j * 80, y + 30, 270 + j * 80, y + 140), (226, 222, 214), 1.4); c.ell((222 + j * 80, y + 50, 258 + j * 80, y + 120), (120, 150, 170), 0.8)
    rect(c, 190, 780, 610, 980, (100, 66, 44), 1.6)
    if packed:
        c.shape([(190, 280), (110, 260), (110, 760), (190, 760)], (130, 150, 160), 2.0, smooth=False)             # glass door swung open
    # window + chandelier
    rect(c, 1700, 180, 2060, 700, (200, 194, 180), 2.4); rect(c, 1720, 200, 2040, 680, (30, 36, 52), 1.6)
    c.stroke([(1880, 200), (1880, 680)], 6, (200, 194, 180), False); c.stroke([(1720, 440), (2040, 440)], 6, (200, 194, 180), False)
    c.stroke([(1200, 40), (1200, 200)], 3, (60, 50, 40), False)
    for k in range(5): a = k * math.pi / 4; c.stroke([(1200, 220), (1200 + math.cos(a) * 160, 260)], 4, (176, 140, 66)); c.ell((1190 + math.cos(a) * 160, 220, 1210 + math.cos(a) * 160, 256), (250, 236, 190), 1.0)
    if not packed:
        c.shape([(760, 900), (1700, 900), (1800, 990), (660, 990)], (120, 84, 56), 2.2, smooth=False)
        for xl in (700, 1760): c.stroke([(xl, 990), (xl, 1200)], 14, (100, 70, 46), False)
        for k in range(4): chair(c, 860 + k * 260, 890, 0.85)
        for k in range(4): chair(c, 820 + k * 300, 1110, 1.05)
    else:
        labels = ["Dishes", "Silver", "Linens", "Dishes", "Glass", "Linens", "Dishes"]
        for i, lab in enumerate(labels):
            x = 760 + (i % 4) * 260 + (i // 4) * 120; y = 1240 - (i // 4) * 200
            box(c, x, y - 200, 230, 200, lab, hand=True)
        for k in range(5): c.shape([(220 + k * 16, 1000 - k * 6), (360 + k * 16, 1000 - k * 6), (360 + k * 16, 1040), (220 + k * 16, 1040)], (200, 196, 186), 0.8, smooth=False)   # newspaper stack
    rgb, _ = c.done()
    return glow(rgb, [(1200, 250)], (80, 60, 24), (500, 400))

def build_bedroom():
    """Edda's bedroom: stripped bed (ticking mattress), carved headboard, dresser with four empty hangers in a row + the leather journal,
    vanity mirror, drawn curtains, the door (right) open onto the dark hall"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1000, (96, 86, 96), (108, 96, 108), 76); _wainscot(c, 760, 1000, (80, 60, 50)); planks(c, 1000, SH, (96, 70, 52))
    rect(c, 0, 0, SW, 40, (40, 36, 34), 0)
    # curtains
    rect(c, 160, 160, 560, 760, (200, 194, 180), 2.2)
    c.shape([(140, 140), (580, 140), (580, 800), (140, 800)], (120, 90, 110), 2.0, smooth=False)
    for k in range(9): c.stroke([(160 + k * 48, 150), (166 + k * 48, 790)], 1.2, (96, 70, 88))
    # bed
    c.shape([(640, 420), (700, 360), (1300, 360), (1360, 420), (1360, 860), (640, 860)], (90, 60, 40), 2.6)
    for k in range(5): c.stroke([(720 + k * 130, 400), (720 + k * 130, 820)], 3, (70, 46, 30))
    c.shape([(600, 820), (1400, 820), (1500, 1120), (500, 1120)], (220, 214, 200), 2.4, smooth=False)
    for k in range(14): c.stroke([(620 + k * 58, 830), (520 + k * 70, 1110)], 3, (150, 160, 190))
    rect(c, 500, 1120, 1500, 1170, (90, 60, 40), 2.0)
    # dresser + four hangers + journal
    rect(c, 1560, 640, 2000, 1000, (110, 74, 48), 2.4)
    for k in range(3): rect(c, 1580, 660 + k * 110, 1980, 760 + k * 110, (120, 82, 54), 1.6); c.ell((1770, 700 + k * 110, 1790, 720 + k * 110), (176, 140, 66), 1.0)
    for k in range(4): hanger(c, 1630 + k * 80, 630, 34, 18, hook=True) if False else None
    for k in range(4):
        x = 1620 + k * 76; wire(c, [(x - 34, 632), (x, 612), (x + 34, 632), (x - 34, 632)], 3.2, False); wire(c, [(x, 612), (x, 596), (x + 8, 588)], 3.0)
    c.shape([(1900, 600), (1980, 596), (1984, 636), (1904, 640)], (92, 56, 40), 1.8, smooth=False); c.stroke([(1940, 598), (1944, 638)], 2, (150, 60, 50))   # journal + band
    # vanity mirror on the wall above
    c.ell((1640, 240, 1920, 560), (176, 140, 66), 2.2); c.ell((1660, 260, 1900, 540), (60, 70, 84), 1.6); c.stroke([(1700, 300), (1760, 380)], 4, (120, 130, 150))
    # door (right) onto the dark hall
    rect(c, 2080, 240, 2380, 1000, (196, 186, 170), 2.4); rect(c, 2100, 260, 2360, 1000, (12, 12, 16), 1.6)
    c.shape([(2100, 260), (2040, 230), (2040, 1040), (2100, 1000)], (150, 110, 80), 2.0, smooth=False)
    c.shape([(700, 1180), (1900, 1180), (2000, 1330), (600, 1330)], (100, 70, 80), 2.0, smooth=False)
    rgb, _ = c.done()
    return glow(rgb, [(1200, 600)], (40, 34, 30), (600, 500))

def build_upper_hall():
    """upstairs hall in one-point perspective, long and dark, doors both sides; the top of the stairs at near left (dolly drawn at render)"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, SH, (70, 64, 70), (80, 72, 80), 70)
    c.shape([(0, SH), (SW, SH), (1440, 820), (960, 820)], (96, 68, 48), 2.0, smooth=False)
    for k in range(9): c.stroke([(960 + k * 60, 820), (-200 + k * 350, SH)], 1.0, (74, 52, 38), False)
    c.shape([(500, SH), (1900, SH), (1330, 820), (1070, 820)], (120, 40, 40), 1.2, smooth=False)               # runner
    c.shape([(0, 0), (SW, 0), (1440, 300), (960, 300)], (56, 52, 56), 2.0, smooth=False)
    for p, q in (((0, SH), (960, 820)), ((SW, SH), (1440, 820)), ((0, 0), (960, 300)), ((SW, 0), (1440, 300))): c.stroke([p, q], 2.2)
    rect(c, 960, 300, 1440, 820, (60, 56, 62), 2.0); rect(c, 1100, 420, 1300, 820, (16, 14, 18), 1.6)          # far doorway (black)
    for (x0, x1, left) in ((420, 640, True), (1760, 1980, False)):
        f = (lambda x: 300 - (960 - x) * 0.3) if left else (lambda x: 300 - (x - 1440) * 0.3)
        g = (lambda x: 820 + (960 - x) * 0.55) if left else (lambda x: 820 + (x - 1440) * 0.55)
        c.shape([(x0, f(x0) + 120), (x1, f(x1) + 120), (x1, g(x1)), (x0, g(x0))], (190, 182, 166), 2.2, smooth=False)
        c.shape([(x0 + 14, f(x0) + 134), (x1 - 14, f(x1) + 134), (x1 - 14, g(x1)), (x0 + 14, g(x0))], (20, 18, 22), 1.4, smooth=False)
    c.ell((1170, 310, 1230, 350), (230, 210, 160), 1.2)
    for k in range(6): c.stroke([(40 + k * 60, SH), (60 + k * 60, 880 + k * 10)], 7, (220, 210, 190), False)
    c.stroke([(0, 900), (420, 940)], 14, (110, 70, 44), False)
    rgb, _ = c.done()
    return glow(rgb, [(1200, 330)], (36, 30, 14), (300, 260))

def build_lou_kitchen(morning=False):
    """Lou's small kitchen on Pell Street: table with bills and the bank's FINAL NOTICE, a laptop, coffee, fridge with Benny's old drawings"""
    c = Canvas(SW, SH)
    wallpaper(c, 0, 0, SW, 1000, (176, 168, 140) if morning else (120, 116, 100), (186, 178, 150) if morning else (130, 124, 108), 120, "stripe")
    planks(c, 1000, SH, (150, 130, 110), 5)
    rect(c, 0, 640, 900, 1000, (220, 220, 214), 2.0); rect(c, 0, 600, 920, 640, (180, 170, 160), 2.0)              # counter + cabinets
    for k in range(4): rect(c, 20 + k * 220, 120, 220 + k * 220, 440, (220, 220, 214), 2.0); c.ell((190 + k * 220, 270, 204 + k * 220, 300), (120, 120, 120))
    rect(c, 1000, 180, 1400, 560, (230, 230, 226), 2.2); rect(c, 1020, 200, 1380, 540, (40, 52, 74) if not morning else (200, 210, 220), 1.6)
    c.stroke([(1200, 200), (1200, 540)], 6, (230, 230, 226), False)
    rect(c, 1960, 200, 2300, 1000, (226, 226, 222), 2.4); c.stroke([(1960, 520), (2300, 520)], 2)                     # fridge
    for k in range(4): rect(c, 2000 + (k % 2) * 140, 260 + (k // 2) * 140, 2110 + (k % 2) * 140, 360 + (k // 2) * 140, [(220, 200, 120), (140, 180, 220), (230, 150, 140), (180, 220, 160)][k], 1.2)
    _txt(c, (2100, 640), "OCAMPO & SON", 26, (50, 84, 150), ANTON); _txt(c, (2100, 680), "est. 2007", 18, (60, 60, 70), K.FONT_B)
    c.shape([(900, 880), (1800, 880), (1880, 960), (820, 960)], (170, 130, 90), 2.2, smooth=False)                   # table
    for xl in (880, 1820): c.stroke([(xl, 960), (xl, 1200)], 12, (140, 104, 70), False)
    for k in range(5): c.shape([(1000 + k * 60, 900 - k * 4), (1180 + k * 60, 896 - k * 4), (1186 + k * 60, 930), (1004 + k * 60, 934)], (240, 238, 232), 0.8, smooth=False)
    c.shape([(1300, 860), (1520, 850), (1530, 900), (1306, 910)], (250, 236, 236), 1.0, smooth=False); _txt(c, (1416, 878), "FINAL NOTICE", 14, (190, 30, 30), K.FONT_B)
    c.shape([(1560, 800), (1740, 800), (1760, 880), (1540, 880)], (40, 40, 46), 1.6, smooth=False); rect(c, 1570, 760, 1730, 800, (70, 110, 160), 1.2)   # laptop
    c.shape([(1080, 830), (1130, 830), (1124, 880), (1086, 880)], (200, 60, 50), 1.4, smooth=False)                    # mug
    lamp(c, 760, 600, 0) if False else None
    c.stroke([(1500, 0), (1500, 120)], 2, (40, 40, 40), False); c.shape([(1420, 120), (1580, 120), (1540, 180), (1460, 180)], (220, 200, 150), 1.6, smooth=False)
    rgb, _ = c.done()
    return glow(rgb, [(1500, 300), (1300, 860)], (90, 70, 30) if not morning else (40, 40, 30), (500, 360))

def build_lou_landing():
    """Lou's small upstairs landing on Pell Street: beige walls, carpet, framed photos of Lou and Benny, a laundry basket, a nightlight;
    the new wardrobe (no nails) placed at render (center x 1200, feet y 1232)"""
    c = Canvas(SW, SH)
    rect(c, 0, 0, SW, 1232, (150, 140, 124), 0)
    for x in range(0, SW, 160): c.stroke([(x, 0), (x, 1232)], 0.8, (140, 130, 116), False)
    rect(c, 0, 1180, SW, 1232, (200, 196, 186), 1.6); rect(c, 0, 1232, SW, SH, (110, 104, 110), 0)
    for k in range(30): c.stroke([(k * 80, 1240), (k * 80 + 30, SH)], 1.0, (100, 94, 100))
    for i, (x, y) in enumerate(((300, 360), (520, 300), (1820, 330), (2040, 380))):
        frame_pic(c, x, y, x + 150, y + 190, (170, 190, 200), gold=False)
        c.ell((x + 40, y + 40, x + 110, y + 120), (190, 150, 120), 1.0); c.shape([(x + 20, y + 190), (x + 30, y + 130), (x + 120, y + 130), (x + 130, y + 190)], NAVY if i % 2 else (196, 214, 58), 1.0)
    c.shape([(1700, 1232), (1980, 1232), (1960, 1060), (1720, 1060)], (200, 196, 180), 2.0, smooth=False)            # laundry basket
    for k in range(5): c.stroke([(1730 + k * 50, 1070), (1740 + k * 50, 1230)], 1.0, (160, 156, 140))
    c.shape([(1730, 1062), (1800, 1000), (1880, 1020), (1950, 1062)], NAVY, 1.4)
    c.ell((560, 1110, 600, 1150), (250, 230, 160), 1.2)                                                                # nightlight
    rect(c, 2220, 260, 2400, 1232, (190, 180, 166), 2.0); rect(c, 2240, 280, 2400, 1232, (30, 28, 30), 1.4)          # bedroom door (dark)
    rgb, _ = c.done()
    return glow(rgb, [(580, 1130)], (80, 70, 30), (300, 200))

# ================================================================ INSERTS (full frame 2400x1350)
def _put(lay, spr, hx, hy, sc):   # realtoon bust sprite by head center
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, shadow=0.0)
def _put_tenant(lay, feet_x, feet_y, sc, **kw):
    X.put_actor(lay, tenant(**kw), feet_x - TW / 2 * sc, feet_y - TFLOOR * sc, sc, shadow=0.0)

def _porch_bg(w, h, seed=0):
    c = Canvas(w, h)
    rect(c, 0, 0, w, h, (150, 150, 150), 0)
    for y in range(0, int(h * 0.62), 18): c.stroke([(0, y), (w, y)], 1.0, (130, 130, 130), False)
    rect(c, int(w * 0.62), int(h * 0.08), int(w * 0.86), int(h * 0.62), (90, 90, 90), 1.6)                  # front door behind
    rect(c, int(w * 0.1), int(h * 0.12), int(w * 0.3), int(h * 0.42), (110, 110, 110), 1.4)                 # window
    for x in range(0, w, int(w / 9)): c.stroke([(x, h * 0.62), (x, h * 0.78)], 3, (180, 180, 180), False)
    c.stroke([(0, h * 0.62), (w, h * 0.62)], 6, (190, 190, 190), False)
    rect(c, 0, int(h * 0.78), w, h, (120, 120, 120), 0)
    return c.done()[0]

PH_W, PH_H = 1500, 1150
@functools.lru_cache(maxsize=8)
def photo(year):
    """one of the family photos, sepia/black-and-white, with the tall shape closer each decade. returns 1500x1150 rgb (inside the frame)"""
    lay = _porch_bg(PH_W, PH_H, year).copy()
    if year == 1931:
        # far back at the woods edge: replace the back of the porch with the yard + trees
        c = Canvas(PH_W, PH_H); rect(c, 0, 0, PH_W, PH_H, (176, 176, 176), 0)
        _ice_trees(c, 700, 12, 11, (90, 90, 90), (300, 520), ice=False)
        rect(c, 0, 700, PH_W, PH_H, (150, 150, 150), 0); rect(c, 0, 820, PH_W, PH_H, (120, 120, 120), 0)
        for x in range(0, PH_W, 160): c.stroke([(x, 820), (x, 960)], 4, (200, 200, 200), False)
        c.stroke([(0, 820), (PH_W, 820)], 8, (210, 210, 210), False)
        lay = c.done()[0]
        _put_tenant(lay, 1180, 700, 0.17)
        _put(lay, R.person(EDDA_PA, "idle", "open", "closed", (0, 0), "neutral"), 470, 420, 0.62)
        _put(lay, R.person(EDDA_MA, "idle", "open", "closed", (0, 0), "neutral"), 1030, 440, 0.6)
        _put(lay, R.person(EDDA_CHILD, "idle", "open", "smile", (0, 0), "neutral"), 750, 700, 0.42)
    elif year == 1952:
        lay[:] = lay; _put_tenant(lay, 1250, 1180, 0.34)
        _put(lay, R.person(HUSBAND, "idle", "open", "smile", (0.2, 0), "neutral"), 560, 440, 0.66)
        _put(lay, R.person(EDDA_YOUNG, "idle", "open", "smile", (-0.2, 0), "neutral"), 860, 470, 0.62)
    elif year == 1974:
        X.put_actor(lay, tenant(), 760 - TW / 2 * 0.62, -60 - 380 * 0.62 + 0, 0.62, shadow=0.0)        # right behind them, head cut off by the frame top
        _put(lay, R.person(EDDA_MID, "idle", "open", "smile", (0, 0), "neutral"), 760, 470, 0.66)
        _put(lay, R.person(KID1, "idle", "open", "smile", (0.2, 0), "neutral"), 560, 820, 0.4)
        _put(lay, R.person(KID2, "idle", "open", "smile", (-0.2, 0), "neutral"), 960, 830, 0.38)
    elif year == 1998:
        c = Canvas(PH_W, PH_H)                                                                              # porch swing
        c.stroke([(400, 0), (420, 640)], 4, (60, 60, 60), False); c.stroke([(1100, 0), (1080, 640)], 4, (60, 60, 60), False)
        lay2 = c.done(); lay = K.blend(lay, lay2[0], lay2[1])
        X.put_actor(lay, tenant(arms="reach"), 900 - TW / 2 * 0.72, -120, 0.72, shadow=0.0)
        _put(lay, R.person(EDDA_GRAY, "idle", "half", "closed", (0, 0), "neutral"), 760, 520, 0.68)
        c = Canvas(PH_W, PH_H); rect(c, 340, 700, 1160, 780, (110, 110, 110), 2.0); l3 = c.done(); lay = K.blend(lay, l3[0], l3[1])
        c = Canvas(PH_W, PH_H); wire_hand(c, (960, 600), 60, 0.9, 0.85, 0.8); l4 = c.done(); lay = K.blend(lay, l4[0], l4[1])     # wire fingers on her shoulder
    else:   # 2019: Edda old and small in her chair by the window, wire fingers on both shoulders
        c = Canvas(PH_W, PH_H); rect(c, 0, 0, PH_W, PH_H, (140, 140, 140), 0); rect(c, 900, 120, 1350, 640, (200, 200, 200), 2.0)
        c.shape([(420, 1150), (420, 560), (520, 480), (1000, 480), (1100, 560), (1100, 1150)], (100, 100, 100), 2.4)
        lay = c.done()[0]
        X.put_actor(lay, tenant(arms="wide"), 760 - TW / 2 * 0.8, -260, 0.8, shadow=0.0)
        _put(lay, R.person(EDDA_OLD, "idle", "wide", "closed", (0, 0), "worried"), 760, 560, 0.62)
        c = Canvas(PH_W, PH_H); wire_hand(c, (600, 640), -70, 0.8, 0.9, 0.8); wire_hand(c, (920, 640), 70, 0.8, 0.9, 0.8); l4 = c.done(); lay = K.blend(lay, l4[0], l4[1])
    g = cv2.cvtColor(lay, cv2.COLOR_RGB2GRAY).astype(np.float32)
    sep = {1931: (1.08, 0.92, 0.7), 1952: (1.05, 0.95, 0.8), 1974: (1.1, 0.98, 0.82), 1998: (1.0, 0.98, 0.95), 2019: (1.0, 1.0, 1.0)}[year]
    out = np.clip(g[..., None] * np.array(sep) * 0.95 + 8, 0, 255)
    if year >= 1974: out = 0.6 * out + 0.4 * lay * (0.9 if year == 1974 else 1.0)                           # faded colour from the 70s on
    rr = np.random.default_rng(year); out = out + rr.normal(0, 6, out.shape[:2])[..., None]
    yy, xx = np.mgrid[0:PH_H, 0:PH_W]; v = 1 - 0.35 * (((xx - PH_W / 2) / PH_W) ** 2 + ((yy - PH_H / 2) / PH_H) ** 2) * 2.5
    return np.clip(out * v[..., None], 0, 255).astype(np.uint8)

def photo_insert(year):
    """the photo filling the frame in its gilt frame on the wallpaper"""
    img = np.zeros((SH, SW, 3), np.uint8); img[:] = (70, 64, 70)
    p = photo(year); x0, y0 = (SW - PH_W) // 2, (SH - PH_H) // 2
    cv2.rectangle(img, (x0 - 60, y0 - 60), (x0 + PH_W + 60, y0 + PH_H + 60), (150, 120, 60), -1); cv2.rectangle(img, (x0 - 60, y0 - 60), (x0 + PH_W + 60, y0 + PH_H + 60), (24, 22, 24), 4)
    cv2.rectangle(img, (x0 - 20, y0 - 20), (x0 + PH_W + 20, y0 + PH_H + 20), (226, 220, 200), -1)
    img[y0:y0 + PH_H, x0:x0 + PH_W] = p
    pil = Image.fromarray(img); d = ImageDraw.Draw(pil); d.text((x0 + PH_W - 40, y0 + PH_H - 40), str(year), font=ImageFont.truetype(OLDHAND, 56), fill=(240, 236, 220), anchor="rb")
    return np.array(pil)

INV = ["Couch, green velvet", "Dresser, oak", "Dining table + 8 chairs", "Kitchen boxes  x12", "Armchair", "Bed frame + mattress", "Lamps  x4",
       "Hall table", "Rugs  x3", "China cabinet", "Books  x9 boxes", "Coats ?"]
def clipboard(n_extra=0, crossed=0, n_checks=4, photo_mode=False):
    """Lou's inventory clipboard filling the frame: her blocky marker list, checks, and the thin slanted line that keeps reappearing"""
    c = Canvas(SW, SH); rect(c, 0, 0, SW, SH, (60, 50, 44), 0)
    for k in range(10): c.stroke([(0, k * 150), (SW, k * 150 + 40)], 1.2, (54, 44, 38))
    c.shape([(560, 60), (1840, 40), (1880, 1340), (520, 1350)], (150, 110, 70), 2.6, smooth=False)                    # board
    c.shape([(620, 150), (1800, 136), (1820, 1320), (600, 1330)], (244, 242, 234), 1.6, smooth=False)                 # paper
    rect(c, 1060, 30, 1340, 140, (170, 172, 178), 2.2); rect(c, 1120, 60, 1280, 110, (120, 122, 128), 1.4)
    for k in range(17): c.stroke([(640, 220 + k * 64), (1800, 210 + k * 64)], 1.0, (170, 190, 220))
    if not photo_mode:
        _txt(c, (1200, 190), "OCAMPO & SON  -  HOLLIS, COLDWATER RD", 34, (40, 50, 90), K.FONT_B)
        for i, s in enumerate(INV):
            _txt(c, (700, 262 + i * 64), s, 40, (30, 34, 60), K.FONT_B, "lm")
            if i < n_checks: c.stroke([(1640, 262 + i * 64), (1660, 282 + i * 64), (1700, 236 + i * 64)], 5, (30, 120, 60))
    y = 262 + len(INV) * 64 if not photo_mode else 520
    for j in range(n_extra):
        yy = y + j * 64
        _txt(c, (760, yy), "1 wardrobe, tall.", 52, (50, 30, 34), OLDHAND, "lm")
        if j < crossed: c.stroke([(720, yy + 4), (1300, yy - 6)], 5, (30, 34, 60)); c.stroke([(720, yy - 8), (1300, yy + 2)], 5, (30, 34, 60))
    return c.done()[0]

JOURNAL = {
    1931: ["Nov 3, 1931", "Mama put a card in the window.", "Room to let. Tenant wanted.", "A tall man answered it.", "He came in a wardrobe,", "carried up the steps", "by two hired men."],
    1950: ["It cannot cross a doorway", "on its own. It must be carried", "by hired hands, paid to carry it.", "Then it goes where the load goes", "and lives with whoever carried it."],
    1990: ["Every night I hold its door", "until the sun comes up.", "It pushes hardest", "in the last hour."],
    2026: ["I can't hold it anymore.", "When I'm gone it will call", "for movers. Don't let them", "take it. Don't let them take", "anything it packs."],
}
def journal_page(key):
    c = Canvas(SW, SH); rect(c, 0, 0, SW, SH, (40, 30, 26), 0)
    c.shape([(300, 120), (1200, 150), (1200, 1300), (280, 1260)], (222, 206, 166), 2.0); c.shape([(1200, 150), (2100, 110), (2120, 1250), (1200, 1300)], (230, 214, 174), 2.0)
    c.stroke([(1200, 150), (1200, 1300)], 4, (150, 120, 80))
    for k in range(18): c.stroke([(340, 260 + k * 56), (1170, 270 + k * 56)], 0.8, (190, 176, 150)); c.stroke([(1230, 270 + k * 56), (2070, 250 + k * 56)], 0.8, (190, 176, 150))
    lines = JOURNAL[key]; shaky = key == 2026; size = 54 if key == 1931 else 52
    for i, s in enumerate(lines):
        x = 1250; y = 300 + i * 112
        _txt(c, (x + (6 * math.sin(i * 3) if shaky else 0), y), s, size, (50, 34, 30) if key != 1931 else (60, 40, 60), OLDHAND, "lm")
    _txt(c, (520, 300), {1931: "1931", 1950: "1951", 1990: "1989", 2026: "2026"}[key], 60, (90, 60, 40), OLDHAND, "lm")
    for k in range(6): c.stroke([(380, 420 + k * 112), (1120, 410 + k * 112)], 2, (120, 100, 90))   # facing page: older writing, unreadable
    return c.done()[0]

F_MSG = ImageFont.truetype(K.FONT, 50); F_MSG_S = ImageFont.truetype(K.FONT_B, 34)
def phone_screen(msgs, typing=False, contact="Unknown", bg=None, glow_k=1.0):
    """a phone held big in frame showing the text thread (msgs: list of (text, mine)); the newest at the bottom"""
    img = np.zeros((SH, SW, 3), np.uint8) if bg is None else bg.copy()
    if bg is None: img[:] = (20, 18, 22)
    pil = Image.fromarray(img); d = ImageDraw.Draw(pil)
    px0, py0, px1, py1 = 760, 40, 1640, 1400
    d.rounded_rectangle((px0, py0, px1, py1), 80, fill=(14, 14, 16), outline=(70, 70, 76), width=6)
    sx0, sy0, sx1, sy1 = px0 + 30, py0 + 30, px1 - 30, py1
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 60, fill=(245, 245, 247))
    d.rectangle((sx0, sy0 + 40, sx1, sy0 + 200), fill=(232, 232, 236)); d.ellipse((1160, sy0 + 60, 1240, sy0 + 140), fill=(160, 160, 168))
    d.text((1200, sy0 + 170), contact, font=F_MSG_S, fill=(30, 30, 34), anchor="mm")
    y = sy1 - 40
    import textwrap
    for text, mine in reversed(msgs):
        lines = textwrap.wrap(text, 24); h = 64 * len(lines) + 30
        w = max(d.textlength(l, font=F_MSG) for l in lines) + 50
        x0 = sx1 - 40 - w if mine else sx0 + 40
        y0 = y - h
        if y0 < sy0 + 220: break
        d.rounded_rectangle((x0, y0, x0 + w, y), 34, fill=(40, 120, 250) if mine else (226, 226, 232))
        for k, l in enumerate(lines): d.text((x0 + 25, y0 + 18 + 64 * k), l, font=F_MSG, fill=(255, 255, 255) if mine else (20, 20, 24))
        y = y0 - 24
    if typing:
        d.rounded_rectangle((sx0 + 40, y - 90, sx0 + 220, y), 34, fill=(226, 226, 232))
        for k in range(3): d.ellipse((sx0 + 80 + k * 40, y - 56, sx0 + 104 + k * 40, y - 32), fill=(140, 140, 148))
    return np.array(pil)

def envelope_insert(paid=False):
    c = Canvas(SW, SH); rect(c, 0, 0, SW, SH, (86, 60, 42), 0)
    for k in range(9): c.stroke([(0, k * 160), (SW, k * 160 + 20)], 1.6, (70, 48, 34))
    c.shape([(600, 300), (1800, 280), (1820, 1060), (580, 1080)], (226, 214, 186), 2.4, smooth=False)
    c.shape([(600, 300), (1200, 700), (1800, 280)], (210, 196, 166), 2.0, smooth=False)
    for k in range(6): c.shape([(700 + k * 40, 1000 - k * 6), (1100 + k * 40, 990 - k * 6), (1100 + k * 40, 1040), (700 + k * 40, 1050)], (150, 170, 130), 1.2, smooth=False)   # twenties edges
    if paid: _txt(c, (1200, 860), "Paid in full.", 110, (50, 30, 34), OLDHAND)
    return c.done()[0]

# ================================================================ title card
def title_card(u):
    im = Image.new("RGB", (K.W, K.H), (6, 6, 9)); g = Image.new("L", (K.W, K.H), 0); ImageDraw.Draw(g).ellipse((K.W / 2 - 420, 160, K.W / 2 + 420, 760), fill=60)
    im = Image.composite(Image.new("RGB", (K.W, K.H), (60, 38, 14)), im, g.filter(ImageFilter.GaussianBlur(90))); d = ImageDraw.Draw(im)
    d.text((K.W / 2, 330), "CANDLEGRIM  ·  TALE #004", font=ImageFont.truetype(K.FONT_B, 42), fill=(240, 196, 110), anchor="mm")
    d.text((K.W / 2, 500), "THE LAST LOAD", font=ImageFont.truetype(ANTON, 170), fill=(232, 226, 218), anchor="mm")
    d.text((K.W / 2, 660), "an original animated horror story", font=ImageFont.truetype(K.FONT_B, 38), fill=(160, 156, 150), anchor="mm")
    fr = np.array(im); return K.fade(fr, min(1, u / 0.5))

def grim_sprite(name="grim-peek-edge.png", h=220, tint=(0.62, 0.52, 0.5)):
    im = Image.open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "shared", "mascot", name)).convert("RGBA"); w = int(im.width * h / im.height)
    a = np.array(im.resize((w, h), Image.LANCZOS)).astype(np.float32)
    rgb = np.clip(a[..., :3] * np.array(tint, np.float32), 0, 255).astype(np.uint8); m = a[..., 3] / 255
    return rgb, m

def paste_sprite(dst, spr, x, y, alpha=1.0):
    rgb, m = spr[:2]; h, w = m.shape; H_, W_ = dst.shape[:2]; x, y = int(x), int(y)
    a0, b0, a1, b1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if a1 <= a0 or b1 <= b0: return dst
    dst[b0:b1, a0:a1] = K.blend(dst[b0:b1, a0:a1], rgb[b0 - y:b1 - y, a0 - x:a1 - x], m[b0 - y:b1 - y, a0 - x:a1 - x] * alpha)
    return dst
