"""Long-form #1 art: The Visitor at Tank Zero.
Ines (night guard), Walt (old evening guard), the Visitor (gray mimic from Tank Zero), aquarium sets drawn wide (2400x1350).
Palette: deep aquarium blue + violet jellies, harsh green-white Deep Hall light, red emergency light, pink-gold dawn."""
import functools, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
from toonkit import Toon, INK, LW, shade, blend

SW, SH = 2400, 1350
FLAT = False  # True: characters drawn without baked side-shading (lighting is applied per scene by toonfx.lit)
HAND_F = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf"
HAND_R = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf"

def done_dark(t, k=0.35, glow_k=60):
    a = np.array(t.im.resize((t.w, t.h), Image.LANCZOS)).astype(np.float32) * k
    g = np.array(t.glow.resize((t.w // 4, t.h // 4), Image.BILINEAR))
    g = cv2.resize(cv2.GaussianBlur(g, (0, 0), glow_k / 4), (t.w, t.h)).astype(np.float32)
    return np.clip(a + g, 0, 255).astype(np.uint8)

def put(dst, spr, x, y, sc=1.0, alpha=1.0, flip=False, rot=0.0):
    """fast sprite paste (top-left x,y after scaling) - blends only the covered region; modifies dst in place"""
    rgb, m = spr
    if flip: rgb, m = rgb[:, ::-1], m[:, ::-1]
    if rot:
        h, w = m.shape; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, 1.0)
        rgb = cv2.warpAffine(np.ascontiguousarray(rgb), M, (w, h)); m = cv2.warpAffine(np.ascontiguousarray(m), M, (w, h))
    h, w = m.shape; nw, nh = max(1, int(w * sc)), max(1, int(h * sc))
    if (nw, nh) != (w, h):
        it = cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR
        rgb = cv2.resize(np.ascontiguousarray(rgb), (nw, nh), interpolation=it); m = cv2.resize(np.ascontiguousarray(m), (nw, nh), interpolation=it)
    x, y = int(round(x)), int(round(y)); H_, W_ = dst.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + nw), min(H_, y + nh)
    if x1 <= x0 or y1 <= y0: return dst
    sr, sm = rgb[y0 - y:y1 - y, x0 - x:x1 - x], m[y0 - y:y1 - y, x0 - x:x1 - x] * alpha
    dst[y0:y1, x0:x1] = blend(dst[y0:y1, x0:x1], sr, sm)
    return dst

# =============================================================== characters
NW, NH = 760, 1300  # head center (380, 420)
SKI, SKI_D = (196, 146, 110), (160, 112, 84)
CPY, CPY_D = (146, 160, 164), (108, 122, 128)
HB, HB_D, SILV = (26, 22, 28), (52, 46, 58), (196, 198, 210)
JK, JK_D = (52, 82, 68), (36, 60, 50)

IRIS = (112, 72, 44)
def _eyes(t, pt, X, Y, eyes, look, skin, worried, copy=False, size=1.0, iris=IRIS):
    for ex in (-72, 72):
        s_ = 1 if ex > 0 else -1
        if copy and eyes != "closed":
            t.ell((X(ex - 50), Y(-92), X(ex + 50), Y(0)), (8, 8, 12), 3)
            t.ell((X(ex - 18), Y(-72), X(ex - 4), Y(-58)), (230, 236, 240), 0); t.ell((X(ex + 10), Y(-34), X(ex + 16), Y(-28)), (160, 170, 180), 0); continue
        # socket shadow + crease
        t.ell((X(ex - 48), Y(-74), X(ex + 48), Y(-2)), shade(skin, 0.93), 0)
        if eyes in ("closed", "happy"):
            a0, a1 = (20, 160) if eyes == "closed" else (200, 340)
            t.arc((X(ex - 42), Y(-58), X(ex + 42), Y(-14)), a0, a1, INK, 5)
            if eyes == "closed": t.line(pt([(ex + s_ * 38, -34), (ex + s_ * 50, -26)]), INK, 4)
            continue
        top = {"half": -46, "wide": -80, "down": -40}.get(eyes, -68)
        t.arc((X(ex - 40), Y(top - 18), X(ex + 40), Y(top + 22)), 205, 335, shade(skin, 0.7), 3)  # lid crease
        t.ell((X(ex - 40), Y(top), X(ex + 40), Y(-10)), (246, 242, 236), 0)
        t.ell((X(ex - 40), Y(top + 22), X(ex + 40), Y(-6)), (226, 220, 214), 0)  # lower white shadow
        pr = 9 if eyes == "wide" else 13; lk = (look[0], 0.9) if eyes == "down" else look
        px, py = ex + lk[0] * 16, (top - 10) / 2 - 1 + lk[1] * 10
        ir = pr + 9
        t.ell((X(px - ir), Y(py - ir), X(px + ir), Y(py + ir)), iris, 2, shade(iris, 0.5))
        t.ell((X(px - ir + 5), Y(py + 2), X(px + ir - 5), Y(py + ir - 3)), shade(iris, 1.25), 0)
        t.ell((X(px - pr * 0.7), Y(py - pr * 0.7), X(px + pr * 0.7), Y(py + pr * 0.7)), (18, 12, 10), 0)
        t.ell((X(px - 9), Y(py - 10), X(px - 1), Y(py - 2)), (255, 255, 255), 0); t.ell((X(px + 5), Y(py + 5), X(px + 9), Y(py + 9)), (240, 240, 240), 0)
        if eyes in ("half", "down"):
            t.poly(pt([(ex - 42, top - 6), (ex + 42, top - 6), (ex + 42, top + 12), (ex - 42, top + 12)]), shade(skin, 0.9), 0); t.line(pt([(ex - 40, top + 10), (ex, top + 13), (ex + 40, top + 10)]), INK, 6)
        else:
            t.arc((X(ex - 42), Y(top - 4), X(ex + 42), Y(-12)), 195, 345, INK, 7)
            t.line(pt([(ex + s_ * 36, top + 14), (ex + s_ * 52, top + 4)]), INK, 5)  # lash flick
        t.arc((X(ex - 34), Y(top + 6), X(ex + 34), Y(-6)), 30, 150, shade(skin, 0.62), 3)  # lower lid

def _teeth(t, top, bot, n, col=(236, 232, 214), depth=0.42, ink=(70, 40, 40)):
    """teeth that sit on the gums: sampled along the mouth's own top edge (pointing down) and bottom edge (pointing up)"""
    def sample(path, k):
        p = np.array(path, np.float32); seg = np.sqrt(((p[1:] - p[:-1]) ** 2).sum(1)); cum = np.concatenate([[0], np.cumsum(seg)])
        u = np.linspace(0, cum[-1], k); return np.stack([np.interp(u, cum, p[:, 0]), np.interp(u, cum, p[:, 1])], 1)
    T, B = sample(top, n + 1), sample(bot, n + 1)
    for i in range(n):
        for (E, O, f) in ((T, B, depth), (B, T, depth * 0.8)):
            a, b = E[i], E[i + 1]; m_ = (a + b) / 2; o = (O[i] + O[i + 1]) / 2
            tip = m_ + (o - m_) * f
            t.poly([tuple(a), tuple(b), tuple(tip)], col, 1, ink)

def _face_extras(t, pt, X, Y, sk, skd, mouth_closed=True, lip=(158, 74, 76)):
    for k in (-1, 1): t.ell((X(k * 92 - 34), Y(40), X(k * 92 + 34), Y(80)), (min(255, sk[0] + 6), max(0, sk[1] - 4), max(0, sk[2] - 3)), 0)  # cheeks
    t.ell((X(-18), Y(54), X(-6), Y(62)), shade(skd, 0.7), 0); t.ell((X(8), Y(54), X(20), Y(62)), shade(skd, 0.7), 0)  # nostrils

@functools.lru_cache(maxsize=96)
def ines(pose="idle", eyes="open", mouth="closed", look=(0, 0), copy=False):
    """pose: idle | flash | phone | scared | touch ; eyes: open | wide | half | closed | down ; mouth: closed | open | gasp | smile | grin"""
    t = Toon(NW, NH, sprite=True); t.smooth = False; cx, cy = 380, 420  # crisp jacket, rounded face/hair
    X = lambda x: cx + x; Y = lambda y: cy + y; pt = lambda pts: [(X(x), Y(y)) for x, y in pts]
    sk, skd = (CPY, CPY_D) if copy else (SKI, SKI_D)
    # jacket
    body = pt([(-255, 330), (255, 330), (335, 900), (-335, 900)])
    t.poly(body, JK)
    if not FLAT: t.poly(pt([(70, 340), (255, 330), (335, 900), (130, 900)]), JK_D, 0)
    t.poly(body, None)
    t.poly(pt([(-70, 300), (0, 430), (70, 300)]), (200, 204, 200))  # shirt collar
    t.poly(pt([(-110, 300), (-10, 470), (-140, 600), (-200, 330)]), JK_D); t.poly(pt([(110, 300), (10, 470), (140, 600), (200, 330)]), shade(JK_D, 0.85))
    t.line(pt([(0, 440), (0, 900)]), shade(JK_D, 0.7), 4)
    t.poly(pt([(-185, 480), (-125, 470), (-120, 530), (-155, 560), (-190, 530)]), (206, 210, 220), 3)  # badge
    t.ell((X(-163), Y(498), X(-147), Y(514)), (150, 150, 160), 0)
    t.rect((X(150), Y(330), X(205), Y(430)), (30, 30, 34), 3, 8); t.line(pt([(190, 330), (196, 250)]), (30, 30, 34), 6)  # radio
    t.rect((X(-230), Y(700), X(-110), Y(720)), shade(JK_D, 0.8), 0)
    # neck + head
    t.smooth = True
    t.poly(pt([(-44, 160), (44, 160), (50, 300), (0, 336), (-50, 300)]), skd)  # slender neck
    # softer, narrower jaw and pointed chin (female)
    head = pt([(-140, -150), (-146, -10), (-132, 84), (-100, 156), (-56, 206), (-18, 230), (18, 230), (56, 206), (100, 156), (132, 84), (146, -10), (140, -150), (88, -222), (0, -242), (-88, -222)])
    t.poly(head, sk)
    if not FLAT: t.poly(pt([(75, -200), (140, -150), (146, -10), (132, 84), (100, 156), (56, 206), (18, 230), (70, 110), (100, -20)]), skd, 0)
    t.poly(head, None)
    if copy:
        for k in range(3): t.line(pt([(-130 + k * 12, 120 + k * 22), (-110 + k * 12, 128 + k * 22)]), skd, 4)
        t.line(pt([(-40, -200), (-90, -120)]), (200, 214, 220), 5); t.line(pt([(110, 20), (120, 90)]), (200, 214, 220), 4)
    # bob haircut
    t.poly(pt([(-178, 150), (-185, -60), (-160, -210), (-80, -280), (20, -292), (110, -268), (175, -200), (192, -60), (186, 150), (150, 170), (150, -60), (120, -150), (60, -130), (-10, -150), (-70, -120), (-120, -140), (-150, -60), (-140, 170)]), HB)
    for k in range(4): t.line(pt([(-160 + k * 6, -100 + k * 60), (-158 + k * 4, -40 + k * 60)]), HB_D, 3)
    t.poly(pt([(-60, -275), (-10, -288), (-60, -150), (-110, -125), (-90, -200)]), SILV, 2)  # silver streak
    worried = eyes in ("wide",); by = -100 if worried else -90
    if not copy: _face_extras(t, pt, X, Y, sk, skd)
    _eyes(t, pt, X, Y, eyes, look, sk, worried, copy)
    t.poly(pt([(-114, by + 10), (-76, by - 6), (-36, by + (0 if worried else 6)), (-40, by + (8 if worried else 14)), (-76, by + 4), (-112, by + 16)]), HB, 2)
    t.poly(pt([(36, by + (0 if worried else 6)), (76, by - 6), (114, by + 10), (112, by + 16), (76, by + 4), (40, by + (8 if worried else 14))]), HB, 2)
    if copy: t.line(pt([(-10, -10), (-14, 40)]), INK, 4); t.line(pt([(10, -10), (14, 40)]), INK, 4)
    else: t.line(pt([(-2, -4), (-12, 50), (0, 60), (14, 56)]), shade(skd, 0.78), 3)
    LIP = (150, 70, 70)
    if copy or mouth == "grin":
        gw = 128
        top = pt([(-gw, 80), (-gw * 0.5, 110), (0, 116), (gw * 0.5, 110), (gw, 80)]); bot = pt([(-gw, 80), (-gw * 0.7, 150), (0, 176), (gw * 0.7, 150), (gw, 80)])
        sm = t.smooth; t.smooth = False
        t.poly(top + bot[::-1][1:-1], (50, 12, 20)); _teeth(t, top, bot, 14); t.poly(top + bot[::-1][1:-1], None)
        t.smooth = sm
    elif mouth == "closed":
        sm_ = t.smooth; t.smooth = False
        t.poly(pt([(-38, 130), (-16, 118), (-4, 122), (0, 120), (4, 122), (16, 118), (38, 130), (0, 133)]), (178, 84, 96), 2, (120, 50, 60))   # upper lip (cupid's bow)
        t.poly(pt([(-36, 131), (0, 134), (36, 131), (22, 148), (0, 153), (-22, 148)]), (196, 104, 114), 2, (120, 50, 60))                   # fuller lower lip
        t.ell((X(-8), Y(138), X(10), Y(144)), (226, 160, 170), 0)
        t.smooth = sm_
    elif mouth == "smile":
        sm_ = t.smooth; t.smooth = False
        t.poly(pt([(-46, 116), (-20, 126), (0, 128), (20, 126), (46, 116), (24, 146), (0, 152), (-24, 146)]), (196, 104, 114), 2, (120, 50, 60))
        t.line(pt([(-44, 118), (0, 132), (44, 118)]), (120, 50, 60), 4); t.smooth = sm_
    elif mouth == "open": t.poly(pt([(-34, 118), (0, 112), (34, 118), (24, 146), (0, 152), (-24, 146)]), (100, 34, 40))
    else: t.ell((X(-26), Y(110), X(26), Y(178)), (86, 26, 34))
    if pose == "scared":
        for k in (-1, 1):
            t.poly(pt([(k * 230, 340), (k * 300, 380), (k * 250, 200), (k * 190, 150), (k * 160, 260)]), JK_D)
            t.ell((X(k * 205 - 48), Y(30), X(k * 205 + 48), Y(170)), sk)
            for f in range(3): t.line(pt([(k * (175 + f * 20), 40), (k * (178 + f * 20), 0)]), sk, 18)
    elif pose == "flash":
        t.poly(pt([(150, 380), (260, 360), (330, 620), (250, 680), (180, 600)]), JK_D)
        t.rect((X(225), Y(560), X(345), Y(640)), (60, 60, 66), LW, 10); t.ell((X(320), Y(548), X(370), Y(652)), (250, 240, 200), LW)
        t.ell((X(220), Y(570), X(280), Y(660)), sk)
    elif pose == "phone":
        t.rect((X(150), Y(-130), X(232), Y(160)), (230, 226, 210), LW, 30)  # beige desk handset
        t.poly(pt([(130, 40), (230, 0), (290, 60), (280, 200), (190, 230), (140, 160)]), sk)
        for k in range(3): t.line(pt([(200, 30 + k * 45), (270, 40 + k * 45)]), shade(skd, 0.85), 3)
        t.line(pt([(200, 160), (260, 420), (180, 700)]), (40, 40, 40), 5)
    elif pose == "touch":
        t.poly(pt([(-230, 360), (-330, 200), (-250, -120), (-180, -160), (-200, 100), (-160, 330)]), JK_D)
        t.ell((X(-250), Y(-250), X(-130), Y(-120)), sk)
        for f in range(3): t.line(pt([(-210 + f * 30, -230), (-180 + f * 34, -290)]), sk, 20)
    return t.done()

WSK, WSK_D = (232, 196, 176), (196, 158, 140)
@functools.lru_cache(maxsize=16)
def walt(eyes="open", mouth="closed", look=(0, 0)):
    t = Toon(NW, NH, sprite=True); t.smooth = False; cx, cy = 380, 420
    X = lambda x: cx + x; Y = lambda y: cy + y; pt = lambda pts: [(X(x), Y(y)) for x, y in pts]
    COAT, COAT_D = (112, 82, 58), (84, 60, 42)
    body = pt([(-270, 330), (270, 330), (350, 900), (-350, 900)])
    t.poly(body, COAT)
    if not FLAT: t.poly(pt([(80, 340), (270, 330), (350, 900), (140, 900)]), COAT_D, 0)
    t.poly(body, None)
    t.poly(pt([(-150, 260), (0, 420), (150, 260), (210, 360), (0, 520), (-210, 360)]), (150, 40, 40))  # scarf
    t.poly(pt([(-120, 300), (-20, 520), (-160, 640), (-230, 340)]), COAT_D); t.poly(pt([(120, 300), (20, 520), (160, 640), (230, 340)]), shade(COAT_D, 0.85))
    for k in range(3): t.ell((X(-12), Y(600 + k * 90), X(12), Y(624 + k * 90)), (40, 30, 24), 0)
    t.smooth = True
    t.poly(pt([(-72, 160), (72, 160), (80, 300), (0, 330), (-80, 300)]), WSK_D)  # thick neck
    t.line(pt([(-6, 236), (0, 262), (8, 236)]), shade(WSK_D, 0.8), 3)  # adam's apple
    # square, heavy jaw (male)
    head = pt([(-152, -130), (-160, 10), (-156, 120), (-140, 186), (-104, 226), (-50, 246), (50, 246), (104, 226), (140, 186), (156, 120), (160, 10), (152, -130), (90, -210), (0, -230), (-90, -210)])
    t.poly(head, WSK)
    if not FLAT: t.poly(pt([(75, -190), (152, -130), (160, 10), (156, 120), (140, 186), (104, 226), (50, 246), (80, 110), (106, -20)]), WSK_D, 0)
    t.poly(head, None)
    t.line(pt([(-60, 34), (-78, 120), (-64, 170)]), shade(WSK_D, 0.82), 4); t.line(pt([(60, 34), (78, 120), (64, 170)]), shade(WSK_D, 0.82), 4)  # nasolabial folds
    t.line(pt([(-104, -62), (-40, -58)]), shade(WSK_D, 0.85), 6); t.line(pt([(40, -58), (104, -62)]), shade(WSK_D, 0.85), 6)  # heavy brow ridge
    for k in range(2): t.line(pt([(-70, -118 - k * 14), (70, -118 - k * 14)]), shade(WSK_D, 0.88), 3)  # forehead lines
    for k in (-1, 1): t.ell((X(k * 158 - 26), Y(-30), X(k * 158 + 26), Y(70)), WSK if k < 0 else WSK_D)
    for k in (-1, 1): t.poly(pt([(k * 150, -120), (k * 175, -40), (k * 160, 40), (k * 140, -60)]), (226, 226, 222), 2)  # white sides
    # cap
    t.poly(pt([(-165, -120), (-150, -230), (-60, -290), (60, -290), (150, -230), (165, -120)]), (40, 52, 80))
    t.poly(pt([(-170, -130), (170, -130), (200, -95), (-200, -95)]), (30, 40, 64))
    for k in (-1, 1): t.line(pt([(-125, -40), (-40, -30)]) if k < 0 else pt([(40, -30), (125, -40)]), INK, 3)
    _face_extras(t, pt, X, Y, WSK, WSK_D)
    _eyes(t, pt, X, Y, eyes, look, WSK, False, iris=(80, 110, 140))
    t.poly(pt([(-120, -78), (-80, -100), (-36, -92), (-38, -76), (-80, -82), (-118, -66)]), (176, 174, 170), 2)
    t.poly(pt([(36, -92), (80, -100), (120, -78), (118, -66), (80, -82), (38, -76)]), (176, 174, 170), 2)  # heavy gray brows
    t.line(pt([(-8, -24), (-28, 66), (-6, 82), (26, 74)]), shade(WSK_D, 0.75), 6)  # bigger nose
    if mouth == "open": t.poly(pt([(-34, 136), (0, 130), (34, 136), (24, 162), (0, 168), (-24, 162)]), (100, 34, 40))
    else: t.line(pt([(-34, 146), (0, 150), (34, 146)]), (150, 80, 80), 6)
    t.poly(pt([(-95, 130), (-60, 92), (0, 100), (60, 92), (95, 130), (60, 122), (0, 128), (-60, 122)]), (236, 236, 232))  # mustache
    for k in range(3): t.arc((X(-120 + k * 12), Y(-10 + k * 12), X(-80 + k * 12), Y(20 + k * 12)), 90, 180, shade(WSK_D, 0.8), 3)
    return t.done()

# ---------------------------------------------------------------- the Visitor
VSK, VSK_D, VSK_L = (132, 150, 160), (94, 110, 122), (196, 212, 220)
VW_, VH_ = 600, 1600
@functools.lru_cache(maxsize=16)
def visitor_back(hair=False, arms="down", jacket=False):
    """seen from behind, standing at the glass. 600x1600 sprite; head top ~ y 50"""
    t = Toon(VW_, VH_, sprite=True); t.smooth = True; c = 300
    for s in (-1, 1):  # legs
        t.poly([(c + s * 20, 900), (c + s * 95, 900), (c + s * 80, 1560), (c + s * 40, 1560)], VSK_D if s > 0 else VSK)
        t.poly([(c + s * 30, 1550), (c + s * 95, 1550), (c + s * 120, 1595), (c + s * 20, 1595)], VSK_D)
    torso = [(c - 125, 300), (c + 125, 300), (c + 100, 600), (c + 80, 920), (c - 80, 920), (c - 100, 600)]
    t.poly(torso, (52, 82, 68) if jacket else VSK)
    t.poly([(c + 30, 310), (c + 125, 300), (c + 100, 600), (c + 80, 920), (c + 30, 920)], (36, 60, 50) if jacket else VSK_D, 0); t.poly(torso, None)
    if not jacket:
        for k in range(14): t.ell((c - 8, 320 + k * 42, c + 8, 336 + k * 42), VSK_L, 0)  # spine ridge
        for s in (-1, 1):
            for k in range(4): t.arc((c + s * 40 - 60, 420 + k * 70, c + s * 40 + 60, 480 + k * 70), 180 if s < 0 else 270, 270 if s < 0 else 360, VSK_D, 3)
    for s in (-1, 1):  # arms
        if arms == "up":
            t.poly([(c + s * 110, 310), (c + s * 150, 320), (c + s * 200, 120), (c + s * 170, 110)], VSK)
            t.ell((c + s * 185 - 30, 40, c + s * 185 + 30, 130), VSK_D)
            for f in range(4): t.line([(c + s * (170 + f * 10), 60), (c + s * (160 + f * 16), -10 + f * 4)], VSK_D, 8) if False else t.line([(c + s * (170 + f * 10), 60), (c + s * (162 + f * 15), 6 + f * 3)], VSK_D, 8)
        elif arms == "touch" and s < 0:
            t.poly([(c - 110, 310), (c - 150, 320), (c - 130, 100), (c - 90, 110)], VSK); t.ell((c - 140, 60, c - 60, 140), VSK_D)
        else:
            t.poly([(c + s * 112, 305), (c + s * 150, 320), (c + s * 170, 1080), (c + s * 140, 1085)], VSK if s < 0 else VSK_D)
            for f in range(4): t.line([(c + s * 155, 1080), (c + s * (140 + f * 12), 1240 + f * 8)], VSK_D, 7)
    t.poly([(c - 34, 220), (c + 34, 220), (c + 40, 320), (c - 40, 320)], VSK_D)
    t.ell((c - 95, 40, c + 95, 270), VSK)  # long smooth skull
    t.poly([(c + 20, 50), (c + 95, 150), (c + 70, 250), (c + 20, 270)], VSK_D, 0); t.ell((c - 95, 40, c + 95, 270), None)
    t.arc((c - 70, 70, c + 10, 160), 200, 260, VSK_L, 5)
    for s in (-1, 1):
        for k in range(3): t.line([(c + s * 60, 240 + k * 16), (c + s * 80, 236 + k * 16)], (70, 40, 50), 4)  # gills
    if hair:
        t.poly([(c - 108, 230), (c - 112, 110), (c - 70, 40), (c, 28), (c + 70, 40), (c + 112, 110), (c + 108, 230), (c + 60, 240), (c, 236), (c - 60, 240)], HB)
        for k in range(5): t.line([(c - 80 + k * 40, 60), (c - 84 + k * 42, 220)], HB_D, 3)
    for k in range(6):  # wet sheen + drips
        x = c - 100 + k * 40; t.line([(x, 940 + (k % 3) * 30), (x + 2, 990 + (k % 2) * 40)], VSK_L, 3)
    return t.done()

@functools.lru_cache(maxsize=8)
def visitor_face(grin=1.0, hair=False, eyes="open"):
    """front face for scares. 1000x1100; face center (500, 480)"""
    t = Toon(1000, 1100, sprite=True); t.smooth = True; cx, cy = 500, 480
    t.poly([(cx - 330, 1100), (cx - 260, 820), (cx - 100, 760), (cx + 100, 760), (cx + 260, 820), (cx + 330, 1100)], (52, 82, 68) if hair else VSK_D)
    t.poly([(cx - 90, 640), (cx + 90, 640), (cx + 110, 800), (cx - 110, 800)], VSK_D)
    for s in (-1, 1):
        for k in range(4): t.line([(cx + s * 50, 690 + k * 22), (cx + s * 100, 682 + k * 22)], (90, 30, 44), 6)
    head = [(cx - 230, cy - 200), (cx - 250, cy), (cx - 210, cy + 170), (cx - 120, cy + 260), (cx, cy + 290), (cx + 120, cy + 260), (cx + 210, cy + 170), (cx + 250, cy), (cx + 230, cy - 200), (cx + 140, cy - 330), (cx, cy - 370), (cx - 140, cy - 330)]
    t.poly(head, VSK); t.poly([(cx + 120, cy - 320), (cx + 230, cy - 200), (cx + 250, cy), (cx + 210, cy + 170), (cx + 120, cy + 260), (cx + 160, cy)], VSK_D, 0); t.poly(head, None)
    if hair:
        t.poly([(cx - 270, cy + 160), (cx - 280, cy - 100), (cx - 220, cy - 320), (cx - 60, cy - 400), (cx + 120, cy - 390), (cx + 250, cy - 300), (cx + 290, cy - 100), (cx + 280, cy + 160),
                (cx + 230, cy + 170), (cx + 225, cy - 120), (cx + 150, cy - 250), (cx, cy - 230), (cx - 150, cy - 250), (cx - 225, cy - 120), (cx - 230, cy + 170)], HB)
        t.poly([(cx - 90, cy - 380), (cx - 20, cy - 395), (cx - 100, cy - 240), (cx - 170, cy - 220)], SILV, 2)
    for ex in (-105, 105):
        if eyes == "closed": t.arc((cx + ex - 80, cy - 90, cx + ex + 80, cy + 10), 20, 160, INK, 9); continue
        t.ell((cx + ex - 88, cy - 150, cx + ex + 88, cy + 30), (6, 6, 10), 4)
        t.ell((cx + ex - 40, cy - 110, cx + ex - 16, cy - 86), (236, 240, 244), 0)
    for s in (-1, 1): t.line([(cx + s * 14, cy + 40), (cx + s * 22, cy + 80)], INK, 6)
    gw = 200 * grin
    top = [(cx - gw, cy + 120), (cx - gw * 0.55, cy + 160), (cx, cy + 168), (cx + gw * 0.55, cy + 160), (cx + gw, cy + 120)]
    bot = [(cx - gw, cy + 120), (cx - gw * 0.7, cy + 210 + 20 * grin), (cx, cy + 240 + 30 * grin), (cx + gw * 0.7, cy + 210 + 20 * grin), (cx + gw, cy + 120)]
    sm = t.smooth; t.smooth = False
    t.poly(top + bot[::-1][1:-1], (44, 8, 16)); _teeth(t, top, bot, 20, depth=0.5); t.poly(top + bot[::-1][1:-1], None)
    t.smooth = sm
    for k in range(5): t.line([(cx - 180 + k * 80, cy - 260 + (k % 2) * 30), (cx - 176 + k * 80, cy - 200 + (k % 2) * 30)], VSK_L, 4)
    return t.done()

# ---------------------------------------------------------------- creatures of the aquarium
@functools.lru_cache(maxsize=32)
def fish(kind="fish", col=(220, 140, 60), L=160, mouth=0):
    h = int(L * (0.9 if kind == "ray" else 0.6)); w = int(L * 1.25)
    t = Toon(w, h, sprite=True); cy = h / 2
    if kind == "ray":
        t.poly([(w * 0.05, cy), (w * 0.45, h * 0.05), (w * 0.8, cy), (w * 0.45, h * 0.95)], col); t.line([(w * 0.8, cy), (w * 0.99, cy + 4)], INK, 4)
        t.ell((w * 0.2, cy - 10, w * 0.26, cy - 2), INK, 0); t.ell((w * 0.2, cy + 4, w * 0.26, cy + 12), INK, 0)
    elif kind == "shark":
        t.poly([(w * 0.02, cy + 4), (w * 0.2, cy - h * 0.18), (w * 0.75, cy - h * 0.1), (w * 0.98, cy - h * 0.4), (w * 0.9, cy + 2), (w * 0.98, cy + h * 0.34), (w * 0.75, cy + h * 0.12), (w * 0.2, cy + h * 0.2)], col)
        t.poly([(w * 0.35, cy - h * 0.15), (w * 0.47, cy - h * 0.48), (w * 0.52, cy - h * 0.12)], shade(col, 0.85))
        t.poly([(w * 0.1, cy + 8), (w * 0.7, cy + h * 0.1), (w * 0.2, cy + h * 0.18)], (220, 224, 226), 0)
        t.ell((w * 0.12, cy - 10, w * 0.15, cy - 4), INK, 0)
    else:
        big = kind == "grouper"
        t.poly([(w * 0.72, cy), (w * 0.98, cy - h * 0.38), (w * 0.92, cy), (w * 0.98, cy + h * 0.38)], shade(col, 0.8))
        t.ell((w * 0.02, cy - h * 0.4, w * 0.8, cy + h * 0.4), col)
        t.poly([(w * 0.3, cy - h * 0.36), (w * 0.5, cy - h * 0.5), (w * 0.62, cy - h * 0.3)], shade(col, 0.8))
        if big:
            for k in range(12): x, y = w * (0.15 + 0.05 * k), cy + (h * 0.2) * math.sin(k * 2.1); t.ell((x - 6, y - 6, x + 6, y + 6), shade(col, 0.7), 0)
            t.ell((w * 0.14, cy - h * 0.2, w * 0.24, cy - h * 0.04), (230, 220, 180), 3); t.ell((w * 0.17, cy - h * 0.16, w * 0.21, cy - h * 0.08), INK, 0)
            if mouth: t.ell((w * 0.0, cy - h * 0.06, w * 0.12, cy + h * 0.22), (60, 20, 24), 3)
            else: t.line([(w * 0.02, cy + h * 0.06), (w * 0.14, cy + h * 0.1)], INK, 5)
        else:
            t.line([(w * 0.42, cy - h * 0.34), (w * 0.38, cy + h * 0.34)], (240, 240, 236), max(3, int(L / 30)))
            t.ell((w * 0.12, cy - h * 0.15, w * 0.2, cy - h * 0.02), (250, 250, 250), 2); t.ell((w * 0.145, cy - h * 0.11, w * 0.175, cy - h * 0.05), INK, 0)
    return t.done()

@functools.lru_cache(maxsize=8)
def jelly(col=(220, 150, 230), k=0):
    t = Toon(200, 300, sprite=True)
    sq = 1.0 + 0.12 * k
    t.ell((100 - 70 * sq, 20, 100 + 70 * sq, 20 + 120 / sq), col, 2, shade(col, 0.6))
    t.lit("ellipse", (100 - 80, 10, 100 + 80, 150), shade(col, 0.6))
    for i in range(6):
        x = 100 + (i - 2.5) * 20 * sq
        t.line([(x, 70), (x + 8 * math.sin(i + k), 160), (x - 6 * math.sin(i * 2 + k), 280)], shade(col, 0.9), 3)
    t.poly([(100 - 66 * sq, 76), (100 + 66 * sq, 76), (100 + 40, 90), (100 - 40, 90)], shade(col, 0.8), 0)
    rgb, m = t.done(30); return rgb, m * 0.8

@functools.lru_cache(maxsize=2)
def sealion():
    """cardboard mascot cutout 700x1100"""
    t = Toon(700, 1100, sprite=True); B, BD = (150, 110, 70), (118, 84, 52)
    t.poly([(150, 1080), (120, 700), (180, 420), (260, 300), (380, 280), (470, 340), (520, 520), (560, 800), (600, 1080)], B)
    t.poly([(400, 300), (470, 340), (520, 520), (560, 800), (600, 1080), (460, 1080), (480, 700)], BD, 0)
    t.poly([(150, 1080), (120, 700), (180, 420), (260, 300), (380, 280), (470, 340), (520, 520), (560, 800), (600, 1080)], None)
    t.ell((210, 120, 500, 380), B); t.ell((250, 200, 330, 260), (250, 250, 250), 3); t.ell((380, 200, 460, 260), (250, 250, 250), 3)
    t.ell((280, 212, 312, 250), INK, 0); t.ell((410, 212, 442, 250), INK, 0)
    t.ell((330, 270, 390, 310), INK, 0); t.arc((280, 260, 440, 360), 20, 160, INK, 6)
    for s in (-1, 1): t.line([(360 + s * 40, 300), (360 + s * 130, 290)], (60, 40, 30), 2); t.line([(360 + s * 40, 310), (360 + s * 130, 320)], (60, 40, 30), 2)
    t.poly([(60, 600), (640, 580), (650, 780), (50, 800)], (240, 236, 210))
    t.text((350, 625), "WELCOME,", 52, (30, 110, 170), anchor="ma"); t.text((350, 695), "EXPLORERS!", 60, (210, 60, 40), anchor="ma")
    t.poly([(140, 760), (60, 680), (100, 650), (180, 720)], BD); t.poly([(560, 740), (640, 660), (600, 640), (520, 720)], BD)
    return t.done()

@functools.lru_cache(maxsize=2)
def divegear():
    t = Toon(1200, 500, sprite=True)
    t.poly([(60, 300), (300, 220), (700, 240), (900, 300), (1150, 380), (900, 420), (600, 380), (300, 420), (80, 380)], (24, 24, 30))  # empty wetsuit
    t.line([(300, 260), (600, 300)], (60, 60, 70), 6)
    t.rect((620, 120, 980, 210), (200, 180, 60), LW, 40); t.rect((560, 140, 630, 190), (80, 80, 90), 3)  # air tank
    t.ell((100, 120, 300, 230), (60, 150, 170), LW); t.ell((120, 140, 280, 210), (30, 40, 46), 3)  # mask
    return t.done()

# =============================================================== sets (2400 x 1350)
def _water_lines(t, x0, y0, x1, y1, col, n=10, seed=0):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1); L = r.uniform(80, 260)
        t.arc((x - L, y - 20, x + L, y + 20), 200, 340, col, 3)

def build_ext(morning=False):
    t = Toon(SW, SH, (10, 14, 40))
    if morning: t.vgrad((90, 110, 170), (250, 170, 140), 0, 900)
    else: t.vgrad((8, 10, 30), (40, 44, 86), 0, 900)
    r = np.random.default_rng(3)
    if not morning:
        for _ in range(140):
            x, y = r.uniform(0, SW), r.uniform(0, 600); s = r.uniform(1, 3); t.ell((x - s, y - s, x + s, y + s), (230, 230, 240), 0)
        t.ell((1900, 110, 2040, 250), (236, 234, 220), 2); t.lit("ellipse", (1780, 0, 2160, 370), (60, 60, 70))
    else:
        t.ell((1820, 640, 2080, 900), (255, 220, 160), 0); t.lit("ellipse", (1600, 450, 2300, 1100), (120, 80, 30))
    # sea + rocks
    t.rect((-10, 880, SW + 10, SH + 10), (20, 34, 60) if not morning else (90, 110, 150), 0)
    _water_lines(t, 1200, 900, 2400, 1300, (60, 80, 120) if not morning else (200, 190, 200), 30, 4)
    for (x, y, w_, h_) in ((1500, 1150, 300, 200), (1800, 1200, 400, 180), (2150, 1120, 300, 260), (1300, 1250, 220, 120)):
        t.poly([(x, y + h_), (x + w_ * 0.2, y + h_ * 0.2), (x + w_ * 0.6, y), (x + w_, y + h_ * 0.4), (x + w_ * 1.1, y + h_)], (40, 40, 50) if not morning else (90, 80, 90))
    # parking lot
    t.poly([(-10, 1000), (1400, 1000), (1550, SH + 10), (-10, SH + 10)], (40, 42, 50) if not morning else (100, 100, 110))
    for k in range(5): t.line([(120 + k * 260, 1080), (60 + k * 300, 1340)], (200, 200, 190), 5)
    # building
    CON, CON_D = ((96, 104, 124), (70, 76, 96)) if not morning else ((180, 176, 186), (140, 136, 150))
    t.rect((150, 330, 1500, 1010), CON, LW); t.rect((1180, 330, 1500, 1010), CON_D, 0); t.rect((150, 330, 1500, 1010), None)
    t.rect((120, 290, 1530, 340), shade(CON, 0.8), LW)
    # painted lighthouse mural
    t.poly([(300, 980), (340, 520), (420, 520), (460, 980)], (230, 230, 226))
    for k in range(4): t.poly([(300 + k * 5 + 8, 600 + k * 110), (452 - k * 5 - 8, 600 + k * 110), (450 - k * 5 - 8, 650 + k * 110), (302 + k * 5 + 8, 650 + k * 110)], (190, 50, 50), 0)
    t.rect((325, 460, 435, 525), (240, 220, 140), LW); t.poly([(315, 460), (380, 400), (445, 460)], (190, 50, 50))
    if not morning: t.lit("polygon", [(380, 490), (0, 330), (0, 650)], (70, 66, 40))
    # glass entrance
    GL = (40, 120, 170) if not morning else (120, 160, 190)
    t.rect((620, 600, 1080, 1010), GL, LW)
    for x in (735, 850, 965): t.line([(x, 600), (x, 1010)], INK, 4)
    t.line([(620, 760), (1080, 760)], INK, 4)
    if not morning: t.lit("rectangle", (600, 580, 1100, 1030), (40, 90, 120))
    # sign
    t.text((825, 380), "HARBORLIGHT AQUARIUM", 84, (200, 240, 250) if not morning else (40, 70, 100), font=K.FONT_SB, ow=2, anchor="ma")
    if not morning: t.lit("rectangle", (300, 370, 1350, 480), (40, 70, 80))
    t.poly([(1250, 520), (1350, 470), (1440, 520), (1350, 570)], (60, 160, 200)); t.poly([(1440, 520), (1480, 480), (1480, 560)], (60, 160, 200))
    # lamp post
    t.line([(1640, 1000), (1640, 520)], (30, 30, 36), 14); t.line([(1640, 520), (1720, 500)], (30, 30, 36), 10); t.rect((1700, 490, 1760, 520), (240, 220, 150) if not morning else (120, 120, 120), 3)
    if not morning: t.lit("polygon", [(1720, 520), (1600, 1010), (1880, 1010)], (70, 60, 30))
    return t.done(70)

def build_lobby(mode="n"):
    t = Toon(SW, SH, (20, 40, 60))
    t.vgrad((20, 46, 70), (30, 70, 90), 0, 1000)
    t.rect((-10, 1000, SW + 10, SH + 10), (60, 80, 92))
    for k in range(-6, 16): t.line([(1200 + k * 120, 1000), (1200 + k * 340 - 1500 * 0, SH)], (48, 66, 76), 3) if False else t.line([(k * 170, 1000), (k * 170 + (k * 170 - 1200) * 0.5, SH)], (50, 70, 80), 3)
    for y in (1060, 1140, 1240): t.line([(0, y), (SW, y)], (50, 70, 80), 2)
    # entrance doors
    t.rect((80, 260, 620, 1000), (150, 160, 170), LW)
    t.rect((110, 290, 590, 990), (12, 18, 40) if mode != "m" else (230, 190, 160), 3)
    t.line([(350, 290), (350, 990)], (150, 160, 170), 10)
    if mode == "m": t.lit("polygon", [(110, 290), (590, 290), (1300, 1350), (300, 1350)], (90, 70, 40))
    # posters
    for i, (x, col) in enumerate(((760, (40, 120, 160)), (1000, (160, 80, 60)))):
        t.rect((x, 420, x + 180, 680), col, LW); t.poly([(x + 30, 560), (x + 100, 520), (x + 160, 560), (x + 100, 600)], (230, 230, 220), 2)
    # ticket desk
    t.rect((1350, 760, 2200, 1010), (120, 80, 56), LW); t.rect((1330, 730, 2220, 770), (150, 104, 70), LW)
    t.text((1775, 840), "TICKETS", 70, (230, 220, 190), font=K.FONT_SB, anchor="ma")
    t.rect((1500, 520, 2050, 700), (24, 60, 90), LW)  # big wall tank behind desk
    for k in range(5): t.ell((1540 + k * 100, 580 + (k % 2) * 40, 1590 + k * 100, 610 + (k % 2) * 40), (230, 160, 60), 2)
    # whale skeleton
    BONE = (226, 220, 200)
    pts = [(420 + k * 90, 200 + 40 * math.sin(k / 18 * math.pi)) for k in range(19)]
    t.line(pts, BONE, 14)
    for i, (x, y) in enumerate(pts[2:17]):
        L = 220 * math.sin((i + 2) / 18 * math.pi) + 40
        t.arc((x - 50, y - L * 0.1, x + 50, y + L), 100, 260, BONE, 8)
    t.poly([(260, 170), (420, 150), (440, 260), (300, 300), (220, 240)], BONE)
    t.ell((330, 190, 360, 220), (20, 30, 40), 0)
    for x in (600, 1100, 1600): t.line([(x, 0), (x, 220)], (30, 40, 50), 3)
    if mode == "n":
        for x in (700, 1500, 2100): t.lit("ellipse", (x - 400, 700, x + 400, 1300), (10, 40, 60))
        t.lit("rectangle", (1500, 520, 2050, 700), (20, 70, 100))
        return t.done(70)
    if mode == "m": return t.done(60)
    for x in (300, 1300, 2200): t.rect((x - 40, 60, x + 40, 100), (255, 60, 50), 2); t.lit("ellipse", (x - 450, 0, x + 450, 900), (140, 20, 14))
    return done_dark(t, 0.32, 70)

MON = []  # monitor screen rects in OFFICE coords
def build_office(mode="n"):
    t = Toon(SW, SH, (60, 70, 70)); t.vgrad((62, 74, 76), (40, 48, 52), 0, 900)
    MON.clear()
    t.rect((640, 70, 1980, 780), (30, 32, 36), LW, 10)
    for r_ in range(3):
        for c in range(4):
            x0, y0 = 670 + c * 328, 95 + r_ * 226; t.rect((x0, y0, x0 + 310, y0 + 210), (16, 16, 18), LW, 6)
            MON.append((x0 + 14, y0 + 14, x0 + 296, y0 + 182))
            t.text((x0 + 155, y0 + 186), f"CAM {r_ * 4 + c + 1:02d}", 18, (150, 150, 150), anchor="ma")
    # rule card taped on the wall
    t.rect((240, 230, 560, 640), (240, 236, 220), LW); t.rect((250, 240, 550, 300), (180, 40, 40), 0)
    t.text((400, 248), "NIGHT RULES", 34, (250, 250, 250), anchor="ma")
    for k in range(7): t.line([(270, 340 + k * 40), (530 - (k % 3) * 40, 340 + k * 40)], (60, 60, 70), 6)
    for (x, y) in ((250, 225), (540, 225)): t.rect((x - 30, y - 12, x + 30, y + 14), (220, 216, 170), 0)
    # door
    t.rect((2080, 200, 2360, 1000), (90, 96, 100), LW); t.rect((2140, 280, 2300, 480), (20, 24, 30), 3); t.ell((2100, 600, 2140, 640), (200, 190, 120), 2)
    # desk
    t.rect((-10, 880, SW + 10, SH + 10), (110, 78, 54), LW); t.rect((-10, 880, SW + 10, 920), (140, 100, 70), LW)
    t.rect((150, 800, 420, 900), (226, 222, 206), LW, 12); t.rect((170, 760, 400, 810), (226, 222, 206), LW, 20)  # desk phone
    for k in range(3): t.rect((200 + k * 60, 830, 240 + k * 60, 860), (180, 176, 160), 2, 4)
    t.rect((950, 900, 1500, 1120), (230, 226, 210), LW, 6); t.line([(1225, 900), (1225, 1120)], INK, 3)  # log book
    for k in range(5): t.line([(980, 940 + k * 34), (1200, 940 + k * 34)], (140, 150, 180), 2); t.line([(1250, 940 + k * 34), (1470, 940 + k * 34)], (140, 150, 180), 2)
    t.rect((1700, 790, 1800, 900), (180, 50, 50), LW, 10); t.arc((1780, 810, 1840, 870), 270, 90, INK, 8)  # mug
    t.rect((20, 600, 120, 880), (60, 60, 66), LW, 8)  # coffee machine
    if mode == "n":
        t.lit("rectangle", (640, 70, 1980, 780), (30, 60, 70)); t.lit("ellipse", (500, 700, 2100, 1400), (30, 40, 40))
        return t.done(70)
    for x in (1200,): t.rect((x - 40, 20, x + 40, 50), (255, 60, 50), 2); t.lit("ellipse", (x - 900, -200, x + 900, 1000), (150, 24, 18))
    return done_dark(t, 0.3, 80)

JT = [(250, 180, 750, 1040), (950, 150, 1450, 1060), (1650, 180, 2150, 1040)]
def build_jelly(mode="n"):
    t = Toon(SW, SH, (10, 10, 30)); t.vgrad((12, 10, 34), (20, 16, 40))
    t.rect((-10, 1060, SW + 10, SH + 10), (30, 26, 50))
    for (x0, y0, x1, y1) in JT:
        t.rect((x0 - 20, y0 - 30, x1 + 20, y1 + 40), (40, 40, 60), LW, 30)
        t.rect((x0, y0, x1, y1), (30, 40, 110), 3, 20)
        t.lit("rectangle", (x0, y0, x1, y1), (40, 30, 90) if mode == "n" else (20, 10, 30))
        t.text(((x0 + x1) / 2, y1 + 6), "MOON JELLIES" if x0 < 900 else ("SEA NETTLES" if x0 < 1600 else "COMB JELLIES"), 24, (200, 200, 220), anchor="ma")
    for x in range(0, SW, 300): t.line([(x, 1200), (x + 200, 1200)], (60, 50, 80), 6)
    return t.done(80) if mode == "n" else done_dark(t, 0.4, 80)

def build_touch(stars_on_wall=False):
    t = Toon(SW, SH, (20, 50, 60)); t.vgrad((30, 70, 84), (20, 46, 60), 0, 800)
    for k in range(6): t.arc((k * 420 - 200, 300, k * 420 + 300, 500), 200, 340, (50, 100, 120), 8)  # wave mural
    t.rect((620, 120, 1780, 230), (240, 230, 190), LW, 10); t.text((1200, 145), "TOUCH POOL  -  TWO FINGERS, PLEASE!", 40, (40, 90, 120), anchor="ma")
    t.rect((-10, 780, SW + 10, SH + 10), (70, 90, 96))
    t.ell((300, 700, 2100, 1250), (120, 120, 116), LW); t.ell((360, 730, 2040, 1200), (20, 80, 100), LW)
    t.lit("ellipse", (360, 730, 2040, 1200), (20, 60, 70))
    for (x, y, s) in ((700, 980, 90), (1400, 1050, 120), (1100, 900, 70), (1800, 980, 90)): t.ell((x - s, y - s * 0.6, x + s, y + s * 0.6), (60, 70, 74), 3)
    def star(x, y, s, col, curl=0):
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5; rr = s if k % 2 == 0 else s * 0.42
            if curl and k % 2 == 0: rr *= 0.7
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        t.poly(pts, col, 3)
    cols = [(220, 100, 60), (200, 70, 120), (230, 160, 60), (180, 80, 60)]
    if stars_on_wall:
        for k in range(9): star(420 + k * 190, 770 + 18 * math.sin(k), 34, cols[k % 4], 1)
    else:
        for k, (x, y) in enumerate(((600, 900), (900, 1080), (1300, 960), (1650, 1100), (1900, 940))): star(x, y, 50, cols[k % 4])
    return t.done(70)

VP = (1200, 600)
def build_tunnel(mode="n"):
    bg = Toon(SW, SH, (10, 50, 80)); bg.vgrad((30, 110, 150) if mode == "n" else (4, 10, 20), (8, 40, 70) if mode == "n" else (2, 4, 10))
    r = np.random.default_rng(9)
    for _ in range(14):
        x = r.uniform(0, SW); bg.poly([(x - 60, SH), (x - 20, 700 + r.uniform(0, 300)), (x + 40, SH)], (20, 70, 80) if mode == "n" else (6, 14, 18), 0)  # kelp
    for k in range(5): bg.poly([(VP[0] - 400 + k * 200, 0), (VP[0] - 300 + k * 200, 0), (VP[0] - 100 + k * 100, 700), (VP[0] - 150 + k * 100, 700)], (40, 120, 150) if mode == "n" else (6, 12, 20), 0)
    for (x, w_) in ((200, 500), (1700, 600), (900, 300)): bg.ell((x, 1050, x + w_, 1500), (60, 70, 70) if mode == "n" else (10, 12, 14), 3)
    BG = bg.done(60) if mode == "n" else done_dark(bg, 1.0, 60)
    fg = Toon(SW, SH, sprite=True)
    RIB = (160, 176, 184) if mode == "n" else (60, 40, 40)
    for i in range(7):
        k = 0.62 ** i; w_, h_ = 1500 * k * 1.6, 1500 * k
        x0, y0 = VP[0] - w_ / 2, VP[1] - h_ * 0.62
        fg.arc((x0, y0, x0 + w_, y0 + h_ * 1.24), 180, 360, RIB, max(2, int(18 * k)))
        fg.line([(x0, y0 + h_ * 0.62), (x0, y0 + h_ * 0.62 + h_ * 0.4)], RIB, max(2, int(18 * k))); fg.line([(x0 + w_, y0 + h_ * 0.62), (x0 + w_, y0 + h_ * 0.62 + h_ * 0.4)], RIB, max(2, int(18 * k)))
    CARP = (40, 50, 90) if mode == "n" else (40, 16, 16)
    fg.poly([(-200, SH + 10), (VP[0] - 120, VP[1] + 140), (VP[0] + 120, VP[1] + 140), (SW + 200, SH + 10)], CARP)
    for s in (-1, 1):
        fg.line([(VP[0] + s * 130, VP[1] + 100), (VP[0] + s * 1500, SH - 160)], (90, 96, 110), 10)
        for k in range(8):
            u = 0.12 * k + 0.05; x = VP[0] + s * (130 + 1370 * u ** 1.3); y = VP[1] + 140 + (SH - VP[1] - 140) * u ** 1.3
            col = (160, 220, 255) if mode == "n" else (255, 50, 40)
            fg.ell((x - 8 - 14 * u, y - 6 - 8 * u, x + 8 + 14 * u, y + 6 + 8 * u), col, 0); fg.lit("ellipse", (x - 60, y - 40, x + 60, y + 40), shade(col, 0.4))
    rgb, m = fg.done(40)
    if mode != "n":
        rgb = np.clip(rgb.astype(np.float32) * 0.6, 0, 255).astype(np.uint8)
    return BG, (rgb, m)

TZ = (260, 130, 2140, 990)  # tank zero glass rect
def build_deep(mode="dark"):
    """mode: dark | lit | red | morning ; tank drawn EMPTY (water added dynamically)"""
    t = Toon(SW, SH, (14, 16, 22)); t.vgrad((24, 28, 36), (14, 16, 22), 0, 1000)
    x0, y0, x1, y1 = TZ
    t.rect((x0 - 40, y0 - 40, x1 + 40, y1 + 30), (60, 64, 72), LW, 8)
    t.rect((x0, y0, x1, y1), (22, 26, 30), LW)
    for k in range(9): t.line([(x0 + 20, y0 + 90 * k + 40), (x1 - 20, y0 + 90 * k + 40)], (30, 34, 40), 2)  # dry concrete back wall
    t.rect((x0, y1 - 60, x1, y1), (40, 40, 44), 0)
    for (x, y) in ((500, 300), (1700, 500), (1100, 250), (900, 700)): t.line([(x, y), (x + 60, y + 90), (x + 40, y + 170)], (40, 44, 50), 3)  # cracks
    t.rect((x0 + 400, y0 - 38, x1 - 400, y0 - 4), (70, 74, 84), 0); t.text(((x0 + x1) / 2, y0 - 36), "TANK 0  -  DEEP SEA", 26, (170, 170, 176), anchor="ma")
    t.rect((-10, 1020, SW + 10, SH + 10), (34, 36, 42))
    for k in range(9): t.line([(k * 300, 1020), (k * 300 + (k * 300 - 1200) * 0.6, SH)], (44, 46, 52), 3)
    # fiberglass whale model (left)
    t.poly([(-100, 900), (100, 760), (380, 740), (520, 800), (560, 880), (380, 960), (100, 980)], (70, 90, 110))
    t.poly([(-100, 900), (100, 760), (380, 740), (520, 800), (560, 880), (380, 960), (100, 980)], None); t.ell((420, 800, 450, 830), INK, 0)
    # sign stand + stanchions + bench
    t.line([(1200, 1130), (1200, 920)], (40, 40, 44), 10); t.rect((1040, 800, 1360, 930), (230, 210, 80), LW, 6)
    t.text((1200, 815), "CLOSED FOR", 42, (30, 30, 30), anchor="ma"); t.text((1200, 865), "RENOVATION", 42, (30, 30, 30), anchor="ma")
    for x in (700, 1700): t.line([(x, 1200), (x, 1000)], (200, 170, 60), 12); t.ell((x - 20, 980, x + 20, 1010), (200, 170, 60), 2)
    t.rect((1780, 1080, 2240, 1130), (120, 90, 60), LW); t.line([(1820, 1130), (1820, 1220)], INK, 12); t.line([(2200, 1130), (2200, 1220)], INK, 12)
    for x in (600, 1200, 1800): t.rect((x - 120, 0, x + 120, 30), (200, 210, 200) if mode == "lit" else (60, 60, 64), 3)
    if mode == "lit":
        for x in (600, 1200, 1800): t.lit("polygon", [(x - 120, 30), (x + 120, 30), (x + 500, SH), (x - 500, SH)], (60, 70, 60))
        return t.done(70)
    if mode == "morning":
        t.lit("ellipse", (200, 100, 2200, 1300), (40, 50, 50)); return t.done(70)
    if mode == "red":
        t.rect((1160, 40, 1240, 70), (255, 60, 50), 2); t.lit("ellipse", (300, -300, 2100, 1100), (130, 20, 14)); return done_dark(t, 0.3, 80)
    t.lit("ellipse", (600, 300, 1800, 1300), (14, 20, 26)); return done_dark(t, 0.45, 80)

def handprints():
    t = Toon(SW, SH, sprite=True); r = np.random.default_rng(12)
    for _ in range(26):
        x, y = r.uniform(TZ[0] + 80, TZ[2] - 80), r.uniform(TZ[1] + 60, TZ[3] - 200); a = r.uniform(-0.5, 0.5)
        c = (150, 170, 176)
        t.ell((x - 34, y - 26, x + 34, y + 40), c, 0)
        for f in range(4):
            aa = a - 0.5 + f * 0.33; t.line([(x + math.sin(aa) * 20, y - math.cos(aa) * 10), (x + math.sin(aa) * 110, y - math.cos(aa) * 120)], c, 12)
    rgb, m = t.done(); return rgb, m * 0.42
def footprints():
    t = Toon(SW, SH, sprite=True)
    for k in range(9):
        x = 900 + k * 140 + (40 if k % 2 else -40); y = 1050 + k * 30
        t.ell((x - 26, y - 14, x + 26, y + 30), (110, 130, 140), 0)
        for f in range(6): t.line([(x - 22 + f * 9, y - 12), (x - 30 + f * 12, y - 44)], (110, 130, 140), 6)
    rgb, m = t.done(); return rgb, m * 0.55

def build_gift(mode="n"):
    t = Toon(SW, SH, (40, 46, 60)); t.vgrad((50, 60, 80), (34, 40, 54), 0, 1000)
    t.rect((-10, 1020, SW + 10, SH + 10), (70, 66, 70))
    for sx in (100, 900, 1700):
        t.rect((sx, 250, sx + 650, 1030), (130, 96, 70), LW)
        for sh_ in range(4):
            y = 400 + sh_ * 180; t.rect((sx + 10, y, sx + 640, y + 18), (160, 120, 86), 2)
            for k in range(5):
                x = sx + 40 + k * 120
                if sh_ % 2 == 0:  # plush sharks
                    t.poly([(x, y - 10), (x + 40, y - 70), (x + 100, y - 40), (x + 110, y - 10)], (130, 150, 170)); t.poly([(x + 40, y - 60), (x + 55, y - 100), (x + 70, y - 55)], (110, 130, 150))
                    t.ell((x + 20, y - 46, x + 30, y - 36), INK, 0)
                else:  # snow globes
                    t.ell((x + 10, y - 110, x + 100, y - 20), (170, 210, 230), 3); t.rect((x + 20, y - 30, x + 90, y), (90, 60, 40), 3); t.ell((x + 40, y - 80, x + 70, y - 50), (230, 120, 60), 0)
    t.text((1200, 120), "GIFT SHOP", 80, (230, 220, 200), font=K.FONT_SB, anchor="ma")
    if mode == "n": t.lit("ellipse", (300, 200, 2100, 1200), (30, 30, 40)); return t.done(70)
    t.rect((1160, 20, 1240, 50), (255, 60, 50), 2); t.lit("ellipse", (300, -300, 2100, 1100), (140, 22, 16))
    return done_dark(t, 0.3, 80)

def build_door(mode="red"):
    t = Toon(SW, SH, (50, 50, 56)); t.vgrad((70, 70, 76), (44, 44, 50))
    t.rect((-10, 1080, SW + 10, SH + 10), (56, 56, 60))
    for k in range(6): t.line([(0, 150 + k * 160), (SW, 150 + k * 160)], (60, 60, 66), 3)
    t.rect((880, 220, 1520, 1090), (120, 126, 134), LW, 6); t.rect((920, 260, 1480, 1090), (150, 156, 164), LW)
    t.rect((1130, 330, 1270, 470), (20, 22, 28), 3)
    t.rect((960, 700, 1440, 760), (190, 196, 200), LW, 14)
    t.text((1200, 140), "STAFF EXIT", 60, (230, 230, 230), anchor="ma")
    t.rect((1600, 600, 1700, 760), (40, 40, 44), LW, 6); t.ell((1638, 620, 1662, 644), (255, 40, 30), 0)
    for k in range(3):
        for j in range(3): t.rect((1615 + j * 26, 660 + k * 28, 1635 + j * 26, 680 + k * 28), (120, 120, 126), 0)
    t.poly([(1150, 1090), (1250, 1090), (1270, 1350), (1130, 1350)], (40, 40, 44), 0)
    if mode == "red":
        t.rect((1160, 40, 1240, 70), (255, 60, 50), 2); t.lit("ellipse", (300, -300, 2100, 1100), (150, 22, 16)); t.lit("ellipse", (1580, 560, 1720, 700), (200, 20, 10))
        return done_dark(t, 0.32, 80)
    return t.done(70)

def build_card():
    t = Toon(SW, SH, (110, 78, 54)); t.vgrad((120, 86, 60), (96, 66, 46))
    for k in range(12): t.line([(0, 60 + k * 110), (SW, 80 + k * 110)], (100, 70, 50), 3)
    t.poly([(560, 80), (1880, 60), (1900, 1290), (540, 1300)], (244, 240, 226), LW)
    t.poly([(580, 100), (1860, 82), (1862, 220), (582, 236)], (180, 40, 40), 0)
    t.text((1220, 120), "NIGHT GUARD RULES", 78, (250, 246, 240), anchor="ma")
    rows = [("1.", "The lights in the DEEP HALL stay OFF", "after midnight. Do not turn them on."),
            ("2.", "TANK ZERO is empty. If there is anything", "inside Tank Zero, do NOT write it in the log."),
            ("3.", "If you see a VISITOR at the glass after closing,", "do not speak to them. Do not let them see you looking."),
            ("", "Walk away slowly. DO NOT RUN.", "")]
    y = 300
    for n_, a, b in rows:
        t.text((640, y), n_, 50, (180, 40, 40)); t.text((720, y), a, 38, (30, 30, 40), font=K.FONT); t.text((720, y + 58), b, 38, (30, 30, 40), font=K.FONT); y += 200
    t.text((1220, 1180), "Questions?  Call Walt:  555-0148", 40, (90, 90, 100), font=K.FONT, anchor="ma")
    t.lit("ellipse", (300, -200, 1600, 700), (40, 40, 40))
    return t.done(80)

def build_log(late=False):
    t = Toon(SW, SH, (110, 78, 54)); t.vgrad((120, 86, 60), (96, 66, 46))
    t.poly([(300, 120), (1180, 160), (1190, 1300), (280, 1300)], (236, 232, 216), LW); t.poly([(1180, 160), (2080, 110), (2110, 1290), (1190, 1300)], (240, 236, 220), LW)
    for k in range(22):
        y = 260 + k * 48; t.line([(320, y), (1170, y + 4)], (150, 160, 190), 2); t.line([(1200, y + 4), (2080, y)], (150, 160, 190), 2)
    t.text((735, 180), "NIGHT LOG", 44, (60, 60, 80), anchor="ma")
    im = t.done(70)
    pil = Image.fromarray(im); d = ImageDraw.Draw(pil)
    if not late:
        f = ImageFont.truetype(HAND_R, 40)
        for k, s in enumerate(("10:05 PM  Rounds - all quiet", "11:00 PM  Rounds - all quiet", "12:00 AM  all quiet", "1:00 AM   all quiet")):
            d.text((340, 222 + k * 96), s, font=f, fill=(30, 40, 110))
    else:
        r = np.random.default_rng(5)
        for k in range(22):
            col, kk = (0, k) if k < 11 else (1, k - 11)
            mess = k / 21
            f = ImageFont.truetype(HAND_F if mess > 0.4 else HAND_R, int(40 + 16 * mess))
            tile = Image.new("RGBA", (900, 90), (0, 0, 0, 0)); ImageDraw.Draw(tile).text((10, 10), "Quiet night." if mess < 0.7 else "QUIET NIGHT", font=f, fill=(30, 40, 110, 255) if mess < 0.8 else (110, 20, 30, 255))
            tile = tile.rotate(r.uniform(-14, 14) * mess, expand=True, resample=Image.BICUBIC)
            x = (340 if col == 0 else 1230) + int(r.uniform(-30, 120) * mess); y = 214 + kk * 96 + int(r.uniform(-12, 12) * mess)
            pil.paste(tile, (x, y), tile)
    return np.array(pil)

# ---------------------------------------------------------------- CCTV look
CC_Y, CC_X = np.mgrid[0:K.H, 0:K.W]
SCAN = (0.86 + 0.14 * (CC_Y % 4 < 2)).astype(np.float32)[..., None]
@functools.lru_cache(maxsize=256)
def cc_label(cam, place, clock):
    img = Image.new("RGBA", (K.W, K.H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); f = ImageFont.truetype(K.FONT_B, 40)
    d.text((60, 50), f"CAM {cam:02d}  {place}", font=f, fill=(230, 230, 230, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    d.text((K.W - 60, 50), clock, font=f, fill=(230, 230, 230, 255), anchor="ra", stroke_width=2, stroke_fill=(0, 0, 0, 255))
    d.ellipse((60, 120, 90, 150), fill=(230, 30, 30, 255)); d.text((104, 112), "REC", font=f, fill=(230, 230, 230, 255))
    a = np.array(img); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255

def cctv(fr, t, cam, place, clock, rec=True):
    g = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY).astype(np.float32)
    out = np.stack([g * 0.78, g * 0.98, g * 0.86], -1) * SCAN
    out = np.clip(out + np.random.default_rng(int(t * 30)).normal(0, 9, (K.H // 4, K.W // 4, 1)).repeat(4, 0).repeat(4, 1), 0, 255).astype(np.uint8)
    rgb, m = cc_label(cam, place, clock)
    if not rec or int(t * 1.5) % 2 == 0: m = m.copy(); m[110:160, 50:100] = 0
    return blend(out, rgb, m)

def clock_str(base_h, base_m, base_s, t_rel):
    s = base_h * 3600 + base_m * 60 + base_s + int(t_rel); h = (s // 3600) % 24; ampm = "AM" if h < 12 else "PM"; hh = h % 12 or 12
    return f"{hh:02d}:{(s // 60) % 60:02d}:{s % 60:02d} {ampm}"

def sepia(fr):
    g = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY).astype(np.float32)
    return np.clip(np.stack([g * 1.05 + 20, g * 0.9 + 10, g * 0.7], -1), 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- title card
@functools.lru_cache(maxsize=1)
def title_bg():
    return cv2.resize(build_deep("dark"), (K.W, K.H))
def title_card(u):
    bg = (cv2.GaussianBlur(title_bg(), (0, 0), 9).astype(np.float32) * 0.35).astype(np.uint8)
    img = Image.fromarray(bg); d = ImageDraw.Draw(img)
    f0 = ImageFont.truetype(K.FONT_B, 40); f1 = ImageFont.truetype(K.FONT_SB, 120); f2 = ImageFont.truetype(K.FONT_B, 40)
    d.text((K.W / 2, 330), "NIGHT SHIFT TALES", font=f0, fill=(210, 30, 30), anchor="ma")
    d.text((K.W / 2, 420), "The Visitor at", font=f1, fill=(230, 236, 240), anchor="ma", stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((K.W / 2, 560), "Tank Zero", font=f1, fill=(120, 220, 230), anchor="ma", stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((K.W / 2, 760), "an original animated horror story", font=f2, fill=(180, 180, 190), anchor="ma")
    fr = np.array(img)
    a = min(1, u / 0.5)
    return K.fade(fr, a)

# ---------------------------------------------------------------- build everything once
EXT_N, EXT_M = build_ext(False), build_ext(True)
LOBBY = {m: build_lobby(m) for m in ("n", "r", "m")}
OFFICE = {m: build_office(m) for m in ("n", "r")}
JELLY = {m: build_jelly(m) for m in ("n",)}
TOUCH = {False: build_touch(False), True: build_touch(True)}
TUN = {m: build_tunnel(m) for m in ("n", "r")}
DEEP = {m: build_deep(m) for m in ("dark", "lit", "red", "morning")}
HANDS, FEET = handprints(), footprints()
GIFT = {m: build_gift(m) for m in ("n", "r")}
DOOR = {m: build_door(m) for m in ("red", "n")}
CARD = build_card(); LOG0, LOG1 = build_log(False), build_log(True)

def build_home():
    t = Toon(SW, SH, (20, 20, 28)); t.vgrad((30, 30, 40), (18, 18, 24))
    t.rect((1500, 200, 2050, 800), (60, 60, 70), LW); t.rect((1530, 230, 2020, 770), (20, 30, 60), 3)
    t.line([(1775, 230), (1775, 770)], (60, 60, 70), 10); t.line([(1530, 500), (2020, 500)], (60, 60, 70), 10)
    t.ell((1850, 280, 1950, 380), (220, 220, 210), 0); t.lit("polygon", [(1530, 230), (2020, 230), (1700, 1350), (1000, 1350)], (20, 24, 40))
    t.rect((300, 300, 560, 620), (120, 90, 60), LW); t.rect((330, 330, 530, 590), (150, 140, 120), 2)  # framed old photo: a diver
    t.ell((390, 380, 470, 460), (60, 150, 170), 3); t.rect((380, 460, 480, 580), (30, 30, 36), 2)
    t.rect((-10, 1000, SW + 10, SH + 10), (40, 34, 30))
    t.line([(800, 1000), (800, 640)], (50, 40, 30), 10); t.poly([(700, 640), (900, 640), (860, 540), (740, 540)], (200, 170, 110)); t.lit("ellipse", (400, 300, 1200, 1100), (90, 70, 30))
    return t.done(70)
HOME = build_home()

@functools.lru_cache(maxsize=16)
def walt_phone(eyes="open", mouth="closed", look=(0, 0)):
    rgb, m = walt(eyes, mouth, look); t = Toon(NW, NH, sprite=True); t.smooth = True; cx, cy = 380, 420
    X = lambda x: cx + x; Y = lambda y: cy + y; pt = lambda pts: [(X(x), Y(y)) for x, y in pts]
    t.rect((X(150), Y(-120), X(232), Y(170)), (30, 30, 34), LW, 30)
    t.poly(pt([(130, 40), (230, 0), (290, 60), (280, 200), (190, 230), (140, 160)]), WSK)
    r2, m2 = t.done(); return blend(rgb, r2, m2), np.maximum(m, m2)

@functools.lru_cache(maxsize=4)
def walt_black():
    rgb, m = walt("open", "closed"); rgb = rgb.copy()
    for ex in (-72, 72): cv2.ellipse(rgb, (380 + ex, 420 - 40), (44, 38), 0, 0, 360, (6, 6, 10), -1, cv2.LINE_AA)
    return rgb, m
