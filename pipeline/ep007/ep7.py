"""Dread Archive Short ep007 - THE EXTRA GUEST (official realtoon style, vertical 1080x1920).
Structure: cold-open freeze-frame hook, ONE real mid scare (moth face, ~47 s), slow dread, twist, loud final scare (flash) that loops into the first frame.
usage: python3 ep7.py stills t1 t2 ... | python3 ep7.py audio | python3 ep7.py video"""
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R, entities as E
import ep7art as A

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
SPEECH = X.Speech(np.load("vo/vo.npy"))
SC1 = (Ed(10) + 0.25, L(11) - 0.05)            # moth-face scare
FL = Ed(20) + 1.35                              # flash pops (end of the flash_charge whine)
SC2 = (FL, FL + 1.75)
LOOP = (SC2[1], SC2[1] + 0.75)                  # back to the hook photo, now with her in it
END0 = LOOP[1]; DUR = END0 + 4.0

# ---------------------------------------------------------------- sets
KIT = A.build_kitchen(); KIT_D = A.build_kitchen(True)
TAB = A.build_table(True); TAB_GONE = A.build_table(False); TY = 1040
BARN = A.build_barn(); BARN_EXT = A.build_barn_ext(); CAKE = A.build_cake()
LAMP = A.build_lamp(); CAMC = A.build_camera_close(); CAMC_LED = A.build_camera_close(True); CAMC_GONE = A.build_camera_close(gone=True)
P601 = A.photo_stamp(A.build_photo601(), "2:14 AM")
DEN_GONE = R.Look(**{**A.DEN.__dict__, "tired": True})

def actor(lay, look, hx, hy, sc, t, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", ph=0.0, alpha=1.0, blink=True, breathe=True):
    e = X.blink_eyes(eyes, t, ph) if blink else eyes
    spr = R.person(look, pose, e, mouth, X.eye_darts(lk, t, ph, 0.15) if blink else lk, brows)
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph) if breathe else (1, 1, 0, 0), alpha)
    return lay
def groom(lay, hx, hy, sc, frame=0, spread=0.0, alpha=1.0, shadow=0.4):
    X.put_actor(lay, E.moth_groom(frame % 6, round(spread, 2)), hx - 500 * sc, hy - 370 * sc, sc, (1, 1, 0, 0), alpha, shadow=shadow)
    return lay
def mframe(t, rate=7): return int(t * rate)

# ---------------------------------------------------------------- the photos (crops of the barn set)
def compose_photo(kind, t=0.0, figure=True):
    lay = BARN.copy()
    if kind in ("112", "loop"):
        if figure: groom(lay, 1660, 900, 0.5, 0)
        if kind == "loop": actor(lay, DEN_GONE, 1880, 930, 0.42, 0, "down", "closed", (0, 0), "neutral", blink=False, breathe=False)
        actor(lay, A.G1, 1080, 1240, 0.55, 0, "closed", "smile", (0, 0), "raised", blink=False, breathe=False)
        actor(lay, A.G2, 1330, 1300, 0.5, 0, "open", "smile", (-0.6, 0), "raised", blink=False, breathe=False)
        img = K.cam(lay, 1500, 1150, 1600, out=(1500, 1000))[0]
    elif kind == "240":
        if figure: groom(lay, 1640, 930, 0.62, 1)
        actor(lay, A.BRIDE, 1150, 1130, 0.85, 0, "open", "smile", (0.2, 0), "raised", blink=False, breathe=False)
        img = K.cam(lay, 1350, 1150, 1500, out=(1500, 1000))[0]
    elif kind == "390":
        if figure: groom(lay, 1500, 860, 0.85, mframe(t), 0.0)
        actor(lay, A.GROOM, 1220, 1150, 1.0, 0, "open", "smile", (-0.3, 0), "raised", blink=False, breathe=False)
        img = K.cam(lay, 1300, 1100, 1300, out=(1500, 1000))[0]
    return X.film(img)
PH112 = A.photo_stamp(compose_photo("112"), "SAT 9:41 PM"); PH240 = A.photo_stamp(compose_photo("240"), "SAT 10:02 PM")
PH390 = A.photo_stamp(compose_photo("390"), "SAT 10:37 PM"); PHLOOP = A.photo_stamp(compose_photo("loop"), "SAT 9:41 PM")
THUMBS = [cv2.resize(p, (300, 200)) for p in (PH112, PH240, PH390, PH112[:, ::-1].copy(), PH240[:, ::-1].copy())]

# ---------------------------------------------------------------- helpers
def V(lay, c): return K.cam(lay, *c)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def kitchen(t, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", dark=False, cam=True, moths=0, hall=0.0):
    lay = (KIT_D if dark else KIT).copy()
    if hall > 0: groom(lay, 1130, 1010, 0.42, mframe(t, 5), 0.0, alpha=hall, shadow=0)       # in the dark doorway
    actor(lay, A.DEN, 660, 1000, 1.0, t, eyes, mouth, lk, brows, pose, ph=1.3)
    X.put_actor(lay, TAB if cam else TAB_GONE, 0, TY, 1.0, (1, 1, 0, 0), shadow=0.0)
    if moths: lamp_moths(lay, t, moths, (180, 1130), 150)
    return lay
def lamp_moths(lay, t, n, c, rad):
    """small moths circling a light"""
    for k in range(n):
        a = t * (2.2 + 0.4 * (k % 3)) + k * 2.1; rr = rad * (0.6 + 0.4 * math.sin(t * 1.3 + k))
        x, y = c[0] + rr * math.cos(a), c[1] + rr * 0.6 * math.sin(a) - 20 * math.sin(t * 7 + k)
        fl = abs(math.sin(t * 30 + k)); w = int(10 + 8 * fl)
        for sd in (-1, 1): cv2.ellipse(lay, (int(x + sd * w * 0.6), int(y)), (w, 6), sd * 25, 0, 360, (210, 200, 176), -1, cv2.LINE_AA)
        cv2.ellipse(lay, (int(x), int(y)), (3, 8), 0, 0, 360, (60, 50, 40), -1, cv2.LINE_AA)
    return lay
def warm_glow(fr, cx, cy, k=1.0, col=(50, 34, 8), r=0.45):
    h, w = fr.shape[:2]; yy, xx = np.mgrid[0:h // 8, 0:w // 8].astype(np.float32)
    m = np.exp(-(((xx - cx / 8) / (w / 8 * r)) ** 2 + ((yy - cy / 8) / (w / 8 * r)) ** 2)); m = cv2.resize(m, (w, h))[..., None]
    return np.clip(fr.astype(np.float32) + m * np.array(col, np.float32) * k, 0, 255).astype(np.uint8)
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
F_HOOK = ImageFont.truetype(K.FONT_B, 92)
def hook_text(fr, txt, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.multiline_text((W / 2, 300), txt, font=F_HOOK, fill=(255, 255, 255), anchor="mm", align="center", stroke_width=8, stroke_fill=(0, 0, 0), spacing=18)
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def photo_full(ph, cx, cy, vw):
    """a 1500x1000 photo seen full-screen in the vertical frame (cropped tall)"""
    return K.cam(ph, cx, cy, vw)[0]
def gran_scene(t, u, close=False):
    lay = BARN.copy()
    if close:
        actor(lay, A.GRAN, 1000, 1080, 1.05, t, "wide", SPEECH.mouth(t, ("closed", "talk", "open")), (0.4, -0.4), "worried", ph=0.7)
        return V(lay, mv((1050, 1350, 1250), (1010, 1300, 1060), u))
    actor(lay, A.DEN, 1300, 1140, 0.9, t, "open", "smile" if u < 0.4 else "closed", (-0.8, 0), "raised" if u > 0.4 else "neutral", ph=1.3)
    actor(lay, A.GRAN, 880, 1170, 0.86, t, "wide", "open" if u > 0.35 else "closed", (0.6, -0.5) if u > 0.5 else (0.8, 0), "worried", ph=0.7)
    X.put_actor(lay, CAKE, 1480, 1500, 1.0, (1, 1, 0, 0), shadow=0.3)
    lamp_moths(lay, t, 9, (1200, 560), 140)
    return V(lay, mv((1130, 1350, 1350), (1100, 1260, 1180), u))

# ---------------------------------------------------------------- shots: (start, end, fn(t, u) -> frame, caption?)
def S(a, b): return (a, b)
def shots():
    return [
        (0.0, L(1) - 0.05, "hook"),
        (L(1) - 0.05, L(2) - 0.1, "kit_intro"),
        (L(2) - 0.1, L(2) + 2.9, "den_close"),
        (L(2) + 2.9, L(3) - 0.1, "den_camera"),
        (L(3) - 0.1, L(3) + 2.7, "barn_ext"),
        (L(3) + 2.7, L(4) - 0.1, "barn_couple"),
        (L(4) - 0.1, L(4) + 2.9, "gran_two"),
        (L(4) + 2.9, L(5) - 0.1, "bulb_moths"),
        (L(5) - 0.1, L(6) - 0.1, "gran_close"),
        (L(6) - 0.1, L(7) - 0.1, "kit_wide"),
        (L(7) - 0.1, L(7) + 2.3, "grid"),
        (L(7) + 2.3, L(8) - 0.1, "p112"),
        (L(8) - 0.1, L(8) + 2.2, "p240"),
        (L(8) + 2.2, L(9) - 0.1, "den_lean"),
        (L(9) - 0.1, L(10) - 0.1, "p390"),
        (L(10) - 0.1, SC1[0], "zoom"),
        (SC1[0], SC1[1], "scare1"),
        (SC1[1], L(12) - 0.1, "moth_head"),
        (L(12) - 0.1, L(13) - 0.1, "den_horror"),
        (L(13) - 0.1, L(14) - 0.1, "lamp"),
        (L(14) - 0.1, L(15) - 0.1, "count"),
        (L(15) - 0.1, L(16) - 0.1, "meta"),
        (L(16) - 0.1, L(17) - 0.1, "p601"),
        (L(17) - 0.1, L(18) - 0.1, "camera"),
        (L(18) - 0.1, L(19) - 0.1, "callback"),
        (L(19) - 0.1, L(20) - 0.1, "followed"),
        (L(20) - 0.1, L(20) + 1.3, "gone"),
        (L(20) + 1.3, FL, "charge"),
        (SC2[0], SC2[1], "scare2"),
        (LOOP[0], LOOP[1], "loop"),
        (END0, DUR, "end"),
    ]
SHOTS = shots()

def frame(name, t, u):
    """returns (frame, tint, caption_on, light_centre)"""
    tint = (0.9, 0.88, 0.96); cap = True; lc = (0.5, 0.42)
    if name == "hook":
        fr = photo_full(PH112, *mv((820, 500, 560), (880, 420, 430), u)); fr = hook_text(fr, "HE'S IN\nEVERY PHOTO")
        tint = (1, 1, 1)
    elif name == "kit_intro":
        fr = V(kitchen(t, "open", "closed", (0, 0.3)), mv((700, 1200, 1400), (680, 1150, 1250), u)); lc = (0.5, 0.45)
    elif name == "den_close":
        fr = V(kitchen(t, "half", "smile", (0.6, 0.2), "raised"), mv((660, 1060, 900), (660, 1030, 760), u)); lc = (0.5, 0.42)
    elif name == "den_camera":
        fr = V(kitchen(t, "open", "closed", (0.8, 0.5)), mv((1050, 1500, 700), (800, 1200, 900), u)); lc = (0.5, 0.5)
    elif name == "barn_ext":
        fr = V(BARN_EXT, mv((700, 1300, 1400), (700, 1150, 1050), u)); tint = (0.95, 0.9, 1.0); lc = (0.5, 0.55)
    elif name == "barn_couple":
        lay = BARN.copy()
        actor(lay, A.BRIDE, 1050, 1100, 0.8, t, "open", "smile", (0.6, 0), "raised", ph=0.2)
        actor(lay, A.GROOM, 1330, 1080, 0.84, t, "open", "smile", (-0.6, 0), "raised", ph=2.0)
        actor(lay, A.DEN, 640, 1330, 1.25, t, "half", "closed", (0.8, 0), "neutral", ph=1.3)
        c = A.Canvas(600, 500); A.cam_sprite(c, 300, 300, 1.2); X.put_actor(lay, c.done(), 560, 1640, 1.0, (1, 1, 0, 0), shadow=0.3)
        fr = V(lay, mv((1000, 1300, 1400), (1150, 1250, 1250), u))
        if 0.55 < u < 0.6: fr = cv2.add(fr, np.full_like(fr, 120))             # her flash
        lc = (0.55, 0.4)
    elif name == "gran_two": fr = gran_scene(t, u); lc = (0.5, 0.4)
    elif name == "bulb_moths":
        lay = BARN.copy(); lamp_moths(lay, t, 14, (1200, 540), 170); lamp_moths(lay, t + 3, 8, (600, 560), 120)
        fr = V(lay, mv((1200, 700, 1100), (1150, 650, 800), u)); lc = (0.5, 0.35)
    elif name == "gran_close": fr = gran_scene(t, u, True); lc = (0.5, 0.42); tint = (0.86, 0.84, 0.95)
    elif name == "kit_wide":
        fr = V(kitchen(t, "open", "closed", (0, 0.4), moths=2), mv((700, 1200, 1400), (700, 1100, 1200), u))
    elif name == "grid":
        fr = A.screen(PH112, "IMG_0112.jpg", "600 photos", THUMBS, 0); fr = V(fr, mv((540, 960, 1080), (540, 800, 960), u)); tint = (0.92, 0.94, 1.0)
    elif name == "p112":
        fr = photo_full(PH112, *mv((640, 500, 560), (890, 380, 380), u)); tint = (0.95, 0.95, 1.0)
    elif name == "p240":
        fr = photo_full(PH240, *mv((760, 500, 560), (860, 430, 480), u)); tint = (0.95, 0.95, 1.0)
    elif name == "den_lean":
        fr = V(kitchen(t, "wide", "closed", (0, 0.5), "worried", moths=3), mv((660, 1080, 820), (660, 1060, 700), u)); lc = (0.5, 0.45)
    elif name == "p390":
        fr = photo_full(compose_photo("390", t), *mv((700, 500, 1000), (860, 420, 720), u)); tint = (0.95, 0.95, 1.0)
    elif name == "zoom":
        ph = compose_photo("390", t); fr = photo_full(ph, *mv((860, 420, 720), (1010, 300, 300), u)); tint = (0.9, 0.9, 1.0); cap = True
    elif name == "scare1":
        lay = np.full((H, W, 3), 10, np.uint8); s = lerp(2.6, 3.4, ease(u)); sp = max(0.0, (u - 0.35) * 0.9)
        groom(lay, 540, 760, s, mframe(t, 14), sp, shadow=0)
        fr = shake(lay, t, 26 * (1 - u * 0.5)); cap = False; tint = (1.0, 0.96, 0.92)
        if u < 0.04: fr = cv2.add(fr, np.full_like(fr, 200))
    elif name == "moth_head":
        ph = compose_photo("390", t); fr = photo_full(ph, *mv((1010, 300, 340), (1010, 310, 300), u)); tint = (0.9, 0.9, 1.0)
    elif name == "den_horror":
        fr = V(kitchen(t, "wide", "gasp", (0, 0.2), "worried", "scared", moths=4), mv((660, 1100, 900), (660, 1060, 760), u)); fr = shake(fr, t, 3); lc = (0.5, 0.45)
    elif name == "lamp":
        lay = LAMP.copy(); sh_ = np.zeros(lay.shape[:2], np.float32)
        for k in range(7):   # moth shadows batting inside the shade
            x = 700 + 330 * math.sin(t * (1.7 + k * 0.3) + k * 1.9); y = 1060 + 230 * math.sin(t * (2.3 + k * 0.2) + k)
            w = 40 + 30 * abs(math.sin(t * 26 + k)); cv2.ellipse(sh_, (int(x), int(y)), (int(w), 34), 30 * math.sin(t * 5 + k), 0, 360, 1.0, -1)
        mk = np.zeros_like(sh_); cv2.fillPoly(mk, [A.SHADE_POLY], 1.0); sh_ = cv2.GaussianBlur(sh_, (0, 0), 9) * mk
        lay = (lay * (1 - 0.65 * sh_[..., None])).astype(np.uint8)
        fr = V(lay, mv((700, 1150, 1300), (700, 1080, 1000), u)); lc = (0.5, 0.45)
    elif name == "count":
        fr = A.screen(PH390, "IMG_0390.jpg", "601 photos", THUMBS, 2)
        if u > 0.45:
            im = Image.fromarray(fr); d = ImageDraw.Draw(im); d.rounded_rectangle((180, 130, 900, 240), 20, fill=(120, 20, 24)); d.text((540, 185), "601 photos", font=A.F_BIG, fill=(255, 255, 255), anchor="mm"); fr = np.array(im)
        fr = V(fr, mv((540, 700, 1080), (740, 380, 760), u)); tint = (0.92, 0.94, 1.0)
    elif name == "meta":
        fr = A.screen((P601 * 0.3).astype(np.uint8), "IMG_0601.jpg", "601 photos", None, -1, "Taken: TODAY  2:14 AM   Camera: yours")
        fr = V(fr, mv((540, 900, 1080), (420, 1060, 760), u)); tint = (0.92, 0.94, 1.0)
    elif name == "p601":
        fr = photo_full(P601, *mv((750, 520, 900), (760, 540, 640), u)); tint = (0.92, 0.95, 1.0); lc = (0.5, 0.45)
    elif name == "camera":
        fr = V(CAMC_LED if (t * 2) % 1 < 0.5 else CAMC, mv((800, 1200, 1300), (900, 1300, 900), u)); lc = (0.6, 0.55)
    elif name == "callback":
        fr = photo_full(PH240, *mv((600, 500, 540), (1000, 380, 420), u)); g = cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY); fr = cv2.merge([g, g, g]); tint = (0.95, 0.92, 0.9)
    elif name == "followed":
        fr = V(kitchen(t, "wide", "closed", (0, 0), "worried", dark=True, hall=0.35, moths=5), mv((800, 1100, 1300), (760, 1080, 1100), u)); lc = (0.45, 0.45)
    elif name == "gone":
        fr = V(CAMC_GONE, mv((900, 1300, 1300), (900, 1400, 1000), u)); lc = (0.6, 0.6)
    elif name == "charge":
        lay = kitchen(t, "wide", "closed", (0.9, 0), "worried", dark=True, cam=False, moths=6)
        cv2.circle(lay, (560, 1010), int(10 + 5 * math.sin(t * 20)), (255, 40, 30), -1, cv2.LINE_AA)    # the red focus light on her cheek
        fr = V(lay, mv((660, 1040, 760), (640, 1010, 560), u)); lc = (0.5, 0.45); tint = (0.85, 0.84, 0.95)
    elif name == "scare2":
        lay = np.full((H, W, 3), 230, np.uint8) if u < 0.06 else np.full((H, W, 3), 14, np.uint8)
        if u >= 0.06:
            s = lerp(2.4, 3.6, ease(min(1, u * 1.6))); groom(lay, 540, 820, s, mframe(t, 16), min(0.5, u * 0.5), shadow=0)
            lay = cv2.convertScaleAbs(lay, alpha=1.35 - 0.4 * u)
        fr = shake(lay, t, 30 * (1 - u)); cap = False; tint = (1, 1, 1)
    elif name == "loop":
        fr = photo_full(PHLOOP, *mv((960, 500, 560), (1000, 380, 420), u)); fr = hook_text(fr, "HE'S IN\nEVERY PHOTO"); cap = False; tint = (1, 1, 1)
    return fr, tint, cap, lc

F_END1 = ImageFont.truetype(K.FONT_SB, 104); F_END2 = ImageFont.truetype(K.FONT_B, 50); F_END3 = ImageFont.truetype(K.FONT_B, 54)
def end_card(u):
    im = Image.new("RGB", (W, H), (8, 6, 10)); d = ImageDraw.Draw(im)
    d.text((W / 2, 640), "DREAD ARCHIVE", font=F_END1, fill=(210, 20, 20), anchor="mm")
    d.text((W / 2, 760), "FILE: THE EXTRA GUEST", font=F_END2, fill=(150, 146, 140), anchor="mm")
    d.multiline_text((W / 2, 960), "Would you delete the photos...\nor open the next one?", font=F_END2, fill=(232, 226, 220), anchor="mm", align="center", spacing=20)
    d.text((W / 2, 1110), "Tell me in the comments.", font=F_END2, fill=(170, 166, 160), anchor="mm")
    d.rounded_rectangle((W / 2 - 260, 1260, W / 2 + 260, 1370), 55, fill=(200, 16, 16)); d.text((W / 2, 1315), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1460), "A new horror story every night", font=F_END2, fill=(150, 146, 140), anchor="mm")
    fr = np.array(im); E.moth  # (kept simple)
    return fade(fr, u / 0.4) if u < 0.4 else fr

def render(t):
    for (a, b, name) in SHOTS:
        if a <= t < b: break
    else: a, b, name = SHOTS[-1]
    u = (t - a) / max(1e-6, b - a)
    if name == "end": return K.finish(end_card(t - a), t)
    fr, tint, cap, lc = frame(name, t, u)
    if name not in ("scare1", "scare2"):
        fr = K.grade(fr, tint=tint); fr = X.film(fr); fr = X.moody(fr, lc[0], lc[1], 0.3, 0.42); fr = X.bloom(fr)
        if a > 0.1 and t - a < 0.15: fr = fade(fr, 0.35 + 0.65 * (t - a) / 0.15)      # soft cut
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=1660)
    return fr

def audio():
    from mix import Mix
    m = Mix(DUR, 7)
    m.drone(44, 0.38, gaps=[(SC1[0] - 0.05, SC1[1], 0.4), (FL - 1.4, FL + 0.05, 0.15), (END0, DUR, 0.5)])
    m.add(m.bp(m.noise(), 200, 900) * m.env(L(3) - 0.1, L(6) - 0.1, 0.8, 0.8), 0.035)         # crowd murmur at the barn
    m.wind(L(3) - 0.1, L(3) + 2.7, 0.18)
    m.ticks(L(6) - 0.1, SC1[0] - 0.3, 1.0, 0.16)                                            # the kitchen clock
    m.flutter(L(4) + 2.9, L(5) + 0.5, 0.16)                                                 # moths at the string lights
    m.add(m.bp(m.noise(), 3000, 6000) * m.env(L(4) + 2.6, L(4) + 3.0, 0.02, 0.2), 0.0)
    for s in (L(7) + 2.3, L(8) - 0.1, L(9) - 0.1): m.knock(s, 1, 0, 0.12)                    # trackpad clicks between photos
    m.heartbeat(L(10) - 0.1, SC1[0], 0.45)
    m.scare(SC1[0], "wing_swarm", 0.9); m.scare(SC1[0], "sub_drop", 0.45)
    m.flutter(SC1[1], L(13) + 3.0, 0.14); m.flutter(L(13) - 0.1, L(14) + 1.0, 0.3)          # fluttering inside the lampshade
    m.whisper_tex(L(15) - 0.1, L(18), 0.08)
    m.scare(L(16) - 0.05, "piano_cluster", 0.35)                                            # the back of her own head
    m.heartbeat(L(19) - 0.1, FL - 1.3, 0.5)
    m.scare(FL, "flash_charge", 1.0)                                                         # whine climbs, then the pop lands on FL
    m.scare(FL + 0.03, "wing_swarm", 0.8)
    m.scare(END0, "bell_toll", 0.35)
    m.write("vo/vo.npy", "audio.wav")

def _fix_flash():
    """flash_charge's pop is 1.35 s into the sound: shift so the pop lands exactly on FL"""
    import mix as MX
    old = MX.Mix.scare
    def sc(self, s, kind, g=0.6):
        return old(self, s - 1.35 if kind == "flash_charge" else s, kind, g)
    MX.Mix.scare = sc
_fix_flash()

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(cv2.cvtColor(render(t), cv2.COLOR_RGB2BGR), (360, 640)) for t in ts]
        while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite("ep7_contact.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR)
    else:
        audio()
        cuts = [0.0, L(3) - 0.1, L(7) - 0.1, SC1[0], L(15) - 0.1, L(20) - 0.1, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep007-the-extra-guest.mp4", "audio.wav", jobs=2)
