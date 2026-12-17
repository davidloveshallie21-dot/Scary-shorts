"""Episode 6 art: Nina (overnight laundromat attendant), the Tangle (thing made of lost laundry), laundromat sets.
Palette: fluorescent teal + magenta neon + mustard yellow."""
import functools, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
from toonkit import Toon, INK, LW, shade, paste, blend

rng = np.random.default_rng(6)
NOTE_F = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf"

def done_dark(t, k=0.35, glow_k=60):
    a = np.array(t.im.resize((t.w, t.h), Image.LANCZOS)).astype(np.float32) * k
    g = np.array(t.glow.resize((t.w // 4, t.h // 4), Image.BILINEAR))
    g = cv2.resize(cv2.GaussianBlur(g, (0, 0), glow_k / 4), (t.w, t.h)).astype(np.float32)
    return np.clip(a + g, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- Nina
NSK, NSK_D = (224, 180, 142), (188, 142, 108)
HN, HN_D = (30, 24, 32), (58, 48, 62)
HOOD, HOOD_D = (224, 166, 48), (178, 126, 32)
NW, NH = 760, 1300  # head center (380, 420)

@functools.lru_cache(maxsize=64)
def nina(pose="idle", eyes="open", mouth="closed", look=(0, 0)):
    """pose: idle | scared ; eyes: open | wide | half | closed | happy ; mouth: closed | open | gasp | smile | laugh"""
    t = Toon(NW, NH, sprite=True); cx, cy = 380, 420
    X = lambda x: cx + x; Y = lambda y: cy + y; pt = lambda pts: [(X(x), Y(y)) for x, y in pts]
    # ponytail
    t.poly(pt([(90, -230), (210, -200), (270, -40), (290, 160), (250, 360), (200, 470), (190, 300), (170, 100), (140, -60)]), HN)
    t.line(pt([(220, -60), (250, 150), (215, 360)]), HN_D, 3)
    # hoodie
    body = pt([(-250, 330), (250, 330), (330, 900), (-330, 900)])
    t.poly(body, HOOD); t.poly(pt([(70, 340), (250, 330), (330, 900), (130, 900)]), HOOD_D, 0); t.poly(body, None)
    t.poly(pt([(-200, 300), (-80, 400), (80, 400), (200, 300), (150, 240), (-150, 240)]), HOOD_D)  # hood bunched at neck
    for k in (-1, 1):
        t.line(pt([(k * 40, 400), (k * 48, 560)]), (240, 236, 226), 6); t.ell((X(k * 48 - 9), Y(556), X(k * 48 + 9), Y(580)), (240, 236, 226), 2)
    t.poly(pt([(-170, 660), (170, 660), (200, 840), (-200, 840)]), HOOD_D)
    t.line(pt([(-150, 680), (150, 680)]), shade(HOOD_D, 0.8), 3)
    # neck + head
    t.poly(pt([(-55, 170), (55, 170), (62, 300), (0, 340), (-62, 300)]), NSK_D)
    head = pt([(-145, -150), (-152, 0), (-132, 110), (-80, 195), (-30, 232), (30, 232), (80, 195), (132, 110), (152, 0), (145, -150), (90, -225), (0, -245), (-90, -225)])
    t.poly(head, NSK); t.poly(pt([(75, -200), (145, -150), (152, 0), (132, 110), (80, 195), (30, 232), (78, 110), (105, -20)]), NSK_D, 0); t.poly(head, None)
    for k in (-1, 1):
        t.ell((X(k * 152 - 24), Y(-30), X(k * 152 + 24), Y(60)), NSK if k < 0 else NSK_D)
        t.ell((X(k * 156 - 22), Y(52), X(k * 156 + 22), Y(108)), None, 4, (214, 176, 60))  # hoops
    # hair cap + bangs
    t.poly(pt([(-160, -40), (-175, -160), (-130, -250), (-40, -290), (60, -288), (140, -250), (178, -160), (162, -40), (148, -120), (120, -150),
              (100, -105), (70, -150), (30, -100), (0, -150), (-40, -98), (-70, -150), (-110, -100), (-140, -150), (-150, -110)]), HN)
    t.line(pt([(-60, -270), (-20, -200)]), HN_D, 4); t.line(pt([(50, -270), (80, -200)]), HN_D, 4)
    t.ell((X(-30), Y(-330), X(70), Y(-260)), HN)  # top of ponytail tie
    t.rect((X(10), Y(-300), X(40), Y(-270)), (200, 40, 110), 2, 6)  # magenta scrunchie
    worried = eyes == "wide"; by = -95 if worried else -84
    t.line(pt([(-112, by + 8), (-75, by - 4), (-38, by + (2 if worried else 8))]), HN, 6)
    t.line(pt([(38, by + (2 if worried else 8)), (75, by - 4), (112, by + 8)]), HN, 6)
    for ex in (-72, 72):
        if eyes in ("closed", "happy"):
            a0, a1 = (20, 160) if eyes == "closed" else (200, 340)
            t.arc((X(ex - 42), Y(-58), X(ex + 42), Y(-14)), a0, a1, INK, 5); continue
        top = {"half": -46, "wide": -78}.get(eyes, -68)
        t.ell((X(ex - 40), Y(top), X(ex + 40), Y(-10)), (246, 242, 236))
        pr = 8 if worried else 12; px, py = ex + look[0] * 18, (top - 10) / 2 - 1 + look[1] * 12
        t.ell((X(px - pr), Y(py - pr), X(px + pr), Y(py + pr)), (44, 30, 22), 0)
        t.ell((X(px - 3), Y(py - 6), X(px + 3), Y(py)), (255, 255, 255), 0)
        if eyes == "half":
            t.poly(pt([(ex - 42, top - 2), (ex + 42, top - 2), (ex + 42, top + 12), (ex - 42, top + 12)]), NSK, 0); t.line(pt([(ex - 40, top + 10), (ex + 40, top + 10)]), INK, 5)
        else: t.arc((X(ex - 42), Y(top - 6), X(ex + 42), Y(-12)), 200, 340, INK, 6)
        s = 1 if ex > 0 else -1; t.line(pt([(ex + s * 38, top + 12), (ex + s * 54, top + 2)]), INK, 4)  # lash flick
    t.line(pt([(-6, -24), (-16, 52), (-2, 66), (18, 60)]), shade(NSK_D, 0.8), 4)
    t.ell((X(16), Y(52), X(24), Y(60)), (220, 220, 230), 0)  # nose stud
    LIP = (170, 76, 84)
    if mouth == "closed": t.line(pt([(-30, 128), (0, 132), (30, 128)]), LIP, 6)
    elif mouth == "smile": t.arc((X(-42), Y(88), X(42), Y(140)), 20, 160, LIP, 6)
    elif mouth == "open": t.poly(pt([(-34, 118), (0, 112), (34, 118), (24, 146), (0, 152), (-24, 146)]), (104, 34, 44))
    elif mouth == "laugh":
        t.poly(pt([(-50, 112), (50, 112), (36, 150), (0, 166), (-36, 150)]), (104, 34, 44)); t.line(pt([(-44, 118), (44, 118)]), (250, 246, 240), 6)
    else: t.ell((X(-26), Y(110), X(26), Y(178)), (90, 26, 38))
    if pose == "scared":
        for k in (-1, 1):
            t.poly(pt([(k * 230, 340), (k * 300, 380), (k * 250, 200), (k * 190, 150), (k * 160, 260)]), HOOD_D)
            t.ell((X(k * 205 - 48), Y(30), X(k * 205 + 48), Y(170)), NSK)
            for f in range(3): t.line(pt([(k * (175 + f * 20), 40), (k * (178 + f * 20), 0)]), NSK, 18)
    return t.done()

# ---------------------------------------------------------------- the Tangle
CLOTH = [(120, 60, 66), (64, 86, 120), (140, 136, 128), (96, 110, 80), (150, 120, 96), (90, 70, 100), (170, 160, 150), (60, 60, 70)]
def _wad(t, cx, cy, rad, n, r, base=None):
    for i in range(n):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(0, rad); x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * 0.8
        c = base or CLOTH[int(r.integers(0, len(CLOTH)))]; w, h = r.uniform(70, 170), r.uniform(50, 120); ang = r.uniform(0, math.pi)
        pts = [(x + math.cos(ang + k * math.pi / 3) * w * (0.6 + 0.4 * (k % 2)), y + math.sin(ang + k * math.pi / 3) * h * (0.6 + 0.4 * ((k + 1) % 2))) for k in range(6)]
        t.poly(pts, c, 3); t.line([pts[0], (x, y), pts[3]], shade(c, 0.75), 3)
        if r.random() < 0.35:  # stripes
            for s in range(3): t.line([(x - w * 0.4, y - h * 0.3 + s * 18), (x + w * 0.3, y - h * 0.4 + s * 18)], (230, 226, 210), 4)

def _sock(t, p0, p1, c, w=40, stripe=True):
    t.line([p0, p1], INK, w + 8); t.line([p0, p1], c, w)
    x, y = p1; t.ell((x - w * 0.62, y - w * 0.62, x + w * 0.62, y + w * 0.62), c, 4)
    if stripe:
        mx, my = (p0[0] * 0.4 + p1[0] * 0.6), (p0[1] * 0.4 + p1[1] * 0.6)
        t.ell((mx - w * 0.5, my - w * 0.5, mx + w * 0.5, my + w * 0.5), (226, 222, 206), 0)

@functools.lru_cache(maxsize=8)
def tangle(grin=1.0, eyes="open"):
    """mound of knotted laundry with a pale smiling face. sprite 1100x1500, face center (550, 600)"""
    t = Toon(1100, 1500, sprite=True); r = np.random.default_rng(61); cx, cy = 550, 600
    for (a, b, c) in ((140, 1180, (90, 90, 100)), (960, 1200, (120, 60, 66)), (300, 1350, (64, 86, 120)), (800, 1400, (140, 136, 128))):
        _sock(t, (cx + (a - cx) * 0.3, cy + 300), (a, b), c, 46)
    _wad(t, cx, cy + 380, 420, 40, r); _wad(t, cx, cy + 80, 330, 26, r)
    # face
    PALE, PALE_D = (232, 230, 220), (196, 194, 186)
    t.ell((cx - 175, cy - 235, cx + 175, cy + 235), PALE); t.poly([(cx + 60, cy - 220), (cx + 175, cy - 40), (cx + 150, cy + 120), (cx + 60, cy + 220), (cx + 110, cy)], PALE_D, 0)
    t.ell((cx - 175, cy - 235, cx + 175, cy + 235), None)
    for ex in (-70, 70):
        if eyes == "closed": t.arc((cx + ex - 50, cy - 90, cx + ex + 50, cy - 20), 20, 160, INK, 7); continue
        t.ell((cx + ex - 52, cy - 120, cx + ex + 52, cy - 20), (8, 6, 10), 3); t.ell((cx + ex - 7, cy - 78, cx + ex + 7, cy - 64), (250, 250, 240), 0)
    gw = 125 * grin
    t.poly([(cx - gw, cy + 60), (cx - gw * 0.5, cy + 90), (cx, cy + 98), (cx + gw * 0.5, cy + 90), (cx + gw, cy + 60), (cx + gw * 0.7, cy + 120 + 30 * grin), (cx, cy + 145 + 40 * grin), (cx - gw * 0.7, cy + 120 + 30 * grin)], (60, 12, 22))
    for x in np.linspace(cx - gw * 0.85, cx + gw * 0.85, 13): t.line([(x, cy + 84 + 0.0012 * (x - cx) ** 2 * 0), (x + 4, cy + 104)], (236, 232, 210), 5)
    for k in range(-3, 4): t.line([(cx + k * 30, cy + 40), (cx + k * 30 + 6, cy + 70)], (120, 110, 104), 3) if abs(k) > 1 else None
    # laundry hood over the top of the face
    _wad(t, cx, cy - 300, 260, 22, np.random.default_rng(62))
    t.poly([(cx - 200, cy - 180), (cx - 120, cy - 300), (cx + 120, cy - 300), (cx + 200, cy - 180), (cx + 150, cy - 210), (cx - 150, cy - 210)], (90, 70, 100))
    return t.done()

@functools.lru_cache(maxsize=4)
def eyes_dark(open_=1.0):
    pass

@functools.lru_cache(maxsize=4)
def sweater():
    """gray knit sweater pressed against glass, buttons as eyes. 900x900"""
    t = Toon(900, 900, sprite=True); G, G_D = (150, 150, 152), (112, 112, 116)
    body = [(130, 160), (330, 90), (450, 140), (570, 90), (770, 160), (820, 420), (760, 760), (450, 840), (140, 760), (80, 420)]
    t.poly(body, G)
    for y in range(200, 800, 46):
        for x in range(150, 780, 44): t.line([(x, y), (x + 14, y + 18), (x + 28, y)], G_D, 3)
    t.poly([(300, 120), (450, 210), (600, 120), (560, 180), (450, 250), (340, 180)], G_D)  # collar
    for bx in (330, 570):
        t.ell((bx - 62, 330, bx + 62, 454), (70, 50, 38), 4)
        for (dx, dy) in ((-18, -18), (18, -18), (-18, 18), (18, 18)): t.ell((bx + dx - 8, 392 + dy - 8, bx + dx + 8, 392 + dy + 8), (20, 14, 12), 0)
    t.arc((300, 520, 600, 700), 200, 340, (60, 60, 64), 10)  # slack fold like a frown
    for s in (-1, 1): t.line([(450 + s * 330, 260), (450 + s * 400, 600), (450 + s * 360, 860)], G, 60)
    for s in (-1, 1): t.line([(450 + s * 330, 260), (450 + s * 400, 600), (450 + s * 360, 860)], G_D, 4)
    t.poly(body, None)
    return t.done()

@functools.lru_cache(maxsize=4)
def sock_hand(var=0):
    """knotted sock hand reaching right. 1000x700; wrist at left"""
    t = Toon(1000, 700, sprite=True); r = np.random.default_rng(70)
    _wad(t, 240, 380, 120, 14, r)
    cols = [(120, 60, 66), (64, 86, 120), (226, 222, 206), (96, 110, 80), (90, 70, 100)]
    for i in range(5):
        a = math.radians(-50 + i * 24 + (8 if var else -6) * (1 if i % 2 else -1)); L = 330 + 60 * (i % 2 == 0)
        x0, y0 = 280, 380; mid = (x0 + math.cos(a) * L * 0.55, y0 + math.sin(a) * L * 0.55 - 30)
        end = (x0 + math.cos(a + (0.25 if var else 0.1)) * L, y0 + math.sin(a + (0.25 if var else 0.1)) * L)
        _sock(t, (x0, y0), mid, cols[i], 52, False); _sock(t, mid, end, cols[i], 48, i % 2 == 0)
    t.poly([(0, 330), (200, 300), (220, 470), (0, 450)], (60, 60, 70))
    return t.done()

@functools.lru_cache(maxsize=8)
def wad(seed=0, yellow=False):
    """loose laundry for tumbling. 400x400"""
    t = Toon(400, 400, sprite=True); r = np.random.default_rng(100 + seed)
    if yellow:
        t.poly([(60, 140), (200, 80), (340, 140), (360, 300), (200, 360), (50, 300)], HOOD); t.poly([(200, 80), (340, 140), (360, 300), (200, 360), (260, 200)], HOOD_D, 0)
        t.poly([(60, 140), (200, 80), (340, 140), (360, 300), (200, 360), (50, 300)], None)
        t.line([(150, 170), (160, 260)], (240, 236, 226), 6); t.line([(230, 170), (220, 270)], (240, 236, 226), 6)
        t.poly([(120, 120), (200, 60), (280, 120), (250, 170), (150, 170)], HOOD_D)
    else: _wad(t, 200, 200, 90, 9, r)
    return t.done()

# ---------------------------------------------------------------- porthole helper
def porthole(lay, c, rad, ang=0.0, items=(), dark=1.0, inner=None):
    """items: list of (rgb, m, dx, dy, scale, rot) relative to the porthole center; inner: fn(sub) -> sub for custom drawing"""
    cx, cy = int(c[0]), int(c[1]); n = 2 * rad
    sub = np.zeros((n, n, 3), np.uint8); sub[:] = (int(34 * dark), int(38 * dark), int(42 * dark))
    cv2.circle(sub, (rad, rad), int(rad * 0.92), (int(48 * dark), int(52 * dark), int(56 * dark)), -1, cv2.LINE_AA)
    for k in range(3):  # drum baffles
        a = ang + k * 2 * math.pi / 3; p = (rad + math.cos(a) * rad * 0.82, rad + math.sin(a) * rad * 0.82)
        pts = np.array([[p[0] + math.cos(a + 1.57) * rad * 0.08, p[1] + math.sin(a + 1.57) * rad * 0.08], [p[0] - math.cos(a + 1.57) * rad * 0.08, p[1] - math.sin(a + 1.57) * rad * 0.08],
                        [rad + math.cos(a) * rad * 0.62, rad + math.sin(a) * rad * 0.62]], np.int32)
        cv2.fillPoly(sub, [pts], (int(70 * dark), int(74 * dark), int(80 * dark)), cv2.LINE_AA)
    for (rgb, m, dx, dy, sc, rot) in items:
        h, w = m.shape; sub = paste(sub, rgb, m, rad + dx - w / 2, rad + dy - h / 2, sc, rot)
    if inner: sub = inner(sub)
    mk = np.zeros((n, n), np.float32); cv2.circle(mk, (rad, rad), rad, 1.0, -1, cv2.LINE_AA)
    hl = sub.copy(); cv2.ellipse(hl, (int(rad * 0.8), int(rad * 0.7)), (int(rad * 0.6), int(rad * 0.4)), -35, 200, 290, (255, 255, 255), max(4, rad // 14), cv2.LINE_AA)
    sub = cv2.addWeighted(sub, 0.82, hl, 0.18, 0)
    y0, x0 = cy - rad, cx - rad
    a0, b0 = max(0, -y0), max(0, -x0); a1, b1 = min(n, lay.shape[0] - y0), min(n, lay.shape[1] - x0)
    if a1 <= a0 or b1 <= b0: return lay
    lay[y0 + a0:y0 + a1, x0 + b0:x0 + b1] = blend(lay[y0 + a0:y0 + a1, x0 + b0:x0 + b1], sub[a0:a1, b0:b1], mk[a0:a1, b0:b1])
    return lay

def tumble_items(t, rad, seeds=(0, 1, 2), yellow=False, speed=1.6, scale=0.9):
    out = []
    for i, s in enumerate(seeds):
        a = t * speed + i * 2.1; d = rad * (0.42 + 0.1 * math.sin(t * 3 + i))
        rgb, m = wad(s, yellow and i == 0)
        out.append((rgb, m, math.cos(a) * d * 0.6, abs(math.sin(a)) * d * 0.55 + rad * 0.1, scale * rad / 330, math.degrees(a) * 2))
    return out

# ---------------------------------------------------------------- sets
TEAL, TEAL_D = (70, 130, 132), (50, 100, 104)
MAG = (255, 70, 170)

def _dryer_front(t, x0, y0, w, h, num, note=False, lit=True):
    """one dryer drawn front-on; returns porthole center/radius"""
    t.rect((x0, y0, x0 + w, y0 + h), (226, 228, 226), LW, 14)
    t.rect((x0 + w * 0.75, y0 + 6, x0 + w - 6, y0 + h - 6), (200, 204, 204), 0, 8)
    pw = h * 0.2; t.rect((x0 + 10, y0 + 10, x0 + w - 10, y0 + pw), (60, 66, 72), 2, 8)
    t.ell((x0 + w * 0.08, y0 + pw * 0.22, x0 + w * 0.08 + pw * 0.6, y0 + pw * 0.82), (226, 228, 226), 2)
    t.text((x0 + w * 0.08 + pw * 0.3, y0 + pw * 0.27), str(num), int(pw * 0.42), INK, anchor="ma")
    t.rect((x0 + w * 0.55, y0 + pw * 0.3, x0 + w * 0.62, y0 + pw * 0.75), (180, 184, 190), 2)
    t.rect((x0 + w * 0.7, y0 + pw * 0.35, x0 + w * 0.88, y0 + pw * 0.65), (40, 200, 130) if lit else (30, 50, 40), 2)
    cx, cy, R = x0 + w / 2, y0 + pw + (h - pw) * 0.47, min(w, h - pw) * 0.4
    t.ell((cx - R, cy - R, cx + R, cy + R), (180, 186, 190), LW); t.ell((cx - R * 0.83, cy - R * 0.83, cx + R * 0.83, cy + R * 0.83), (30, 34, 38), 3)
    t.rect((cx + R * 0.86, cy - R * 0.12, cx + R * 1.02, cy + R * 0.12), (150, 156, 160), 2, 4)
    if note:
        t.poly([(x0 + w * 0.12, y0 + h * 0.80), (x0 + w * 0.86, y0 + h * 0.77), (x0 + w * 0.88, y0 + h * 0.95), (x0 + w * 0.13, y0 + h * 0.97)], (246, 240, 200), 2)
        t.text((x0 + w * 0.5, y0 + h * 0.82), "OUT OF ORDER", max(10, int(w * 0.1)), (180, 30, 40), font=NOTE_F, anchor="ma")
    return (cx, cy, R * 0.83)

LW_, LH_ = 1620, 2880
LZ = (300, 810, 1320)
def build_laundro(lit=True, morning=False):
    t = Toon(LW_, LH_, TEAL)
    t.vgrad((80, 146, 148) if not morning else (120, 170, 160), TEAL_D, 0, 1900)
    for y in range(400, 1900, 90): t.line([(0, y), (LW_, y)], (62, 118, 120), 2)
    t.rect((-10, 0, LW_ + 10, 330), (210, 214, 210), 0)
    for x in LZ:  # fluorescent fixtures
        t.rect((x - 200, 200, x + 200, 250), (240, 250, 250) if lit else (90, 96, 100), 3, 6)
        if lit: t.lit("polygon", [(x - 210, 250), (x + 210, 250), (x + 520, 1900), (x - 520, 1900)], (40, 60, 60)); t.lit("ellipse", (x - 260, 150, x + 260, 320), (160, 200, 200))
    PH = []
    for c in range(5):
        for r in range(2):
            num = 1 + c * 2 + r
            PH.append(_dryer_front(t, 60 + c * 300, 420 + r * 620, 290, 600, num, note=(num == 9), lit=lit))
    # floor
    t.rect((-10, 1690, LW_ + 10, 1720), (40, 70, 74))
    for r in range(10):
        for c in range(14):
            col = (196, 200, 192) if (r + c) % 2 else (120, 160, 158)
            t.rect((c * 130 - 30, 1720 + r * 120, c * 130 + 100, 1840 + r * 120), col, 2)
    # folding table + basket, chairs
    t.rect((40, 2250, 700, 2300), (170, 176, 180)); t.line([(80, 2300), (80, 2700)], INK, 14); t.line([(660, 2300), (660, 2700)], INK, 14)
    t.poly([(120, 2120), (420, 2120), (400, 2250), (140, 2250)], (60, 130, 200)); _wad(t, 270, 2120, 80, 6, np.random.default_rng(8))
    for x in (1000, 1260):
        t.poly([(x, 2160), (x + 220, 2160), (x + 210, 2330), (x + 10, 2330)], (230, 120, 50)); t.rect((x - 10, 2330, x + 230, 2370), (230, 120, 50))
        t.line([(x + 20, 2370), (x + 20, 2600)], INK, 10); t.line([(x + 200, 2370), (x + 200, 2600)], INK, 10)
    t.rect((40, 1500, 700, 1520), (0, 0, 0), 0) if False else None
    if morning: t.lit("polygon", [(1620, 300), (1620, 1200), (400, 2800), (0, 2800)], (70, 60, 30))
    if lit: return t.done(70), PH
    return done_dark(t, 0.26), PH
LAUND_L, PH_L = build_laundro(True); LAUND_D, _ = build_laundro(False)
_yy, _xx = np.mgrid[0:LH_, 0:LW_].astype(np.float32)
LZONES = [np.clip(1.4 - np.abs(_xx - x) / 520, 0, 1) for x in LZ]
_s = sum(LZONES); LZONES = [z / np.maximum(_s, 1e-3) for z in LZONES]
def laund_lights(n_off):
    m = np.zeros((LH_, LW_), np.float32)
    for i, z in enumerate(LZONES[::-1]): m += z * float(np.clip(n_off - i, 0, 1))
    return blend(LAUND_L, LAUND_D, m)

def build_dryerc(morning=False):
    t = Toon(1296, 2304, TEAL); t.vgrad((86, 150, 150) if not morning else (150, 170, 150), TEAL_D)
    for y in range(0, 2304, 90): t.line([(0, y), (1296, y)], (62, 118, 120), 2)
    t.rect((90, 140, 1206, 2120), (228, 230, 228), LW, 30); t.rect((1000, 160, 1186, 2100), (204, 208, 208), 0, 20)
    t.rect((130, 180, 1166, 560), (60, 66, 72), LW, 18)
    t.ell((180, 220, 460, 500), (230, 232, 230), LW); t.text((320, 240), "9", 210, INK, anchor="ma")
    t.rect((560, 290, 620, 450), (180, 184, 190), 2); t.rect((660, 300, 760, 440), (24, 30, 28), 2)
    t.ell((820, 270, 1000, 450), (170, 176, 182), LW); t.line([(910, 360), (960, 300)], INK, 8)
    # taped note
    t.poly([(140, 1800), (1060, 1760), (1080, 2060), (160, 2090)], (246, 240, 200), 3)
    for (x, y) in ((150, 1790), (1040, 1752)): t.rect((x - 40, y - 16, x + 60, y + 22), (226, 220, 170), 0)
    t.text((610, 1800), "OUT OF ORDER", 76, (180, 30, 40), font=NOTE_F, anchor="ma")
    t.text((610, 1900), "DO NOT OPEN!!", 84, (180, 30, 40), font=NOTE_F, anchor="ma")
    t.text((610, 2000), "it eats things", 44, (60, 50, 50), font=NOTE_F, anchor="ma")
    t.ell((648 - 470, 1150 - 470, 648 + 470, 1150 + 470), (184, 190, 194), LW); t.ell((648 - 410, 1150 - 410, 648 + 410, 1150 + 410), (150, 156, 162), LW)
    t.rect((1120, 1100, 1170, 1210), (140, 146, 150), 2, 8)
    t.rect((-10, 2140, 1306, 2304), (120, 160, 158))
    # the cord, unplugged, hanging off the side
    t.line([(1206, 1700), (1250, 1900), (1200, 2200), (1050, 2260)], (30, 30, 34), 12)
    t.rect((960, 2230, 1060, 2290), (230, 230, 224), 3, 6)
    if morning: t.lit("ellipse", (100, 300, 1200, 1900), (60, 50, 20))
    return t.done()
DRY = build_dryerc(); DRY_M = build_dryerc(True)
DRC, DRR = (648, 1150), 400

def build_behind():
    t = Toon(1296, 2304, (40, 70, 72)); t.vgrad((60, 100, 102), (30, 50, 52))
    t.poly([(0, 0), (380, 0), (420, 2304), (0, 2304)], (200, 204, 202)); t.poly([(300, 0), (380, 0), (420, 2304), (330, 2304)], (160, 164, 164), 0)
    t.poly([(0, 0), (380, 0), (420, 2304), (0, 2304)], None)
    for k in range(6): t.ell((60, 200 + k * 320, 140, 260 + k * 320), (120, 124, 126), 2)  # vent holes
    t.rect((780, 700, 960, 980), (226, 222, 210), LW, 14)
    for yy in (760, 880): t.rect((840, yy, 856, yy + 50), (30, 26, 26), 0); t.rect((884, yy, 900, yy + 50), (30, 26, 26), 0)
    t.rect((-10, 1800, 1306, 2304), (100, 130, 128))
    for k in range(6): t.line([(k * 260 - 100, 1800), (k * 300 - 300, 2304)], (80, 108, 106), 3)
    t.line([(380, 500), (450, 1100), (520, 1700), (600, 1960), (760, 2010)], (24, 24, 28), 18)
    t.rect((760, 1970, 900, 2060), (226, 224, 216), LW, 8); t.rect((900, 1990, 980, 2004), (200, 180, 90), 2); t.rect((900, 2026, 980, 2040), (200, 180, 90), 2)
    t.lit("ellipse", (500, 500, 1250, 1200), (50, 70, 60)); t.lit("ellipse", (550, 1700, 1150, 2250), (50, 70, 60))
    return done_dark(t, 0.62, 80)
BEHIND = build_behind()

def build_floor():
    t = Toon(1296, 2304, (40, 70, 72)); t.vgrad((50, 90, 92), (40, 70, 72), 0, 900)
    vy = 900
    for r in range(14):
        y0 = vy + (r ** 1.6) * 30; y1 = vy + ((r + 1) ** 1.6) * 30
        for c in range(-8, 9):
            col = (196, 200, 192) if (r + c) % 2 else (120, 160, 158)
            xa0, xa1 = 648 + c * 80 * (1 + (y0 - vy) / 160), 648 + (c + 1) * 80 * (1 + (y0 - vy) / 160)
            xb0, xb1 = 648 + c * 80 * (1 + (y1 - vy) / 160), 648 + (c + 1) * 80 * (1 + (y1 - vy) / 160)
            t.poly([(xa0, y0), (xa1, y0), (xb1, y1), (xb0, y1)], col, 2)
    # dryer base at left with the door swung open
    t.rect((-200, 0, 420, 1320), (226, 228, 226), LW, 20)
    t.ell((-260, 260, 340, 1000), (20, 18, 22), LW)
    t.poly([(340, 380), (560, 260), (560, 1100), (340, 900)], (184, 190, 194)); t.ell((380, 380, 540, 980), (40, 46, 52), 3)
    # Nina's legs + sneakers at right
    for k, x in enumerate((900, 1110)):
        t.poly([(x - 60, -10), (x + 70, -10), (x + 60, 1180), (x - 50, 1180)], (50, 70, 110)); t.line([(x + 30, 0), (x + 20, 1170)], (36, 52, 86), 4)
        t.poly([(x - 120, 1170), (x + 80, 1160), (x + 100, 1290), (x - 140, 1300)], (230, 230, 226)); t.rect((x - 150, 1280, x + 110, 1320), (200, 60, 120), 3, 8)
        for s in range(3): t.line([(x - 70 + s * 30, 1190), (x - 50 + s * 30, 1220)], INK, 4)
    t.lit("ellipse", (200, 700, 1296, 1900), (30, 50, 50))
    return done_dark(t, 0.7, 80)
FLOORS = build_floor()

ROWP = []
def build_row():
    t = Toon(1296, 2304, (30, 50, 52)); t.vgrad((40, 70, 72), (20, 34, 36))
    t.rect((-10, 1500, 1306, 2304), (70, 96, 96))
    for k in range(10): t.line([(648 + (k - 4.5) * 40, 1500), (648 + (k - 4.5) * 400, 2304)], (56, 80, 80), 3)
    vx, vy = 900, 1100
    for i in range(6):  # dryers along the left wall receding toward the vanishing point
        f0 = 0.72 ** i; f1 = 0.72 ** (i + 1)
        xa, xb = vx + (-120 - vx) * f0, vx + (-120 - vx) * f1
        ha, hb = 1300 * f0, 1300 * f1
        t.poly([(xa, vy - ha * 0.8), (xb, vy - hb * 0.8), (xb, vy + hb * 0.55), (xa, vy + ha * 0.55)], (200, 204, 204), LW)
        t.line([(xa, vy - ha * 0.12), (xb, vy - hb * 0.12)], INK, 3)
        for (yy, hh) in ((-0.48, ha), (0.24, ha)):
            cx = (xa + xb) / 2; cy = vy + yy * (ha + hb) / 2; rr = (xb - xa) * 0.33
            t.ell((cx - rr * 1.15, cy - rr * 1.25, cx + rr * 1.15, cy + rr * 1.25), (170, 176, 180), 3)
            ROWP.append((cx, cy, max(10, int(rr * 0.95))))
    t.rect((vx + 40, 300, 1306, 1500), (50, 80, 84)); t.rect((vx + 90, 700, vx + 300, 1500), (24, 30, 34), 3)
    t.lit("ellipse", (0, 300, 1100, 1800), (16, 30, 30))
    return done_dark(t, 0.75, 80)
ROW = build_row()

def build_front():
    t = Toon(1296, 2304, (60, 66, 70))
    t.rect((0, 0, 1296, 2304), (70, 76, 80))
    GL = (14, 18, 34)
    for x0 in (90, 668):
        t.rect((x0, 200, x0 + 538, 2060), (150, 156, 160), LW)
        t.rect((x0 + 30, 230, x0 + 508, 2030), GL, 3)
    # street outside: faint streetlight + building
    t.rect((140, 1400, 1240, 2000), (20, 24, 38), 0); t.lit("ellipse", (880, 500, 1180, 800), (60, 50, 20))
    t.line([(1030, 650), (1030, 1700)], (30, 30, 40), 10)
    # push bars + chain + padlock
    for x in (300, 860): t.rect((x, 1180, x + 220, 1230), (190, 196, 200), LW, 12)
    for k in range(9):
        x = 500 + k * 38; y = 1205 + 30 * math.sin(k * 0.8)
        t.ell((x - 24, y - 16, x + 24, y + 16), None, 8, (120, 124, 128))
    t.rect((620, 1260, 700, 1350), (200, 170, 60), LW, 10); t.arc((630, 1220, 690, 1280), 180, 360, (150, 150, 156), 8)
    # neon sign, mirrored (seen from inside)
    sign = Image.new("RGB", (900, 200), (0, 0, 0)); d = ImageDraw.Draw(sign); f = ImageFont.truetype(K.FONT_B, 120)
    d.text((450, 100), "OPEN 24 HRS", font=f, fill=MAG, anchor="mm"); sign = sign.transpose(Image.FLIP_LEFT_RIGHT).resize((1800, 400))
    t.glow.paste(sign, (380, 600)); t.im.paste(Image.eval(sign, lambda v: min(255, v + 40)), (380, 600), sign.convert("L").point(lambda v: 255 if v > 30 else 0))
    t.rect((-10, 2060, 1306, 2304), (100, 130, 128))
    return t.done(50)
FRONT = build_front()
GLASS_M = np.zeros((2304, 1296), np.float32)
for _x0 in (90, 668): GLASS_M[230:2030, _x0 + 30:_x0 + 508] = 1.0
