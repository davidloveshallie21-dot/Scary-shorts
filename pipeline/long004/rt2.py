"""Realtoon v2: curved, defined 2D characters (owner references): every outline is a Catmull-Rom spline through hand-placed
points, thin even ink lines, flat colors plus crisp hand-placed cel shadows (light from upper left), big pale eyes with dark
rings, shaped nose/lips, neck tendons + collarbones, clothing folds, smooth hand silhouettes.
Drawn at 3x and downsampled for clean anti-aliased lines."""
import functools, math, numpy as np, cv2
from PIL import Image, ImageDraw

SS = 3
INK = (24, 22, 24, 255)

def spline(pts, closed=True, n=10):
    """Catmull-Rom through pts (corner = repeat a point)"""
    p = [np.array(q, float) for q in pts]
    if len(p) < 3: return [tuple(q) for q in p]
    out = []; N = len(p); rng = range(N) if closed else range(N - 1)
    for i in rng:
        p0 = p[(i - 1) % N] if (closed or i > 0) else p[0]; p1 = p[i]; p2 = p[(i + 1) % N]
        p3 = p[(i + 2) % N] if (closed or i + 2 < N) else p[-1]
        for k in range(n):
            u = k / n; u2, u3 = u * u, u * u * u
            q = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)
            out.append((q[0], q[1]))
    if not closed: out.append(tuple(p[-1]))
    return out

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def _s(self, pts): return [(x * SS, y * SS) for x, y in pts]
    def shape(self, pts, fill, lw=2.2, closed=True, smooth=True, line=INK):
        q = self._s(spline(pts, closed) if smooth else pts)
        if fill is not None: self.d.polygon(q, fill=tuple(fill) + ((255,) if len(fill) == 3 else ()))
        if lw: self.d.line(q + ([q[0]] if closed else []), fill=line, width=max(1, int(lw * SS)), joint="curve")
    def stroke(self, pts, lw=1.6, col=INK, smooth=True):
        q = self._s(spline(pts, False) if smooth and len(pts) > 2 else pts)
        self.d.line(q, fill=tuple(col) + ((255,) if len(col) == 3 else ()), width=max(1, int(lw * SS)), joint="curve")
    def ell(self, b, fill, lw=0, line=INK):
        self.d.ellipse(tuple(v * SS for v in b), fill=tuple(fill) + ((255,) if len(fill) == 3 else ()) if fill is not None else None, outline=line if lw else None, width=int(lw * SS))
    def done(self):
        im = self.im.resize((self.w, self.h), Image.LANCZOS); a = np.array(im)
        return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255

def sh(c, k=0.8): return tuple(int(v * k) for v in c[:3])

# ---------------------------------------------------------------- the character
@functools.lru_cache(maxsize=96)
def ines(eyes="open", mouth="closed", look=(0.0, 0.0), pose="idle", copy=False):
    """Ines, 44, night guard. Waist-up, facing a little to screen-left, light from upper left. 1000 x 1300; head center ~(495, 370)."""
    c = Canvas(1000, 1300)
    SK = (150, 158, 160) if copy else (204, 170, 142); SKS = sh(SK, 0.8); SKD = sh(SK, 0.62)
    HR, HRS = (30, 27, 32), (52, 48, 58); STREAK = (176, 176, 184)
    JK, JKS = (60, 78, 66), (44, 58, 49); SHIRT = (196, 196, 190)
    # ---- back hair (behind neck)
    c.shape([(392, 300), (376, 420), (392, 520), (440, 560), (560, 560), (612, 516), (626, 420), (612, 300)], HR, 0)
    # ---- torso / jacket
    body = [(432, 560), (380, 592), (318, 630), (290, 690), (280, 820), (276, 1000), (270, 1300), (730, 1300), (724, 1000), (720, 820), (710, 690), (680, 632), (612, 594), (562, 562)]
    c.shape(body, JK)
    # cel shadow on the right side of the torso + under the arms
    c.shape([(620, 600), (680, 634), (708, 690), (718, 820), (722, 1000), (728, 1300), (664, 1300), (656, 1000), (648, 820), (640, 700)], JKS, 0)
    c.shape([(280, 900), (326, 960), (332, 1300), (270, 1300), (276, 1000)], JKS, 0)
    # sleeves seams (arms hang at the sides)
    c.stroke([(330, 690), (340, 860), (334, 1060), (330, 1300)], 1.8)
    c.stroke([(670, 690), (660, 860), (666, 1060), (670, 1300)], 1.8)
    # folds
    for pts in ([(300, 760), (318, 820), (312, 880)], [(700, 760), (684, 812), (692, 880)], [(330, 980), (360, 1040)], [(640, 1000), (610, 1060)], [(420, 1100), (470, 1140)]):
        c.stroke(pts, 1.3)
    # shirt + lapels
    c.shape([(446, 566), (494, 690), (548, 566)], SHIRT, 1.8, smooth=False)
    c.shape([(438, 564), (490, 700), (470, 760), (420, 660), (398, 652), (410, 600)], sh(JK, 0.92), 2, smooth=False)
    c.shape([(556, 564), (504, 700), (524, 760), (574, 660), (596, 652), (584, 600)], JKS, 2, smooth=False)
    c.stroke([(496, 700), (498, 1300)], 1.6)
    # badge + radio
    c.shape([(380, 770), (414, 764), (418, 806), (400, 824), (378, 806)], (186, 188, 194), 1.6, smooth=False)
    c.shape([(604, 664), (636, 662), (640, 742), (606, 744)], (36, 36, 40), 1.6, smooth=False); c.stroke([(628, 664), (632, 618)], 3, (36, 36, 40))
    # ---- neck
    c.shape([(450, 470), (446, 540), (436, 580), (494, 610), (556, 580), (546, 540), (544, 470)], SK)
    c.shape([(450, 500), (494, 540), (544, 490), (546, 545), (494, 566), (447, 545)], SKS, 0)  # shadow under jaw
    c.stroke([(462, 540), (480, 590)], 1.2, SKD); c.stroke([(530, 540), (512, 590)], 1.2, SKD)
    # ---- head
    face = [(402, 262), (388, 320), (390, 392), (402, 446), (430, 492), (466, 520), (492, 527), (520, 518), (556, 488), (586, 444), (600, 390), (602, 322), (592, 262), (556, 214), (498, 198), (440, 212)]
    # ear (screen-right side shows)
    c.shape([(598, 352), (622, 340), (634, 372), (628, 414), (606, 430), (598, 410)], SK, 2)
    c.stroke([(610, 360), (622, 376), (614, 404)], 1.3, SKD)
    c.shape(face, SK, 2.4)
    # crisp cel shadow: right side of face (cheekbone line), under hair
    c.shape([(574, 300), (596, 324), (600, 390), (586, 444), (556, 488), (526, 514), (548, 470), (566, 420), (570, 372), (562, 330)], SKS, 0)
    # ---- eyes
    lx, ly = look
    for (ex, ey, w, far) in ((446, 372, 54, True), (538, 370, 62, False)):
        # dark ring (tired eyes)
        c.shape([(ex - w * 0.62, ey - 6), (ex - w * 0.3, ey - 30), (ex + w * 0.3, ey - 30), (ex + w * 0.66, ey - 4), (ex + w * 0.5, ey + 30), (ex, ey + 40), (ex - w * 0.5, ey + 30)], SKS if not copy else sh(SK, 0.7), 0)
        c.stroke([(ex - w * 0.42, ey + 30), (ex, ey + 38), (ex + w * 0.42, ey + 30)], 1.0, SKD)
        if copy and eyes != "closed":
            c.shape([(ex - w / 2, ey), (ex, ey - 26), (ex + w / 2, ey), (ex, ey + 26)], (8, 8, 10), 2); c.ell((ex - 14, ey - 12, ex - 4, ey - 2), (220, 226, 230)); continue
        if eyes == "closed":
            c.stroke([(ex - w / 2, ey + 2), (ex, ey + 10), (ex + w / 2, ey + 2)], 2.6); continue
        top = {"wide": -26, "half": -6, "down": -4}.get(eyes, -20); bot = 18 if eyes != "wide" else 22
        alm = [(ex - w / 2, ey + 2), (ex - w * 0.2, ey + top), (ex + w * 0.22, ey + top - 1), (ex + w / 2, ey), (ex + w * 0.18, ey + bot), (ex - w * 0.2, ey + bot)]
        c.shape(alm, (230, 228, 224), 1.4)
        px = ex + lx * w * 0.22 - (3 if far else 0); py = ey + (top + bot) / 2 + 1 + ly * 5 + (6 if eyes == "down" else 0)
        pr = 5.5 if eyes == "wide" else 7
        c.ell((px - pr, py - pr, px + pr, py + pr), (14, 12, 14)); c.ell((px - 3.5, py - 4.5, px, py - 1), (250, 250, 250))
        c.stroke([(ex - w / 2 - 2, ey + 3), (ex - w * 0.2, ey + top - 1), (ex + w * 0.22, ey + top - 2), (ex + w / 2 + 3, ey - 1)], 3.4)  # heavy upper lid
        c.stroke([(ex + w / 2 - 2, ey - 1), (ex + w / 2 + 10, ey - 8)], 2.0)  # lash flick
        c.stroke([(ex - w * 0.36, ey + top - 10), (ex + w * 0.04, ey + top - 15), (ex + w * 0.4, ey + top - 10)], 1.1, SKD)  # crease
    # brows (thin, shaped)
    for (bx, w, far) in ((446, 58, True), (538, 66, False)):
        worried = eyes == "wide" or mouth in ("gasp",)
        yin = 326 if not worried else 318; yout = 330 if not worried else 334
        c.shape([(bx - w / 2, yout), (bx - w * 0.1, 316), (bx + w / 2, yin if bx > 490 else yout), (bx + w * 0.1, 322)] if bx > 490 else [(bx - w / 2, yout), (bx - w * 0.1, 318), (bx + w / 2, yin), (bx + w * 0.1, 324)], HR, 1.0)
    # nose: bridge on the far side, tip, nostril wings, small cast shadow
    c.stroke([(474, 372), (468, 406), (462, 430)], 1.4, SKD)
    c.shape([(466, 446), (480, 452), (498, 448), (504, 438), (494, 434)], SKS, 0)
    c.stroke([(456, 438), (452, 448), (462, 454), (476, 450)], 1.8)
    c.stroke([(492, 452), (502, 446), (500, 436)], 1.6)
    c.ell((466, 444, 474, 450), SKD); c.ell((486, 445, 494, 450), SKD)
    # mouth
    LIP, LIPS = ((150, 156, 158), (110, 116, 118)) if copy else ((166, 84, 86), (132, 62, 66))
    my = 482
    if copy or mouth == "grin":
        top = [(422, my - 22), (450, my - 2), (484, my + 2), (520, my - 4), (552, my - 26)]; bot = [(422, my - 22), (446, my + 26), (486, my + 40), (526, my + 24), (552, my - 26)]
        c.shape(top + bot[::-1][1:-1], (40, 10, 16), 2, smooth=True)
        T, B = spline(top, False, 6), spline(bot, False, 6)
        for i in range(0, len(T) - 1):
            j = min(i, len(B) - 2)
            for (E, O, d) in ((T, B, 0.45), (B, T, 0.36)):
                a, b = np.array(E[min(i, len(E) - 2)]), np.array(E[min(i + 1, len(E) - 1)]); o = np.array(O[min(i, len(O) - 1)])
                m = (a + b) / 2; tip = m + (o - m) * d
                c.shape([tuple(a), tuple(b), tuple(tip)], (230, 226, 210), 0.8, smooth=False)
    elif mouth in ("open", "talk", "gasp"):
        h = {"talk": 12, "open": 20, "gasp": 32}[mouth]; w = 22 if mouth == "gasp" else 28
        c.shape([(484 - w, my), (484, my - 6), (484 + w, my), (484 + w * 0.6, my + h), (484, my + h + 4), (484 - w * 0.6, my + h)], (74, 30, 36), 2)
        c.shape([(484 - w + 6, my + 1), (484, my - 3), (484 + w - 6, my + 1), (484, my + 5)], (226, 222, 214), 0)
        c.stroke([(484 - w - 4, my - 2), (484 - w * 0.3, my - 10), (484, my - 8), (484 + w * 0.3, my - 10), (484 + w + 4, my - 2)], 3.0, LIPS)
        c.stroke([(484 - w * 0.7, my + h + 4), (484, my + h + 9), (484 + w * 0.7, my + h + 4)], 3.4, LIP)
    elif mouth == "smile":
        c.stroke([(452, my - 6), (484, my + 6), (518, my - 8)], 2.0); c.shape([(462, my + 2), (484, my + 12), (508, my + 2), (484, my + 18)], LIP, 0)
    else:
        c.shape([(454, my), (470, my - 9), (482, my - 5), (494, my - 9), (514, my - 1), (484, my + 2)], LIPS, 1.2)
        c.shape([(456, my + 1), (484, my + 3), (512, my), (500, my + 14), (484, my + 18), (466, my + 14)], LIP, 1.2)
        c.stroke([(452, my), (484, my + 3), (516, my - 1)], 1.8)
        c.ell((476, my + 6, 488, my + 10), (200, 130, 132))
    c.shape([(472, my + 26), (484, my + 30), (496, my + 26), (484, my + 34)], SKS, 0)  # under-lip shadow
    # ---- hair (front): bob, side part, bangs sweeping to screen-right, locks to the jaw
    front = [(384, 528), (366, 440), (366, 330), (390, 250), (444, 200), (502, 184), (564, 196), (614, 236), (638, 310), (642, 410), (636, 490), (616, 540), (596, 530),
             (604, 480), (606, 400), (600, 320), (580, 276), (556, 300), (520, 290), (494, 304), (466, 296), (436, 312), (418, 380), (414, 470), (414, 524)]
    c.shape(front, HR, 2.4)
    for pts in ([(446, 212), (406, 270), (392, 360), (396, 470), (404, 520)], [(526, 196), (576, 236), (612, 320), (622, 430), (612, 520)], [(484, 196), (470, 240), (460, 290)], [(548, 206), (532, 252), (522, 290)], [(380, 330), (384, 440), (392, 520)]):
        c.stroke(pts, 1.2, HRS)
    c.shape([(470, 196), (500, 190), (478, 240), (452, 290), (444, 270), (456, 230)], STREAK, 1.2)  # silver streak
    c.shape([(424, 318), (446, 302), (470, 300), (496, 308), (524, 296), (556, 306), (590, 290), (598, 322), (560, 318), (520, 312), (480, 318), (446, 328)], SKS, 0)  # hair shadow on forehead
    # ---- arms / hands by pose
    def hand(cx, cy, s=1.0, rot=0.0, side=1):
        """smooth hand: one silhouette with slim tapered fingers (small notches between them), thumb to the side"""
        pts = [(-22, 46), (-26, 6), (-24, -22),
               (-25, -58), (-20, -66), (-14, -60), (-12, -28),
               (-9, -68), (-3, -76), (3, -68), (2, -30),
               (5, -66), (11, -72), (16, -64), (13, -28),
               (16, -52), (21, -56), (25, -49), (22, -14),
               (30, -12), (40, -30), (46, -26), (38, 4), (24, 36), (8, 50)]
        a = math.radians(rot); T = lambda x, y: (cx + side * (x * math.cos(a) - y * math.sin(a)) * s, cy + (x * math.sin(a) + y * math.cos(a)) * s)
        c.shape([T(x, y) for x, y in pts], SK, 1.8, smooth=True)
        c.stroke([T(-14, 14), T(4, 22), T(20, 12)], 0.9, SKD)
    if pose == "phone":
        c.shape([(680, 640), (716, 720), (712, 820), (660, 760), (620, 560), (600, 480), (640, 456), (664, 560)], JK, 2.2)
        hand(626, 440, 1.25, -14, 1)
        c.shape([(584, 336), (612, 330), (628, 430), (600, 436)], (34, 34, 38), 1.8, smooth=False)
    elif pose == "scared":
        for side, x0 in ((-1, 330), (1, 670)):
            c.shape([(x0, 690), (x0 + side * 30, 840), (x0 - side * 20, 860), (x0 - side * 110, 650), (x0 - side * 128, 560), (x0 - side * 84, 548), (x0 - side * 60, 620)], JK, 2.2)
            hand(x0 - side * 104, 520, 1.1, side * 8, -side)
    elif pose == "flash":
        c.shape([(670, 690), (730, 800), (820, 860), (810, 910), (720, 880), (664, 800)], JK, 2.2)
        c.shape([(800, 858), (930, 830), (938, 872), (808, 900)], (50, 50, 54), 1.8, smooth=False); c.ell((910, 818, 954, 886), (236, 230, 196), 1.8)
        hand(820, 880, 0.95, -80, 1)
    return c.done()
