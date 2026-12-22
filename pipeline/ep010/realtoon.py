"""'Realtoon' character style (owner reference, Dec 2026): realistic adult proportions, thin clean black outlines,
flat muted colors, big pale eyes with small dot pupils and dark tired rings, small realistic nose with nostrils,
colored lips, hair drawn as masses with strand lines, collarbones/neck lines, clothing folds.
Shadows are only painted by hand in natural places (under hair, under chin, clothing folds) - no automatic face shading.

person(st, pose, eyes, mouth, look, brows) -> (rgb, mask) sprite 1000 x 1400, waist-up; head center (500, 400)."""
import functools, math, numpy as np, cv2
from dataclasses import dataclass
from PIL import Image, ImageDraw
from toonkit import Toon, shade
from PIL import Image, ImageDraw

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
    tired: bool = False             # dark rings around the eyes (only for creepy/haunted moments)
    build: str = "average"          # slim | average | athletic | buff | curvy | heavy  - every character gets their own body
    chest_k: float = 1.0            # chest/bust size
    hip_k: float = 1.0
    shoulder_k: float = 1.0
    cap: tuple = None
    glasses: bool = False
    beard: tuple = None             # (ep009) trimmed full beard colour
    temples: tuple = None           # (ep009) gray at the temples colour
    earrings: tuple = None          # (ep010) hoop earring colour (gold hoops)
    apron: tuple = None             # (ep010) stylist apron colour (bib apron with neck straps + front pocket)

class RT(Toon):
    """Toon + a soft hand-painted shadow layer (blurred, multiplied in at done())"""
    def __init__(self, w, h):
        super().__init__(w, h, sprite=True); self.sh = Image.new("L", (w * 2, h * 2), 0); self.shd = ImageDraw.Draw(self.sh)
    def shadow(self, pts, k=110):
        self.shd.polygon([(x * 2, y * 2) for x, y in pts], fill=k)
    def finish(self, blur=1.2):
        rgb, m = self.done(glow_k=30)
        s = np.array(self.sh.resize((self.w, self.h), Image.BILINEAR)).astype(np.float32) / 255
        s = cv2.GaussianBlur(s, (0, 0), blur) * m
        rgb = (rgb.astype(np.float32) * (1 - 0.34 * s)[..., None]).astype(np.uint8)
        return rgb, m

def _sk(c, k): return shade(c, k)

def _loc(t, pts, w, col):
    """(ep010) one loc: a thick rope with an ink edge and little segment marks along it"""
    from toonkit import chaikin as _ch
    q = _ch(pts, 2, closed=False); w = int(w)
    t.line(q, INK, w + 4); t.line(q, col, w)
    for k in range(2, len(q) - 1, 3):
        (x0, y0), (x1, y1) = q[k - 1], q[k + 1]; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L; x, y = q[k]
        t.line([(x - nx * w * 0.45, y - ny * w * 0.45), (x + nx * w * 0.45, y + ny * w * 0.45)], shade(col, 0.55), 1)
    t.line(q, tuple(min(255, int(v * 1.35) + 12) for v in col), max(1, w // 6))

def _scissors(t, x, y, ang, op=1.0, s=1.0, steel=(200, 204, 212)):
    """(ep010) hair-cutting shears at (x, y) = the pivot screw; ang = blade direction (deg); op 0 closed .. 1 open"""
    a = math.radians(ang); sm = t.smooth; t.smooth = False
    for k, sg in ((0, 1), (1, -1)):
        b = a + sg * math.radians(9 * op); ca, sa = math.cos(b), math.sin(b); nx, ny = -sa, ca
        tip = (x + ca * 120 * s, y + sa * 120 * s)
        t.poly([(x + nx * 7 * s, y + ny * 7 * s), tip, (x - nx * 5 * s, y - ny * 5 * s)], steel, 2, INK)
        t.line([(x + nx * 3 * s, y + ny * 3 * s), (tip[0] - ca * 10, tip[1] - sa * 10)], (250, 250, 255), 1)
        hb = a + math.pi + sg * math.radians(18 + 10 * op); hx, hy = x + math.cos(hb) * 46 * s, y + math.sin(hb) * 46 * s
        t.line([(x, y), (hx, hy)], INK, int(9 * s)); t.line([(x, y), (hx, hy)], steel, int(5 * s))
        t.ell((hx - 15 * s, hy - 12 * s, hx + 15 * s, hy + 12 * s), None, int(6 * s), INK); t.ell((hx - 14 * s, hy - 11 * s, hx + 14 * s, hy + 11 * s), None, int(3 * s), steel)
    t.ell((x - 5 * s, y - 5 * s, x + 5 * s, y + 5 * s), (90, 90, 96), 1, INK)
    t.smooth = sm

@functools.lru_cache(maxsize=160)
def person(st: Look, pose="idle", eyes="open", mouth="closed", look=(0.0, 0.0), brows="neutral", full=False):
    """pose: idle | phone | hand_cheek | scared | flash ; eyes: open | wide | half | closed | down ;
    mouth: closed | open | talk | gasp | smile | grim ; brows: neutral | worried | angry | raised"""
    W_, H_ = 1000, 1400; t = RT(W_, H_); t.smooth = True; cx, cy = 500, 400
    X = lambda x: cx + x; Y = lambda y: cy + y; P = lambda pts: [(X(x), Y(y)) for x, y in pts]
    f = st.female; sk = st.skin; skd = _sk(sk, 0.8)
    from rt2 import spline as _spl
    HAND = [(-22, 46), (-26, 6), (-24, -22), (-25, -58), (-20, -66), (-14, -60), (-12, -28), (-9, -68), (-3, -76), (3, -68), (2, -30),
            (5, -66), (11, -72), (16, -64), (13, -28), (16, -52), (21, -56), (25, -49), (22, -14), (30, -12), (40, -30), (46, -26), (38, 4), (24, 36), (8, 50)]
    def _hand(x, y, s=1.0, rot=0.0, side=1):
        a = math.radians(rot); T = lambda u, v: (x + side * (u * math.cos(a) - v * math.sin(a)) * s, y + (u * math.sin(a) + v * math.cos(a)) * s)
        sm = t.smooth; t.smooth = False
        t.poly(_spl([T(u, v) for u, v in HAND]), sk, FINE, INK)
        t.line(_spl([T(-14, 14), T(4, 22), T(20, 12)], False), _sk(sk, 0.62), 1)
        t.smooth = sm
    def hand_down(x, y, s, size): _hand(x, y, size, 180 + s * 4, -s)
    # ---------------- back hair (behind body)
    if st.hair_style == "locs_up":   # (ep010) a few locs escaping the updo, hanging behind the head to the shoulders
        for k_, (x0, x1, y1) in enumerate(((-70, -146, 40), (-40, -134, 90), (60, 140, 60), (90, 156, 10))):
            col_ = st.hair if k_ % 2 == 0 else (st.hair_streak or st.hair)
            _loc(t, P([(x0, -300), (x0 * 1.6, -150), (x1, 20), (x1 * 1.04, y1)]), 15, col_)
    if st.hair_style == "long":
        t.poly(P([(-150, -120), (-176, 120), (-204, 300), (-212, 420), (-186, 450), (-166, 428), (-140, 462), (-110, 436), (110, 436), (140, 462), (166, 428), (186, 450), (212, 420), (204, 300), (176, 120), (150, -120)]), st.hair, LINE, INK)
    # ---------------- torso / clothes: gendered proportions, waist, chest, arms with shoulders + elbows
    if f: B = dict(sho=150, dlt=172, pit=124, chest=138, waist=106, hip=150, eo=186, ei=150, wo=200, wi=160)
    else: B = dict(sho=214, dlt=242, pit=178, chest=194, waist=164, hip=170, eo=252, ei=200, wo=258, wi=206)
    BUILDS = {  # multipliers: shoulders, chest, waist, hips, arm thickness
        "slim": (0.92, 0.9, 0.9, 0.92, 0.85), "average": (1, 1, 1, 1, 1), "athletic": (1.04, 1.04, 0.96, 0.98, 1.08),
        "buff": (1.16, 1.18, 0.98, 1.0, 1.35), "curvy": (0.98, 1.04, 0.98, 1.1, 1.02), "heavy": (1.08, 1.14, 1.3, 1.2, 1.2)}
    ks, kc, kw, kh, ka = BUILDS.get(st.build, BUILDS["average"])
    ks *= st.shoulder_k; kc *= st.chest_k; kh *= st.hip_k
    for k_ in ("sho", "dlt", "pit"): B[k_] = B[k_] * ks
    B["chest"] *= kc * ks; B["waist"] *= kw; B["hip"] *= kh
    aw = (B["eo"] - B["ei"]) * ka                                     # arm thickness (never thinned)
    for k_ in ("eo", "wo"): B[k_] = B[k_] * ks + (aw - (B["eo"] - B["ei"])) * 0.5
    push = max(0.0, B["waist"] + 24 - (B["eo"] - aw), B["hip"] * 0.92 - (B["wo"] - aw * 0.9))   # arms hang clear of the waist/hips
    B["eo"] += push; B["wo"] += push * 1.1
    B["ei"] = B["eo"] - aw; B["wi"] = B["wo"] - aw * 0.9; B["aw"] = aw
    sw = B["sho"]; TOPC = st.top
    hm = (B["waist"] + B["hip"]) / 2
    tor = P([(-64, 205), (-sw + 26, 232), (-sw, 280), (-B["chest"], 380), (-B["chest"] * 1.01, 440), (-B["chest"] + 6, 500), (-B["waist"], 670), (-hm, 780), (-B["hip"], 880), (-B["hip"] + 4, 1000),
             (B["hip"] - 4, 1000), (B["hip"], 880), (hm, 780), (B["waist"], 670), (B["chest"] - 6, 500), (B["chest"] * 1.01, 440), (B["chest"], 380), (sw, 280), (sw - 26, 232), (64, 205)])
    if full:
        hh = hm * 1.04
        tor = P([(-64, 205), (-sw + 26, 232), (-sw, 280), (-B["chest"], 380), (-B["chest"] * 1.01, 440), (-B["chest"] + 6, 500), (-B["waist"], 670), (-hh, 790), (-hh - 4, 846), (-hh * 0.5, 862), (0, 866),
                 (hh * 0.5, 862), (hh + 4, 846), (hh, 790), (B["waist"], 670), (B["chest"] - 6, 500), (B["chest"] * 1.01, 440), (B["chest"], 380), (sw, 280), (sw - 26, 232), (64, 205)])
    t.poly(tor, TOPC, LINE, INK)
    t.shadow(P([(B["chest"] * 0.5, 300), (B["chest"], 380), (B["chest"] - 4, 480), (B["waist"], 680), (B["hip"], 960), (B["hip"], 1000), (B["hip"] * 0.55, 1000), (B["waist"] * 0.55, 680), (B["chest"] * 0.55, 480)]), 120)
    if f:   # bust: two under-curves + small shadow crescents (size follows chest_k / build); waist pull lines
        bk = st.chest_k * (0.96 if st.build == "curvy" else 1.12 if st.build == "heavy" else 0.85 if st.build == "slim" else 1.0); by_ = 40 * (bk - 1)
        for s in (-1, 1):
            # rounded form: outer contour, under-curve, highlight on the upper surface, crisp shadow beneath (clothed)
            t.poly(P([(s * 40, 404), (s * 96 * bk, 400), (s * 120 * bk, 436), (s * 112 * bk, 480 + by_), (s * 72 * bk, 500 + by_), (s * 30, 486 + by_), (s * 22, 444)]), _sk(TOPC, 1.06), 0)
            t.line(P([(s * 92 * bk, 398), (s * 122 * bk, 432), (s * 116 * bk, 476 + by_), (s * 74 * bk, 500 + by_), (s * 28, 486 + by_)]), _sk(TOPC, 0.62) if st.build == "curvy" else INK, FINE)
            t.poly(P([(s * 54, 416), (s * 86 * bk, 412), (s * 100 * bk, 432), (s * 70, 438)]), _sk(TOPC, 1.07), 0)   # highlight (subtle)
            t.shadow(P([(s * 116 * bk, 470 + by_), (s * 74 * bk, 500 + by_), (s * 28, 488 + by_), (s * 70 * bk, 516 + by_), (s * 112 * bk, 500 + by_)]), 110)
            t.shadow(P([(s * 116 * bk, 440), (s * 122 * bk, 470), (s * 112 * bk, 500 + by_), (s * 100 * bk, 470)]), 60)   # side of the form
            t.line(P([(s * 118 * bk, 446), (s * 150, 360)]), _sk(TOPC, 0.7), 1)   # fabric tension toward the shoulder
        t.line(P([(0, 446), (0, 492 + by_)]), _sk(TOPC, 0.6), 1)   # center fold
        for s in (-1, 1): t.line(P([(s * (B["waist"] - 2), 640), (s * (B["waist"] - 30), 690)]), INK, 1)
    else:   # broad flat chest: pec lines + small shadows
        for s in (-1, 1):
            if st.build in ("buff", "athletic"):   # defined pecs + ab hint
                pk = 1.0 if st.build == "athletic" else 1.15
                t.line(P([(s * 176 * pk, 360), (s * 150 * pk, 440), (s * 80, 462), (s * 10, 450)]), INK, FINE)
                t.shadow(P([(s * 168 * pk, 430), (s * 80, 462), (s * 12, 452), (s * 70, 482), (s * 160 * pk, 462)]), 130)
                t.line(P([(0, 470), (0, 640)]), _sk(TOPC, 0.7), 1)
                for k_ in range(2): t.line(P([(-50, 540 + k_ * 70), (50, 540 + k_ * 70)]), _sk(TOPC, 0.78), 1)
            else:
                t.line(P([(s * 150, 410), (s * 100, 428), (s * 40, 430), (s * 10, 422)]), INK, 1)
                t.shadow(P([(s * 150, 412), (s * 100, 430), (s * 40, 432), (s * 12, 424), (s * 40, 446), (s * 100, 446), (s * 150, 428)]), 100)
    if st.top_style in ("tshirt", "sweater"):
        t.arc((X(-78), Y(170), X(78), Y(262)), 10, 170, INK, FINE); t.arc((X(-70), Y(186), X(70), Y(250)), 10, 170, _sk(st.top, 0.7), FINE)  # crew neck seam
        t.line(P([(-B["hip"] + 6, 900), (B["hip"] - 6, 900)]), _sk(TOPC, 0.6), 1)  # hem
    if st.top_style == "hoodie":   # (ep009) open zip hoodie over a colored tee (top2): hood roll, zipper edges, drawstrings, pocket
        tc = st.top2; hdc = _sk(TOPC, 0.86)
        t.poly(P([(-60, 236), (60, 236), (76, 1000), (-76, 1000)]), tc, FINE, INK)                       # the tee showing in the opening
        t.arc((X(-58), Y(196), X(58), Y(262)), 10, 170, _sk(tc, 0.7), FINE)                              # tee neckline
        for s_ in (-1, 1):
            t.line(P([(s_ * 58, 236), (s_ * 76, 1000)]), INK, FINE); t.line(P([(s_ * 64, 240), (s_ * 82, 1000)]), (150, 150, 156), 2)   # zipper tape
            t.poly(P([(s_ * 60, 200), (s_ * 140, 214), (s_ * 172, 250), (s_ * 120, 270), (s_ * 66, 250)]), hdc, FINE, INK)         # hood roll around the neck
            t.line(P([(s_ * 72, 262), (s_ * 78, 420)]), (232, 228, 220), 3); t.ell((X(s_ * 78 - 6), Y(414), X(s_ * 78 + 6), Y(432)), (180, 176, 170), 1, INK)  # drawstring + tip
        for s_ in (-1, 1): t.poly(P([(s_ * 80, 760), (s_ * (B["waist"] + 8), 770), (s_ * (B["hip"] - 10), 900), (s_ * 86, 900)]), _sk(TOPC, 0.94), 1, INK)   # pocket halves
        t.line(P([(-B["hip"] + 6, 940), (B["hip"] - 6, 940)]), _sk(TOPC, 0.6), 1)
    if st.top_style in ("jacket", "coat"):
        t.smooth = False
        t.poly(P([(-62, 205), (0, 330), (62, 205)]), st.top2, FINE, INK)
        t.poly(P([(-74, 208), (-6, 350), (-30, 420), (-96, 300), (-122, 292), (-106, 240)]), _sk(st.top, 0.9), FINE, INK)
        t.poly(P([(74, 208), (6, 350), (30, 420), (96, 300), (122, 292), (106, 240)]), _sk(st.top, 0.82), FINE, INK)
        t.line(P([(0, 350), (0, 1000)]), INK, FINE)
        t.line(P([(4, 350), (4, 1000)]), _sk(TOPC, 0.62), 1)
        if st.top_style == "jacket": t.poly(P([(-6, 420), (8, 420), (8, 452), (-6, 452)]), (150, 150, 156), 1, INK)    # zipper pull
        for s_ in ((-1, 1) if st.top_style == "jacket" else ()):
            px = s_ * 70
            t.poly(P([(px - 44, 470), (px + 44, 470), (px + 44, 560), (px - 44, 560)]), _sk(TOPC, 0.97), 1, INK)   # chest pocket
            t.poly(P([(px - 48, 462), (px + 48, 462), (px + 46, 494), (px - 46, 494)]), _sk(TOPC, 0.9), 1, INK)    # flap
            t.shadow(P([(px - 46, 494), (px + 46, 494), (px + 44, 506), (px - 44, 506)]), 120)
            t.poly(P([(s_ * (sw - 70), 240), (s_ * (sw - 10), 262), (s_ * (sw - 16), 282), (s_ * (sw - 76), 258)]), _sk(TOPC, 0.88), 1, INK)   # shoulder strap
            t.ell((X(s_ * (sw - 66) - 6), Y(246), X(s_ * (sw - 66) + 6), Y(258)), (150, 150, 156), 1, INK)
        if st.badge:
            t.poly(P([(-112, 380), (-80, 374), (-76, 414), (-94, 430), (-114, 414)]), (190, 192, 196), FINE, INK)
        if st.top_style == "coat":
            for k in range(3): t.ell((X(-10), Y(520 + k * 140), X(10), Y(538 + k * 140)), (40, 32, 26), 1, INK)
        t.smooth = True
    t.line(P([(-60, 760), (10, 800)]), INK, 1); t.line(P([(40, 860), (110, 840)]), INK, 1)  # body folds
    if st.build == "heavy":
        t.line(P([(-B["waist"] + 20, 700), (0, 760), (B["waist"] - 20, 700)]), INK, 1); t.shadow(P([(-B["waist"] + 30, 740), (0, 800), (B["waist"] - 30, 740), (0, 830)]), 110)
    t.poly(P([(-B["chest"] + 14, 400), (-B["chest"] + 30, 380), (-B["waist"] + 30, 680), (-B["waist"] + 16, 700)]), _sk(TOPC, 1.12), 0)   # lit edge
    for (a_, b_) in (((-80, 600), (-20, 640)), ((30, 700), (90, 680)), ((-110, 860), (-40, 900))):
        t.shadow(P([a_, (b_[0], b_[1]), (b_[0] + 6, b_[1] + 10), (a_[0] + 6, a_[1] + 12)]), 90)
    t.shadow(P([(-62, 205), (62, 205), (40, 230), (0, 250), (-40, 230)]), 130)   # collar shadow on the chest
    if st.apron:   # (ep010) stylist bib apron: neck straps, bib, sides out to the hips, front pocket with a comb
        ap = st.apron; apd = _sk(ap, 0.7) if sum(ap) > 150 else tuple(min(255, v + 26) for v in ap)
        for s_ in (-1, 1): t.line(P([(s_ * 70, 330), (s_ * 58, 260), (s_ * 52, 205)]), INK, 12); t.line(P([(s_ * 70, 330), (s_ * 58, 260), (s_ * 52, 205)]), ap, 8)
        bib = [(-72, 330), (72, 330), (B["waist"] - 6, 640), (B["hip"] - 8, 820), (B["hip"] - 4, 1000), (-B["hip"] + 4, 1000), (-B["hip"] + 8, 820), (-B["waist"] + 6, 640)]
        t.poly(P(bib), ap, LINE, INK)
        t.line(P([(-B["waist"] + 8, 650), (0, 662), (B["waist"] - 8, 650)]), apd, 2)                      # waist tie seam
        t.poly(P([(-96, 740), (96, 740), (92, 880), (-92, 880)]), ap, FINE, apd)                           # front pocket
        t.line(P([(0, 742), (0, 878)]), apd, 1)
        for k_ in range(9): t.line(P([(-70 + k_ * 6, 690), (-70 + k_ * 6, 742)]), (60, 60, 64) if sum(ap) < 150 else INK, 2)   # comb teeth peeking out
        t.poly(P([(-74, 680), (-18, 680), (-18, 696), (-74, 696)]), (70, 70, 76), 1, INK)
        t.ell((X(30), Y(700), X(52), Y(722)), None, 3, (190, 190, 196)); t.ell((X(50), Y(708), X(72), Y(730)), None, 3, (190, 190, 196))   # shear rings
        t.line(P([(-80, 340), (-60, 600)]), apd, 1); t.line(P([(70, 360), (90, 620)]), apd, 1)              # fabric folds
        t.shadow(P([(40, 330), (86, 322), (B["waist"] - 6, 640), (B["hip"] - 6, 1000), (B["hip"] * 0.55, 1000), (B["waist"] * 0.5, 640)]), 90)
    if full:   # erase every torso detail that fell below the hip-length hem (arms, neck and head are drawn after this)
        from toonkit import S as _S
        cut = [(X(-600), Y(846 + 5)), (X(-hh - 6), Y(846 + 5)), (X(-hh * 0.5), Y(862 + 5)), (X(0), Y(866 + 5)), (X(hh * 0.5), Y(862 + 5)), (X(hh + 6), Y(846 + 5)), (X(600), Y(846 + 5)), (X(600), Y(1400)), (X(-600), Y(1400))]
        cut2 = [(x * _S, y * _S) for x, y in cut]
        ImageDraw.Draw(t.im).polygon(cut2, fill=(0, 0, 0)); t.md.polygon(cut2, fill=0); t.shd.polygon([(x * 2, y * 2) for x, y in cut], fill=0)
        ImageDraw.Draw(t.glow).polygon(cut2, fill=(0, 0, 0))
    def arm(s):
        bul = 26 if st.build == "buff" else 12 if st.build == "athletic" else 0
        pts = [(s * (sw - 26), 240), (s * (sw - 2), 256), (s * (B["dlt"] - 6), 290), (s * (B["dlt"] + bul * 0.6), 340), (s * (B["eo"] + bul), 450), (s * B["eo"], 560), (s * (B["eo"] + bul * 0.5), 640), (s * B["wo"], 790),
               (s * B["wi"], 796), (s * B["ei"], 570), (s * B["pit"], 360)]
        t.poly(P(pts), TOPC, LINE, INK)
        t.line(P([(s * (sw - 18), 254), (s * (B["dlt"] - 20), 294), (s * (B["dlt"] - 24), 340)]), _sk(TOPC, 0.6), 1)  # shoulder seam
        t.line(P([(s * (B["eo"] - 2), 550), (s * (B["eo"] - 22), 566), (s * (B["eo"] - 36), 560)]), INK, 1)  # elbow crease
        t.line(P([(s * (B["eo"] - 10), 620), (s * (B["eo"] - 6), 700)]), INK, 1)
        if s > 0: t.shadow(P([(s * B["dlt"], 340), (s * B["eo"], 560), (s * B["wo"], 790), (s * (B["wo"] - 18), 792), (s * (B["eo"] - 18), 560), (s * (B["dlt"] - 18), 340)]), 120)
        t.poly(P([(s * (B["wo"] + 2), 778), (s * (B["wi"] - 2), 784), (s * (B["wi"] - 2), 810), (s * (B["wo"] + 2), 806)]), _sk(TOPC, 0.85), FINE, INK)  # cuff
        for k_ in range(4): t.line(P([(s * (B["wo"] - 6 - k_ * 10), 782), (s * (B["wo"] - 6 - k_ * 10), 804)]), _sk(TOPC, 0.65), 1)
        t.shadow(P([(s * B["pit"], 360), (s * (B["pit"] + 22), 380), (s * (B["ei"] + 16), 570), (s * B["ei"], 570)]), 110)   # inner arm
        t.line(P([(s * (B["eo"] - 6), 420), (s * (B["eo"] - 16), 480)]), INK, 1); t.line(P([(s * (B["ei"] + 6), 660), (s * (B["ei"] + 20), 720)]), INK, 1)
        hand_down(X(s * (B["wo"] + B["wi"]) / 2), Y(850), s, 0.95 if f else 1.08)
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
    # ---------------- face form (crisp cel shapes, light from the upper left)
    t.shadow(P([(96, -124), (112, -60), (116, -10), (108, 50), (90, 100), (58, 140), (22, 158), (34, 136), (62, 96), (80, 44), (84, -10), (78, -70)]), 105)   # far cheek + jaw
    t.shadow(P([(-40, 150), (0, 162), (40, 150), (24, 140), (0, 146), (-24, 140)]), 90)   # under the chin
    t.poly(P([(-78, 14), (-60, 4), (-46, 18), (-64, 30)]), _sk(sk, 1.06) if sum(sk) < 690 else sk, 0)   # cheek highlight
    t.line(P([(60, 30), (74, 60), (68, 90)]), _sk(sk, 0.82), 1)   # cheekbone contour
    # ---------------- eyes (the signature look)
    lx, ly = look
    for s in (-1, 1):
        ex, ey = s * 52, -6
        # dark tired ring / socket
        if st.tired or st.monster:
            t.ell((X(ex - 44), Y(ey - 30), X(ex + 44), Y(ey + 36)), _sk(sk, 0.86), 0)
            t.arc((X(ex - 36), Y(ey - 4), X(ex + 36), Y(ey + 40)), 20, 160, _sk(sk, 0.62), 1)
        else:
            t.arc((X(ex - 30), Y(ey + 4), X(ex + 30), Y(ey + 30)), 30, 150, _sk(sk, 0.8), 1)   # soft lower-lid line only
        if st.monster and eyes != "closed":
            t.ell((X(ex - 40), Y(ey - 30), X(ex + 40), Y(ey + 30)), (8, 8, 10), FINE, INK); t.ell((X(ex - 18), Y(ey - 18), X(ex - 8), Y(ey - 8)), (220, 226, 230), 0); continue
        if eyes == "closed":
            t.arc((X(ex - 34), Y(ey - 18), X(ex + 34), Y(ey + 16)), 15, 165, INK, LINE); continue
        top = {"wide": -30, "half": -6, "down": -4}.get(eyes, -22); bot = 22 if eyes != "wide" else 26
        t.poly(P([(ex - 38, ey + 2), (ex - 14, ey + top), (ex + 16, ey + top - 1), (ex + 38, ey), (ex + 14, ey + bot), (ex - 14, ey + bot)]), (232, 230, 226), FINE, INK)
        px = ex + lx * 14 + (0 if eyes != "down" else 0); py = ey + (top + bot) / 2 + ly * 6 + (8 if eyes == "down" else 0)
        pr = 8 if eyes == "wide" else 10
        t.ell((X(px - pr), Y(py - pr), X(px + pr), Y(py + pr)), (16, 14, 16), 0)
        t.ell((X(px - 2), Y(py - 5), X(px + 3), Y(py)), (250, 250, 250), 0)
        if eyes in ("half", "down"):
            t.poly(P([(ex - 40, ey + top - 30), (ex + 40, ey + top - 30), (ex + 40, ey + top + 10), (ex - 40, ey + top + 10)]), _sk(sk, 0.86) if (st.tired or st.monster) else sk, 0)
            t.line(P([(ex - 37, ey + top + 9), (ex, ey + top + 4), (ex + 37, ey + top + 9)]), INK, LINE)
        else:
            t.line(P([(ex - 40, ey + 3), (ex - 14, ey + top - 1), (ex + 16, ey + top - 2), (ex + 40, ey)]), INK, LINE + 1)  # heavy upper lid
            t.line(P([(ex - 26, ey + top - 12), (ex, ey + top - 16), (ex + 26, ey + top - 12)]), _sk(sk, 0.66), 1)  # lid crease
        if f: t.line(P([(ex + s * 34, ey + top + 10), (ex + s * 46, ey + top + 2)]), INK, FINE)
    # brows
    bw = 5 if f else 9; bc = (st.hair if st.age < 55 else (150, 148, 144))
    for s in (-1, 1):
        inner = {"worried": -60, "angry": -40, "raised": -72}.get(brows, -52); outer = {"worried": -46, "angry": -62, "raised": -66}.get(brows, -56)
        t.poly(P([(s * 16, inner), (s * 52, inner - 10 + (outer - inner) * 0.3), (s * 92, outer), (s * 90, outer + bw), (s * 52, inner - 10 + bw + (outer - inner) * 0.3), (s * 18, inner + bw)]), bc, 1, INK)
    # nose: bridge, tip, nostril wings (no dots)
    t.line(P([(-6, -4), (-12, 30), (-16, 48)]), _sk(sk, 0.62), FINE)
    t.line(P([(-24, 50), (-28, 60), (-18, 68), (-6, 64)]), INK, FINE)
    t.line(P([(6, 66), (18, 68), (26, 60), (22, 50)]), INK, FINE)
    t.line(P([(-6, 64), (0, 67), (6, 66)]), _sk(sk, 0.55), 1)
    t.shadow(P([(-20, 66), (0, 72), (20, 66), (0, 80)]), 110)
    t.shadow(P([(4, 0), (14, 30), (22, 50), (12, 52), (6, 30)]), 90)   # side of the nose
    t.shadow(P([(-16, 128), (0, 134), (16, 128), (0, 140)]), 90)       # under the lower lip
    if st.beard:   # (ep009) trimmed beard: jaw + chin mass with a mustache, mouth gap left open
        bd = st.beard; bdd = _sk(bd, 0.65)
        t.poly(P([(-118, 30), (-112, 80), (-98, 118), (-72, 148), (-34, 168), (0, 174), (34, 168), (72, 148), (98, 118), (112, 80), (118, 30),
                  (104, 40), (90, 86), (60, 104), (40, 88), (22, 84), (0, 86), (-22, 84), (-40, 88), (-60, 104), (-90, 86), (-104, 40)]), bd, 1, INK)
        t.poly(P([(-50, 96), (-24, 80), (0, 84), (24, 80), (50, 96), (40, 100), (0, 92), (-40, 100)]), bd, 1, INK)   # mustache
        for k in range(14):
            a = -1 + k / 6.5; x0 = a * 96; t.line(P([(x0, 112 + 30 * (1 - abs(a))), (x0 * 0.96, 128 + 36 * (1 - abs(a)))]), bdd, 1)
        t.shadow(P([(40, 120), (90, 96), (106, 50), (112, 80), (96, 120), (60, 150), (30, 162)]), 90)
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
    # ---------------- hair (front): grows from the scalp - follows the skull, thin line where it meets skin,
    # strands flow from the part, sheen across the crown, side hair falls over the ears
    hc, hd = st.hair, _sk(st.hair, 0.6)
    hl = tuple(min(255, int(v * 1.5) + 22) for v in st.hair)   # sheen
    from toonkit import chaikin as _ch
    HAIR_POLY = []
    def strands(part, ends, w=1):
        """strand lines from the part, clipped to the hair shape so they never cross the face"""
        lay = Image.new("RGBA", t.im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for (ex, ey) in ends:
            sx = 1 if ex >= part[0] else -1
            mx, my = part[0] + (ex - part[0]) * 0.55 + sx * 26, part[1] + (ey - part[1]) * 0.35
            pts = _ch(P([part, (mx, my), (ex, ey)]), 2, closed=False)
            ld.line([(x * 2, y * 2) for x, y in pts], fill=hd + (255,), width=w * 2, joint="curve")
        mk = Image.new("L", t.im.size, 0); ImageDraw.Draw(mk).polygon([(x * 2, y * 2) for x, y in _ch(P(HAIR_POLY[-1]), 2)], fill=255)
        t.im.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", t.im.size, 0), mk))
    if st.hair_style == "bob":
        part = (-24, -214)
        outer = [(-134, 96), (-140, -30), (-128, -140), (-84, -198), (-24, -220), (40, -216), (98, -190), (134, -134), (146, -30), (140, 96)]
        # hairline: side hair over the ears, bangs sweeping from the part across the forehead in tapered clumps
        inner = [(112, 100), (114, 0), (112, -44), (96, -62), (70, -70), (40, -82), (10, -96), (-20, -110), (-50, -104), (-80, -96), (-100, -74), (-108, -20), (-108, 100)]
        t.poly(P(outer + inner), hc, 0); HAIR_POLY.append(outer + inner)
        t.line(P(outer), INK, LINE)                      # outer silhouette: normal line
        t.line(P(inner + [outer[0]]), INK, FINE - 1 if FINE > 1 else 1)   # where hair meets skin: thin line
        t.line(P([outer[-1], inner[0]]), INK, LINE)
        t.line(P([(-120, -150), (-70, -196), (0, -210), (60, -200)]), hl, 6)      # sheen on the crown
        t.line(P([(-110, -126), (-60, -176), (-10, -190)]), hl, 3)
        strands(part, [(-124, 60), (-112, -20), (-90, -86), (-50, -110), (20, -96), (70, -76), (110, -50), (130, 20), (134, 90)])
        t.line(P([(-118, 20), (-120, 90)]), hd, 1); t.line(P([(126, 10), (128, 88)]), hd, 1)
        t.shadow(P([(112, 100), (114, 0), (112, -44), (130, -30), (140, 96)]), 120)   # far side of the hair in shadow
        if st.hair_streak: t.poly(P([(-30, -214), (-6, -216), (-20, -150), (-40, -98), (-60, -88), (-50, -150)]), st.hair_streak, 1, hd)
        t.shadow(P([(-100, -74), (-80, -96), (-50, -104), (-20, -110), (10, -96), (40, -82), (70, -70), (96, -62), (112, -44), (106, -36), (70, -58), (40, -70), (10, -84), (-20, -98), (-50, -92), (-80, -84), (-98, -62)]), 60)
    elif st.hair_style == "long":
        part = (0, -218)
        outer = [(-150, 372), (-168, 392), (-182, 352), (-190, 300), (-176, 200), (-160, 100), (-148, -40), (-132, -140), (-84, -200), (0, -222), (84, -200), (132, -140), (148, -40), (160, 100), (176, 200), (190, 300), (182, 352), (168, 392), (150, 372)]
        inner = [(136, 390), (122, 350), (128, 300), (122, 200), (114, 100), (112, 20), (110, -50), (90, -80), (60, -96), (28, -110), (6, -126), (-6, -126), (-28, -110), (-60, -96), (-90, -80), (-110, -50), (-112, 20), (-114, 100), (-122, 200), (-128, 300), (-122, 350), (-136, 390)]
        t.poly(P(outer + inner), hc, 0); HAIR_POLY.append(outer + inner)
        t.line(P(outer), INK, LINE); t.line(P(inner), INK, 1)
        t.line(P([outer[-1], inner[0]]), INK, LINE); t.line(P([inner[-1], outer[0]]), INK, LINE)
        t.line(P([(-110, -150), (-50, -196), (0, -206)]), hl, 6); t.line(P([(110, -150), (50, -196), (0, -206)]), hl, 6)
        strands(part, [(-160, 360), (-140, 300), (-128, 120), (-110, -40), (-60, -100), (60, -100), (110, -40), (128, 120), (140, 300), (160, 360)])
        for s_ in (-1, 1): t.line(P([(s_ * 136, 40), (s_ * 150, 160), (s_ * 166, 290), (s_ * 160, 360)]), hd, 1); t.line(P([(s_ * 146, 120), (s_ * 172, 280), (s_ * 176, 340)]), hd, 1)
        t.shadow(P([(-110, -50), (-60, -96), (-6, -126), (6, -126), (60, -96), (110, -50), (104, -36), (60, -84), (0, -112), (-60, -84), (-104, -36)]), 60)
    elif st.hair_style == "messy":
        part = (20, -214)
        outer = [(-118, 0), (-130, -100), (-110, -170), (-60, -212), (10, -226), (80, -214), (124, -172), (140, -100), (126, 0)]
        inner = [(112, -10), (110, -60), (94, -72), (80, -60), (66, -84), (44, -70), (24, -92), (2, -72), (-20, -92), (-44, -70), (-66, -86), (-88, -66), (-104, -72), (-108, -10)]
        t.poly(P(outer + inner), hc, 0); HAIR_POLY.append(outer + inner)
        t.line(P(outer), INK, LINE); t.line(P(inner + [outer[0]]), INK, 1); t.line(P([outer[-1], inner[0]]), INK, LINE)
        pass
        t.line(P([(-100, -150), (-40, -196), (30, -204)]), hl, 5)
        strands(part, [(-110, -20), (-90, -70), (-50, -76), (0, -76), (50, -76), (92, -70), (118, -20)])
        t.shadow(P([(-104, -72), (-66, -86), (-20, -92), (24, -92), (66, -84), (110, -60), (108, -50), (66, -72), (24, -78), (-20, -80), (-66, -74), (-104, -60)]), 60)
    elif st.hair_style in ("short", "bald_cap"):
        if st.cap:
            for s in (-1, 1): t.poly(P([(s * 112, -100), (s * 124, -30), (s * 112, 20), (s * 104, -40)]), hc, 1, INK)
            t.poly(P([(-146, -76), (-138, -162), (-70, -222), (70, -222), (138, -162), (146, -76)]), st.cap, LINE, INK)
            t.poly(P([(-152, -92), (152, -92), (176, -60), (-176, -60)]), _sk(st.cap, 0.7), LINE, INK)
            t.shadow(P([(-116, -62), (116, -62), (110, -50), (-110, -50)]), 80)
        else:
            outer = [(-118, -20), (-128, -120), (-94, -186), (0, -212), (94, -186), (128, -120), (118, -20)]
            inner = [(108, -30), (106, -78), (66, -96), (30, -90), (0, -98), (-30, -90), (-66, -96), (-106, -78), (-108, -30)]
            t.poly(P(outer + inner), hc, 0); HAIR_POLY.append(outer + inner); t.line(P(outer), INK, LINE); t.line(P(inner + [outer[0]]), INK, 1); t.line(P([outer[-1], inner[0]]), INK, LINE)
            t.line(P([(-90, -160), (-30, -196), (30, -198)]), hl, 4)
            strands((0, -206), [(-100, -60), (-60, -92), (0, -94), (60, -92), (100, -60)])
            if st.temples:   # (ep009) gray at the temples
                for s_ in (-1, 1): t.poly(P([(s_ * 108, -30), (s_ * 106, -78), (s_ * 92, -86), (s_ * 116, -110), (s_ * 122, -60), (s_ * 118, -20)]), st.temples, 1, INK)
    elif st.hair_style == "locs_up":   # (ep010) salt-and-pepper locs swept up from the hairline into a high wrapped updo
        g2 = st.hair_streak or st.hair
        outer = [(-120, -30), (-130, -120), (-98, -188), (0, -214), (98, -188), (130, -120), (120, -30)]
        inner = [(108, -40), (106, -84), (70, -104), (30, -100), (0, -110), (-30, -100), (-70, -104), (-106, -84), (-108, -40)]
        t.poly(P(outer + inner), hc, 0); t.line(P(outer), INK, LINE); t.line(P(inner + [outer[0]]), INK, 1); t.line(P([outer[-1], inner[0]]), INK, LINE)
        for k_ in range(9):   # locs rising from the hairline to the gather point
            a_ = -1 + k_ / 4.0; x0 = a_ * 104; y0 = -96 - 20 * (1 - abs(a_))
            _loc(t, P([(x0, y0), (x0 * 0.8, -170 - 10 * (1 - abs(a_))), (x0 * 0.35, -236), (a_ * 14, -262)]), 19, g2 if k_ in (2, 5, 7) else hc)
        # the updo: a big wrapped pile of coiled locs
        t.ell((X(-116), Y(-392), X(116), Y(-234)), hc, LINE, INK)
        for k_ in range(7):
            yy = -380 + k_ * 22; ww = 106 * math.sqrt(max(0.05, 1 - ((yy + 313) / 84) ** 2))
            _loc(t, P([(-ww, yy + 8 + (k_ % 2) * 4), (-ww * 0.4, yy - 8), (ww * 0.3, yy + 8), (ww, yy - 6 + (k_ % 3) * 3)]), 19, g2 if k_ in (1, 4) else hc)
        t.poly(P([(-62, -262), (62, -262), (56, -236), (-56, -236)]), (128, 34, 48), FINE, INK)          # burgundy wrap at the base
        t.line(P([(-80, -360), (-30, -382), (30, -378)]), tuple(min(255, int(v * 1.6) + 30) for v in hc), 4)   # sheen
    elif st.hair_style == "bun":   # (ep007) hair pulled back smooth into a round bun on the crown
        t.ell((X(-74), Y(-300), X(74), Y(-176)), hc, LINE, INK)                         # the bun
        for k in range(4): t.arc((X(-58 + k * 8), Y(-286 + k * 6), X(58 - k * 8), Y(-190 - k * 4)), 200 + k * 20, 340 + k * 10, hd, 1)
        t.line(P([(-50, -262), (-10, -286), (30, -280)]), hl, 4)
        outer = [(-122, 20), (-132, -90), (-108, -170), (-50, -212), (0, -220), (50, -212), (108, -170), (132, -90), (122, 20)]
        inner = [(110, 14), (110, -60), (96, -100), (60, -128), (0, -136), (-60, -128), (-96, -100), (-110, -60), (-110, 14)]
        t.poly(P(outer + inner), hc, 0); HAIR_POLY.append(outer + inner); t.line(P(outer), INK, LINE); t.line(P(inner + [outer[0]]), INK, 1); t.line(P([outer[-1], inner[0]]), INK, LINE)
        t.line(P([(-96, -160), (-40, -200), (20, -204)]), hl, 5)
        strands((0, -214), [(-112, -10), (-100, -96), (-50, -130), (50, -130), (100, -96), (112, -10)])
        t.shadow(P([(-110, -60), (-96, -100), (-60, -128), (0, -136), (60, -128), (96, -100), (110, -60), (104, -48), (60, -114), (0, -122), (-60, -114), (-104, -48)]), 60)
    if st.earrings:   # (ep010) gold hoops hanging from the lobes
        for s_ in (-1, 1):
            t.ell((X(s_ * 128 - 26), Y(36), X(s_ * 128 + 26), Y(100)), None, 7, INK); t.ell((X(s_ * 128 - 25), Y(37), X(s_ * 128 + 25), Y(99)), None, 4, st.earrings)
            t.arc((X(s_ * 128 - 22), Y(40), X(s_ * 128 + 22), Y(96)), 200, 250, (255, 240, 170), 2)
    if st.glasses:   # (ep007) thin round frames
        for s in (-1, 1):
            t.ell((X(s * 52 - 46), Y(-46), X(s * 52 + 46), Y(36)), None, FINE + 1, (60, 44, 36))
            t.line(P([(s * 30, -40), (s * 46, -26)]), (255, 255, 255), 2)
        t.line(P([(-8, -10), (0, -16), (8, -10)]), (60, 44, 36), FINE + 1)
        for s in (-1, 1): t.line(P([(s * 98, -10), (s * 116, -16)]), (60, 44, 36), FINE + 1)
    # ---------------- arms / hands by pose
    def hand(x, y, s=1, size=1.0, curl=0.0): _hand(x, y, size * 1.15, 0, -s)
    AW = B["aw"]   # this character's arm thickness
    def bent_arm(s, elbow, wrist, shade_side=True):
        """a full sleeve: shoulder cap -> upper arm -> rounded elbow -> forearm -> cuff at the wrist (no stick arms)"""
        sh_ = (s * (sw - 8), 262)
        def seg(a, b, w0, w1):
            dx, dy = b[0] - a[0], b[1] - a[1]; L_ = math.hypot(dx, dy) or 1; nx, ny = -dy / L_, dx / L_
            return [(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2), (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2), (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)]
        up = seg(sh_, elbow, AW * 1.7, AW * 1.4); fo = seg(elbow, wrist, AW * 1.4, AW * 1.1)
        t.poly(P(up), st.top, LINE, INK)
        t.ell((X(elbow[0] - AW * 0.7), Y(elbow[1] - AW * 0.7), X(elbow[0] + AW * 0.7), Y(elbow[1] + AW * 0.7)), st.top, LINE, INK)
        t.poly(P(fo), st.top, LINE, INK)
        t.poly(P([up[0], up[1], up[2], up[3]]), st.top, 0)   # hide the seam between upper arm + elbow
        t.ell((X(elbow[0] - AW * 0.66), Y(elbow[1] - AW * 0.66), X(elbow[0] + AW * 0.66), Y(elbow[1] + AW * 0.66)), st.top, 0)
        t.line(P([up[1], up[0]]), INK, LINE); t.line(P([up[3], up[2]]), INK, LINE)
        mx, my = (elbow[0] * 0.7 + wrist[0] * 0.3), (elbow[1] * 0.7 + wrist[1] * 0.3)
        t.line(P([(elbow[0] - s * AW * 0.1, elbow[1] - AW * 0.3), (mx, my)]), INK, 1)          # elbow fold
        if shade_side: t.shadow(P([up[2], up[3], (elbow[0], elbow[1]), fo[3], fo[2]]), 110)
        cx_, cy_ = wrist; dx, dy = wrist[0] - elbow[0], wrist[1] - elbow[1]; L_ = math.hypot(dx, dy) or 1; nx, ny = -dy / L_, dx / L_
        cw = AW * 1.15
        t.poly(P([(cx_ + nx * cw / 2 - dx / L_ * 14, cy_ + ny * cw / 2 - dy / L_ * 14), (cx_ + nx * cw / 2, cy_ + ny * cw / 2), (cx_ - nx * cw / 2, cy_ - ny * cw / 2),
                  (cx_ - nx * cw / 2 - dx / L_ * 14, cy_ - ny * cw / 2 - dy / L_ * 14)]), _sk(st.top, 0.85), FINE, INK)   # cuff
    walk = pose.startswith("walk")
    if pose not in ("scared", "lift", "cut", "cut2", "sweep") and not walk: arm(-1)
    if pose not in ("phone", "scared", "flash", "lift", "cut", "cut2", "sweep") and not walk: arm(1)
    if pose in ("cut", "cut2"):   # (ep010) stylist at work: shears raised in the right hand, comb in the left, both at the client's head height
        op = 1.0 if pose == "cut" else 0.15
        bent_arm(1, (B["dlt"] + 46, 540), (190, 470)); hand(X(186), Y(420), -1, 1.0)
        _scissors(t, X(176), Y(380), -112, op, 1.35)
        bent_arm(-1, (-B["dlt"] - 40, 560), (-186, 500), False); hand(X(-184), Y(450), 1, 1.0)
        t.smooth = False; t.poly(P([(-200, 380), (-188, 376), (-170, 470), (-182, 474)]), (40, 40, 44), FINE, INK); t.smooth = True   # comb
    if pose == "sweep":   # (ep010) both hands on a broom handle held across the body (handle continues past the sprite bottom)
        t.line(P([(-120, 300), (230, 1000)]), INK, 16); t.line(P([(-120, 300), (230, 1000)]), (150, 104, 62), 10)
        bent_arm(-1, (-B["dlt"] - 20, 470), (-70, 410), False); bent_arm(1, (B["dlt"] + 10, 620), (90, 640))
        _hand(X(-62), Y(400), 1.1, 70, 1); _hand(X(96), Y(640), 1.1, 60, 1)
    if walk:   # "walk<k>", k in -4..4: arms swing opposite to each other (front view: the forward hand rises toward the middle)
        k = int(pose[4:]) / 4.0
        for s in (-1, 1):
            a_ = k * s
            elbow = (s * (B["eo"] - 6 - 14 * max(0, a_)), 560 - 16 * abs(a_))
            wrist = (s * (B["wo"] - 6 - 46 * a_), 790 - 60 * abs(a_) - 30 * max(0, a_))
            bent_arm(s, elbow, wrist, s > 0)
            hand_down(X(wrist[0]), Y(wrist[1] + 60), s, 0.95 if f else 1.08)
    if pose == "phone":
        t.smooth = False; t.poly(P([(104, -76), (150, -84), (160, 64), (114, 72)]), (30, 30, 34), FINE, INK); t.line(P([(110, -68), (146, -74)]), (70, 70, 76), 2); t.smooth = True
        bent_arm(1, (B["dlt"] + 70, 390), (168, 100))
        hand(X(166), Y(40), -1, 1.0)
    elif pose == "hand_cheek":
        bent_arm(-1, (-B["dlt"] - 50, 420), (-104, 230), False)
        hand(X(-86), Y(150), 1, 1.0)
    elif pose == "scared":
        for s in (-1, 1):
            bent_arm(s, (s * (B["dlt"] + 40), 420), (s * 118, 266), s > 0)
            hand(X(s * 112), Y(190), -s, 1.0)
    elif pose == "lift":   # both arms raised overhead (lifting something heavy)
        for s_ in (-1, 1):
            bent_arm(s_, (s_ * (B["dlt"] + 70), 150), (s_ * 120, -250), s_ > 0)
            hand(X(s_ * 116), Y(-300), -s_, 1.0)
    elif pose == "flash":
        bent_arm(1, (B["dlt"] + 40, 520), (B["dlt"] + 130, 600))
        t.smooth = False
        t.poly(P([(B["dlt"] + 120, 560), (B["dlt"] + 260, 520), (B["dlt"] + 272, 566), (B["dlt"] + 132, 606)]), (50, 50, 54), FINE, INK)
        t.smooth = True
        t.ell((X(B["dlt"] + 250), Y(506), X(B["dlt"] + 296), Y(580)), (236, 230, 196), FINE, INK)
        _hand(X(B["dlt"] + 150), Y(590), 1.0, -80, 1)
    return t.finish()

# ---------------------------------------------------------------- casting helpers (owner rule: every cast is diverse)
SKIN_TONES = {  # light -> deep; pick DIFFERENT tones for the characters in an episode
    "porcelain": (236, 214, 198), "fair": (222, 198, 180), "light": (214, 186, 160), "olive": (200, 170, 136), "tan": (186, 148, 112),
    "brown": (160, 116, 84), "deep_brown": (122, 84, 60), "dark": (92, 62, 46)}
HAIR_COLORS = {"black": (28, 24, 26), "dark_brown": (52, 36, 28), "brown": (96, 62, 40), "auburn": (120, 54, 36), "blonde": (200, 168, 108), "gray": (170, 168, 164), "white": (222, 220, 214)}
BUILDS = ("slim", "average", "athletic", "buff", "curvy", "heavy")
