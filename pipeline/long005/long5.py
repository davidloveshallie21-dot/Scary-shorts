"""Long #5: STAY OUT OF THE LIGHT (CANDLEGRIM · TALE #005, official realtoon style, landscape).
usage: python3 long5.py sheet [a b] | stills t.. | times | audio | chunk i | nscenes | mux | test a b"""
import sys, os, math, json, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R
import long5art as A
import lowbody as LB
from long5art import SW, SH, DELLA, MILES, VITA, VANE

OFF = 0.6
LINES = json.load(open("long5_lines.json"))
TL, SUBS = K.build_subs("long5vo/timeline.json", offset=OFF)
LN = TL["lines"]; NL = len(LN)
VOICE = [l[4] for l in LINES]
def L(i): return LN[i]["start"] + OFF
def E(i): return LN[i]["end"] + OFF
SPEECH = X.Speech(np.load("long5vo/vo.npy"), offset=OFF)
STARTS_V = [(L(i), E(i), VOICE[i]) for i in range(NL)]
def speaking(who, t):
    for a, b, v in STARTS_V:
        if a <= t < b: return v == who
    return False

# ---- key times
TITLE = (E(8) + 0.25, L(9) - 0.2)
SC_LENS = E(75) + 0.35          # face inside the lens (prism_shriek)
SC_ON = E(89) + 0.05            # the light comes on (lens_grind starts at L(88))
SC_VANE = E(102) + 0.45         # Vane kept on the path (shadow_sear)
SC_FAKE = L(123) + 1.6          # headlights across the kitchen (truck_arrive) - fake-out
SC_SURGE = E(166) + 0.15        # every light on the island comes on (grid_surge)
SC_SLIP = E(186) - 0.2          # Vita's arm into the light (no hit: silence + heartbeat)
SC_BIG = E(205) + 0.3           # its face bursts out of the lens at Miles (lens_burst)
SC_DELLA = E(209) + 0.2         # Della steps into the light (reverse_swell, whiteout)
SC_DARK = E(212) + 0.1          # last curtain shut
SC_LAMP = E(235) + 0.35         # the desk lamp clicks on by itself (lamp_click)
END0 = L(240) - 0.4; DUR = max(E(240) + 3.0, END0 + 20.0)
COMMENT = (L(239) - 0.2, END0)
SUB1 = (L(9) + 0.3, E(9) + 0.6)
SUB2 = (L(127) - 0.2, L(127) + 6.5)                     # mid-video lower third (quiet beat after Vita arrives)
NO_SUBS = [(SC_LENS - 0.1, SC_LENS + 1.6), (SC_VANE - 0.05, SC_VANE + 1.2), (SC_BIG - 0.05, SC_BIG + 2.0), (SC_DELLA, SC_DELLA + 2.0), TITLE, COMMENT]
GRIM_T = (L(34) + 0.3, L(34) + 1.6)
BEAM_PER = 20.0

# ---------------------------------------------------------------- sets (built once)
ENR = lambda im, a=0.3: X.enrich_set(im, a)
VIL_D, VIL_L, VIL_DAWN = ENR(A.build_village("dark")), ENR(A.build_village("lit")), ENR(A.build_village("dawn"))
PT_BRICK = ENR(A.build_point("day", bricked=True))
PT_DUSK, PT_N, PT_DAWN, PT_DAY = ENR(A.build_point("dusk")), ENR(A.build_point("night")), ENR(A.build_point("dawn")), ENR(A.build_point("day"))
FER_F, FER_I = ENR(A.build_ferry("fog")), ENR(A.build_ferry("island"))
APT, BEDR, BEDR_L = ENR(A.build_apartment("kitchen")), ENR(A.build_apartment("bedroom")), ENR(A.build_apartment("bedroom", True))
COT_D, COT_N, COT_G = ENR(A.build_cottage("day")), ENR(A.build_cottage("night")), ENR(A.build_cottage("coat_gone"))
for _im in (COT_D, COT_N, COT_G):
    _x, _y, _w, _h = A.PHOTO_SLOT; _im[_y:_y + _h, _x:_x + _w] = (cv2.resize(A.photo1986(), (_w, _h), interpolation=cv2.INTER_AREA) * (1.0 if _im is COT_D else 0.6)).astype(np.uint8)
WAT_L, WAT_D, WAT_A, WAT_A5 = ENR(A.build_watch(True)), ENR(A.build_watch(False)), ENR(A.build_watch(True, "adult")), ENR(A.build_watch(True, "adult", True))
WAT_DAWN = ENR((A.build_watch(False, "adult") * 1.5).clip(0, 255).astype(np.uint8))
STU, STU_D = ENR(A.build_stairs_up(True)), ENR(A.build_stairs_up(False))
CELLAR = ENR(A.build_cellar())
LAN_SUN0, LAN_SUN, LAN_GRAY = ENR(A.build_lantern("sunset", 1)), ENR(A.build_lantern("sunset", 0, rainbow=True)), ENR(A.build_lantern("gray", 0))
LAN = {n: ENR(A.build_lantern("night", n, lit=(n < 8))) for n in (5, 6, 7, 8)}
LAN_DAWN = ENR(A.build_lantern("dawn", 8))
GRIM = A.grim_sprite("grim-peek-edge.png", 230, (0.62, 0.62, 0.66))

# ---------------------------------------------------------------- characters
PETE = R.Look(female=False, skin=R.SKIN_TONES["light"], hair=(160, 158, 156), hair_style="short", beard=(170, 168, 164), cap=(60, 80, 70), top=(70, 90, 80), top_style="jacket",
              build="heavy", age=66)
WHO = {id(DELLA): "della", id(MILES): "miles", id(VITA): "vita", id(VANE): "vane"}
PH = {id(DELLA): 2.2, id(MILES): 0.9, id(VITA): 3.1, id(VANE): 1.7, id(PETE): 0.4}
HGT = {id(DELLA): 0.95, id(MILES): 1.0, id(VITA): 0.93, id(VANE): 1.02, id(PETE): 0.96}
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
LEGS = {id(DELLA): LB.Legs((40, 44, 52), (60, 44, 34), "jeans", shoe_kind="boot"), id(MILES): LB.Legs((50, 60, 86), (230, 230, 226), "jeans", shoe_kind="sneaker"),
        id(VITA): LB.Legs((34, 36, 44), (40, 34, 30), "pants", shoe_kind="boot"), id(VANE): LB.Legs((60, 58, 62), (40, 30, 26), "pants", shoe_kind="lace"),
        id(PETE): LB.Legs((70, 70, 60), (50, 40, 30), "pants", shoe_kind="boot")}
def F_(look, x, feet, sc, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", walk=None, pose="idle", alpha=1.0):
    who = WHO.get(id(look)); ph = PH.get(id(look), 0.5); hk = HGT.get(id(look), 1.0)
    def f(lay, t, u):
        g = lambda v: v(u) if callable(v) else v
        xx, ff, s_ = g(x), g(feet), g(sc) * hk; e = X.blink_eyes(g(eyes), t, ph); mo = g(mouth)
        if who and speaking(who, t): mo = SPEECH.mouth(t, ("closed", "talk", "open"))
        phs = walk(u, t) if callable(walk) else walk
        if phs is not None: phs = round(phs / (2 * math.pi) * 16) * (2 * math.pi) / 16
        spr = LB.full_body(look, LEGS[id(look)], phs, e, mo, tuple(g(lk)), g(brows), g(pose))
        X.put_actor(lay, spr, xx - 500 * s_, ff - 2440 * s_, s_, X.breath(t, ph) if phs is None else (1, 1, 0, 0), g(alpha), shadow=0.4)
        return lay
    f.person = True; return f
def WALK(rate=0.9, until=1.0): return lambda u, t: (t * 2 * math.pi * rate) if u < until else None
def mv(a, b, until=1.0): return lambda u: lerp(a, b, ease(min(1, u / until)))

def BM(x, feet, sc, face=0.0, reach=0.0, alpha=1.0, glow_k=1.0, rags=True):
    """the Bright Man standing (feet at the floor line)"""
    def f(lay, t, u):
        g = lambda v: v(u) if callable(v) else v
        spr = A.bright_man(round(g(face), 1), round(g(reach), 1), glow_k, rags)
        X.put_actor(lay, spr, g(x) - A.BW / 2 * sc, g(feet) - A.BFLOOR * sc, sc, (1, 1, 0, 0), g(alpha), shadow=0.0)
        return lay
    return f

def paste_rot(dst, spr, cx, cy, sc, ang, alpha=1.0):
    rgb, m = spr; h, w = m.shape; nw, nh = int(w * sc), int(h * sc)
    rgb = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_AREA); m = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA)
    D = int(math.hypot(nw, nh)) + 4; M = cv2.getRotationMatrix2D((nw / 2, nh / 2), ang, 1.0); M[0, 2] += (D - nw) / 2; M[1, 2] += (D - nh) / 2
    A.paste_sprite(dst, (cv2.warpAffine(rgb, M, (D, D)), cv2.warpAffine(m, M, (D, D))), cx - D / 2, cy - D / 2, alpha)

# ---------------------------------------------------------------- beam helpers
def beam_wedge(lay, apex, ang, half=4.5, k=0.55, length=3600):
    """additive soft lighthouse beam (a wedge from apex at angle ang degrees, 0 = pointing right, 90 = down) in layer space"""
    h, w = lay.shape[:2]; q = 4
    m = np.zeros((h // q + 1, w // q + 1), np.float32)
    a0, a1 = math.radians(ang - half), math.radians(ang + half)
    pts = np.array([(apex[0] / q, apex[1] / q), ((apex[0] + math.cos(a0) * length) / q, (apex[1] + math.sin(a0) * length) / q), ((apex[0] + math.cos(a1) * length) / q, (apex[1] + math.sin(a1) * length) / q)], np.int32)
    cv2.fillConvexPoly(m, pts, 1.0); m = cv2.GaussianBlur(m, (0, 0), 6); cv2.circle(m, (int(apex[0] / q), int(apex[1] / q)), 10, 1.0, -1)
    m = cv2.resize(m, (w, h))[..., None] * k
    lay[:] = np.clip(lay.astype(np.float32) * (1 + m * 0.4) + m * np.array([255, 248, 214], np.float32), 0, 255).astype(np.uint8)
    return lay
def sweep_ang(t, t0, a_from=200, a_to=-20, dur=3.0):
    """beam angle for a sweep starting at t0 (repeats every BEAM_PER s); None when it is pointing away"""
    dt = (t - t0) % BEAM_PER
    if dt > dur: return None
    return lerp(a_from, a_to, dt / dur)
def band(fr, t, t0, dur=1.3, k=0.75, per=BEAM_PER, slant=0.3):
    """an interior sweep: a soft white band slides across the frame (the beam through the windows)"""
    dt = (t - t0) % per if per else t - t0
    if dt < 0 or dt > dur: return fr
    x = lerp(-500, W + 500, dt / dur); yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
    b = np.clip(1 - np.abs(xx - x + (yy - H / 2) * slant) / 260.0, 0, 1) ** 1.5
    b = cv2.resize(b, (W, H))[..., None] * k
    return np.clip(fr.astype(np.float32) * (1 + b * 0.5) + b * np.array([255, 246, 214]), 0, 255).astype(np.uint8)
def BAND(t0, dur=1.3, k=0.75, per=BEAM_PER): return lambda fr, t, u: band(fr, t, t0, dur, k, per)
def lantern_glow(lay, pos, k=1.0):
    return A.glow_at(lay, [pos], 60, (255, 248, 214), k)

# ---------------------------------------------------------------- layer builders
def scene(img, chars=(), atm=None, post=None):
    def f(t):
        lay = img.copy()
        for c in chars: c(lay, t, 0)
        if post: post(lay, t)
        return lay
    f.atm = atm; return f
def village(kind="d", chars=(), beam=None, post=None):
    """beam = t0 of a sweep (repeats every 20 s) or a callable t->angle"""
    base = {"d": VIL_D, "l": VIL_L, "dawn": VIL_DAWN}[kind]
    def f(t):
        lay = base.copy()
        for c in chars: c(lay, t, 0)
        if post: post(lay, t)
        if beam is not None:
            a = beam(t) if callable(beam) else sweep_ang(t, beam, 185, 100, 4.0)
            lay = lantern_glow(lay, A.LH_VILLAGE, 1.0)
            if a is not None: beam_wedge(lay, A.LH_VILLAGE, a, 5.0, 0.5)
        return lay
    f.atm = None; return f
def point(kind="n", chars=(), beam=None, post=None, lit=None):
    base = {"dusk": PT_DUSK, "n": PT_N, "dawn": PT_DAWN, "day": PT_DAY}[kind]
    def f(t):
        lay = base.copy()
        for c in chars: c(lay, t, 0)
        if post: post(lay, t)
        if beam is not None or lit:
            lay = lantern_glow(lay, A.LH_POINT, 1.2)
            if beam is not None:
                a = beam(t) if callable(beam) else sweep_ang(t, beam, 200, 60, 3.0)
                if a is not None: beam_wedge(lay, A.LH_POINT, a, 5.0, 0.55)
        return lay
    f.atm = None; return f
def cot(kind="n", chars=(), post=None):
    base = {"d": COT_D, "n": COT_N, "g": COT_G}[kind]
    return scene(base, chars, None, post)
def watch(kind="l", chars=(), post=None, hatch_open=False):
    base = {"l": WAT_L, "d": WAT_D, "a": WAT_A, "a5": WAT_A5, "dawn": WAT_DAWN}[kind]
    def f(t):
        lay = base.copy()
        if hatch_open: cv2.fillConvexPoly(lay, np.array([(370, 1165), (750, 1165), (790, 1255), (330, 1255)], np.int32), (10, 10, 12))
        for c in chars: c(lay, t, 0)
        if post: post(lay, t)
        return lay
    f.atm = None; return f
def lantern(n=5, chars=(), man=None, sky="night", front=()):
    base = {"sun0": LAN_SUN0, "sun": LAN_SUN, "gray": LAN_GRAY, "dawn": LAN_DAWN}.get(sky) if sky != "night" else LAN[n]
    def f(t):
        lay = base.copy()
        if man: man(lay, t, 0)
        if sky == "night" and n < 8:   # re-draw the shut curtains over the creature (it stands in the open strip)
            x0 = 560 + n * 160
            lay[250:1200, 480:x0] = base[250:1200, 480:x0]
        for c in chars: c(lay, t, 0)
        for c in front: c(lay, t, 0)
        return lay
    f.atm = None; return f
def bg_close(img, dark=False):
    base = (img * 0.55).astype(np.uint8) if dark else img
    b = X.dof(base, 800); f = lambda t: b.copy(); f.atm = None; return f
def static(img, atm=None):
    f = lambda t: img.copy(); f.atm = atm; return f

# ---- inserts
@functools.lru_cache(maxsize=1)
def _photo(): return A.photo_insert()
def photo(): f = lambda t: _photo().copy(); f.atm = None; return f
@functools.lru_cache(maxsize=8)
def _cas(thumb, led, tape): return A.cassette_insert(thumb, led, tape)
def cas(thumb=False, led=False, tape=1): f = lambda t: _cas(thumb, led, tape).copy(); f.atm = None; return f
@functools.lru_cache(maxsize=12)
def _grass(k, dead): return A.phone_grass(k, dead)
def grass(k=0.0, dead=False):
    def f(t): return _grass(round(k(t) if callable(k) else k, 1), dead).copy()
    f.atm = None; return f
@functools.lru_cache(maxsize=4)
def _lock(s): return A.lockscreen(s, (COT_N * 0.3).astype(np.uint8))
def lock(s): f = lambda t: _lock(s).copy(); f.atm = None; return f
@functools.lru_cache(maxsize=1)
def _april(): return A.april_photo()
def april(): f = lambda t: _april().copy(); f.atm = None; return f
@functools.lru_cache(maxsize=3)
def _sfl(who, bg): return A.shadow_floor(who, bg)
def sfloor(who="vane", bg="gravel", cig=False):
    def f(t):
        lay = _sfl(who, bg).copy()
        if cig:
            x = int(1500 + 160 * min(1, max(0, (t - L(5)) / 4.0))); cv2.line(lay, (x, 980), (x + 50, 990), (230, 226, 216), 12); cv2.circle(lay, (x + 52, 990), 9, (255, 120, 40), -1)
            lay[:] = A.glow_at(lay, [(x + 52, 990)], 30, (255, 120, 40), 0.8)
        return lay
    f.atm = None; return f
@functools.lru_cache(maxsize=8)
def _face(face, fingers): return A.bright_face_close(face, 1.0, (12, 14, 16), fingers)
def face_close(face=0.0, fingers=0.0):
    def f(t):
        g = lambda v: v(t) if callable(v) else v
        return _face(round(g(face), 1), round(g(fingers), 1)).copy()
    f.atm = None; return f
@functools.lru_cache(maxsize=2)
def _phone_text(): return A.phone_screen([("Thinking about you two tonight. Happy almost New Year!! x Aunt Rae", False)], False, "Aunt Rae", (COT_N * 0.25).astype(np.uint8))
def phone_text(): f = lambda t: _phone_text().copy(); f.atm = None; return f
@functools.lru_cache(maxsize=2)
def _vane_phone(): return A.phone_screen([("Vane Hospitality: Skerrow Point Lighthouse. Offer: $380,000", False), ("Signing on site, Friday 9 AM.", False)], False, "Garrick Vane", (APT * 0.45).astype(np.uint8))
def vane_phone(): f = lambda t: _vane_phone().copy(); f.atm = None; return f

# ---------------------------------------------------------------- post fx
def SHK(amp, decay=None):
    def f(fr, t, u):
        a = amp * (max(0.0, 1 - u / decay) if decay else 1)
        if a <= 0: return fr
        return cv2.warpAffine(fr, np.float32([[1, 0, a * math.sin(t * 91) * math.cos(t * 37)], [0, 1, a * math.sin(t * 73 + 1)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return f
def DARK(k): return lambda fr, t, u: fade(fr, k(u) if callable(k) else k)
def FLASH(at_u=0.0, k=190, dur=0.05): return lambda fr, t, u: cv2.add(fr, np.full_like(fr, k)) if at_u <= u < at_u + dur else fr
def WHITE(k): return lambda fr, t, u: np.clip(fr.astype(np.float32) * (1 - (k(u) if callable(k) else k)) + 255 * (k(u) if callable(k) else k), 0, 255).astype(np.uint8)
def CHROMA(k=14):
    def f(fr, t, u):
        fr = fr.copy(); fr[..., 0] = np.roll(fr[..., 0], k, axis=1); fr[..., 2] = np.roll(fr[..., 2], -k, axis=1); return fr
    return f
def UNDER(fr, t, u):
    """hiding under the kitchen table: the dark underside of the tabletop across the top of frame + a table leg at each side"""
    fr = fr.copy(); fr[:150] = (fr[:150] * 0.15).astype(np.uint8); cv2.rectangle(fr, (0, 130), (W, 160), (40, 30, 24), -1)
    for x in (70, W - 110): cv2.rectangle(fr, (x, 160), (x + 40, H), (50, 36, 28), -1)
    return fr
def HEADLIGHT(t0, dur=2.2):
    def f(fr, t, u):
        dt = t - t0
        if dt < 0 or dt > dur: return fr
        k = math.sin(math.pi * min(1, dt / dur)) ** 0.5
        x = lerp(W * 1.2, -W * 0.2, dt / dur); yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
        b = np.exp(-(((xx - x) / 420.0) ** 2 + ((yy - 420) / 300.0) ** 2)); b = cv2.resize(b, (W, H))[..., None] * k
        return np.clip(fr.astype(np.float32) * (1 + b) + b * np.array([240, 236, 220]) * 0.9, 0, 255).astype(np.uint8)
    return f

# ---------------------------------------------------------------- overlays
F_PILL = ImageFont.truetype(K.FONT_B, 34); F_PILL2 = ImageFont.truetype(K.FONT, 28); F_ANT2 = ImageFont.truetype(A.ANTON, 64)
@functools.lru_cache(maxsize=2)
def _pill(kind):
    im = Image.new("RGBA", (780, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 780, 130), 26, fill=(10, 10, 12, 210))
    d.rounded_rectangle((20, 26, 250, 104), 39, fill=(204, 18, 18, 255)); d.text((135, 65), "SUBSCRIBE", font=F_PILL, fill=(255, 255, 255), anchor="mm")
    d.ellipse((268, 40, 316, 88), outline=(240, 196, 110), width=4); d.polygon([(292, 50), (282, 76), (302, 76)], fill=(240, 196, 110))
    d.text((336, 40), "CANDLEGRIM", font=F_PILL, fill=(240, 196, 110))
    d.text((336, 80), "a new full tale every Friday" if kind == 1 else "still in the dark with us? subscribe", font=F_PILL2, fill=(230, 226, 220))
    a = np.array(im); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255
def pill(fr, t, a, b, kind, pos=(56, 56)):
    if not (a <= t < b): return fr
    k = min(1, (t - a) / 0.35, (b - t) / 0.35); rgb, m = _pill(kind); x = int(pos[0] - (1 - ease(k)) * 300)
    A.paste_sprite(fr, (rgb, m), x, pos[1], k); return fr
@functools.lru_cache(maxsize=1)
def _comment():
    im = Image.new("RGBA", (W, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((220, 20, W - 220, 320), 30, fill=(8, 8, 10, 205))
    d.text((W / 2, 110), "COMMENT  1  =  I'D STAY IN THE CELLAR", font=F_ANT2, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 230), "COMMENT  2  =  I'D CLIMB AFTER HER", font=F_ANT2, fill=(236, 230, 224), anchor="mm")
    a = np.array(im); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255

GRIM_END = A.grim_sprite("grim-peek-edge.png", 720, (0.86, 0.86, 0.92))
F_E1 = ImageFont.truetype(A.ANTON, 160); F_E2 = ImageFont.truetype(K.FONT_B, 46); F_E3 = ImageFont.truetype(K.FONT_B, 54); F_E4 = ImageFont.truetype(K.FONT_B, 38)
@functools.lru_cache(maxsize=1)
def _end_base():
    im = Image.new("RGB", (W, H), (6, 6, 9)); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 520, 60, W / 2 + 520, 560), fill=70)
    im = Image.composite(Image.new("RGB", (W, H), (60, 36, 12)), im, g.filter(ImageFilter.GaussianBlur(90))); d = ImageDraw.Draw(im)
    d.text((W / 2, 230), "CANDLEGRIM", font=F_E1, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 345), "If that one got to you, hit like.  Subscribe so Friday finds you.", font=F_E2, fill=(232, 226, 220), anchor="mm")
    d.rounded_rectangle((W / 2 - 230, 400, W / 2 + 230, 490), 45, fill=(200, 16, 16)); d.text((W / 2, 445), "SUBSCRIBE", font=F_E3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 560), "Comment 1: you'd stay in the cellar.   Comment 2: you'd climb after her.", font=F_E4, fill=(200, 196, 190), anchor="mm")
    d.text((W / 2, 625), "NEXT FRIDAY: a stalled night train, and tickets nobody remembers buying.", font=F_E4, fill=(150, 160, 176), anchor="mm")
    for x0 in (300, 1180): d.rounded_rectangle((x0, 700, x0 + 440, 960), 18, outline=(60, 56, 54), width=3)
    return np.array(im)
def end_card(u):
    fr = _end_base().copy(); slide = ease(min(1, max(0, (u - 1.0) / 1.0)))
    w = GRIM_END[1].shape[1]; A.paste_sprite(fr, GRIM_END, W - w * slide * 0.92, H - 720 + 20)
    return fade(fr, u / 0.6) if u < 0.6 else fr

# ---------------------------------------------------------------- shots
SHOTS = []
WIDE = (1200, 675, 2400)
CLOSE = (1200, 620, 1150)
def S(i, frac, layer, c0, c1=None, chars=(), tint=(0.9, 0.86, 0.9), fx=(), at=None):
    nxt = L(i + 1) if i + 1 < NL else E(i) + 2
    t0 = at if at is not None else L(i) + frac * (nxt - L(i)) - (0.2 if frac == 0 else 0)
    SHOTS.append((t0, layer, c0, c1 or c0, list(chars), tint, list(fx)))
PHT = (0.72, 0.72, 0.76)
NIGHT, WARM, COLD, MORN, DAY, SEP, HOT = (0.82, 0.86, 1.0), (1.0, 0.9, 0.82), (0.8, 0.84, 0.95), (1.04, 0.98, 0.9), (0.96, 0.96, 0.98), (1, 1, 1), (1.02, 1.0, 0.94)
def CU(look, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", x=1200, sc=1.0): return [P_(look, x, 640, sc, eyes, mouth, lk, brows, pose)]
def TWO(a, b, xa=880, xb=1520, sc=0.86, ya=650, yb=660): return [P_(a[0], xa, ya, sc, *a[1:]), P_(b[0], xb, yb, sc, *b[1:])]
def FT(look, x, feet, sc, e="open", lk=(0, 0), br="neutral", pose="idle", walk=None, alpha=1.0): return F_(look, x, feet, sc, e, "closed", lk, br, walk=walk, pose=pose, alpha=alpha)

# --- HOOK: the village, the beam, Pete on the pier
HB = L(1) + 1.5
PIER = lambda a=1.0: FT(PETE, 1400, 940, 0.2, "half", (0.6, -0.3), alpha=a)
S(0, 0, village("d"), WIDE, (1500, 560, 1700), tint=NIGHT, at=OFF - 0.01)
S(1, 0, village("d", beam=lambda t: None), (2080, 400, 900), (2080, 360, 700), tint=NIGHT)
S(1, 0.55, village("d", beam=lambda t: 185 - 30 * ease(min(1, (t - (L(1) + 1.2)) / 3.0)) if t > L(1) + 1.2 else None), (1800, 500, 1500), (1700, 540, 1700), tint=NIGHT, fx=[FLASH(0.0, 60, 0.1)])
S(2, 0, village("d", beam=lambda t: 160 - 8 * math.sin((t - L(2)) * 0.6)), WIDE, (1200, 640, 2200), tint=NIGHT)
S(3, 0, village("d", [PIER()]), (1380, 820, 900), (1400, 820, 700), tint=NIGHT, fx=[DARK(0.95)])
S(3, 0.55, bg_close(VIL_D, True), CLOSE, (1200, 620, 1000), [P_(PETE, 1200, 640, 1.0, "half", "closed", (0.6, -0.2), "neutral")], NIGHT)
def _pete_beam(t):
    a = lerp(170, 120, ease(min(1, max(0, (t - L(4)) / (E(4) - L(4) + 1.2)))))
    return a
S(4, 0, village("d", [PIER(lambda u: 1.0 if u < 0.62 else 0.0)], beam=_pete_beam), (1400, 760, 1300), (1400, 780, 1100), tint=NIGHT, fx=[FLASH(0.6, 90, 0.08)])
S(5, 0, sfloor("pete", "boards", cig=True), WIDE, (1300, 760, 1700), tint=NIGHT)
S(5, 0.55, sfloor("pete", "boards", cig=True), (1500, 980, 900), (1560, 990, 700), tint=NIGHT)
S(6, 0, village("d", beam=2.0 + L(6)), WIDE, (1300, 560, 1900), tint=NIGHT)
S(6, 0.5, watch("d"), (900, 760, 1700), (900, 760, 1300), tint=COLD)
S(7, 0, watch("d"), (1130, 820, 700), (1130, 820, 520), tint=COLD)
S(8, 0, point("n", beam=lambda t: 110 + 30 * math.sin((t - L(8)) * 0.5)), WIDE, (1600, 500, 1700), tint=NIGHT, fx=[DARK(lambda u: 1 - 0.5 * ease(u))])
def _title(t): return np.zeros((SH, SW, 3), np.uint8)
_title.atm = None
S(8, 0, _title, WIDE, at=TITLE[0])
# --- subscribe ask + the apartment
S(9, 0, scene(APT), WIDE, (1200, 640, 1900), tint=NIGHT, at=TITLE[1])
S(10, 0, scene(APT, [FT(MILES, 1300, 1250, 0.4, "open", (-0.4, 0))]), (1250, 680, 1700), (1250, 640, 1400), tint=NIGHT)
S(10, 0.55, bg_close(APT), CLOSE, (1200, 620, 1000), CU(MILES, "half", "smile", (0.3, 0)), NIGHT)
S(11, 0, bg_close(APT), CLOSE, (1200, 620, 1000), CU(DELLA, "half", "closed", (0.4, 0.2), "worried"), NIGHT)
S(12, 0, scene(APT), (560, 450, 900), (560, 450, 700), tint=NIGHT)
S(12, 0.5, scene(APT, [FT(DELLA, 700, 1250, 0.4, "open", (-0.3, -0.3), "worried")]), (800, 640, 1600), (800, 640, 1400), tint=NIGHT)
S(13, 0, scene(APT), (1050, 590, 500), (1050, 590, 380), tint=NIGHT)
S(14, 0, scene(APT, [FT(DELLA, 1200, 1250, 0.4, "open", (0.6, 0), "worried", "push")]), (1200, 640, 1500), (1200, 620, 1300), tint=NIGHT)
S(14, 0.5, bg_close(APT, True), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (0.6, 0), "worried", "push"), NIGHT)
S(15, 0, bg_close(APT), CLOSE, (1200, 620, 1050), CU(DELLA, "open", "smile", (-0.2, 0), "neutral"), WARM)
S(15, 0.5, scene(APT, [FT(DELLA, 1000, 1250, 0.4, "open", (0.4, 0), "neutral", "phone")]), (1000, 640, 1500), (1000, 620, 1300), tint=WARM)
S(16, 0, bg_close(APT), CLOSE, (1200, 620, 1000), CU(MILES, "open", "closed", (0.4, 0), "raised"), NIGHT)
S(17, 0, scene(FER_I), (1000, 600, 1400), (1100, 600, 1100), tint=DAY)
S(18, 0, point("day"), WIDE, (1600, 500, 1600), tint=DAY)
S(19, 0, point("n"), WIDE, (1500, 560, 1900), tint=NIGHT, fx=[DARK(0.9)])
S(20, 0, scene(CELLAR, [P_(A.DELLA4, 1200, 860, 0.55, "wide", "closed", (0, 0.2), "worried", "flash")]), (1200, 700, 1500), (1200, 700, 1200), tint=COLD, fx=[DARK(0.85)])
S(20, 0.55, scene(CELLAR, [P_(A.DELLA4, 1200, 860, 0.55, "wide", "closed", (0, 0.2), "worried", "flash")]), (1300, 720, 800), (1300, 720, 620), tint=COLD, fx=[DARK(0.85)])
S(21, 0, scene(APT, [FT(DELLA, 1100, 1250, 0.4, "open", (0.6, 0.3), "neutral", "phone")]), (1100, 640, 1400), (1100, 620, 1250), tint=NIGHT)
S(22, 0, vane_phone(), (1200, 1120, 1400), (1200, 1150, 1300), tint=PHT)
S(23, 0, vane_phone(), (1200, 1150, 1300), (1200, 1170, 1200), tint=PHT)
S(24, 0, scene(APT), (600, 980, 700), (600, 980, 520), tint=NIGHT)
S(24, 0.5, bg_close(APT, True), CLOSE, (1200, 620, 1000), CU(DELLA, "down", "closed", (0, 0.7), "worried", "hand_cheek"), NIGHT)
S(25, 0, bg_close(APT), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (0.3, 0), "neutral"), NIGHT)
S(26, 0, scene(APT, TWO((DELLA, "open", "closed", (0.6, 0), "angry"), (MILES, "open", "closed", (-0.6, 0), "raised"))), (1200, 640, 1700), (1200, 640, 1500), tint=NIGHT)
S(27, 0, bg_close(APT), CLOSE, (1200, 620, 1000), CU(MILES, "open", "closed", (-0.3, 0), "raised"), NIGHT)
S(28, 0, bg_close(APT), CLOSE, (1200, 620, 1000), CU(DELLA, "half", "closed", (0.3, 0), "worried"), NIGHT)
S(29, 0, bg_close(APT), CLOSE, (1200, 640, 950), CU(MILES, "half", "smile", (0, 0)), NIGHT)
S(30, 0, scene(APT, [FT(DELLA, 1250, 1250, 0.4, "down", (0, 0.5), "worried", "phone")]), (1250, 640, 1500), (1250, 620, 1250), tint=NIGHT, fx=[DARK(0.8)])
S(31, 0, bg_close(APT, True), CLOSE, (1200, 620, 1000), CU(DELLA, "half", "smile", (-0.3, 0), "worried"), NIGHT)
# --- the ferry
S(32, 0, scene(FER_F), WIDE, (1200, 640, 1900), tint=DAY)
S(32, 0.5, scene(FER_F, [FT(VITA, 1500, 1250, 0.38, "open", (-0.6, 0), pose="carry")]), (1400, 700, 1500), (1400, 680, 1300), tint=DAY)
S(33, 0, bg_close(FER_F), CLOSE, (1200, 620, 1050), CU(VITA, "half", "smile", (-0.3, 0), "raised"), DAY)
def _grim_ferry(lay, t, u):
    if GRIM_T[0] <= t < GRIM_T[1]: A.paste_sprite(lay, GRIM, 1986 - GRIM[1].shape[1], 740, 0.9)
    return lay
S(34, 0, scene(FER_F, [_grim_ferry, FT(VITA, 1250, 1240, 0.36, "open", (-0.6, 0)), FT(MILES, 700, 1250, 0.36, "open", (0.6, 0))]), (1300, 660, 2000), (1300, 650, 1900), tint=DAY)
S(35, 0, bg_close(FER_F), CLOSE, (1200, 620, 1000), CU(MILES, "open", "closed", (0.4, 0), "raised"), DAY)
S(36, 0, bg_close(FER_F), CLOSE, (1200, 620, 1000), CU(VITA, "open", "closed", (-0.3, 0), "neutral"), DAY)
S(37, 0, scene(FER_I), WIDE, (1000, 600, 1600), tint=DAY)
S(37, 0.5, scene(FER_I), (900, 610, 900), (950, 610, 700), tint=DAY)
S(38, 0, scene(FER_I), (1050, 615, 500), (1050, 615, 380), tint=DAY)
S(39, 0, bg_close(FER_I), CLOSE, (1200, 620, 1000), CU(VITA, "half", "closed", (-0.3, 0), "worried"), DAY)
S(40, 0, bg_close(FER_I), CLOSE, (1200, 620, 1000), CU(MILES, "open", "closed", (0.3, 0), "raised"), DAY)
S(41, 0, scene(FER_I, [FT(DELLA, 500, 1250, 0.36, "down", (0, 0.6), "worried"), FT(VITA, 1250, 1240, 0.36, "half", (-0.6, 0), "worried"), FT(MILES, 900, 1250, 0.36, "open", (0.6, 0))]), (1000, 660, 1900), (1000, 650, 1700), tint=DAY)
S(42, 0, bg_close(FER_I), CLOSE, (1200, 620, 1000), CU(VITA, "half", "closed", (-0.2, 0.1), "worried"), DAY)
S(43, 0, bg_close(FER_I), (1200, 640, 950), (1200, 620, 850), CU(VITA, "down", "closed", (0, 0.3), "worried"), DAY)
S(44, 0, bg_close(FER_I), CLOSE, (1200, 620, 1000), CU(DELLA, "down", "closed", (0, 0.8), "worried"), DAY)
S(44, 0.55, bg_close(FER_I), (1200, 700, 800), (1200, 720, 680), CU(DELLA, "down", "closed", (0, 0.8), "worried"), DAY)
# --- the point, Vane
S(45, 0, point("day"), WIDE, (1400, 560, 1800), tint=DAY)
S(46, 0, point("day", [FT(VANE, 1300, 1150, 0.3, "open", (-0.5, 0), "neutral"), FT(DELLA, mv(1700, 1550), 1300, 0.33, "open", (-0.6, 0), walk=WALK(0.8, 0.7)), FT(MILES, mv(1900, 1800), 1320, 0.33, "open", (-0.6, 0), walk=WALK(0.9, 0.7))]), (1500, 800, 1500), (1500, 800, 1300), tint=DAY)
S(46, 0.55, bg_close(PT_DAY), CLOSE, (1200, 620, 1000), CU(VANE, "open", "smile", (0.3, 0), "raised"), DAY)
S(47, 0, bg_close(PT_DAY), CLOSE, (1200, 620, 1000), CU(VANE, "open", "smile", (0.4, 0), "raised"), DAY)
S(48, 0, bg_close(PT_DAY), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (-0.3, 0), "worried"), DAY)
S(49, 0, point("day", [FT(VANE, 1300, 1150, 0.3, "open", (0.5, -0.4), "raised"), FT(DELLA, 1550, 1300, 0.33, "open", (-0.6, 0), "worried")]), (1450, 760, 1200), (1450, 740, 1050), tint=DAY)
S(49, 0.5, scene(LAN_GRAY), (1200, 700, 1900), (1200, 640, 1500), tint=DAY)
S(50, 0, bg_close(PT_DAY), CLOSE, (1200, 620, 1000), CU(VANE, "open", "smile", (0.4, -0.2), "raised"), DAY)
S(50, 0.5, scene(LAN_GRAY), (1200, 640, 1300), (1250, 640, 1100), tint=DAY)
S(51, 0, bg_close(PT_DAY), CLOSE, (1200, 620, 950), CU(DELLA, "wide", "closed", (0, 0), "worried"), DAY)
S(52, 0, bg_close(PT_DAY), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (0.4, 0), "angry"), DAY)
S(53, 0, bg_close(PT_DAY), CLOSE, (1200, 620, 1000), CU(VANE, "half", "smile", (-0.3, 0), "neutral"), DAY)
# --- the watch room wall
S(54, 0, watch("l", [FT(VANE, 1650, 1240, 0.38, "open", (-0.5, 0)), FT(DELLA, 2050, 1260, 0.38, "open", (-0.6, 0), "worried")]), WIDE, (1400, 640, 2000), tint=WARM)
S(55, 0, watch("l"), (900, 760, 1600), (900, 760, 1300), tint=WARM)
S(56, 0, watch("l"), (520, 700, 800), (600, 740, 700), tint=WARM)
S(56, 0.5, watch("l"), (900, 760, 800), (960, 780, 700), tint=WARM)
S(57, 0, watch("l"), (1130, 880, 600), (1130, 860, 460), tint=WARM)
S(58, 0, bg_close(WAT_L), CLOSE, (1200, 620, 1000), CU(VANE, "open", "smile", (0.3, 0)), WARM)
S(59, 0, watch("l", [FT(DELLA, 1330, 1250, 0.4, "down", (-0.6, 0.6), "worried", "push")]), (1300, 760, 1300), (1300, 760, 1100), tint=WARM)
S(60, 0, bg_close(WAT_L), CLOSE, (1200, 620, 1000), CU(DELLA, "down", "closed", (-0.5, 0.4), "worried"), WARM)
S(61, 0, bg_close(WAT_L), CLOSE, (1200, 620, 1000), CU(MILES, "open", "closed", (-0.4, 0), "raised"), WARM)
S(62, 0, watch("l", [FT(DELLA, 1330, 1250, 0.4, "down", (-0.6, 0.6), "worried")]), (1300, 720, 1500), (1300, 700, 1400), tint=WARM)
S(63, 0, cot("d"), (700, 560, 1400), (400, 440, 800), tint=WARM)
S(63, 0.4, photo(), (1200, 675, 2000), (1050, 600, 1300), tint=SEP)
S(64, 0, photo(), (1400, 800, 1100), (1420, 820, 800), tint=SEP)
S(65, 0, watch("l"), (900, 760, 1600), (900, 760, 1500), tint=WARM)
S(65, 0.5, photo(), (1200, 675, 2000), (1200, 675, 1800), tint=SEP)
# --- up the tower at sunset
S(66, 0, cot("d", [P_(DELLA, 1250, 700, 0.6, "down", "closed", (0, 0.6), "neutral"), P_(VANE, 1650, 690, 0.6, "open", "smile", (-0.5, 0.2), "neutral")]), (1400, 640, 1500), (1400, 640, 1300), tint=WARM)
S(66, 0.55, scene(STU_D, [FT(MILES, mv(1700, 1550), 1290 - 118 * 1, 0.3, "open", (0.2, -0.6), walk=WALK(1.0))]), (1500, 800, 1500), (1500, 700, 1400), tint=WARM)
S(67, 0, scene(STU_D, [FT(MILES, mv(700, 850), 1290 - 118 * 5, 0.3, "open", (0.3, -0.6), walk=WALK(1.0))]), (900, 500, 1400), (900, 420, 1300), tint=WARM)
S(68, 0, lantern(sky="sun0"), WIDE, (1200, 640, 1900), tint=WARM)
S(68, 0.5, lantern(sky="sun0"), (1200, 700, 1000), (1200, 500, 1000), tint=WARM)
S(69, 0, lantern(sky="sun0", chars=[FT(MILES, 1950, 1330, 0.42, "open", (-0.7, -0.3))]), (1400, 640, 1900), (1400, 640, 1700), tint=WARM)
S(70, 0, lantern(sky="sun0", chars=[FT(MILES, 760, 1330, 0.42, "open", (-0.6, -0.2), pose="push")]), (900, 640, 1500), (900, 640, 1300), tint=WARM)
S(71, 0, lantern(sky="sun"), WIDE, (1200, 640, 2000), tint=HOT)
S(71, 0.5, bg_close(LAN_SUN), CLOSE, (1200, 620, 1050), CU(MILES, "wide", "smile", (0, -0.4), "raised"), HOT)
S(72, 0, lantern(sky="sun", chars=[FT(MILES, 1700, 1330, 0.42, "open", (-0.6, -0.4), "raised")]), (1400, 640, 1700), (1400, 640, 1500), tint=HOT)
S(73, 0, lantern(sky="sun", man=BM(1200, 1180, 0.36, alpha=0.35, glow_k=0.6)), (1200, 700, 1100), (1200, 680, 900), tint=HOT)
S(74, 0, lantern(sky="sun", chars=[FT(MILES, 1200, 1340, 0.5, "wide", (0, 0), "worried")]), (1200, 700, 1700), (1200, 700, 1500), tint=HOT)
S(75, 0, lantern(sky="sun"), (1200, 640, 1300), (1200, 640, 1100), tint=HOT)
def _in_lens(t):
    k = min(1, max(0, (t - SC_LENS) / 0.25))
    return A.bright_face_close(0.0 if t < SC_LENS + 0.9 else 0.5, 1.0, (60, 60, 70), 0.0)
_in_lens.atm = None
S(76, 0, _in_lens, (1200, 640, 1700), (1200, 620, 1200), tint=HOT, fx=[SHK(18, 0.6), FLASH(0.0, 120), CHROMA(8)], at=SC_LENS)
S(76, 0.3, lantern(sky="sun", man=BM(1200, 1180, 0.5, 0.0, 0.2, alpha=0.9)), (1200, 560, 1100), (1200, 520, 900), tint=HOT)
S(76, 0.75, bg_close(LAN_SUN), CLOSE, (1200, 620, 950), CU(MILES, "wide", "gasp", (0, 0), "worried", "scared"), HOT, [SHK(4, 0.5)])
S(77, 0, lantern(sky="gray"), (1200, 700, 1700), (1200, 700, 1500), tint=COLD)
S(77, 0.5, bg_close(LAN_GRAY), CLOSE, (1200, 620, 1000), CU(MILES, "wide", "closed", (0, 0.2), "worried"), COLD)
S(78, 0, scene(STU_D, [FT(MILES, 1500, 1290, 0.3, "down", (0, 0.6), "worried", walk=WALK(0.7))]), (1400, 900, 1500), (1400, 900, 1300), tint=COLD)
S(78, 0.55, bg_close(STU_D), CLOSE, (1200, 640, 950), CU(MILES, "down", "closed", (0, 0.6), "worried"), COLD)
# --- night: bulbs, breaker, 1986
S(79, 0, cot("n", [FT(DELLA, 1350, 1240, 0.38, "open", (0, -0.6), "neutral", "lift")]), (1300, 640, 1500), (1300, 640, 1300), tint=NIGHT)
S(79, 0.55, cot("n"), (1250, 640, 500), (1250, 640, 380), tint=NIGHT)
S(80, 0, cot("n", [FT(VANE, 900, 1240, 0.38, "open", (0.5, 0), "neutral"), FT(DELLA, 1400, 1250, 0.38, "open", (-0.5, 0), "angry")]), (1150, 640, 1700), (1150, 640, 1500), tint=NIGHT)
S(80, 0.55, bg_close(COT_N), CLOSE, (1200, 620, 1000), CU(VANE, "half", "smile", (0.4, 0), "raised"), NIGHT)
S(81, 0, cot("n", TWO((DELLA, "down", "closed", (0.3, 0.4), "worried"), (MILES, "open", "closed", (-0.5, 0), "worried"), 1000, 1450, 0.72, 760, 770)), (1200, 700, 1500), (1200, 700, 1350), tint=NIGHT)
S(82, 0, photo(), (1200, 675, 1700), (1200, 675, 1500), tint=COLD, fx=[DARK(0.8)])
S(83, 0, bg_close(COT_N, True), CLOSE, (1200, 620, 1000), CU(DELLA, "half", "closed", (0.2, 0.2), "worried"), NIGHT)
S(83, 0.55, scene(CELLAR, [P_(A.CALVIN, 1300, 700, 0.8, "wide", "open", (-0.4, 0.3), "worried", "push"), P_(A.DELLA4, 900, 900, 0.7, "wide", "closed", (0.5, -0.5), "worried")]), (1100, 700, 1700), (1100, 700, 1500), tint=COLD, fx=[DARK(0.85)])
S(84, 0, bg_close(COT_N, True), CLOSE, (1200, 640, 950), CU(DELLA, "closed", "closed", (0, 0), "worried"), NIGHT)
S(85, 0, cot("n", [P_(MILES, 1200, 900, 0.7, "open", "closed", (0, 0.5), "neutral", "phone")]), (1200, 800, 1500), (1200, 800, 1300), tint=NIGHT)
S(85, 0.55, lock("11:50"), (1200, 675, 2000), (1200, 500, 1500), tint=SEP)
S(86, 0, lock("11:51"), (1200, 450, 1300), (1200, 420, 1200), tint=SEP)
S(87, 0, lock("11:52"), (1200, 400, 1100), (1200, 380, 950), tint=SEP)
S(88, 0, point("n"), (1700, 300, 1200), (1700, 300, 900), tint=NIGHT, fx=[SHK(2)])
S(88, 0.5, bg_close(COT_N, True), CLOSE, (1200, 620, 950), CU(MILES, "wide", "closed", (0, -0.6), "worried"), NIGHT)
S(89, 0, point("n"), WIDE, (1500, 500, 1900), tint=NIGHT)
S(89, 0, point("n", beam=lambda t: lerp(150, 60, min(1, (t - SC_ON) / 3.0)), lit=True), WIDE, (1400, 600, 2100), tint=NIGHT, fx=[FLASH(0.0, 140, 0.03), SHK(10, 0.3)], at=SC_ON)
S(90, 0, cot("n"), WIDE, (1200, 640, 2000), tint=NIGHT, fx=[BAND(L(90) + 0.1, 1.2, 0.9, None)])
S(91, 0, cot("n", TWO((DELLA, "wide", "closed", (0.4, 0), "worried"), (MILES, "wide", "closed", (-0.3, 0), "worried"), 1000, 1400, 0.66, 860, 880)), (1200, 760, 1500), (1200, 800, 1300), tint=NIGHT)
UT = lambda e1="wide", e2="wide", m1="closed", lk1=(0.3, 0), lk2=(0.5, -0.2), b1="worried": TWO((DELLA, e1, m1, lk1, b1, "push"), (MILES, e2, "closed", lk2, "worried"), 960, 1440, 0.82, 700, 720)
S(92, 0, bg_close(COT_N, True), CLOSE, (1200, 640, 1300), UT(), NIGHT, [UNDER])
S(93, 0, bg_close(COT_N, True), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (0.3, 0), "angry"), NIGHT, [UNDER])
S(94, 0, cot("n"), (1350, 900, 1300), (1300, 900, 1100), tint=NIGHT, fx=[BAND(L(94) + 1.8, 1.4, 0.9, None)])
S(95, 0, cot("n"), (1920, 960, 700), (1920, 960, 560), tint=NIGHT, fx=[BAND(L(95) + 0.9, 1.3, 0.95, None)])
S(96, 0, cot("g"), (1920, 1060, 800), (1920, 1150, 600), tint=NIGHT)
S(96, 0.5, bg_close(COT_N, True), CLOSE, (1200, 640, 1300), UT("wide", "wide", "closed", (0.6, 0.3), (0.6, 0.3)), NIGHT, [UNDER])
S(97, 0, cot("g", [FT(VANE, mv(890, 1100), 1240, 0.38, "wide", (0.6, -0.3), "raised", "phone", walk=WALK(1.2, 0.6))]), (1100, 640, 1600), (1100, 640, 1400), tint=NIGHT, fx=[lambda fr, t, u: A.glow_at(fr, [(int(W * 0.56), int(H * 0.42))], 80, (255, 250, 230), 0.6)])
S(98, 0, bg_close(COT_G, True), CLOSE, (1200, 620, 1000), CU(VANE, "wide", "open", (0.3, -0.3), "raised", "phone"), NIGHT, [lambda fr, t, u: A.glow_at(fr, [(int(W * 0.6), int(H * 0.5))], 70, (255, 250, 230), 0.7)])
S(99, 0, bg_close(COT_G, True), CLOSE, (1200, 620, 1000), CU(DELLA, "wide", "open", (0.5, -0.3), "angry"), NIGHT, [UNDER])
S(100, 0, cot("g", [FT(VANE, mv(1300, 1800), 1240, 0.38, "open", (0.8, -0.4), "raised", "phone", walk=WALK(1.2))]), (1500, 640, 1700), (1600, 640, 1500), tint=NIGHT)
VP = lambda a=1.0: FT(VANE, 1380, 1150, 0.3, "open", (0.3, -0.6), "raised", "phone", alpha=a)
S(101, 0, point("n", [VP()], beam=L(101) + 20 - 5.0), (1400, 800, 1500), (1400, 800, 1300), tint=NIGHT)
S(101, 0.55, point("n", [VP()], lit=True), (1400, 780, 1100), (1400, 760, 950), tint=NIGHT)
S(102, 0, bg_close(COT_G, True), CLOSE, (1200, 640, 950), CU(MILES, "wide", "closed", (0.6, 0), "worried"), NIGHT)
def _vane_taken(t):
    dt = t - SC_VANE; lay = PT_N.copy(); lay = lantern_glow(lay, A.LH_POINT, 1.2)
    if dt < 0.35: VP()(lay, t, 0)
    beam_wedge(lay, A.LH_POINT, lerp(125, 80, min(1, max(0, (dt + 0.4) / 1.2))), 5.0, 0.8)
    return lay
_vane_taken.atm = None
S(102, 0, _vane_taken, (1400, 820, 1300), (1400, 820, 1100), tint=NIGHT, fx=[FLASH(0.28, 150, 0.06), SHK(12, 0.6)], at=SC_VANE)
def _vane_shadow(lay, t):
    c = A.Canvas(300, 200); c.shape([(30, 160), (150, 120), (270, 150), (250, 190), (40, 190)], (20, 18, 18), 0); r, m = c.done()
    A.paste_sprite(lay, (r, m), 1230, 1120); return lay
S(103, 0, point("n", post=_vane_shadow, lit=True), (1400, 900, 1300), (1400, 950, 1000), tint=NIGHT)
S(104, 0, sfloor("vane"), WIDE, (1200, 675, 1800), tint=NIGHT)
S(105, 0, grass(0.0), WIDE, (1200, 800, 1700), tint=NIGHT)
S(106, 0, grass(lambda t: min(1, max(0, (t - L(106)) / 5.0))), (1200, 760, 1700), (1250, 620, 1200), tint=NIGHT)
S(107, 0, point("n", [FT(DELLA, mv(1100, 1350), mv(1000, 1200), 0.3, "wide", (0.6, 0.4), "angry", walk=WALK(1.8))], lit=True), (1300, 780, 1500), (1300, 760, 1300), tint=NIGHT)
S(107, 0.55, grass(0.5), (1250, 900, 1200), (1250, 900, 1000), tint=NIGHT, fx=[SHK(8)])
S(108, 0, grass(0.0, True), (1250, 900, 1400), (1250, 900, 1100), tint=NIGHT, fx=[DARK(0.8)])
S(109, 0, bg_close(COT_G, True), CLOSE, (1200, 640, 1300), UT("half", "wide", "closed", (0.2, 0.3), (0.6, -0.2)), NIGHT, [UNDER])
S(110, 0, bg_close(COT_G, True), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (0.2, 0), "worried"), NIGHT, [UNDER])
def _phone_glow(fr, t, u):
    if t < L(111) + 0.8 or t > L(113) + 0.8: return fr
    return A.glow_at(fr, [(int(W * 0.62), int(H * 0.82))], 110, (180, 200, 255), 0.9)
S(111, 0, bg_close(COT_G, True), CLOSE, (1200, 640, 1300), UT("wide", "wide", "closed", (0.6, 0.4), (0.2, 0.8)), NIGHT, [UNDER, _phone_glow])
S(112, 0, bg_close(COT_G, True), (1400, 760, 800), (1400, 780, 650), CU(MILES, "wide", "closed", (0, 0.8), "worried", x=1300), NIGHT, [_phone_glow])
S(113, 0, bg_close(COT_G, True), CLOSE, (1200, 620, 1000), CU(DELLA, "wide", "grim", (0, 0.6), "angry", "push"), NIGHT, [_phone_glow, SHK(3)])
S(114, 0, bg_close(COT_G, True), CLOSE, (1200, 620, 1000), CU(DELLA, "down", "closed", (0, 0.8), "worried", "carry"), NIGHT, [UNDER])
S(115, 0, phone_text(), (1200, 1120, 1400), (1200, 1150, 1250), tint=PHT)
S(116, 0, cot("g"), (1450, 600, 700), (1450, 600, 520), tint=NIGHT, fx=[DARK(0.7)])
S(116, 0.5, bg_close(COT_G, True), CLOSE, (1200, 640, 1300), UT("open", "open", "closed", (0, 0), (0, 0)), NIGHT, [UNDER, DARK(0.55)])
S(117, 0, village("l"), WIDE, (900, 560, 1700), tint=NIGHT)
def _vil_off(t, a, b):
    """village with windows lit that go dark one house at a time as the beam sweeps"""
    def post(lay, tt):
        n_off = int(max(0, min(9, (tt - a) / max(0.5, (b - a)) * 9)))
        if n_off: lay[:705, :int(60 + n_off * 215)] = VIL_D[:705, :int(60 + n_off * 215)]
        return lay
    return post
S(118, 0, village("l", post=_vil_off(None, L(118) + 1, E(119)), beam=lambda t: lerp(170, 150, ((t - L(118)) % 6) / 6)), WIDE, (900, 560, 1700), tint=NIGHT)
S(119, 0, village("l", post=_vil_off(None, L(118) + 1, E(119)), beam=lambda t: lerp(165, 140, ((t - L(119)) % 5) / 5)), (800, 540, 1300), (700, 540, 1100), tint=NIGHT)
S(120, 0, village("d"), (1450, 780, 800), (1450, 780, 620), tint=NIGHT)
S(121, 0, village("d", beam=lambda t: lerp(175, 110, min(1, (t - L(121)) / 3.0))), WIDE, (1300, 700, 1900), tint=NIGHT)
S(122, 0, village("d"), (1450, 780, 700), (1450, 780, 600), tint=NIGHT, fx=[DARK(0.85)])
S(123, 0, cot("g"), WIDE, (1200, 640, 2000), tint=NIGHT, fx=[HEADLIGHT(SC_FAKE - 0.3, 2.6)])
S(124, 0, bg_close(COT_G, True), CLOSE, (1200, 660, 1300), UT("wide", "wide", "grim", (0.8, 0), (0.6, -0.3)), NIGHT, [UNDER, HEADLIGHT(L(124) - 1.2, 2.6)])
S(125, 0, point("n", [FT(VITA, 1500, 1300, 0.33, "open", (-0.6, 0), "worried")]), (1400, 800, 1600), (1400, 780, 1400), tint=NIGHT)
S(126, 0, cot("g", [FT(VITA, 900, 1240, 0.4, "open", (0.6, 0), "angry")]), (1000, 640, 1500), (1000, 620, 1300), tint=NIGHT)
S(126, 0.5, bg_close(COT_G, True), CLOSE, (1200, 620, 1000), CU(VITA, "open", "closed", (0.3, 0), "angry"), NIGHT)
S(127, 0, point("n"), (1300, 1000, 1300), (1200, 1000, 1100), tint=NIGHT)
S(128, 0, bg_close(COT_G, True), CLOSE, (1200, 620, 1000), CU(VITA, "half", "closed", (0.3, 0), "worried"), NIGHT)
S(128, 0.5, cot("g", [FT(VITA, 900, 1240, 0.4, "half", (0.6, 0), "worried"), FT(DELLA, 1450, 1250, 0.4, "open", (-0.6, 0), "worried"), FT(MILES, 1750, 1260, 0.4, "open", (-0.6, 0), "worried")]), (1300, 640, 1900), (1300, 640, 1700), tint=NIGHT)
S(129, 0, bg_close(COT_G, True), CLOSE, (1200, 620, 1000), CU(MILES, "half", "closed", (0, 0.4), "worried"), NIGHT)
S(130, 0, bg_close(COT_G, True), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (0.3, 0), "neutral"), NIGHT)
S(131, 0, watch("d", [FT(DELLA, mv(1700, 900), 1220, 0.36, "open", (-0.6, 0.3), "worried", walk=WALK(0.7)), FT(MILES, mv(2000, 1200), 1230, 0.36, "open", (-0.6, 0.3), "worried", walk=WALK(0.7)), FT(VITA, mv(2250, 1500), 1240, 0.36, "open", (-0.6, 0.3), "worried", walk=WALK(0.7))]), WIDE, (1200, 700, 2000), tint=COLD, fx=[BAND(L(131) + 2.5, 1.2, 0.6, None)])
S(132, 0, watch("d", [FT(DELLA, 700, 1250, 0.44, "closed", (0, 0.6), "neutral", "push")], hatch_open=True), (700, 800, 1300), (650, 860, 1100), tint=COLD)
# --- the cellar + tapes
CEL3 = lambda e=("half", "half", "half"), lk=((0.4, 0), (0, 0.2), (-0.4, 0)), br=("worried", "worried", "worried"): [P_(DELLA, 700, 700, 0.7, e[0], "closed", lk[0], br[0]), P_(MILES, 1200, 720, 0.7, e[1], "closed", lk[1], br[1]), P_(VITA, 1700, 720, 0.7, e[2], "closed", lk[2], br[2])]
S(133, 0, scene(CELLAR, CEL3()), WIDE, (1200, 700, 2100), tint=COLD)
S(133, 0.5, scene(CELLAR), (1100, 900, 1300), (1100, 900, 1100), tint=COLD)
S(134, 0, scene(CELLAR), (1160, 980, 800), (1160, 980, 650), tint=COLD)
S(134, 0.55, cas(False, False), (1200, 700, 1900), (1200, 700, 1500), tint=COLD)
S(135, 0, cas(False, True), (1400, 760, 1300), (1500, 840, 900), tint=COLD)
S(135, 0.55, cas(True, True), (1500, 860, 900), (1500, 880, 760), tint=COLD)
S(136, 0, cas(True, True, 1), (1200, 700, 1600), (1200, 700, 1400), tint=COLD)
S(137, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(DELLA, "wide", "open", (0, 0.4), "worried"), COLD)
S(138, 0, bg_close(CELLAR), (1200, 640, 950), (1200, 620, 850), CU(DELLA, "half", "closed", (0, 0.4), "worried"), COLD)
S(139, 0, cas(True, True), (1100, 620, 1100), (1100, 620, 900), tint=COLD)
S(140, 0, photo(), (900, 560, 1100), (850, 500, 900), tint=SEP)
S(140, 0.5, scene(CELLAR, CEL3(("down", "open", "half"))), (1200, 700, 1800), (1200, 700, 1600), tint=COLD)
S(141, 0, scene(LAN_GRAY), (1200, 700, 1900), (1200, 700, 1500), tint=COLD, fx=[DARK(0.7)])
S(142, 0, watch("d"), (900, 760, 1600), (900, 760, 1400), tint=COLD)
S(142, 0.55, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(MILES, "wide", "closed", (-0.4, 0), "worried"), COLD)
S(143, 0, scene(LAN_SUN0), (900, 700, 1500), (900, 700, 1200), tint=WARM, fx=[DARK(0.7)])
S(143, 0.5, photo(), (880, 900, 900), (880, 900, 700), tint=SEP)
S(144, 0, cas(True, True), (1200, 700, 1400), (1200, 700, 1200), tint=COLD, fx=[SHK(1.5)])
S(145, 0, scene(LAN_SUN, [P_(A.DELLA4, 1200, 800, 0.7, "wide", "smile", (0, -0.6), "raised", "flash")]), (1200, 700, 1600), (1200, 700, 1300), tint=HOT, fx=[DARK(0.85)])
S(145, 0.55, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(DELLA, "closed", "closed", (0, 0.4), "worried"), COLD)
S(146, 0, cas(False, False), (1200, 700, 1700), (1200, 700, 1800), tint=COLD)
S(147, 0, scene(CELLAR, CEL3(("down", "open", "half"))), (1000, 700, 1500), (1000, 700, 1300), tint=COLD)
S(148, 0, cas(True, True, 2), (1100, 600, 1100), (1100, 600, 950), tint=COLD)
S(149, 0, watch("d"), (900, 760, 1700), (900, 760, 1400), tint=COLD)
S(150, 0, watch("d"), (1130, 880, 600), (1130, 860, 480), tint=COLD)
S(151, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(MILES, "half", "closed", (-0.4, 0.2), "worried"), COLD)
S(151, 0.5, scene(APT), (560, 450, 900), (560, 450, 760), tint=NIGHT, fx=[DARK(0.8)])
S(152, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(DELLA, "down", "closed", (0, 0.5), "worried"), COLD)
S(153, 0, bg_close(CELLAR), (1200, 640, 950), (1200, 620, 820), CU(DELLA, "closed", "closed", (0, 0.5), "worried"), COLD)
S(154, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(DELLA, "half", "open", (0.3, 0.3), "worried"), COLD)
S(155, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(MILES, "down", "closed", (0, 0.5), "worried"), COLD)
S(156, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(MILES, "open", "closed", (-0.4, 0), "worried"), COLD)
S(157, 0, bg_close(CELLAR), (1200, 640, 950), (1200, 620, 800), CU(MILES, "down", "closed", (0, 0.6), "worried"), COLD)
S(158, 0, scene(CELLAR, TWO((DELLA, "closed", "closed", (0.5, 0), "worried"), (MILES, "closed", "closed", (-0.5, 0), "worried"), 1050, 1350, 0.78)), (1200, 700, 1700), (1200, 700, 1500), tint=COLD)
S(159, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(VITA, "half", "closed", (-0.4, 0), "worried"), COLD)
S(161, 0, watch("d"), (1130, 880, 700), (1130, 860, 560), tint=COLD)
S(161, 0.55, scene(CELLAR, CEL3()), (1200, 700, 1900), (1200, 700, 1700), tint=COLD)
S(162, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (0.3, 0), "neutral"), COLD)
S(163, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (0.3, 0), "angry"), COLD)
S(164, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(MILES, "wide", "open", (-0.3, 0), "worried"), COLD)
S(165, 0, bg_close(CELLAR), (1200, 640, 950), (1200, 620, 860), CU(DELLA, "open", "closed", (0.2, 0), "neutral"), COLD)
S(166, 0, village("d"), WIDE, (1200, 640, 1900), tint=NIGHT)
def _surge(t):
    """houses + streetlights snapping on in a chain, left to right"""
    dt = t - SC_SURGE; n = int(max(0, min(12, dt / 0.18)))
    lay = VIL_D.copy()
    if n: lay[:705, :int(60 + n * 200)] = VIL_L[:705, :int(60 + n * 200)]
    return lantern_glow(lay, A.LH_VILLAGE, 1.0)
_surge.atm = None
S(166, 0, _surge, WIDE, (1100, 560, 1800), tint=NIGHT, fx=[SHK(4, 0.4)], at=SC_SURGE)
S(167, 0.3, village("l", beam=lambda t: 150 + 10 * math.sin(t)), (900, 560, 1300), (800, 560, 1100), tint=NIGHT)
S(167, 0.7, point("n", lit=True), WIDE, (1200, 700, 2000), tint=NIGHT, fx=[lambda fr, t, u: A.glow_at(fr, [(int(W * 0.44), int(H * 0.52)), (int(W * 0.56), int(H * 0.52))], 60, (255, 230, 160), 0.7)])
def _hatchline(fr, t, u):
    fr = fr.copy(); cv2.line(fr, (int(W * 0.58), 30), (int(W * 0.78), 30), (255, 250, 230), 6); return A.glow_at(fr, [(int(W * 0.68), 30)], 80, (255, 250, 220), 0.6)
S(168, 0, scene(CELLAR, CEL3(("wide", "wide", "wide"), ((0.3, -0.6), (0.3, -0.6), (-0.2, -0.6)))), (1300, 500, 1900), (1400, 300, 1500), tint=COLD, fx=[_hatchline])
S(169, 0, cot("g"), (1250, 640, 500), (1250, 640, 400), tint=NIGHT, fx=[lambda fr, t, u: A.glow_at(fr, [(int(W * 0.5), int(H * 0.5))], 120, (255, 240, 200), 0.4)])
S(170, 0, village("l", beam=lambda t: 150 + 14 * math.sin(t * 0.7)), WIDE, (1200, 600, 2200), tint=NIGHT)
S(171, 0, scene(CELLAR, [FT(DELLA, 1650, 760, 0.3, "open", (0, -0.6), "worried", "lift")]), (1600, 500, 1400), (1620, 360, 1100), tint=COLD, fx=[_hatchline])
S(172, 0, watch("l", hatch_open=True), WIDE, (1200, 500, 1900), tint=HOT)
S(172, 0.5, watch("l"), (1200, 150, 700), (1200, 160, 520), tint=HOT)
S(173, 0, watch("l"), (900, 760, 1500), (900, 760, 1200), tint=HOT, fx=[DARK(0.88)])
S(174, 0, scene(CELLAR, TWO((DELLA, "open", "closed", (0.5, 0), "worried", "push"), (MILES, "wide", "closed", (-0.5, 0), "worried"), 1000, 1400, 0.8)), (1200, 700, 1600), (1200, 700, 1400), tint=COLD)
S(175, 0, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (0.2, 0), "worried", "push"), COLD)
S(175, 0.55, bg_close(CELLAR), (1200, 640, 950), (1200, 620, 850), CU(MILES, "wide", "closed", (-0.3, 0), "worried"), COLD)
S(176, 0, scene(CELLAR, [FT(DELLA, 1650, mv(760, 400), 0.3, "open", (0, -0.6), "worried", "lift")]), (1600, 400, 1500), (1620, 300, 1300), tint=COLD, fx=[_hatchline])
S(176, 0.6, scene(CELLAR, [FT(MILES, 1500, 1250, 0.42, "wide", (0.4, -0.7), "worried", "lift")]), (1500, 500, 1700), (1500, 500, 1500), tint=COLD, fx=[SHK(6, 0.4)])
S(177, 0, bg_close(CELLAR), CLOSE, (1200, 620, 950), CU(MILES, "wide", "open", (0, -0.5), "angry"), COLD)
S(178, 0, scene(CELLAR, [FT(MILES, 1650, 760, 0.3, "wide", (0, -0.6), "angry", "lift")]), (1600, 450, 1400), (1620, 380, 1200), tint=COLD, fx=[SHK(4)])
S(178, 0.55, scene(STU), (1200, 400, 1400), (1200, 300, 1300), tint=HOT)
S(179, 0, scene(CELLAR, [FT(VITA, 1900, 1250, 0.42, "open", (0.6, -0.5), "angry", "lift")]), (1800, 600, 1500), (1700, 500, 1300), tint=COLD)
S(179, 0.5, bg_close(CELLAR), CLOSE, (1200, 620, 1000), CU(VITA, "closed", "grim", (0, -0.3), "angry", "lift"), COLD, [SHK(3)])
S(180, 0, scene(CELLAR, [FT(VITA, 1650, 760, 0.3, "open", (0, -0.6), "angry", "lift")]), (1600, 400, 1300), (1620, 300, 1200), tint=COLD, fx=[SHK(10, 0.4), _hatchline])
# --- the climb
S(181, 0, watch("l", [FT(MILES, mv(700, 1100), 1290, 0.42, "wide", (0.6, 0), "worried", walk=WALK(0.8)), FT(VITA, mv(400, 800), 1300, 0.42, "wide", (0.6, 0), "worried", walk=WALK(0.8))], hatch_open=True), WIDE, (1200, 680, 2000), tint=HOT)
S(182, 0, watch("l", [FT(MILES, 1750, 1250, 0.42, "open", (0.6, -0.6), "worried")]), (1800, 600, 1500), (1900, 400, 1300), tint=HOT)
S(183, 0, scene(STU), WIDE, (1200, 640, 2100), tint=HOT)
STEP = lambda k: 1290 - 118 * k
def CLIMB(k, x0, x1):
    d = 220 if k % 2 == 0 else -220
    return [FT(MILES, mv(x0, x1), STEP(k), 0.3, "wide", (0.6, -0.5), "worried", walk=WALK(1.0)), FT(VITA, mv(x0 + d, x1 + d), STEP(k), 0.3, "wide", (0.6, -0.5), "worried", walk=WALK(1.0))]
def CAMK(k, x, vw=1400): return (x, STEP(k) - 380, vw)
S(184, 0, scene(STU, CLIMB(2, 400, 600)), CAMK(2, 650, 1500), CAMK(2, 700, 1300), tint=HOT)
S(185, 0, scene(STU, CLIMB(3, 1700, 1950)), CAMK(3, 1750, 1500), CAMK(3, 1800, 1300), tint=HOT)
S(186, 0, scene(STU, CLIMB(4, 500, 650)), CAMK(4, 700, 1400), CAMK(4, 720, 1200), tint=HOT)
def _slip(lay, t, u):
    FT(MILES, 600, STEP(4), 0.3, "wide", (0.8, 0), "worried", "push")(lay, t, u)
    FT(VITA, 960 if t < SC_SLIP + 0.5 else 840, STEP(4), 0.3, "wide", (0.4, 0), "worried", "scared")(lay, t, u)
    return lay
S(186, 0, scene(STU, [_slip]), CAMK(4, 800, 1200), CAMK(4, 820, 1050), tint=HOT, fx=[SHK(8, 0.5), FLASH(0.0, 60, 0.06)], at=SC_SLIP)
S(187, 0, bg_close(STU), CLOSE, (1200, 640, 1300), TWO((MILES, "wide", "grim", (0.5, 0), "angry", "push"), (VITA, "wide", "gasp", (-0.5, 0), "worried", "scared")), HOT, [SHK(3, 0.5)])
S(188, 0, bg_close(STU), CLOSE, (1200, 620, 1000), CU(VITA, "wide", "open", (0.4, 0.5), "worried", "hand_cheek"), HOT)
def _cuff(lay, t):
    c = A.Canvas(200, 120); c.shape([(20, 90), (100, 60), (180, 80), (170, 110), (30, 110)], (26, 22, 22), 0); r, m = c.done(); A.paste_sprite(lay, (r, m), 700, STEP(4) - 330); return lay
S(189, 0, scene(STU, post=_cuff), (800, STEP(4) - 280, 700), (800, STEP(4) - 280, 540), tint=HOT)
S(190, 0, bg_close(STU), CLOSE, (1200, 620, 1000), CU(VITA, "open", "closed", (0.4, -0.2), "angry"), HOT)
S(190, 0.55, scene(STU, CLIMB(3, 1850, 2000)), CAMK(3, 1850, 1500), CAMK(3, 1880, 1300), tint=HOT)
S(191, 0, scene(STU, CLIMB(2, 450, 560) + [BM(1200, mv(1350, 900), 0.3, alpha=0.85)]), (1000, 640, 2000), (1000, 620, 1800), tint=HOT)
S(191, 0.55, scene(STU, [BM(1200, mv(1100, 800), 0.42, alpha=0.9)]), (1200, 400, 1300), (1200, 300, 1100), tint=HOT)
S(192, 0, bg_close(STU), CLOSE, (1200, 640, 1300), TWO((MILES, "wide", "closed", (0.6, 0), "worried"), (VITA, "wide", "closed", (0.6, 0), "worried")), HOT)
S(193, 0, scene(STU, CLIMB(4, 350, 500)), CAMK(4, 550, 1400), CAMK(4, 600, 1200), tint=HOT)
S(194, 0, lantern(5, man=BM(1700, 1200, 0.48, 0.0, 0.0)), (1200, 900, 1900), (1200, 800, 1700), tint=HOT)
# --- the lantern room
DPULL = lambda x=1650, e="open", br="angry", pose="push", lk=(0.6, -0.2): FT(DELLA, x, 1340, 0.42, e, lk, br, pose)
S(195, 0, lantern(5, [DPULL(1450)], man=BM(1700, 1200, 0.48, 0.0, 0.0)), WIDE, (1300, 640, 2000), tint=HOT)
S(196, 0, lantern(5, man=BM(1700, 1200, 0.48, 0.0, 0.0)), (1650, 600, 1400), (1650, 560, 1200), tint=HOT)
S(197, 0, lantern(5, man=BM(1700, 1200, 0.48, 0.0, 0.0)), (1700, 650, 900), (1700, 950, 900), tint=HOT)
S(198, 0, lantern(5, man=BM(1700, 1200, 0.48, 0.0, 0.3)), (1700, 450, 800), (1750, 600, 900), tint=HOT)
S(199, 0, lantern(5, man=BM(1700, 1200, 0.48, 0.0, 0.3)), (1700, 340, 700), (1700, 340, 560), tint=HOT)
S(200, 0, lantern(5, [DPULL(1430, "wide", "angry", "push")], man=BM(1700, 1200, 0.48, 0.0, 0.5)), (1500, 640, 1500), (1500, 640, 1300), tint=HOT, fx=[SHK(2)])
S(201, 0, lantern(5, [DPULL(1430), FT(MILES, 1000, 1340, 0.42, "wide", (0.6, -0.2), "angry", "push"), FT(VITA, 760, 1345, 0.42, "wide", (0.6, -0.2), "angry", "push")], man=BM(1700, 1200, 0.48, 0.0, 0.5)), WIDE, (1300, 640, 2100), tint=HOT)
S(202, 0, lantern(6, [DPULL(1500), FT(MILES, 1120, 1340, 0.42, "wide", (0.6, -0.2), "angry", "push")], man=BM(1760, 1200, 0.48, 0.0, 0.5)), (1400, 640, 1800), (1400, 640, 1600), tint=HOT)
S(203, 0, lantern(6, man=BM(1760, 1200, 0.48, 0.3, 0.5)), (1760, 400, 1000), (1760, 360, 800), tint=HOT)
S(204, 0, bg_close(LAN[6]), CLOSE, (1200, 620, 950), CU(MILES, "wide", "closed", (0.6, 0), "worried"), HOT)
S(205, 0, lantern(6, man=BM(1760, 1200, 0.48, 0.5, 0.7)), (1760, 380, 800), (1760, 360, 650), tint=HOT)
S(205, 0, face_close(lambda t: min(1, (t - SC_BIG) / 0.3), lambda t: min(1, (t - SC_BIG) / 0.5)), (1200, 640, 1900), (1200, 620, 1300), tint=HOT, fx=[SHK(30, 1.0), FLASH(0.05, 160), CHROMA(10)], at=SC_BIG)
S(206, 0, lantern(7, [DPULL(1500, "wide", "angry", "push"), FT(MILES, 1100, 1340, 0.42, "wide", (0.6, -0.2), "worried", "scared")], man=BM(1770, 1200, 0.48, 0.5, 0.5)), (1400, 640, 1900), (1400, 640, 1700), tint=HOT, fx=[SHK(4, 0.4)])
S(207, 0, bg_close(LAN[7]), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (-0.6, 0), "worried"), HOT)
S(207, 0.55, lantern(7), (1200, 640, 1000), (1100, 640, 900), tint=HOT)
S(208, 0, bg_close(LAN[7]), CLOSE, (1200, 620, 1000), CU(DELLA, "open", "closed", (0.6, -0.2), "neutral"), HOT)
S(209, 0, lantern(7, [DPULL(mv(1500, 1720), "open", "neutral", "idle", (0.8, -0.3))], man=BM(1770, 1200, 0.48, 0.5, 0.8)), (1600, 640, 1500), (1700, 640, 1300), tint=HOT)
def _taken(t):
    dt = t - SC_DELLA; lay = LAN[7].copy()
    BM(1770, 1200, 0.48, 0.6, 1.0)(lay, t, 0)
    lay[250:1200, 480:1680] = LAN[7][250:1200, 480:1680]
    if dt < 0.5: DPULL(1720, "wide", "neutral", "idle", (0.8, -0.3))(lay, t, 0)
    return lay
_taken.atm = None
S(209, 0, _taken, (1600, 640, 1500), (1650, 640, 1400), tint=HOT, fx=[WHITE(lambda u: max(0, 1 - abs(u - 0.25) / 0.25) * 0.95), SHK(10, 0.5)], at=SC_DELLA)
def _della_on_canvas(lay, t):
    A.Canvas  # shadow on the last shut panel
    c = A.Canvas(600, 1000); A._shadow_figure(c, 300, 960, "della_adult", 1.0, (60, 50, 36)); r, m = c.done()
    A.paste_sprite(lay, (r, m), 1390, 230, 0.85); return lay
S(210, 0, lantern(7, man=BM(1770, 1200, 0.48, 0.6, 0.6), front=[lambda lay, t, u: _della_on_canvas(lay, t)]), (1500, 640, 1500), (1500, 640, 1300), tint=HOT)
S(211, 0, lantern(7, front=[lambda lay, t, u: _della_on_canvas(lay, t)]), (1600, 700, 1200), (1600, 700, 1000), tint=HOT)
S(212, 0, lantern(7, [FT(MILES, mv(1300, 1600), 1340, 0.42, "wide", (0.6, -0.2), "angry", "push"), FT(VITA, mv(1050, 1350), 1345, 0.42, "wide", (0.6, -0.2), "angry", "push")], man=BM(1770, 1200, 0.48, 0.6, 0.4), front=[lambda lay, t, u: _della_on_canvas(lay, t)]), (1400, 640, 1800), (1500, 640, 1600), tint=HOT, fx=[SHK(4)])
S(213, 0, lantern(8, front=[lambda lay, t, u: _della_on_canvas(lay, t)]), WIDE, (1200, 640, 2000), tint=NIGHT, fx=[DARK(lambda u: 1 - 0.5 * ease(u))])
S(214, 0, lantern(8, [P_(MILES, 1050, 860, 0.7, "half", "closed", (0, 0.4), "worried"), P_(VITA, 1500, 870, 0.7, "half", "closed", (-0.4, 0.2), "worried")]), (1250, 760, 1700), (1250, 760, 1500), tint=NIGHT, fx=[DARK(0.7)])
S(215, 0, bg_close(LAN[8], True), CLOSE, (1200, 620, 1000), CU(MILES, "half", "closed", (0.3, -0.3), "worried"), NIGHT)
S(216, 0, cas(False, False), (1200, 700, 1600), (1200, 700, 1400), tint=COLD, fx=[DARK(0.8)])
S(217, 0, bg_close(LAN[8], True), CLOSE, (1200, 640, 950), CU(MILES, "closed", "closed", (0, 0.4), "worried"), NIGHT)
# --- dawn + epilogue
S(218, 0, lantern(8, sky="dawn"), WIDE, (1200, 640, 2000), tint=MORN)
S(218, 0.5, lantern(8, [P_(MILES, 1100, 860, 0.7, "half", "closed", (0.6, -0.2), "worried")], sky="dawn"), (1200, 760, 1500), (1200, 760, 1300), tint=MORN)
S(219, 0, village("dawn"), WIDE, (1100, 560, 1900), tint=MORN)
S(220, 0, village("dawn"), (900, 720, 900), (850, 720, 700), tint=MORN)
S(220, 0.5, sfloor("vane"), (1200, 675, 1900), (1200, 600, 1500), tint=MORN)
S(221, 0, lantern(8, sky="dawn", front=[lambda lay, t, u: _della_on_canvas(lay, t)]), (1650, 640, 1300), (1650, 640, 1000), tint=MORN)
S(222, 0, watch("dawn"), WIDE, (900, 760, 1900), tint=MORN)
S(223, 0, watch("dawn"), (1130, 760, 900), (1130, 720, 700), tint=MORN)
S(224, 0, village("dawn", [FT(MILES, 1350, 1250, 0.3, "half", (0.6, 0), "worried"), FT(VITA, 1550, 1260, 0.3, "half", (-0.6, 0), "neutral")]), (1400, 900, 1300), (1400, 900, 1100), tint=MORN)
S(224, 0.55, bg_close(VIL_DAWN), CLOSE, (1200, 620, 1000), CU(VITA, "half", "smile", (-0.3, 0), "worried"), MORN)
S(225, 0, scene(PT_BRICK), (1700, 320, 900), (1700, 320, 700), tint=DAY)
S(226, 0, point("day"), WIDE, (1400, 600, 1900), tint=DAY)
S(227, 0, scene(BEDR), WIDE, (1200, 640, 2000), tint=NIGHT)
S(228, 0, scene(BEDR, [FT(MILES, 700, 1250, 0.4, "half", (-0.5, -0.4), "neutral", "lift")]), (800, 640, 1500), (800, 620, 1300), tint=NIGHT)
S(229, 0, scene(BEDR, [P_(MILES, 1700, 760, 0.62, "open", "closed", (0, 0.5), "neutral", "phone")]), (1600, 700, 1400), (1600, 700, 1200), tint=NIGHT)
S(230, 0, april(), (1200, 675, 2200), (1200, 675, 1900), tint=PHT)
S(231, 0, april(), (1250, 660, 1200), (1300, 660, 1000), tint=PHT)
S(232, 0, watch("a5"), (1470, 760, 1000), (1470, 740, 800), tint=WARM)
S(233, 0, watch("a5"), (1470, 880, 650), (1470, 900, 500), tint=WARM)
S(234, 0, bg_close(BEDR, True), CLOSE, (1200, 620, 1000), CU(MILES, "down", "closed", (0, 0.5), "worried"), NIGHT)
S(235, 0, scene(BEDR, [P_(MILES, 1800, 880, 0.66, "open", "closed", (-0.6, -0.2), "worried")]), WIDE, (1400, 640, 1900), tint=NIGHT, fx=[DARK(0.8)])
S(235, 0, scene(BEDR_L, [P_(MILES, 1800, 880, 0.66, "wide", "closed", (-0.8, -0.3), "worried")]), WIDE, (1300, 640, 1800), tint=NIGHT, fx=[FLASH(0.0, 50, 0.03)], at=SC_LAMP)
S(236, 0, bg_close(BEDR_L, True), CLOSE, (1200, 620, 1000), CU(MILES, "wide", "closed", (-0.6, 0), "worried"), NIGHT)
def _lag_shadow(lay, t):
    """Miles's shadow in the lamp circle, moving a second behind him"""
    c = A.Canvas(500, 900); top = A._shadow_figure(c, 250, 880, "miles", 1.0, (30, 28, 30)); r, m = c.done()
    x = 980 + 40 * math.sin((t - 1.0) * 1.3)
    A.paste_sprite(lay, (r, m), x - 250, 120, 0.8); return lay
S(237, 0, scene(BEDR_L, [P_(MILES, lambda u: 1800 + 40 * math.sin(u * 6), 880, 0.66, "wide", "closed", (-0.8, -0.3), "worried")], post=_lag_shadow), (1250, 560, 1700), (1200, 520, 1400), tint=NIGHT)
S(238, 0, scene(BEDR_L, post=_lag_shadow), (980, 420, 1000), (980, 420, 760), tint=NIGHT)
S(239, 0, scene(BEDR_L, post=_lag_shadow), (1200, 640, 2000), (1200, 640, 2200), tint=NIGHT, fx=[DARK(0.75)])

SHOTS.sort(key=lambda s: s[0]); STARTS = [s[0] for s in SHOTS]
MAXSEG = 6.0
HARD_CUTS = (SC_LENS, SC_ON, SC_VANE, SC_SURGE, SC_SLIP, SC_BIG, SC_DELLA, SC_LAMP)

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
    for f in fx: fr = f(fr, t, u)
    fr = X.film(fr); fr = X.moody(fr, dark=0.34); fr = X.bloom(fr)
    if t - t0 < 0.2 and k > 0 and not any(abs(t0 - s) < 0.06 for s in HARD_CUTS): fr = fade(fr, 0.35 + 0.65 * (t - t0) / 0.2)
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

def audio(path="long5_audio.wav"):
    from mix import Mix
    import bed5
    m = Mix(DUR, 51); m.t = None
    bed5.build(m, globals())
    vo = np.load("long5vo/vo.npy"); vo = np.concatenate([np.zeros(int(OFF * 48000), np.float32), vo]); np.save("long5vo/vo_off.npy", vo)
    m.write("long5vo/vo_off.npy", path)
    bed5.hits(path, globals())

if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        ts = [min(SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END0, s[0] + 1.3) - 0.05 for i, s in enumerate(SHOTS)]
        a0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; a1 = int(sys.argv[3]) if len(sys.argv) > 3 else len(ts)
        for a in range(a0, min(a1, len(ts)), 40): K.contact(render, ts[a:min(a + 40, a1)], f"sheet_{a // 40}.jpg")
        print(len(SHOTS), "shots", DUR)
    elif sys.argv[1] == "stills": K.contact(render, [float(x) for x in sys.argv[2:]], "stills.jpg")
    elif sys.argv[1] == "times":
        print(json.dumps(dict(DUR=DUR, END0=END0, SC_LENS=SC_LENS, SC_ON=SC_ON, SC_VANE=SC_VANE, SC_FAKE=SC_FAKE, SC_SURGE=SC_SURGE, SC_SLIP=SC_SLIP, SC_BIG=SC_BIG, SC_DELLA=SC_DELLA, SC_DARK=SC_DARK, SC_LAMP=SC_LAMP, GRIM=GRIM_T, SUB1=SUB1, SUB2=SUB2, TITLE=TITLE, COMMENT=COMMENT), indent=0))
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "chunk":
        sc = scenes(); i = int(sys.argv[2]); a, b = sc[i]; os.makedirs("long5work", exist_ok=True)
        K._enc_worker(render, [(i, a, b)], "long5work")
    elif sys.argv[1] == "nscenes": print(len(scenes()))
    elif sys.argv[1] == "mux":
        sc = scenes()
        with open("long5work/list.txt", "w") as lst:
            for i in range(len(sc)): lst.write(f"file '{os.path.abspath(f'long5work/s{i}.mp4')}'\n")
        import subprocess
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "long5work/list.txt", "-c", "copy", "long5work/silent.mp4"], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "long5work/silent.mp4", "-i", "long5_audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "out/long5_master.mp4"], check=True)
    elif sys.argv[1] == "test":
        a, b = float(sys.argv[2]), float(sys.argv[3])
        K.encode_par(render, [(a, (a + b) / 2), ((a + b) / 2, b)], "long5test", "out/test.mp4", "long5_audio.wav", jobs=2)
