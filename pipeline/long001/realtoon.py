"""'Realtoon' character style (owner reference, Dec 2026): realistic adult proportions, thin clean black outlines,
flat muted colors, big pale eyes with small dot pupils and dark tired rings, small realistic nose with nostrils,
colored lips, hair drawn as masses with strand lines, collarbones/neck lines, clothing folds.
Shadows are only painted by hand in natural places (under hair, under chin, clothing folds) - no automatic face shading.

person(st, pose, eyes, mouth, look, brows) -> (rgb, mask) sprite 1000 x 1400, waist-up; head center (500, 400)."""
import functools, math, numpy as np, cv2
from dataclasses import dataclass
from PIL import Image, ImageDraw
from toonkit import Toon, shade

INK = (22, 20, 22)
LINE, FINE = 3, 2

@dataclass(frozen=True)
class Look:
    female: bool = True
    skin: tuple = (214, 190, 172)
    hair: tuple = (34, 28, 30)
    hair_style: str = "bob"         # bob | long | messy | short | bun | bald_cap
    hair_streak: tuple = None
    iris: tuple = (110, 84, 64)
    lips: tuple = (168, 78, 80)
    top: tuple = (64, 82, 70)
    top_style: str = "jacket"       # jacket | tshirt | sweater | hoodie | coat
    top2: tuple = (196, 196, 190)   # shirt under jacket
    badge: bool = False
    age: int = 30                   # >55 adds wrinkles + gray brows
    mustache: tuple = None
    monster: bool = False           # the mimic: gray skin, black eyes, too-wide grin
    cap: tuple = None
    glasses: bool = False

class RT(Toon):
    """Toon + a soft hand-painted shadow layer (blurred, multiplied in at done())"""
    def __init__(self, w, h):
        super().__init__(w, h, sprite=True); self.sh = Image.new("L", (w * 2, h * 2), 0); self.shd = ImageDraw.Draw(self.sh)
    def shadow(self, pts, k=110):
        self.shd.polygon([(x * 2, y * 2) for x, y in pts], fill=k)
    def finish(self, blur=2.5):
        rgb, m = self.done(glow_k=30)
        s = np.array(self.sh.resize((self.w, self.h), Image.BILINEAR)).astype(np.float32) / 255
        s = cv2.GaussianBlur(s, (0, 0), blur) * m
        rgb = (rgb.astype(np.float32) * (1 - 0.34 * s)[..., None]).astype(np.uint8)
        return rgb, m

def _sk(c, k): return shade(c, k)

@functools.lru_cache(maxsize=160)
def person(st: Look, pose="idle", eyes="open", mouth="closed", look=(0.0, 0.0), brows="neutral"):
    """pose: idle | phone | hand_cheek | scared | flash ; eyes: open | wide | half | closed | down ;
    mouth: closed | open | talk | gasp | smile | grim ; brows: neutral | worried | angry | raised"""
    W_, H_ = 1000, 1400; t = RT(W_, H_); t.smooth = True; cx, cy = 500, 400
    X = lambda x: cx + x; Y = lambda y: cy + y; P = lambda pts: [(X(x), Y(y)) for x, y in pts]
    f = st.female; sk = st.skin; skd = _sk(sk, 0.8)
    sw = 205 if f else 245        # shoulder half-width
    # ---------------- back hair (behind body)
    if st.hair_style == "long":
        t.poly(P([(-150, -120), (-175, 120), (-190, 330), (-150, 420), (150, 420), (190, 330), (175, 120), (150, -120)]), st.hair, LINE, INK)
    # ---------------- torso / clothes
    tor = P([(-sw, 280), (-sw + 30, 236), (-70, 205), (70, 205), (sw - 30, 236), (sw, 280), (sw + 12, 520), (sw - 18, 1000), (-sw + 18, 1000), (-sw - 12, 520)])
    t.poly(tor, st.top, LINE, INK)
    if st.top_style in ("tshirt", "sweater", "hoodie"):
        t.arc((X(-78), Y(170), X(78), Y(262)), 10, 170, INK, FINE); t.arc((X(-70), Y(186), X(70), Y(250)), 10, 170, _sk(st.top, 0.7), FINE)  # crew neck seam
    if st.top_style in ("jacket", "coat"):
        t.smooth = False
        t.poly(P([(-62, 205), (0, 330), (62, 205)]), st.top2, FINE, INK)
        t.poly(P([(-80, 210), (-8, 360), (-60, 470), (-120, 250)]), _sk(st.top, 0.9), FINE, INK)
        t.poly(P([(80, 210), (8, 360), (60, 470), (120, 250)]), _sk(st.top, 0.9), FINE, INK)
        t.line(P([(0, 360), (0, 1000)]), INK, FINE)
        if st.badge:
            t.poly(P([(-150, 400), (-112, 392), (-108, 440), (-130, 462), (-152, 440)]), (190, 192, 196), FINE, INK)
        if st.top_style == "coat":
            for k in range(3): t.ell((X(-10), Y(560 + k * 110), X(10), Y(580 + k * 110)), (40, 32, 26), 1, INK)
        t.smooth = True
    # fold lines + soft fold shadows
    for s in (-1, 1):
        t.line(P([(s * (sw - 30), 300), (s * (sw - 10), 460), (s * (sw - 40), 640)]), INK, FINE)
        t.shadow(P([(s * (sw + 12), 520), (s * (sw - 20), 300), (s * (sw - 64), 520), (s * (sw - 70), 1000), (s * (sw - 18), 1000)]), 80)
    t.line(P([(-120, 620), (-40, 660)]), INK, 1); t.line(P([(60, 700), (140, 680)]), INK, 1)
    # ---------------- neck + collarbones
    nw = 44 if f else 60
    t.poly(P([(-nw, 110), (nw, 110), (nw + 8, 220), (0, 250), (-nw - 8, 220)]), sk, LINE, INK)
    if st.top_style in ("tshirt", "sweater", "hoodie"):
        t.poly(P([(-74, 196), (74, 196), (66, 228), (0, 246), (-66, 228)]), sk, 0)  # neckline skin
        for s in (-1, 1): t.line(P([(s * 14, 228), (s * 60, 216), (s * 90, 222)]), _sk(sk, 0.6), 1)  # collarbones
    t.line(P([(-nw + 10, 140), (-10, 214)]), _sk(sk, 0.7), 1); t.line(P([(nw - 10, 140), (10, 214)]), _sk(sk, 0.7), 1)  # neck tendons
    t.shadow(P([(-nw - 8, 150), (-30, 164), (0, 168), (30, 164), (nw + 8, 150), (nw + 8, 196), (0, 214), (-nw - 8, 196)]), 120)  # under-chin shadow
    # ---------------- head
    if f: head = [(-112, -130), (-118, -30), (-110, 40), (-92, 100), (-60, 140), (-22, 158), (0, 160), (22, 158), (60, 140), (92, 100), (110, 40), (118, -30), (112, -130), (70, -178), (0, -192), (-70, -178)]
    else: head = [(-120, -130), (-124, -30), (-120, 50), (-108, 106), (-78, 140), (-34, 160), (0, 162), (34, 160), (78, 140), (108, 106), (120, 50), (124, -30), (120, -130), (76, -178), (0, -194), (-76, -178)]
    for s in (-1, 1):  # ears
        t.poly(P([(s * 112, -36), (s * 136, -46), (s * 142, -10), (s * 132, 30), (s * 112, 40)]), sk, FINE, INK)
        t.arc((X(s * 118 - 10), Y(-30), X(s * 118 + 14), Y(20)), 90 if s > 0 else 270, 270 if s > 0 else 90, _sk(sk, 0.65), 1)
    t.poly(P(head), sk, LINE, INK)
    if not f:
        t.line(P([(-96, 104), (-60, 136)]), _sk(sk, 0.75), 1); t.line(P([(96, 104), (60, 136)]), _sk(sk, 0.75), 1)  # jaw angle
    # ---------------- eyes (the signature look)
    lx, ly = look
    for s in (-1, 1):
        ex, ey = s * 52, -6
        # dark tired ring / socket
        t.ell((X(ex - 44), Y(ey - 30), X(ex + 44), Y(ey + 36)), _sk(sk, 0.86), 0)
        t.arc((X(ex - 36), Y(ey - 4), X(ex + 36), Y(ey + 40)), 20, 160, _sk(sk, 0.62), 1)
        if st.monster and eyes != "closed":
            t.ell((X(ex - 40), Y(ey - 30), X(ex + 40), Y(ey + 30)), (8, 8, 10), FINE, INK); t.ell((X(ex - 18), Y(ey - 18), X(ex - 8), Y(ey - 8)), (220, 226, 230), 0); continue
        if eyes == "closed":
            t.arc((X(ex - 34), Y(ey - 18), X(ex + 34), Y(ey + 16)), 15, 165, INK, LINE); continue
        top = {"wide": -30, "half": -6, "down": -4}.get(eyes, -22); bot = 22 if eyes != "wide" else 26
        t.ell((X(ex - 36), Y(ey + top), X(ex + 36), Y(ey + bot)), (232, 230, 226), FINE, INK)
        px = ex + lx * 14 + (0 if eyes != "down" else 0); py = ey + (top + bot) / 2 + ly * 6 + (8 if eyes == "down" else 0)
        pr = 7 if eyes == "wide" else 9
        t.ell((X(px - pr), Y(py - pr), X(px + pr), Y(py + pr)), (16, 14, 16), 0)
        t.ell((X(px - 2), Y(py - 5), X(px + 3), Y(py)), (250, 250, 250), 0)
        if eyes in ("half", "down"):
            t.poly(P([(ex - 40, ey + top - 30), (ex + 40, ey + top - 30), (ex + 40, ey + top + 10), (ex - 40, ey + top + 10)]), _sk(sk, 0.86), 0)
            t.line(P([(ex - 37, ey + top + 9), (ex, ey + top + 4), (ex + 37, ey + top + 9)]), INK, LINE)
        else:
            t.arc((X(ex - 37), Y(ey + top - 2), X(ex + 37), Y(ey + bot + 4)), 190, 350, INK, LINE + 1)  # heavy upper lid
        if f: t.line(P([(ex + s * 34, ey + top + 10), (ex + s * 46, ey + top + 2)]), INK, FINE)
    # brows
    bw = 5 if f else 9; bc = (st.hair if st.age < 55 else (150, 148, 144))
    for s in (-1, 1):
        inner = {"worried": -60, "angry": -40, "raised": -72}.get(brows, -52); outer = {"worried": -46, "angry": -62, "raised": -66}.get(brows, -56)
        t.poly(P([(s * 16, inner), (s * 52, inner - 10 + (outer - inner) * 0.3), (s * 92, outer), (s * 90, outer + bw), (s * 52, inner - 10 + bw + (outer - inner) * 0.3), (s * 18, inner + bw)]), bc, 1, INK)
    # nose
    t.line(P([(-8, 0), (-14, 50)]), _sk(sk, 0.6), FINE)
    t.arc((X(-24), Y(46), X(24), Y(74)), 10, 170, INK, FINE)
    t.ell((X(-16), Y(56), X(-6), Y(64)), _sk(sk, 0.45), 0); t.ell((X(6), Y(56), X(16), Y(64)), _sk(sk, 0.45), 0)
    # mouth
    my = 104; lip = st.lips if f else _sk(sk, 0.72)
    if st.monster or mouth == "grin":
        gw = 104; sm_ = t.smooth; t.smooth = False
        top = P([(-gw, my - 24), (-gw * 0.5, my - 4), (0, my), (gw * 0.5, my - 4), (gw, my - 24)]); bot = P([(-gw, my - 24), (-gw * 0.7, my + 30), (0, my + 46), (gw * 0.7, my + 30), (gw, my - 24)])
        t.poly(top + bot[::-1][1:-1], (40, 10, 16), FINE, INK)
        def samp(path, k):
            p = np.array(path, np.float32); sg = np.sqrt(((p[1:] - p[:-1]) ** 2).sum(1)); cm = np.concatenate([[0], np.cumsum(sg)]); u = np.linspace(0, cm[-1], k)
            return np.stack([np.interp(u, cm, p[:, 0]), np.interp(u, cm, p[:, 1])], 1)
        Tp, Bt = samp(top, 15), samp(bot, 15)
        for i in range(14):
            for (E_, O_, d_) in ((Tp, Bt, 0.45), (Bt, Tp, 0.38)):
                a_, b_ = E_[i], E_[i + 1]; m_ = (a_ + b_) / 2; tip = m_ + ((O_[i] + O_[i + 1]) / 2 - m_) * d_
                t.poly([tuple(a_), tuple(b_), tuple(tip)], (230, 226, 210), 1, (60, 40, 40))
        t.smooth = sm_
    elif mouth in ("open", "talk", "gasp"):
        h_ = {"talk": 14, "open": 22, "gasp": 34}[mouth]; w_ = 30 if mouth != "gasp" else 24
        t.ell((X(-w_), Y(my - 8), X(w_), Y(my + h_)), (70, 30, 34), FINE, INK)
        t.poly(P([(-w_ + 6, my - 4), (w_ - 6, my - 4), (w_ - 10, my + 3), (-w_ + 10, my + 3)]), (226, 222, 214), 0)
        if f: t.arc((X(-w_ - 4), Y(my - 14), X(w_ + 4), Y(my + h_ + 8)), 20, 160, lip, 4)
    elif mouth == "smile":
        t.arc((X(-38), Y(my - 30), X(38), Y(my + 10)), 25, 155, INK, FINE)
        if f: t.poly(P([(-26, my + 6), (0, my + 12), (26, my + 6), (12, my + 14), (-12, my + 14)]), lip, 0)
    else:
        if f:
            t.poly(P([(-30, my), (-12, my - 8), (0, my - 5), (12, my - 8), (30, my), (14, my + 14), (0, my + 16), (-14, my + 14)]), lip, 1, INK)
            t.line(P([(-30, my), (0, my + 2), (30, my)]), _sk(lip, 0.55), FINE)
        else:
            t.line(P([(-32, my + (4 if mouth == "grim" else 0)), (0, my), (32, my + (4 if mouth == "grim" else 0))]), INK, FINE); t.line(P([(-14, my + 16), (14, my + 16)]), _sk(sk, 0.7), 1)
    if st.age >= 55:  # wrinkles
        for s in (-1, 1):
            t.line(P([(s * 26, 52), (s * 50, 96), (s * 44, 124)]), _sk(sk, 0.7), 1)
            t.line(P([(s * 92, -16), (s * 104, -8)]), _sk(sk, 0.7), 1); t.line(P([(s * 90, -4), (s * 102, 4)]), _sk(sk, 0.7), 1)
        for k in range(2): t.line(P([(-50, -98 - k * 14), (50, -98 - k * 14)]), _sk(sk, 0.78), 1)
    if st.mustache:
        t.poly(P([(-46, my - 10), (-20, my - 30), (0, my - 24), (20, my - 30), (46, my - 10), (24, my - 16), (0, my - 14), (-24, my - 16)]), st.mustache, 1, INK)
    # ---------------- hair (front)
    hc, hd = st.hair, _sk(st.hair, 0.6)
    if st.hair_style == "bob":
        front = [(-132, 90), (-140, -40), (-124, -150), (-70, -210), (10, -224), (90, -206), (136, -150), (146, -40), (138, 90), (112, 96), (114, -40), (100, -110), (60, -132), (20, -120), (-12, -140), (-52, -118), (-96, -112), (-110, -40), (-106, 96)]
        t.poly(P(front), hc, LINE, INK)
        for k in range(7): t.line(P([(-100 + k * 32, -190 + abs(k - 3) * 6), (-112 + k * 38, -120 + (k % 2) * 10)]), hd, 1)
        for s in (-1, 1): t.line(P([(s * 124, -60), (s * 130, 20), (s * 122, 80)]), hd, 1)
        if st.hair_streak: t.poly(P([(-40, -206), (-10, -214), (-36, -128), (-70, -116), (-62, -170)]), st.hair_streak, 1, INK)
        t.shadow(P([(-104, -112), (104, -112), (100, -94), (0, -88), (-100, -94)]), 90)
    elif st.hair_style == "long":
        cap = [(-126, -40), (-132, -130), (-96, -196), (-30, -222), (40, -220), (100, -192), (134, -130), (128, -40), (110, -100), (70, -136), (20, -120), (-8, -150), (-40, -118), (-84, -128), (-112, -96)]
        t.poly(P(cap), hc, LINE, INK)
        for s_ in (-1, 1):
            curtain = [(s_ * 108, -110), (s_ * 140, -40), (s_ * 150, 120), (s_ * 160, 300), (s_ * 120, 312), (s_ * 112, 160), (s_ * 104, 40), (s_ * 96, -60)]
            t.poly(P(curtain), hc, LINE, INK)
            for k in range(3): t.line(P([(s_ * (112 + k * 12), -60 + k * 20), (s_ * (124 + k * 10), 120), (s_ * (126 + k * 10), 290)]), hd, 1)
        for k in range(6): t.line(P([(-90 + k * 36, -200 + abs(k - 2.5) * 8), (-96 + k * 40, -130)]), hd, 1)
        t.shadow(P([(-100, -112), (100, -112), (96, -96), (0, -104), (-96, -96)]), 80)
    elif st.hair_style == "messy":
        front = [(-120, -20), (-134, -110), (-100, -190), (-30, -226), (50, -222), (120, -186), (140, -100), (124, -20), (112, -80), (84, -100), (60, -70), (40, -110), (6, -80), (-20, -118), (-52, -80), (-80, -110), (-104, -70)]
        t.poly(P(front), hc, LINE, INK)
        for k in range(8): t.line(P([(-110 + k * 30, -200 + abs(k - 4) * 8), (-104 + k * 30, -120)]), hd, 1)
        t.shadow(P([(-110, -100), (120, -100), (110, -60), (-110, -60)]), 110)
    elif st.hair_style in ("short", "bald_cap"):
        if st.cap:
            for s in (-1, 1): t.poly(P([(s * 112, -100), (s * 124, -30), (s * 112, 20), (s * 104, -40)]), hc, 1, INK)
            t.poly(P([(-126, -96), (-116, -180), (-50, -226), (50, -226), (116, -180), (126, -96)]), st.cap, LINE, INK)
            t.poly(P([(-132, -104), (132, -104), (156, -74), (-156, -74)]), _sk(st.cap, 0.7), LINE, INK)
            t.shadow(P([(-120, -74), (120, -74), (110, -30), (-110, -30)]), 150)
        else:
            t.poly(P([(-118, -40), (-126, -120), (-90, -190), (0, -214), (90, -190), (126, -120), (118, -40), (108, -110), (60, -140), (0, -130), (-60, -140), (-108, -110)]), hc, LINE, INK)
    # ---------------- arms / hands by pose
    def hand(x, y, s=1, size=1.0, curl=0.0):
        """palm + four fingers + thumb, fingers pointing up (toward the face); s = side (thumb toward the body center)"""
        r = 30 * size
        palm = [(x - r, y), (x + r, y), (x + r * 1.05, y + r * 1.5), (x + r * 0.6, y + r * 2.1), (x - r * 0.6, y + r * 2.1), (x - r * 1.05, y + r * 1.5)]
        for k in range(4):
            fx = x - r * 0.78 + k * r * 0.52; L = r * (1.25 if k in (1, 2) else 1.05) * (1 - 0.45 * curl)
            t.line([(fx, y + r * 0.3), (fx + s * 2, y - L)], INK, int(r * 0.5) + 4); t.line([(fx, y + r * 0.3), (fx + s * 2, y - L)], sk, int(r * 0.5))
        t.poly(palm, sk, FINE, INK)
        tx0 = x - s * r * 0.95
        t.line([(tx0, y + r * 1.3), (tx0 - s * r * 0.55, y + r * 0.4), (tx0 - s * r * 0.5, y - r * 0.15)], INK, int(r * 0.55) + 4)
        t.line([(tx0, y + r * 1.3), (tx0 - s * r * 0.55, y + r * 0.4), (tx0 - s * r * 0.5, y - r * 0.15)], sk, int(r * 0.55))
        for k in range(3): t.line([(x - r * 0.52 + k * r * 0.52, y + r * 0.3), (x - r * 0.5 + k * r * 0.52, y + r * 0.8)], _sk(sk, 0.7), 1)
    if pose == "phone":
        t.poly(P([(sw - 10, 300), (sw + 50, 560), (sw - 10, 640), (130, 120), (170, 60), (sw - 30, 250)]), st.top, LINE, INK)
        hand(X(160), Y(30), -1, 1.0, 0.5)
        t.poly(P([(112, -40), (146, -48), (150, 30), (118, 40)]), (30, 30, 34), FINE, INK)
    elif pose == "hand_cheek":
        t.poly(P([(-sw + 10, 300), (-sw - 40, 600), (-sw + 60, 660), (-110, 200), (-70, 140), (-sw + 40, 260)]), st.top, LINE, INK)
        hand(X(-86), Y(150), 1, 1.05, 0.2)
    elif pose == "scared":
        for s in (-1, 1):
            t.poly(P([(s * (sw - 10), 300), (s * (sw + 40), 560), (s * (sw - 50), 600), (s * 90, 220), (s * 120, 160), (s * (sw - 30), 250)]), st.top, LINE, INK)
            hand(X(s * 112), Y(190), -s, 1.0)
    elif pose == "flash":
        t.poly(P([(sw - 10, 300), (sw + 70, 520), (sw + 160, 600), (sw + 140, 660), (sw + 20, 600), (sw - 30, 420)]), st.top, LINE, INK)
        t.poly(P([(sw + 120, 560), (sw + 260, 520), (sw + 272, 566), (sw + 132, 606)]), (50, 50, 54), FINE, INK)
        t.ell((X(sw + 250), Y(506), X(sw + 296), Y(580)), (236, 230, 196), FINE, INK)
        hand(X(sw + 140), Y(590), 1, 1.0)
    return t.finish()
