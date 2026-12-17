"""Long #2: THE EMPTY CHAIR (official realtoon style, landscape). usage: python3 long2.py sheet | audio | video"""
import sys, os, math, numpy as np, cv2
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R
import long2art as A
import lowbody as LB
from long2art import SW, SH, MAYA, RUTH, TEO, JUN, PRICE

OFF = 4.0
TL, SUBS = K.build_subs("long2vo/timeline.json", offset=OFF)
LN = TL["lines"]
VOICE = [l[3] for l in __import__("json").load(open("long2_lines.json"))]
def L(i): return LN[i]["start"] + OFF
def E(i): return LN[i]["end"] + OFF
END0 = E(170) + 2.5; DUR = END0 + 6.0
SPEECH = X.Speech(np.load("long2vo/vo.npy"), offset=OFF)
STARTS_V = [(L(i), E(i), VOICE[i]) for i in range(len(LN))]
def speaking(who, t):
    for a, b, v in STARTS_V:
        if a <= t < b: return v == who
    return False

# scares (windows where captions hide)
SC_PHONE = (E(68) + 0.15, E(69) + 0.4)           # footage reveal: something in the chair
SC_BIG = (E(123) + 0.2, L(124) - 0.25)          # nursery: the Guest wearing her face -> screams
SC_SCREAM = (L(146) - 0.1, E(146) + 0.5)
NO_SUBS = [SC_BIG, (SC_SCREAM[0], SC_SCREAM[0] + 0.8)]

# ---------------------------------------------------------------- state over time
def lit_count(t):
    if t < L(39) + 1.0: return 3
    if t < L(88) + 1.2: return 3
    if t < L(92) + 0.6: return 2
    if t < L(104) + 0.6: return 1
    return 0
def card_text(t): return "" if t < L(74) else "MAYA"

# ---------------------------------------------------------------- sets (built once)
STUDIO = X.enrich_set(A.build_studio()); LETTER = X.enrich_set(A.build_letter(), 0.15, 0.05); ENV = X.enrich_set(A.build_envelope(), 0.15, 0.05)
HOUSE = X.enrich_set(A.build_house()); HOUSE_M = X.enrich_set(A.build_house(True)); DOOR = X.enrich_set(A.build_door())
PARLOR = X.enrich_set(A.build_parlor()); PARLOR_D = (PARLOR * 0.3).astype(np.uint8)
BOARD, POS = A.build_board(); BOARD = X.enrich_set(BOARD, 0.2, 0.06)
HALL = X.enrich_set(A.build_hallway()); HALL_M = X.enrich_set(A.build_hallway(True))
NURSERY = X.enrich_set(A.build_nursery()); KITCHEN1 = X.enrich_set(A.build_kitchen(False)); PHONE, SCREEN = A.build_phone_frame()
KITCHEN2 = {s: X.enrich_set(A.build_kitchen(True, s)) for s in ("", "M", "MA", "MAY", "MAYA")}
TABLE = A.table_sprite(); TABLE_Y = SH - 520

# ---------------------------------------------------------------- characters
def person(lay, look, hx, hy, sc, t, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", who=None, ph=0.0, alpha=1.0, blink=True, breathe=True):
    e = X.blink_eyes(eyes, t, ph) if blink else eyes
    mo = mouth
    if who and speaking(who, t): mo = SPEECH.mouth(t, ("closed", "talk", "open"))
    spr = R.person(look, pose, e, mo, X.eye_darts(lk, t, ph, 0.15) if blink else lk, brows)
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph) if breathe else (1, 1, 0, 0), alpha)
    return lay
def P_(look, hx, hy, sc, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", who=None, ph=0.0, alpha=1.0, blink=True):
    def f(lay, t, u):
        e = eyes(u) if callable(eyes) else eyes; m = mouth(u) if callable(mouth) else mouth; l_ = lk(u) if callable(lk) else lk
        x = hx(u) if callable(hx) else hx; y = hy(u) if callable(hy) else hy
        return person(lay, look, x, y, sc, t, e, m, l_, brows(u) if callable(brows) else brows, pose(u) if callable(pose) else pose, who, ph, alpha(u) if callable(alpha) else alpha, blink)
    f.person = True; return f

GUEST_FACE = {"slide": None}
LEGS = {id(MAYA): LB.Legs((52, 60, 84), (52, 40, 34), "jeans", shoe_kind="boot"),
        id(PRICE): LB.Legs((30, 34, 52), (20, 20, 22), "pants", belt=(16, 16, 18))}
def F_(look, hx, hy, sc, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", walk=None, pose="idle", ph=0.0):
    """full-body actor (head centre at hx, hy like P_). walk(u, t) -> walk-cycle phase in radians, or None to stand."""
    def f(lay, t, u):
        x = hx(u) if callable(hx) else hx; y = hy(u) if callable(hy) else hy; s_ = sc(u) if callable(sc) else sc
        e = eyes(u) if callable(eyes) else eyes; e = X.blink_eyes(e, t, ph)
        l_ = lk(u) if callable(lk) else lk
        phs = walk(u, t) if callable(walk) else walk
        if phs is not None: phs = round(phs / (2 * math.pi) * 16) * (2 * math.pi) / 16      # 16 drawings per cycle
        spr = LB.full_body(look, LEGS[id(look)], phs, e, mouth, tuple(l_), brows, pose)
        X.put_actor(lay, spr, x - 500 * s_, y - 400 * s_, s_, X.breath(t, ph) if phs is None else (1, 1, 0, 0), 1.0, shadow=0.4)
        return lay
    f.person = True; return f
def WALK(rate=0.9, until=1.0):
    return lambda u, t: (t * 2 * math.pi * rate) if u < until else None

def G_(hx, hy, sc, face="slide", alpha=1.0, lean=0.0, eyes=1.0):
    def f(lay, t, u):
        fa = face(u) if callable(face) else face; al = alpha(u) if callable(alpha) else alpha
        spr = A.guest(fa, eyes)
        x0, y0 = hx - 500 * sc, hy - 330 * sc + 6 * math.sin(t * 1.1)
        X.put_actor(lay, spr, x0, y0, sc, (1, 1, 0, lean + 1.2 * math.sin(t * 0.7)), al, shadow=0.25)
        if fa != "maya" and al > 0.3: A.wick_flames(lay, x0, y0, sc, t, fa)
        # wax drips falling from its fingers
        for k in range(3):
            p_ = (t * 0.9 + k * 0.33) % 1.0
            cv2.ellipse(lay, (int(x0 + (260 + k * 240) * sc), int(y0 + (1300 + p_ * 200) * sc)), (max(2, int(6 * sc)), max(3, int(10 * sc))), 0, 0, 360, A.WAX, -1, cv2.LINE_AA)
        return lay
    f.person = True; return f

# seating plan at the round table (set coords): head centers + scale
SEAT = {"maya": (250, 640, 0.5), "teo": (660, 610, 0.55), "ruth": (1010, 600, 0.56), "empty": (1400, 600, 0.55), "jun": (1800, 620, 0.52)}
LOOKS = {"maya": MAYA, "teo": TEO, "ruth": RUTH, "jun": JUN}

def candles_draw(lay, t, n_lit, y=None, xs=A.CANDLE_X):
    y = TABLE_Y + 130 if y is None else y
    for i, x in enumerate(xs):
        cv2.rectangle(lay, (x - 26, y - 130), (x + 26, y), (226, 220, 200), -1); cv2.rectangle(lay, (x - 26, y - 130), (x + 26, y), (30, 26, 24), 3)
        if i < n_lit or (n_lit > 0 and i == 1 and n_lit >= 1 and i < 3 and False):
            pass
    order = [1, 0, 2]  # the middle candle burns longest
    for i in order[:n_lit]:
        x = xs[i]; fl = 1 + 0.12 * math.sin(t * 13 + i * 2) + 0.06 * math.sin(t * 31 + i)
        lean = 0.0
        cv2.ellipse(lay, (int(x + lean), int(y - 130 - 26 * fl)), (int(12 * fl), int(30 * fl)), 0, 0, 360, (255, 210, 120), -1, cv2.LINE_AA)
        cv2.ellipse(lay, (int(x + lean), int(y - 130 - 20 * fl)), (5, 14), 0, 0, 360, (255, 250, 230), -1, cv2.LINE_AA)
    return lay

def parlor(who=("maya", "teo", "ruth", "jun"), lit=None, guest=0.0, card=None, eyes=None, mouths=None, looks=None, maya_pose="idle", dark=False, empty_chair=True, guest_face="slide", pre=(), behind=()):
    """wide parlor at the table. who: seated people; guest: alpha of the Guest in the empty chair"""
    def f(t):
        n = lit_count(t) if lit is None else (lit(t) if callable(lit) else lit)
        lay = (PARLOR_D if (dark or n == 0) else PARLOR).copy()
        for k, (hx, hy, sc) in SEAT.items():
            if k == "empty" and not empty_chair: continue
            cs = A.chair_sprite(card_text(t) if k == "empty" and card is None else (card if k == "empty" else None))
            X.put_actor(lay, cs, hx - 340 * 0.5, hy - 40, 0.5, (1, 1, 0, 0), shadow=0.25)
        ga = guest(t) if callable(guest) else guest
        if ga > 0:
            hx, hy, sc = SEAT["empty"]; G_(hx, hy - 30, sc * 0.95, guest_face, ga)(lay, t, 0)
        for p in behind: p(lay, t)
        for k in who:
            hx, hy, sc = SEAT[k]
            e = (eyes or {}).get(k, "half" if k == "ruth" else "open"); m = (mouths or {}).get(k, "closed")
            lk = (looks or {}).get(k, (0.4, 0) if k in ("maya", "teo") else (-0.4, 0) if k == "jun" else (0, 0.3))
            person(lay, LOOKS[k], hx, hy, sc, t, e, m, lk, "worried" if e == "wide" else "neutral", maya_pose if k == "maya" else "idle", k, ph=hash(k) % 7 * 0.37)
        for p in pre: p(lay, t)
        X.put_actor(lay, TABLE, 0, TABLE_Y, 1.0, (1, 1, 0, 0), shadow=0.0)
        candles_draw(lay, t, n)
        return lay
    f.atm = "dust"; f.candle = True; return f

def static(img, atm="dust"):
    f = lambda t: img.copy(); f.atm = atm; return f

def bg_close(img=None, blur=True, dark=False):
    """a soft background for close-ups"""
    base = img if img is not None else PARLOR
    if dark: base = (base * 0.32).astype(np.uint8)
    b = X.dof(base, 800) if blur else base
    f = lambda t: b.copy(); f.atm = "dust"; f.candle = img is None; return f

def board(seq="MAYA", t0=None, t1=None, yes_at=None):
    def f(t):
        lay = BOARD.copy()
        if yes_at is not None:
            u = ease(min(1, max(0, (t - yes_at[0]) / (yes_at[1] - yes_at[0])))); p = (lerp(1200, POS["YES"][0], u), lerp(1000, POS["YES"][1] + 60, u))
        elif t0 is not None:
            u = min(1, max(0, (t - t0) / (t1 - t0))); k = min(len(seq) - 1, int(u * len(seq) * 1.05)); su = ease(min(1, (u * len(seq) * 1.05 - k) * 1.5))
            p0 = POS[seq[max(0, k - 1)]] if k > 0 else (1200, 1000); p1 = POS[seq[k]]; p = (lerp(p0[0], p1[0], su), lerp(p0[1], p1[1], su))
        else: p = (1200, 1000)
        X.put_actor(lay, A.planchette(), p[0] - 210 * 0.9, p[1] - 190 * 0.9, 0.9, (1, 1, 0, 0), rot=4 * math.sin(t * 2), shadow=0.6)
        return lay
    f.atm = "dust"; f.candle = True; return f

PHONE_CROP = (820, 300, 1620, 1010)   # her phone was pointed at Ruth + the empty chair only (Teo/Jun's seats are out of frame)
def phone_footage(guest_a=0.0, who=("ruth",), only_two=False):
    """the phone in Maya's hands playing back the séance footage"""
    def f(t):
        lay = PHONE.copy(); x0, y0, x1, y1 = SCREEN
        inner = parlor(who=("maya", "ruth") if only_two else who, lit=3, guest=guest_a, card="")(t)
        if not only_two: a_, b_, c_, d_ = PHONE_CROP; inner = inner[b_:d_, a_:c_]     # the button camera (later) sees the whole table
        inner = cv2.resize(K.grade(cv2.resize(inner, (W, H)), (0.9, 0.86, 0.8)), (x1 - x0, y1 - y0))
        inner = (cv2.cvtColor(cv2.cvtColor(inner, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB) * 0.4 + inner * 0.6).astype(np.uint8)
        cv2.circle(inner, (50, 50), 14, (230, 40, 40), -1, cv2.LINE_AA)
        cv2.putText(inner, "REC  00:12:%02d" % (int(t * 7) % 60), (76, 62), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (240, 240, 240), 2, cv2.LINE_AA)
        cv2.rectangle(inner, (40, inner.shape[0] - 40), (inner.shape[1] - 40, inner.shape[0] - 30), (90, 90, 90), -1)
        cv2.rectangle(inner, (40, inner.shape[0] - 40), (40 + int((inner.shape[1] - 80) * ((t * 0.05) % 1)), inner.shape[0] - 30), (230, 40, 40), -1)
        lay[y0:y1, x0:x1] = inner
        return lay
    f.atm = None; return f

def sepia_fx(fr, t, u): return X.film(np.clip(cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB) * np.array([1.08, 0.94, 0.74]), 0, 255).astype(np.uint8))

YOUNG_RUTH = R.Look(female=True, skin=R.SKIN_TONES["porcelain"], hair=R.HAIR_COLORS["brown"], hair_style="bob", top=(50, 40, 50), top_style="sweater", age=40, build="average", lips=(160, 90, 96))
LENA = A.LENA
def flashback(n=3):
    def f(t):
        lay = PARLOR.copy()
        for (look, hx, hy, sc, ph) in ((YOUNG_RUTH, 900, 600, 0.58, 0.3), (LENA, 1500, 610, 0.58, 1.1)):
            person(lay, look, hx, hy, sc, t, "open", "closed", (0.5 if hx < 1200 else -0.5, 0), ph=ph)
        X.put_actor(lay, A.chair_sprite(""), 1200 - 170, 560, 0.5, (1, 1, 0, 0), shadow=0.2)
        X.put_actor(lay, TABLE, 0, TABLE_Y, 1.0, (1, 1, 0, 0), shadow=0.0); candles_draw(lay, t, n)
        return lay
    f.atm = "dust"; return f

def nursery(candle=True, guest=None, maya=None):
    def f(t):
        lay = NURSERY.copy()
        if candle:
            x, y = 1730, 700; fl = 1 + 0.12 * math.sin(t * 13)
            cv2.rectangle(lay, (x - 18, y - 90), (x + 18, y), (226, 220, 200), -1)
            cv2.ellipse(lay, (x, int(y - 110 * fl)), (9, 22), 0, 0, 360, (255, 210, 120), -1, cv2.LINE_AA)
        if guest: guest(lay, t, 0)
        if maya: maya(lay, t, 0)
        return lay
    f.atm = "dust"; f.candle = True; return f

def hallway(melted=False, guest_a=0.0):
    def f(t):
        lay = (HALL_M if melted else HALL).copy(); lay = (lay * 0.55).astype(np.uint8)
        if guest_a > 0: G_(1200, 520, 0.32, "slide", guest_a)(lay, t, 0)
        return lay
    f.atm = "dust"; return f

def kitchen(two=False, letters="", maya=True):
    def f(t):
        img = KITCHEN2[letters] if two else KITCHEN1
        return img.copy()
    f.atm = None; return f

# ---------------------------------------------------------------- post fx
def FL(cx, cy, r=420, amb=0.3):
    def f(fr, t, u):
        x = cx(u, t) if callable(cx) else cx; y = cy(u, t) if callable(cy) else cy
        h, w = fr.shape[:2]; yy, xx = np.mgrid[0:h // 4, 0:w // 4].astype(np.float32)
        d = np.sqrt(((xx - x / 4) / (r / 4)) ** 2 + ((yy - y / 4) / (r / 4 * 0.8)) ** 2)
        m = cv2.resize(np.clip(1.25 - d, 0, 1) ** 1.5, (w, h))[..., None]
        return np.clip(fr.astype(np.float32) * (amb + (1 - amb) * m) + m * np.array((40, 36, 24), np.float32), 0, 255).astype(np.uint8)
    return f
def SHK(amp, decay=None):
    def f(fr, t, u):
        a = amp * (max(0.0, 1 - u / decay) if decay else 1)
        if a <= 0: return fr
        return cv2.warpAffine(fr, np.float32([[1, 0, a * math.sin(t * 91) * math.cos(t * 37)], [0, 1, a * math.sin(t * 73 + 1)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return f
def DARK(k): return lambda fr, t, u: fade(fr, k(u) if callable(k) else k)
def FLASH(at_u=0.0, k=190):
    return lambda fr, t, u: cv2.add(fr, np.full_like(fr, k)) if at_u <= u < at_u + 0.05 else fr
def CHROMA(k=14):
    def f(fr, t, u):
        fr = fr.copy(); fr[..., 0] = np.roll(fr[..., 0], k, axis=1); fr[..., 2] = np.roll(fr[..., 2], -k, axis=1); return fr
    return f

# ---------------------------------------------------------------- shots
SHOTS = []
WIDE = (1200, 675, 2400)
def S(i, frac, layer, c0, c1=None, chars=(), tint=(0.9, 0.86, 0.9), fx=(), at=None):
    nxt = L(i + 1) if i + 1 < len(LN) else E(i) + 2
    t0 = at if at is not None else L(i) + frac * (nxt - L(i)) - (0.2 if frac == 0 else 0)
    SHOTS.append((t0, layer, c0, c1 or c0, list(chars), tint, list(fx)))
NIGHT, WARM, COLD, MORN, SEP = (0.84, 0.86, 1.0), (1.0, 0.9, 0.82), (0.8, 0.84, 0.95), (1.04, 0.98, 0.9), (1, 1, 1)
CLOSE = lambda hx=1200, hy=640: (hx, hy - 20, 1150)

# --- cold open: the board spells her name
S(0, 0, board("MAYA", OFF + 0.3, E(0)), (1200, 640, 2400), (1200, 620, 2100), tint=WARM, at=OFF - 0.01)
S(1, 0, parlor(eyes={"ruth": "wide", "teo": "wide", "jun": "wide", "maya": "wide"}, guest=0.0), WIDE, (1300, 700, 1900), tint=WARM)
S(2, 0, bg_close(), (1200, 640, 1150), (1200, 620, 950), [P_(RUTH, 1200, 640, 1.0, "wide", "closed", (0, 0), "worried", who="ruth", ph=3.1)], WARM)
# --- act 1: Maya + the letter
S(3, 0, static(STUDIO), WIDE, (1000, 640, 1900), [P_(MAYA, 1000, 660, 0.62, "half", "smile", (0.6, 0), ph=2.2)], COLD)
S(4, 0, static(STUDIO), (1000, 640, 1200), (1000, 620, 1000), [P_(MAYA, 1000, 660, 0.62, "half", "smile", (0.4, 0.2), "raised", ph=2.2)], COLD)
S(5, 0, static(STUDIO), (900, 700, 900), (900, 720, 700), tint=COLD)
S(5, 0.55, static(STUDIO), (300, 320, 900), (580, 320, 900), tint=COLD)
S(6, 0, static(STUDIO), (1000, 640, 1300), (1000, 620, 1050), [P_(MAYA, 1000, 660, 0.62, "down", "closed", (0, 1), "worried", ph=2.2)], COLD)
S(7, 0, static(STUDIO), (1200, 700, 2000), (1300, 680, 1700), [P_(MAYA, 1000, 660, 0.62, "open", "smile", (1, 0.3), ph=2.2)], COLD)
S(8, 0, static(ENV), WIDE, (1200, 700, 1800), tint=WARM)
S(8, 0.6, static(LETTER), WIDE, (1200, 500, 1900), tint=WARM)
S(9, 0, static(LETTER), (1100, 420, 1500), (1100, 560, 1300), tint=WARM)
S(10, 0, static(LETTER), (1300, 860, 1300), (1300, 880, 1100), tint=WARM)
S(11, 0, static(STUDIO), (1000, 640, 1200), (1000, 630, 1050), [P_(MAYA, 1000, 660, 0.62, "down", "closed", (0, 1), ph=2.2)], COLD)
S(12, 0, static(ENV), (1200, 820, 1300), (1200, 820, 900), tint=WARM)
S(13, 0, static(STUDIO), (1000, 640, 1100), (1000, 630, 950), [P_(MAYA, 1000, 660, 0.62, "half", "closed", (-0.6, 0), "raised", ph=2.2)], COLD)
S(14, 0, static(STUDIO), (1400, 500, 1500), (1500, 480, 1300), [P_(MAYA, 1000, 660, 0.62, "down", "closed", (0.8, 0), "worried", ph=2.2)], COLD)
S(14, 0.5, static(STUDIO), (1950, 420, 800), (1950, 400, 650), tint=COLD)
# --- act 2: the house, Ruth, the parlor
S(15, 0, static(HOUSE, None), WIDE, (960, 680, 1700), tint=NIGHT)
S(16, 0, static(HOUSE, None), (960, 680, 900), (960, 670, 700), tint=NIGHT)
S(17, 0, static(DOOR), (1200, 700, 2400), (1150, 700, 2000), [F_(MAYA, lambda u: lerp(150, 470, ease(min(1, u / 0.6))), 300, 0.46, "open", "closed", (1, 0), walk=WALK(0.9, 0.6), ph=2.2)], NIGHT)
S(17, 0.55, static(DOOR), (420, 760, 900), (420, 760, 760), [P_(MAYA, 420, 700, 0.75, "down", "smile", (0, 1), ph=2.2)], NIGHT)
S(18, 0, static(DOOR), (1200, 640, 1800), (1200, 620, 1500), tint=NIGHT, fx=[DARK(lambda u: 1 - 0.3 * ease(u))])
S(19, 0, static(DOOR), (1200, 660, 1500), (1200, 640, 1200), [P_(RUTH, 1200, 640, 0.85, "half", "closed", (0, 0), who="ruth", ph=3.1)], WARM)
S(20, 0, static(DOOR), (1200, 640, 1000), (1200, 630, 850), [P_(RUTH, 1200, 640, 0.85, "open", "smile", (0, 0), ph=3.1)], WARM)
S(21, 0, static(DOOR), (1200, 660, 1300), (1200, 640, 1100), [P_(RUTH, 1200, 640, 0.85, "open", "smile", (-0.3, 0), who="ruth", ph=3.1)], WARM)
S(22, 0, static(DOOR), (420, 700, 1000), (420, 690, 850), [P_(MAYA, 420, 700, 0.75, "wide", "closed", (1, 0), "raised", ph=2.2)], NIGHT)
S(23, 0, static(DOOR), (420, 700, 1000), (420, 700, 900), [P_(MAYA, 420, 700, 0.75, "half", "closed", (1, 0.3), ph=2.2)], NIGHT)
S(24, 0, parlor(who=()), WIDE, (1300, 600, 2100), tint=WARM)
S(25, 0, parlor(who=()), (1200, 220, 900), (1200, 200, 650), tint=WARM)
S(26, 0, parlor(who=()), (1200, 960, 1500), (1200, 900, 1900), tint=WARM)
S(27, 0, parlor(who=()), (1200, 760, 2400), (1200, 760, 2200), tint=WARM)
S(28, 0, parlor(who=("teo", "jun")), WIDE, (1250, 680, 2100), tint=WARM)
S(29, 0, bg_close(), (1200, 640, 1300), (1200, 620, 1100), [P_(TEO, 1200, 640, 0.95, "down", "closed", (0, 0.6), "worried", ph=1.7)], WARM)
S(30, 0, bg_close(), (1200, 640, 1050), (1200, 630, 900), [P_(TEO, 1200, 640, 0.95, "open", "closed", (0.4, 0), "worried", who="teo", ph=1.7)], WARM)
S(31, 0, bg_close(), (1200, 640, 1300), (1200, 620, 1100), [P_(JUN, 1200, 650, 0.9, "open", "closed", (-0.5, 0), ph=0.9)], WARM)
S(32, 0, bg_close(), (1200, 640, 1050), (1200, 630, 900), [P_(JUN, 1200, 650, 0.9, "half", "smile", (0, 0), who="jun", ph=0.9)], WARM)
S(33, 0, parlor(), WIDE, (1300, 660, 2000), tint=WARM)
S(34, 0, bg_close(), CLOSE(), (1200, 620, 1000), [P_(MAYA, 1200, 640, 1.0, "open", "closed", (0.6, 0), "raised", who="maya", ph=2.2)], WARM)
S(35, 0, bg_close(), CLOSE(), (1200, 620, 1000), [P_(RUTH, 1200, 640, 1.0, "half", "smile", (0, 0), ph=3.1)], WARM)
S(36, 0, bg_close(), (1200, 640, 1050), (1200, 620, 900), [P_(RUTH, 1200, 640, 1.0, "half", "smile", (-0.3, 0), who="ruth", ph=3.1)], WARM)
S(37, 0, parlor(), (1400, 760, 900), (1400, 800, 700), tint=WARM)
S(38, 0, parlor(), (500, 660, 1300), (600, 660, 1500), tint=WARM)
# --- act 3: the séance
S(39, 0, parlor(eyes={"ruth": "closed"}), WIDE, (1200, 700, 2000), tint=WARM)
S(40, 0, parlor(), (650, 700, 1200), (1700, 700, 1200), tint=WARM)
S(41, 0, parlor(eyes={"ruth": "closed"}), (1200, 760, 2000), (1200, 740, 1800), tint=WARM)
S(41, 0.5, parlor(), (770, 400, 700), (770, 380, 600), tint=WARM)
S(42, 0, parlor(eyes={"maya": "wide", "teo": "wide", "jun": "wide", "ruth": "closed"}), WIDE, (1200, 700, 2200), tint=WARM, fx=[SHK(4)])
S(43, 0, parlor(), (1200, 820, 1000), (1200, 820, 800), tint=WARM)
S(44, 0, bg_close(), CLOSE(), (1200, 620, 1000), [P_(MAYA, 1200, 640, 1.0, "wide", "closed", (0.6, 0), "worried", ph=2.2)], WARM)
S(45, 0, bg_close(), (1200, 640, 1000), (1200, 620, 860), [P_(RUTH, 1200, 640, 1.0, "closed", "closed", (0, 0), who="ruth", ph=3.1, blink=False)], WARM)
S(46, 0, board(yes_at=(L(46), L(46) + 2.0)), (1000, 500, 1900), (800, 400, 1500), tint=WARM)
S(47, 0, bg_close(), CLOSE(), (1200, 620, 1000), [P_(TEO, 1200, 640, 0.95, "wide", "open", (0, 0), "worried", ph=1.7)], WARM)
S(48, 0, bg_close(), (1200, 640, 1000), (1200, 620, 880), [P_(TEO, 1200, 640, 0.95, "wide", "open", (0, 0.3), "worried", who="teo", ph=1.7)], WARM)
S(49, 0, bg_close(), CLOSE(), (1200, 640, 950), [P_(MAYA, 1200, 640, 1.0, "half", "closed", (1, 0.6), "raised", ph=2.2)], WARM)
S(50, 0, parlor(), (1800, 930, 900), (1800, 960, 700), tint=WARM, fx=[SHK(2)])
S(51, 0, bg_close(), CLOSE(), (1200, 630, 1000), [P_(MAYA, 1200, 640, 1.0, "half", "smile", (1, 0), "raised", ph=2.2)], WARM)
S(52, 0, bg_close(), CLOSE(), (1200, 640, 1000), [P_(JUN, 1200, 650, 0.9, "wide", "closed", (-1, 0), "worried", ph=0.9)], WARM)
S(53, 0, board("MAYA", L(53), L(53) + 0.01), (1200, 640, 2000), (1200, 640, 1700), tint=WARM)
S(54, 0, board("M", L(54), E(55)), (1200, 640, 2300), (900, 560, 1500), tint=WARM)
S(56, 0, board("MA", L(55), E(56)), (900, 560, 1300), (800, 560, 1100), tint=WARM)
S(57, 0, board("MAY", L(55), E(57)), (1300, 720, 1500), (1500, 760, 1200), tint=WARM)
S(58, 0, board("MAYA", L(55), E(58)), (1200, 640, 2200), (900, 560, 1500), tint=WARM)
S(59, 0, parlor(eyes={k: "wide" for k in ("maya", "teo", "jun")}, maya_pose="scared"), WIDE, (1200, 700, 2100), tint=WARM)
S(60, 0, bg_close(), CLOSE(), (1200, 620, 950), [P_(RUTH, 1200, 640, 1.0, "open", "closed", (0, 0), "worried", ph=3.1)], WARM)
S(61, 0, bg_close(), (1200, 640, 1000), (1200, 620, 820), [P_(RUTH, 1200, 640, 1.0, "open", "closed", (0, 0), "worried", who="ruth", ph=3.1)], WARM)
S(62, 0, parlor(who=("teo", "ruth", "jun"), eyes={"teo": "wide", "jun": "wide"}, pre=[lambda lay, t: P_(MAYA, 250, lerp(640, 520, ease(min(1, max(0, (t - L(62) + 0.2) / 0.6)))), 0.55, "wide", "gasp", (0.5, 0), "worried", ph=2.2)(lay, t, 0)]), (700, 700, 1600), (600, 700, 1300), [], WARM, [SHK(10, 0.4)])
S(63, 0, bg_close(), CLOSE(), (1200, 620, 1000), [P_(MAYA, 1200, 640, 1.0, "wide", "open", (0.4, 0), "worried", who="maya", ph=2.2)], WARM)
S(64, 0, parlor(who=("teo", "ruth", "jun"), eyes={"teo": "wide"}, looks={"teo": (1, 0)}), (1000, 680, 1500), (1200, 680, 1300), tint=WARM)
S(65, 0, bg_close(), CLOSE(), (1200, 640, 1000), [P_(MAYA, 1200, 640, 1.0, "down", "closed", (0, 1), "worried", pose="phone", ph=2.2)], WARM)
S(66, 0, phone_footage(), WIDE, (1200, 690, 2100), tint=COLD)
S(67, 0, phone_footage(), (1200, 690, 2100), (1200, 690, 1900), tint=COLD)
S(68, 0, phone_footage(), (900, 690, 1500), (1500, 690, 1500), tint=COLD)
S(69, 0, phone_footage(guest_a=1.0), (1200, 690, 2100), (1450, 640, 1300), tint=COLD, fx=[FLASH(0.0, 120)], at=SC_PHONE[0])
S(70, 0, phone_footage(guest_a=1.0), (1470, 600, 1100), (1470, 590, 900), tint=COLD)
S(71, 0, phone_footage(guest_a=1.0), (1470, 580, 700), (1470, 580, 560), tint=COLD)
S(72, 0, phone_footage(guest_a=1.0), (1250, 1000, 1000), (1200, 1020, 820), tint=COLD)
S(73, 0, parlor(who=("teo", "ruth", "jun"), card=""), (1400, 640, 1200), (1400, 660, 1000), tint=WARM)
S(74, 0, parlor(who=("teo", "ruth", "jun")), (1400, 860, 700), (1400, 860, 560), tint=WARM, fx=[DARK(lambda u: 0.75 + 0.25 * ease(u))])
S(75, 0, bg_close(), CLOSE(), (1200, 620, 1000), [P_(RUTH, 1200, 640, 1.0, "open", "closed", (0, 0), "worried", who="ruth", ph=3.1)], WARM)
S(76, 0, bg_close(), (1200, 640, 1000), (1200, 640, 900), [P_(RUTH, 1200, 640, 1.0, "half", "closed", (0, 0.3), "worried", ph=3.1)], WARM)
# --- act 4: confession (sepia flashbacks)
S(77, 0, flashback(), WIDE, (1200, 680, 2000), tint=SEP, fx=[sepia_fx])
S(78, 0, flashback(), (1200, 660, 1700), (1250, 640, 1400), tint=SEP, fx=[sepia_fx])
S(79, 0, flashback(1), (1200, 700, 2000), (1300, 680, 1800), [G_(1200, 560, 0.5, "slide", lambda u: 0.25 + 0.35 * ease(u))], SEP, [sepia_fx])
S(80, 0, nursery(candle=True, maya=P_(LENA, 1500, 640, 0.75, "wide", "gasp", (0, 0), "worried", ph=1.1)), WIDE, (1300, 640, 2000), tint=SEP, fx=[sepia_fx])
S(81, 0, nursery(candle=True), (1650, 440, 1100), (1730, 430, 900), tint=SEP, fx=[sepia_fx])
S(82, 0, static(HOUSE, None), (960, 680, 1700), (1400, 700, 2200), tint=SEP, fx=[sepia_fx])
S(83, 0, bg_close(), CLOSE(), (1200, 630, 1000), [P_(RUTH, 1200, 640, 1.0, "down", "closed", (0, 1), "worried", who="ruth", ph=3.1)], WARM)
S(84, 0, bg_close(), CLOSE(), (1200, 640, 950), [P_(MAYA, 1200, 640, 1.0, "open", "closed", (0, 0), "worried", ph=2.2, blink=False)], WARM)
S(85, 0, bg_close(), (1200, 640, 950), (1200, 630, 820), [P_(MAYA, 1200, 640, 1.0, "down", "closed", (0, 1), "worried", ph=2.2)], WARM)
S(86, 0, bg_close(), (1200, 640, 950), (1200, 630, 900), [P_(MAYA, 1200, 640, 1.0, "wide", "closed", (0, 0), "angry", who="maya", ph=2.2)], WARM)
S(87, 0, bg_close(), (1200, 640, 900), (1200, 640, 800), [P_(MAYA, 1200, 640, 1.0, "half", "closed", (0, 0.5), "worried", ph=2.2)], WARM)
# --- act 5: the candles die
S(88, 0, parlor(), (560, 830, 700), (560, 830, 600), tint=WARM)
S(89, 0, parlor(), (900, 760, 1400), (1300, 760, 1400), tint=WARM)
S(90, 0, parlor(), WIDE, (1200, 700, 2000), tint=COLD)
S(91, 0, parlor(), (1400, 940, 800), (1400, 960, 600), tint=WARM)
S(92, 0, parlor(), (1840, 830, 700), (1840, 830, 600), tint=WARM)
S(93, 0, parlor(guest=lambda t: 0.18), (1400, 640, 1200), (1400, 640, 1000), tint=COLD, fx=[SHK(3)])
S(94, 0, bg_close(dark=True), CLOSE(), (1200, 640, 950), [P_(MAYA, 1200, 640, 1.0, "wide", "closed", (0.6, 0), "worried", pose="flash", ph=2.2)], COLD, [FL(1500, 560, 520, 0.35)])
S(95, 0, parlor(who=("ruth", "jun"), dark=True), (660, 640, 1200), (660, 640, 1000), tint=COLD, fx=[FL(960, 520, 500, 0.25)])
S(96, 0, parlor(who=("ruth", "jun"), dark=True), (700, 760, 900), (640, 760, 750), tint=COLD, fx=[FL(960, 600, 500, 0.25)])
S(97, 0, bg_close(dark=True), CLOSE(), (1200, 620, 950), [P_(MAYA, 1200, 640, 1.0, "wide", "open", (-0.6, 0), "worried", pose="flash", who="maya", ph=2.2)], COLD, [FL(900, 520, 600, 0.35), SHK(4)])
S(98, 0, bg_close(dark=True), CLOSE(), (1200, 640, 1000), [P_(JUN, 1200, 650, 0.9, "half", "closed", (0, 0), ph=0.9)], COLD, [FL(1100, 520, 600, 0.35)])
S(99, 0, bg_close(dark=True), (1200, 640, 1000), (1200, 630, 850), [P_(JUN, 1200, 650, 0.9, "open", "closed", (0.4, 0), "worried", who="jun", ph=0.9)], COLD, [FL(1100, 520, 600, 0.35)])
S(100, 0, bg_close(dark=True), CLOSE(), (1200, 640, 950), [P_(MAYA, 1200, 640, 1.0, "open", "closed", (0.6, 0), "worried", pose="flash", who="maya", ph=2.2)], COLD, [FL(1500, 560, 520, 0.35)])
S(101, 0, bg_close(dark=True), CLOSE(), (1200, 640, 950), [P_(JUN, 1200, 650, 0.9, "half", "smile", (0, 0), ph=0.9)], COLD, [FL(1100, 520, 600, 0.35)])
S(102, 0, bg_close(dark=True), (1200, 640, 950), (1200, 630, 800), [P_(JUN, 1200, 650, 0.9, "half", "smile", (0, 0), who="jun", ph=0.9)], COLD, [FL(1100, 520, 600, 0.35)])
S(103, 0, bg_close(dark=True), (1200, 630, 850), (1200, 620, 700), [P_(JUN, 1200, 650, 0.9, "down", "closed", (0, 1), who="jun", ph=0.9, alpha=lambda u: 1 - 0.7 * ease(max(0, u - 0.5) * 2))], COLD, [FL(1100, 520, 600, 0.35)])
S(104, 0, parlor(who=(), dark=True, guest=lambda t: 0.5), (1200, 760, 1300), (1200, 760, 1000), tint=COLD, fx=[DARK(lambda u: 1 - 0.8 * ease(u))])
# --- the hallway + nursery
S(105, 0, hallway(), (1200, 700, 2400), (1200, 700, 1800), [F_(MAYA, 1200, lambda u: 900 - 2040 * lerp(0.2, 0.4, u), lambda u: lerp(0.2, 0.4, u), "wide", "open", (0, 0), "worried", walk=WALK(1.6), ph=2.2)], COLD, [FL(lambda u, t: 960 + 160 * math.sin(t * 2.3), lambda u, t: 560 + 120 * u, 640, 0.3), SHK(6)])
S(106, 0, hallway(), (900, 640, 1700), (1500, 640, 1700), tint=COLD, fx=[FL(lambda u, t: 700 + 600 * u, 500, 480, 0.18)])
S(107, 0, hallway(), (600, 400, 1100), (1500, 420, 1100), tint=COLD, fx=[FL(lambda u, t: 500 + 900 * u, 400, 420, 0.2)])
S(108, 0, hallway(melted=True), (1050, 400, 900), (1050, 420, 700), tint=COLD, fx=[FL(960, 420, 420, 0.2)])
S(109, 0, hallway(melted=True), (1500, 420, 800), (1940, 440, 700), tint=COLD, fx=[FL(960, 440, 420, 0.2)])
S(110, 0, hallway(melted=True), WIDE, (1200, 640, 2000), [F_(MAYA, 1300, 1300 - 2040 * 0.4, 0.4, "wide", "closed", (-1, -0.5), "worried", pose="flash", ph=2.2)], COLD, [FL(1200, 520, 600, 0.15)])
S(111, 0, hallway(guest_a=0.35), (1200, 640, 1600), (1200, 600, 1100), tint=COLD, fx=[FL(1100, 520, 520, 0.12), SHK(2)])
S(112, 0, hallway(), (1200, 760, 2000), (1200, 700, 1700), [F_(MAYA, lambda u: lerp(900, 1500, u), lambda u: 1320 - 2040 * 0.4, 0.4, "wide", "open", (1, 0), "worried", walk=WALK(2.2), ph=2.2)], COLD, [FL(lambda u, t: 700 + 500 * u, 600, 640, 0.3), SHK(7)])
S(113, 0, bg_close(HALL, dark=True), CLOSE(), (1200, 630, 950), [P_(MAYA, 1200, 640, 1.0, "wide", "open", (0.6, -0.4), "worried", pose="flash", ph=2.2)], COLD, [FL(1400, 520, 560, 0.3)])
S(114, 0, bg_close(HALL, dark=True), (1200, 640, 950), (1200, 630, 820), [P_(MAYA, 1200, 640, 1.0, "half", "closed", (0, -0.6), "worried", pose="flash", ph=2.2)], COLD, [FL(1400, 520, 560, 0.3)])
S(115, 0, nursery(), (1200, 700, 2400), (1200, 700, 2100), [F_(MAYA, lambda u: lerp(500, 900, ease(min(1, u / 0.7))), 1290 - 2040 * 0.42, 0.42, "wide", "closed", (0.6, 0), "worried", walk=WALK(0.8, 0.7), ph=2.2)], COLD)
S(116, 0, nursery(), (800, 780, 1300), (800, 760, 1000), tint=COLD)
S(116, 0.55, nursery(), (870, 900, 600), (900, 910, 480), tint=COLD)
S(117, 0, nursery(), (1730, 560, 800), (1730, 580, 600), tint=WARM)
S(118, 0, nursery(maya=P_(MAYA, 1100, 640, 0.9, "open", "closed", (0.3, 0.4), "worried", ph=2.2)), (1100, 640, 1300), (1100, 630, 1000), tint=COLD)
S(119, 0, nursery(maya=P_(MAYA, 1100, 640, 0.9, "wide", "closed", (-1, 0), "worried", ph=2.2)), (1100, 640, 1100), (1100, 630, 1000), tint=COLD, fx=[SHK(3)])
S(120, 0, nursery(guest=G_(400, 380, 0.8, "slide", 1.0)), (700, 600, 1700), (500, 520, 1300), tint=COLD)
S(121, 0, nursery(guest=G_(400, 380, 0.8, "slide", 1.0)), (420, 400, 1200), (420, 520, 1000), tint=COLD)
S(122, 0, nursery(guest=G_(400, 380, 0.8, "slide", 1.0)), (400, 400, 900), (400, 380, 700), tint=COLD)
S(123, 0, nursery(guest=G_(400, 380, 0.8, "maya", 1.0)), (400, 380, 700), (400, 380, 600), tint=COLD)
def big(t):
    u = (t - SC_BIG[0]) / (SC_BIG[1] - SC_BIG[0]); lay = (NURSERY * 0.3).astype(np.uint8)
    sc = lerp(0.9, 2.0, ease(min(1, u * 3.2)))
    G_(1200, 560 + 200 * (1 - min(1, u * 3.2)), sc, "scream", 1.0)(lay, t, 0)
    return lay
big.atm = None
S(123, 0, big, WIDE, WIDE, tint=COLD, fx=[SHK(36, 1.2), FLASH(0.0, 210), CHROMA(16), DARK(lambda u: 1.0 if u < 0.88 else (1 - u) / 0.12)], at=SC_BIG[0])
S(124, 0, nursery(maya=P_(MAYA, 1300, 640, 0.9, "wide", "gasp", (-1, 0), "worried", pose="flash", ph=2.2)), (1300, 640, 1200), (1300, 630, 1050), tint=WARM, fx=[FL(1700, 380, 520, 0.3)])
S(125, 0, nursery(candle=False, guest=G_(400, 380, 0.8, "slide", 1.0, lean=6)), (500, 520, 1300), (520, 520, 1150), tint=WARM, fx=[FL(1400, 500, 600, 0.25)])
S(126, 0, nursery(candle=False, guest=G_(400, 380, 0.8, "slide", 1.0, lean=10, eyes=0.5)), (420, 420, 1000), (420, 420, 850), tint=WARM, fx=[FL(1300, 500, 620, 0.25)])
S(127, 0, hallway(guest_a=0.8), (1200, 680, 2200), (1250, 680, 1800), [F_(MAYA, 1450, lambda u: 1300 - 2040 * lerp(0.3, 0.42, u), lambda u: lerp(0.3, 0.42, u), "wide", "closed", (-1, 0), "worried", walk=WALK(0.7), pose="flash", ph=2.2)], WARM, [FL(1450, 560, 560, 0.2)])
S(128, 0, parlor(who=("ruth",), dark=True, empty_chair=True, lit=0), WIDE, (1200, 700, 2000), tint=WARM, fx=[FL(400, 540, 600, 0.25)])
S(129, 0, parlor(who=("ruth",), dark=True, lit=0), (1010, 600, 1100), (1010, 600, 900), tint=WARM, fx=[FL(900, 500, 640, 0.3)])
S(130, 0, bg_close(dark=True), CLOSE(), (1200, 620, 950), [P_(RUTH, 1200, 640, 1.0, "half", "smile", (0, 0), "worried", who="ruth", ph=3.1)], WARM, [FL(800, 480, 640, 0.3)])
S(131, 0, bg_close(dark=True), CLOSE(), (1200, 640, 950), [P_(MAYA, 1200, 640, 1.0, "open", "closed", (0.6, 0), "angry", pose="flash", who="maya", ph=2.2)], WARM, [FL(1500, 560, 520, 0.35)])
S(132, 0, parlor(who=(), dark=True, lit=0), (1200, 220, 900), (1200, 210, 700), tint=WARM, fx=[FL(960, 400, 560, 0.25)])
S(133, 0, bg_close(dark=True), CLOSE(), (1200, 630, 1000), [P_(RUTH, 1200, 640, 1.0, "open", "closed", (0, -0.4), "neutral", who="ruth", ph=3.1)], WARM, [FL(800, 480, 640, 0.3)])
S(134, 0, flashback(2), (1200, 680, 1800), (1250, 660, 1500), [G_(1200, 560, 0.5, "slide", 0.5)], SEP, [sepia_fx])
S(135, 0, bg_close(dark=True), (1200, 640, 950), (1200, 620, 800), [P_(RUTH, 1200, 640, 1.0, "open", "closed", (0, 0), "angry", who="ruth", ph=3.1)], WARM, [FL(800, 480, 640, 0.3)])
S(136, 0, bg_close(dark=True), CLOSE(), (1200, 640, 950), [P_(MAYA, 1200, 640, 1.0, "half", "closed", (0.3, 0.4), "raised", pose="flash", ph=2.2)], WARM, [FL(1500, 560, 520, 0.35)])
S(137, 0, parlor(who=("ruth",), dark=True, lit=0), (1000, 900, 1400), (1000, 920, 1100), tint=WARM, fx=[FL(960, 600, 560, 0.25)])
S(138, 0, parlor(who=("ruth",), dark=True, lit=0), (1000, 960, 900), (1050, 960, 750), tint=WARM, fx=[FL(960, 600, 520, 0.25)])
S(139, 0, parlor(who=("ruth",), dark=True, lit=0), (1010, 980, 700), (1010, 980, 560), tint=WARM, fx=[FL(960, 540, 520, 0.3)])
S(140, 0, parlor(who=("ruth",), dark=True, lit=0), (1010, 980, 600), (1010, 980, 520), tint=WARM, fx=[FL(960, 540, 520, 0.3)])
CARD_RUTH = A.chair_sprite("RUTH")
def ruth_card(lay, t, u):
    X.put_actor(lay, CARD_RUTH, 1010 - 340 * 0.5, 560, 0.5, (1, 1, 0, 0), shadow=0.2); return lay
S(141, 0, parlor(who=(), dark=True, lit=0), (1010, 900, 700), (1010, 880, 560), [ruth_card], WARM, [FL(960, 540, 560, 0.3)])
S(142, 0, bg_close(dark=True), CLOSE(), (1200, 630, 950), [P_(MAYA, 1200, 640, 1.0, "wide", "closed", (0, 0), "worried", pose="flash", ph=2.2)], WARM, [FL(1500, 560, 520, 0.35)])
S(143, 0, bg_close(dark=True), (1200, 640, 950), (1200, 620, 820), [P_(RUTH, 1200, 640, 1.0, "half", "smile", (0.4, 0), "neutral", ph=3.1)], WARM, [FL(800, 480, 640, 0.3)])
CHAIR_SPR = A.chair_sprite(None)
def CHAIR_UP(lay, t, u):
    """the empty chair held over her head (seat-rail in her raised hands)"""
    hx, hy, sc = lerp(1700, 1500, u), lerp(700, 640, ease(u)), 0.62
    X.put_actor(lay, CHAIR_SPR, hx - 340 * 0.42, hy - 300 * sc - 760 * 0.42, 0.42, (1, 1, 0, -8 + 4 * math.sin(t * 6)), shadow=0.3)
    P_(MAYA, hx, hy, sc, "wide", "gasp", (-1, 0), "angry", pose="lift", ph=2.2)  # (hands are drawn on top below)
    return lay
CHAIR_UP.person = True
S(144, 0, parlor(who=("ruth",), dark=True, lit=0, empty_chair=False), (1300, 600, 1700), (1200, 560, 1500), [P_(MAYA, lambda u: lerp(1700, 1500, u), lambda u: lerp(700, 640, ease(u)), 0.62, "wide", "gasp", (-1, 0), "angry", pose="lift", ph=2.2), CHAIR_UP], WARM, [FL(1200, 540, 700, 0.28), SHK(14, 1.0)])
S(145, 0, parlor(who=("ruth",), dark=True, lit=0, empty_chair=False), (770, 400, 900), (770, 420, 800), tint=WARM, fx=[SHK(16, 0.6), FLASH(0.05, 120), FL(900, 500, 640, 0.3)])
S(146, 0, parlor(who=("ruth",), dark=True, lit=0, empty_chair=False, guest=lambda t: 1.0, guest_face="scream"), (1400, 520, 1400), (1400, 500, 1000), tint=WARM, fx=[SHK(22, 1.0), CHROMA(10), FL(1200, 500, 700, 0.3)], at=SC_SCREAM[0])
S(147, 0, parlor(who=("ruth",), dark=True, lit=0, empty_chair=False, guest=lambda t: 1.0, guest_face="scream"), WIDE, (1300, 640, 2000), tint=WARM, fx=[SHK(6), FL(1200, 520, 700, 0.25)])
S(148, 0, parlor(who=("ruth",), dark=True, lit=0, empty_chair=False, guest=lambda t: 1.0), (1010, 640, 1300), (1100, 620, 1100), tint=WARM, fx=[FL(1100, 520, 700, 0.25)])
S(149, 0, bg_close(dark=True), CLOSE(), (1200, 620, 950), [P_(RUTH, 1200, 640, 1.0, "wide", "open", (0, 0), "worried", pose="scared", who="ruth", ph=3.1)], WARM, [FL(800, 480, 640, 0.3), SHK(4)])
T150 = (L(150) - 0.2, L(151) - 0.2)
def _emb_u(t): return min(1.0, max(0.0, (t - T150[0]) / (T150[1] - T150[0])))
EMB_SC = 0.62
def _emb_geom(t):
    """the Guest rises up right behind Ruth (head above-right of hers), then its forearms slide over her shoulders"""
    u = _emb_u(t); e = ease(min(1, u / 0.3))
    gx = lerp(1350, 1100, e); gy = lerp(520, 470, e)
    r = round(ease(min(1, max(0, (u - 0.3) / 0.35))) * 10) / 10
    return gx, gy + 4 * math.sin(t * 1.1), r
def _emb_put(lay, spr, t):
    gx, gy, r = _emb_geom(t); X.put_actor(lay, spr, gx - 500 * EMB_SC, gy - 330 * EMB_SC, EMB_SC, (1, 1, 0, 0), 1.0, shadow=0.3)
def embrace_body(lay, t):
    gx, gy, r = _emb_geom(t)
    _emb_put(lay, A.guest("slide", 1.0, 0, "all", 1.0), t); A.wick_flames(lay, gx - 500 * EMB_SC, gy - 330 * EMB_SC, EMB_SC, t)
    if gx < 1130: _emb_put(lay, A.guest("slide", 1.0, 0, "upper", 1.0), t)
def embrace_arms(lay, t):
    gx, gy, r = _emb_geom(t)
    if gx < 1130: _emb_put(lay, A.guest("slide", 1.0, 0, "fore", r), t)
S(150, 0, parlor(who=("ruth",), dark=True, lit=0, empty_chair=False, eyes={"ruth": "wide"}, mouths={"ruth": "gasp"}, behind=[embrace_body], pre=[embrace_arms]), (1150, 620, 1500), (1100, 600, 1200), [], WARM, [FL(1200, 540, 600, 0.22)])
S(151, 0, parlor(who=(), dark=True, lit=0, empty_chair=False), (1100, 600, 1200), (1100, 600, 1100), tint=WARM, fx=[DARK(lambda u: max(0.0, 1 - u * 2.5))])
# --- epilogue: morning
S(152, 0, static(HOUSE_M, None), WIDE, (1100, 760, 1900), [F_(PRICE, lambda u: lerp(1700, 1250, ease(min(1, u / 0.7))), 1290 - 2040 * 0.26, 0.26, "open", "closed", (-1, 0), walk=WALK(0.8, 0.7), ph=1.4), F_(MAYA, 980, 1290 - 2040 * 0.25, 0.25, "down", "closed", (0, 1), "worried", pose="flash", ph=2.2)], MORN, [DARK(lambda u: min(1, u * 2.5))])
S(153, 0, static(DOOR), (1200, 640, 1800), (1200, 640, 1600), [F_(PRICE, 800, 1250 - 2040 * 0.42, 0.42, "open", "closed", (1, 0), ph=1.4), F_(MAYA, 1600, 1250 - 2040 * 0.42, 0.42, "down", "closed", (-1, 0.4), "worried", ph=2.2)], MORN)
S(154, 0, bg_close(DOOR), CLOSE(), (1200, 630, 1000), [P_(PRICE, 1200, 640, 1.0, "half", "closed", (0.3, 0), "worried", ph=1.4)], MORN)
S(155, 0, parlor(who=(), lit=0), WIDE, (1200, 700, 2000), tint=MORN, fx=[DARK(0.85)])
S(156, 0, bg_close(DOOR), CLOSE(), (1200, 630, 950), [P_(MAYA, 1200, 640, 1.0, "wide", "closed", (0, 0), "worried", ph=2.2)], MORN)
S(157, 0, parlor(who=(), lit=0), (1200, 900, 1500), (1200, 880, 1300), tint=MORN, fx=[DARK(0.85)])
S(158, 0, parlor(who=(), lit=0), (770, 500, 1300), (900, 600, 1700), tint=MORN, fx=[DARK(0.85)])
S(159, 0, static(STUDIO), (900, 700, 1300), (900, 720, 1000), tint=COLD, fx=[DARK(0.8)])
S(160, 0, kitchen(), WIDE, (1500, 760, 1900), [P_(MAYA, 1180, 640, 0.7, "down", "closed", (0, 1), "worried", ph=2.2)], COLD)
S(161, 0, phone_footage(guest_a=0.0, only_two=True), WIDE, (1200, 690, 2000), tint=COLD)
S(162, 0, phone_footage(guest_a=0.0, only_two=True), (900, 690, 1500), (1500, 690, 1500), tint=COLD)
S(163, 0, phone_footage(guest_a=1.0, only_two=True), (1300, 690, 1600), (1450, 640, 1100), tint=COLD)
S(164, 0, static(KITCHEN1, None), WIDE, (1300, 700, 2100), [F_(MAYA, lambda u: lerp(700, 980, ease(min(1, u / 0.5))), 1320 - 2040 * 0.44, 0.44, "wide", "closed", (1, 0), "worried", walk=WALK(0.8, 0.5), ph=2.2)], COLD, [DARK(lambda u: min(1, 0.3 + u * 2))])
S(165, 0, static(KITCHEN1, None), (1500, 800, 1500), (1500, 800, 1300), tint=COLD)
S(166, 0, kitchen(two=True), (1500, 800, 1500), (1700, 800, 1400), tint=COLD, fx=[SHK(3, 0.3)])
S(167, 0, kitchen(two=True), (2040, 800, 900), (2040, 900, 700), tint=COLD)
S(168, 0, kitchen(two=True), (2040, 1040, 600), (2040, 1040, 500), tint=COLD)
def letters_kitchen(t):
    u = (t - L(169)) / (E(170) - L(169)); n = min(4, int(u * 5)); return KITCHEN2[["", "M", "MA", "MAY", "MAYA"][n]].copy()
letters_kitchen.atm = None
S(169, 0, letters_kitchen, (2040, 1040, 560), (2040, 1040, 460), tint=COLD)
S(170, 0, letters_kitchen, (2040, 1040, 460), (2040, 1040, 420), tint=COLD, fx=[DARK(lambda u: 1 - 0.6 * ease(max(0, u - 0.6) / 0.4))])

SHOTS.sort(key=lambda s: s[0]); STARTS = [s[0] for s in SHOTS]
MAXSEG = 6.0

def candle_light(fr, t, strength):
    fl = 1 + 0.08 * math.sin(t * 9) + 0.05 * math.sin(t * 23)
    h, w = fr.shape[:2]; yy, xx = np.mgrid[0:h // 4, 0:w // 4].astype(np.float32)
    m = np.exp(-(((xx - w / 8) / (w / 4 * 0.5 * fl)) ** 2 + ((yy - h / 4 * 0.62) / (h / 4 * 0.7 * fl)) ** 2))
    m = cv2.resize(m.astype(np.float32), (w, h))[..., None]
    return np.clip(fr.astype(np.float32) * (0.5 + 0.6 * m * strength) + m * np.array([40, 22, 4], np.float32) * strength, 0, 255).astype(np.uint8)

def render(t):
    if t < OFF: return K.finish(A.title_card(t), t)
    if t >= END0: return K.finish(K.end_card(t - END0, ("Would you have sat down?", "Tell me in the comments.")), t)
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
    if getattr(layer, "candle", False) and lit_count(t) > 0: fr = candle_light(fr, t, 0.35 + 0.22 * lit_count(t))
    atm = getattr(layer, "atm", None)
    if atm == "dust": fr = X.dust(fr, t)
    for f in fx: fr = f(fr, t, u)
    fr = X.film(fr); fr = X.moody(fr, dark=0.42); fr = X.bloom(fr)
    if t - t0 < 0.2 and k > 0: fr = fade(fr, 0.35 + 0.65 * (t - t0) / 0.2)
    if END0 - 0.6 < t: fr = fade(fr, (END0 - t) / 0.6)
    show = not any(a_ <= t < b_ for a_, b_ in NO_SUBS)
    return K.finish(fr, t, SUBS if show else None)

def scenes():
    out, a = [], 0.0
    for s in [OFF] + [x for x in STARTS if x > OFF + 1]:
        if s - a >= 40: out.append((a, s)); a = s
    out.append((a, END0)); out.append((END0, DUR)); return out

def audio():
    from mix import Mix
    m = Mix(DUR, 21); t = m.t
    m.drone(42, 0.38, gaps=[(0, OFF, 0.5), (SC_BIG[0], SC_BIG[1], 1.5), (L(152), L(159), 0.4), (END0, DUR, 0.5)])
    m.add(m.bp(m.noise(), 200, 900) * m.env(OFF, L(3), 1, 1), 0.04)
    m.wind(L(15) - 0.3, L(19), 0.25); m.wind(L(152), L(155), 0.18)
    m.ticks(L(24), L(145), 1.0, 0.16)                                     # the grandfather clock (stops when smashed)
    m.ticks(L(157), L(159), 1.0, 0.16)                                    # ...and ticking again later
    m.add(m.bp(m.noise(), 400, 1200) * m.env(L(39), L(104), 0.5, 0.3), 0.018)   # candle hiss
    m.knock(L(18) - 0.6, 1, 0, 0.1); m.creak(L(18), 1.4, 0.3)             # door opens by itself
    m.knock(L(42) + 0.8, 3, 0.45, 0.55)                                   # three knocks under the floor
    m.whoosh(L(43), 0.8, 0.25)
    for i, s in enumerate(np.arange(L(54), E(58), 0.62)): m.knock(s, 1, 0, 0.12)   # planchette scraping letter to letter
    m.whisper_tex(L(53), E(58), 0.16); m.heartbeat(L(59), L(63), 0.45)
    m.thud(L(62) + 0.3, 0.7, 70)                                           # her chair falls over
    m.scare(SC_PHONE[0], "reverse_swell", 0.55); m.scare(SC_PHONE[0] + 0.05, "choir", 0.35)
    m.scare(L(74), "silence_click", 0.5)
    for s in (L(88) + 1.0, L(92) + 0.5, L(104) + 0.5): m.whoosh(s, 0.35, 0.35); m.crackles(s, s + 0.3, 3, 0.08)   # candles dying
    m.crackles(L(91), L(94), 8, 0.08)                                      # wax dripping
    m.creak(L(93) + 0.8, 1.6, 0.4)
    m.scare(L(104) + 0.5, "sub_drop", 0.6)
    m.stair_steps(L(105), L(107), 0.34, 0.4); m.stair_steps(L(112), L(112) + 2.2, 0.24, 0.5)   # running boards, then the stairs two at a time
    m.scare(L(111) + 0.2, "chair_drag", 0.6)
    m.creak(L(119) + 0.2, 1.2, 0.35); m.heartbeat(L(119), SC_BIG[0], 0.55); m.whisper_tex(L(120), SC_BIG[0], 0.2)
    m.crackles(L(120), SC_BIG[0], 20, 0.06)
    m.scare(SC_BIG[0], "wax_groan", 0.85); m.scare(SC_BIG[0], "flame_whoomp", 0.7); m.scare(SC_BIG[0] - 0.05, "breath_rush", 0.3)
    m.drip_steps(L(127) + 0.6, L(128) + 1, 0.95, 0.5); m.stair_steps(L(127), L(127) + 3.5, 0.7, 0.25)   # her backing steps + its dripping ones
    m.scare(L(141) + 0.2, "violin_stab", 0.35)
    m.thud(L(145), 1.0, 45); m.crackles(L(145), L(145) + 0.6, 10, 0.4); m.knock(L(145) + 0.1, 2, 0.08, 0.6)   # chair smashes the clock
    m.scare(SC_SCREAM[0], "steam_collapse", 0.75)
    m.add(m.bp(m.noise(), 2000, 8000) * m.env(L(147), L(149), 0.2, 0.4), 0.06)
    m.scare(E(151) - 0.4, "piano_cluster", 0.5)
    m.ding(L(152) + 1.0, 0.06)
    m.scare(L(166) + 0.3, "creak_slam", 0.0)                                # (placeholder: silent)
    m.heartbeat(L(166), L(169), 0.4); m.add(m.bp(m.noise(), 3000, 8000) * m.env(L(169), E(170), 0.1, 0.1) * (np.sin(2 * np.pi * 3 * t) > 0.6), 0.05)   # pen scratching
    m.scare(E(170) - 0.2, "bell_toll", 0.55)
    vo = np.load("long2vo/vo.npy"); vo = np.concatenate([np.zeros(int(OFF * 48000), np.float32), vo]); np.save("long2vo/vo_off.npy", vo)
    m.write("long2vo/vo_off.npy", "long2_audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        ts = [min(SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END0, s[0] + 1.3) - 0.05 for i, s in enumerate(SHOTS)]
        for a in range(0, len(ts), 40): K.contact(render, ts[a:a + 40], f"sheet_{a // 40}.jpg")
        print(len(SHOTS), "shots", DUR)
    elif sys.argv[1] == "stills": K.contact(render, [float(x) for x in sys.argv[2:]], "stills.jpg")
    elif sys.argv[1] == "audio": audio()
    else:
        print("scenes", scenes(), flush=True)
        K.encode_par(render, scenes(), "long2work", "/home/claude/long002-the-empty-chair.mp4", "long2_audio.wav", jobs=2)
