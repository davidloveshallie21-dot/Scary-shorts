"""Long-form #1: The Visitor at Tank Zero (landscape 1920x1080, ~15+ min).
Structure: cold-open hook (CCTV) -> 6 acts; scares: EARLY jump (grouper slams the tunnel glass), FAKE-OUT (cardboard sea lion),
SLOW DREAD (the visitor moves closer camera by camera, copies her hair), BIG final jump scare (her copy's face), creepy twist epilogue.
usage: python3 long1.py stills T1 T2 ... | sheet | video"""
import sys, math, numpy as np, cv2
import toonkit as K
from toonkit import W, H, ease, lerp, fade, shake
import long1art as A
from long1art import put
import props as PR
if __import__('os').environ.get('RT', '1') == '1':
    A.fish = PR.fish; A.HOME = PR.build_home()
import toonfx as X
import realtoon as RTN
RT = __import__('os').environ.get('RT', '1') == '1'   # new character drawing style (owner reference)
L_INES = RTN.Look(female=True, skin=(206, 176, 150), hair=(30, 26, 30), hair_style="bob", hair_streak=(178, 178, 186), top=(58, 76, 64), top_style="jacket", badge=True, lips=(160, 74, 76), build="athletic")
L_COPY = RTN.Look(female=True, skin=(150, 158, 160), hair=(30, 26, 30), hair_style="bob", hair_streak=(178, 178, 186), top=(58, 76, 64), top_style="jacket", badge=True, monster=True, build="athletic")
L_WALT = RTN.Look(female=False, skin=(214, 192, 176), hair=(190, 190, 186), hair_style="short", cap=(46, 54, 74), top=(104, 82, 62), top_style="coat", top2=(150, 52, 48), age=70, mustache=(214, 212, 206), iris=(90, 110, 130), build="heavy")
POSE_RT = {"idle": "idle", "flash": "flash", "phone": "phone", "scared": "scared", "touch": "hand_cheek"}
MOUTH_RT = {"closed": "closed", "open": "talk", "gasp": "gasp", "smile": "smile", "grin": "grin"}
def rt_ines(po, e, mo, lk, copy):
    br = "worried" if e == "wide" or mo == "gasp" else "neutral"
    return RTN.person(L_COPY if copy else L_INES, POSE_RT.get(po, "idle"), e if e in ("open", "wide", "half", "closed", "down") else "open", MOUTH_RT.get(mo, "closed"), lk, br)
A.FLAT = True  # faces drawn in flat color: no shading on faces
OCC_I = ((26, 22, 28), (196, 146, 110)); OCC_W = ((40, 52, 80), (30, 40, 64), (232, 196, 176), (236, 236, 232))
FX = __import__('os').environ.get('FX', '1') == '1'  # polish layer (set FX=0 for the old look)
if FX:  # painted texture + ambient occlusion on every set
    for _d in (A.LOBBY, A.OFFICE, A.JELLY, A.TOUCH, A.DEEP, A.GIFT, A.DOOR):
        for _k in list(_d): _d[_k] = X.enrich_set(_d[_k])
    for _k in list(A.TUN): A.TUN[_k] = (X.enrich_set(A.TUN[_k][0]), A.TUN[_k][1])
    A.EXT_N, A.EXT_M, A.HOME = X.enrich_set(A.EXT_N), X.enrich_set(A.EXT_M), X.enrich_set(A.HOME)
    A.CARD, A.LOG0, A.LOG1 = X.enrich_set(A.CARD, 0.15, 0.05), X.enrich_set(A.LOG0, 0.15, 0.05), X.enrich_set(A.LOG1, 0.15, 0.05)
LIGHT = [X.LIGHTS["night"]]

OFF = 4.0  # title card length; narration starts after it
import os
TL, SUBS = K.build_subs(os.environ.get("TLP", "long1vo/timeline.json"), offset=OFF)
LN = TL["lines"]
def L(i): return LN[i]["start"] + OFF
def E(i): return LN[i]["end"] + OFF
END0 = E(157) + 2.0; DUR = END0 + 6.0
SC1 = (E(40) + 0.2, L(41) + 0.35)          # early scare: grouper
FK = (E(70) - 0.05, L(71) + 0.1)           # fake-out: sea lion
SC2 = (E(136) + 0.25, L(137) - 0.3)       # big scare
NO_SUBS = [SC1, FK, SC2]
SPEECH = X.Speech(np.load("long1vo/vo.npy"), offset=OFF)

NIGHT, DEEPL, RED, MORN, OFFT, EXTT, HOMET = (0.80, 0.90, 1.02), (0.92, 0.98, 0.86), (1.0, 0.85, 0.85), (1.04, 0.96, 0.86), (0.86, 0.92, 0.96), (0.86, 0.88, 1.0), (0.95, 0.88, 0.8)

def blink(t, off=0.0, per=3.4): return ((t + off) % per) < 0.13
def talk(t): return int(t * 7) % 2 == 0
def mv(c0, c1, u):
    e = ease(u); return tuple(lerp(a, b, e) for a, b in zip(c0, c1))
def V(lay, c): return K.cam(lay, c[0], c[1], c[2])[0]

# ---------------------------------------------------------------- state over time
def water(t):
    if t < L(81): return 0.0
    if t < L(83): return 0.02
    if t < L(85): return lerp(0.02, 0.08, ease((t - L(83)) / (L(85) - L(83))))
    if t < L(88): return lerp(0.08, 0.5, ease((t - L(85)) / (L(88) - L(85))))
    if t < L(137): return lerp(0.5, 0.85, min(1, (t - L(88)) / (L(111) - L(88))))
    return 1.0

# ---------------------------------------------------------------- characters
def IN(hx, hy, sc=0.8, pose="idle", eyes="open", mouth="closed", look=(0, 0), flip=False, copy=False, bob=0.0, speak=False, alpha=1.0, noblink=False, rot=0.0, flipat=None):
    def f(lay, t, u):
        x = hx(u) if callable(hx) else hx; y = hy(u) if callable(hy) else hy
        y += bob * abs(math.sin(t * 5.5)) * 40
        e = eyes(u) if callable(eyes) else eyes; mo = mouth(u) if callable(mouth) else mouth; lk = look(u) if callable(look) else look
        fl = flip if flipat is None else (u > flipat) != flip
        po = pose(u) if callable(pose) else pose; r_ = rot(t) if callable(rot) else rot
        if FX:
            if not noblink: e = X.blink_eyes(e, t, 0.4); lk = X.eye_darts(lk, t, 0.4, 0.2)
            if speak: mo = SPEECH.mouth(t, ("closed", "open", "open"))
            if RT:
                s2 = sc * 1.08
                X.put_actor(lay, rt_ines(po, e, mo, lk, copy), x - 500 * s2, y - 400 * s2, s2, X.breath(t, 0.4) if not noblink else (1, 1, 0, 0), alpha, fl, r_)
            else: X.put_actor(lay, A.ines(po, e, mo, lk, copy), x - 380 * sc, y - 420 * sc, sc, X.breath(t, 0.4) if not noblink else (1, 1, 0, 0), alpha, fl, r_)
            return lay
        if not noblink and e in ("open", "wide", "half") and blink(t): e = "closed"
        if speak and talk(t): mo = "open"
        put(lay, A.ines(po, e, mo, lk, copy), x - 380 * sc, y - 420 * sc, sc, alpha, fl, r_)
        return lay
    f.person = True; return f

def WA(hx, hy, sc=0.85, eyes="open", mouth="closed", look=(0, 0), phone=False, speak=False, alpha=1.0, black_at=None):
    def f(lay, t, u):
        x = hx(u) if callable(hx) else hx; e = eyes; lk = look
        al = alpha(u) if callable(alpha) else alpha
        if FX:
            e = X.blink_eyes(e, t, 1.9, 4.3); lk = X.eye_darts(look, t, 1.9, 0.15)
            mo = SPEECH.mouth(t, ("closed", "open")) if speak else mouth
        else:
            if e in ("open", "half") and blink(t, 1.3, 3.9): e = "closed"
            mo = "open" if speak and talk(t) else mouth
        spr = A.walt_black() if (black_at is not None and u > black_at) else (A.walt_phone(e, mo, lk) if phone else A.walt(e, mo, lk))
        if FX and RT:
            s2 = sc * 1.08; mo2 = {"open": "talk"}.get(mo, "closed")
            sp2 = RTN.person(L_WALT, "phone" if phone else "idle", e if e in ("open", "half", "closed") else "open", mo2, lk, "worried" if phone else "neutral")
            X.put_actor(lay, sp2, x - 500 * s2, hy - 400 * s2, s2, X.breath(t, 1.9), al)
        elif FX: X.put_actor(lay, spr, x - 380 * sc, hy - 420 * sc, sc, X.breath(t, 1.9), al)
        else: put(lay, spr, x - 380 * sc, hy - 420 * sc, sc, al)
        return lay
    f.person = True; return f

def VB(fx, fy, sc=0.5, hair=False, arms="down", alpha=1.0, jacket=False):
    def f(lay, t, u):
        x = fx(u) if callable(fx) else fx; a = arms(u) if callable(arms) else arms; hr = hair(u) if callable(hair) else hair
        al = alpha(u) if callable(alpha) else alpha
        put(lay, A.visitor_back(hr, a, jacket), x - 300 * sc, fy - 1600 * sc + 3 * math.sin(t * 0.7), sc, al)
        return lay
    return f


def SPR(spr, x, y, sc=1.0, alpha=1.0, flip=False, rot=0.0):
    def f(lay, t, u):
        put(lay, spr() if callable(spr) else spr, x(u) if callable(x) else x, y(u) if callable(y) else y, sc(u) if callable(sc) else sc, alpha, flip, rot(u) if callable(rot) else rot)
        return lay
    return f

# ---------------------------------------------------------------- set layers with dynamics
def draw_water(lay, lvl, t, col=(10, 40, 50), a=0.68, rect=A.TZ):
    if lvl <= 0: return lay
    x0, y0, x1, y1 = rect; yl = int(y1 - (y1 - y0) * lvl)
    roi = lay[yl:y1, x0:x1].astype(np.float32); lay[yl:y1, x0:x1] = (roi * (1 - a) + np.array(col, np.float32) * a).astype(np.uint8)
    xs = np.arange(x0, x1, 20); ys = yl + 6 * np.sin(xs / 60 + t * 2)
    cv2.polylines(lay, [np.stack([xs, ys], 1).astype(np.int32)], False, (90, 150, 160), 4, cv2.LINE_AA)
    return lay

def bubbles(lay, t, rect=A.TZ, n=24):
    r = np.random.default_rng(4); x0, y0, x1, y1 = rect
    for i in range(n):
        bx = r.uniform(x0 + 300, x0 + 900); sp = r.uniform(80, 200); ph = r.uniform(0, 10)
        y = y1 - ((t * sp + ph * 100) % (y1 - y0)); x = bx + 15 * math.sin(t * 3 + i)
        cv2.circle(lay, (int(x), int(y)), int(6 + (i % 4) * 4), (200, 230, 240), 3, cv2.LINE_AA)
    return lay

def deep(mode="dark", hands=False, feet=False, lvl=None, gear=False, bub=False, inside=None, fishy=False):
    def f(t):
        lay = A.DEEP[mode].copy()
        if inside is not None: inside(lay, t)
        if fishy:
            for i, (k, c, Lf, y, sp) in enumerate((("shark", (70, 80, 90), 420, 400, 120), ("fish", (120, 60, 140), 200, 650, -90), ("ray", (60, 70, 80), 360, 800, 70), ("fish", (160, 150, 60), 160, 300, 150))):
                x = (t * sp + i * 600) % 2200 + 100; put(lay, A.fish(k, c, Lf), x, y, 1.0, 0.9, sp > 0)
        w_ = water(t) if lvl is None else lvl
        if hands: put(lay, A.HANDS, 0, 0)
        draw_water(lay, w_, t)
        if bub: bubbles(lay, t)
        if feet: put(lay, A.FEET, 0, 0)
        if gear: put(lay, A.divegear(), 700, 760, 0.7)
        return lay
    f.atm = "dust" if mode in ("lit", "dark") else None; return f

FISH = [("fish", (230, 150, 50), 150, 260, 160), ("shark", (110, 120, 130), 520, 160, -110), ("fish", (220, 220, 80), 120, 420, 200), ("ray", (80, 100, 110), 380, 520, 90),
        ("fish", (60, 120, 220), 140, 330, -170), ("fish", (230, 100, 120), 110, 210, 140), ("grouper", (120, 116, 100), 420, 640, -60), ("fish", (240, 200, 90), 130, 120, 180),
        ("shark", (100, 110, 120), 460, 380, 80), ("fish", (230, 150, 50), 110, 560, -150)]
def tunnel(mode="n", fish="swim", refl=None):
    def f(t):
        BG, FG = A.TUN[mode]; lay = BG.copy()
        if fish == "swim":
            for i, (k, c, Lf, y, sp) in enumerate(FISH):
                x = (t * sp + i * 537) % 3200 - 400 if sp > 0 else 2800 - ((t * -sp + i * 537) % 3200)
                put(lay, A.fish(k, c, Lf), x, y + 20 * math.sin(t + i), 1.0, 1.0, sp > 0)
        elif fish == "hide":
            for i in range(9): put(lay, A.fish("fish", FISH[i % 10][1], 50), 1150 + (i % 5) * 30 - 60, 640 + (i // 5) * 25 + 3 * math.sin(t * 2 + i), 1.0, 0.7)
        if refl: refl(lay, t)
        put(lay, FG, 0, 0)
        return lay
    f.atm = "water" if mode == "n" else None; return f

def jelly(crowd=0.0, mode="n"):
    def f(t):
        lay = A.JELLY[mode].copy(); cr = crowd(t) if callable(crowd) else crowd
        for ti, (x0, y0, x1, y1) in enumerate(A.JT):
            for j in range(6):
                bx = x0 + 70 + (j * 67) % (x1 - x0 - 200); bx = lerp(bx, x0 + 30 + (j % 3) * 25, cr)
                by = y0 + 60 + ((j * 131 + t * (12 + j * 3)) % (y1 - y0 - 330))
                col = ((220, 150, 230), (240, 170, 120), (150, 200, 250))[ti]
                put(lay, A.jelly(col, int(t * 2 + j) % 2), bx + 10 * math.sin(t * 0.8 + j), by, 0.85 - 0.08 * (j % 3), 0.9)
        return lay
    f.atm = "water"; return f

def static(img):
    f = lambda t: img.copy()
    f.atm = "water" if any(img is v for v in (A.TOUCH[True], A.TOUCH[False], A.LOBBY["n"])) else ("dust" if any(img is v for v in (A.OFFICE["n"], A.GIFT["n"], A.HOME, A.LOBBY["m"])) else None)
    return f

# office monitors
THUMB = {}
def _th(img): g = cv2.cvtColor(cv2.resize(img, (282, 168), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32); return np.clip(np.stack([g * 0.8, g * 1.0, g * 0.88], -1) * 1.1, 0, 255).astype(np.uint8)
for nm, img in (("lobby", A.LOBBY["n"]), ("touch", A.TOUCH[True]), ("jelly", A.JELLY["n"]), ("gift", A.GIFT["n"]), ("tunnel", A.TUN["n"][0]), ("ext", A.EXT_N), ("deepd", A.DEEP["dark"]),
                ("deepl", A.DEEP["lit"]), ("door", A.DOOR["n"]), ("deepm", A.DEEP["morning"])):
    THUMB[nm] = _th(img)
MONSET = ["lobby", "touch", "jelly", "gift", "tunnel", "ext", "deep", "door", "lobby", "gift", "ext", "touch"]
def monitors(lay, t, off7=False):
    for i, (x0, y0, x1, y1) in enumerate(A.MON):
        nm = MONSET[i]
        if nm == "deep":
            if off7: lay[y0:y1, x0:x1] = 10; continue
            th = THUMB["deepl" if t >= L(50) - 0.2 else "deepd"].copy() if t < L(137) else THUMB["deepm"].copy()
            lv = water(t)
            if lv > 0: yl = int(5 + 155 * (1 - lv)); th[yl:158] = (th[yl:158] * 0.5 + np.array((20, 60, 60)) * 0.5).astype(np.uint8)
            if L(51) - 0.3 <= t < L(88): put(th, A.visitor_back(), 141 - 300 * 0.055, 120 - 1600 * 0.055, 0.055)
            if t >= L(137): put(th, A.ines("scared", "wide", "gasp"), 141 - 380 * 0.07, 70 - 420 * 0.07, 0.07)
        else:
            th = THUMB[nm].copy()
            if i == 4 and L(89) - 0.3 <= t < L(91): put(th, A.visitor_back(False, "up"), 200, 50, 0.06)
            if i == 2 and L(91) - 0.3 <= t < L(92): put(th, A.visitor_back(False, "up"), 120, 40, 0.06)
            if i == 1 and L(92) - 0.3 <= t < L(111): put(th, A.visitor_back(t >= L(107), "touch" if t > L(110) + 1 else "down"), 120, 30, 0.075)
        g = np.random.default_rng(int(t * 30) + i).integers(0, 18, (168, 282, 1), dtype=np.uint8)
        lay[y0:y1, x0:x1] = cv2.add(th, np.repeat(g, 3, 2))
    return lay

def office(mode="n", chars_desk=None, off7=False):
    def f(t):
        lay = A.OFFICE[mode].copy()
        if mode == "n": monitors(lay, t, off7(t) if callable(off7) else off7)
        return lay
    f.atm = "dust" if mode == "n" else None; return f

DESK_Y = 880
def desk_front(base):  # re-draw the desk in front of a seated character
    def f(lay, t, u):
        lay[DESK_Y:] = base[DESK_Y:]
        return lay
    return f
def desk_mons(lay, t, u):
    lay[DESK_Y:] = A.OFFICE["n"][DESK_Y:]; return lay

# ---------------------------------------------------------------- post effects
QY, QX = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
def flashlight(fr, cx, cy, r=330, amb=0.38):
    d = np.sqrt(((QX - cx / 4) / (r / 4)) ** 2 + ((QY - cy / 4) / (r / 4 * 0.8)) ** 2)
    m = cv2.resize(np.clip(1.25 - d, 0, 1) ** 1.5, (W, H))[..., None]
    out = fr.astype(np.float32) * (amb + (1 - amb) * m) + m * np.array((40, 34, 18), np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)
def FL(cx, cy, r=330, amb=0.38):
    return lambda fr, t, u: flashlight(fr, cx(u, t) if callable(cx) else cx, cy(u, t) if callable(cy) else cy, r, amb)
def CC(cam, place, h, m, s=0, t_start=None):
    f = lambda fr, t, u: A.cctv(fr, t, cam, place, A.clock_str(h, m, s, t - (t_start or 0))); f.cc = True; return f
def SHK(amp, decay=None):
    def f(fr, t, u):
        a = amp * (max(0.0, 1 - u / decay) if decay else 1)
        if a <= 0: return fr
        sx, sy = shake(t, a); M = np.float32([[1, 0, sx], [0, 1, sy]]); return cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return f
def DARK(k): return lambda fr, t, u: K.fade(fr, k(u) if callable(k) else k)
def SEPIA(fr, t, u): return A.sepia(fr)
def FLICK(rate=0.15):
    def f(fr, t, u):
        r = np.random.default_rng(int(t * 30)).random()
        return K.fade(fr, 0.55) if r < rate else fr
    return f
def chroma(fr, k=14):
    fr = fr.copy(); fr[..., 0] = np.roll(fr[..., 0], k, axis=1); fr[..., 2] = np.roll(fr[..., 2], -k, axis=1); return fr

# ---------------------------------------------------------------- shot list
SHOTS = []  # (t0, layer_fn, cam0, cam1, chars, tint, fx, red)
def S(i, frac, layer, c0, c1=None, chars=(), tint=NIGHT, fx=(), red=0.0, at=None):
    t0 = at if at is not None else L(i) + frac * (L(i + 1) - L(i) if i + 1 < len(LN) else 4.0) - (0.25 if frac == 0 else 0)
    SHOTS.append((t0, layer, c0, c1 or c0, list(chars), tint, list(fx), red))

WIDE = (1200, 675, 2400)
D7 = deep("lit")
CCTV7 = lambda h, m, s=0: CC(7, "DEEP HALL", h, m, s)

# --- cold open
S(0, 0, deep("lit"), (1200, 620, 2400), (1200, 560, 1900), [VB(1200, 1000, 0.55)], DEEPL, [CCTV7(1, 12, 4)], at=OFF - 0.01)
S(1, 0, deep("lit"), (1200, 520, 1400), (1200, 480, 1150), [VB(1200, 1000, 0.55)], DEEPL, [CCTV7(1, 12, 9)])
S(2, 0, static(A.CARD), (1220, 700, 2400), (1220, 600, 1800), tint=OFFT)
S(3, 0, static(A.CARD), (1150, 760, 1400), (1180, 740, 1050), tint=OFFT)
S(4, 0, office(), (1200, 640, 1500), (1220, 620, 1050), [IN(1220, 640, 0.85, eyes="wide", look=(0, -0.8), noblink=True), desk_mons], OFFT)
# --- act 1: arrival
S(5, 0, static(A.EXT_N), WIDE, (900, 620, 1900), tint=EXTT)
S(6, 0, static(A.EXT_N), (1500, 700, 1700), (1600, 720, 1500), [IN(1800, 760, 0.7, eyes="half")], EXTT)
S(6, 0.55, static(A.EXT_N), (1780, 760, 1100), (1800, 760, 950), [IN(1800, 760, 0.7, eyes="half", look=(-0.6, -0.3))], EXTT)
S(7, 0, static(A.EXT_N), (830, 470, 1500), (830, 450, 1150), tint=EXTT)
S(8, 0, static(A.EXT_N), (520, 650, 1400), (1100, 700, 1500), tint=EXTT)
S(8, 0.5, static(A.EXT_N), (1500, 950, 1400), (1900, 950, 1200), tint=EXTT)
S(9, 0, static(A.LOBBY["n"]), WIDE, (1100, 640, 2000), [WA(900, 560, 0.85)])
S(10, 0, static(A.LOBBY["n"]), (900, 600, 1200), (900, 560, 950), [WA(900, 560, 0.85, look=(0.6, 0))])
S(11, 0, static(A.LOBBY["n"]), (1200, 640, 1900), (1220, 620, 1700), [WA(800, 580, 0.85, look=(1, 0)), IN(1600, 600, 0.8, look=(-1, 0))])
S(12, 0, static(A.LOBBY["n"]), (1500, 640, 1300), (1450, 620, 1150), [WA(1000, 580, 0.85, look=(1, 0.5)), IN(1700, 600, 0.8, "flash", look=(-0.6, 0.6))])
S(12, 0.6, static(A.CARD), WIDE, (1220, 640, 2100), tint=OFFT)
S(13, 0, static(A.CARD), (1100, 380, 1300), (1150, 370, 1100), tint=OFFT)
S(14, 0, static(A.CARD), (1150, 560, 1300), (1180, 560, 1100), tint=OFFT)
S(15, 0, static(A.CARD), (1150, 780, 1300), (1180, 790, 1100), tint=OFFT)
S(15, 0.55, static(A.CARD), (1000, 900, 1200), (1050, 860, 1000), tint=OFFT)
S(16, 0, static(A.LOBBY["n"]), (1600, 620, 1100), (1580, 600, 950), [IN(1600, 600, 0.8, eyes="half", mouth="smile", look=(-0.8, 0), speak=True)])
S(17, 0, static(A.LOBBY["n"]), (900, 580, 950), (900, 560, 800), [WA(900, 560, 0.85, eyes="half", look=(0.8, 0))])
S(18, 0, static(A.LOBBY["n"]), (850, 600, 1250), (900, 570, 1000), [WA(900, 560, 0.85, look=(0.8, 0), speak=True)])
S(19, 0, static(A.LOBBY["n"]), WIDE, (1300, 660, 2200), [WA(lambda u: lerp(900, 330, ease(u)), 560, 0.85, look=(-1, 0), alpha=lambda u: 1 - ease(max(0, u - 0.6) / 0.4)), IN(1600, 600, 0.8, look=(-1, 0))])
S(19, 0.55, static(A.LOBBY["n"]), (1650, 600, 1300), (1620, 590, 1050), [IN(1600, 600, 0.8, eyes="half", look=(0.5, -0.4))])
# --- act 2: rounds
S(20, 0, jelly(), WIDE, (1200, 640, 2100))
S(21, 0, static(A.LOBBY["m"]), WIDE, (1300, 640, 2000), tint=MORN)
S(22, 0, tunnel(), WIDE, (1200, 560, 1900))
S(22, 0.5, tunnel(), (900, 400, 1500), (1500, 380, 1500))
S(23, 0, static(A.LOBBY["n"]), (1200, 650, 2200), (1100, 650, 2000), [IN(lambda u: lerp(1900, 1500, u), 640, 0.75, "flash", look=(-1, 0), bob=0.4)])
S(23, 0.28, jelly(), (1200, 640, 2200), (1300, 640, 2000), [IN(lambda u: lerp(800, 1100, u), 720, 0.75, "flash", look=(1, 0), bob=0.4)])
S(23, 0.5, static(A.TOUCH[False]), WIDE, (1200, 760, 2000))
S(23, 0.72, tunnel(), (1200, 760, 2200), (1200, 760, 1800), [IN(1200, lambda u: lerp(900, 840, u), 0.7, "flash", look=(0, -0.5), bob=0.4)])
S(24, 0, deep("dark"), WIDE, (1200, 700, 1800), tint=(0.8, 0.85, 0.95))
S(25, 0, jelly(), (1200, 650, 2000), (1200, 640, 1700), [IN(1200, 780, 0.8, mouth="smile", look=(0, -0.7))])
S(26, 0, jelly(), (1200, 600, 1100), (1200, 560, 900))
S(27, 0, jelly(lambda t: ease((t - L(27)) / 3)), (1200, 600, 1300), (1150, 600, 1100))
S(28, 0, jelly(1.0), WIDE, (1000, 640, 2200))
S(29, 0, jelly(1.0), (1900, 600, 1200), (1850, 600, 1000))
S(30, 0, jelly(1.0), (1200, 720, 1200), (1200, 720, 1000), [IN(1200, 760, 0.8, eyes="half", look=(1, 0))])
S(31, 0, static(A.TOUCH[True]), WIDE, (1200, 800, 1600))
S(31, 0.55, static(A.TOUCH[True]), (900, 780, 1000), (1300, 780, 1000))
S(32, 0, tunnel(fish="none"), WIDE, (1200, 600, 2000))
S(33, 0, tunnel(fish="none"), (1200, 500, 1800), (1200, 420, 1500))
S(33, 0.55, tunnel(fish="none"), (700, 400, 1300), (1700, 400, 1300))
S(34, 0, tunnel(fish="hide"), (1200, 700, 1300), (1200, 670, 800))
S(35, 0, tunnel(fish="none"), (1200, 800, 2000), (1200, 800, 1700), [IN(1200, lambda u: lerp(880, 820, u), 0.7, "flash", look=lambda u: (math.sin(u * 6), -0.6), bob=0.4)],
  fx=[FL(lambda u, t: 960 + 600 * math.sin(t * 0.9), lambda u, t: 330 + 80 * math.cos(t * 1.3), 360, 0.55)])
def refl_ines(alpha_vis=0.0, copy_al=0.0):
    def f(lay, t):
        put(lay, rt_ines("flash", "open", "closed", (0.5, 0), False) if RT else A.ines("flash", "open", "closed", (0.5, 0)), 1700 - (500 if RT else 380) * 0.6, 640 - (400 if RT else 420) * 0.6, 0.6, 0.28, True)
        if alpha_vis: put(lay, A.visitor_back(False), 1900 - 300 * 0.62, 1240 - 1600 * 0.62, 0.62, alpha_vis(t) if callable(alpha_vis) else alpha_vis)
        if copy_al: put(lay, rt_ines("idle", "open", "closed", (-0.6, 0), True) if RT else A.ines("idle", "open", "closed", (-0.6, 0), True), 1960 - (500 if RT else 380) * 0.62, 600 - (400 if RT else 420) * 0.62, 0.62, copy_al(t) if callable(copy_al) else copy_al, True)
    return f
S(36, 0, tunnel(fish="none", refl=refl_ines()), (1300, 740, 1900), (1400, 720, 1700), [IN(800, 820, 0.7, "flash", look=(1, -0.2), bob=0.3)])
S(37, 0, tunnel(fish="none"), (1150, 760, 1100), (1150, 740, 950), [IN(1150, 760, 0.8, "flash", eyes="open", look=(1, 0))])
S(38, 0, tunnel(fish="none", refl=refl_ines(lambda t: 0.12 + 0.1 * ease((t - L(38)) / 2))), (1750, 560, 1200), (1780, 540, 1000))
S(39, 0, tunnel(fish="none", refl=refl_ines(0.32)), (1800, 520, 1000), (1820, 480, 800), fx=[DARK(0.85)])
S(40, 0, tunnel(fish="none"), (1150, 740, 1100), (1150, 740, 900), [IN(1150, 760, 0.85, "flash", eyes="wide", mouth="gasp", look=(-1, 0), flipat=0.35)], fx=[SHK(14)])
# early scare: grouper slams the glass
def sc1(t):
    u = (t - SC1[0]) / (SC1[1] - SC1[0]); lay = A.TUN["n"][0].copy()
    sc = lerp(0.6, 2.6, ease(min(1, u * 4))); spr = A.fish("grouper", (120, 116, 100), 600, int(t * 8) % 2)
    put(lay, spr, 1200 - 375 * sc, 640 - 180 * sc, sc); put(lay, A.TUN["n"][1], 0, 0); return lay
S(40, 0, sc1, (1200, 640, 1700), (1200, 640, 1500), tint=NIGHT, fx=[SHK(40, 1.0), lambda fr, t, u: cv2.add(fr, np.full_like(fr, 200)) if u < 0.07 else chroma(fr, 12)], red=0.2, at=SC1[0])
def grouper_bang(lay, t):
    k = (t * 1.6) % 1; sc = 1.4 + 0.25 * math.sin(k * math.pi) ** 8
    put(lay, A.fish("grouper", (120, 116, 100), 600, int(t * 5) % 2), 250 - 50 * sc, 260, sc)
S(41, 0, tunnel(fish="none", refl=grouper_bang), (1100, 640, 2000), (1100, 620, 1800), [IN(1600, 800, 0.8, "scared", "wide", "gasp", (-1, 0))], fx=[SHK(18, 0.8)], at=SC1[1])
S(42, 0, tunnel(fish="none", refl=grouper_bang), (700, 520, 1400), (760, 500, 1200), fx=[SHK(6)])
S(42, 0.55, tunnel(fish="none"), (1500, 760, 1000), (1500, 750, 900), [IN(1500, 760, 0.8, "scared", "wide", "open", (-1, 0))])
S(43, 0, tunnel(fish="none", refl=grouper_bang), (500, 480, 1000), (540, 470, 800))
S(44, 0, tunnel(fish="none"), (1200, 620, 1600), (1200, 620, 1100), tint=(0.7, 0.82, 0.95))
S(45, 0, static(A.LOBBY["n"]), (1900, 640, 1800), (900, 640, 1800), [IN(lambda u: lerp(2200, 700, u), 640, 0.75, "flash", "wide", "closed", (1, 0), bob=0.7)])
S(45, 0.5, static(A.LOBBY["n"]), (900, 640, 1300), (700, 640, 1100), [IN(lambda u: lerp(1100, 500, u), 640, 0.75, "flash", "wide", "closed", (1, 0), bob=0.7, flip=True)])
# --- act 3: camera seven
S(46, 0, office(), WIDE, (1200, 600, 2100), tint=OFFT)
S(47, 0, static(A.LOG0), (735, 450, 1400), (735, 420, 1100), tint=OFFT)
S(47, 0.5, office(), (1300, 620, 1700), (1300, 620, 1400), [IN(1300, 620, 0.75, eyes="down", look=(0, 1)), desk_mons], OFFT)
S(48, 0, office(), (1300, 600, 1100), (1300, 580, 950), [IN(1300, 620, 0.75, eyes="open", look=(0, -1)), desk_mons], OFFT)
S(49, 0, deep("dark"), WIDE, (1200, 600, 2000), tint=(0.85, 0.9, 0.95), fx=[CCTV7(1, 12, 14)])
S(50, 0, lambda t: A.DEEP["lit" if (t - L(50) > 0.6 or int(t * 12) % 3 == 0) else "dark"].copy(), WIDE, (1200, 620, 2100), tint=DEEPL, fx=[CCTV7(1, 12, 20)])
S(51, 0, deep("lit"), (1200, 620, 2100), (1200, 560, 1600), [VB(1200, 1000, 0.55)], DEEPL, [CCTV7(1, 12, 24)])
S(52, 0, deep("lit"), (1200, 450, 1200), (1200, 430, 950), [VB(1200, 1000, 0.55)], DEEPL, [CCTV7(1, 12, 28)])
S(52, 0.5, deep("lit"), (1300, 700, 1000), (1250, 760, 900), [VB(1200, 1000, 0.55)], DEEPL, [CCTV7(1, 12, 32)])
S(53, 0, deep("lit"), WIDE, (1200, 600, 2200), [VB(1200, 1000, 0.55)], DEEPL, [CCTV7(1, 12, 37)])
S(54, 0, office(), (1200, 650, 1700), (1300, 620, 1300), [IN(1300, 620, 0.75, "phone", "wide", look=(0, -0.8)), desk_mons], OFFT)
S(54, 0.55, static(A.CARD), (1220, 1180, 1100), (1220, 1170, 900), tint=OFFT)
S(55, 0, static(A.HOME), (900, 600, 1300), (880, 580, 1100), [WA(900, 600, 0.85, phone=True, speak=True)], HOMET)
S(56, 0, office(), (1300, 620, 1100), (1300, 610, 950), [IN(1300, 620, 0.75, "phone", "open", look=(-0.5, -1), speak=True), desk_mons], OFFT)
S(57, 0, static(A.HOME), (880, 580, 1100), (900, 570, 950), [WA(900, 600, 0.85, eyes="half", phone=True, speak=True)], HOMET)
S(58, 0, static(A.HOME), (1100, 600, 1600), (950, 590, 1200), [WA(900, 600, 0.85, phone=True, speak=True)], HOMET)
S(58, 0.55, office(), (1300, 620, 1000), (1300, 610, 900), [IN(1300, 620, 0.75, "phone", "wide", look=(0, -0.5)), desk_mons], OFFT)
S(59, 0, office(), (1250, 640, 1300), (1250, 640, 1150), [IN(1300, 620, 0.75, "idle", "wide", look=(-1, 0.5)), desk_mons], OFFT)
S(60, 0, office(), (290, 840, 900), (300, 830, 750), tint=OFFT)
S(60, 0.45, office(), (1467, 420, 700), (1467, 405, 520), tint=OFFT)
S(61, 0, office(), (1300, 640, 1200), (1300, 620, 1000), [IN(1300, 620, 0.75, eyes="half", look=(0.4, 0.3)), desk_mons], OFFT)
S(61, 0.5, static(A.EXT_N), (1500, 800, 1500), (1400, 780, 1300), tint=(0.7, 0.75, 0.9))
S(62, 0, office(), (1300, 620, 1000), (1300, 600, 800), [IN(1300, 620, 0.75, eyes="open", look=(0, 0)), desk_mons], OFFT)
S(63, 0, static(A.LOBBY["n"]), (1500, 640, 1700), (1100, 640, 1700), [IN(lambda u: lerp(1700, 1200, u), 640, 0.75, "flash", "open", look=(-1, 0), bob=0.4)])
S(63, 0.5, static(A.GIFT["n"]), WIDE, (1200, 640, 2000), [IN(lambda u: lerp(500, 1300, u), 700, 0.75, "flash", look=(1, 0), bob=0.4)], tint=OFFT)
S(64, 0, deep("lit"), WIDE, (1200, 700, 2000), tint=DEEPL, fx=[FLICK(0.12)])
S(64, 0.5, deep("lit"), (700, 1100, 1000), (720, 1080, 850), tint=DEEPL)
S(65, 0, deep("lit"), (600, 550, 1300), (1800, 550, 1300), tint=DEEPL)
S(65, 0.6, deep("lit"), (1200, 870, 900), (1200, 860, 750), tint=DEEPL)
S(66, 0, deep("lit"), WIDE, (1300, 660, 2200), [IN(1950, 800, 0.75, "flash", "open", look=(-1, -0.3))], DEEPL)
S(67, 0, deep("lit"), (2000, 950, 1300), (1300, 900, 1300), tint=(0.7, 0.75, 0.7), fx=[FL(lambda u, t: lerp(1500, 500, u), 600, 420, 0.3)])
S(67, 0.5, deep("lit"), (900, 850, 1300), (400, 850, 1300), tint=(0.7, 0.75, 0.7), fx=[FL(lambda u, t: lerp(1300, 700, u), 650, 420, 0.3)])
S(68, 0, deep("lit"), (300, 860, 900), (300, 860, 820), tint=(0.6, 0.65, 0.65), fx=[FL(900, 600, 380, 0.25)])
S(69, 0, deep("lit"), (400, 800, 1100), (380, 800, 1000), [SPR(A.sealion, lambda u: lerp(-300, -220, ease(u)), 320, 0.75)], (0.6, 0.65, 0.65), fx=[FL(1300, 560, 380, 0.25)])
S(70, 0, deep("lit"), (400, 800, 1100), (380, 800, 1000), [SPR(A.sealion, -220, 320, 0.75)], (0.6, 0.65, 0.65), fx=[FL(lambda u, t: lerp(1300, 600, ease(u)), 560, 380, 0.25), SHK(5)])
def fk(t):
    u = (t - FK[0]) / (FK[1] - FK[0]); lay = A.DEEP["lit"].copy(); sc = lerp(0.6, 1.9, ease(min(1, u * 2.5)))
    put(lay, A.sealion(), 1200 - 350 * sc, 700 - 500 * sc, sc, rot=10 * math.sin(t * 20)); return lay
S(70, 0, fk, (1200, 675, 2000), (1200, 675, 1800), tint=(0.75, 0.75, 0.7), fx=[FL(960, 540, 520, 0.2), SHK(36, 1.0), lambda fr, t, u: cv2.add(fr, np.full_like(fr, 180)) if u < 0.08 else fr], red=0.15, at=FK[0])
S(71, 0, deep("lit"), (1200, 700, 1300), (1200, 700, 1200), [IN(1200, 720, 0.85, "flash", "wide", "gasp", (0, 0), rot=lambda t: 20 * math.sin(t * 9))], DEEPL, [SHK(16, 0.8)], at=FK[1])
S(72, 0, deep("lit"), (1200, 1000, 1500), (1200, 1050, 1200), [SPR(A.sealion, 850, 900, 0.75, rot=lambda u: lerp(0, 82, ease(min(1, u * 2.5))))], DEEPL)
S(73, 0, deep("lit"), (1200, 1050, 1000), (1150, 1060, 850), [SPR(A.sealion, 850, 900, 0.75, rot=82)], DEEPL)
S(73, 0.5, deep("lit"), (1250, 1120, 700), (1250, 1110, 600), [SPR(A.sealion, 850, 900, 0.75, rot=82)], DEEPL)
S(74, 0, deep("lit"), (1200, 700, 1100), (1200, 690, 950), [IN(1200, 720, 0.85, "flash", "closed", "smile", rot=lambda t: 2 * math.sin(t * 30))], DEEPL)
S(75, 0, deep("lit"), (1200, 700, 1000), (1200, 690, 800), [IN(1200, 720, 0.85, "flash", "wide", "closed", (0, 0.6))], DEEPL)
S(76, 0, deep("lit", feet=True), (1200, 1150, 1300), (1250, 1150, 1100), tint=DEEPL)
S(77, 0, deep("lit", feet=True), (900, 1100, 1300), (1900, 1220, 1300), tint=DEEPL)
S(78, 0, deep("lit", feet=True), WIDE, (1400, 650, 2200), [IN(2000, 800, 0.75, "flash", "wide", look=(-1, -0.5))], DEEPL)
S(79, 0, deep("lit", hands=True), (1200, 500, 1700), (1200, 450, 1300), tint=DEEPL, fx=[FL(960, 480, 520, 0.4)])
S(79, 0.5, deep("lit", hands=True), (700, 450, 1100), (1600, 450, 1100), tint=DEEPL, fx=[FL(lambda u, t: lerp(700, 1200, u), 500, 480, 0.4)])
S(80, 0, deep("lit", hands=True), (1100, 500, 700), (1100, 500, 560), tint=(0.8, 0.85, 0.8), fx=[FL(960, 540, 600, 0.35)])
S(81, 0, deep("lit", hands=True), (1200, 900, 1300), (1200, 920, 1100), tint=DEEPL)
S(82, 0, deep("lit", hands=True), (1200, 960, 900), (1200, 960, 760), tint=DEEPL)
S(83, 0, deep("lit", hands=True), (1200, 900, 1000), (1200, 650, 2000), tint=(0.85, 0.92, 0.85))
# --- act 4: the water rises / the visitor comes closer
S(84, 0, static(A.LOBBY["n"]), (1800, 640, 1600), (700, 640, 1600), [IN(lambda u: lerp(2300, 400, u), 640, 0.75, "scared", "wide", "gasp", (1, 0), bob=1.2)], fx=[SHK(6)])
S(85, 0, office(), (2220, 580, 900), (2220, 600, 800), tint=OFFT)
S(85, 0.4, office(), (1250, 600, 1900), (1300, 560, 1500), [IN(1300, 620, 0.75, eyes="wide", look=(0, -1)), desk_mons], OFFT)
S(86, 0, deep("lit", hands=True), WIDE, (1200, 700, 1900), tint=DEEPL, fx=[CCTV7(1, 52)])
S(87, 0, deep("lit", hands=True), (1200, 700, 1900), (1200, 650, 2300), tint=DEEPL, fx=[CCTV7(1, 58)])
S(87, 0.5, office(), (1300, 420, 1300), (1300, 420, 1000), tint=OFFT)
S(88, 0, office(), (1300, 620, 1000), (1300, 600, 850), [IN(1300, 620, 0.75, "idle", "wide", "open", (0.6, -1)), desk_mons], OFFT)
S(89, 0, tunnel(fish="none"), (1300, 640, 2400), (1400, 600, 2000), [VB(1850, 1250, 0.5, arms="up")], fx=[CC(5, "GLASS TUNNEL", 2, 4)])
S(90, 0, tunnel(fish="none"), (1700, 700, 1300), (1800, 650, 1000), [VB(1850, 1250, 0.5, arms="up")], fx=[CC(5, "GLASS TUNNEL", 2, 4, 20)])
S(91, 0, jelly(1.0), WIDE, (1200, 640, 1900), [VB(1200, 1250, 0.55, arms="up")], fx=[CC(3, "JELLYFISH ROOM", 2, 20)])
S(92, 0, static(A.TOUCH[True]), (1200, 700, 2400), (1200, 680, 1800), [VB(1100, 1300, 0.62)], fx=[CC(2, "TOUCH POOL", 2, 41)])
S(93, 0, office(), (1300, 420, 1400), (1139, 195, 700), tint=OFFT)
S(93, 0.5, office(), (1300, 620, 1100), (1300, 610, 900), [IN(1300, 620, 0.75, "idle", "wide", "closed", (0, -1)), desk_mons], OFFT)
S(94, 0, office(), (1300, 620, 1400), (1300, 610, 1100), [IN(1300, 620, 0.75, "phone", "wide", look=(0, -0.6)), desk_mons], OFFT)
S(95, 0, static(A.HOME), (900, 580, 1000), (900, 570, 850), [WA(900, 600, 0.85, eyes="half", phone=True, speak=True)], HOMET)
S(96, 0, office(), (1300, 620, 1000), (1300, 610, 850), [IN(1300, 620, 0.75, "phone", "down", look=(0, 1)), desk_mons], OFFT)
S(97, 0, static(A.HOME), (1300, 600, 2200), (1000, 600, 1600), [WA(900, 600, 0.85, phone=True)], HOMET)
S(98, 0, deep("morning", lvl=1.0, fishy=True), WIDE, (1200, 600, 2000), tint=(1, 1, 1), fx=[SEPIA])
S(98, 0.5, deep("morning", lvl=1.0, fishy=True), (800, 500, 1300), (1500, 500, 1300), tint=(1, 1, 1), fx=[SEPIA])
S(99, 0, deep("lit", lvl=1.0, bub=True), (1000, 600, 1700), (900, 500, 1300), tint=(1, 1, 1), fx=[SEPIA])
S(99, 0.55, deep("dark", lvl=1.0, bub=True), (800, 500, 1100), (800, 300, 1000), tint=(0.9, 0.9, 0.9), fx=[SEPIA])
S(100, 0, deep("lit", lvl=0.0, gear=True), WIDE, (1100, 800, 1800), tint=(1, 1, 1), fx=[SEPIA])
S(100, 0.5, deep("lit", lvl=0.0, gear=True), (1100, 880, 1000), (1120, 880, 800), tint=(1, 1, 1), fx=[SEPIA])
S(101, 0, deep("lit", lvl=0.0), (1200, 700, 1500), WIDE, tint=(1, 1, 1), fx=[SEPIA])
S(102, 0, deep("dark", lvl=0.0), (1200, 650, 2000), (1200, 600, 1500), [VB(1200, 1000, 0.55)], (0.8, 0.85, 0.95))
S(103, 0, static(A.HOME), (900, 580, 950), (900, 560, 800), [WA(900, 600, 0.85, eyes="half", look=(0, 0.5), phone=True, speak=True)], HOMET)
S(103, 0.5, deep("dark", lvl=0.0), (1200, 400, 900), (1200, 380, 760), [VB(1200, 1000, 0.55)], (0.8, 0.85, 0.95))
S(104, 0, office(), (1300, 620, 1000), (1300, 600, 750), [IN(1300, 620, 0.75, "phone", "wide", "open", (0, 0)), desk_mons], OFFT)
S(105, 0, office(), (1300, 600, 1100), (1300, 580, 950), [IN(1300, 620, 0.75, "idle", "open", "closed", (-0.6, -1)), desk_mons], OFFT)
S(106, 0, static(A.TOUCH[True]), (1200, 700, 2000), (1150, 640, 1600), [VB(1100, 1300, 0.62)], fx=[CC(2, "TOUCH POOL", 2, 58)])
S(107, 0, static(A.TOUCH[True]), (1100, 450, 1300), (1100, 420, 1000), [VB(1100, 1300, 0.62, hair=True)], fx=[CC(2, "TOUCH POOL", 2, 58, 9)])
S(108, 0, static(A.TOUCH[True]), (1100, 400, 900), (1100, 380, 700), [VB(1100, 1300, 0.62, hair=True)], fx=[CC(2, "TOUCH POOL", 2, 58, 14)])
S(109, 0, office(), (1300, 600, 1100), (1300, 580, 900), [IN(1300, 620, 0.75, "touch", "wide", "closed", (0, -0.8)), desk_mons], OFFT)
S(110, 0, static(A.TOUCH[True]), (1100, 500, 1400), (1100, 450, 1100), [VB(1100, 1300, 0.62, hair=True, arms=lambda u: "touch" if u > 0.35 else "down")], fx=[CC(2, "TOUCH POOL", 2, 59, 2)])
S(110, 0.6, office(), (1300, 600, 900), (1300, 590, 760), [IN(1300, 620, 0.75, "touch", "wide", "gasp", (0, -0.8)), desk_mons], OFFT)
# --- act 5: blackout + the tunnel
S(111, 0, office(), (1300, 620, 1200), (1300, 610, 1100), [IN(1300, 620, 0.75, "idle", "wide", "open", (0, -1)), desk_mons], OFFT, [DARK(lambda u: 1.0 if u < 0.45 else 0.0)])
S(112, 0, static(A.OFFICE["r"]), WIDE, (1200, 640, 2000), tint=(0.5, 0.5, 0.55), fx=[DARK(0.12)])
S(113, 0, static(A.OFFICE["r"]), (1300, 620, 1300), (1300, 610, 1100), [IN(1300, 620, 0.75, "idle", "wide", "closed", (0.6, -0.4)), desk_front(A.OFFICE["r"])], RED,
  [lambda fr, t, u: K.fade(fr, 0.15) if (u < 0.35 and int(t * 14) % 3) else fr], red=0.4)
S(114, 0, static(A.OFFICE["r"]), (2220, 620, 1100), (2200, 620, 900), tint=RED, red=0.4)
S(114, 0.5, static(A.OFFICE["r"]), (1300, 620, 1000), (1300, 610, 850), [IN(1300, 620, 0.75, "flash", "wide", "closed", (1, 0)), desk_front(A.OFFICE["r"])], RED, red=0.4)
S(115, 0, static(A.LOBBY["r"]), WIDE, (1200, 640, 2000), tint=RED, red=0.4)
S(115, 0.5, static(A.DOOR["red"]), WIDE, (1200, 640, 1800), tint=RED, red=0.4)
S(116, 0, static(A.CARD), (1150, 780, 1200), (1180, 790, 1000), tint=(0.9, 0.5, 0.45), red=0.3)
S(117, 0, static(A.GIFT["r"]), (1200, 700, 1200), (1200, 700, 1000), [IN(1200, 700, 0.8, "flash", "down", look=(0, 1), bob=0.3)], RED, red=0.4)
S(118, 0, static(A.GIFT["r"]), (600, 640, 1700), (1800, 640, 1700), [IN(lambda u: lerp(500, 1900, u), 720, 0.75, "flash", "down", look=(0, 1), bob=0.4)], RED, red=0.4)
S(119, 0, static(A.LOBBY["r"]), (700, 400, 1500), (1500, 400, 1500), tint=RED, red=0.4)
S(119, 0.5, static(A.LOBBY["r"]), WIDE, (1300, 640, 2100), [IN(lambda u: lerp(1900, 900, u), 680, 0.75, "flash", "down", look=(0, 1), bob=0.4)], RED, red=0.4)
S(120, 0, tunnel("r", "none"), WIDE, (1200, 620, 1500), tint=RED, red=0.3)
S(121, 0, tunnel("r", "none"), (1200, 820, 2000), (1200, 820, 1800), [IN(1200, lambda u: lerp(880, 840, u), 0.7, "flash", "down", look=(0, 1), bob=0.35)], RED, [SHK(2)], red=0.3)
S(121, 0.5, tunnel("r", "none"), (600, 400, 1200), (1800, 400, 1200), tint=RED, red=0.3)
S(122, 0, tunnel("r", "none"), (1200, 760, 1000), (1200, 750, 850), [IN(1200, 760, 0.8, "flash", "wide", "closed", (1, 0.4))], RED, red=0.35)
S(123, 0, tunnel("r", "none"), (1200, 640, 1400), (1200, 640, 1100), [VB(1200, 820, 0.2, alpha=0.7)], RED, red=0.35)
S(124, 0, tunnel("r", "none"), (1200, 760, 1100), (1200, 740, 950), [IN(1200, 760, 0.8, "flash", "down", look=(0, 1), bob=0.3)], RED, red=0.35)
S(124, 0.5, tunnel("r", "none"), (1200, 640, 1300), (1200, 640, 1100), [VB(1200, 960, 0.35, hair=True, jacket=True, alpha=0.8)], RED, red=0.35)
S(125, 0, tunnel("r", "none", refl=refl_ines()), (1500, 740, 1700), (1700, 640, 1300), [IN(900, 820, 0.7, "flash", "down", look=(1, 1), bob=0.3)], RED, red=0.35)
S(126, 0, tunnel("r", "none", refl=refl_ines(0, lambda t: 0.2 + 0.2 * ease((t - L(126)) / 2))), (1800, 560, 1200), (1820, 540, 1000), tint=RED, red=0.35)
S(127, 0, tunnel("r", "none", refl=refl_ines(0, 0.55)), (1950, 520, 800), (1960, 500, 650), tint=RED, red=0.4)
S(128, 0, tunnel("r", "none"), (1200, 760, 1100), (1200, 520, 900), [IN(1200, 700, 0.9, "idle", "open", "closed", (0.4, 0), copy=True, noblink=True)], RED, red=0.35)
S(128, 0.55, tunnel("r", "none"), (1000, 950, 700), (1150, 650, 800), [IN(1200, 700, 0.9, "idle", "open", "closed", (0.4, 0), copy=True, noblink=True)], RED, red=0.35)
S(129, 0, tunnel("r", "none"), (1200, 700, 1000), (1200, 680, 750), [IN(1200, 700, 0.9, "idle", "open", "grin", (0, 0), copy=True, noblink=True)], RED, red=0.4)
S(130, 0, tunnel("r", "none"), (1200, 800, 2000), (1200, 800, 1700), [IN(1450, lambda u: lerp(820, 790, u), 0.62, "flash", "open", "grin", (0, 0), copy=True, noblink=True, bob=0.35, alpha=0.9),
                                                                    IN(900, lambda u: lerp(880, 850, u), 0.72, "flash", "down", look=(0, 1), bob=0.35)], RED, red=0.35)
S(130, 0.5, tunnel("r", "none"), (1200, 750, 1200), (1200, 740, 1000), [IN(1200, 760, 0.8, "flash", "down", "open", (0, 1), bob=0.35)], RED, red=0.35)
S(131, 0, static(A.DOOR["red"]), WIDE, (1300, 640, 1700), [IN(1700, 800, 0.7, "flash", "wide", look=(-1, -0.3))], RED, red=0.35)
S(132, 0, static(A.DOOR["red"]), (1650, 680, 600), (1650, 680, 500), tint=RED, red=0.35, fx=[lambda fr, t, u: K.fade(fr, 0.7) if int(t * 4) % 2 else fr])
S(133, 0, static(A.DOOR["red"]), (1250, 700, 1100), (1250, 690, 950), [IN(1250, 720, 0.8, "flash", "wide", "closed", (0, 0))], RED, red=0.4)
S(134, 0, static(A.DOOR["red"]), (1250, 680, 900), (1250, 660, 760), [IN(1250, 720, 0.8, "flash", "wide", "open", (0, 0), noblink=True)], RED, red=0.45)
S(135, 0, static(A.DOOR["red"]), (1250, 660, 760), (1250, 650, 680), [IN(1250, 720, 0.8, "flash", "closed", "closed", (0, 0), rot=lambda t: 1.5 * math.sin(t * 25))], RED, red=0.45)
S(136, 0, static(A.DOOR["red"]), (1250, 650, 700), (1250, 650, 640), [IN(1250, 720, 0.8, "flash", "open", "closed", lambda u: (lerp(0, 1, ease(u)), 0), flipat=0.75, noblink=True)], RED, red=0.5)
def sc2(t):
    u = (t - SC2[0]) / (SC2[1] - SC2[0]); lay = (A.DOOR["red"] * 0.4).astype(np.uint8)
    sc = lerp(0.9, 2.0, ease(min(1, u * 3.5))); put(lay, A.visitor_face(1.0 + 0.5 * ease(min(1, u * 2)), True), 1200 - 500 * sc, 675 - 480 * sc + 200 * (1 - min(1, u * 3.5)), sc, rot=4 * math.sin(t * 13))
    return lay
def sc2fx(fr, t, u):
    if u < 0.04: return cv2.add(fr, np.full_like(fr, 220))
    fr = chroma(fr, 18); r = np.random.default_rng(int(t * 30))
    for _ in range(4):
        y = int(r.integers(0, H - 60)); hh = int(r.integers(8, 50)); fr[y:y + hh] = np.roll(fr[y:y + hh], int(r.integers(-90, 90)), axis=1)
    return K.fade(fr, (1 - u) / 0.12) if u > 0.88 else fr
S(136, 0, sc2, WIDE, WIDE, tint=RED, fx=[SHK(34, 1.2), sc2fx], red=0.35, at=SC2[0])
# --- act 6: morning
S(137, 0, static(A.EXT_M), WIDE, (900, 700, 1800), [WA(860, 860, 0.5, look=(1, 0))], MORN, [DARK(lambda u: min(1, u * 3))])
S(138, 0, tunnel(), WIDE, (1200, 560, 1900), tint=MORN)
S(138, 0.5, jelly(0.0), WIDE, (1200, 640, 2000), tint=MORN)
S(139, 0, office(), (1200, 640, 2000), (1300, 620, 1500), [IN(1300, 620, 0.75, "idle", "half", "smile", (0, 0), noblink=True), desk_mons], MORN)
S(140, 0, office(), (1300, 620, 1100), (1300, 600, 850), [IN(1300, 620, 0.75, "idle", "open", "smile", (-0.6, 0), noblink=True), desk_mons], MORN)
S(141, 0, office(), (1300, 600, 900), (1300, 600, 800), [IN(1300, 620, 0.75, "idle", "open", "smile", (-0.6, 0), noblink=True, speak=True), desk_mons], MORN)
S(142, 0, office(), (650, 600, 1100), (650, 590, 950), [WA(650, 600, 0.85, eyes="half", look=(1, 0))], MORN)
S(142, 0.5, static(A.LOG1), WIDE, (1200, 700, 2000), tint=MORN)
S(143, 0, static(A.LOG1), (735, 350, 1300), (735, 900, 1300), tint=MORN)
S(143, 0.5, static(A.LOG1), (1600, 350, 1300), (1600, 900, 1300), tint=MORN)
S(144, 0, static(A.LOG1), (1600, 1000, 900), (1650, 1100, 700), tint=MORN)
S(145, 0, office(), (650, 600, 1000), (650, 590, 850), [WA(650, 600, 0.85, eyes="open", look=(0.6, -1))], MORN)
def in_tank(lay, t): put(lay, rt_ines("scared", "wide", "gasp", (0, 0), False) if RT else A.ines("scared", "wide", "gasp"), 1200 - (500 if RT else 380) * 0.75, 560 - (400 if RT else 420) * 0.75 + 8 * math.sin(t * 1.3), 0.75)
S(146, 0, deep("morning", lvl=1.0, hands=True), WIDE, (1200, 620, 2100), tint=MORN, fx=[CCTV7(6, 2)])
S(147, 0, deep("morning", lvl=1.0, inside=in_tank), (1200, 600, 2000), (1200, 560, 1400), tint=MORN, fx=[CCTV7(6, 2, 10)])
S(147, 0.5, deep("morning", lvl=1.0, inside=in_tank), (1200, 520, 1200), (1200, 500, 950), tint=MORN, fx=[CCTV7(6, 2, 16)])
S(148, 0, deep("morning", lvl=1.0, inside=in_tank), (1200, 420, 800), (1200, 410, 650), tint=MORN, fx=[CCTV7(6, 2, 22)])
S(149, 0, office(off7=lambda t: t > L(149) + 0.55 * (L(150) - L(149))), (1467, 420, 900), (1467, 405, 700), tint=MORN)
S(150, 0, office(off7=True), (1200, 640, 2200), (1100, 640, 1900), [WA(600, 600, 0.85, look=(1, 0)), IN(1600, 640, 0.72, "idle", "open", "smile", (-1, 0), noblink=True), desk_front(A.OFFICE["n"])], MORN)
S(151, 0, office(off7=True), (650, 600, 950), (650, 590, 850), [WA(650, 600, 0.85, look=(1, 0), speak=True)], MORN)
S(152, 0, office(off7=True), (1300, 620, 1000), (1300, 610, 850),
  [lambda lay, t, u: IN(1300, 620, 0.75, "idle", "down", "smile", (0, 1), copy=(0.7 < u < 0.74), noblink=True)(lay, t, u), desk_mons], MORN)
S(153, 0, static(A.CARD), (1100, 380, 1300), (1150, 370, 1100), tint=MORN)
S(154, 0, deep("dark", lvl=1.0), WIDE, (1200, 600, 1500), tint=(0.75, 0.82, 0.95),
  fx=[lambda fr, t, u: SHK(10)(fr, t, u) if any(0 < t - k < 0.15 for k in (L(154) + 3.4, L(154) + 3.9, L(154) + 4.4)) else fr])
S(155, 0, office(off7=True), (650, 600, 1000), (650, 590, 850), [WA(650, 600, 0.85, eyes="half", look=(-1, 0.3))], MORN)
S(156, 0, deep("lit", lvl=1.0, bub=True), (900, 500, 1600), (800, 400, 1200), tint=(1, 1, 1), fx=[SEPIA])
S(156, 0.5, office(off7=True), (650, 600, 1000), (650, 580, 800), [WA(650, 600, 0.85, eyes="open", look=(0, 0))], MORN)
S(157, 0, office(off7=True), (650, 580, 800), (650, 570, 600), [WA(650, 600, 0.85, eyes="open", look=(0, 0), black_at=0.55)], MORN, [DARK(lambda u: 1.0 if u < 0.85 else (1 - u) / 0.15 + 0.0)])
S(157, 0, lambda t: np.zeros((A.SH, A.SW, 3), np.uint8), WIDE, at=E(157) + 1.0)

SHOTS.sort(key=lambda s: s[0])
STARTS = [s[0] for s in SHOTS]
MAXSEG = 6.0  # long shots get an extra camera move so something changes every <=6 s

def render(t):
    if t < OFF: return K.finish(A.title_card(t), t)
    if t >= END0: return K.finish(K.end_card(t - END0, ("A new story every night.",)), t)
    k = max(0, np.searchsorted(STARTS, t, side="right") - 1)
    t0, layer, c0, c1, chars, tint, fx, red = SHOTS[k]
    t1 = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else END0
    dur = t1 - t0; u = (t - t0) / max(1e-3, dur)
    nseg = max(1, int(math.ceil(dur / MAXSEG)))
    if nseg > 1:  # alternate push-in / drift for long shots
        seg = min(nseg - 1, int(u * nseg)); su = u * nseg - seg
        a = mv(c0, c1, seg / nseg); b = mv(c0, c1, (seg + 1) / nseg)
        if seg % 2 == 1: a = (a[0] + 60, a[1], a[2] * 0.92); b = (b[0] - 40, b[1], b[2] * 0.85)
        c = mv(a, b, su)
    else: c = mv(c0, c1, u)
    if FX:
        LIGHT[0] = X.LIGHTS["red" if red > 0.2 else {NIGHT: "night", DEEPL: "deep", RED: "red", MORN: "morning", OFFT: "office", EXTT: "ext", HOMET: "home"}.get(tint, "deep" if tint[1] < 0.8 else "night")]
    lay = layer(t)
    people = any(getattr(ch, "person", False) for ch in chars); is_cc = any(getattr(f, "cc", False) for f in fx)
    if FX and people and not is_cc: lay = X.dof(lay, c[2])
    for ch in chars: lay = ch(lay, t, u)
    if FX and not is_cc: c = X.handheld(c, t)
    fr = V(lay, c)
    fr = K.grade(fr, tint=tint, red=red)
    if FX and not is_cc:
        atm = getattr(layer, "atm", None)
        if atm == "water": fr = X.caustics(fr, t, 16 if red == 0 else 8)
        elif atm == "dust": fr = X.dust(fr, t)
        if atm: fr = X.bloom(fr)
        fr = X.film(fr)
        if RT: fr = X.moody(fr, dark=0.45 if red == 0 else 0.3)
    for f in fx: fr = f(fr, t, u)
    if t - t0 < 0.2 and k > 0: fr = fade(fr, 0.35 + 0.65 * (t - t0) / 0.2)
    if END0 - 0.5 < t: fr = fade(fr, (END0 - t) / 0.5)
    show = not any(a <= t < b for a, b in NO_SUBS)
    return K.finish(fr, t, SUBS if show else None)

def scenes():
    out, a = [], 0.0
    cuts = [0.0, OFF] + [s for s in STARTS if s > OFF + 1]
    for c in cuts[1:]:
        if c - a >= 40: out.append((a, c)); a = c
    out.append((a, END0)); out.append((END0, DUR))
    return out

def audio():
    from mix import Mix
    m = Mix(DUR, 11); t = m.t
    m.drone(44, 0.4, gaps=[(0, OFF, 0.6), (SC1[0], SC1[1], 1.5), (FK[0], FK[1], 1.3), (L(112), L(113), 0.05), (SC2[0], SC2[1], 1.5), (L(137), L(145), 0.4), (END0, DUR, 0.5)])
    # filter hum + bubbling in the building whenever the power is on
    hum = np.sin(2 * np.pi * 60 * t) * 0.4 + m.lp(m.noise(), 400) * 0.6
    m.add(hum * m.env(L(9) - 0.5, L(111) + 0.6, 1.0, 0.05), 0.05); m.add(hum * m.env(L(137), END0, 1.0, 1.0), 0.05)
    bub = m.bp(m.noise(), 400, 1800) * (np.clip(np.sin(2 * np.pi * 1.7 * t) * np.sin(2 * np.pi * 0.31 * t), 0, 1) ** 3)
    m.add(bub * m.env(L(20), L(46), 1, 1), 0.06); m.add(bub * m.env(L(138), L(139), 1, 1), 0.06)
    m.wind(L(5) - 0.3, L(9), 0.25); m.wind(L(137), L(138), 0.2)  # sea outside
    m.sting(0.3, 2.6, 0.12, (220, 233, 311)); m.boom(0.3, 0.4)
    m.whoosh(OFF - 0.2, 0.6, 0.3)
    # cold open + cctv sections: buzzing tube lights
    for a, b in ((OFF, L(2)), (L(50), L(54)), (L(64), L(84)), (L(86), L(88))): m.buzz(a, b, 0.03)
    m.heartbeat(L(37), E(40), 0.45); m.whisper_tex(L(38), E(40), 0.2); m.riser(L(39), SC1[0], 0.08)
    m.sting(SC1[0], SC1[0] + 1.4, 0.4); m.boom(SC1[0], 0.9); m.thud(SC1[0], 1.0, 40)
    for s in np.arange(L(41), L(44), 0.625): m.thud(s, 0.45, 55); m.knock(s, 1, 0, 0.2)
    m.ring(E(54) - 0.3, E(54) + 0.25, False, 0.10)
    m.creak(L(64), 1.0, 0.2); m.steps(L(63), L(64), 0.5, 0.25)
    m.heartbeat(L(68), FK[0], 0.4); m.riser(L(69), FK[0], 0.08)
    m.sting(FK[0], FK[0] + 1.0, 0.35, (900, 951, 1300)); m.thud(FK[0], 0.8, 50); m.whoosh(FK[0] - 0.1, 0.4, 0.5)
    m.thud(L(72) + 0.6, 0.5, 70)
    m.crackles(L(76), L(84), 14, 0.06)  # drips
    m.add(m.lp(m.noise(), 220) * m.env(L(83), L(88), 1, 1), 0.08)  # water rising rumble
    m.steps(L(84), E(84), 0.3, 0.4); m.knock(L(85) + 0.5, 1, 0, 0.4)
    m.whisper_tex(L(89), L(94), 0.12); m.heartbeat(L(91), L(94), 0.35)
    for k in range(3): m.ring(L(94) + 0.4 + k * 2.4, L(94) + 1.6 + k * 2.4, False, 0.08)
    m.add(m.lp(m.noise(), 300) * m.env(L(98), L(102), 1, 1), 0.06)  # flashback underwater
    m.heartbeat(L(105), L(111), 0.45); m.riser(L(109), L(111) + 0.5, 0.08)
    m.thud(L(111) + 0.55, 0.9, 40); m.boom(L(111) + 0.55, 0.6)
    m.buzz(L(113), L(113) + 0.8, 0.06)
    m.add(m.bp(m.noise(), 80, 300) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * t)) * m.env(L(113), SC2[0], 1, 0.1), 0.12)  # emergency rumble
    m.steps(L(117), L(121), 0.55, 0.3)
    for s in (L(121) + 1, L(121) + 4, L(125) + 1): m.creak(s, 1.4, 0.3)
    wet = lambda a, b, g: [m.hit(s, g * m.bp(m.noise(5000), 300, 2500) * np.exp(-np.arange(5000) / 600)) for s in np.arange(a, b, 0.55)]
    wet(L(123), L(133), 0.5); m.steps(L(123), L(131), 0.55, 0.25)
    m.heartbeat(L(126), SC2[0], 0.6); m.whisper_tex(L(126), L(133), 0.18)
    m.knock(L(131) + 1.5, 2, 0.15, 0.5)
    m.riser(L(135), SC2[0], 0.12)
    m.sting(SC2[0], SC2[0] + 2.3, 0.6, (1180, 1251, 1663, 1777, 2349, 2490)); m.boom(SC2[0], 1.1); m.scream_burst(SC2[0], SC2[0] + 1.5, 0.5); m.whoosh(SC2[0] - 0.12, 0.4, 0.6)
    m.ding(L(137) + 0.5, 0.1)
    for s in (L(154) + 3.4, L(154) + 3.9, L(154) + 4.4): m.knock(s, 1, 0, 0.7)
    m.sting(E(157) - 0.3, E(157) + 1.6, 0.25, (311, 330, 466)); m.boom(E(157) - 0.3, 0.5)
    vo = np.load("long1vo/vo.npy"); vo = np.concatenate([np.zeros(int(OFF * 48000), np.float32), vo]); np.save("long1vo/vo_off.npy", vo)
    m.write("long1vo/vo_off.npy", "long1_audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "stills": K.contact(render, sys.argv[2:], "long1_contact.jpg")
    elif sys.argv[1] == "sheet":  # one still from every shot, in act sheets
        ts = [min(SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END0, s[0] + 1.2) - 0.05 for i, s in enumerate(SHOTS)]
        for a in range(0, len(ts), 40): K.contact(render, ts[a:a + 40], f"sheet_{a // 40}.jpg")
        print(len(SHOTS), "shots")
    else:
        if sys.argv[1] == "audio": audio(); sys.exit()
        print("scenes", scenes(), flush=True)
        K.encode_par(render, scenes(), "long1work", "/home/claude/long001-the-visitor-at-tank-zero.mp4", "long1_audio.wav", jobs=2)
