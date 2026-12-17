"""Realtoon v3: curved, defined characters with gender-specific bodies and faces.
person(P, eyes, mouth, look, pose) -> (rgb, mask), canvas 1000 x 1500, head center ~(495, 370), hips at the bottom.
Light comes from the upper left: crisp hand-placed cel shadows on the right side of faces/bodies, under hair, jaw, chest."""
import functools, math, numpy as np
from dataclasses import dataclass
from rt2 import Canvas, spline, sh, INK

@dataclass(frozen=True)
class P:
    sex: str = "F"                 # F | M
    skin: tuple = (204, 170, 142)
    hair: tuple = (30, 27, 32)
    hair_style: str = "bob"        # bob | long | short | messy | cap
    streak: tuple = None
    cap: tuple = None
    top: tuple = (60, 78, 66)
    top_style: str = "jacket"      # jacket | coat | tshirt | sweater
    inner: tuple = (196, 196, 190)
    lips: tuple = (166, 84, 86)
    age: int = 30
    mustache: tuple = None
    stubble: bool = False
    badge: bool = False
    radio: bool = False
    monster: bool = False

def _hand(c, SK, SKD, cx, cy, s=1.0, rot=0.0, side=1):
    pts = [(-22, 46), (-26, 6), (-24, -22), (-25, -58), (-20, -66), (-14, -60), (-12, -28), (-9, -68), (-3, -76), (3, -68), (2, -30),
           (5, -66), (11, -72), (16, -64), (13, -28), (16, -52), (21, -56), (25, -49), (22, -14), (30, -12), (40, -30), (46, -26), (38, 4), (24, 36), (8, 50)]
    a = math.radians(rot); T = lambda x, y: (cx + side * (x * math.cos(a) - y * math.sin(a)) * s, cy + (x * math.sin(a) + y * math.cos(a)) * s)
    c.shape([T(x, y) for x, y in pts], SK, 1.8)
    c.stroke([T(-14, 14), T(4, 22), T(20, 12)], 0.9, SKD)

@functools.lru_cache(maxsize=160)
def person(p: P, eyes="open", mouth="closed", look=(0.0, 0.0), pose="idle"):
    c = Canvas(1000, 1500); F = p.sex == "F"
    SK = (150, 158, 160) if p.monster else p.skin; SKS = sh(SK, 0.8); SKD = sh(SK, 0.6)
    HR = p.hair; HRS = tuple(min(255, int(v * 1.6) + 12) for v in HR) if sum(HR) < 150 else sh(HR, 0.75)
    TP, TPS = p.top, sh(p.top, 0.74)
    # ================= body proportions by sex (relative to the center line)
    cx = 495
    if F:
        B = dict(nk=44, sho=150, dlt=172, pit=126, chest=132, waist=104, hip=166, wrist_o=216, wrist_i=176, neck_y=560, hem=1160)
    else:
        B = dict(nk=62, sho=210, dlt=240, pit=176, chest=190, waist=164, hip=170, wrist_o=254, wrist_i=200, neck_y=566, hem=1170)
    nk, sho, neck_y = B["nk"], B["sho"], B["neck_y"]
    sho_ = sho; arm_out = B["dlt"]
    # back hair
    if p.hair_style == "bob": c.shape([(392, 300), (376, 420), (392, 520), (440, 560), (560, 560), (612, 516), (626, 420), (612, 300)], HR, 0)
    if p.hair_style == "long": c.shape([(380, 300), (356, 460), (352, 700), (400, 760), (590, 760), (640, 700), (636, 460), (612, 300)], HR, 2.2)
    # ================= legs / pants (below the top)
    PANTS = (46, 50, 62) if p.top_style != "coat" else (64, 60, 54); PS = sh(PANTS, 0.75)
    hip = B["hip"]
    c.shape([(cx - B["waist"] - 6, B["hem"] - 60), (cx - hip, 1250), (cx - hip + 6, 1500), (cx - 14, 1500), (cx, 1350), (cx + 14, 1500), (cx + hip - 6, 1500), (cx + hip, 1250), (cx + B["waist"] + 6, B["hem"] - 60)], PANTS, 2.4)
    c.shape([(cx + hip * 0.5, B["hem"]), (cx + hip, 1250), (cx + hip - 6, 1500), (cx + hip * 0.55, 1500)], PS, 0)
    c.stroke([(cx - hip * 0.5, 1260), (cx - hip * 0.4, 1420)], 1.2); c.stroke([(cx + hip * 0.5, 1260), (cx + hip * 0.42, 1420)], 1.2)
    # ================= torso (top), with waist definition
    w, ch = B["waist"], B["chest"]
    tor = [(cx - nk - 6, neck_y), (cx - sho + 26, neck_y + 30), (cx - sho, neck_y + 70), (cx - ch, 760), (cx - ch + 2, 880), (cx - w, 1030), (cx - w - 14, B["hem"]),
           (cx + w + 14, B["hem"]), (cx + w, 1030), (cx + ch - 2, 880), (cx + ch, 760), (cx + sho, neck_y + 70), (cx + sho - 26, neck_y + 30), (cx + nk + 6, neck_y)]
    c.shape(tor, TP, 2.4)
    c.shape([(cx + ch * 0.55, 700), (cx + ch, 760), (cx + ch - 2, 880), (cx + w, 1030), (cx + w + 14, B["hem"]), (cx + w * 0.6, B["hem"]), (cx + w * 0.55, 1030), (cx + ch * 0.6, 880)], TPS, 0)
    if F:  # bust: two soft under-curves + small crisp crescents beneath (clothed)
        for sg in (-1, 1):
            c.stroke([(cx + sg * 116, 790), (cx + sg * 108, 860), (cx + sg * 70, 890), (cx + sg * 28, 878)], 1.5)
            c.shape([(cx + sg * 112, 856), (cx + sg * 72, 890), (cx + sg * 30, 880), (cx + sg * 64, 906), (cx + sg * 104, 890)], TPS, 0)
        for sg in (-1, 1): c.stroke([(cx + sg * (w + 2), 1000), (cx + sg * (w - 26), 1040)], 1.1)  # waist pull
    else:  # pecs: short curves + small shadows, flat wide chest
        for sg in (-1, 1):
            c.stroke([(cx + sg * 160, 760), (cx + sg * 130, 836), (cx + sg * 60, 852), (cx + sg * 10, 838)], 1.4)
            c.shape([(cx + sg * 150, 822), (cx + sg * 64, 852), (cx + sg * 14, 840), (cx + sg * 60, 866), (cx + sg * 140, 850)], TPS, 0)
    c.stroke([(cx - w - 12, B["hem"] - 8), (cx + w + 12, B["hem"] - 8)], 1.0, sh(TP, 0.6))
    # clothing details
    if p.top_style in ("jacket", "coat"):
        c.shape([(cx - nk + 2, neck_y + 4), (cx, neck_y + 130), (cx + nk - 2, neck_y + 4)], p.inner, 1.8, smooth=False)
        c.shape([(cx - nk - 12, neck_y + 2), (cx - 4, neck_y + 140), (cx - 24, neck_y + 200), (cx - nk - 70, neck_y + 96), (cx - nk - 92, neck_y + 88), (cx - nk - 80, neck_y + 36)], sh(TP, 0.92), 2, smooth=False)
        c.shape([(cx + nk + 12, neck_y + 2), (cx + 4, neck_y + 140), (cx + 24, neck_y + 200), (cx + nk + 70, neck_y + 96), (cx + nk + 92, neck_y + 88), (cx + nk + 80, neck_y + 36)], TPS, 2, smooth=False)
        c.stroke([(cx, neck_y + 140), (cx + 2, B["hem"])], 1.6)
        if p.top_style == "coat":
            for k in range(3): c.ell((cx - 9, 820 + k * 110, cx + 9, 838 + k * 110), (40, 32, 26), 1.2)
        if p.badge: c.shape([(cx - 112, 740), (cx - 80, 734), (cx - 76, 774), (cx - 94, 790), (cx - 114, 774)], (186, 188, 194), 1.6, smooth=False)
        if p.radio:
            c.shape([(cx + 90, 650), (cx + 120, 648), (cx + 124, 724), (cx + 92, 726)], (36, 36, 40), 1.6, smooth=False); c.stroke([(cx + 112, 650), (cx + 116, 610)], 3, (36, 36, 40))
    else:
        c.shape([(cx - nk - 18, neck_y - 2), (cx, neck_y + 40), (cx + nk + 18, neck_y - 2), (cx + nk + 26, neck_y + 8), (cx, neck_y + 54), (cx - nk - 26, neck_y + 8)], sh(TP, 0.85), 1.8)
    # ================= neck, collarbones
    c.shape([(cx - nk + 4, 470), (cx - nk, 540), (cx - nk - 8, neck_y + 10), (cx, neck_y + 40), (cx + nk + 8, neck_y + 10), (cx + nk, 540), (cx + nk - 4, 470)], SK)
    c.shape([(cx - nk + 4, 498), (cx, 540), (cx + nk - 2, 488), (cx + nk, 548), (cx, 568), (cx - nk + 2, 548)], SKS, 0)
    c.stroke([(cx - nk + 14, 540), (cx - 12, neck_y + 24)], 1.2, SKD); c.stroke([(cx + nk - 14, 540), (cx + 12, neck_y + 24)], 1.2, SKD)
    if not F: c.stroke([(cx - 6, 520), (cx + 2, 540), (cx + 8, 520)], 1.2, SKD)
    if p.top_style in ("tshirt", "sweater"):
        for sg in (-1, 1): c.stroke([(cx + sg * 14, neck_y + 30), (cx + sg * 50, neck_y + 22), (cx + sg * 80, neck_y + 28)], 1.1, SKD)
    # ================= arms: rounded shoulder cap, hang slightly out from the waist (gap shows the waist)
    def arm(sg, lift=False):
        if lift: return
        d, pit = B["dlt"], B["pit"]; wo, wi = B["wrist_o"], B["wrist_i"]
        pts = [(cx + sg * (sho - 30), neck_y + 34), (cx + sg * (sho + 2), neck_y + 52), (cx + sg * (d - 4), neck_y + 84), (cx + sg * d, neck_y + 130), (cx + sg * (d + 4), 800), (cx + sg * (wo - 2), 960),
               (cx + sg * wo, 1110), (cx + sg * wi, 1116), (cx + sg * (wi - 8), 960), (cx + sg * (pit + 4), 800), (cx + sg * pit, 700)]
        c.shape(pts, TP, 2.4)
        c.stroke([(cx + sg * (sho - 20), neck_y + 40), (cx + sg * (d - 20), neck_y + 70), (cx + sg * (d - 28), neck_y + 130)], 1.2, sh(TP, 0.6))  # shoulder seam
        c.stroke([(cx + sg * (wo - 2), 950), (cx + sg * (wo - 24), 968), (cx + sg * (wo - 40), 962)], 1.2)  # elbow crease
        if sg > 0: c.shape([(cx + d, neck_y + 120), (cx + d + 4, 800), (cx + wo - 2, 960), (cx + wo, 1110), (cx + wo - 16, 1112), (cx + wo - 20, 960), (cx + d - 16, 800), (cx + d - 18, neck_y + 120)], TPS, 0)
        c.shape([(cx + sg * (wo + 2), 1096), (cx + sg * (wi - 2), 1100), (cx + sg * (wi - 2), 1126), (cx + sg * (wo + 2), 1122)], sh(TP, 0.85), 1.6, smooth=False)
        _hand(c, SK, SKD, cx + sg * (wo + wi) / 2, 1172, 0.92 if F else 1.08, 180 + sg * 4, -sg)
    lift_r = pose in ("phone", "scared", "flash"); lift_l = pose == "scared"
    arm(-1, lift_l); arm(1, lift_r)
    # ================= head
    if F:
        face = [(402, 262), (388, 320), (390, 392), (402, 446), (430, 492), (466, 520), (492, 527), (520, 518), (556, 488), (586, 444), (600, 390), (602, 322), (592, 262), (556, 214), (498, 198), (440, 212)]
    else:
        face = [(396, 258), (382, 322), (384, 400), (394, 456), (414, 500), (452, 528), (494, 536), (532, 528), (570, 502), (596, 458), (606, 396), (606, 322), (596, 258), (558, 210), (498, 194), (436, 208)]
    c.shape([(598, 352), (622, 340), (634, 372), (628, 414), (606, 430), (598, 410)], SK, 2)
    c.stroke([(610, 360), (622, 376), (614, 404)], 1.3, SKD)
    if not F: c.shape([(392, 360), (372, 352), (364, 384), (372, 420), (392, 428)], SK, 2)
    c.shape(face, SK, 2.4)
    c.shape([(574, 300), (596, 324), (600, 390), (586, 444), (556, 488), (526, 514), (548, 470), (566, 420), (570, 372), (562, 330)], SKS, 0)
    if not F:  # jaw/cheekbone definition
        c.stroke([(410, 470), (434, 506)], 1.1, SKD); c.stroke([(560, 420), (548, 452)], 1.1, SKD)
    if p.stubble: c.shape([(420, 470), (452, 520), (494, 530), (536, 520), (572, 476), (556, 500), (520, 500), (494, 504), (466, 500), (432, 480)], sh(SK, 0.86), 0)
    # eyes
    lx, ly = look
    for (ex, ey, w, far) in ((446, 372, 54, True), (538, 370, 62, False)):
        c.shape([(ex - w * 0.62, ey - 6), (ex - w * 0.3, ey - 30), (ex + w * 0.3, ey - 30), (ex + w * 0.66, ey - 4), (ex + w * 0.5, ey + 30), (ex, ey + 40), (ex - w * 0.5, ey + 30)], SKS if not p.monster else sh(SK, 0.7), 0)
        c.stroke([(ex - w * 0.42, ey + 30), (ex, ey + 38), (ex + w * 0.42, ey + 30)], 1.0, SKD)
        if p.monster and eyes != "closed":
            c.shape([(ex - w / 2, ey), (ex, ey - 26), (ex + w / 2, ey), (ex, ey + 26)], (8, 8, 10), 2); c.ell((ex - 14, ey - 12, ex - 4, ey - 2), (220, 226, 230)); continue
        if eyes == "closed":
            c.stroke([(ex - w / 2, ey + 2), (ex, ey + 10), (ex + w / 2, ey + 2)], 2.6); continue
        top = {"wide": -26, "half": -6, "down": -4}.get(eyes, -20); bot = 18 if eyes != "wide" else 22
        alm = [(ex - w / 2, ey + 2), (ex - w * 0.2, ey + top), (ex + w * 0.22, ey + top - 1), (ex + w / 2, ey), (ex + w * 0.18, ey + bot), (ex - w * 0.2, ey + bot)]
        c.shape(alm, (230, 228, 224), 1.4)
        px = ex + lx * w * 0.22 - (3 if far else 0); py = ey + (top + bot) / 2 + 1 + ly * 5 + (6 if eyes == "down" else 0)
        pr = 5.5 if eyes == "wide" else 7
        c.ell((px - pr, py - pr, px + pr, py + pr), (14, 12, 14)); c.ell((px - 3.5, py - 4.5, px, py - 1), (250, 250, 250))
        c.stroke([(ex - w / 2 - 2, ey + 3), (ex - w * 0.2, ey + top - 1), (ex + w * 0.22, ey + top - 2), (ex + w / 2 + 3, ey - 1)], 3.4 if F else 2.8)
        if F: c.stroke([(ex + w / 2 - 2, ey - 1), (ex + w / 2 + 10, ey - 8)], 2.0)
        c.stroke([(ex - w * 0.36, ey + top - 10), (ex + w * 0.04, ey + top - 15), (ex + w * 0.4, ey + top - 10)], 1.1, SKD)
    # brows: thin arched (F) / thick straight (M)
    worried = eyes == "wide" or mouth == "gasp"
    bc = HR if p.age < 55 else (168, 166, 162)
    for (bx, w) in ((446, 58), (538, 66)):
        inner_hi = bx > 490
        if F:
            pts = [(bx - w / 2, 330), (bx - w * 0.1, 316), (bx + w / 2, 326 if not worried else 318), (bx + w * 0.1, 322)] if inner_hi else [(bx - w / 2, 330 if not worried else 334), (bx - w * 0.1, 318), (bx + w / 2, 326), (bx + w * 0.1, 324)]
        else:
            yi = 322 if not worried else 312
            pts = [(bx - w / 2 - 4, 330), (bx, 318), (bx + w / 2 + 4, yi if inner_hi else 322), (bx + w / 2 + 2, (yi if inner_hi else 322) + 12), (bx, 332), (bx - w / 2 - 2, 340)] if inner_hi else \
                  [(bx - w / 2 - 4, yi), (bx, 318), (bx + w / 2 + 4, 330), (bx + w / 2 + 2, 342), (bx, 332), (bx - w / 2 - 2, yi + 12)]
        c.shape(pts, bc, 1.0)
    # nose: small (F) / longer, wider (M)
    k = 1.0 if F else 1.25
    c.stroke([(474, 372), (468, 372 + 34 * k), (462, 372 + 58 * k)], 1.4, SKD)
    ny = 440 + (10 if not F else 0)
    c.shape([(466, ny + 6), (480, ny + 12), (498, ny + 8), (504, ny - 2), (494, ny - 6)], SKS, 0)
    c.stroke([(458 - (6 if not F else 0), ny - 2), (452 - (6 if not F else 0), ny + 8), (462, ny + 14), (476, ny + 10)], 1.8)
    c.stroke([(492, ny + 12), (504 + (4 if not F else 0), ny + 6), (502, ny - 4)], 1.6)
    c.ell((466, ny + 4, 474, ny + 10), SKD); c.ell((486, ny + 5, 494, ny + 10), SKD)
    # mouth
    my = 482 if F else 492
    LIP, LIPS = (p.lips, sh(p.lips, 0.8)) if F else (sh(SK, 0.82), sh(SK, 0.7))
    if p.monster or mouth == "grin":
        top = [(422, my - 22), (450, my - 2), (484, my + 2), (520, my - 4), (552, my - 26)]; bot = [(422, my - 22), (446, my + 26), (486, my + 40), (526, my + 24), (552, my - 26)]
        c.shape(top + bot[::-1][1:-1], (40, 10, 16), 2)
        T, B = spline(top, False, 6), spline(bot, False, 6)
        for i in range(len(T) - 1):
            for (E, O, d) in ((T, B, 0.45), (B, T, 0.36)):
                a = np.array(E[min(i, len(E) - 2)]); b = np.array(E[min(i + 1, len(E) - 1)]); o = np.array(O[min(i, len(O) - 1)])
                m = (a + b) / 2; c.shape([tuple(a), tuple(b), tuple(m + (o - m) * d)], (230, 226, 210), 0.8, smooth=False)
    elif mouth in ("open", "talk", "gasp"):
        h = {"talk": 12, "open": 20, "gasp": 32}[mouth]; w = 22 if mouth == "gasp" else 28
        c.shape([(484 - w, my), (484, my - 6), (484 + w, my), (484 + w * 0.6, my + h), (484, my + h + 4), (484 - w * 0.6, my + h)], (74, 30, 36), 2)
        c.shape([(484 - w + 6, my + 1), (484, my - 3), (484 + w - 6, my + 1), (484, my + 5)], (226, 222, 214), 0)
        c.stroke([(484 - w - 4, my - 2), (484 - w * 0.3, my - 10), (484, my - 8), (484 + w * 0.3, my - 10), (484 + w + 4, my - 2)], 3.0 if F else 1.8, LIPS)
        c.stroke([(484 - w * 0.7, my + h + 4), (484, my + h + 9), (484 + w * 0.7, my + h + 4)], 3.4 if F else 2, LIP)
    elif mouth == "smile":
        c.stroke([(452, my - 6), (484, my + 6), (518, my - 8)], 2.0)
        if F: c.shape([(462, my + 2), (484, my + 12), (508, my + 2), (484, my + 18)], LIP, 0)
    else:
        if F:
            c.shape([(454, my), (470, my - 9), (482, my - 5), (494, my - 9), (514, my - 1), (484, my + 2)], LIPS, 1.2)
            c.shape([(456, my + 1), (484, my + 3), (512, my), (500, my + 14), (484, my + 18), (466, my + 14)], LIP, 1.2)
            c.stroke([(452, my), (484, my + 3), (516, my - 1)], 1.8); c.ell((476, my + 6, 488, my + 10), (200, 130, 132))
        else:
            c.stroke([(450, my), (484, my + 3), (520, my - 1)], 2.0); c.stroke([(468, my + 14), (500, my + 14)], 1.4, SKD)
    c.shape([(472, my + 26), (484, my + 30), (496, my + 26), (484, my + 34)], SKS, 0)
    if p.mustache: c.shape([(440, my - 6), (462, my - 26), (484, my - 20), (506, my - 26), (530, my - 6), (506, my - 12), (484, my - 10), (462, my - 12)], p.mustache, 1.2)
    if p.age >= 55:
        for pts in ([(456, 452), (446, 488), (450, 520)], [(522, 452), (536, 490), (530, 520)], [(420, 270), (494, 262), (570, 270)], [(430, 288), (494, 280), (560, 288)], [(590, 376), (604, 368)], [(590, 390), (604, 386)]):
            c.stroke(pts, 1.1, SKD)
    # ================= hair (front)
    hs = p.hair_style
    if hs == "bob":
        front = [(384, 528), (366, 440), (366, 330), (390, 250), (444, 200), (502, 184), (564, 196), (614, 236), (638, 310), (642, 410), (636, 490), (616, 540), (596, 530),
                 (604, 480), (606, 400), (600, 320), (580, 276), (556, 300), (520, 290), (494, 304), (466, 296), (436, 312), (418, 380), (414, 470), (414, 524)]
        c.shape(front, HR, 2.4)
        for pts in ([(446, 212), (406, 270), (392, 360), (396, 470), (404, 520)], [(526, 196), (576, 236), (612, 320), (622, 430), (612, 520)], [(484, 196), (470, 240), (460, 290)], [(548, 206), (532, 252), (522, 290)]):
            c.stroke(pts, 1.2, HRS)
        if p.streak: c.shape([(470, 196), (500, 190), (478, 240), (452, 290), (444, 270), (456, 230)], p.streak, 1.2)
        c.shape([(424, 318), (446, 302), (470, 300), (496, 308), (524, 296), (556, 306), (590, 290), (598, 322), (560, 318), (520, 312), (480, 318), (446, 328)], SKS, 0)
    elif hs == "long":
        cap = [(380, 330), (392, 250), (444, 200), (502, 186), (564, 198), (612, 240), (628, 320), (604, 300), (570, 270), (530, 290), (500, 270), (468, 296), (430, 290), (404, 320)]
        c.shape(cap, HR, 2.4)
        for s, xs in ((-1, 404), (1, 604)):
            c.shape([(xs, 300), (xs + s * 26, 380), (xs + s * 30, 520), (xs + s * 40, 700), (xs + s * 10, 690), (xs - s * 6, 540), (xs - s * 10, 400)], HR, 2.2)
            c.stroke([(xs + s * 12, 340), (xs + s * 18, 500), (xs + s * 24, 680)], 1.1, HRS)
        c.shape([(414, 312), (470, 300), (530, 304), (592, 310), (588, 322), (500, 314), (418, 324)], SKS, 0)
    elif hs == "messy":
        c.shape([(384, 380), (372, 300), (392, 232), (440, 192), (500, 176), (566, 186), (616, 226), (634, 300), (626, 380), (612, 320), (594, 290), (580, 310), (562, 276), (540, 300), (518, 268), (494, 296),
                 (470, 266), (448, 296), (426, 272), (408, 310), (398, 360)], HR, 2.4)
        for pts in ([(440, 200), (430, 240)], [(500, 182), (494, 230)], [(560, 192), (566, 236)], [(604, 230), (612, 280)]): c.stroke(pts, 1.2, HRS)
        c.shape([(404, 316), (448, 300), (494, 300), (540, 304), (600, 300), (606, 330), (500, 322), (406, 336)], SKS, 0)
    elif hs == "cap":
        for s, x in ((-1, 392), (1, 600)): c.shape([(x, 300), (x + s * 14, 340), (x + s * 10, 400), (x - s * 6, 380), (x - s * 4, 320)], HR, 1.6)
        c.shape([(380, 300), (390, 226), (440, 180), (500, 168), (560, 180), (608, 226), (620, 300)], p.cap or (46, 54, 74), 2.4)
        c.shape([(370, 304), (630, 304), (662, 330), (640, 348), (360, 348), (346, 330)], sh(p.cap or (46, 54, 74), 0.72), 2.4)
        c.shape([(392, 348), (608, 348), (600, 384), (500, 376), (400, 384)], SKS, 0)
    else:  # short
        c.shape([(388, 330), (384, 256), (430, 204), (500, 188), (570, 204), (616, 256), (612, 330), (600, 290), (560, 262), (500, 270), (440, 262), (402, 292)], HR, 2.4)
        for pts in ([(450, 208), (440, 250)], [(510, 194), (506, 246)], [(570, 210), (578, 252)]): c.stroke(pts, 1.1, HRS)
    # ================= raised arms by pose (drawn over the face where needed)
    if pose == "phone":
        c.shape([(cx + sho - 20, neck_y + 40), (cx + arm_out, neck_y + 110), (cx + arm_out - 10, 780), (cx + sho - 60, 700), (612, 500), (600, 470), (650, 456), (cx + sho - 10, 640)], TP, 2.2)
        _hand(c, SK, SKD, 626, 440, 1.25, -14, 1)
        c.shape([(584, 336), (612, 330), (628, 430), (600, 436)], (34, 34, 38), 1.8, smooth=False)
    elif pose == "scared":
        for s in (-1, 1):
            x0 = cx + s * sho
            c.shape([(x0 - s * 30, neck_y + 40), (x0 + s * 30, neck_y + 120), (x0 + s * 20, 820), (x0 - s * 40, 840), (x0 - s * 100, 650), (x0 - s * 120, 560), (x0 - s * 76, 548), (x0 - s * 50, 620)], TP, 2.2)
            _hand(c, SK, SKD, x0 - s * 96, 520, 1.1, s * 8, -s)
    elif pose == "flash":
        x0 = cx + sho
        c.shape([(x0 - 30, neck_y + 40), (x0 + 30, neck_y + 120), (x0 + 110, 800), (x0 + 200, 850), (x0 + 190, 900), (x0 + 90, 880), (x0 - 20, 760)], TP, 2.2)
        c.shape([(x0 + 160, 848), (x0 + 290, 820), (x0 + 298, 862), (x0 + 168, 890)], (50, 50, 54), 1.8, smooth=False); c.ell((x0 + 270, 808, x0 + 314, 876), (236, 230, 196), 1.8)
        _hand(c, SK, SKD, x0 + 180, 870, 0.95, -80, 1)
    return c.done()

INES = P("F", (204, 170, 142), (30, 27, 32), "bob", streak=(176, 176, 184), top=(60, 78, 66), top_style="jacket", badge=True, radio=True, age=44)
COPY = P("F", (150, 158, 160), (30, 27, 32), "bob", streak=(176, 176, 184), top=(60, 78, 66), top_style="jacket", badge=True, radio=True, monster=True)
WALT = P("M", (214, 190, 172), (196, 194, 190), "cap", cap=(46, 54, 74), top=(104, 82, 62), top_style="coat", inner=(150, 52, 48), age=70, mustache=(222, 220, 214))
