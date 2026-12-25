"""Vertical teaser Short for Long #4 THE LAST LOAD (CANDLEGRIM · TALE #004). Uses the long video's sets/creature (long4art.py).
usage: python3 teaser.py stills t.. | audio | video"""
import sys, os, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R
import long4art as A
import lowbody as LB
from long4art import SW, SH, LOU, BENNY_COAT, WENDELL, KASIA

TL, SUBS = K.build_subs("vo/timeline.json", max_chars=28)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def E(i): return LN[i]["end"]
DUR = 50.4
SC = E(7) + 0.35                       # the scare: doors burst, face in the gap (hanger_burst)
TITLE = (SC + 1.9, L(9) - 0.25)
COMMENT = (L(9) - 0.25, L(10) - 0.2)
END0 = L(10) - 0.2
GRIM_T = (25.2, 26.5)
ANTON = A.ANTON

# ---------------------------------------------------------------- sets
ENR = lambda im, a=0.32: X.enrich_set(im, a)
STAIRS = ENR(A.build_stairs())
for _i, _yr in enumerate((1931, 1952, 1974, 1998, 2019)):
    _x, _y, _w, _h = A.PHOTO_SLOTS[_i]; STAIRS[_y:_y + _h, _x:_x + _w] = cv2.resize(A.photo(_yr), (_w, _h), interpolation=cv2.INTER_AREA)
STAIRS_D = (STAIRS * 0.6).astype(np.uint8)
PAD = 380   # extra wall above the stairs so the Tenant's head fits in a vertical frame
STAIRS_P = np.vstack([STAIRS_D[:PAD], STAIRS_D])
LAND = ENR(A.build_landing())
KIT = ENR(A.build_lou_kitchen())
GRIM = A.grim_sprite("grim-peek-edge.png", 210, (0.55, 0.5, 0.52))
GRIM_END = A.grim_sprite("grim-peek-edge.png", 520, (0.86, 0.86, 0.92))

# ---------------------------------------------------------------- actors
HGT = {id(LOU): 0.94, id(BENNY_COAT): 1.0, id(WENDELL): 1.07}
LEGS = {id(LOU): LB.Legs((46, 50, 62), (40, 34, 30), "pants", shoe_kind="boot", belt=(30, 26, 24)), id(BENNY_COAT): LB.Legs((40, 44, 56), (230, 230, 226), "jeans", shoe_kind="sneaker"),
        id(WENDELL): LB.Legs((92, 82, 66), (60, 44, 34), "pants", shoe_kind="boot", belt=(40, 30, 26))}
PH = {id(LOU): 2.2, id(BENNY_COAT): 0.9, id(WENDELL): 1.7}
def fullbody(lay, look, x, feet, sc, t, eyes="open", lk=(0, 0), brows="neutral", pose="idle"):
    ph = PH[id(look)]; s_ = sc * HGT[id(look)]
    spr = LB.full_body(look, LEGS[id(look)], None, X.blink_eyes(eyes, t, ph), "closed", lk, brows, pose)
    X.put_actor(lay, spr, x - 500 * s_, feet - 2440 * s_, s_, X.breath(t, ph), 1.0, shadow=0.4)

def paste_rot(dst, spr, cx, cy, sc, ang, alpha=1.0):
    rgb, m = spr; h, w = m.shape; nw, nh = int(w * sc), int(h * sc)
    rgb = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_AREA); m = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA)
    D = int(math.hypot(nw, nh)) + 4; M = cv2.getRotationMatrix2D((nw / 2, nh / 2), ang, 1.0); M[0, 2] += (D - nw) / 2; M[1, 2] += (D - nh) / 2
    A.paste_sprite(dst, (cv2.warpAffine(rgb, M, (D, D)), cv2.warpAffine(m, M, (D, D))), cx - D / 2, cy - D / 2, alpha)
def _couch_side():
    c = A.Canvas(1200, 420); A.couch(c, 100, 300, 1000); return c.done()
COUCH_SIDE = _couch_side()
TEN_SPR = A.tenant(0.0, "door", 0.6, 8, 0.0, 0.6)

def couch_carry(t, tenant_on):
    lay = STAIRS_P.copy(); P = PAD
    X.put_actor(lay, A.wardrobe("closed"), A.WARD_STAIRS[0], P + A.WARD_STAIRS[1] - 1460 * A.WARD_STAIRS[2], A.WARD_STAIRS[2], shadow=0.35)
    sc = 0.27
    for look, x in ((WENDELL, 760), (BENNY_COAT, 1010)): fullbody(lay, look, x, P + A.stair_y(x) + 6, sc, t, "open", (0.5, -0.2), "worried", "carry")
    if tenant_on:
        x = 1300; X.put_actor(lay, TEN_SPR, x - A.TW / 2 * 0.36, P + A.stair_y(x) - A.TFLOOR * 0.36 - 30, 0.36, (1, 1, 0, 0), 1.0, shadow=0.2)
    fullbody(lay, LOU, 430, P + A.stair_y(430) + 6, sc, t, "open", (0.6, -0.4), "worried", "carry")
    ang = math.degrees(math.atan2(A.STAIR0[1] - A.STAIR1[1], A.STAIR1[0] - A.STAIR0[0]))
    paste_rot(lay, COUCH_SIDE, 860, P + A.stair_y(860) - 300, 0.86, ang)
    return lay

def landing(t, state="closed", face_gap=False, grim=False):
    lay = LAND.copy()
    cx, fy, s_ = A.WARD_LAND
    if grim and GRIM_T[0] <= t < GRIM_T[1]:
        A.paste_sprite(lay, (GRIM[0][:, ::-1].copy(), GRIM[1][:, ::-1].copy()), cx - 360 * s_ + 680 * s_ - 8, 520, 0.95)   # peeking out from behind the wardrobe's right side
    X.put_actor(lay, A.wardrobe(state, face_gap=face_gap), cx - 360 * s_, fy - 1460 * s_, s_, shadow=0.35)
    return lay

def big_scare(t):
    u = (t - SC) / 1.9; k = ease(min(1, u * 4))
    lay = (LAND * 0.32).astype(np.uint8)
    X.put_actor(lay, A.wardrobe("closed", nails=True), 1200 - 360 * 2.6, 2600 - 1460 * 2.6 + 500, 2.6, shadow=0)
    gap = int(40 + 220 * k); cv2.rectangle(lay, (1200 - gap // 2, 0), (1200 + gap // 2, SH), (6, 5, 8), -1)
    c = A.Canvas(SW, SH); A.face_plate(c, 1200, 600, 1.5 + 0.45 * k, 0.8 * k, -8 * k, 0.6 * k)
    for s_ in (-1, 1): A.wire_hand(c, (1200 + s_ * gap * 0.4, 760), s_ * (40 + 60 * k), 1.3 + 0.6 * k, 0.5 * (1 - k) + 0.2, 1.2)
    r, m = c.done(); return K.blend(lay, r, m)

# ---------------------------------------------------------------- text-message screen (built for vertical)
F_MSG = ImageFont.truetype(K.FONT_B, 50); F_MSG_S = ImageFont.truetype(K.FONT_B, 34)
KIT_BG = cv2.resize(X.dof((KIT * 0.45).astype(np.uint8), 700)[:, 600:1360], (W, H))
@functools.lru_cache(maxsize=4)
def texts(n):
    import textwrap
    MSGS = ["Rush job tonight. Empty the Hollis house before dawn. Triple your rate. Cash.", "Take everything. Every room. Every closet.",
            "Except the tall wardrobe on the landing. Do NOT move the wardrobe."]
    im = Image.fromarray(KIT_BG.copy()); d = ImageDraw.Draw(im)
    px0, py0, px1, py1 = 90, 190, 990, 1780
    d.rounded_rectangle((px0, py0, px1, py1), 80, fill=(14, 14, 16), outline=(70, 70, 76), width=6)
    sx0, sy0, sx1, sy1 = px0 + 28, py0 + 28, px1 - 28, py1 - 28
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 60, fill=(245, 245, 247))
    d.rectangle((sx0, sy0 + 50, sx1, sy0 + 210), fill=(232, 232, 236)); d.ellipse((W / 2 - 40, sy0 + 66, W / 2 + 40, sy0 + 146), fill=(160, 160, 168))
    d.text((W / 2, sy0 + 180), "Unknown  ·  9:14 PM", font=F_MSG_S, fill=(30, 30, 34), anchor="mm")
    y = sy0 + 260
    for k in range(n):
        lines = textwrap.wrap(MSGS[k], 24); h = 66 * len(lines) + 34; w = max(d.textlength(l, font=F_MSG) for l in lines) + 56
        hot = (k == 2)
        d.rounded_rectangle((sx0 + 36, y, sx0 + 36 + w, y + h), 36, fill=(250, 214, 214) if hot else (226, 226, 232))
        for j, l in enumerate(lines): d.text((sx0 + 64, y + 18 + 66 * j), l, font=F_MSG, fill=(120, 10, 10) if hot else (20, 20, 24))
        y += h + 30
    return np.array(im)

# ---------------------------------------------------------------- post fx
def FL(fr, cx, cy, r=520, amb=0.55):
    h, w = fr.shape[:2]; yy, xx = np.mgrid[0:h // 4, 0:w // 4].astype(np.float32)
    d = np.sqrt(((xx - cx / 4) / (r / 4)) ** 2 + ((yy - cy / 4) / (r / 4 * 0.8)) ** 2)
    m = cv2.resize(np.clip(1.25 - d, 0, 1) ** 1.5, (w, h))[..., None]
    return np.clip(fr.astype(np.float32) * (amb + (1 - amb) * m) + m * np.array((40, 36, 24), np.float32), 0, 255).astype(np.uint8)
def SHK(fr, t, a):
    return cv2.warpAffine(fr, np.float32([[1, 0, a * math.sin(t * 91) * math.cos(t * 37)], [0, 1, a * math.sin(t * 73 + 1)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
F_REC = ImageFont.truetype(K.FONT_B, 40)
@functools.lru_cache(maxsize=64)
def _rec(stamp, blink):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (x, y, sx, sy) in ((60, 300, 1, 1), (W - 60, 300, -1, 1), (60, H - 260, 1, -1), (W - 60, H - 260, -1, -1)):
        d.line((x, y, x + sx * 90, y), fill=(255, 255, 255, 200), width=5); d.line((x, y, x, y + sy * 90), fill=(255, 255, 255, 200), width=5)
    if blink: d.ellipse((100, 336, 136, 372), fill=(230, 30, 30, 230))
    d.text((150, 332), "REC", font=F_REC, fill=(255, 255, 255, 220)); d.text((W - 110, 332), stamp, font=F_REC, fill=(255, 255, 255, 220), anchor="ra")
    a = np.array(im); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255
def REC(fr, t):
    sec = int(t) % 60; rgb, a = _rec(f"3:12:{sec:02d} AM", int(t * 2) % 2 == 0)
    fr = np.clip(fr.astype(np.float32) * np.array([0.92, 1.0, 1.08]) + 6, 0, 255).astype(np.uint8); fr[::4] = (fr[::4] * 0.9).astype(np.uint8)
    return K.blend(fr, rgb, a)
F_HOOK = ImageFont.truetype(ANTON, 132)
@functools.lru_cache(maxsize=1)
def _hook():
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, (s, col) in enumerate((("COUNT THE", (255, 255, 255)), ("HANDS.", (240, 196, 110)))):
        d.text((W / 2, 110 + j * 150), s, font=F_HOOK, fill=col, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    a = np.array(im); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255

# ---------------------------------------------------------------- cards (vertical)
F_T1 = ImageFont.truetype(ANTON, 200); F_T2 = ImageFont.truetype(K.FONT_B, 44); F_T3 = ImageFont.truetype(K.FONT_B, 54)
@functools.lru_cache(maxsize=1)
def _title():
    im = Image.new("RGB", (W, H), (6, 6, 9)); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 480, 420, W / 2 + 480, 1300), fill=70)
    im = Image.composite(Image.new("RGB", (W, H), (60, 38, 14)), im, g.filter(ImageFilter.GaussianBlur(90))); d = ImageDraw.Draw(im)
    d.text((W / 2, 560), "CANDLEGRIM  ·  TALE #004", font=F_T2, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 760), "THE LAST", font=F_T1, fill=(232, 226, 218), anchor="mm"); d.text((W / 2, 980), "LOAD", font=F_T1, fill=(232, 226, 218), anchor="mm")
    d.rounded_rectangle((W / 2 - 400, 1150, W / 2 + 400, 1260), 55, fill=(200, 16, 16)); d.text((W / 2, 1205), "FULL STORY ON THE CHANNEL", font=F_T2, fill=(255, 255, 255), anchor="mm")
    return np.array(im)
F_C = ImageFont.truetype(ANTON, 96); F_C2 = ImageFont.truetype(ANTON, 70)
@functools.lru_cache(maxsize=1)
def _comment():
    im = Image.new("RGBA", (W, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 20, W - 50, 680), 36, fill=(8, 8, 10, 215))
    d.text((W / 2, 120), "COMMENT", font=F_C, fill=(236, 230, 224), anchor="mm")
    d.text((W / 2, 280), "1 = I'D TAKE THE JOB", font=F_C2, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 400), "FOR TRIPLE PAY", font=F_C2, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 550), "2 = I'D WALK OUT", font=F_C2, fill=(236, 230, 224), anchor="mm")
    a = np.array(im); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255
F_E1 = ImageFont.truetype(ANTON, 150)
@functools.lru_cache(maxsize=1)
def _end_base():
    im = Image.new("RGB", (W, H), (6, 6, 9)); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 480, 360, W / 2 + 480, 1100), fill=70)
    im = Image.composite(Image.new("RGB", (W, H), (60, 36, 12)), im, g.filter(ImageFilter.GaussianBlur(90))); d = ImageDraw.Draw(im)
    d.text((W / 2, 620), "CANDLEGRIM", font=F_E1, fill=(240, 196, 110), anchor="mm")
    d.rounded_rectangle((W / 2 - 260, 760, W / 2 + 260, 870), 55, fill=(200, 16, 16)); d.text((W / 2, 815), "SUBSCRIBE", font=F_T3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 960), "a new full tale every Friday", font=F_T2, fill=(232, 226, 220), anchor="mm")
    d.text((W / 2, 1040), "if that got you, hit like", font=F_T2, fill=(170, 166, 160), anchor="mm")
    return np.array(im)

# ---------------------------------------------------------------- shots: (t0, builder(t)->landscape layer, cam0, cam1, tint, extra)
COLD, WARM = (0.8, 0.84, 0.95), (1.0, 0.9, 0.82)
SHOTS = [
    (0.0,        lambda t: couch_carry(t, False), (520, 1080, 760), (600, 1060, 740), COLD, "rec"),       # Lou at the bottom of the couch
    (L(1) - 0.2, lambda t: couch_carry(t, False), (600, 1020, 760), (1000, 900, 760), COLD, "rec"),      # pan up: Wendell, Benny
    (L(2) - 0.15, lambda t: couch_carry(t, True), (1260, 680, 760), (1280, 640, 700), COLD, "rec4"),     # FOUR: the Tenant at the top end
    (L(3) - 0.1, lambda t: couch_carry(t, True), (1300, 560, 560), (1300, 900, 560), COLD, "rec"),       # tilt down its coats to the hanging shoes
    (L(3) + 2.6, lambda t: couch_carry(t, True), (1300, 1060, 480), (1300, 1080, 430), COLD, "rec"),     # shoes above the step
    (L(4) - 0.2, None, None, None, None, "txt2"),
    (L(5) - 0.2, None, None, None, None, "txt3"),
    (L(6) - 0.25, lambda t: landing(t, "closed", grim=True), (1240, 675, 760), (1240, 640, 700), COLD, "fl"),
    (L(6) + 2.9, lambda t: landing(t, "closed"), (1100, 560, 420), (1100, 760, 380), COLD, "fl"),       # the nails, close
    (L(7) - 0.2, lambda t: landing(t, "inch", face_gap=True), (1200, 760, 700), (1200, 900, 520), COLD, "dark"),
    (SC,         big_scare, (1200, 650, 760), (1200, 620, 600), COLD, "scare"),
]
STARTS = [s[0] for s in SHOTS]

def render(t):
    if t >= END0:
        fr = _end_base().copy(); u = t - END0; sl = ease(min(1, max(0, (u - 0.6) / 0.8)))
        w = GRIM_END[1].shape[1]; A.paste_sprite(fr, GRIM_END, W - w * sl * 0.6, 1300)
        if u < 0.4: fr = fade(fr, u / 0.4)
        if t > DUR - 0.5: fr = fade(fr, (DUR - t) / 0.5)
        return K.finish(fr, t)
    if t >= COMMENT[0]:   # loops back to the wardrobe, door open an inch; vote card over it
        lay = landing(t, "inch", face_gap=True); fr = K.cam(lay, 1200, 700, 760)[0]; fr = K.grade(fr, tint=COLD); fr = FL(fr, W / 2, 1100, 600, 0.4)
        fr = X.film(fr); fr = X.moody(fr, dark=0.45)
        rgb, m = _comment(); k = min(1, (t - COMMENT[0]) / 0.35); A.paste_sprite(fr, (rgb, m), 0, 300, k)
        return K.finish(fr, t)
    if TITLE[0] <= t < TITLE[1]:
        fr = _title().copy(); u = t - TITLE[0]
        return K.finish(fade(fr, min(1, u / 0.4)), t, SUBS)
    if SC + 1.9 <= t < TITLE[0]: return K.finish(np.zeros((H, W, 3), np.uint8), t)
    k = max(0, np.searchsorted(STARTS, t, side="right") - 1)
    t0, build, c0, c1, tint, kind = SHOTS[k]
    t1 = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else SC + 1.9
    u = (t - t0) / max(1e-3, t1 - t0)
    if kind.startswith("txt"):
        n = int(kind[3]); sl = ease(min(1, u * 1.2))
        fr = texts(n).copy(); fr = cv2.warpAffine(fr, np.float32([[1, 0, 0], [0, 1, 40 * (1 - sl)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        fr = X.film(fr)
        if t - t0 < 0.18: fr = fade(fr, 0.35 + 0.65 * (t - t0) / 0.18)
        return K.finish(fr, t, None)
    c = tuple(lerp(a, b, ease(u)) for a, b in zip(c0, c1)); c = X.handheld(c, t)
    lay = build(t); fr = K.cam(lay, c[0], c[1], c[2])[0]; fr = K.grade(fr, tint=tint)
    if kind.startswith("rec"): fr = FL(fr, W / 2, H * 0.45, 700, 0.6); fr = REC(fr, t)
    elif kind == "fl": fr = FL(fr, W / 2, H * 0.42, 650, 0.5)
    elif kind == "dark": fr = FL(fr, W / 2, H * 0.62, 520, 0.38)
    elif kind == "scare":
        fr = SHK(fr, t, 30 * max(0, 1 - u));
        if u < 0.04: fr = cv2.add(fr, np.full_like(fr, 110))
        if u > 0.82: fr = fade(fr, (1 - u) / 0.18)
    fr = X.film(fr); fr = X.moody(fr, dark=0.38); fr = X.bloom(fr)
    if t < 0.4: fr = fade(fr, 0.4 + 1.5 * t)
    if t - t0 < 0.18 and k > 0 and kind not in ("scare", "rec4"): fr = fade(fr, 0.35 + 0.65 * (t - t0) / 0.18)
    if t < 3.2:   # hook text
        rgb, m = _hook(); A.paste_sprite(fr, (rgb, m), 0, 110, min(1, 2.5 * (3.2 - t)))
    return K.finish(fr, t, None if kind == "scare" else SUBS)

# ---------------------------------------------------------------- audio
def audio():
    from mix import Mix, SR
    m = Mix(DUR, 44); t = m.t
    def seg(dur): n = int(dur * SR); return n, np.arange(n) / SR
    # bed: low, slow drone in B-flat with a minor-second rub + rain on the roof (it's freezing rain outside the house all night)
    m.drone(58.3, 0.42, gaps=[(SC + 1.9, TITLE[0], 0.2), (END0, DUR, 0.5)])
    rain = m.bp(m.noise(), 900, 6000) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.13 * t)) * m.env(0, SC + 1.9, 1.5, 0.3)
    m.add(rain, 0.05, 0.2); m.add(m.lp(m.noise(), 300) * m.env(0, SC + 1.9, 1.5, 0.3), 0.08, -0.1)
    # "Four.": a low sub drop as the fourth carrier is revealed
    n, k = seg(1.6); m.hit(L(2) - 0.15, 0.9 * np.sin(2 * np.pi * np.cumsum(80 * np.exp(-k * 2.2) + 30) / SR) * np.exp(-k * 1.8))
    # the text messages arrive: phone buzz (two short vibrations each)
    for s in (L(4) - 0.1, L(5) - 0.1):
        for o in (0, 0.22):
            n, k = seg(0.16); m.hit(s + o, 0.35 * m.bp(m.noise(n), 140, 260) * np.sin(np.pi * k / 0.16))
    # the inch-open door: faint wire hangers touching inside the wardrobe (soft, sparse, never the same)
    rng = np.random.default_rng(7)
    for s in (L(7) + 0.6, L(7) + 1.7, L(7) + 2.5):
        n, k = seg(1.2); f = rng.uniform(2300, 3400, 3)
        m.hit(s, 0.05 * sum(np.sin(2 * np.pi * fi * k) * np.exp(-k * rng.uniform(5, 9)) for fi in f), pan=0.2)
    m.heartbeat(L(7) + 0.4, SC - 0.1, 0.45)
    # SCARE (new sound: hanger_burst) - the nailed doors bang an inch and a mass of wire hangers clatters out with the face
    n, k = seg(2.2)
    wood = m.lp(m.noise(n), 600) * np.exp(-k * 14) * 1.2 + np.sin(2 * np.pi * (55 + 40 * np.exp(-k * 9)) * k) * np.exp(-k * 3.0)
    jang = np.zeros(n, np.float32)
    for j in range(26):
        o = int(rng.uniform(0, 0.55) * SR); fr_ = rng.uniform(1800, 5200, 3); kk = k[: n - o]
        jang[o:] += sum(np.sin(2 * np.pi * fi * kk + rng.uniform(0, 6)) for fi in fr_) * np.exp(-kk * rng.uniform(10, 22)) * rng.uniform(0.3, 1.0)
    jang = jang / np.max(np.abs(jang))
    m.hit(SC, 1.0 * wood + 0.55 * jang)
    m.hit(SC + 0.02, 0.4 * m.bp(m.noise(n), 400, 7000) * np.exp(-k * 4))
    m.boom(TITLE[0], 0.5)
    m.write("vo/vo.npy", "audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(cv2.cvtColor(render(x), cv2.COLOR_RGB2BGR), (270, 480)) for x in ts]
        while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite("contact.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "still":
        cv2.imwrite("still.jpg", cv2.cvtColor(render(float(sys.argv[2])), cv2.COLOR_RGB2BGR))
    else:
        out = sys.argv[2] if len(sys.argv) > 2 else "out.mp4"
        cuts = [0, 12.0, 24.0, 36.0, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", out, "audio.wav", jobs=2)
