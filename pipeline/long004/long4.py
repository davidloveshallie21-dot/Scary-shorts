"""Long #4: THE LAST LOAD (CANDLEGRIM · TALE #004, official realtoon style, landscape).
usage: python3 long4.py sheet [a b] | stills t.. | test a b | audio | video"""
import sys, os, math, json, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R
import long4art as A
import lowbody as LB
from long4art import SW, SH, LOU, BENNY, BENNY_COAT, WENDELL, KASIA

OFF = 0.6
LINES = json.load(open("long4_lines.json"))
TL, SUBS = K.build_subs("long4vo/timeline.json", offset=OFF)
LN = TL["lines"]; NL = len(LN)
VOICE = [l[4] for l in LINES]
def L(i): return LN[i]["start"] + OFF
def E(i): return LN[i]["end"] + OFF
SPEECH = X.Speech(np.load("long4vo/vo.npy"), offset=OFF)
STARTS_V = [(L(i), E(i), VOICE[i]) for i in range(NL)]
def speaking(who, t):
    for a, b, v in STARTS_V:
        if a <= t < b: return v == who
    return False

# ---- key times
TITLE = (E(6) + 0.25, L(7) - 0.2)                      # title card in the pause after the hook
SC_EARLY = E(58) + 0.35                                  # coat rack in the truck (hanger_swarm)
SC_FAKE = E(102) + 0.4                                   # dolly rolls (dolly_squeal)
SC_OPEN = E(126) + 0.15                                  # wardrobe door opens (wardrobe_creak)
SC_SLAM = E(134) + 0.5                                   # Kasia slams it (wardrobe_slam)
SC_ROLL = E(158) + 0.35                                  # truck roll door crashes (rolldoor_crash)
SC_BIG = E(235) + 0.25                                   # face in the door gap (hanger_burst)
SC_DRIFT = E(262) - 1.2                                  # Lou's wardrobe door drifts open (door_drift)
END0 = L(264) - 0.4; DUR = max(E(264) + 4.0, END0 + 20.0)
COMMENT = (L(263) - 0.2, END0)
SUB1 = (L(7) + 0.3, E(7) + 0.6)                          # subscribe pill after the hook
SUB2 = (L(91) - 0.2, L(91) + 6.5)                        # mid-video subscribe lower third (quiet beat, before the truck reveal)
NO_SUBS = [(SC_EARLY - 0.1, SC_EARLY + 1.6), (SC_OPEN, SC_OPEN + 2.6), (SC_ROLL - 0.05, SC_ROLL + 1.8), (SC_BIG - 0.05, SC_BIG + 2.5), TITLE, COMMENT]
GRIM_T = (L(68) + 0.8, L(68) + 2.1)

# ---------------------------------------------------------------- sets (built once)
ENR = lambda im, a=0.32: X.enrich_set(im, a)
EXT_A, EXT_N, EXT_L, EXT_D = ENR(A.build_exterior("arrive")), ENR(A.build_exterior("night")), ENR(A.build_exterior("locked")), ENR(A.build_exterior("dawn"))
TRK_Q, TRK_R, TRK_H = ENR(A.build_truck_int("quarter")), ENR(A.build_truck_int("room")), ENR(A.build_truck_int("half"))
CAB_BG, CAB_FG = A.build_cab()
FOY, FOY_P, FOY_O, FOY_PILE = ENR(A.build_foyer()), ENR(A.build_foyer("packed")), ENR(A.build_foyer("open")), ENR(A.build_foyer("piled"))
STAIRS = ENR(A.build_stairs())
for _i, _yr in enumerate((1931, 1952, 1974, 1998, 2019)):
    _x, _y, _w, _h = A.PHOTO_SLOTS[_i]; STAIRS[_y:_y + _h, _x:_x + _w] = cv2.resize(A.photo(_yr), (_w, _h), interpolation=cv2.INTER_AREA)
STAIRS_D = (STAIRS * 0.6).astype(np.uint8)
LAND, LAND_D = ENR(A.build_landing()), ENR(A.build_landing(True))
PARLOR, PARLOR_E = ENR(A.build_parlor()), ENR(A.build_parlor(True))
DIN, DIN_P = ENR(A.build_dining()), ENR(A.build_dining(True))
BED, UPH = ENR(A.build_bedroom()), ENR(A.build_upper_hall())
KIT_N, KIT_M = ENR(A.build_lou_kitchen()), ENR(A.build_lou_kitchen(True))
LLAND = ENR(A.build_lou_landing())
GRIM = A.grim_sprite("grim-peek-edge.png", 230, (0.5, 0.44, 0.42))

# ---------------------------------------------------------------- characters
WHO = {id(LOU): "lou", id(BENNY): "benny", id(BENNY_COAT): "benny", id(WENDELL): "wendell", id(KASIA): "kasia"}
PH = {id(LOU): 2.2, id(BENNY): 0.9, id(BENNY_COAT): 0.9, id(WENDELL): 1.7, id(KASIA): 3.1}
HGT = {id(LOU): 0.94, id(BENNY): 1.0, id(BENNY_COAT): 1.0, id(WENDELL): 1.07, id(KASIA): 0.95}   # Wendell tall, Lou + Kasia shorter
def person(lay, look, hx, hy, sc, t, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", who=None, ph=0.0, alpha=1.0, blink=True):
    e = X.blink_eyes(eyes, t, ph) if blink else eyes
    mo = mouth
    if who and speaking(who, t): mo = SPEECH.mouth(t, ("closed", "talk", "open"))
    spr = R.person(look, pose, e, mo, X.eye_darts(lk, t, ph, 0.15) if blink else lk, brows)
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph), alpha)
    return lay
def P_(look, hx, hy, sc, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", alpha=1.0, blink=True):
    who = WHO.get(id(look)); ph = PH.get(id(look), 0.5)
    def f(lay, t, u):
        g = lambda v: v(u) if callable(v) else v
        return person(lay, look, g(hx), g(hy), sc, t, g(eyes), g(mouth), g(lk), g(brows), g(pose), who, ph, g(alpha), blink)
    f.person = True; return f
LEGS = {id(LOU): LB.Legs((46, 50, 62), (40, 34, 30), "pants", shoe_kind="boot", belt=(30, 26, 24)), id(BENNY): LB.Legs((40, 44, 56), (230, 230, 226), "jeans", shoe_kind="sneaker"),
        id(BENNY_COAT): LB.Legs((40, 44, 56), (230, 230, 226), "jeans", shoe_kind="sneaker"), id(WENDELL): LB.Legs((92, 82, 66), (60, 44, 34), "pants", shoe_kind="boot", belt=(40, 30, 26)),
        id(KASIA): LB.Legs((40, 40, 50), (70, 54, 40), "jeans", shoe_kind="boot")}
def F_(look, x, feet, sc, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", walk=None, pose="idle"):
    """full-body actor standing with feet at (x, feet); sc is the base scale (heights differ per character)"""
    who = WHO.get(id(look)); ph = PH.get(id(look), 0.5); hk = HGT.get(id(look), 1.0)
    def f(lay, t, u):
        g = lambda v: v(u) if callable(v) else v
        xx, ff, s_ = g(x), g(feet), g(sc) * hk; e = X.blink_eyes(g(eyes), t, ph); mo = g(mouth)
        if who and speaking(who, t): mo = SPEECH.mouth(t, ("closed", "talk", "open"))
        phs = walk(u, t) if callable(walk) else walk
        if phs is not None: phs = round(phs / (2 * math.pi) * 16) * (2 * math.pi) / 16
        spr = LB.full_body(look, LEGS[id(look)], phs, e, mo, tuple(g(lk)), g(brows), g(pose))
        X.put_actor(lay, spr, xx - 500 * s_, ff - 2440 * s_, s_, X.breath(t, ph) if phs is None else (1, 1, 0, 0), 1.0, shadow=0.4)
        return lay
    f.person = True; return f
def WALK(rate=0.9, until=1.0): return lambda u, t: (t * 2 * math.pi * rate) if u < until else None
def mv(a, b, until=1.0): return lambda u: lerp(a, b, ease(min(1, u / until)))

def TEN(x, feet, sc, alpha=1.0, **kw):
    """the Tenant standing; feet anchored to the floor line (its shoes hang above it). It never moves on screen."""
    def f(lay, t, u):
        spr = A.tenant(**kw); X.put_actor(lay, spr, x - A.TW / 2 * sc, feet - A.TFLOOR * sc, sc, (1, 1, 0, 0), alpha, shadow=0.25)
        return lay
    f.person = True; return f
def WARD(state="closed", x=None, feet=None, sc=None, where="land", **kw):
    if where == "land": cx, fy, s_ = A.WARD_LAND
    else: cx, fy, s_ = A.WARD_STAIRS[0] + 360 * A.WARD_STAIRS[2], A.WARD_STAIRS[1], A.WARD_STAIRS[2]
    cx = x if x is not None else cx; fy = feet if feet is not None else fy; s_ = sc if sc is not None else s_
    def f(lay, t, u):
        X.put_actor(lay, A.wardrobe(state, **kw), cx - 360 * s_, fy - 1460 * s_, s_, shadow=0.35); return lay
    return f

def paste_rot(dst, spr, cx, cy, sc, ang, alpha=1.0):
    """sprite scaled + rotated about its own center, centered at (cx, cy)"""
    rgb, m = spr; h, w = m.shape; nw, nh = int(w * sc), int(h * sc)
    rgb = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_AREA); m = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA)
    D = int(math.hypot(nw, nh)) + 4; M = cv2.getRotationMatrix2D((nw / 2, nh / 2), ang, 1.0); M[0, 2] += (D - nw) / 2; M[1, 2] += (D - nh) / 2
    r2 = cv2.warpAffine(rgb, M, (D, D)); m2 = cv2.warpAffine(m, M, (D, D))
    A.paste_sprite(dst, (r2, m2), cx - D / 2, cy - D / 2, alpha)

# ---------------------------------------------------------------- layer builders
def scene(img, chars=(), atm=None, post=None):
    def f(t):
        lay = img.copy()
        for c in chars: c(lay, t, 0)
        if post: post(lay, t)
        return lay
    f.atm = atm; return f
def ext(kind="n", chars=(), rain=True):
    return scene({"a": EXT_A, "n": EXT_N, "l": EXT_L, "d": EXT_D}[kind], chars, "rain" if rain and kind != "d" else "drip" if kind == "d" else None)
def truck(state="q", chars=(), rack=None):
    base = {"q": TRK_Q, "r": TRK_R, "h": TRK_H}[state]
    def f(t):
        lay = base.copy()
        if rack is not None:
            pk = rack(t) if callable(rack) else rack
            X.put_actor(lay, A.coat_rack(pk), 1180 - 400 * 0.42, 870 - 2160 * 0.42, 0.42, shadow=0.3)
        for c in chars: c(lay, t, 0)
        return lay
    f.atm = "roof"; return f
def cab(chars=()):
    def f(t):
        lay = CAB_BG.copy()
        for c in chars: c(lay, t, 0)
        A.paste_sprite(lay, CAB_FG, 0, 0)
        return lay
    f.atm = "windshield"; return f
def foyer(v="p", chars=(), grim=False):
    base = {"p": FOY, "k": FOY_P, "o": FOY_O, "pile": FOY_PILE}[v]
    def f(t):
        lay = base.copy()
        if grim and GRIM_T[0] <= t < GRIM_T[1]: A.paste_sprite(lay, GRIM, 1756 - GRIM[1].shape[1], 600, 0.92)
        for c in chars: c(lay, t, 0)
        return lay
    f.atm = "rain_out" if v == "o" else None; return f
def stairs(ward="closed", chars=(), dark=False, wkw=None, post=None):
    base = STAIRS_D if dark else STAIRS
    def f(t):
        lay = base.copy()
        if ward: WARD(ward, where="stairs", **(wkw or {}))(lay, t, 0)
        for c in chars: c(lay, t, 0)
        if post: post(lay, t)
        return lay
    f.atm = None; return f
def landing(ward="closed", chars=(), dawn=False, wkw=None, front=()):
    def f(t):
        lay = (LAND_D if dawn else LAND).copy()
        if ward: WARD(ward, **(wkw or {}))(lay, t, 0)
        for c in chars: c(lay, t, 0)
        for c in front: c(lay, t, 0)
        return lay
    f.atm = None; return f
def bg_close(img, dark=False):
    base = (img * 0.55).astype(np.uint8) if dark else img
    b = X.dof(base, 800); f = lambda t: b.copy(); f.atm = None; return f
def static(img, atm=None):
    f = lambda t: img.copy(); f.atm = atm; return f
def louland(chars=(), state="closed", nails=False, fingers=0.0):
    def f(t):
        lay = LLAND.copy()
        WARD(state, nails=nails)(lay, t, 0)
        if callable(fingers) or fingers > 0:
            k = fingers(t) if callable(fingers) else fingers
            if k > 0:
                c = A.Canvas(SW, SH); A.wire_hand(c, (1205, 640), -95, 0.75 * k, 0.95, 0.5); r, m = c.done(); lay[:] = K.blend(lay, r, m * min(1, k * 2))
        for c in chars: c(lay, t, 0)
        return lay
    f.atm = None; return f

# ---- inserts
@functools.lru_cache(maxsize=12)
def _ph(year): return A.photo_insert(year)
def photo(year): f = lambda t: _ph(year).copy(); f.atm = None; return f
@functools.lru_cache(maxsize=12)
def _clip(n, c, k, pm=False): return A.clipboard(n, c, k, pm)
def clip(n=0, crossed=0, checks=4, pm=False): f = lambda t: _clip(n, crossed, checks, pm).copy(); f.atm = None; return f
@functools.lru_cache(maxsize=6)
def _jp(k): return A.journal_page(k)
def jpage(k): f = lambda t: _jp(k).copy(); f.atm = None; return f
@functools.lru_cache(maxsize=6)
def _env(p): return A.envelope_insert(p)
def env(p=False): f = lambda t: _env(p).copy(); f.atm = None; return f
THREAD = [("Rush job tonight. Empty the Hollis house on Coldwater Road before dawn. Triple your rate. Cash.", False), ("Take everything. Every room. Every closet.", False),
          ("Except the tall wardrobe on the landing. Do not move the wardrobe.", False), ("I don't do calls. The key is under the mat. Half the money is inside the door.", False),
          ("- The family", False)]
@functools.lru_cache(maxsize=24)
def _phone(msgs, typing, bgkey):
    bg = {"kit": X.dof((KIT_N * 0.5).astype(np.uint8), 700), "land": X.dof((LAND * 0.45).astype(np.uint8), 700), "stairs": X.dof((STAIRS_D * 0.7).astype(np.uint8), 700),
          "foyer": X.dof((FOY * 0.45).astype(np.uint8), 700), "lland": X.dof((LLAND * 0.5).astype(np.uint8), 700)}[bgkey]
    return A.phone_screen(list(msgs), typing, "Unknown", bg)
def phone(msgs, typing=False, bgkey="kit"):
    m = tuple(msgs); f = lambda t: _phone(m, typing, bgkey).copy(); f.atm = None; return f

@functools.lru_cache(maxsize=4)
def _face_close(mouth, crack):
    c = A.Canvas(SW, SH); A.rect(c, 0, 0, SW, SH, (10, 9, 12), 0)
    for k in range(9): A._coat(c, 200 + k * 260, 760, 1500, 140, 170, [A.WOOL, A.HERR, A.WOOL, A.OIL][k % 4], A.WOOL_D, buttons=0, pockets=False)
    A.face_plate(c, 1200, 600, 2.1, mouth, -6, crack)
    r, m = c.done(); return r
def face_close(mouth=0.0, crack=0.0):
    def f(t): return _face_close(round(mouth(t) if callable(mouth) else mouth, 2), crack).copy()
    f.atm = None; return f
@functools.lru_cache(maxsize=3)
def _fingers_ins(dark):
    base = (LAND * (0.4 if dark else 0.7)).astype(np.uint8); lay = base.copy()
    X.put_actor(lay, A.wardrobe("closed"), 1200 - 360 * 2.2, 2300 - 1460 * 2.2 + 400, 2.2, shadow=0)
    return lay
def fingers_ins(curl=0.6, dark=True, lou_hand=False):
    def f(t):
        lay = _fingers_ins(dark).copy()
        cv2.rectangle(lay, (1180, 0), (1222, SH), (8, 6, 8), -1)                                      # the crack between the doors
        cu = curl(t) if callable(curl) else curl
        if lou_hand:   # Lou's hand flat on the door, wire fingers curling over it
            hs = R.person(LOU, "push", "open", "closed", (0, 0), "neutral")
            r, m = hs; crop_r, crop_m = r[640:820, 520:700], m[640:820, 520:700]
            X.put_actor(lay, (np.ascontiguousarray(crop_r), np.ascontiguousarray(crop_m)), 1260, 520, 2.4, shadow=0.3)
        spr = A.fingers_close(round(cu, 1)); X.put_actor(lay, spr, 520, 260, 1.0, shadow=0.4)
        return lay
    f.atm = None; return f

def couch_carry(lay, t, u, tenant_on=True, alpha_t=1.0):
    """the 3:12 AM couch carry on the stairs: Lou at the bottom, Wendell + Benny in the middle, the Tenant at the top end (behind Benny)"""
    sc = 0.27
    for look, x, pose in ((WENDELL, 760, "carry"), (BENNY_COAT, 1010, "carry")):
        F_(look, x, A.stair_y(x) + 6, sc, "open", "closed", (0.5, -0.2), "worried", pose=pose)(lay, t, u)
    if tenant_on:
        x = 1300; X.put_actor(lay, A.tenant(0.0, "door", 0.6, 8, 0.0, 0.6), x - A.TW / 2 * 0.33, A.stair_y(x) - A.TFLOOR * 0.33 - 30, 0.33, (1, 1, 0, 0), alpha_t, shadow=0.2)
    F_(LOU, 430, A.stair_y(430) + 6, sc, "open", "closed", (0.6, -0.4), "worried", pose="carry")(lay, t, u)
    cs = COUCH_SIDE; ang = math.degrees(math.atan2(A.STAIR0[1] - A.STAIR1[1], A.STAIR1[0] - A.STAIR0[0]))
    paste_rot(lay, cs, 860, A.stair_y(860) - 300, 0.86, ang)
    return lay
def _couch_side():
    c = A.Canvas(1200, 420); A.couch(c, 100, 300, 1000); return c.done()
COUCH_SIDE = _couch_side()

def dolly_load(lay, t, x, feet, ang, sc=0.3, face=0.0, benny=True, up=False, helpers=()):
    """the Tenant strapped to the dolly on the stairs, its porcelain face on Benny's shoulder (Benny walking backwards, below)"""
    for h in helpers: h(lay, t, 0)
    c = A.Canvas(1000, 1100); A.dolly(c, 500, 1040, 0, 1.0); dr, dm = c.done()
    paste_rot(lay, (dr, dm), x + 140 * math.sin(math.radians(ang)) , feet - 300, sc * 1.1, ang)
    ts = A.tenant(face, "down", 0.9, 0, 0, 0)
    paste_rot(lay, ts, x + 40, feet - 420, sc * 0.62, ang + 5)
    c2 = A.Canvas(800, 800)
    for k in range(3): c2.shape([(80, 250 + k * 170), (720, 230 + k * 170), (720, 262 + k * 170), (80, 282 + k * 170)], (226, 110, 30), 1.4, smooth=False)
    sr, sm = c2.done(); paste_rot(lay, (sr, sm), x + 40, feet - 420, sc * 0.9, ang)
    if benny:
        bx = x - 360 if not up else x - 380
        F_(BENNY_COAT, bx, A.stair_y(bx) + 6, 0.28, "half" if not up else "wide", "closed", (0.6, -0.2), "neutral" if not up else "worried", pose="carry")(lay, t, 0)
    return lay

# ---------------------------------------------------------------- post fx
def FL(cx, cy, r=420, amb=0.55):
    def f(fr, t, u):
        x = cx(u, t) if callable(cx) else cx; y = cy(u, t) if callable(cy) else cy
        a_ = max(amb, 0.55)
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
F_REC = ImageFont.truetype(K.FONT_B, 40)
@functools.lru_cache(maxsize=64)
def _rec_overlay(stamp, blink):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (x, y, sx, sy) in ((60, 60, 1, 1), (W - 60, 60, -1, 1), (60, H - 150, 1, -1), (W - 60, H - 150, -1, -1)):
        d.line((x, y, x + sx * 90, y), fill=(255, 255, 255, 200), width=5); d.line((x, y, x, y + sy * 90), fill=(255, 255, 255, 200), width=5)
    if blink: d.ellipse((100, 96, 136, 132), fill=(230, 30, 30, 230))
    d.text((150, 92), "REC", font=F_REC, fill=(255, 255, 255, 220)); d.text((W - 110, 92), stamp, font=F_REC, fill=(255, 255, 255, 220), anchor="ra")
    d.rectangle((W - 190, 150, W - 110, 186), outline=(255, 255, 255, 200), width=3); d.rectangle((W - 186, 154, W - 150, 182), fill=(255, 255, 255, 200))
    a = np.array(im); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255
def REC(h, m, s0):
    """Kasia's phone footage look: REC dot, timestamp, frame corners, cool tint, slight scanline"""
    def f(fr, t, u):
        sec = int(s0 + t) % 60; mm = m
        rgb, a = _rec_overlay(f"{h:d}:{mm:02d}:{sec:02d} AM", int(t * 2) % 2 == 0)
        fr = np.clip(fr.astype(np.float32) * np.array([0.92, 1.0, 1.08]) + 6, 0, 255).astype(np.uint8)
        fr[::4] = (fr[::4] * 0.9).astype(np.uint8)
        return K.blend(fr, rgb, a)
    return f
def RAIN_OUT(fr, t, u): return fr

# ---------------------------------------------------------------- overlays (subscribe pill, lower third, comment prompt)
F_PILL = ImageFont.truetype(K.FONT_B, 34); F_PILL2 = ImageFont.truetype(K.FONT, 28); F_ANT = ImageFont.truetype(A.ANTON, 84); F_ANT2 = ImageFont.truetype(A.ANTON, 64)
@functools.lru_cache(maxsize=2)
def _pill(kind):
    im = Image.new("RGBA", (760, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 760, 130), 26, fill=(10, 10, 12, 210))
    d.rounded_rectangle((20, 26, 250, 104), 39, fill=(204, 18, 18, 255)); d.text((135, 65), "SUBSCRIBE", font=F_PILL, fill=(255, 255, 255), anchor="mm")
    d.ellipse((268, 40, 316, 88), outline=(240, 196, 110), width=4); d.polygon([(292, 50), (282, 76), (302, 76)], fill=(240, 196, 110))   # little bell
    d.text((336, 40), "CANDLEGRIM", font=F_PILL, fill=(240, 196, 110))
    d.text((336, 80), "a new full tale every Friday" if kind == 1 else "if the nails got you, stay for Friday", font=F_PILL2, fill=(230, 226, 220))
    a = np.array(im); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255
def pill(fr, t, a, b, kind, pos=(56, 56)):
    if not (a <= t < b): return fr
    k = min(1, (t - a) / 0.35, (b - t) / 0.35); rgb, m = _pill(kind); x = int(pos[0] - (1 - ease(k)) * 300); y = pos[1]
    A.paste_sprite(fr, (rgb, m), x, y, k); return fr
@functools.lru_cache(maxsize=1)
def _comment():
    im = Image.new("RGBA", (W, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((260, 20, W - 260, 320), 30, fill=(8, 8, 10, 205))
    d.text((W / 2, 110), "COMMENT  1  =  I'D TAKE THE JOB", font=F_ANT2, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 230), "COMMENT  2  =  I'D WALK OUT", font=F_ANT2, fill=(236, 230, 224), anchor="mm")
    a = np.array(im); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255

# ---------------------------------------------------------------- end card (20 s)
GRIM_END = A.grim_sprite("grim-peek-edge.png", 720, (0.86, 0.86, 0.92))
F_E1 = ImageFont.truetype(A.ANTON, 160); F_E2 = ImageFont.truetype(K.FONT_B, 46); F_E3 = ImageFont.truetype(K.FONT_B, 54); F_E4 = ImageFont.truetype(K.FONT_B, 38)
@functools.lru_cache(maxsize=1)
def _end_base():
    im = Image.new("RGB", (W, H), (6, 6, 9)); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 520, 60, W / 2 + 520, 560), fill=70)
    im = Image.composite(Image.new("RGB", (W, H), (60, 36, 12)), im, g.filter(ImageFilter.GaussianBlur(90))); d = ImageDraw.Draw(im)
    d.text((W / 2, 230), "CANDLEGRIM", font=F_E1, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 345), "If it got under your skin, hit like.  Subscribe for Friday's tale.", font=F_E2, fill=(232, 226, 220), anchor="mm")
    d.rounded_rectangle((W / 2 - 230, 400, W / 2 + 230, 490), 45, fill=(200, 16, 16)); d.text((W / 2, 445), "SUBSCRIBE", font=F_E3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 560), "Comment 1: you'd take the job.   Comment 2: you'd walk out.", font=F_E4, fill=(200, 196, 190), anchor="mm")
    d.text((W / 2, 625), "NEXT FRIDAY: you pick the story. Vote in the Community tab.", font=F_E4, fill=(150, 160, 176), anchor="mm")
    for x0 in (300, 1180):   # space for YouTube end-screen elements
        d.rounded_rectangle((x0, 700, x0 + 440, 960), 18, outline=(60, 56, 54), width=3)
    return np.array(im)
def end_card(u):
    fr = _end_base().copy()
    slide = ease(min(1, max(0, (u - 1.0) / 1.0)))
    w = GRIM_END[1].shape[1]; A.paste_sprite(fr, GRIM_END, W - w * slide * 0.92, H - 720 + 20)
    return fade(fr, u / 0.6) if u < 0.6 else fr

# ---------------------------------------------------------------- shots
SHOTS = []
WIDE = (1200, 675, 2400)
def S(i, frac, layer, c0, c1=None, chars=(), tint=(0.9, 0.86, 0.9), fx=(), at=None):
    nxt = L(i + 1) if i + 1 < NL else E(i) + 2
    t0 = at if at is not None else L(i) + frac * (nxt - L(i)) - (0.2 if frac == 0 else 0)
    SHOTS.append((t0, layer, c0, c1 or c0, list(chars), tint, list(fx)))
NIGHT, WARM, COLD, MORN, DAY, SEP = (0.84, 0.86, 1.0), (1.0, 0.9, 0.82), (0.8, 0.84, 0.95), (1.04, 0.98, 0.9), (0.96, 0.96, 0.98), (1, 1, 1)
CLOSE = (1200, 620, 1150)
def CU(look, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", x=1200, sc=1.0): return [P_(look, x, 640, sc, eyes, mouth, lk, brows, pose)]
def TWO(a, b, xa=900, xb=1500, sc=0.86): return [P_(a[0], xa, 650, sc, *a[1:]), P_(b[0], xb, 660, sc, *b[1:])]
# foyer standing spots (feet y ~1230)
def FY(look, x, e="open", lk=(0, 0), br="neutral", pose="idle", feet=1240, sc=0.36, walk=None): return F_(look, x, feet, sc, e, "closed", lk, br, walk=walk, pose=pose)
def ON_STAIR(look, x, e="open", lk=(0, 0), br="neutral", pose="idle", sc=0.28): return F_(look, x, A.stair_y(x) + 6, sc, e, "closed", lk, br, pose=pose)
def LAND_P(look, x, e="open", lk=(0, 0), br="neutral", pose="idle", feet=1320, sc=0.42): return F_(look, x, feet, sc, e, "closed", lk, br, pose=pose)
def TRK_P(look, x, e="open", lk=(0, 0), br="neutral", pose="idle", feet=1330, sc=0.42, walk=None): return F_(look, x, feet, sc, e, "closed", lk, br, walk=walk, pose=pose)
def EXT_P(look, x, feet=1250, e="open", lk=(0, 0), br="neutral", pose="idle", sc=0.25, walk=None): return F_(look, x, feet, sc, e, "closed", lk, br, walk=walk, pose=pose)
HOOK_FX = [REC(3, 12, 0)]

# --- HOOK: Kasia's footage, 3:12 AM
CC = lambda **k: (lambda lay, t, u: couch_carry(lay, t, u, **k))
S(0, 0, stairs("closed", [CC(tenant_on=False)], dark=True), (1000, 640, 2200), (900, 700, 1900), tint=COLD, fx=HOOK_FX + [FL(1000, 600, 900, 0.6)], at=OFF - 0.01)
S(1, 0, stairs("closed", [CC(tenant_on=False)], dark=True), (800, 760, 1500), (880, 720, 1300), tint=COLD, fx=HOOK_FX)
S(1, 0.55, stairs("closed", [CC(tenant_on=False)], dark=True), (1100, 600, 1400), (1050, 620, 1250), tint=COLD, fx=HOOK_FX)
S(2, 0, stairs("closed", [CC(tenant_on=True)], dark=True), (900, 700, 1700), (950, 680, 1500), tint=COLD, fx=HOOK_FX)
S(3, 0, stairs("closed", [CC(tenant_on=True)], dark=True), (1150, 560, 1100), (1200, 520, 950), tint=COLD, fx=HOOK_FX)
S(4, 0, stairs("closed", [CC(tenant_on=True)], dark=True), (1280, 380, 800), (1290, 360, 640), tint=COLD, fx=HOOK_FX)
S(4, 0.55, stairs("closed", [CC(tenant_on=True)], dark=True), (1300, 600, 700), (1300, 640, 560), tint=COLD, fx=HOOK_FX)
S(5, 0, stairs("closed", [CC(tenant_on=True)], dark=True), (1050, 600, 1500), (1050, 600, 1900), tint=COLD, fx=HOOK_FX + [DARK(lambda u: 1 - 0.2 * u)])
S(6, 0, ext("l"), WIDE, (1000, 640, 1900), tint=NIGHT, fx=[DARK(lambda u: 1 - 0.5 * ease(u))])
def _title(t): return np.zeros((SH, SW, 3), np.uint8)
_title.atm = None; _title.title = True
S(6, 0, _title, WIDE, at=TITLE[0])
# --- subscribe ask + Lou at home
S(7, 0, ext("a"), WIDE, (1400, 700, 1900), tint=NIGHT, at=TITLE[1])
S(7, 0.5, truck("q"), WIDE, (1200, 640, 1900), tint=WARM)
S(8, 0, scene(KIT_N, [FY(LOU, 1300, "half", (-0.4, 0.3), "worried", feet=1250, sc=0.38)]), WIDE, (1300, 640, 1700), tint=WARM)
S(8, 0.5, bg_close(KIT_N), CLOSE, (1200, 620, 1000), CU(LOU, "half", "closed", (0, 0.4), "worried"), WARM)
S(9, 0, bg_close(KIT_N), CLOSE, (1200, 640, 900), CU(LOU, "open", "closed", (0.3, 0), "neutral"), WARM)
S(9, 0.5, scene(KIT_N, [FY(LOU, 1300, "open", (-0.4, 0), feet=1250, sc=0.38)]), (1300, 700, 1300), (1300, 640, 1100), tint=WARM)
S(10, 0, ext("a"), (1900, 600, 1400), (1800, 640, 1200), tint=NIGHT)
S(10, 0.55, ext("a"), (1500, 1000, 900), (1600, 980, 700), tint=NIGHT)
S(11, 0, scene(KIT_N), (1410, 880, 700), (1416, 880, 420), tint=WARM)
S(12, 0, bg_close(KIT_N), CLOSE, (1200, 620, 1000), CU(LOU, "down", "closed", (0, 0.8), "worried", "hand_cheek"), WARM)
S(12, 0.55, scene(KIT_N), (1300, 860, 1100), (1300, 860, 900), tint=WARM)
S(13, 0, scene(KIT_N, [FY(LOU, 1200, "open", (0.6, 0.4), "neutral", "phone", feet=1250, sc=0.38)]), (1200, 640, 1600), (1200, 600, 1300), tint=WARM)
S(14, 0, phone(THREAD[:1]), WIDE, (1200, 900, 1700), tint=SEP)
S(15, 0, phone(THREAD[:2]), (1200, 900, 1700), (1200, 940, 1500), tint=SEP)
S(16, 0, phone(THREAD[:3]), (1200, 940, 1500), (1200, 1050, 1300), tint=SEP)
S(17, 0, bg_close(KIT_N), CLOSE, (1200, 620, 1000), CU(LOU, "open", "closed", (0.3, 0), "raised", "phone"), WARM)
S(18, 0, phone(THREAD[:4]), (1200, 940, 1600), (1200, 1050, 1400), tint=SEP)
S(19, 0, phone(THREAD[:5]), (1200, 1100, 1300), (1200, 1150, 1000), tint=SEP)
S(20, 0, bg_close(KIT_N), CLOSE, (1200, 620, 1000), CU(LOU, "wide", "closed", (0.5, 0), "raised"), WARM)
# --- the crew
S(21, 0, ext("a", [EXT_P(BENNY, mv(2000, 1700), 1270, "open", (-0.6, 0), walk=WALK(1.2, 0.8))]), (1700, 900, 1300), (1650, 880, 1100), tint=NIGHT)
S(21, 0.5, bg_close(EXT_A, True), CLOSE, (1200, 620, 1000), CU(BENNY, "open", "smile", (-0.3, 0), "raised"), NIGHT)
S(22, 0, ext("a"), (2050, 520, 900), (2000, 520, 750), tint=NIGHT)
S(22, 0.55, bg_close(EXT_A, True), CLOSE, (1200, 620, 1000), CU(BENNY, "half", "smile", (0.3, 0)), NIGHT)
S(23, 0, ext("a", [EXT_P(WENDELL, 1150, 1260, "half", (0.6, 0))]), (1200, 860, 1300), (1150, 840, 1150), tint=NIGHT)
S(23, 0.5, bg_close(EXT_A, True), CLOSE, (1200, 620, 1000), CU(WENDELL, "half", "closed", (0, 0)), NIGHT)
S(24, 0, bg_close(EXT_A, True), CLOSE, (1200, 640, 950), CU(WENDELL, "open", "closed", (0.3, 0), "raised"), NIGHT)
S(24, 0.55, bg_close(EXT_A, True), (1200, 640, 950), (1200, 620, 850), CU(WENDELL, "half", "closed", (0, 0.2), "neutral"), NIGHT)
S(25, 0, ext("a", [EXT_P(KASIA, 900, 1270, "open", (0.5, 0), pose="phone"), EXT_P(WENDELL, 1250, 1260, "half", (-0.6, 0))]), (1100, 860, 1400), (1100, 840, 1200), tint=NIGHT)
S(25, 0.55, bg_close(EXT_A, True), CLOSE, (1200, 620, 1000), CU(KASIA, "open", "smile", (0.3, 0), "raised", "phone"), NIGHT)
S(26, 0, bg_close(EXT_A, True), CLOSE, (1200, 620, 1000), CU(KASIA, "open", "smile", (0.5, 0), "raised", "phone"), NIGHT, [REC(9, 31, 0)])
S(27, 0, bg_close(EXT_A, True), CLOSE, (1200, 620, 1000), CU(WENDELL, "half", "smile", (-0.4, 0), "neutral"), NIGHT, [REC(9, 31, 4)])
# --- the drive, the house
S(28, 0, cab([P_(LOU, 640, 560, 0.62, "open", "closed", (0.2, -0.1), "neutral"), P_(BENNY, 1760, 580, 0.6, "half", "closed", (-0.3, 0))]), WIDE, (1200, 640, 2100), tint=NIGHT)
S(28, 0.5, cab(), (1200, 700, 1500), (1200, 740, 1200), tint=NIGHT)
S(29, 0, cab(), (1200, 520, 1200), (1200, 560, 1000), tint=NIGHT)
S(29, 0.5, cab([P_(LOU, 640, 560, 0.62, "half", "closed", (0.2, -0.1), "worried")]), (700, 600, 1100), (700, 600, 950), tint=NIGHT)
S(30, 0, ext("a"), (700, 600, 1500), (700, 560, 2100), tint=NIGHT)
S(31, 0, foyer("p", [FY(LOU, 820, "open", (-0.6, 0), pose="idle")]), (600, 640, 1300), (700, 640, 1150), tint=WARM, fx=[FL(500, 600, 700, 0.6)])
S(31, 0.55, env(), (1200, 700, 1900), (1200, 860, 1300), tint=WARM)
S(32, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(LOU, "down", "closed", (0, 0.7), "neutral"), WARM)
S(33, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(BENNY, "open", "closed", (-0.4, 0), "raised"), WARM)
S(34, 0, foyer("p", [FY(BENNY, 1550, "open", (-0.6, 0)), FY(LOU, 1000, "open", (0.6, 0), "neutral")]), (1250, 640, 1500), (1250, 620, 1350), tint=WARM)
S(35, 0, stairs(None), (1300, 400, 1500), (1500, 300, 1300), tint=WARM)
S(35, 0.5, scene(BED), (1200, 640, 1700), (1200, 640, 1500), tint=COLD)
S(36, 0, scene(PARLOR), (1700, 830, 700), (1700, 830, 560), tint=WARM)
S(36, 0.35, scene(PARLOR), (1845, 880, 500), (1845, 880, 420), tint=WARM)
S(36, 0.7, scene(PARLOR), (1370, 470, 600), (1370, 470, 480), tint=WARM)
S(37, 0, foyer("p"), (900, 520, 1100), (1000, 520, 950), tint=WARM)
S(37, 0.5, scene(PARLOR), (800, 760, 1300), (900, 760, 1100), tint=WARM)
S(38, 0, foyer("p", [FY(BENNY, 1300, "open", (-0.8, -0.3), "raised")]), (1100, 600, 1500), (1100, 600, 1300), tint=WARM)
S(39, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(WENDELL, "half", "closed", (0.4, 0)), WARM)
S(40, 0, foyer("p"), (700, 540, 500), (700, 536, 380), tint=WARM)
S(41, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(LOU, "open", "smile", (-0.3, 0)), WARM)
S(42, 0, foyer("p", [FY(BENNY_COAT, 1000, "open", (-0.4, 0))]), (1000, 600, 1500), (1000, 580, 1250), tint=WARM)
S(42, 0.5, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(BENNY_COAT, "half", "smile", (0.2, 0)), WARM)
S(43, 0, foyer("p", [FY(WENDELL, 700, "open", (0.6, 0), "worried"), FY(BENNY_COAT, 1150, "open", (-0.6, 0))]), (950, 600, 1400), (950, 600, 1250), tint=WARM)
S(44, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(BENNY_COAT, "open", "smile", (-0.4, 0), "raised"), WARM)
S(45, 0, bg_close(FOY), CLOSE, (1200, 640, 950), CU(WENDELL, "half", "closed", (0.3, 0.2), "worried"), WARM)
S(45, 0.5, foyer("p"), (820, 520, 700), (820, 540, 520), tint=WARM)
# --- the wardrobe
S(46, 0, stairs("closed", [ON_STAIR(KASIA, 1150, "open", (0.6, -0.4), pose="phone")]), (1350, 600, 1700), (1450, 520, 1400), tint=WARM)
S(47, 0, landing("closed"), (1200, 640, 2400), (1200, 600, 1900), tint=WARM)
S(47, 0.5, landing("closed"), (1200, 300, 1300), (1200, 700, 1300), tint=WARM)
S(48, 0, landing("closed"), (1050, 760, 900), (1050, 500, 900), tint=WARM)
S(48, 0.5, landing("closed"), (1350, 900, 600), (1350, 880, 480), tint=WARM)
S(49, 0, landing("closed", [LAND_P(KASIA, 680, "wide", (0.6, -0.4), "raised", "phone")]), (1000, 640, 1800), (1000, 620, 1600), tint=WARM)
S(50, 0, landing("closed", [LAND_P(WENDELL, 1850, "half", (-0.7, -0.3), "worried")]), (1550, 640, 1600), (1550, 620, 1400), tint=WARM)
S(50, 0.5, landing("closed"), (1200, 360, 700), (1200, 380, 560), tint=WARM)
S(51, 0, bg_close(LAND), CLOSE, (1200, 620, 1000), CU(LOU, "open", "closed", (0.3, 0), "angry"), WARM)
S(52, 0, landing("closed", [LAND_P(BENNY_COAT, 1750, "open", (-0.7, -0.2))]), (1400, 640, 1800), (1400, 640, 1600), tint=WARM)
S(52, 0.5, landing("closed"), (1220, 760, 700), (1220, 760, 560), tint=COLD, fx=[DARK(0.85)])
# --- clipboard + loading
S(53, 0, clip(0, 0, 0), (1200, 700, 1900), (1200, 640, 1500), tint=WARM)
S(54, 0, clip(0, 0, 0), (1150, 560, 1300), (1150, 760, 1100), tint=WARM)
S(55, 0, ext("n", [EXT_P(BENNY_COAT, mv(820, 1350), 1220, "open", (0.6, 0), "neutral", "carry", walk=WALK(1.1)), EXT_P(WENDELL, 760, 1200, "open", (0.6, 0))]), (1200, 800, 1700), (1250, 800, 1500), tint=NIGHT)
S(55, 0.5, ext("n", [EXT_P(KASIA, 1000, 1260, "open", (0.6, -0.2), pose="phone"), EXT_P(LOU, 1250, 1240, "open", (0.6, 0), pose="carry")]), (1150, 860, 1300), (1200, 860, 1100), tint=NIGHT)
S(56, 0, ext("n"), (1560, 820, 1200), (1560, 860, 900), tint=NIGHT)
S(56, 0.5, ext("n"), WIDE, (1300, 700, 2000), tint=NIGHT)
S(57, 0, truck("q", [TRK_P(BENNY_COAT, mv(1700, 1450), "open", (-0.6, 0), "neutral", "carry", feet=1330, walk=WALK(1.0, 0.7))], rack=0.0), (1300, 700, 1700), (1300, 680, 1500), tint=WARM)
S(58, 0, truck("q", [TRK_P(BENNY_COAT, 1750, "open", (-0.8, -0.2), "neutral", "flash", feet=1340, sc=0.46)], rack=0.0), (1500, 640, 1500), (1300, 600, 1150), tint=COLD, fx=[FL(lambda u, t: lerp(1400, 1050, ease(u)), 500, 520, 0.4)])
def _rack_peek(t): return 1.0 if SC_EARLY <= t < SC_EARLY + 0.32 else 0.0
S(58, 0, truck("q", rack=_rack_peek), (1150, 560, 1000), (1170, 520, 760), tint=COLD, fx=[FL(1160, 500, 480, 0.35), SHK(14, 0.5), FLASH(0.0, 90)], at=SC_EARLY)
S(59, 0, truck("q", [TRK_P(BENNY_COAT, 1750, "wide", (-0.8, -0.2), "worried", "scared", feet=1340, sc=0.46)], rack=0.0), (1500, 640, 1500), (1450, 640, 1300), tint=COLD, fx=[SHK(5, 0.4)])
S(59, 0.55, ext("n", [EXT_P(LOU, 760, 1010, "wide", (0.8, 0), "worried", "scared", sc=0.2)]), (900, 800, 1100), (900, 800, 900), tint=NIGHT)
S(60, 0, truck("q", rack=0.0), (1150, 560, 1100), (1150, 600, 1300), tint=WARM)
S(61, 0, bg_close(TRK_Q), CLOSE, (1200, 620, 1000), CU(BENNY_COAT, "wide", "closed", (-0.4, 0), "worried"), WARM)
S(62, 0, ext("n", [EXT_P(LOU, 1150, 1200, "open", (0.6, 0), "angry")]), (1250, 800, 1300), (1250, 800, 1100), tint=NIGHT)
S(63, 0, clip(0, 0, 4), (1050, 760, 900), (1050, 960, 900), tint=WARM)
S(63, 0.5, bg_close(EXT_N, True), CLOSE, (1200, 620, 1000), CU(LOU, "half", "closed", (0.3, 0.3), "worried"), NIGHT)
def _rack_down(lay, t, u):
    X.put_actor(lay, A.coat_rack(0.0), 980, 1060, 0.42, (1, 1, 0, 90), shadow=0.2)   # lying on its side
    return lay
S(64, 0, truck("q", [TRK_P(BENNY_COAT, 1750, "open", (-0.8, 0.3), "worried")]), (1300, 700, 1600), (1300, 720, 1400), tint=WARM)
S(64, 0.5, truck("q", [_rack_down]), (1150, 900, 900), (1150, 920, 760), tint=WARM, fx=[DARK(0.9)])
# --- 25%: the dining room packed itself
S(65, 0, foyer("p", [FY(LOU, mv(600, 900), "open", (0.6, 0), walk=WALK(0.9)), FY(KASIA, mv(400, 700), "open", (0.6, 0), pose="phone", walk=WALK(0.9))]), WIDE, (1100, 640, 1900), tint=WARM)
S(66, 0, scene(DIN_P), (1200, 640, 2400), (1200, 640, 1900), tint=WARM)
S(67, 0, scene(DIN_P), (1250, 1080, 1000), (1300, 1080, 760), tint=WARM)
S(67, 0.5, scene(DIN_P), (420, 600, 900), (400, 600, 700), tint=WARM)
S(68, 0, foyer("k", grim=True), (1200, 640, 2400), (1150, 640, 2200), tint=WARM)
S(68, 0.6, foyer("k"), (900, 800, 900), (900, 780, 700), tint=WARM)
S(69, 0, bg_close(DIN_P), CLOSE, (1200, 620, 1000), CU(KASIA, "wide", "closed", (0.3, 0), "worried", "phone"), WARM)
S(70, 0, bg_close(DIN_P), CLOSE, (1200, 620, 1000), CU(WENDELL, "open", "closed", (-0.3, 0), "worried"), WARM)
S(71, 0, bg_close(DIN_P), CLOSE, (1200, 620, 1000), CU(BENNY_COAT, "open", "closed", (0.3, 0), "raised"), WARM)
S(72, 0, ext("n"), (720, 980, 900), (720, 1000, 700), tint=NIGHT)
S(72, 0.5, scene(DIN_P, [FY(LOU, 600, "open", (0.6, 0), "worried"), FY(KASIA, 1900, "wide", (-0.6, 0), "worried", "phone")]), WIDE, (1200, 660, 2100), tint=WARM)
S(73, 0, scene(DIN_P), (1300, 1050, 1200), (1300, 1050, 900), tint=WARM, fx=[DARK(0.88)])
S(74, 0, bg_close(DIN_P), CLOSE, (1200, 620, 1000), CU(LOU, "open", "closed", (0, 0), "angry"), WARM)
S(75, 0, scene(DIN_P, [FY(LOU, 1100, "down", (0, 0.8), "neutral", "phone")]), (1100, 640, 1300), (1100, 620, 1100), tint=WARM)
S(76, 0, clip(0, 0, 6), (1200, 700, 1900), (1100, 1100, 1100), tint=WARM)
S(77, 0, clip(1, 0, 6), (1100, 1100, 1100), (1050, 1050, 800), tint=WARM)
S(78, 0, clip(1, 1, 6), (1050, 1050, 900), (1050, 1050, 1000), tint=WARM)
S(79, 0, bg_close(DIN_P), CLOSE, (1200, 620, 950), CU(LOU, "wide", "open", (0, 0), "angry"), WARM)
# --- the photos (slow dread)
S(80, 0, stairs("closed", [ON_STAIR(KASIA, 600, "open", (0.7, -0.6), pose="phone")]), (900, 640, 1700), (1000, 560, 1500), tint=WARM)
S(81, 0, photo(1931), WIDE, (1200, 675, 2000), tint=SEP)
S(82, 0, photo(1931), (1200, 675, 1900), (1300, 560, 1000), tint=SEP)
S(83, 0, photo(1952), WIDE, (1300, 760, 1500), tint=SEP)
S(84, 0, photo(1974), WIDE, (1200, 675, 2000), tint=SEP)
S(84, 0.55, photo(1974), (1200, 500, 1300), (1200, 300, 1300), tint=SEP)
S(85, 0, photo(1998), WIDE, (1200, 675, 1900), tint=SEP)
S(85, 0.55, photo(1998), (1350, 560, 1100), (1380, 600, 800), tint=SEP)
S(86, 0, photo(2019), WIDE, (1200, 675, 2000), tint=SEP)
S(87, 0, photo(2019), (1200, 600, 1300), (1200, 560, 900), tint=SEP)
S(88, 0, bg_close(STAIRS), CLOSE, (1200, 620, 1000), CU(KASIA, "wide", "open", (0.4, -0.2), "worried", "phone"), WARM)
S(89, 0, foyer("k", [FY(LOU, 900, "open", (0.6, 0), "neutral", "carry")]), (1000, 640, 1400), (1000, 640, 1250), tint=WARM)
S(90, 0, stairs("closed", [ON_STAIR(KASIA, 900, "half", (0.7, -0.6), "worried", pose="phone")]), (1100, 560, 1400), (1150, 520, 1250), tint=WARM)
# --- the truck becomes a room
S(91, 0, ext("n", [EXT_P(WENDELL, mv(1500, 1000), 1220, "half", (-0.6, 0), "worried", walk=WALK(0.7))]), (1300, 760, 1700), (1250, 760, 1500), tint=NIGHT)
S(91, 0.5, foyer("k", [FY(WENDELL, 700, "half", (0.6, 0), "worried")]), (900, 640, 1300), (900, 620, 1150), tint=WARM)
S(92, 0, bg_close(FOY_P), CLOSE, (1200, 620, 1000), CU(WENDELL, "open", "closed", (0.3, 0), "worried"), WARM)
S(93, 0, truck("r", rack=0.0), (1200, 640, 2400), (1200, 640, 2000), tint=WARM)
S(94, 0, truck("r", rack=0.0), (1400, 1040, 1000), (1400, 1000, 800), tint=WARM)
S(94, 0.35, truck("r", rack=0.0), (1000, 920, 900), (1000, 920, 700), tint=WARM)
S(94, 0.7, truck("r", rack=0.0), (1400, 640, 1000), (1300, 640, 800), tint=WARM)
S(95, 0, truck("r", [TRK_P(LOU, 2100, "wide", (-0.8, -0.2), "worried", feet=1360, sc=0.46)], rack=0.0), (1500, 640, 2000), (1500, 640, 1800), tint=WARM)
S(96, 0, bg_close(TRK_R), CLOSE, (1200, 620, 950), CU(BENNY_COAT, "wide", "open", (0, 0), "angry"), WARM)
S(97, 0, ext("n", [EXT_P(WENDELL, 1250, 1230, "half", (-0.6, -0.5), "worried")]), (1100, 760, 1400), (1000, 600, 1700), tint=NIGHT)
S(98, 0, clip(2, 1, 8), (1200, 700, 1900), (1050, 1120, 900), tint=WARM)
# --- Edda's bedroom; fake-out
S(99, 0, scene(BED, [FY(LOU, mv(2200, 1900), "open", (-0.6, 0), walk=WALK(0.7), sc=0.36)]), WIDE, (1500, 640, 1900), tint=COLD, fx=[FL(1600, 600, 900, 0.55)])
S(100, 0, scene(BED), (1100, 900, 1300), (1000, 900, 1100), tint=COLD)
S(100, 0.5, scene(BED), (1780, 610, 600), (1800, 610, 460), tint=COLD)
S(101, 0, scene(BED, [FY(LOU, 1700, "down", (0, 0.6), "neutral", sc=0.36)]), (1700, 640, 1200), (1700, 620, 1000), tint=COLD)
S(101, 0.55, bg_close(BED, True), CLOSE, (1200, 620, 1000), CU(LOU, "half", "closed", (0, 0.4)), COLD)
S(102, 0, scene(BED, [FY(LOU, 1500, "open", (0.8, 0), "worried", sc=0.36)]), (1700, 640, 1500), (1900, 600, 1100), tint=COLD, fx=[FL(1400, 600, 600, 0.55)])
S(102, 0.6, scene(BED), (2230, 620, 700), (2230, 620, 520), tint=COLD, fx=[DARK(0.8)])
def uphall(dolly_x=None, chars=()):
    def f(t):
        lay = UPH.copy()
        if dolly_x is not None:
            dx = dolly_x(t) if callable(dolly_x) else dolly_x
            c = A.Canvas(500, 1100); A.dolly(c, 250, 1060, -8 * math.sin(t * 9) * (1 if callable(dolly_x) else 0.15), 1.0); r, m = c.done()
            k = lerp(0.18, 0.5, (dx - 820) / 600) if dx > 820 else 0.18
            X.put_actor(lay, (r, m), 1200 - 250 * k + (dx - 1200) * 0.2, dx - 1060 * k, k, shadow=0.3)
        for c_ in chars: c_(lay, t, 0)
        return lay
    f.atm = None; return f
S(103, 0, uphall(lambda t: lerp(840, 1320, ease(min(1, (t - SC_FAKE) / 1.6)))), (1200, 700, 1700), (1200, 760, 1400), tint=COLD, fx=[FL(lambda u, t: 1200, lambda u, t: lerp(500, 780, u), 600, 0.45), SHK(10, 0.3)], at=SC_FAKE)
S(103, 0.35, bg_close(UPH, True), CLOSE, (1200, 620, 950), CU(LOU, "wide", "gasp", (0.6, 0), "worried", "flash"), COLD, [FL(1400, 500, 700, 0.6), SHK(5, 0.5)])
S(104, 0, uphall(1320), (1200, 900, 1200), (1250, 960, 900), tint=COLD, fx=[FL(1250, 800, 600, 0.5)])
S(105, 0, uphall(1320), (1200, 700, 1700), (1200, 700, 1900), tint=COLD)
S(106, 0, bg_close(UPH, True), CLOSE, (1200, 620, 1000), CU(LOU, "half", "smile", (0, 0.2), "raised", "flash"), COLD, [FL(1300, 500, 700, 0.6)])
S(106, 0.5, uphall(None, [F_(LOU, mv(1300, 700), mv(1300, 1340), 0.42, "open", "closed", (-0.6, 0), walk=WALK(0.8), pose="carry")]), (1100, 760, 1700), (900, 800, 1500), tint=COLD)
S(107, 0, stairs("closed", dark=True), (1600, 300, 1300), (1700, 380, 1000), tint=COLD, fx=[FL(1900, 400, 700, 0.5)])
S(108, 0, landing("inch"), (1200, 640, 1900), (1200, 640, 1400), tint=COLD, fx=[FL(1200, 600, 800, 0.5)])
S(109, 0, landing("inch"), (1220, 500, 900), (1220, 700, 900), tint=COLD, fx=[FL(1220, 600, 700, 0.5)])
S(110, 0, landing("inch"), (1225, 520, 600), (1225, 560, 480), tint=COLD, fx=[FL(1225, 540, 600, 0.5)])
S(111, 0, landing("inch", wkw=dict(face_gap=True)), (1226, 820, 560), (1226, 860, 400), tint=COLD, fx=[FL(1226, 840, 500, 0.5)])
S(112, 0, bg_close(LAND, True), CLOSE, (1200, 620, 1000), CU(LOU, "wide", "closed", (0, 0.3), "worried", "flash"), COLD, [FL(1200, 520, 700, 0.6)])
S(112, 0.5, uphall(1320, [F_(LOU, 1200, mv(1340, 1000), mv(0.42, 0.3), "wide", "closed", (0, 0.3), "worried", pose="flash")]), (1200, 760, 1700), (1200, 720, 1900), tint=COLD)
S(113, 0, stairs("closed", [ON_STAIR(BENNY_COAT, 1500, "open", (0.6, -0.4))]), (1600, 460, 1300), (1650, 440, 1150), tint=WARM)
# --- texts; mid twist
S(114, 0, landing("closed", [LAND_P(LOU, 700, "open", (0, 0.5), "worried", "phone")]), (900, 640, 1500), (900, 620, 1300), tint=WARM)
S(115, 0, phone([("You are doing very well. Keep loading.", False)], bgkey="land"), (1200, 1000, 1700), (1200, 1050, 1400), tint=SEP)
S(116, 0, landing("closed", [LAND_P(LOU, 520, "open", (-0.8, 0), "worried")]), (500, 560, 1100), (420, 520, 900), tint=WARM)
S(116, 0.5, ext("n"), WIDE, (1700, 760, 1500), tint=NIGHT)
S(117, 0, bg_close(LAND), CLOSE, (1200, 620, 1000), CU(LOU, "wide", "closed", (0, 0.4), "worried", "phone"), WARM)
S(118, 0, phone([("You are doing very well. Keep loading.", False), ("Are you here? Are you watching us?", True)], bgkey="land"), (1200, 1000, 1700), (1200, 1000, 1500), tint=SEP)
S(119, 0, phone([("You are doing very well. Keep loading.", False), ("Are you here? Are you watching us?", True)], True, bgkey="land"), (1200, 1000, 1500), (1200, 1050, 1300), tint=SEP)
S(120, 0, phone([("You are doing very well. Keep loading.", False), ("Are you here? Are you watching us?", True), ("I am always here. Please hurry. It is so cold in here.", False)], bgkey="land"), (1200, 1050, 1300), (1200, 1100, 1100), tint=SEP)
S(121, 0, landing("closed"), (1200, 640, 1300), (1200, 640, 900), tint=COLD, fx=[DARK(0.85)])
S(122, 0, landing("closed", [LAND_P(KASIA, 1800, "open", (-0.8, -0.3), "angry", "phone")]), (1500, 640, 1500), (1500, 620, 1300), tint=WARM)
S(122, 0.5, bg_close(LAND), CLOSE, (1200, 620, 1000), CU(KASIA, "open", "closed", (-0.3, 0), "angry"), WARM)
S(123, 0, landing("closed", [LAND_P(KASIA, 760, "open", (0.8, -0.2), "angry", "carry")]), (1000, 640, 1600), (1000, 620, 1400), tint=WARM)
S(124, 0, bg_close(LAND), CLOSE, (1200, 620, 950), CU(LOU, "wide", "open", (0.6, 0), "worried", "scared"), WARM)
S(125, 0, bg_close(LAND), CLOSE, (1200, 620, 1000), CU(KASIA, "open", "closed", (-0.5, 0), "angry", "phone"), WARM)
S(126, 0, landing("closed", wkw=dict(nails=True)), (900, 500, 900), (900, 1000, 900), tint=WARM, fx=[SHK(2)])
S(126, 0.5, landing("closed", [LAND_P(KASIA, 700, "wide", (0.8, -0.2), "worried", "phone"), LAND_P(LOU, 1900, "wide", (-0.8, -0.2), "worried")]), (1200, 640, 2200), (1200, 640, 1900), tint=COLD, fx=[FL(1100, 600, 800, 0.55)])
def _open_reveal(t):
    u = min(1, max(0, (t - SC_OPEN) / 2.6)); lay = LAND.copy()
    st = "inch" if u < 0.25 else "open"
    WARD(st, nails=False, tenant_in=(st == "open"))(lay, t, 0)
    return lay
_open_reveal.atm = None
S(126, 0, _open_reveal, (1200, 640, 1700), (1200, 560, 1100), tint=COLD, fx=[FL(1200, 560, 700, 0.5), SHK(3, 0.3)], at=SC_OPEN)
S(127, 0, landing("open", wkw=dict(nails=False, tenant_in=True)), (1200, 560, 1100), (1200, 560, 950), tint=COLD, fx=[FL(1200, 560, 700, 0.5)])
S(128, 0, landing("open", wkw=dict(nails=False, tenant_in=True)), (1200, 760, 900), (1200, 560, 900), tint=COLD, fx=[FL(1200, 600, 700, 0.5)])
S(128, 0.55, bg_close(LAND, True), CLOSE, (1200, 620, 950), CU(KASIA, "wide", "gasp", (0.3, 0), "worried", "phone"), COLD, [FL(1200, 520, 700, 0.6)])
S(129, 0, landing("open", wkw=dict(nails=False, tenant_in=True)), (1150, 900, 700), (1180, 960, 560), tint=COLD, fx=[FL(1180, 900, 600, 0.5)])
S(130, 0, face_close(0.0), (1200, 600, 1700), (1200, 620, 1100), tint=COLD, fx=[FL(1200, 600, 700, 0.6)])
S(130, 0.55, face_close(0.0), (1200, 760, 900), (1200, 760, 750), tint=COLD, fx=[FL(1200, 760, 600, 0.6)])
S(131, 0, landing("open", wkw=dict(nails=False, tenant_in=True)), (1200, 900, 700), (1200, 900, 520), tint=COLD, fx=[FL(1200, 900, 500, 0.6)])
S(132, 0, landing("open", wkw=dict(nails=False, tenant_in=True)), (1200, 900, 520), (1200, 900, 420), tint=COLD, fx=[FL(1200, 900, 450, 0.6)])
S(133, 0, bg_close(LAND, True), CLOSE, (1200, 620, 1000), CU(LOU, "wide", "closed", (0, 0.6), "worried", "phone"), COLD, [FL(1200, 520, 700, 0.6)])
S(134, 0, phone([("Please close the door. It's drafty.", False)], bgkey="land"), (1200, 1100, 1500), (1200, 1150, 1100), tint=SEP)
S(134, 0, landing("closed", [LAND_P(KASIA, 900, "wide", (0.6, -0.2), "angry", "push", feet=1330, sc=0.44)], wkw=dict(nails=False)), (1100, 640, 1700), (1100, 640, 1500), tint=COLD, fx=[SHK(16, 0.6), FLASH(0.0, 60)], at=SC_SLAM - 0.05)
S(135, 0, landing("closed", [LAND_P(WENDELL, 1700, "half", (-0.8, 0), "worried", "carry")], wkw=dict(nails=False, straps=True)), (1350, 640, 1700), (1350, 620, 1500), tint=WARM)
S(135, 0.5, landing("closed", wkw=dict(nails=False, straps=True)), (1200, 880, 800), (1200, 880, 650), tint=WARM)
S(136, 0, stairs("closed", [ON_STAIR(LOU, 1100, "down", (0, 0.6), "worried", "phone")], wkw=dict(nails=False, straps=True)), (1150, 560, 1300), (1150, 540, 1100), tint=WARM, fx=[FL(1150, 500, 700, 0.6)])
S(137, 0, jpage(1931), (1200, 700, 2000), (1500, 600, 1500), tint=WARM)
S(138, 0, jpage(1931), (1600, 500, 1300), (1600, 800, 1300), tint=WARM)
def edda_1931(t):
    lay = A._porch_bg(SW, SH).copy()
    X.put_actor(lay, A.wardrobe("closed", nails=False), 1000 - 360 * 0.62, 1250 - 1460 * 0.62, 0.62, shadow=0.4)
    g = cv2.cvtColor(lay, cv2.COLOR_RGB2GRAY)[..., None].astype(np.float32); return np.clip(g * np.array([1.08, 0.94, 0.74]), 0, 255).astype(np.uint8)
edda_1931.atm = None
S(139, 0, edda_1931, WIDE, (1000, 640, 1700), tint=SEP)
S(140, 0, jpage(1950), (1200, 700, 2000), (1400, 640, 1700), tint=WARM)
S(141, 0, jpage(1950), (1600, 500, 1300), (1600, 760, 1300), tint=WARM)
S(142, 0, jpage(1990), (1600, 480, 1300), (1600, 640, 1200), tint=WARM)
S(143, 0, jpage(2026), (1200, 700, 2000), (1500, 640, 1500), tint=COLD)
S(144, 0, jpage(2026), (1600, 500, 1300), (1600, 760, 1250), tint=COLD, fx=[SHK(1.5)])
S(145, 0, bg_close(STAIRS), CLOSE, (1200, 620, 1000), CU(LOU, "down", "closed", (0, 0.6), "worried"), WARM)
S(146, 0, landing("closed", wkw=dict(nails=False, straps=True)), (1200, 640, 2000), (1200, 640, 1600), tint=COLD)
S(147, 0, truck("h"), WIDE, (1200, 700, 1900), tint=WARM)
S(147, 0.5, truck("h"), (1100, 640, 1100), (1100, 660, 900), tint=WARM)
S(148, 0, bg_close(STAIRS), CLOSE, (1200, 620, 1000), CU(LOU, "open", "closed", (0.4, 0), "worried"), WARM)
S(149, 0, landing("closed", wkw=dict(nails=False, straps=True)), (1200, 500, 1300), (1200, 700, 1300), tint=COLD)
S(150, 0, bg_close(STAIRS), CLOSE, (1200, 620, 1000), CU(WENDELL, "half", "closed", (0.3, 0), "worried"), WARM)
S(151, 0, stairs("closed", [ON_STAIR(LOU, 1100, "open", (0, 0.6), "worried", "phone")], wkw=dict(nails=False, straps=True)), (1150, 560, 1300), (1150, 540, 1100), tint=WARM)
S(152, 0, phone([("Delivery address: 14 Pell Street.", False)], bgkey="stairs"), (1200, 1100, 1500), (1200, 1150, 1100), tint=SEP)
S(153, 0, scene(KIT_N), WIDE, (1300, 640, 1900), tint=COLD, fx=[DARK(0.8)])
S(153, 0.5, scene(LLAND), WIDE, (1200, 640, 1900), tint=COLD, fx=[DARK(0.7)])
S(154, 0, bg_close(STAIRS), CLOSE, (1200, 620, 1000), CU(LOU, "wide", "closed", (0, 0), "worried"), COLD)
# --- the doors lock
S(155, 0, stairs("closed", [ON_STAIR(LOU, 900, "wide", (0.6, -0.3), "angry")], wkw=dict(nails=False, straps=True)), (1000, 600, 1500), (1000, 600, 1300), tint=WARM)
S(156, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(BENNY, "open", "closed", (0.3, 0), "worried"), WARM)
S(157, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(LOU, "open", "open", (-0.3, 0), "angry"), WARM)
S(158, 0, foyer("p", [FY(BENNY, mv(1900, 1100), "wide", (-0.8, 0), "worried", walk=WALK(1.4, 0.8)), FY(LOU, mv(1600, 760), "wide", (-0.8, 0), "worried", walk=WALK(1.3, 0.8))]), WIDE, (1000, 640, 1900), tint=WARM)
S(158, 0.6, foyer("p", [FY(LOU, 760, "wide", (-0.8, 0), "worried", "push")]), (700, 640, 1300), (650, 640, 1150), tint=WARM)
S(159, 0, ext("l"), (1500, 700, 1700), (1550, 700, 1400), tint=NIGHT, fx=[SHK(18, 0.8), FLASH(0.0, 70)], at=SC_ROLL)
S(159, 0, bg_close(FOY), CLOSE, (1200, 620, 950), CU(LOU, "wide", "gasp", (-0.6, 0), "worried", "scared"), WARM, [SHK(5, 0.4)])
S(160, 0, foyer("p"), (530, 640, 500), (530, 640, 400), tint=WARM)
S(160, 0.5, ext("l"), (760, 880, 500), (760, 878, 360), tint=NIGHT)
S(161, 0, foyer("p"), (370, 230, 600), (370, 230, 450), tint=COLD)
S(161, 0.5, landing("closed", wkw=dict(nails=False, straps=True)), (360, 500, 900), (360, 500, 700), tint=COLD)
S(162, 0, ext("l"), WIDE, (1600, 760, 1700), tint=NIGHT)
S(163, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(LOU, "half", "closed", (0, 0.6), "worried", "phone"), WARM)
S(164, 0, phone([("You may go when the load is finished.", False)], bgkey="foyer"), (1200, 1100, 1500), (1200, 1150, 1150), tint=SEP)
S(165, 0, foyer("p", [FY(LOU, 900, "open", (0.4, 0.4), "worried", "phone"), FY(KASIA, 1300, "wide", (-0.4, 0.4), "worried", "phone")]), (1100, 640, 1500), (1100, 620, 1300), tint=WARM)
S(166, 0, phone([("You may go when the load is finished.", False), ("I know about Monday. Finish the load, and Monday goes away.", False)], bgkey="foyer"), (1200, 1050, 1600), (1200, 1100, 1250), tint=SEP)
S(167, 0, bg_close(FOY), CLOSE, (1200, 620, 950), CU(LOU, "wide", "closed", (0, 0.3), "worried"), WARM)
S(168, 0, foyer("p", [FY(WENDELL, 700, "open", (0.6, 0), "worried"), FY(BENNY_COAT, 1050, "open", (-0.4, 0), "worried", "carry"), FY(KASIA, 1400, "open", (-0.6, 0), "worried", "phone")]), WIDE, (1050, 640, 1900), tint=WARM)
S(168, 0.5, scene(PARLOR, [FY(LOU, 1500, "open", (-0.8, 0), "worried")]), (1300, 640, 1500), (1300, 620, 1300), tint=WARM)
S(169, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(WENDELL, "open", "closed", (0.4, 0), "angry"), WARM)
S(169, 0.55, bg_close(FOY), (1200, 640, 950), (1200, 620, 860), CU(WENDELL, "half", "closed", (-0.3, 0), "worried"), WARM)
# --- 3:12 AM couch (in context) + the footage
S(170, 0, stairs("closed", [CC(tenant_on=False)], wkw=dict(nails=False, straps=True)), (900, 700, 2000), (900, 720, 1700), tint=WARM)
S(170, 0.5, phone([("The couch. Bring the couch.", False), ("The couch.", False), ("The couch.", False)], bgkey="stairs"), (1200, 1000, 1600), (1200, 1050, 1300), tint=SEP)
S(171, 0, stairs("closed", [CC(tenant_on=False)], wkw=dict(nails=False, straps=True)), (700, 800, 1300), (800, 760, 1200), tint=WARM)
S(172, 0, bg_close(STAIRS), CLOSE, (1200, 620, 1000), CU(WENDELL, "half", "grim", (0.3, -0.2), "worried", "carry"), WARM)
S(172, 0.5, bg_close(STAIRS), CLOSE, (1200, 620, 1000), CU(BENNY_COAT, "half", "closed", (0.3, -0.2), "neutral", "carry"), WARM)
S(173, 0, stairs("closed", [CC(tenant_on=False)], wkw=dict(nails=False, straps=True)), (1250, 500, 1000), (1300, 460, 850), tint=WARM, fx=[DARK(0.9)])
S(174, 0, foyer("p", [FY(KASIA, 1100, "down", (0, 0.6), "worried", "phone"), FY(LOU, 1500, "open", (-0.4, 0.3), "worried")]), (1300, 640, 1500), (1300, 620, 1300), tint=COLD)
S(175, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(KASIA, "down", "closed", (0, 0.6), "worried", "phone"), COLD)
S(176, 0, bg_close(FOY), CLOSE, (1200, 620, 950), CU(KASIA, "wide", "open", (0.4, 0), "worried", "phone"), COLD)
FOOT = [REC(3, 12, 0)]
S(177, 0, stairs("closed", [CC(tenant_on=False)], dark=True), (900, 700, 1700), (900, 700, 1700), tint=COLD, fx=FOOT)
S(177, 0.5, stairs("closed", [CC(tenant_on=True)], dark=True), (950, 680, 1700), (1000, 660, 1500), tint=COLD, fx=FOOT)
S(178, 0, stairs("closed", [CC(tenant_on=True)], dark=True), (1250, 420, 900), (1280, 420, 760), tint=COLD, fx=FOOT)
S(178, 0.55, stairs("closed", [CC(tenant_on=True)], dark=True), (1200, 560, 700), (1180, 580, 560), tint=COLD, fx=FOOT)
S(179, 0, stairs("closed", [CC(tenant_on=True)], dark=True), (1200, 380, 700), (1220, 380, 560), tint=COLD, fx=FOOT)
S(180, 0, stairs("closed", [CC(tenant_on=True)], dark=True), (1330, 700, 600), (1330, 740, 480), tint=COLD, fx=FOOT)
S(181, 0, scene(DIN_P, [FY(BENNY_COAT, 1200, "open", (-0.4, 0), "neutral", "carry"), TEN(1450, 1250, 0.33, 0.85)]), (1300, 640, 1700), (1300, 620, 1500), tint=COLD, fx=[REC(12, 4, 0)])
S(181, 0.35, truck("r", [TRK_P(BENNY_COAT, 1300, "open", (0.5, 0), "neutral"), TEN(1560, 1340, 0.4, 0.85)], rack=0.0), (1400, 640, 1700), (1400, 620, 1500), tint=COLD, fx=[REC(12, 40, 0)])
S(181, 0.7, foyer("p", [FY(BENNY_COAT, 1000, "open", (0.5, 0), "neutral"), TEN(1180, 1250, 0.36, 0.9)]), (1100, 640, 1400), (1100, 620, 1200), tint=COLD, fx=[REC(10, 52, 0)])
S(182, 0, bg_close(FOY), CLOSE, (1200, 620, 950), CU(KASIA, "wide", "closed", (0, 0.4), "worried", "phone"), COLD)
S(183, 0, foyer("p", [FY(LOU, 1100, "wide", (0.8, -0.2), "worried")]), (1100, 640, 1400), (1100, 640, 1250), tint=COLD)
S(184, 0, foyer("p"), (1200, 640, 2400), (1200, 640, 2000), tint=COLD, fx=[DARK(0.85)])
# --- 75%: Benny on the stairs with the dolly
DL = lambda **k: (lambda lay, t, u: dolly_load(lay, t, **k))
S(185, 0, stairs("open_empty", dark=True, wkw=dict(nails=False)), (1000, 640, 2200), (1000, 640, 1800), tint=COLD, fx=[FL(900, 600, 900, 0.55)])
S(186, 0, stairs("open_empty", [DL(x=1100, feet=A.stair_y(1100), ang=-38)], dark=True, wkw=dict(nails=False)), (900, 640, 1500), (900, 640, 1300), tint=COLD, fx=[FL(900, 500, 900, 0.6)])
S(187, 0, stairs("open_empty", [DL(x=1100, feet=A.stair_y(1100), ang=-38)], dark=True, wkw=dict(nails=False)), (1000, 560, 1000), (1050, 560, 850), tint=COLD, fx=[FL(1000, 500, 700, 0.6)])
S(188, 0, stairs("open_empty", [DL(x=1100, feet=A.stair_y(1100), ang=-38)], dark=True, wkw=dict(nails=False)), (800, 560, 800), (780, 560, 640), tint=COLD, fx=[FL(800, 520, 600, 0.6)])
S(189, 0, stairs("open_empty", [DL(x=1100, feet=A.stair_y(1100), ang=-38)], dark=True, wkw=dict(nails=False)), (760, 780, 700), (760, 800, 560), tint=COLD, fx=[FL(760, 760, 600, 0.6)])
S(190, 0, foyer("p", [FY(LOU, 1500, "wide", (0.8, -0.5), "worried", "scared"), FY(KASIA, 1200, "wide", (0.8, -0.5), "worried", "phone")]), (1400, 640, 1500), (1400, 620, 1300), tint=COLD)
S(191, 0, bg_close(STAIRS_D), CLOSE, (1200, 620, 1000), CU(BENNY_COAT, "half", "smile", (0, 0), "neutral", "carry"), COLD, [FL(1200, 520, 800, 0.6)])
S(192, 0, bg_close(STAIRS_D), CLOSE, (1200, 640, 900), CU(BENNY_COAT, "half", "closed", (0, 0), "neutral", "carry"), COLD, [FL(1200, 520, 800, 0.6)])
S(192, 0.55, stairs("open_empty", [DL(x=1100, feet=A.stair_y(1100), ang=-38)], dark=True, wkw=dict(nails=False)), (900, 600, 1400), (900, 600, 1600), tint=COLD, fx=[FL(900, 500, 800, 0.6)])
def _nail_pile(lay, t, u):
    for k in range(30):
        x = 980 + (k * 37) % 120; y = 1250 - (k % 6) * 8; cv2.line(lay, (x, y), (x + 20, y - 6), (30, 28, 30), 5)
    cv2.line(lay, (700, 1240), (900, 1180), (226, 110, 30), 10); cv2.line(lay, (1500, 1180), (1700, 1240), (226, 110, 30), 10)
    return lay
S(193, 0, landing("open_empty", [_nail_pile], wkw=dict(nails=False)), (1200, 640, 1900), (1200, 700, 1500), tint=COLD, fx=[FL(1200, 600, 800, 0.55)])
S(194, 0, foyer("o"), (700, 640, 1500), (600, 640, 1200), tint=COLD)
S(195, 0, foyer("o"), (400, 600, 900), (400, 620, 700), tint=COLD)
S(196, 0, bg_close(FOY_O), CLOSE, (1200, 620, 1000), CU(WENDELL, "wide", "closed", (0.4, -0.3), "worried"), COLD)
# --- climax: the door, the coat, the carry up
S(197, 0, foyer("o", [FY(LOU, mv(1500, 640), "wide", (-0.8, 0), "angry", walk=WALK(1.5, 0.7))]), WIDE, (900, 640, 1900), tint=COLD)
S(197, 0.55, foyer("p", [FY(LOU, 640, "wide", (0.8, 0), "angry", "push")]), (700, 640, 1300), (700, 640, 1150), tint=COLD, fx=[SHK(4, 0.4)])
def _bottom(lay, t, u, face=0.0, coat=True, wendell=False):
    look = BENNY_COAT if coat else BENNY
    c = A.Canvas(1000, 1100); A.dolly(c, 500, 1040, 0, 1.0); dr, dm = c.done()
    paste_rot(lay, (dr, dm), 2000, 900, 0.62, -12)
    paste_rot(lay, A.tenant(face, "down", 0.9, -10, 0, 0), 2050, 760, 0.36, -12)
    F_(look, 1700, 1250, 0.36, "half" if coat else "wide", "closed", (0.6, -0.2), "neutral" if coat else "worried", pose="carry")(lay, t, u)
    if wendell: F_(WENDELL, 1450, 1255, 0.36, "open", "closed", (0.6, -0.2), "worried", pose="push")(lay, t, u)
    return lay
BT = lambda **k: (lambda lay, t, u: _bottom(lay, t, u, **k))
S(198, 0, foyer("p", [BT()]), (1700, 640, 1500), (1750, 620, 1300), tint=COLD)
S(199, 0, foyer("p", [BT()]), (2020, 420, 800), (2020, 420, 650), tint=COLD, fx=[FL(2000, 420, 600, 0.6)])
S(200, 0, face_close(lambda t: min(1, max(0, (t - L(200)) / 2.5))), (1200, 700, 1500), (1200, 760, 1000), tint=COLD, fx=[FL(1200, 700, 700, 0.6), SHK(2)])
S(201, 0, foyer("p", [BT(wendell=True)]), (1600, 640, 1500), (1600, 620, 1300), tint=COLD)
S(202, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(WENDELL, "open", "closed", (0.4, 0), "worried", "push"), COLD)
S(203, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(BENNY_COAT, "half", "closed", (0, 0.6), "neutral", "carry"), COLD)
S(203, 0.55, foyer("p", [BT()]), (1700, 1000, 800), (1700, 1000, 600), tint=COLD)
S(204, 0, bg_close(FOY), CLOSE, (1200, 620, 950), CU(BENNY, "wide", "gasp", (0, 0), "worried", "scared"), COLD, [SHK(6, 0.6)])
def _coat_floor(lay, t, u):
    c = A.Canvas(700, 300); c.shape([(40, 220), (200, 120), (420, 100), (660, 160), (620, 260), (300, 280), (60, 270)], A.HERR, 2.2); r, m = c.done()
    A.paste_sprite(lay, (r, m), 1300, 1150); return lay
S(205, 0, foyer("p", [BT(coat=False, wendell=True), _coat_floor]), (1600, 700, 1600), (1600, 700, 1400), tint=COLD, fx=[SHK(4, 0.5)])
S(206, 0, foyer("p", [BT(coat=False, wendell=True), _coat_floor, FY(LOU, 700, "wide", (0.8, 0), "worried"), FY(KASIA, 1000, "wide", (0.8, 0), "worried", "phone")]), WIDE, (1300, 640, 2200), tint=COLD)
S(207, 0, jpage(1931), (1600, 760, 1200), (1600, 760, 1000), tint=WARM)
S(208, 0, stairs("open_empty", dark=True, wkw=dict(nails=False)), (1100, 700, 2000), (1400, 400, 1300), tint=COLD, fx=[FL(1300, 500, 900, 0.6)])
S(209, 0, bg_close(FOY), CLOSE, (1200, 620, 1000), CU(LOU, "open", "open", (0.3, 0), "angry"), COLD)
UP = lambda x, extra=(): (lambda lay, t, u: _carry_up(lay, t, x(u) if callable(x) else x))
def _carry_up(lay, t, x):
    F_(LOU, x + 300, A.stair_y(x + 300) + 6, 0.28, "wide", "closed", (-0.6, -0.4), "angry", pose="lift")(lay, t, 0)
    dolly_load(lay, t, x, A.stair_y(x), -38, benny=True, up=True)
    F_(WENDELL, x - 120, A.stair_y(x - 120) + 6, 0.28, "closed" if x > 1000 else "half", "grim", (0.6, -0.4), "worried", pose="lift")(lay, t, 0)
    return lay
S(210, 0, stairs("open_empty", [UP(mv(700, 760))], dark=True, wkw=dict(nails=False)), (900, 640, 1800), (950, 620, 1600), tint=COLD, fx=[FL(1000, 600, 900, 0.6)])
S(210, 0.5, bg_close(STAIRS_D), CLOSE, (1200, 620, 1000), CU(WENDELL, "half", "grim", (0.4, -0.3), "worried", "lift"), COLD, [FL(1200, 520, 800, 0.6)])
S(211, 0, stairs("open_empty", [UP(mv(760, 840))], dark=True, wkw=dict(nails=False)), (1000, 600, 1500), (1050, 560, 1300), tint=COLD, fx=[FL(1000, 520, 900, 0.6), SHK(1.5)])
def _sleeve_spindle(lay, t, u):
    c = A.Canvas(800, 500); A._sleeve(c, (60, 120), (600, 300), 110, 90, A.WOOL); A.wire_hand(c, (620, 310), -40, 1.0, 0.9, 0.9); r, m = c.done()
    A.paste_sprite(lay, (r, m), 820, 520); return lay
S(212, 0, stairs("open_empty", [UP(840), _sleeve_spindle, ON_STAIR(KASIA, 600, "wide", (0.8, -0.4), "angry", "lift")], dark=True, wkw=dict(nails=False)), (1000, 640, 1500), (1000, 620, 1300), tint=COLD, fx=[FL(1000, 520, 900, 0.6), SHK(3)])
S(213, 0, stairs("open_empty", [UP(mv(840, 1000))], dark=True, wkw=dict(nails=False)), (1050, 560, 1100), (1100, 520, 950), tint=COLD, fx=[FL(1050, 520, 800, 0.6)])
S(213, 0.5, bg_close(STAIRS_D), CLOSE, (1200, 620, 950), CU(WENDELL, "closed", "grim", (0, 0), "worried", "lift"), COLD, [FL(1200, 520, 800, 0.6), SHK(3, 0.4)])
S(214, 0, landing("open", [LAND_P(LOU, 1800, "wide", (-0.8, -0.2), "angry", "push"), LAND_P(BENNY, 560, "wide", (0.8, -0.2), "worried", "push")], wkw=dict(nails=False, tenant_in=True)), (1200, 640, 2200), (1200, 640, 1900), tint=COLD, fx=[FL(1200, 600, 900, 0.6), SHK(3)])
S(215, 0, landing("closed", [LAND_P(LOU, 1200, "wide", (0, -0.2), "angry", "push", feet=1360, sc=0.5)], wkw=dict(nails=False)), (1200, 640, 1600), (1200, 640, 1300), tint=COLD, fx=[SHK(8, 0.5)])
S(216, 0, bg_close(LAND, True), CLOSE, (1200, 620, 950), CU(LOU, "wide", "closed", (0, 0), "worried", "push"), COLD, [SHK(3)])
S(217, 0, jpage(1990), (1600, 480, 1100), (1600, 520, 950), tint=WARM)
S(218, 0, landing("closed", [LAND_P(LOU, 1200, "open", (0, 0), "worried", "push", feet=1360, sc=0.5)], wkw=dict(nails=False)), (1200, 700, 1900), (1200, 700, 1700), tint=COLD)
S(219, 0, bg_close(LAND, True), CLOSE, (1200, 620, 1000), CU(LOU, "open", "open", (0.4, 0), "angry", "push"), COLD)
S(220, 0, bg_close(LAND, True), CLOSE, (1200, 620, 1000), CU(BENNY, "wide", "closed", (-0.4, 0), "worried"), COLD)
S(221, 0, bg_close(LAND, True), CLOSE, (1200, 640, 950), CU(LOU, "open", "smile", (0.4, 0), "worried", "push"), COLD)
S(222, 0, ext("n", [EXT_P(BENNY, mv(1500, 900), 1230, "open", (-0.6, 0), "worried", "carry", walk=WALK(1.3)), EXT_P(KASIA, mv(1650, 1100), 1250, "open", (-0.6, 0), "worried", "carry", walk=WALK(1.2)), EXT_P(WENDELL, mv(1400, 1250), 1200, "half", (-0.6, 0), "worried", "carry", walk=WALK(0.6))]), (1200, 760, 1700), (1150, 760, 1500), tint=NIGHT)
S(223, 0, landing("closed", [LAND_P(LOU, 1200, "open", (0, 0), "worried", "push", feet=1360, sc=0.5)], wkw=dict(nails=False)), (1200, 640, 2400), (1200, 640, 2000), tint=COLD, fx=[DARK(0.9)])
# --- holding the door; the last hour; BIG SCARE
S(224, 0, landing("closed", [LAND_P(LOU, 1200, "half", (0, 0), "worried", "push", feet=1360, sc=0.5)], wkw=dict(nails=False)), (1200, 640, 1500), (1200, 640, 1300), tint=COLD)
S(225, 0, bg_close(LAND, True), CLOSE, (1200, 620, 1000), CU(LOU, "half", "closed", (0, 0.4), "worried", "push"), COLD)
S(226, 0, phone([("Lourdes.", False)], bgkey="land"), (1200, 1100, 1500), (1200, 1150, 1200), tint=SEP)
S(227, 0, phone([("Lourdes.", False), ("Let me out, and Monday goes away.", False)], bgkey="land"), (1200, 1100, 1400), (1200, 1150, 1200), tint=SEP)
S(228, 0, phone([("Lourdes.", False), ("Let me out, and Monday goes away.", False), ("Let me out, and the truck is yours forever. I pay in gold. Ask Edda's mother.", False)], bgkey="land"), (1200, 1050, 1500), (1200, 1100, 1250), tint=SEP)
S(229, 0, foyer("pile", [FY(KASIA, mv(500, 900), "open", (0.6, 0), "worried", "carry", walk=WALK(1.2))]), (1100, 640, 1900), (1100, 640, 1700), tint=WARM)
S(229, 0.5, foyer("pile", [FY(WENDELL, mv(500, 800), "half", (0.6, 0), "worried", "carry", walk=WALK(0.5))]), (900, 640, 1500), (900, 640, 1300), tint=WARM)
S(230, 0, landing("closed", [LAND_P(LOU, 1200, "open", (0, 0), "worried", "push", feet=1360, sc=0.5)], wkw=dict(nails=False)), (1200, 640, 1700), (1200, 640, 1500), tint=COLD)
S(231, 0, landing("closed", wkw=dict(nails=False)), (1200, 500, 900), (1200, 520, 760), tint=COLD)
S(232, 0, bg_close(LAND, True), CLOSE, (1200, 620, 1000), CU(LOU, "open", "closed", (0, 0.2), "worried", "push"), COLD)
S(233, 0, fingers_ins(0.0, lou_hand=True), (1250, 600, 1800), (1250, 600, 1500), tint=COLD, fx=[FL(1250, 560, 800, 0.55)])
S(234, 0, fingers_ins(lambda t: min(1, max(0, (t - L(234)) / 4.0)), lou_hand=True), (1250, 600, 1500), (1300, 620, 1100), tint=COLD, fx=[FL(1300, 600, 700, 0.55)])
S(235, 0, fingers_ins(1.0, lou_hand=True), (1300, 620, 1100), (1300, 620, 950), tint=COLD, fx=[FL(1300, 600, 600, 0.5), DARK(lambda u: 1 - 0.3 * u)])
def big_scare(t):
    """the doors burst an inch, the porcelain face jams into the gap at Lou, wire fingers spring out around her wrist"""
    u = (t - SC_BIG) / 2.4; k = ease(min(1, u * 4))
    lay = (LAND * 0.32).astype(np.uint8)
    X.put_actor(lay, A.wardrobe("closed", nails=False), 1200 - 360 * 2.6, 2600 - 1460 * 2.6 + 500, 2.6, shadow=0)
    gap = int(40 + 160 * k); cv2.rectangle(lay, (1200 - gap // 2, 0), (1200 + gap // 2, SH), (6, 5, 8), -1)
    c = A.Canvas(SW, SH); A.face_plate(c, 1200, 620, 1.7 + 0.5 * k, 0.75 * k, -8 * k, 0.6 * k)
    for s_ in (-1, 1): A.wire_hand(c, (1200 + s_ * gap * 0.4, 700), s_ * (40 + 60 * k), 1.6 + 0.8 * k, 0.5 * (1 - k) + 0.2, 1.2)
    r, m = c.done(); lay = K.blend(lay, r, m)
    return lay
big_scare.atm = None
S(235, 0, big_scare, (1200, 640, 1700), (1200, 620, 1300), tint=COLD, fx=[SHK(30, 1.0), FLASH(0.08, 150), CHROMA(10), DARK(lambda u: 1.0 if u < 0.85 else (1 - u) / 0.15)], at=SC_BIG)
S(236, 0, landing("closed", [LAND_P(LOU, 1200, "wide", (0, -0.2), "angry", "push", feet=1360, sc=0.5)], wkw=dict(nails=False)), (1200, 640, 1500), (1200, 640, 1300), tint=COLD, fx=[SHK(7)])
S(236, 0.5, bg_close(LAND, True), CLOSE, (1200, 620, 950), CU(LOU, "wide", "open", (0, 0), "angry", "push"), COLD, [SHK(4)])
S(237, 0, landing("closed", [LAND_P(LOU, 1200, "closed", (0, 0), "worried", "push", feet=1360, sc=0.5)], wkw=dict(nails=False)), (1200, 640, 2100), (1200, 640, 1700), tint=COLD, fx=[SHK(2)])
# --- dawn
S(238, 0, landing("closed", [LAND_P(LOU, 1200, "half", (0, 0), "worried", "push", feet=1360, sc=0.5)], dawn=True, wkw=dict(nails=False)), (700, 640, 1900), (900, 640, 1700), tint=MORN)
S(239, 0, fingers_ins(lambda t: max(0.0, 1 - (t - L(239)) / 3.0), dark=False, lou_hand=True), (1300, 620, 1200), (1250, 620, 1500), tint=MORN)
S(240, 0, landing("closed", [LAND_P(LOU, 1650, "open", (-0.8, -0.2), "angry", "carry"), LAND_P(KASIA, 600, "open", (0.8, -0.2), "worried", "phone")], dawn=True, wkw=dict(nails=True)), (1200, 640, 2200), (1200, 640, 1900), tint=MORN)
S(240, 0.5, landing("closed", dawn=True, wkw=dict(nails=True)), (1000, 500, 800), (1400, 900, 800), tint=MORN)
S(241, 0, ext("d"), WIDE, (900, 760, 1600), tint=MORN)
S(241, 0.5, ext("d"), (700, 800, 700), (700, 800, 520), tint=MORN)
S(242, 0, foyer("pile"), WIDE, (1200, 700, 2000), tint=MORN)
S(243, 0, foyer("pile"), (420, 1100, 700), (420, 1100, 520), tint=MORN)
S(243, 0.5, env(True), (1200, 700, 1900), (1200, 820, 1300), tint=MORN)
S(244, 0, foyer("pile", [FY(WENDELL, 900, "half", (0.6, 0.3), "worried"), FY(KASIA, 1300, "open", (-0.6, 0.3), "angry", "phone")]), (1100, 640, 1500), (1100, 620, 1300), tint=MORN)
S(245, 0, foyer("pile", [FY(LOU, 600, "down", (0, 0.8), "neutral", "carry")]), (600, 700, 1100), (600, 700, 950), tint=MORN)
S(246, 0, bg_close(FOY_PILE), CLOSE, (1200, 620, 1000), CU(LOU, "half", "closed", (0, 0.4), "neutral"), MORN)
# --- epilogue
S(247, 0, ext("d"), (1900, 640, 1500), (1800, 640, 1300), tint=MORN)
S(248, 0, phone([("2.1M views", False), ("this is SO fake lol", False), ("ok but who is the fourth guy", False), ("are you guys booking for January?", False)], bgkey="kit"), (1200, 900, 1700), (1200, 1000, 1400), tint=SEP)
S(248, 0.55, scene(KIT_M, [FY(LOU, 1300, "open", (-0.3, 0), "neutral", "phone", feet=1250, sc=0.38)]), (1300, 640, 1600), (1300, 620, 1400), tint=MORN)
S(249, 0, bg_close(KIT_M), CLOSE, (1200, 620, 1000), CU(WENDELL, "half", "smile", (0.3, 0), "neutral", "phone"), MORN)
S(250, 0, cab([P_(LOU, 640, 560, 0.62, "open", "closed", (0.3, -0.1), "neutral"), P_(BENNY, 1760, 600, 0.6, "closed", "closed", (0, 0), "neutral")]), WIDE, (1200, 640, 2000), tint=MORN)
def _benny_coat_sleep(lay, t, u):
    person(lay, BENNY, 1760, 600, 0.6, t, "closed", "closed", (0, 0), "neutral", "idle", None, 0.9)
    c = A.Canvas(800, 700); c.shape([(60, 100), (700, 60), (760, 640), (40, 680)], A.HERR, 2.4); c.shape([(380, 70), (460, 70), (440, 640), (360, 650)], A.HERR_D, 1.4)
    for k in range(3): c.ell((380, 200 + k * 140, 410, 230 + k * 140), (40, 34, 30), 1.2)
    r, m = c.done(); A.paste_sprite(lay, (r, m), 1400, 760); return lay
S(250, 0.55, cab([P_(LOU, 640, 560, 0.62, "wide", "closed", (0.8, 0), "worried"), _benny_coat_sleep]), (1500, 700, 1300), (1600, 720, 1000), tint=MORN)
S(251, 0, cab([_benny_coat_sleep]), (1760, 800, 900), (1760, 820, 700), tint=MORN)
S(252, 0, bg_close(CAB_BG), CLOSE, (1200, 620, 1000), CU(LOU, "wide", "closed", (0.6, 0), "worried"), MORN)
S(253, 0, cab([P_(LOU, 640, 560, 0.62, "open", "closed", (0, 0), "angry")]), WIDE, (900, 640, 1700), tint=MORN)
S(254, 0, scene(KIT_N, [FY(LOU, 1300, "half", (0.6, 0.4), "neutral", "phone", feet=1250, sc=0.38)]), (1300, 640, 1500), (1300, 620, 1300), tint=WARM)
S(255, 0, phone([("Rush job. Next Friday. Triple your rate. Cash.", False)], bgkey="kit"), (1200, 1000, 1600), (1200, 1050, 1350), tint=SEP)
S(256, 0, clip(1, 0, 0, True), (1200, 700, 1900), (1050, 520, 900), tint=WARM)
S(257, 0, phone([("Rush job. Next Friday. Triple your rate. Cash.", False), ("Pickup address: 14 Pell Street.", False)], bgkey="kit"), (1200, 1050, 1400), (1200, 1100, 1150), tint=SEP)
S(258, 0, bg_close(KIT_N), CLOSE, (1200, 620, 1000), CU(LOU, "open", "closed", (0, 0.2), "worried"), WARM)
S(259, 0, louland([F_(LOU, mv(2300, 1900), 1330, 0.42, "open", "closed", (-0.8, 0), "worried", walk=WALK(0.7))], nails=False), (1600, 640, 1900), (1500, 640, 1700), tint=COLD)
S(260, 0, louland(nails=False), (1200, 640, 2400), (1200, 600, 1700), tint=COLD)
S(260, 0.5, louland(nails=False), (1200, 300, 1300), (1200, 700, 1300), tint=COLD)
S(261, 0, louland(nails=False), (1050, 500, 800), (1350, 900, 800), tint=COLD)
S(262, 0, louland(state="inch", nails=False), (1200, 640, 1700), (1210, 640, 1100), tint=COLD)
S(262, 0, louland(state="inch", nails=False, fingers=lambda t: min(1, max(0, (t - SC_DRIFT - 0.6) / 1.8))), (1210, 640, 1100), (1210, 640, 900), tint=COLD, at=SC_DRIFT)
S(263, 0, louland(state="inch", nails=False, fingers=1.0), (1210, 700, 1500), (1210, 700, 1700), tint=COLD, fx=[DARK(0.75)])

SHOTS.sort(key=lambda s: s[0]); STARTS = [s[0] for s in SHOTS]
MAXSEG = 6.0
RAIN = np.random.default_rng(4).random((420, 3))
def rain(fr, t, k=1.0, slant=0.25):
    for j in range(int(420 * k)):
        x = int((RAIN[j, 0] * W + t * 300 * slant) % W); y = int((RAIN[j, 1] * H + t * (900 + 700 * RAIN[j, 2])) % H); L_ = 18 + int(26 * RAIN[j, 2])
        cv2.line(fr, (x, y), (x - int(L_ * slant), y + L_), (186, 196, 210), 1, cv2.LINE_AA)
    return fr
def windshield(fr, t):
    fr = rain(fr, t, 0.5, 0.05)
    for j in range(60):
        x = int(RAIN[j, 0] * W); y = int((RAIN[j, 1] * H * 0.75 + t * 30 * RAIN[j, 2]) % (H * 0.75)); cv2.circle(fr, (x, y), 3 + int(RAIN[j, 2] * 4), (170, 180, 196), 1, cv2.LINE_AA)
    return fr

def render(t):
    if TITLE[0] <= t < TITLE[1]: return K.finish(A.title_card(t - TITLE[0]), t)
    if t >= END0: return K.finish(end_card(t - END0), t)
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
    atm = getattr(layer, "atm", None)
    if atm == "rain": fr = rain(fr, t)
    elif atm == "windshield": fr = windshield(fr, t)
    elif atm == "rain_out": fr = rain(fr, t, 0.25)
    for f in fx: fr = f(fr, t, u)
    fr = X.film(fr); fr = X.moody(fr, dark=0.38); fr = X.bloom(fr)
    if t - t0 < 0.2 and k > 0 and not any(abs(t0 - s) < 0.06 for s in (SC_EARLY, SC_FAKE, SC_OPEN, SC_ROLL, SC_BIG, SC_SLAM - 0.05)): fr = fade(fr, 0.35 + 0.65 * (t - t0) / 0.2)
    fr = pill(fr, t, *SUB1, 1); fr = pill(fr, t, *SUB2, 2)
    if COMMENT[0] <= t < END0:
        rgb, m = _comment(); kk = min(1, (t - COMMENT[0]) / 0.4); A.paste_sprite(fr, (rgb, m), 0, 40, kk)
    show = not any(a_ <= t < b_ for a_, b_ in NO_SUBS)
    return K.finish(fr, t, SUBS if show else None)

def scenes():
    out, a = [], 0.0
    for s in [x for x in STARTS if x > 1]:
        if s - a >= 45: out.append((a, s)); a = s
    out.append((a, END0)); out.append((END0, DUR)); return out

def audio(path="long4_audio.wav", a0=0.0, a1=None):
    from mix import Mix
    import bed4
    m = Mix(DUR, 41); m.t = None
    bed4.build(m, globals())
    vo = np.load("long4vo/vo.npy"); vo = np.concatenate([np.zeros(int(OFF * 48000), np.float32), vo]); np.save("long4vo/vo_off.npy", vo)
    m.write("long4vo/vo_off.npy", path)

if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        ts = [min(SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END0, s[0] + 1.3) - 0.05 for i, s in enumerate(SHOTS)]
        a0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; a1 = int(sys.argv[3]) if len(sys.argv) > 3 else len(ts)
        for a in range(a0, min(a1, len(ts)), 40): K.contact(render, ts[a:min(a + 40, a1)], f"sheet_{a // 40}.jpg")
        print(len(SHOTS), "shots", DUR)
    elif sys.argv[1] == "stills": K.contact(render, [float(x) for x in sys.argv[2:]], "stills.jpg")
    elif sys.argv[1] == "times":
        print(json.dumps(dict(DUR=DUR, END0=END0, SC_EARLY=SC_EARLY, SC_FAKE=SC_FAKE, SC_OPEN=SC_OPEN, SC_SLAM=SC_SLAM, SC_ROLL=SC_ROLL, SC_BIG=SC_BIG, SC_DRIFT=SC_DRIFT, GRIM=GRIM_T, SUB1=SUB1, SUB2=SUB2, TITLE=TITLE), indent=0))
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "chunk":   # render one scene chunk in this (fresh) process
        sc = scenes(); i = int(sys.argv[2]); a, b = sc[i]; os.makedirs("long4work", exist_ok=True)
        K._enc_worker(render, [(i, a, b)], "long4work")
    elif sys.argv[1] == "nscenes": print(len(scenes()))
    elif sys.argv[1] == "mux":
        sc = scenes()
        with open("long4work/list.txt", "w") as lst:
            for i in range(len(sc)): lst.write(f"file '{os.path.abspath(f'long4work/s{i}.mp4')}'\n")
        import subprocess
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "long4work/list.txt", "-c", "copy", "long4work/silent.mp4"], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "long4work/silent.mp4", "-i", "long4_audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "out/long4_master.mp4"], check=True)
    elif sys.argv[1] == "test":
        a, b = float(sys.argv[2]), float(sys.argv[3])
        K.encode_par(render, [(a, (a + b) / 2), ((a + b) / 2, b)], "long4test", "out/test.mp4", "long4_audio.wav", jobs=2)
    else:
        print("scenes", scenes(), flush=True)
        K.encode_par(render, scenes(), "long4work", "out/long4_master.mp4", "long4_audio.wav", jobs=2)
