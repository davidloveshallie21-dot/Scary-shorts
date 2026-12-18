"""Long #3: THE WINTER HOUSE (official realtoon style, landscape). usage: python3 long3.py sheet | stills t.. | audio | video"""
import sys, os, math, json, functools, numpy as np, cv2
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R
import long3art as A
import lowbody as LB
from long3art import SW, SH, MARCUS, ZOE, THEO, VARGA, RENEE, NEIGHBOR, SHOPPER, ROSIE

OFF = 4.0
TL, SUBS = K.build_subs("long3vo/timeline.json", offset=OFF)
LN = TL["lines"]
VOICE = [l[3] for l in json.load(open("long3_lines.json"))]
NL = len(LN)
def L(i): return LN[i]["start"] + OFF
def E(i): return LN[i]["end"] + OFF
END0 = E(NL - 1) + 2.4; DUR = END0 + 6.0
SPEECH = X.Speech(np.load("long3vo/vo.npy"), offset=OFF)
STARTS_V = [(L(i), E(i), VOICE[i]) for i in range(NL)]
def speaking(who, t):
    for a, b, v in STARTS_V:
        if a <= t < b: return v == who
    return False

# scares (caption-free windows)
SC_YARD = L(65) - 0.6
SC_FAKE = E(92) + 0.05
SC_COUCH = (E(133) + 0.25, L(134) - 0.05)
SC_FIRE = (E(208) + 0.05, L(209) + 0.2)
SC_END = (E(NL - 1) + 0.25, END0)
NO_SUBS = [SC_COUCH, (SC_FIRE[0], SC_FIRE[1] - 0.2), SC_END]

# ---------------------------------------------------------------- calendar state over time (which windows are open + what they show)
DAY_MARKS = [(0, 1), (2, 1), (3, 7), (4, 10), (5, 23), (7, 0), (33, 0), (35, 1), (37, 2), (38, 3), (39, 4), (46, 6), (53, 7), (75, 8), (76, 9), (77, 10), (87, 11),
             (99, 12), (139, 13), (147, 14), (155, 15), (159, 16), (164, 17), (167, 19), (185, 20), (191, 21), (192, 22), (193, 23), (196, 24 - 1), (204, 24), (225, 24)]
def day_at(t):
    d = 0
    for i, v in DAY_MARKS:
        if t >= L(i) - 0.25: d = v
    return d
ORIG = {1: "yard", 2: "cat", 3: "rosie", 4: "fire", 5: "tree", 6: "kitchen_cozy", 7: "yard_l", 8: "gate", 9: "path", 10: "steps", 11: "steps", 12: "z_porch",
        13: "hall_door", 14: "kitchen_door", 15: "hall_step", 16: "hall_door", 17: "kitchen_door", 18: "hall_step", 19: "hall_step", 20: "landing", 21: "up_far",
        22: "up_mid", 23: "bed_door", 24: "living_family"}
def paintings_at(t):
    P = dict(ORIG)
    if t >= L(115): P[12] = "hall_step"
    if t >= L(140): P[12] = "z_yard_far"
    if t >= L(168): P[2] = "cat_m"
    if t >= L(170): P[4] = "fire_w"
    if t >= L(172): P[3] = "rosie_look"
    if t >= L(180): P[3] = "rosie_frost"
    if t >= L(214): P[24] = "room_locked"
    if t >= L(242): P[24] = "room_open"
    return P
def cal_state(t, d=None):
    d = day_at(t) if d is None else d; P = paintings_at(t)
    shut = t >= L(224) + 2.0 and t < L(233)
    op = set(range(1, d + 1)) - ({24} if shut else set())
    return A.winter_house(op, {k: v for k, v in P.items() if k in op}, shut24=shut)
CAL_S = 0.17
def put_cal(lay, t, x=A.CAL_X, y=A.MANTEL_Y, s=CAL_S, d=None, glow=0.0):
    X.put_actor(lay, cal_state(t, d), x - A.CW * s / 2, y - A.CH * s, s, shadow=0.35)

# ---------------------------------------------------------------- sets (built once)
LIV_N = X.enrich_set(A.build_living(True)); LIV_D = X.enrich_set(A.build_living(False)); LIV_L = X.enrich_set(A.build_living(True, lines=True))
LIV_DARK = (LIV_N * 0.56).astype(np.uint8)
LIV_NEW = X.enrich_set(A.build_living(False, wall=(60, 70, 96), motif=(70, 80, 108), tree_on=True, new_family=True))
EST = X.enrich_set(A.build_estate()); EXT_N = X.enrich_set(A.build_exterior("night")); EXT_D = X.enrich_set(A.build_exterior("day"))
EXT_S = X.enrich_set(A.build_exterior("storm")); EXT_M = X.enrich_set(A.build_exterior("morning"))
HALL = X.enrich_set(A.build_hall()); HALL_I = X.enrich_set(A.build_hall(True)); HALL_DARK = (HALL_I * 0.62).astype(np.uint8)
UP = X.enrich_set(A.build_upstairs()); UP_S = X.enrich_set(A.build_upstairs(True))
BATH = X.enrich_set(A.build_bathroom(EXT_N)); KIT = X.enrich_set(A.build_kitchen(True)); KIT_N = X.enrich_set(A.build_kitchen(False))
FARM = X.enrich_set(A.build_farm_boarded()); THRIFT = X.enrich_set(A.build_thrift()); CALBG = X.enrich_set(A.cal_bg(), 0.2, 0.05)
COUCH = A.couch_front()
@functools.lru_cache(maxsize=10)
def WVIMG(key): return A.window_view(key)

# ---------------------------------------------------------------- characters
def person(lay, look, hx, hy, sc, t, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", who=None, ph=0.0, alpha=1.0, blink=True):
    e = X.blink_eyes(eyes, t, ph) if blink else eyes
    mo = mouth
    if who and speaking(who, t): mo = SPEECH.mouth(t, ("closed", "talk", "open"))
    spr = R.person(look, pose, e, mo, X.eye_darts(lk, t, ph, 0.15) if blink else lk, brows)
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph), alpha)
    return lay
WHO = {id(MARCUS): "me", id(ZOE): "zoe", id(THEO): "theo", id(VARGA): "varga"}
PH = {id(MARCUS): 2.2, id(ZOE): 0.9, id(THEO): 1.7, id(VARGA): 3.1, id(RENEE): 1.3, id(NEIGHBOR): 0.4, id(SHOPPER): 2.7, id(ROSIE): 0.2}
def P_(look, hx, hy, sc, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", alpha=1.0, blink=True):
    who = WHO.get(id(look)); ph = PH.get(id(look), 0.5)
    def f(lay, t, u):
        g = lambda v: v(u) if callable(v) else v
        return person(lay, look, g(hx), g(hy), sc, t, g(eyes), g(mouth), g(lk), g(brows), g(pose), who, ph, g(alpha), blink)
    f.person = True; return f
LEGS = {id(MARCUS): LB.Legs((52, 58, 74), (60, 44, 34), "jeans", shoe_kind="boot"), id(ZOE): LB.Legs((40, 40, 48), (220, 220, 214), "jeans", shoe_kind="sneaker"),
        id(THEO): LB.Legs((70, 76, 90), (60, 60, 70), "pants", shoe_kind="sneaker"), id(VARGA): LB.Legs((70, 66, 64), (30, 28, 28), "pants", belt=(30, 28, 28)),
        id(RENEE): LB.Legs((40, 36, 44), (50, 30, 30), "pants", shoe_kind="boot"), id(NEIGHBOR): LB.Legs((110, 96, 110), (120, 110, 120), "skirt", skirt=(150, 110, 120), skirt_len=0.8, shoe_kind="flat"),
        id(SHOPPER): LB.Legs((50, 54, 70), (40, 34, 30), "jeans", shoe_kind="boot")}
def F_(look, x, feet, sc, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", walk=None, pose="idle"):
    """full-body actor standing with feet at (x, feet)"""
    who = WHO.get(id(look)); ph = PH.get(id(look), 0.5)
    def f(lay, t, u):
        g = lambda v: v(u) if callable(v) else v
        xx, ff, s_ = g(x), g(feet), g(sc); e = X.blink_eyes(g(eyes), t, ph); mo = g(mouth)
        if who and speaking(who, t): mo = SPEECH.mouth(t, ("closed", "talk", "open"))
        phs = walk(u, t) if callable(walk) else walk
        if phs is not None: phs = round(phs / (2 * math.pi) * 16) * (2 * math.pi) / 16
        spr = LB.full_body(look, LEGS[id(look)], phs, e, mo, tuple(g(lk)), g(brows), g(pose))
        X.put_actor(lay, spr, xx - 500 * s_, ff - 2520 * s_, s_, X.breath(t, ph) if phs is None else (1, 1, 0, 0), 1.0, shadow=0.4)
        return lay
    f.person = True; return f
def WALK(rate=0.9, until=1.0): return lambda u, t: (t * 2 * math.pi * rate) if u < until else None
def mv(a, b, until=1.0): return lambda u: lerp(a, b, ease(min(1, u / until)))

def LOD(x, feet, sc, face="smile", ex=0.0, ey=0.0, arms="down", turn=0.0, unfold=None, alpha=1.0, sway=True):
    """the Lodger (feet anchored). turn/unfold/ex may be functions of u"""
    def f(lay, t, u):
        g = lambda v: v(u) if callable(v) else v
        exv = round(g(ex) * 4) / 4; spr = A.lodger(g(face), exv, round(g(ey) * 4) / 4, g(arms))
        tv = g(turn)
        if tv: spr = A.lodger_flat(spr, tv)
        uv = g(unfold) if unfold is not None else None
        if uv is not None and uv < 1: spr = A.lodger_unfold(spr, uv)
        s_ = g(sc); rot = (1.2 * math.sin(t * 0.9) if sway else 0)
        X.put_actor(lay, spr, g(x) - 500 * s_, g(feet) - 1960 * s_, s_, (1, 1, 0, rot), g(alpha), shadow=0.3)
        return lay
    f.person = True; return f

# ---------------------------------------------------------------- layers
def fire_draw(lay, t, k=1.0, x0=860, x1=1140, base=995, top=860):
    for j in range(7):
        x = x0 + (j + 0.5) * (x1 - x0) / 7; hgt = (base - top) * (0.55 + 0.45 * abs(math.sin(t * (5 + j) + j * 1.7))) * k
        pts = np.array([(x - 26, base), (x + 4 * math.sin(t * 9 + j), base - hgt), (x + 26, base)], np.int32)
        cv2.fillPoly(lay, [pts], (250, 150 + 40 * (j % 2), 40), cv2.LINE_AA)
        pts2 = np.array([(x - 12, base), (x, base - hgt * 0.55), (x + 12, base)], np.int32); cv2.fillPoly(lay, [pts2], (255, 236, 150), cv2.LINE_AA)
def living(kind="n", fire=True, chars_back=(), couch=(), cal=True, cal_fire=False):
    """kind: n night | d day | dark | lines | new. couch: list of (look, eyes, lk, brows, pose) seated left->right"""
    base = {"n": LIV_N, "d": LIV_D, "dark": LIV_DARK, "lines": LIV_L, "new": LIV_NEW}[kind]
    def f(t):
        lay = base.copy()
        if fire: fire_draw(lay, t, 1.0 if kind != "dark" else 0.6)
        if cal and not cal_fire: put_cal(lay, t)
        for c in chars_back: c(lay, t, 0)
        if cal_fire:
            put_cal(lay, t, 1000, 1000, 0.16); fire_draw(lay, t, 1.3, 840, 1160, 1000, 720)
        if couch:
            for (look, e, lk, br, po), key in zip(couch, ("marcus", "theo", "zoe")):
                hx, hy, sc = A.COUCH_SEATS[key]; person(lay, look, hx, hy, sc, t, e, "closed", lk, br, po, WHO.get(id(look)), PH.get(id(look), 0.5))
            X.put_actor(lay, COUCH, 1660, 720, 1.0, shadow=0.0)
        return lay
    f.atm = "dust"; f.fire = fire; return f
def calc(d=None, glow=False):
    """close-up of the Winter House on the mantel"""
    def f(t):
        lay = CALBG.copy(); X0, Y0, s = A.CAL_IN_CLOSE
        X.put_actor(lay, cal_state(t, d), X0, Y0, s, shadow=0.5)
        return lay
    f.atm = "dust"; return f
def wv(key):
    def f(t): return WVIMG(key(t) if callable(key) else key).copy()
    f.atm = None; return f
def static(img, atm="dust"):
    f = lambda t: img.copy(); f.atm = atm; return f
def bg_close(img=None, dark=False):
    base = img if img is not None else LIV_N
    if dark: base = (base * 0.55).astype(np.uint8)
    b = X.dof(base, 800); f = lambda t: b.copy(); f.atm = "dust"; return f
def ext(kind="n", chars=()):
    base = {"n": EXT_N, "d": EXT_D, "s": EXT_S, "m": EXT_M}[kind]
    def f(t):
        lay = base.copy()
        for c in chars: c(lay, t, 0)
        return lay
    f.atm = "snow" if kind == "s" else None; return f
def bath(chars=()):
    def f(t):
        lay = BATH.copy()
        for c in chars: c(lay, t, 0)
        return lay
    f.atm = None; return f
def BATH_LOD(turn=0.0, alpha=1.0):
    x, y = A.bath_xy(A.YARD_SPOTS["swing"]); return LOD(x, y, 0.2 * 960 / 1300, turn=turn, alpha=alpha, sway=False)
def hall(kind="n", chars=()):
    base = {"n": HALL, "i": HALL_I, "dark": HALL_DARK, "nd": (HALL * 0.6).astype(np.uint8)}[kind]
    def f(t):
        lay = base.copy()
        for c in chars: c(lay, t, 0)
        return lay
    f.atm = "dust"; return f
def up(scratch=False, chars=(), dark=False):
    base = UP_S if scratch else UP
    if dark: base = (base * 0.6).astype(np.uint8)
    def f(t):
        lay = base.copy()
        for c in chars: c(lay, t, 0)
        return lay
    f.atm = "dust"; return f
def kitchen(morning=True, chars=(), table_front=False):
    base = KIT if morning else KIT_N
    def f(t):
        lay = base.copy()
        for c in chars: c(lay, t, 0)
        if table_front:
            cv2.fillPoly(lay, [np.array([(900, 860), (1700, 860), (1760, 920), (840, 920)], np.int32)], (130, 96, 64), cv2.LINE_AA)
            cv2.polylines(lay, [np.array([(900, 860), (1700, 860), (1760, 920), (840, 920)], np.int32)], True, (24, 22, 24), 3, cv2.LINE_AA)
            for k, col in enumerate(((180, 60, 50), (60, 110, 160), (220, 200, 120))): cv2.rectangle(lay, (1060 + k * 200, 800), (1120 + k * 200, 860), col, -1); cv2.rectangle(lay, (1060 + k * 200, 800), (1120 + k * 200, 860), (24, 22, 24), 3)
        return lay
    f.atm = "dust"; return f
def estate(chars=(), cal=True):
    def f(t):
        lay = EST.copy()
        if cal: put_cal(lay, t, 1200, 760, 0.15, d=0)
        for c in chars: c(lay, t, 0)
        return lay
    f.atm = "dust"; return f
def scene(img, chars=(), atm="dust"):
    def f(t):
        lay = img.copy()
        for c in chars: c(lay, t, 0)
        return lay
    f.atm = atm; return f
def cal_back(names=4):
    """the back of the Winter House: names scratched into the wood"""
    @functools.lru_cache(maxsize=4)
    def img(n):
        im = np.zeros((SH, SW, 3), np.uint8); im[:] = (60, 44, 32)
        for y in range(0, SH, 22): cv2.line(im, (0, y + int(6 * math.sin(y))), (SW, y), (52, 38, 28), 2, cv2.LINE_AA)
        from PIL import Image, ImageDraw, ImageFont
        p = Image.fromarray(im); d = ImageDraw.Draw(p); f1 = ImageFont.truetype(A.HAND, 74); f2 = ImageFont.truetype(A.HAND, 52)
        rows = [("HOLM  1911", "Edith"), ("ADLER  1946", "Paul"), ("PRUITT  1979", "Rosie"), ("CROSS  2003", "Ada")]
        if n >= 5: rows.append(("BELL  2026", "Marcus"))
        for i, (a, b) in enumerate(rows):
            x = 380 + (i % 3) * 600; y = 200 + (i // 3) * 520
            d.text((x, y), a, font=f1, fill=(196, 170, 130)); d.text((x + 60, y + 110), b, font=f2, fill=(220, 196, 150))
            d.line((x + 50, y + 180, x + 60 + len(b) * 30, y + 176), fill=(150, 120, 90), width=3)
        return np.array(p)
    f = lambda t: img(names).copy(); f.atm = "dust"; return f
def painted_world(chars=(), dark=False):
    base = (LIV_N * (0.6 if not dark else 0.35)).astype(np.uint8)
    def f(t):
        lay = base.copy(); fire_draw(lay, t, 0.9)
        for c in chars: c(lay, t, 0)
        return lay
    f.atm = None; f.paint = True; return f
def through_glass(img, chars=()):
    """the outside world seen from INSIDE a window of the Winter House (huge, blurry, through old glass)"""
    def f(t):
        lay = img.copy()
        for c in chars: c(lay, t, 0)
        lay = cv2.GaussianBlur(lay, (0, 0), 3)
        cv2.rectangle(lay, (0, 0), (SW, SH), (36, 70, 52), 220); cv2.rectangle(lay, (200, 200), (SW - 200, SH - 200), (190, 160, 90), 26)
        return lay
    f.atm = None; f.paint = True; return f

# ---------------------------------------------------------------- post fx
def FL(cx, cy, r=420, amb=0.3):
    def f(fr, t, u):
        x = cx(u, t) if callable(cx) else cx; y = cy(u, t) if callable(cy) else cy
        a_ = max(amb, 0.55)   # owner: keep faces and bodies readable on a phone (moon/lamp fill)
        h, w = fr.shape[:2]; yy, xx = np.mgrid[0:h // 4, 0:w // 4].astype(np.float32)
        d = np.sqrt(((xx - x / 4) / (r / 4)) ** 2 + ((yy - y / 4) / (r / 4 * 0.8)) ** 2)
        m = cv2.resize(np.clip(1.25 - d, 0, 1) ** 1.5, (w, h))[..., None]
        return np.clip(fr.astype(np.float32) * (a_ + (1 - a_) * m) + m * np.array((40, 36, 24), np.float32), 0, 255).astype(np.uint8)
    return f
def SHK(amp, decay=None):
    def f(fr, t, u):
        a = amp * (max(0.0, 1 - u / decay) if decay else 1)
        if a <= 0: return fr
        return cv2.warpAffine(fr, np.float32([[1, 0, a * math.sin(t * 91) * math.cos(t * 37)], [0, 1, a * math.sin(t * 73 + 1)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return f
def DARK(k): return lambda fr, t, u: fade(fr, k(u) if callable(k) else k)
def FLASH(at_u=0.0, k=190): return lambda fr, t, u: cv2.add(fr, np.full_like(fr, k)) if at_u <= u < at_u + 0.05 else fr
def CHROMA(k=14):
    def f(fr, t, u):
        fr = fr.copy(); fr[..., 0] = np.roll(fr[..., 0], k, axis=1); fr[..., 2] = np.roll(fr[..., 2], -k, axis=1); return fr
    return f
def PAINTFX(fr, t, u):
    s = cv2.resize(fr, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    for _ in range(2): s = cv2.bilateralFilter(s, 9, 50, 7)
    s = cv2.resize(s, (W, H)); e = cv2.Canny(cv2.cvtColor(s, cv2.COLOR_RGB2GRAY), 40, 110)
    s[e > 0] = (s[e > 0] * 0.5).astype(np.uint8)
    return np.clip(s.astype(np.float32) * np.array([1.06, 0.98, 0.84]) + np.array([10, 6, 0]), 0, 255).astype(np.uint8)
def LIGHTS_OFF(t0, t1, n=3):
    """bulbs dying one at a time"""
    def f(fr, t, u):
        k = min(n, max(0, int((t - t0) / ((t1 - t0) / n)))) if t >= t0 else 0
        return fade(fr, 1 - 0.22 * k)
    return f

# ---------------------------------------------------------------- shots
SHOTS = []
WIDE = (1200, 675, 2400)
def S(i, frac, layer, c0, c1=None, chars=(), tint=(0.9, 0.86, 0.9), fx=(), at=None):
    nxt = L(i + 1) if i + 1 < NL else E(i) + 2
    t0 = at if at is not None else L(i) + frac * (nxt - L(i)) - (0.2 if frac == 0 else 0)
    SHOTS.append((t0, layer, c0, c1 or c0, list(chars), tint, list(fx)))
NIGHT, WARM, COLD, MORN, SEP, DAY = (0.84, 0.86, 1.0), (1.0, 0.9, 0.82), (0.8, 0.84, 0.95), (1.04, 0.98, 0.9), (1, 1, 1), (0.96, 0.96, 0.98)
CLOSE = (1200, 620, 1150)
def CU(look, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", x=1200, sc=1.0): return [P_(look, x, 640, sc, eyes, mouth, lk, brows, pose)]
def WIN(i): return (*A.win_center_close(i), 520)
def CAL_WIDE(): return (1200, 700, 1500)
# standing spots in the living room (feet y 1080)
def M_LIV(x=1400, e="open", lk=(-0.6, 0), br="neutral", pose="idle", sc=0.31): return F_(MARCUS, x, 1090, sc, e, "closed", lk, br, pose=pose)
def T_LIV(x=760, e="open", lk=(0.6, 0), br="neutral", pose="idle"): return F_(THEO, x, 1080, 0.26, e, "closed", lk, br, pose=pose)
def Z_LIV(x=1560, e="half", lk=(-0.6, 0), br="neutral", pose="idle"): return F_(ZOE, x, 1085, 0.28, e, "closed", lk, br, pose=pose)

# --- cold open (hook)
S(0, 0, calc(), (1200, 640, 2200), (1200, 600, 1700), tint=WARM, at=OFF - 0.01)
S(1, 0, calc(d=4), (1200, 640, 1500), WIN(2), tint=WARM)
S(1, 0.55, wv("cat"), WIDE, (1200, 675, 2000), tint=WARM)
S(2, 0, wv("yard"), WIDE, (1200, 700, 1900), tint=WARM)
S(3, 0, wv("yard_l"), (1200, 675, 2200), (900, 760, 1200), tint=WARM)
S(4, 0, wv("gate"), WIDE, (1100, 700, 1700), tint=WARM)
S(4, 0.5, wv("hall_step"), WIDE, (1150, 600, 1600), tint=WARM)
S(5, 0, calc(d=23), (1200, 640, 1600), WIN(23), tint=WARM)
S(6, 0, wv("bed_door"), (1200, 675, 2000), (1450, 640, 1100), tint=WARM, fx=[DARK(lambda u: 1 - 0.3 * u)])
S(7, 0, painted_world(), (1200, 700, 2400), (1000, 640, 1800), [P_(MARCUS, 1000, 640, 0.7, "half", "closed", (0.3, 0.2), "worried")], SEP, [PAINTFX, DARK(lambda u: min(1, u * 3))])
# --- act 1: Marcus, the kids, the house
S(8, 0, static(LIV_D), WIDE, (1300, 680, 2000), [M_LIV(1380, "open", (0.3, 0))], MORN)
S(8, 0.5, bg_close(LIV_D), CLOSE, (1200, 620, 1000), CU(MARCUS, "half", "smile", (0.2, 0)), MORN)
S(9, 0, ext("d"), WIDE, (1500, 700, 1800), tint=DAY)
S(9, 0.55, ext("d"), (1650, 700, 1100), (1650, 660, 900), tint=DAY)
S(10, 0, bg_close(LIV_D), CLOSE, (1200, 630, 1050), CU(MARCUS, "open", "smile", (0.4, 0.1), "raised"), MORN)
S(11, 0, bg_close(LIV_D), CLOSE, (1200, 630, 1000), CU(ZOE, "half", "closed", (-0.5, 0.3)), MORN)
S(11, 0.6, bg_close(LIV_D), (1200, 640, 950), (1200, 620, 850), CU(ZOE, "down", "closed", (0, 1), "worried"), MORN)
S(12, 0, bg_close(LIV_D), CLOSE, (1200, 630, 1050), CU(THEO, "wide", "smile", (0.3, 0), "raised", sc=0.95), MORN)
S(13, 0, static(LIV_D), WIDE, (1200, 700, 1900), [T_LIV(700, "open", (0.6, 0)), M_LIV(1250, "open", (-0.4, 0)), Z_LIV(1650, "half", (-0.6, 0.3))], MORN)
S(13, 0.55, bg_close(LIV_D), CLOSE, (1200, 620, 950), CU(MARCUS, "down", "closed", (0, 0.6), "worried"), MORN)
S(14, 0, ext("d"), WIDE, (1300, 700, 2100), tint=DAY)
S(14, 0.35, ext("d"), (960, 1050, 700), (900, 1050, 600), tint=DAY)
S(14, 0.65, ext("d"), (760, 650, 900), (840, 760, 700), tint=DAY)
S(15, 0, static(LIV_D), WIDE, (1200, 600, 2000), tint=MORN)
S(15, 0.4, static(LIV_D), (1000, 780, 900), (1000, 760, 800), tint=MORN)
S(15, 0.7, static(LIV_D), (1000, 480, 700), (1000, 470, 600), tint=MORN)
S(16, 0, estate(), WIDE, (1300, 600, 1900), tint=DAY)
S(16, 0.5, estate(), WIDE, (1000, 660, 2000), [F_(MARCUS, mv(1900, 1600), 1300, 0.34, "open", "closed", (-0.6, 0), walk=WALK(0.9, 1.0)), F_(THEO, mv(2150, 1900), 1300, 0.29, "wide", "closed", (-0.6, 0), walk=WALK(1.0, 1.0))], DAY)
S(17, 0, estate(), (700, 300, 1300), (1000, 300, 1200), tint=DAY)
S(17, 0.5, estate(), (700, 700, 1200), (500, 700, 1100), tint=DAY)
S(18, 0, estate(), (1400, 640, 1800), (1400, 640, 1500), [F_(VARGA, 1500, 1300, 0.34, "half", "closed", (-0.6, 0))], DAY)
S(18, 0.5, bg_close(EST), CLOSE, (1200, 620, 1000), CU(VARGA, "half", "closed", (0, 0)), DAY)
S(19, 0, estate(), (1200, 700, 1300), (1200, 640, 900), [F_(THEO, 1000, 1300, 0.29, "wide", "smile", (0.6, -0.3), "raised")], DAY)
S(19, 0.5, calc(d=0), (1200, 700, 2000), (1200, 640, 1600), tint=DAY)
S(20, 0, calc(d=0), (1200, 640, 1600), (1200, 800, 1000), tint=DAY)
S(21, 0, bg_close(EST), CLOSE, (1200, 620, 1000), CU(VARGA, "half", "smile", (0, 0)), DAY)
S(22, 0, bg_close(EST), CLOSE, (1200, 620, 1000), CU(MARCUS, "open", "closed", (0.4, 0), "raised"), DAY)
S(23, 0, estate(), (1250, 640, 1900), (1300, 640, 1700), [F_(THEO, 900, 1300, 0.29, "open", "closed", (0.6, 0)), F_(MARCUS, 650, 1300, 0.34, "open", "closed", (0.6, 0)), F_(VARGA, 1600, 1300, 0.34, "half", "closed", (-1, 0))], DAY)
S(23, 0.5, bg_close(EST), CLOSE, (1200, 620, 900), CU(VARGA, "open", "closed", (0.3, 0.2)), DAY)
S(24, 0, bg_close(EST), CLOSE, (1200, 620, 1000), CU(VARGA, "half", "closed", (0, 0), "raised"), DAY)
S(25, 0, bg_close(EST), CLOSE, (1200, 620, 1000), CU(MARCUS, "half", "closed", (0.4, 0.2), "worried"), DAY)
S(26, 0, estate(), (1300, 640, 1600), (1300, 620, 1300), [F_(THEO, 1000, 1300, 0.29, "open", "closed", (0.6, -0.2)), F_(VARGA, 1450, 1300, 0.34, "half", "closed", (-1, 0.3))], DAY)
S(27, 0, bg_close(EST), CLOSE, (1200, 640, 900), CU(VARGA, "half", "smile", (-0.3, 0.3)), DAY, [DARK(0.9)])
S(28, 0, cal_back(), WIDE, (1200, 675, 2100), tint=WARM)
S(29, 0, cal_back(), (700, 360, 1200), (1900, 360, 1200), tint=WARM)
S(29, 0.6, cal_back(), (800, 880, 1200), (900, 880, 1100), tint=WARM)
S(30, 0, cal_back(), (840, 340, 900), (840, 360, 750), tint=WARM)
S(31, 0, bg_close(LIV_D), CLOSE, (1200, 620, 1000), CU(MARCUS, "half", "smile", (0, 0.5)), MORN)
S(32, 0, cal_back(), (1200, 675, 1800), (1200, 675, 1500), tint=WARM, fx=[DARK(0.8)])
S(33, 0, living("n", fire=True), WIDE, (1000, 560, 1400), [M_LIV(1300, "open", (-0.6, 0), "neutral")], WARM)
S(33, 0.5, living("n"), (1000, 420, 700), (1000, 400, 560), tint=WARM)
S(34, 0, living("n"), WIDE, (700, 640, 1700), [T_LIV(560, "wide", (-0.6, -0.4), "raised"), M_LIV(860, "open", (-0.6, -0.2))], WARM)
S(34, 0.55, hall("n", [F_(ZOE, 1700, 1000 - 0.0, 0.26, "half", "closed", (-0.8, 0.3))]), (1500, 640, 1500), (1550, 620, 1300), tint=WARM)
# --- the first windows
S(35, 0, living("d"), (1000, 560, 1300), (1000, 500, 1100), [T_LIV(1120, "wide", (-0.6, -0.5), "raised", "idle")], MORN)
S(36, 0, calc(), CAL_WIDE(), WIN(1), tint=WARM)
S(36, 0.45, wv("yard"), WIDE, (1200, 700, 1700), tint=WARM)
S(37, 0, wv("cat"), WIDE, (1300, 700, 1700), tint=WARM)
S(38, 0, wv("rosie"), WIDE, (1200, 640, 1600), tint=WARM)
S(39, 0, wv("fire"), WIDE, (1300, 760, 1700), tint=WARM)
S(40, 0, living("d"), (1000, 640, 1500), (1050, 620, 1300), [T_LIV(1120, "open", (-0.6, -0.5), "raised", "idle")], MORN)
S(40, 0.5, bg_close(LIV_D), CLOSE, (1200, 620, 1000), CU(THEO, "wide", "smile", (-0.4, -0.3), "raised", sc=0.95), MORN)
S(41, 0, living("d"), (1100, 640, 1600), (1150, 620, 1400), [T_LIV(820, "open", (0.6, -0.4)), Z_LIV(1250, "open", (-0.6, -0.4))], MORN)
S(41, 0.5, bg_close(LIV_D), CLOSE, (1200, 620, 1000), CU(ZOE, "half", "smile", (0, -0.3), "raised"), MORN)
S(42, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 1000), CU(THEO, "open", "closed", (0.4, 0), sc=0.95), NIGHT)
S(43, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 1000), CU(MARCUS, "half", "smile", (-0.4, 0)), NIGHT)
S(44, 0, bg_close(LIV_N, True), CLOSE, (1200, 640, 900), CU(THEO, "open", "closed", (0, 0), "worried", sc=0.95), NIGHT)
S(45, 0, wv("rosie"), (1200, 640, 1200), (1200, 600, 900), tint=WARM, fx=[DARK(0.85)])
# --- the yard is our yard
S(46, 0, living("d"), (1100, 600, 1500), (1050, 560, 1200), [M_LIV(1300, "half", (-0.8, -0.3), pose="idle")], MORN)
S(46, 0.55, calc(), CAL_WIDE(), WIN(1), tint=WARM)
S(47, 0, wv("yard"), (1200, 700, 1500), (700, 780, 900), tint=WARM)
S(48, 0, living("d"), (1500, 560, 1300), (1640, 480, 900), [M_LIV(1640, "open", (0, -0.3), "worried")], MORN)
S(49, 0, ext("d"), (960, 1000, 1200), (800, 800, 1000), tint=DAY)
S(50, 0, bg_close(LIV_D), CLOSE, (1200, 620, 950), CU(MARCUS, "wide", "closed", (0.6, 0), "worried"), MORN)
S(51, 0, bg_close(LIV_D), CLOSE, (1200, 630, 1050), CU(MARCUS, "half", "closed", (0, 0.4), "worried"), MORN)
S(52, 0, living("d"), WIDE, (1200, 640, 2000), [T_LIV(700, "open", (0.6, 0)), M_LIV(1600, "half", (-0.6, 0.3), "worried")], MORN)
S(53, 0, living("d"), (1000, 600, 1400), (1000, 560, 1100), [T_LIV(1120, "wide", (-0.6, -0.5), "worried", "idle")], MORN)
S(54, 0, living("d"), (1100, 620, 1600), (1150, 600, 1300), [T_LIV(800, "wide", (0.6, -0.4), "worried"), M_LIV(1300, "open", (-0.6, -0.2))], MORN)
S(55, 0, calc(), CAL_WIDE(), WIN(7), tint=WARM)
S(55, 0.5, wv("yard_l"), WIDE, (1200, 700, 1800), tint=WARM)
S(56, 0, wv("yard_l"), (1100, 700, 1500), (840, 740, 900), tint=WARM)
S(57, 0, wv("yard_l"), (840, 740, 900), (800, 560, 500), tint=WARM)
S(57, 0.55, static(np.full((SH, SW, 3), 70, np.uint8), None), (1200, 675, 2400), (1200, 500, 1700), [LOD(1200, 1300, 0.62)], WARM, [PAINTFX])
S(58, 0, static(np.full((SH, SW, 3), 70, np.uint8), None), (1200, 420, 900), (1200, 440, 650), [LOD(1200, 1600, 0.85)], WARM, [PAINTFX])
S(59, 0, bg_close(LIV_D), CLOSE, (1200, 620, 1000), CU(THEO, "wide", "closed", (-0.3, 0), "worried", sc=0.95), MORN)
S(60, 0, living("d"), (1300, 640, 1700), (1400, 640, 1600), [F_(ZOE, mv(1800, 1400), 1085, 0.28, "half", "closed", (-0.6, 0), walk=WALK(0.9)), T_LIV(800, "wide", (0.6, 0), "worried")], MORN)
S(61, 0, bg_close(LIV_D), CLOSE, (1200, 620, 1000), CU(ZOE, "half", "smile", (-0.6, 0), "raised"), MORN)
# --- 3 AM: the figure in the yard (scare 1)
S(62, 0, up(dark=True), WIDE, (1200, 640, 2000), tint=COLD, fx=[DARK(0.8)])
S(63, 0, ext("n"), WIDE, (1300, 640, 2000), tint=NIGHT)
S(63, 0.55, up(dark=True, chars=[F_(MARCUS, mv(1250, 1350), 1200, 0.36, "half", "closed", (0, 0), walk=WALK(0.7))]), (1200, 640, 1900), (1250, 640, 1700), tint=COLD, fx=[DARK(0.8)])
S(64, 0, bath(), (1200, 675, 2400), (1200, 600, 1700), [P_(MARCUS, 1900, 760, 0.85, "half", "closed", (-1, 0))], COLD)
S(64, 0.6, bath(), (1200, 580, 1300), (1220, 600, 1100), tint=COLD)
S(65, 0, bath([BATH_LOD()]), (1220, 600, 1100), (1237, 640, 700), tint=COLD, fx=[SHK(4, 0.3)], at=SC_YARD)
S(66, 0, bath([BATH_LOD()]), (1237, 640, 700), (1237, 620, 520), tint=COLD)
S(67, 0, bg_close(BATH, True), CLOSE, (1200, 620, 900), CU(MARCUS, "wide", "closed", (-0.5, 0.2), "worried"), COLD)
S(68, 0, bath([BATH_LOD()]), (1237, 620, 560), (1237, 620, 520), tint=COLD)
S(69, 0, bath([BATH_LOD(turn=lambda u: min(0.97, u * 1.2))]), (1237, 620, 560), (1237, 620, 480), tint=COLD)
S(70, 0, bath([BATH_LOD(turn=0.99)]), (1237, 620, 480), (1237, 620, 440), tint=COLD)
S(71, 0, bath([BATH_LOD(turn=0.995, alpha=lambda u: max(0, 1 - u * 2))]), (1237, 620, 520), (1237, 620, 800), tint=COLD)
S(72, 0, bg_close(BATH, True), CLOSE, (1200, 620, 1000), CU(MARCUS, "wide", "open", (-0.4, 0.3), "worried"), COLD)
S(73, 0, ext("d", [F_(MARCUS, mv(1300, 850), 1290, 0.25, "down", "closed", (-0.6, 0.6), "worried", walk=WALK(0.8, 0.8))]), WIDE, (1000, 900, 1600), tint=DAY)
def slots(lay, t, u):
    for dx in (-40, 40): cv2.rectangle(lay, (700 + dx - 6, 1080), (700 + dx + 6, 1130), (120, 130, 150), -1); cv2.rectangle(lay, (700 + dx - 6, 1080), (700 + dx + 6, 1130), (60, 64, 80), 2)
    return lay
S(74, 0, ext("d", [slots]), (700, 1100, 700), (700, 1100, 450), tint=DAY)
# --- he comes closer
S(75, 0, calc(), CAL_WIDE(), WIN(8), tint=WARM)
S(75, 0.45, wv("gate"), WIDE, (1300, 760, 1600), tint=WARM)
S(76, 0, wv("path"), WIDE, (1500, 760, 1400), tint=WARM)
S(77, 0, wv("steps"), WIDE, (1600, 700, 1300), tint=WARM)
S(78, 0, living("n"), WIDE, (1200, 640, 2100), tint=NIGHT)
S(79, 0, hall("n"), WIDE, (1300, 600, 1800), tint=WARM)
PIN = lambda x, y: (lambda lay, t, u: (cv2.circle(lay, (x, y), 9, (206, 168, 72), -1, cv2.LINE_AA), cv2.line(lay, (x - 4, y + 6), (x - 12, y + 26), (176, 140, 60), 3, cv2.LINE_AA), cv2.line(lay, (x + 4, y + 6), (x + 14, y + 24), (176, 140, 60), 3, cv2.LINE_AA), lay)[-1])
S(80, 0, hall("n", [PIN(470, 1020)]), (470, 1000, 500), (470, 1010, 360), tint=WARM)
S(80, 0.5, hall("n", [PIN(1240, 945)]), (1240, 930, 600), (1240, 940, 420), tint=WARM)
S(81, 0, bg_close(HALL), CLOSE, (1200, 620, 1000), CU(MARCUS, "half", "closed", (0, 0.6), "worried", "idle"), WARM)
S(82, 0, living("n", couch=[(MARCUS, "open", (0.6, 0), "neutral", "idle"), (THEO, "half", (-0.6, 0), "worried", "idle")]), (1900, 640, 1100), (1950, 640, 900), tint=WARM)
S(83, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 1000), CU(THEO, "open", "closed", (0, 0), "worried", sc=0.95), WARM)
S(84, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 1000), CU(MARCUS, "open", "smile", (0.4, 0)), WARM)
S(85, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 950), CU(THEO, "half", "closed", (0, 0.3), "worried", sc=0.95), WARM)
S(86, 0, bg_close(LIV_N, True), (1200, 620, 1000), (1200, 620, 820), CU(THEO, "open", "closed", (0, 0), "worried", sc=0.95), WARM, [DARK(lambda u: 1 - 0.3 * u)])
# --- the night of the 11th: fake-out
S(87, 0, up(dark=True), WIDE, (1200, 640, 2000), tint=COLD, fx=[DARK(0.7)])
S(88, 0, hall("dark"), WIDE, (1000, 640, 1800), tint=COLD)
S(89, 0, hall("dark", [F_(MARCUS, mv(2000, 1250), mv(440, 1000), 0.36, "wide", "closed", (-1, 0.3), "worried", walk=WALK(0.6), pose="flash")]), WIDE, (1300, 600, 2000), tint=COLD, fx=[FL(lambda u, t: lerp(1700, 1000, u), lambda u, t: lerp(500, 800, u), 520, 0.25)])
S(90, 0, hall("dark"), (900, 640, 1400), (760, 640, 1000), tint=COLD, fx=[FL(lambda u, t: 960 + 120 * math.sin(t * 2), 520, 620, 0.3)])
S(91, 0, hall("dark"), (760, 600, 800), (760, 620, 620), tint=COLD, fx=[FL(960, 500, 640, 0.3)])
S(92, 0, bg_close(HALL, True), CLOSE, (1200, 620, 950), CU(MARCUS, "wide", "gasp", (-0.6, 0), "angry", "flash"), COLD, [FL(1400, 520, 600, 0.35), SHK(6)])
S(93, 0, hall("i"), (760, 640, 1400), (760, 640, 1200), tint=WARM, fx=[FLASH(0.0, 140), SHK(8, 0.4)], at=SC_FAKE)
S(94, 0, hall("i"), (900, 620, 1600), (1000, 620, 1800), tint=WARM)
S(95, 0, bg_close(HALL), CLOSE, (1200, 620, 1000), CU(MARCUS, "half", "smile", (0, 0.3), "raised"), WARM)
S(96, 0, bg_close(HALL), CLOSE, (1200, 640, 950), CU(MARCUS, "open", "closed", (0, 1), "neutral"), WARM)
S(97, 0, hall("i", [PIN(470, 1020)]), (470, 1000, 600), (470, 1010, 380), tint=WARM)
def slot_swing(lay, t, u):
    a = math.sin(t * 6) * 6 * (1 - u); cv2.rectangle(lay, (408, int(566 + a)), (532, int(580 + a)), (206, 168, 72), -1); return lay
S(98, 0, hall("i", [slot_swing]), (470, 600, 700), (470, 580, 520), tint=WARM)
# --- day 12: the porch; Zoe's secret; the scrape (mid twist)
S(99, 0, calc(), CAL_WIDE(), WIN(12), tint=WARM)
S(99, 0.45, wv("z_porch"), WIDE, (1650, 640, 1300), tint=WARM)
S(100, 0, living("d"), (1000, 600, 1500), (1000, 580, 1300), [M_LIV(1250, "open", (-0.6, -0.2), "angry")], MORN)
S(101, 0, living("d"), (1150, 620, 1500), (1150, 620, 1300), [M_LIV(1050, "open", (0.6, 0), "raised"), Z_LIV(1350, "wide", (-0.6, 0), "worried", "idle")], MORN)
S(102, 0, bg_close(LIV_D), CLOSE, (1200, 620, 950), CU(ZOE, "wide", "closed", (-0.3, 0), "worried"), MORN)
S(103, 0, hall("nd"), (1500, 600, 1700), (1300, 640, 1500), tint=COLD)
S(104, 0, living("dark", fire=False), (1000, 600, 1400), (1050, 560, 1100), [F_(ZOE, 1120, 1085, 0.28, "open", "closed", (-0.8, -0.5), "worried", pose="flash")], COLD, [FL(1000, 480, 300, 0.2)])
S(105, 0, calc(), (*A.win_center_close(12), 900), WIN(12), tint=COLD, fx=[FL(1000, 600, 600, 0.3)])
S(106, 0, living("n", fire=False), (1050, 600, 1500), (1050, 600, 1400), [F_(ZOE, 1120, 1085, 0.28, "wide", "gasp", (0.6, 0), "worried", pose="scared")], WARM, [SHK(6, 0.3)])
S(107, 0, bg_close(LIV_N), CLOSE, (1200, 620, 1000), CU(ZOE, "down", "closed", (0, 0.6), "worried"), WARM)
S(108, 0, wv("z_porch"), WIDE, (1300, 640, 1500), tint=WARM)
S(108, 0.5, wv("z_gate"), WIDE, (1200, 700, 1600), tint=WARM)
S(109, 0, bg_close(LIV_N), CLOSE, (1200, 620, 1000), CU(ZOE, "open", "closed", (0.3, 0), "angry"), WARM)
S(109, 0.55, bg_close(LIV_N), (1200, 640, 950), (1200, 620, 850), CU(ZOE, "half", "closed", (0, 0.4), "worried"), WARM)
S(110, 0, bg_close(LIV_N), CLOSE, (1200, 620, 1000), CU(MARCUS, "half", "smile", (-0.3, 0), "worried"), WARM)
S(111, 0, living("n", fire=False), WIDE, (1100, 640, 1700), [Z_LIV(800, "down", (0.6, 0.3), "worried"), M_LIV(1350, "open", (-0.6, 0), "raised")], WARM)
S(111, 0.55, bg_close(LIV_N), CLOSE, (1200, 620, 1000), CU(MARCUS, "open", "smile", (0.4, 0)), WARM)
S(112, 0, bg_close(LIV_N), CLOSE, (1200, 620, 900), CU(ZOE, "open", "closed", (0.4, 0), "worried"), WARM)
S(113, 0, living("n", fire=False), (1000, 620, 1300), (1000, 600, 1000), [F_(MARCUS, 1150, 1090, 0.31, "down", "closed", (-0.6, -0.4), "neutral", pose="idle")], WARM)
S(114, 0, bg_close(LIV_N), CLOSE, (1200, 620, 1000), CU(MARCUS, "down", "closed", (-0.3, -0.4), "neutral", "idle"), WARM)
def scrape(t0, t1):
    def f(t):
        img = WVIMG("hall_step").copy(); top = WVIMG("z_porch")
        u = min(1, max(0, (t - t0) / (t1 - t0))); w = int(1440 * ease(u)); x0 = 480
        img[135:1215, x0 + w:x0 + 1440] = top[135:1215, x0 + w:x0 + 1440]
        if 0 < u < 1:
            for k in range(8): cv2.ellipse(img, (x0 + w, 200 + k * 130), (20, 30), 0, 90, 270, (30, 28, 30), 6, cv2.LINE_AA)   # curls of black paint
            cv2.rectangle(img, (x0 + w - 6, 140), (x0 + w + 4, 1210), (200, 200, 210), -1)
        return img
    f.atm = None; return f
S(115, 0, scrape(L(115), L(118)), (1200, 675, 2000), (1200, 675, 1800), tint=WARM)
S(116, 0, scrape(L(115), L(118)), (1200, 675, 1800), (1100, 675, 1500), tint=WARM)
S(117, 0, scrape(L(115), L(118)), (1100, 675, 1500), (1100, 700, 1400), tint=WARM)
S(118, 0, wv("hall_step"), (1150, 600, 1500), (1160, 520, 1200), tint=WARM)
S(119, 0, wv("hall_step"), (1160, 360, 900), (1160, 320, 620), tint=WARM, fx=[SHK(2)])
S(120, 0, bg_close(LIV_N), CLOSE, (1200, 620, 900), CU(ZOE, "wide", "gasp", (0, 0), "worried", "scared"), WARM, [SHK(3, 0.5)])
S(121, 0, bg_close(LIV_N), CLOSE, (1200, 620, 1000), CU(ZOE, "wide", "closed", (0.2, 0), "worried"), WARM)
S(121, 0.5, wv("z_yard_far"), WIDE, (500, 800, 1300), tint=WARM)
S(122, 0, bg_close(LIV_N), (1200, 620, 1000), (1200, 620, 850), CU(ZOE, "open", "closed", (0, 0.2), "worried"), WARM)
S(123, 0, bg_close(LIV_N), CLOSE, (1200, 640, 950), CU(MARCUS, "down", "closed", (0, 1), "worried", "idle"), WARM)
S(124, 0, hall("nd"), (1500, 600, 1500), (1700, 450, 1100), tint=COLD)
# --- night 12: on the couch (big scare)
COUCH3 = [(MARCUS, "open", (0.4, 0), "worried", "idle"), (THEO, "closed", (0, 0), "neutral", "idle"), (ZOE, "half", (-0.4, 0), "worried", "idle")]
COUCH3S = [(MARCUS, "closed", (0, 0), "neutral", "idle"), (THEO, "closed", (0, 0), "neutral", "idle"), (ZOE, "closed", (0, 0), "neutral", "idle")]
S(125, 0, living("n", couch=COUCH3), WIDE, (1900, 640, 1500), tint=WARM)
S(126, 0, living("n", couch=COUCH3S), (2000, 600, 1100), (2000, 600, 1000), tint=WARM, fx=[DARK(lambda u: 1 - 0.4 * ease(u))])
S(127, 0, up(dark=True), WIDE, (1200, 500, 1700), tint=COLD, fx=[LIGHTS_OFF(L(127), E(127), 3)])
S(127, 0.5, hall("dark"), (1300, 500, 1800), (1300, 640, 2000), tint=COLD)
S(128, 0, hall("dark"), (1600, 500, 1300), (1300, 760, 1300), tint=COLD)
S(129, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 1000), CU(MARCUS, "wide", "closed", (0.6, -0.3), "worried"), COLD)
S(130, 0, living("dark", fire=False, couch=COUCH3), (2000, 640, 1200), (2000, 640, 1100), tint=COLD)
S(131, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 950), CU(MARCUS, "closed", "closed", (0, 0), "worried"), COLD)
def sheet_slide(lay, t, u):
    x = int(lerp(1500, 1700, ease(u))); cv2.fillPoly(lay, [np.array([(x - 160, 1060), (x + 40, 1060), (x + 60, 1075), (x - 140, 1075)], np.int32)], (30, 28, 32), cv2.LINE_AA); return lay
S(132, 0, living("dark", fire=False, couch=COUCH3, chars_back=[sheet_slide]), (1700, 980, 900), (1760, 980, 700), tint=COLD)
S(133, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 900), CU(MARCUS, "wide", "closed", (0.3, 0.6), "worried"), COLD)
def couch_scare(t):
    u = (t - SC_COUCH[0]) / (SC_COUCH[1] - SC_COUCH[0]); lay = (LIV_N * 0.32).astype(np.uint8)
    sc = lerp(0.6, 1.7, ease(min(1, u * 2.5)))
    LOD(1200, 500 + 1630 * sc, sc, "grin", ex=0.5, unfold=lambda u_: min(1, u * 3.0))(lay, t, u)
    return lay
couch_scare.atm = None
S(133, 0, couch_scare, WIDE, (1200, 520, 1900), tint=COLD, fx=[SHK(30, 1.2), FLASH(0.25, 160), CHROMA(12), DARK(lambda u: 1.0 if u < 0.9 else (1 - u) / 0.1)], at=SC_COUCH[0])
S(134, 0, living("dark", fire=False, couch=[(MARCUS, "wide", (0.6, -0.4), "worried", "scared"), (THEO, "closed", (0, 0), "neutral", "idle"), (ZOE, "wide", (-0.6, -0.4), "worried", "scared")],
       chars_back=[LOD(1560, 1060, 0.5, "smile", ex=0.4, unfold=lambda u: min(1, u * 4))]), (1700, 600, 1500), (1650, 560, 1300), tint=COLD, fx=[SHK(4), FL(1560, 560, 600, 0.5)])
S(135, 0, static((LIV_N * 0.46).astype(np.uint8), None), (1200, 500, 1100), (1200, 520, 850), [LOD(1200, 520 + 1630 * 1.6, 1.6, "smile", ex=0.0)], COLD, [SHK(2)])
S(136, 0, static((LIV_N * 0.46).astype(np.uint8), None), (1200, 520, 900), (1200, 520, 800), [LOD(1200, 520 + 1630 * 1.6, 1.6, "smile", ex=lambda u: lerp(0, 1.0, ease(u)), ey=lambda u: 0.6 * ease(u))], COLD)
S(136, 0.6, living("dark", fire=False, couch=COUCH3S), (2010, 640, 700), (2010, 640, 600), tint=COLD)
S(137, 0, living("n", fire=False, couch=[(MARCUS, "wide", (0.6, 0), "angry", "scared"), (THEO, "wide", (0, 0), "worried", "scared"), (ZOE, "wide", (-0.6, 0), "worried", "scared")]), (1950, 640, 1300), (2000, 640, 1100), tint=WARM, fx=[SHK(10, 0.5), FLASH(0.7, 120)])
def pillow_pin(lay, t, u): return PIN(2010, 880)(lay, t, u)
S(138, 0, living("n", fire=False, couch=[(MARCUS, "wide", (0.3, 0.5), "worried", "idle"), (THEO, "wide", (0, 0.5), "worried", "idle"), (ZOE, "wide", (-0.3, 0.5), "worried", "idle")]), (2000, 760, 800), (2010, 860, 400), [pillow_pin], WARM)
# --- repainting; the boarded farm; the paint war
S(139, 0, living("d"), (1050, 620, 1400), (1050, 580, 1100), [F_(ZOE, 1120, 1085, 0.28, "down", "closed", (-0.8, -0.5), "worried", pose="flash")], MORN)
S(140, 0, wv("z_yard_far"), WIDE, (500, 780, 1200), tint=WARM)
S(141, 0, living("n", couch=COUCH3S), WIDE, (1900, 640, 1500), tint=WARM)
S(142, 0, ext("d"), WIDE, (1300, 700, 1800), tint=DAY)
S(142, 0.5, bg_close(EXT_D), CLOSE, (1200, 620, 1000), CU(MARCUS, "open", "closed", (0.4, 0), "worried"), DAY)
S(143, 0, scene(FARM, (), None), WIDE, (900, 700, 1500), tint=DAY)
S(143, 0.5, scene(FARM, (), None), (900, 900, 700), (900, 920, 550), tint=DAY)
S(144, 0, scene(FARM, [F_(NEIGHBOR, mv(1900, 1750), 1050, 0.22, "open", "closed", (-0.6, 0), walk=WALK(0.8, 0.6)), F_(MARCUS, 1450, 1080, 0.24, "open", "closed", (0.6, 0))], None), (1600, 760, 1200), (1650, 760, 1000), tint=DAY)
S(145, 0, bg_close(FARM), CLOSE, (1200, 620, 1000), CU(NEIGHBOR, "open", "closed", (-0.3, 0), "worried"), DAY)
S(146, 0, bg_close(FARM), CLOSE, (1200, 620, 1000), CU(NEIGHBOR, "wide", "closed", (0, 0), "worried"), DAY)
S(146, 0.5, scene(FARM, [F_(MARCUS, 1450, 1080, 0.24, "half", "closed", (0.6, 0), "worried")], None), (1600, 760, 1200), (1700, 760, 1500), tint=DAY)
S(147, 0, living("d"), (1000, 600, 1400), (1000, 560, 1100), [T_LIV(1120, "half", (-0.6, -0.5), "worried", "idle")], MORN)
S(148, 0, wv("hall_door"), WIDE, (700, 640, 1500), tint=WARM)
S(148, 0.35, wv("kitchen_door"), WIDE, (1500, 640, 1500), tint=WARM)
S(148, 0.7, wv("hall_step"), WIDE, (1150, 600, 1500), tint=WARM)
S(149, 0, living("dark", fire=False), (1050, 600, 1300), (1050, 580, 1100), [F_(ZOE, 1120, 1085, 0.28, "open", "closed", (-0.8, -0.5), "worried", pose="flash"), F_(MARCUS, 1380, 1090, 0.31, "open", "closed", (-0.8, -0.4), "worried", pose="flash")], COLD, [FL(1050, 500, 360, 0.2)])
def peel(key):
    def f(t):
        img = WVIMG(key).copy(); r = np.random.default_rng(3)
        for k in range(14):
            x = int(r.uniform(560, 1840)); y0 = int(r.uniform(160, 700)); cv2.line(img, (x, y0), (x + int(r.uniform(-30, 30)), y0 + int(r.uniform(200, 450))), (26, 24, 28), 4, cv2.LINE_AA)
            cv2.line(img, (x + 3, y0), (x + 3 + int(r.uniform(-30, 30)), y0 + int(r.uniform(200, 450))), (200, 196, 186), 1, cv2.LINE_AA)
        return img
    f.atm = None; return f
S(150, 0, peel("z_yard_far"), WIDE, (1200, 640, 1500), tint=WARM)
S(150, 0.5, peel("z_yard_far"), (1000, 500, 900), (1000, 500, 700), tint=WARM)
S(151, 0, living("dark", fire=False), (1050, 600, 1100), (1050, 560, 900), [F_(ZOE, 1120, 1085, 0.28, "half", "closed", (-0.8, -0.5), "worried", pose="flash")], COLD, [FL(1050, 500, 360, 0.2)])
S(152, 0, up(True), WIDE, (1900, 300, 1200), tint=NIGHT)
S(152, 0.5, up(True, [F_(MARCUS, 1150, 1300, 0.34, "wide", "closed", (0.8, -0.6), "worried")]), (1500, 500, 1800), (1700, 400, 1400), tint=NIGHT)
S(153, 0, static(LIV_L), (570, 300, 500), (570, 300, 420), tint=NIGHT)
S(154, 0, static(LIV_L), (2040, 345, 550), (2040, 345, 450), tint=NIGHT)
S(154, 0.5, static(LIV_L), (1380, 345, 300), (1380, 345, 250), tint=NIGHT, fx=[DARK(0.9)])
S(155, 0, living("n", fire=False, cal=False, cal_fire=True), (1000, 820, 1100), (1000, 820, 900), [M_LIV(1400, "open", (-0.8, 0.4), "angry")], WARM)
S(156, 0, living("n", fire=False, cal=False, cal_fire=True), (1000, 900, 700), (1000, 880, 560), tint=WARM)
def burning_house(t):
    lay = CALBG.copy(); P = {i: "fire_lodger" for i in range(1, 25)}
    X0, Y0, s = A.CAL_IN_CLOSE; X.put_actor(lay, A.winter_house(set(range(1, 25)), P), X0, Y0, s, shadow=0.5)
    fire_draw(lay, t, 2.6, 380, 2020, 1200, 700); return lay
burning_house.atm = None
S(157, 0, burning_house, (1200, 700, 2000), (1200, 640, 1300), tint=WARM, fx=[SHK(3)])
S(157, 0.55, wv("fire_lodger"), WIDE, (1200, 640, 1400), tint=WARM)
S(158, 0, bg_close(LIV_N), CLOSE, (1200, 620, 1000), CU(MARCUS, "wide", "closed", (0, 0.5), "worried", "idle"), WARM)
S(159, 0, calc(), CAL_WIDE(), (1200, 840, 1200), tint=MORN)
S(159, 0.5, living("d"), (1000, 600, 1400), (1000, 560, 1100), [T_LIV(1120, "half", (-0.6, -0.5), "worried", "idle")], MORN)
S(160, 0, kitchen(True), WIDE, (1200, 640, 1700), [F_(MARCUS, 1500, 1250, 0.34, "half", "closed", (-0.4, 0), "worried", pose="phone")], MORN)
S(160, 0.55, bg_close(KIT), CLOSE, (1200, 620, 1000), CU(MARCUS, "open", "closed", (0.3, 0), "worried", "phone"), MORN)
S(161, 0, bg_close(KIT), CLOSE, (1200, 620, 1000), CU(ZOE, "half", "closed", (0.3, 0), "worried", "phone"), MORN)
def call_screen(t):
    lay = (KIT * 0.35).astype(np.uint8); cv2.rectangle(lay, (780, 120), (1620, 1250), (20, 20, 24), -1)
    inner = X.dof(LIV_NEW, 800)[200:1300, 700:1500].copy(); person(inner, RENEE, 400, 420, 0.75, t, "open", "closed", (0, 0), "worried")
    lay[150:1220, 810:1590] = cv2.resize(inner, (780, 1070)); return lay
call_screen.atm = None
S(162, 0, call_screen, (1200, 675, 1500), (1200, 640, 1300), tint=MORN)
S(162, 0.5, bg_close(KIT), CLOSE, (1200, 620, 1000), CU(ZOE, "open", "smile", (0.3, 0), "worried", "phone"), MORN)
S(163, 0, call_screen, (1200, 600, 1300), (1200, 560, 1100), tint=MORN)
S(164, 0, ext("s"), WIDE, (1600, 640, 1800), tint=COLD)
S(165, 0, ext("s"), (900, 1000, 1500), (1300, 900, 1500), tint=COLD)
S(165, 0.5, kitchen(False), (1250, 400, 900), (1250, 380, 700), tint=COLD)
S(166, 0, living("n", couch=COUCH3), WIDE, (1900, 640, 1400), tint=WARM, fx=[DARK(0.85)])
# --- the frightened eyes; the list; the frost
S(167, 0, living("d"), (1000, 560, 1300), (1000, 520, 1000), [M_LIV(1200, "open", (-0.6, -0.4), "worried", "idle")], MORN)
S(168, 0, wv("cat"), WIDE, (700, 640, 1300), tint=WARM)
S(168, 0.5, wv("cat_m"), (700, 640, 1300), (700, 560, 800), tint=WARM)
S(169, 0, wv("cat_m"), (700, 560, 700), (700, 560, 560), tint=WARM)
S(170, 0, wv("fire_w"), WIDE, (700, 640, 900), tint=WARM)
S(171, 0, wv("rosie"), WIDE, (1200, 640, 1500), tint=WARM)
S(172, 0, wv("rosie_look"), (1200, 660, 1300), (1200, 660, 900), tint=WARM)
S(173, 0, wv("rosie_look"), (1200, 660, 700), (1200, 660, 560), tint=WARM, fx=[SHK(1.5)])
S(174, 0, cal_back(), WIDE, (1200, 675, 2000), tint=WARM)
S(175, 0, cal_back(), (1640, 290, 900), (1660, 300, 700), tint=WARM)
S(176, 0, bg_close(LIV_D), CLOSE, (1200, 620, 950), CU(MARCUS, "wide", "closed", (0, 0.4), "worried"), MORN)
S(177, 0, cal_back(), (1200, 675, 2200), (1200, 675, 2400), tint=WARM, fx=[DARK(0.8)])
S(178, 0, living("dark", fire=False), (1500, 600, 1500), (1400, 600, 1300), [F_(THEO, 1250, 1080, 0.26, "wide", "closed", (0.6, 0), "worried", pose="scared")], COLD)
S(179, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 1000), CU(THEO, "wide", "closed", (0, 0), "worried", "scared", sc=0.95), COLD)
S(180, 0, calc(), CAL_WIDE(), WIN(3), tint=COLD, fx=[FL(1000, 600, 600, 0.3)])
S(180, 0.5, wv("rosie_frost"), WIDE, (1200, 700, 1500), tint=COLD)
S(181, 0, wv("rosie_frost"), (1200, 1000, 900), (1200, 1000, 760), tint=COLD)
S(182, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 1000), CU(THEO, "wide", "closed", (0, 0.3), "worried", sc=0.95), COLD)
S(182, 0.5, bg_close(LIV_N, True), (1200, 900, 900), (1200, 950, 800), CU(THEO, "wide", "closed", (0, 0.3), "worried", "idle", sc=0.95), COLD)
S(183, 0, calc(d=19), (1200, 640, 2200), (1200, 640, 1600), tint=COLD)
S(184, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 950), CU(MARCUS, "open", "closed", (0, 0), "worried"), COLD)
# --- Dad opens the doors now
S(185, 0, living("d"), (1050, 600, 1400), (1050, 560, 1100), [F_(MARCUS, 1200, 1090, 0.31, "open", "closed", (-0.8, -0.4), "worried", pose="idle")], MORN)
S(186, 0, wv("landing"), WIDE, (500, 640, 1300), tint=WARM)
S(187, 0, bg_close(LIV_D), CLOSE, (1200, 620, 1000), CU(THEO, "half", "open", (0, 0.4), "worried", sc=0.95), MORN)
S(187, 0.5, bg_close(LIV_D), CLOSE, (1200, 620, 950), CU(MARCUS, "open", "smile", (0.4, 0.2), "worried"), MORN)
S(188, 0, bg_close(LIV_D), CLOSE, (1200, 620, 1000), CU(ZOE, "open", "closed", (0.4, 0), "neutral"), MORN)
S(188, 0.5, living("d"), (1150, 700, 1500), (1150, 680, 1300), [F_(MARCUS, 1000, 1090, 0.31, "open", "closed", (0.6, 0)), F_(ZOE, 1300, 1085, 0.28, "open", "smile", (-0.6, 0))], MORN)
S(189, 0, living("n", couch=[(MARCUS, "open", (0.6, 0), "neutral", "idle"), (THEO, "closed", (0, 0), "neutral", "idle"), (ZOE, "open", (-0.6, 0), "worried", "idle")]), (2000, 640, 1100), (2000, 640, 950), tint=WARM)
S(189, 0.5, bg_close(LIV_N), CLOSE, (1200, 620, 1000), CU(ZOE, "half", "open", (-0.4, 0.2), "worried"), WARM)
S(190, 0, bg_close(LIV_N), CLOSE, (1200, 620, 1000), CU(MARCUS, "half", "smile", (0.4, 0), "neutral"), WARM)
S(190, 0.5, living("n", couch=[(MARCUS, "closed", (0, 0), "neutral", "idle"), (THEO, "closed", (0, 0), "neutral", "idle"), (ZOE, "closed", (0, 0), "neutral", "idle")]), WIDE, (1900, 640, 1600), tint=WARM)
S(191, 0, wv("up_far"), WIDE, (1000, 640, 1300), tint=WARM)
S(192, 0, wv("up_mid"), WIDE, (1500, 640, 1200), tint=WARM)
S(193, 0, living("d"), (1050, 600, 1300), (1050, 560, 1000), [F_(MARCUS, 1200, 1090, 0.31, "wide", "closed", (-0.8, -0.4), "worried", pose="idle")], MORN)
S(194, 0, wv("bed_door"), WIDE, (1450, 640, 1100), tint=WARM)
S(195, 0, living("dark", fire=False), (1050, 600, 1200), (1050, 580, 1000), [F_(ZOE, 1120, 1085, 0.28, "half", "closed", (-0.8, -0.5), "worried", pose="flash"), F_(MARCUS, 1380, 1090, 0.31, "half", "closed", (-0.8, -0.4), "worried", pose="flash")], COLD, [FL(1050, 500, 360, 0.2)])
S(196, 0, bg_close(LIV_D), CLOSE, (1200, 620, 1000), CU(ZOE, "open", "closed", (0, 0), "raised"), MORN)
S(197, 0, bg_close(LIV_D), CLOSE, (1200, 620, 950), CU(ZOE, "wide", "closed", (0, 0), "raised"), MORN)
S(198, 0, bg_close(LIV_D), (1200, 620, 950), (1200, 620, 820), CU(ZOE, "open", "smile", (0.2, 0), "angry"), MORN)
# --- Christmas Eve
S(199, 0, calc(), (1200, 640, 2000), WIN(24), tint=WARM)
S(200, 0, wv("room_locked"), WIDE, (1200, 640, 1600), tint=WARM)
S(201, 0, wv("room_locked"), (1250, 620, 900), (1250, 620, 700), tint=WARM)
S(202, 0, living("n", fire=True), WIDE, (1000, 640, 1800), [T_LIV(700, "open", (0.6, 0), "worried", "flash"), Z_LIV(1250, "open", (-0.6, 0.3), "worried"), M_LIV(1500, "open", (-0.6, 0), "neutral")], WARM)
S(202, 0.5, living("n", fire=True), (1000, 1010, 700), (1000, 1000, 560), tint=WARM)
S(203, 0, calc(), (*A.win_center_close(24), 900), (*A.win_center_close(24), 600), tint=WARM)
S(204, 0, calc(), (*A.win_center_close(24), 600), WIN(24), tint=WARM)
S(205, 0, wv("living_family"), WIDE, (1200, 640, 1600), tint=WARM)
S(205, 0.5, wv("living_family"), (1350, 420, 800), (1350, 420, 640), tint=WARM)
S(206, 0, living("n", fire=False), WIDE, (1000, 760, 1400), [T_LIV(700, "wide", (0.6, 0), "worried", "flash"), Z_LIV(1250, "wide", (-0.6, 0.3), "worried"), M_LIV(1500, "wide", (-0.6, 0), "worried")], COLD, [DARK(lambda u: 1 - 0.5 * ease(min(1, u * 3)))])
S(207, 0, living("dark", fire=False), (1200, 600, 2400), (1200, 640, 2000), [T_LIV(700, "wide", (0.6, -0.4), "worried", "flash"), Z_LIV(1250, "wide", (-0.6, -0.3), "worried", "scared"), M_LIV(1500, "wide", (-0.8, -0.2), "worried")], COLD, [FL(lambda u, t: 1000 + 600 * math.sin(t * 1.4), 600, 500, 0.2)])
S(208, 0, living("dark", fire=False), (1000, 860, 1100), (1000, 860, 900), tint=COLD, fx=[FL(1000, 860, 400, 0.15)])
def fire_emerge(t):
    u = (t - SC_FIRE[0]) / (SC_FIRE[1] - SC_FIRE[0]); lay = (LIV_N * 0.4).astype(np.uint8)
    LOD(1000, 1040, 0.5, "grin", ex=0.0, unfold=min(1, u * 2.0))(lay, t, u)
    return lay
fire_emerge.atm = None
S(208, 0, fire_emerge, (1000, 700, 1500), (1000, 400, 1100), tint=COLD, fx=[SHK(18, 1.0), FLASH(0.3, 140), CHROMA(8)], at=SC_FIRE[0])
S(209, 0, living("dark", fire=False, chars_back=[LOD(1000, 1040, 0.52, "smile")]), WIDE, (1000, 520, 1800), [T_LIV(600, "wide", (0.6, -0.6), "worried", "scared"), M_LIV(1500, "wide", (-0.6, -0.6), "worried", "scared")], COLD, [FL(700, 500, 500, 0.25), SHK(3)])
S(210, 0, static((LIV_N * 0.46).astype(np.uint8), None), (1200, 900, 1400), (1200, 500, 1300), [LOD(1200, 2600, 1.3, "smile", arms="reach")], COLD, [FL(1200, 700, 700, 0.3)])
S(211, 0, static((LIV_N * 0.46).astype(np.uint8), None), (1200, 560, 1000), (1200, 520, 700), [LOD(1200, 520 + 1630 * 1.4, 1.4, "smile")], COLD, [FL(1200, 520, 500, 0.3)])
S(212, 0, static((LIV_N * 0.46).astype(np.uint8), None), (1200, 520, 700), (1200, 520, 600), [LOD(1200, 520 + 1630 * 1.4, 1.4, "faces")], COLD, [FL(1200, 520, 500, 0.35), SHK(1.5)])
S(213, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 950), CU(MARCUS, "wide", "open", (0.6, -0.3), "angry"), COLD, [FL(1200, 500, 700, 0.35)])
S(214, 0, living("dark", fire=False), (1000, 640, 1200), (1000, 580, 1000), [F_(ZOE, 1120, 1085, 0.28, "wide", "closed", (-0.8, -0.5), "worried", pose="flash")], COLD, [FL(1000, 500, 500, 0.3)])
S(214, 0.5, wv("room_locked"), WIDE, (1200, 640, 1700), tint=COLD)
S(215, 0, living("dark", fire=False, chars_back=[LOD(1500, 1060, 0.52, "smile", ex=-0.6, arms="down")]), (1250, 560, 1500), (1250, 540, 1300), [F_(ZOE, 1120, 1085, 0.28, "wide", "gasp", (0.8, -0.5), "worried", pose="flash")], COLD, [FL(1300, 500, 600, 0.3)])
S(216, 0, static((LIV_N * 0.46).astype(np.uint8), None), (1200, 520, 900), (1200, 520, 800), [LOD(1200, 520 + 1630 * 1.4, 1.4, "smile", ex=lambda u: lerp(0, -1, ease(u)))], COLD, [FL(1200, 520, 500, 0.35)])
S(216, 0.5, living("dark", fire=False, chars_back=[LOD(1560, 1060, 0.52, "smile", ex=-1, arms="reach")]), (1300, 560, 1500), (1300, 560, 1300), [F_(ZOE, 1120, 1085, 0.28, "wide", "gasp", (0.8, -0.5), "worried", pose="flash")], COLD, [FL(1300, 500, 600, 0.3)])
S(217, 0, living("dark", fire=False, chars_back=[LOD(1600, 1060, 0.52, "smile", ex=-1, arms="reach")]), (1300, 600, 1600), (1300, 580, 1400), [F_(ZOE, 1000, 1085, 0.28, "wide", "closed", (0.8, -0.5), "worried", pose="flash"), F_(MARCUS, mv(1050, 1300), 1090, 0.31, "wide", "closed", (0.8, -0.5), "angry", walk=WALK(1.2, 0.6))], COLD, [FL(1300, 500, 650, 0.3)])
S(218, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 950), CU(MARCUS, "open", "closed", (0.4, -0.6), "angry"), COLD, [FL(1200, 500, 700, 0.35)])
S(218, 0.55, bg_close(LIV_N, True), (1200, 640, 950), (1200, 620, 800), CU(MARCUS, "open", "closed", (0.4, -0.6), "worried"), COLD, [FL(1200, 500, 700, 0.35)])
S(219, 0, static((LIV_N * 0.46).astype(np.uint8), None), (1200, 600, 1300), (1200, 560, 1100), [LOD(1200, 2600, 1.3, "smile", ex=0.3, turn=lambda u: 0.35 * math.sin(u * math.pi))], COLD, [FL(1200, 520, 500, 0.35)])
def fold_around(t):
    u = min(1, max(0, (t - L(220)) / (E(221) - L(220)))); lay = (LIV_N * 0.46).astype(np.uint8)
    k = 1 - 0.9 * ease(u)
    person(lay, MARCUS, 1200, 640, 0.9 * (0.4 + 0.6 * k), t, "wide", "gasp", (0, -0.3), "worried", "scared")
    for j in range(int(2 + u * 10)):   # layers of black card wrapping around him
        y0 = int(lerp(1350, 120, min(1, (j + 1) / 12))); ang = (j * 37) % 30 - 15
        pts = cv2.boxPoints(((1200, y0), (int(900 * k + 200), 140), ang)).astype(np.int32)
        cv2.fillPoly(lay, [pts], (34, 32, 36), cv2.LINE_AA); cv2.polylines(lay, [pts], True, (196, 186, 160), 3, cv2.LINE_AA)
    return lay
fold_around.atm = None
S(220, 0, fold_around, (1200, 640, 1600), (1200, 640, 1300), tint=COLD, fx=[SHK(6)])
S(221, 0, fold_around, (1200, 640, 1300), (1200, 640, 900), tint=COLD, fx=[SHK(3)])
S(222, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 1000), CU(THEO, "wide", "open", (0.6, 0), "worried", "scared", sc=0.95), COLD, [FL(1200, 500, 700, 0.35)])
S(222, 0.5, bg_close(LIV_N, True), CLOSE, (1200, 620, 950), CU(ZOE, "wide", "open", (0, 0.4), "worried", "flash"), COLD, [FL(1200, 500, 700, 0.35)])
S(223, 0, fold_around, (1200, 300, 800), (1200, 300, 600), tint=COLD, fx=[SHK(2)])
def zoe_moon(t):
    lay = (LIV_N * 0.3).astype(np.uint8); person(lay, ZOE, 1200, 900, 2.4, t, "wide", "open", (0, 0.2), "worried", "flash")
    return lay
zoe_moon.atm = None
S(224, 0, zoe_moon, (1200, 675, 1300), (1200, 675, 2400), tint=WARM, fx=[PAINTFX, DARK(lambda u: 1.0 if u < 0.75 else max(0, 1 - (u - 0.75) * 4))])
# --- epilogue
S(225, 0, ext("m"), WIDE, (1500, 700, 1900), tint=MORN, fx=[DARK(lambda u: min(1, u * 2.5))])
S(226, 0, kitchen(True, [P_(ZOE, 1050, 660, 0.42, "down", "closed", (0.4, 0.4), "worried"), P_(THEO, 1350, 680, 0.38, "half", "closed", (-0.4, 0.4), "worried")], table_front=True), (1250, 700, 1700), (1250, 680, 1400), tint=MORN)
S(226, 0.5, kitchen(True, [F_(RENEE, mv(2300, 1800), 1250, 0.34, "wide", "closed", (-0.6, 0), "worried", walk=WALK(0.9, 0.6)), P_(ZOE, 1050, 660, 0.42, "down", "closed", (0.4, 0.4), "worried"), P_(THEO, 1350, 680, 0.38, "half", "closed", (0.6, 0), "worried")], table_front=True), WIDE, (1400, 680, 2100), tint=MORN)
S(227, 0, ext("s"), WIDE, (700, 900, 1500), tint=COLD)
S(227, 0.5, up(), WIDE, (1200, 600, 1800), tint=COLD, fx=[DARK(0.8)])
S(228, 0, bg_close(KIT), CLOSE, (1200, 620, 1000), CU(ZOE, "half", "closed", (0, 0.3), "worried"), MORN)
S(229, 0, bg_close(LIV_N, True), CLOSE, (1200, 620, 1000), CU(THEO, "open", "closed", (0.3, 0), "worried", sc=0.95), WARM)
def box_scene(t):
    lay = (THRIFT * 0.7).astype(np.uint8); cv2.rectangle(lay, (700, 760), (1700, 1300), (150, 120, 80), -1); cv2.rectangle(lay, (700, 760), (1700, 1300), (24, 22, 24), 4)
    cv2.putText(lay, "DONATE", (900, 1100), cv2.FONT_HERSHEY_SIMPLEX, 4, (40, 30, 30), 10, cv2.LINE_AA)
    X.put_actor(lay, A.winter_house(set(range(1, 24)), {i: ORIG[i] for i in range(1, 24)}, shut24=True), 1200 - A.CW * 0.4 / 2, 790 - A.CH * 0.4, 0.4, shadow=0.5)
    return lay
box_scene.atm = "dust"
S(230, 0, box_scene, WIDE, (1200, 500, 1500), tint=COLD)
S(230, 0.55, box_scene, (1200 + 0.4 * (A.win_rect(24)[0] + 95 - 600), 790 - A.CH * 0.4 + 0.4 * (A.win_rect(24)[1] + 84), 500), (1200 + 0.4 * (A.win_rect(24)[0] + 95 - 600), 790 - A.CH * 0.4 + 0.4 * (A.win_rect(24)[1] + 84), 380), tint=COLD)
S(231, 0, cal_back(5), WIDE, (1000, 780, 1200), tint=WARM)
S(232, 0, cal_back(5), (1060, 830, 900), (1060, 830, 700), tint=WARM)
# --- inside the Winter House
S(233, 0, painted_world([P_(MARCUS, 1300, 620, 0.62, "open", "closed", (-0.3, 0), "worried")]), (1200, 640, 2200), (1300, 640, 1500), tint=SEP, fx=[PAINTFX])
S(234, 0, painted_world([P_(ROSIE, 1050, 680, 0.5, "open", "smile", (0.5, 0)), P_(MARCUS, 1450, 620, 0.62, "half", "smile", (-0.5, 0.2), "neutral")]), (1250, 640, 1700), (1250, 640, 1400), tint=SEP, fx=[PAINTFX])
def painted_room(lock=True):
    def f(t):
        img = cv2.resize(A.painting("room_locked" if lock else "room_open"), (SW, int(SW * 0.75)))[:SH]; return img
    f.atm = None; return f
S(235, 0, painted_room(True), WIDE, (1200, 640, 1500), tint=SEP)
S(236, 0, through_glass(box_scene(0)), WIDE, (1200, 675, 2000), tint=COLD)
S(236, 0.5, through_glass(THRIFT), WIDE, (1200, 600, 2100), tint=COLD)
def gloved(lay, t, u):
    """Varga's gray wool gloves resting on the counter, a folded dollar under one"""
    cv2.rectangle(lay, (1960, 700), (2030, 730), (150, 190, 140), -1); cv2.rectangle(lay, (1960, 700), (2030, 730), (24, 22, 24), 2)
    for dx, s in ((0, 1), (150, -1)):
        cx = 1900 + dx
        for k in range(4):
            fx = cx - 45 + k * 30; cv2.line(lay, (fx, 690), (fx + s * 6, 640 - (k in (1, 2)) * 12), (24, 22, 24), 26, cv2.LINE_AA); cv2.line(lay, (fx, 690), (fx + s * 6, 640 - (k in (1, 2)) * 12), (134, 134, 140), 20, cv2.LINE_AA)
        cv2.ellipse(lay, (cx, 700), (66, 42), 0, 0, 360, (24, 22, 24), -1, cv2.LINE_AA); cv2.ellipse(lay, (cx, 700), (62, 38), 0, 0, 360, (134, 134, 140), -1, cv2.LINE_AA)
        cv2.line(lay, (cx - 60 * s, 690), (cx - 95 * s, 660), (24, 22, 24), 26, cv2.LINE_AA); cv2.line(lay, (cx - 60 * s, 690), (cx - 95 * s, 660), (134, 134, 140), 20, cv2.LINE_AA)
        cv2.rectangle(lay, (cx - 50, 730), (cx + 50, 770), (60, 56, 60), -1)
    return lay
S(237, 0, scene(THRIFT, [F_(SHOPPER, mv(900, 1400), 1300, 0.36, "open", "smile", (0.6, 0), walk=WALK(0.8, 0.6)), gloved]), WIDE, (1600, 640, 1700), tint=DAY)
S(237, 0.55, scene(THRIFT, [gloved]), (1950, 690, 600), (1950, 690, 480), tint=DAY)
S(238, 0, living("new", fire=True, chars_back=[F_(SHOPPER, 1350, 1090, 0.3, "open", "smile", (-0.6, -0.3))]), WIDE, (1000, 560, 1500), tint=MORN)
S(239, 0, calc(d=0), (1200, 640, 2000), (1200, 640, 1700), tint=MORN)
def giant_eye(t):
    img = LIV_NEW.copy(); lay = through_glass(img)(t)
    cv2.ellipse(lay, (1300, 700), (520, 300), 0, 0, 360, (210, 170, 140), -1, cv2.LINE_AA); cv2.ellipse(lay, (1300, 700), (240, 200), 0, 0, 360, (90, 60, 40), -1, cv2.LINE_AA)
    cv2.circle(lay, (1300, 700), 110, (14, 12, 14), -1, cv2.LINE_AA); cv2.circle(lay, (1240, 640), 36, (250, 250, 250), -1, cv2.LINE_AA)
    return cv2.GaussianBlur(lay, (0, 0), 6)
giant_eye.atm = None
S(240, 0, giant_eye, WIDE, (1250, 680, 1900), tint=MORN)
S(240, 0.5, painted_world([P_(MARCUS, 1200, 620, 0.8, "wide", "open", (0, -0.2), "worried", "scared")]), (1200, 640, 1300), (1200, 620, 1100), tint=SEP, fx=[PAINTFX, SHK(3)])
S(241, 0, painted_world([P_(MARCUS, 1200, 620, 0.8, "half", "closed", (0, 0.3), "worried")]), (1200, 640, 1200), (1200, 630, 1050), tint=SEP, fx=[PAINTFX])
S(242, 0, painted_world([P_(MARCUS, 1200, 620, 0.8, "open", "closed", (-1, 0), "worried")]), (1200, 640, 1100), (1200, 640, 1000), tint=SEP, fx=[PAINTFX])
S(243, 0, painted_room(False), WIDE, (1200, 600, 1400), tint=SEP)
S(244, 0, painted_room(False), (1200, 600, 1400), (1200, 600, 900), tint=SEP, fx=[DARK(0.85)])
NEWYARD = X.enrich_set(cv2.cvtColor(cv2.cvtColor(A.build_exterior("night"), cv2.COLOR_RGB2HSV), cv2.COLOR_HSV2RGB))
NEWYARD = np.ascontiguousarray(NEWYARD[:, ::-1])          # a different yard (mirrored)
S(245, 0, through_glass(NEWYARD, [LOD(1700, 1110, 0.2)]), WIDE, (1300, 800, 1700), tint=NIGHT)
S(246, 0, through_glass(NEWYARD, [LOD(1700, 1110, 0.2, "grin")]), (1300, 800, 1700), (1700, 700, 900), tint=NIGHT)
def end_scare(t):
    u = (t - SC_END[0]) / (SC_END[1] - SC_END[0]); lay = (NEWYARD * 0.25).astype(np.uint8)
    sc = lerp(0.9, 2.2, ease(min(1, u * 4)))
    LOD(1200, 520 + 1630 * sc, sc, "grin", ex=0)(lay, t, u)
    return lay
end_scare.atm = None
S(246, 0, end_scare, WIDE, (1200, 520, 1700), tint=COLD, fx=[SHK(30, 1.0), FLASH(0.0, 200), CHROMA(14), PAINTFX, DARK(lambda u: 1.0 if u < 0.85 else (1 - u) / 0.15)], at=SC_END[0])

SHOTS.sort(key=lambda s: s[0]); STARTS = [s[0] for s in SHOTS]
MAXSEG = 6.0

def warm_light(fr, t, strength):
    fl = 1 + 0.08 * math.sin(t * 9) + 0.05 * math.sin(t * 23)
    h, w = fr.shape[:2]; yy, xx = np.mgrid[0:h // 4, 0:w // 4].astype(np.float32)
    m = np.exp(-(((xx - w / 8) / (w / 4 * 0.55 * fl)) ** 2 + ((yy - h / 4 * 0.7) / (h / 4 * 0.7 * fl)) ** 2))
    m = cv2.resize(m.astype(np.float32), (w, h))[..., None]
    return np.clip(fr.astype(np.float32) * (0.6 + 0.5 * m * strength) + m * np.array([40, 22, 4], np.float32) * strength, 0, 255).astype(np.uint8)
SNOW = np.random.default_rng(4).random((300, 3))
def snow(fr, t):
    for k in range(300):
        x = int((SNOW[k, 0] * W + t * (40 + 60 * SNOW[k, 2]) + 30 * math.sin(t + k)) % W); y = int((SNOW[k, 1] * H + t * (120 + 160 * SNOW[k, 2])) % H)
        cv2.circle(fr, (x, y), 2 + int(SNOW[k, 2] * 3), (236, 238, 244), -1, cv2.LINE_AA)
    return fr

def render(t):
    if t < OFF: return K.finish(A.title_card(t), t)
    if t >= END0: return K.finish(K.end_card(t - END0, ("Would you open the first window?", "Tell me in the comments.")), t)
    k = max(0, np.searchsorted(STARTS, t, side="right") - 1)
    t0, layer, c0, c1, chars, tint, fx = SHOTS[k]
    t1 = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else END0
    dur = t1 - t0; u = (t - t0) / max(1e-3, dur)
    nseg = max(1, int(math.ceil(dur / MAXSEG)))
    if nseg > 1:
        seg = min(nseg - 1, int(u * nseg)); su = u * nseg - seg
        a = tuple(lerp(x, y, ease(seg / nseg)) for x, y in zip(c0, c1)); b = tuple(lerp(x, y, ease((seg + 1) / nseg)) for x, y in zip(c0, c1))
        if seg % 2 == 1: a = (a[0] + 50, a[1], a[2] * 0.93); b = (b[0] - 30, b[1], b[2] * 0.87)
        c = tuple(lerp(x, y, ease(su)) for x, y in zip(a, b))
    else: c = tuple(lerp(x, y, ease(u)) for x, y in zip(c0, c1))
    lay = layer(t)
    if any(getattr(ch, "person", False) for ch in chars) and c[2] < 1400: lay = X.dof(lay, c[2])
    for ch in chars: lay = ch(lay, t, u)
    c = X.handheld(c, t)
    fr = K.cam(lay, c[0], c[1], c[2])[0]
    fr = K.grade(fr, tint=tint)
    if getattr(layer, "fire", False): fr = warm_light(fr, t, 0.6)
    atm = getattr(layer, "atm", None)
    # (no indoor dust motes: they read as snow falling inside)
    if atm == "snow": fr = snow(fr, t)
    for f in fx: fr = f(fr, t, u)
    fr = X.film(fr); fr = X.moody(fr, dark=0.42); fr = X.bloom(fr)
    if t - t0 < 0.2 and k > 0: fr = fade(fr, 0.35 + 0.65 * (t - t0) / 0.2)
    show = not any(a_ <= t < b_ for a_, b_ in NO_SUBS)
    return K.finish(fr, t, SUBS if show else None)

def scenes():
    out, a = [], 0.0
    for s in [OFF] + [x for x in STARTS if x > OFF + 1]:
        if s - a >= 40: out.append((a, s)); a = s
    out.append((a, END0)); out.append((END0, DUR)); return out

def audio():
    from mix import Mix
    m = Mix(DUR, 31); m.t = None   # (not needed: the light versions build their own time segments)
    m.drone(40, 0.34, gaps=[(0, OFF, 0.5), (SC_COUCH[0], SC_COUCH[1], 1.5), (L(225), L(227), 0.5), (END0, DUR, 0.5)])
    for a, b in ((L(33), L(46)), (L(78), L(87)), (L(125), L(127)), (L(155), L(159)), (L(189), L(191)), (L(202), L(206))): m.crackles(a, b, int((b - a) * 3), 0.05)   # the fire
    m.ticks(L(8), L(16), 1.0, 0.08); m.ticks(L(62), L(65), 1.0, 0.12)                       # the furnace ticking at 3 AM
    m.wind(L(9), L(10), 0.15); m.wind(L(16), L(18), 0.2); m.wind(L(142), L(147), 0.2); m.wind(L(164), L(167), 0.45); m.wind(L(227), L(228), 0.3)
    m.creak(L(19) + 1.0, 1.0, 0.2)
    m.whisper_tex(L(26), E(27), 0.12)
    m.knock(L(35) + 0.5, 1, 0, 0.12); m.knock(L(53) + 0.5, 1, 0, 0.12)                       # little shutters clicking open
    m.ding(L(36) + 0.2, 0.05)
    m.heartbeat(L(55), L(60), 0.35)
    m.scare(SC_YARD, "wail", 0.35); m.scare(SC_YARD + 0.02, "silence_click", 0.3)
    m.whoosh(L(69) + 0.8, 1.2, 0.18); m.scare(E(70) - 0.2, "pin_tock", 0.3)
    m.stair_steps(L(73), L(73) + 3.0, 0.6, 0.3)
    m.whisper_tex(L(79), L(81), 0.08)
    m.scare(L(80) + 0.3, "pin_tock", 0.25); m.scare(L(80) + 3.0, "pin_tock", 0.25)
    m.scare(L(88), "card_slide", 0.25)
    m.stair_steps(L(89), L(90), 0.65, 0.4)
    m.heartbeat(L(90), E(92), 0.5)
    m.scare(SC_FAKE, "violin_stab", 0.55); m.thud(SC_FAKE + 0.05, 0.5, 60)
    m.scare(L(97) + 0.5, "pin_tock", 0.3)
    m.creak(L(98) + 0.2, 1.2, 0.18); m.knock(L(98) + 0.6, 3, 0.5, 0.08)                    # mail slot flapping
    m.stair_steps(L(103), L(103) + 2.0, 0.6, 0.25)
    for s in np.arange(L(115), L(117), 0.35): m.crackles(s, s + 0.12, 3, 0.18)              # scraping paint
    m.scare(L(119) - 0.1, "sub_drop", 0.45)
    m.whoosh(L(127) + 1.0, 0.3, 0.2); m.whoosh(L(127) + 2.2, 0.3, 0.2); m.whoosh(L(127) + 3.4, 0.3, 0.2)   # bulbs dying
    for j, s in enumerate(np.arange(L(128) + 1.5, L(129), 0.8)): m.scare(s, "pin_tock", 0.3)
    m.scare(L(129) + 0.2, "card_slide", 0.25)
    m.scare(L(132) + 0.6, "card_slide", 0.3); m.heartbeat(L(131), SC_COUCH[0], 0.55)
    m.scare(SC_COUCH[0], "breath_rush", 0.35); m.scare(SC_COUCH[0], "paper_unfold", 0.9)
    m.thud(L(137) + 0.8, 0.5, 70)
    m.scare(L(138) + 0.3, "pin_tock", 0.4)
    m.knock(L(146) + 1.5, 1, 0, 0.5)                                                         # door slammed + locked
    m.scare(L(152) + 0.4, "metal_scrape", 0.25)
    m.scare(L(154) + 0.6, "piano_cluster", 0.35)
    m.crackles(L(155), L(158), 60, 0.15); m.scare(L(157) + 0.2, "choir", 0.4)
    m.heartbeat(L(180), L(182), 0.45)
    m.scare(L(181), "bell_toll", 0.4)
    m.scare(L(194) - 0.1, "reverse_swell", 0.4)
    m.ticks(L(203), L(205), 1.0, 0.2)
    m.knock(L(204) + 0.6, 1, 0, 0.25); m.ding(L(204) + 0.9, 0.05)
    m.whoosh(L(206), 0.5, 0.4)
    m.whisper_tex(L(207), SC_FIRE[0], 0.2); m.scare(L(207) + 1.5, "card_slide", 0.4); m.scare(L(207) + 3.5, "card_slide", 0.35)
    m.scare(SC_FIRE[0] - 0.6, "card_slide", 0.6); m.scare(SC_FIRE[0], "paper_unfold", 0.8); m.scare(SC_FIRE[0] + 0.05, "sub_drop", 0.5)
    m.heartbeat(L(213), L(220), 0.5)
    m.scare(L(220) + 0.3, "paper_unfold", 0.5); m.crackles(L(220), E(221), 80, 0.12)
    m.scare(E(224) - 0.5, "piano_cluster", 0.4)
    m.ding(L(237) + 2.0, 0.08)                                                               # register
    m.knock(L(240) + 3.0, 3, 0.25, 0.25)                                                    # banging on the glass
    m.creak(L(243) - 0.6, 1.4, 0.25)
    m.heartbeat(L(244), SC_END[0], 0.4)
    m.scare(SC_END[0] - 0.02, "reverse_swell", 0.6); m.scare(SC_END[0], "paper_unfold", 0.8)
    vo = np.load("long3vo/vo.npy"); vo = np.concatenate([np.zeros(int(OFF * 48000), np.float32), vo]); np.save("long3vo/vo_off.npy", vo)
    m.write("long3vo/vo_off.npy", "long3_audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        ts = [min(SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END0, s[0] + 1.3) - 0.05 for i, s in enumerate(SHOTS)]
        a0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; a1 = int(sys.argv[3]) if len(sys.argv) > 3 else len(ts)
        for a in range(a0, min(a1, len(ts)), 40): K.contact(render, ts[a:min(a + 40, a1)], f"sheet_{a // 40}.jpg")
        print(len(SHOTS), "shots", DUR)
    elif sys.argv[1] == "stills": K.contact(render, [float(x) for x in sys.argv[2:]], "stills.jpg")
    elif sys.argv[1] == "audio": audio()
    else:
        print("scenes", scenes(), flush=True)
        K.encode_par(render, scenes(), "long3work", "/home/claude/long003-the-winter-house.mp4", "long3_audio.wav", jobs=2)
