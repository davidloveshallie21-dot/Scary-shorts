"""Dread Archive Short ep008 - DON'T KNOCK THEM DOWN (official realtoon style, vertical 1080x1920).
Structure: EARLY jump scare as a flash-forward cold open (~8 s), slow burn with no further jump scare, QUIET creepy ending.
usage: python3 ep8.py stills t1 t2 ... | python3 ep8.py audio | python3 ep8.py info | python3 ep8.py video"""
import sys, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R, entities as E, lowbody as LB
import ep8art as A

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
SC0 = (Ed(1) + 0.25, Ed(1) + 1.95)          # cold-open scare (flash-forward)
RW = (SC0[1], L(2) + 0.3)                     # rewind
END0 = Ed(21) + 1.9; DUR = END0 + 4.0

# ---------------------------------------------------------------- sets
TR_DAY, TR_DUSK, TR_FOG = A.build_trail("day"), A.build_trail("dusk"), A.build_trail("fog")
TR_FOG_D = (TR_FOG * 0.55).astype(np.uint8)
SWB = A.build_switchback(); TH = A.build_trailhead()

@functools.lru_cache(maxsize=32)
def logbook(q): return A.build_logbook(q / 20)
@functools.lru_cache(maxsize=32)
def hand(q): return A.build_hand(q / 24)

def actor(lay, look, hx, hy, sc, t, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", ph=0.0, blink=True):
    e = X.blink_eyes(eyes, t, ph) if blink else eyes
    spr = R.person(look, pose, e, mouth, X.eye_darts(lk, t, ph, 0.15) if blink else lk, brows)
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph))
    return lay
def body(lay, look, x, feet, sc, t, walk=None, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", ph=0.0):
    legs = A.KEN_LEGS if look is A.KEN else A.HIKER_LEGS
    phs = None if walk is None else round(t * 2 * math.pi * walk / (2 * math.pi) * 16) * (2 * math.pi) / 16
    spr = LB.full_body(look, legs, phs, X.blink_eyes(eyes, t, ph), mouth, tuple(lk), brows)
    X.put_actor(lay, spr, x - 500 * sc, feet - 2520 * sc, sc, X.breath(t, ph) if phs is None else (1, 1, 0, 0), 1.0, shadow=0.35)
    return lay
def cairn(lay, x, base, sc, n=6, seed=0, face=0.0, items=(), names=False, alpha=1.0):
    X.put_actor(lay, E.trail_cairn(n, seed, round(face, 2), tuple(items), names), x - 350 * sc, base - 1960 * sc, sc, (1, 1, 0, 0), alpha, shadow=0.3)
    return lay
def keeper(lay, x, feet, sc, crack=0.0, frame=0, arms="down", alpha=1.0):
    X.put_actor(lay, E.cairn_keeper(round(crack, 2), frame % 4, arms), x - 500 * sc, feet - 2160 * sc, sc, (1, 1, 0, 0), alpha, shadow=0)
    return lay

def V(lay, c): return K.cam(lay, *c)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
F_HOOK = ImageFont.truetype(A.F_ANTON, 150)
def hook_text(fr, txt, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.multiline_text((W / 2, 330), txt, font=F_HOOK, fill=(255, 255, 255), anchor="mm", align="center", stroke_width=9, stroke_fill=(0, 0, 0), spacing=10)
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def blink_black(fr, u, a, b):
    """eyelids closing: black bars meet in the middle between u=a and u=b"""
    if a <= u <= b:
        k = math.sin(math.pi * (u - a) / (b - a)); hh = int(H / 2 * k); fr = fr.copy(); fr[:hh] = 0; fr[H - hh:] = 0
    return fr

def tumble(lay, u, x, base, seed=1, n=6, sc=0.5):
    """the stones of a kicked cairn flying and rolling (u 0..1 after the kick)"""
    r = np.random.default_rng(seed)
    for k in range(n):
        vx, vy = r.uniform(-1, 1) * 500, -r.uniform(200, 600); g = 1800; tt = u * 1.2
        px = x + vx * tt * sc; py = base - k * 50 * sc + (vy * tt + 0.5 * g * tt * tt) * sc
        py = min(py, base + r.uniform(-10, 30)); w = (150 - k * 18) * sc; h = 46 * sc
        ang = r.uniform(-1, 1) * 300 * tt
        cv2.ellipse(lay, (int(px), int(py)), (int(w / 2), int(h / 2)), ang, 0, 360, tuple(int(v) for v in E.SLATES[k % 6]), -1, cv2.LINE_AA)
        cv2.ellipse(lay, (int(px), int(py)), (int(w / 2), int(h / 2)), ang, 0, 360, (22, 20, 22), 3, cv2.LINE_AA)

# ---------------------------------------------------------------- shot list
def shots():
    s = [
        (0.0, 3.0, "hook"), (3.0, L(1) - 0.05, "cold_walk"), (L(1) - 0.05, SC0[0], "listen"), (SC0[0], SC0[1], "scare0"), (RW[0], RW[1], "rewind"),
        (RW[1], L(3) - 0.1, "th_wide"), (L(3) - 0.1, L(3) + 2.7, "ken_intro"), (L(3) + 2.7, L(4) - 0.1, "ken_litter"),
        (L(4) - 0.1, L(4) + 2.4, "register"), (L(4) + 2.4, L(5) - 0.1, "logbook"), (L(5) - 0.1, L(6) - 0.1, "logtext"),
        (L(6) - 0.1, L(7) - 0.1, "kick"), (L(7) - 0.1, L(7) + 1.9, "hike"), (L(7) + 1.9, L(8) - 0.1, "switch"),
        (L(8) - 0.1, L(8) + 2.0, "grow1"), (L(8) + 2.0, L(9) - 0.1, "grow2"), (L(9) - 0.1, L(9) + 2.4, "items1"), (L(9) + 2.4, L(10) - 0.1, "items2"),
        (L(10) - 0.1, L(10) + 2.0, "fogroll"), (L(10) + 2.0, L(11) - 0.1, "spite"), (L(11) - 0.1, L(12) - 0.1, "behind"),
        (L(12) - 0.1, L(13) - 0.1, "faster"), (L(13) - 0.1, L(13) + 2.6, "tall"), (L(13) + 2.6, L(14) - 0.1, "smile"),
        (L(14) - 0.1, L(14) + 1.4, "blink1"), (L(14) + 1.4, L(14) + 2.4, "closer1"), (L(14) + 2.4, L(15) - 0.1, "closer2"),
        (L(15) - 0.1, L(16) - 0.1, "names"), (L(16) - 0.1, L(17) - 0.1, "hikers"), (L(17) - 0.1, L(18) - 0.1, "heavy"),
        (L(18) - 0.1, L(19) - 0.5, "hand"), (L(19) - 0.5, L(20) - 0.1, "onemore"), (L(20) - 0.1, L(20) + 2.8, "hiker_walk"),
        (L(20) + 2.8, L(21) - 0.1, "hiker_stop"), (L(21) - 0.1, END0, "lastcairn"), (END0, DUR, "end")]
    return s
SHOTS = shots()

def frame(name, t, u):
    """returns (frame, tint, caption_on, light_centre, fog_amount)"""
    tint = (0.92, 0.92, 0.96); cap = True; lc = (0.5, 0.42); fg = 0.0
    if name == "hook":
        lay = TR_FOG.copy(); cairn(lay, 740, 2250, 1.3, 14, 7, 0.01, ("cap",))
        fr = V(lay, mv((720, 1450, 1350), (740, 1350, 1050), u)); fr = A.fog(fr, t, 0.4); fr = hook_text(fr, "DON'T KNOCK\nTHEM DOWN"); tint = (0.95, 0.97, 1.0)
    elif name == "cold_walk":
        lay = TR_FOG.copy(); cairn(lay, 330, 1700, 0.55, 8, 3, 0.01); cairn(lay, 1100, 1560, 0.45, 8, 4, 0.01)
        body(lay, A.KEN, 720, lerp(2050, 2200, u), 0.72, t, 0.9, "wide", "closed", (0, 0), "worried")
        fr = V(lay, mv((720, 1500, 1350), (720, 1400, 1100), u)); fg = 0.5; tint = (0.9, 0.94, 1.0)
    elif name == "listen":
        lay = TR_FOG.copy(); actor(lay, A.KEN, 700, 1180, 1.25, t, "wide", "closed", (0.9, 0) if u > 0.3 else (0, 0), "worried", ph=0.4)
        fr = V(lay, mv((700, 1500, 1350), (700, 1430, 1150), u)); fg = 0.35; tint = (0.9, 0.94, 1.0); lc = (0.5, 0.35)
    elif name == "scare0":
        lay = TR_FOG_D.copy(); s = lerp(2.3, 2.9, ease(u))
        keeper(lay, 700, 1250 + 1116 * s, s, min(1.0, u * 2.2), int(t * 14), "reach" if u > 0.3 else "down")
        fr = V(lay, (700, 1450, 1350)); fr = A.fog(fr, t, 0.25); fr = shake(fr, t, 30 * (1 - u * 0.5)); cap = False; tint = (1, 1, 1)
        if u < 0.05: fr = cv2.add(fr, np.full_like(fr, 170))
    elif name == "rewind":
        lay = TH.copy(); fr = V(lay, (700, 1450, 1350)); cap = False
        g = cv2.resize(cv2.resize(fr, (W // 6, H // 6)), (W, H), interpolation=cv2.INTER_NEAREST)
        fr = cv2.addWeighted(fr, u, g, 1 - u, 0)
        for k in range(6):
            y = int((k * 337 + t * 2400) % H); fr[y:y + 26] = np.roll(fr[y:y + 26], 60, 1); fr[y:y + 4] = 230
        im = Image.fromarray(fr); d = ImageDraw.Draw(im); d.text((90, 160), "<< REWIND", font=ImageFont.truetype(K.FONT_B, 70), fill=(240, 240, 240)); fr = np.array(im)
        tint = (1, 1, 1)
    elif name == "th_wide":
        lay = TH.copy(); body(lay, A.KEN, lerp(1000, 820, u), 2250, 0.7, t, 0.8 if u < 0.8 else None, "open", "smile", (-0.5, 0), "neutral")
        fr = V(lay, mv((700, 1400, 1350), (760, 1450, 1250), u)); tint = (1.0, 0.98, 0.92); lc = (0.6, 0.45)
    elif name == "ken_intro":
        lay = TH.copy(); actor(lay, A.KEN, 760, 1150, 1.15, t, "half", "smile", (0.4, 0), "raised", ph=0.4)
        fr = V(lay, mv((760, 1450, 1150), (760, 1400, 980), u)); tint = (1.0, 0.98, 0.92); lc = (0.55, 0.32)
    elif name == "ken_litter":
        lay = TH.copy(); body(lay, A.KEN, 860, 2250, 0.7, t, None, "down" if u < 0.5 else "half", "grim", (0, 0.6), "angry")
        cairn(lay, 560, 2280, 0.32, 5, 9)
        fr = V(lay, mv((720, 1450, 1300), (700, 1500, 1150), u)); tint = (1.0, 0.98, 0.92); lc = (0.5, 0.5)
    elif name == "register":
        lay = TH.copy(); actor(lay, A.KEN, 980, 1500, 0.9, t, "open", "closed", (0.9, -0.2), "neutral", ph=0.4)
        fr = V(lay, mv((1060, 1350, 850), (1150, 1300, 650), u)); tint = (1.0, 0.98, 0.92); lc = (0.6, 0.4)
    elif name == "logbook":
        fr = V(logbook(0), mv((540, 960, 1080), (540, 900, 980), u)); tint = (0.98, 0.97, 0.94)
    elif name == "logtext":
        fr = V(logbook(int(min(1, u / 0.55) * 20)), mv((560, 900, 960), (560, 860, 820), u)); tint = (0.98, 0.97, 0.94); lc = (0.5, 0.45)
    elif name == "kick":
        lay = TR_DAY.copy()
        if u < 0.42: cairn(lay, 500, 2150, 0.42, 6, 12)
        else: tumble(lay, (u - 0.42) * 1.6, 500, 2150, 3, 6, 0.9)
        body(lay, A.KEN, 790, 2250, 0.72, t, None, "half" if u > 0.42 else "open", "smile" if u > 0.42 else "grim", (-0.8, 0.3), "raised", 0.4)
        fr = V(lay, mv((680, 1550, 1250), (680, 1580, 1150), u)); fr = shake(fr, t, 6) if 0.42 < u < 0.55 else fr; tint = (1.0, 0.97, 0.9); lc = (0.5, 0.45)
    elif name == "hike":
        lay = TR_DUSK.copy(); body(lay, A.KEN, 700, lerp(1950, 2150, u), lerp(0.55, 0.68, u), t, 1.0, "open", "closed", (0, 0), "neutral")
        fr = V(lay, mv((700, 1400, 1350), (700, 1450, 1200), u)); tint = (1.0, 0.94, 0.9); lc = (0.4, 0.45)
    elif name == "switch":
        lay = SWB.copy(); cairn(lay, SWITCH_X, SWITCH_Y, 0.3, 12, 12)
        fr = V(lay, mv((700, 1300, 1350), (SWITCH_X, SWITCH_Y - 150, 600), u)); tint = (1.0, 0.94, 0.9); lc = (0.5, 0.5)
    elif name == "grow1":
        lay = TR_DUSK.copy(); cairn(lay, 400, 2050, 0.85, 12, 21, 0, ("glove",)); body(lay, A.KEN, 860, lerp(2100, 2200, u), 0.7, t, 0.9, "open", "closed", (-0.8, 0), "worried")
        fr = V(lay, mv((650, 1450, 1350), (650, 1480, 1250), u)); tint = (1.0, 0.94, 0.9); lc = (0.4, 0.45)
    elif name == "grow2":
        lay = TR_DUSK.copy(); body(lay, A.KEN, 820, 1880, 0.55, t, None, "wide", "closed", (-0.8, 0.2), "worried"); cairn(lay, 400, 2330, 1.1, 16, 22, 0, ("cap",))
        fr = V(lay, mv((640, 1500, 1350), (600, 1500, 1200), u)); tint = (1.0, 0.94, 0.9); lc = (0.4, 0.4)
    elif name == "items1":
        lay = TR_DUSK.copy(); cairn(lay, 700, 2300, 1.15, 9, 31, 0, ("cap", "glove", "carabiner"))
        fr = V(lay, mv((640, 1900, 760), (700, 2000, 640), u)); tint = (1.0, 0.94, 0.9); lc = (0.45, 0.4)
    elif name == "items2":
        lay = TR_DUSK.copy(); cairn(lay, 700, 2300, 1.15, 9, 31, 0, ("cap", "glove", "carabiner"))
        fr = V(lay, mv((800, 2050, 700), (560, 2120, 640), u)); tint = (1.0, 0.94, 0.9); lc = (0.5, 0.4)
    elif name == "fogroll":
        lay = TR_FOG.copy(); body(lay, A.KEN, 690, 1700, 0.42, t, 0.8, "open", "closed", (0, 0), "neutral"); cairn(lay, 900, 1820, 0.36, 8, 40)
        fr = V(lay, mv((700, 1400, 1350), (700, 1450, 1250), u)); fg = lerp(0.2, 0.6, u); tint = (0.9, 0.94, 1.0)
    elif name == "spite":
        lay = TR_FOG.copy()
        if u < 0.5: cairn(lay, 470, 2160, 0.5, 8, 41, 0, ("glove",))
        else: tumble(lay, (u - 0.5) * 1.6, 470, 2160, 5, 7, 1.0)
        body(lay, A.KEN, 800, 2250, 0.72, t, None, "half", "grim", (-0.7, 0.4), "angry", 0.4)
        fr = V(lay, mv((660, 1560, 1250), (660, 1600, 1150), u)); fr = shake(fr, t, 6) if 0.5 < u < 0.62 else fr; fg = 0.45; tint = (0.9, 0.94, 1.0)
    elif name == "behind":
        lay = TR_FOG.copy(); keeper(lay, 980, 1720, 0.42, 0.0, int(t * 3), alpha=lerp(0.0, 0.45, u))
        actor(lay, A.KEN, 640, 1200, 1.2, t, "wide", "closed", (0.9, 0.1), "worried", ph=0.4, blink=False)
        fr = V(lay, mv((700, 1450, 1300), (700, 1400, 1150), u)); fr = shake(fr, t, 2); fg = 0.4; tint = (0.88, 0.92, 1.0); lc = (0.45, 0.35)
    elif name == "faster":
        lay = TR_FOG.copy(); cairn(lay, 260, 1850, 0.9, 16, 50, 0.01); cairn(lay, 1160, 1800, 0.85, 16, 51, 0.01)
        body(lay, A.KEN, 700, lerp(1900, 2250, u), lerp(0.55, 0.75, u), t, 1.6, "wide", "gasp", (0, 0), "worried")
        fr = V(lay, mv((700, 1450, 1350), (700, 1450, 1150), u)); fg = 0.5; tint = (0.88, 0.92, 1.0)
    elif name == "tall":
        lay = TR_FOG.copy()
        for (x, b, s, sd) in ((460, 1640, 0.75, 62), (960, 1620, 0.72, 63), (200, 2050, 1.2, 60), (1200, 2000, 1.15, 61)): cairn(lay, x, b, s, 18, sd, 0.01, ("cap",) if sd == 61 else ())
        body(lay, A.KEN, 700, 2080, 0.66, t, 1.0, "wide", "closed", (-0.6, 0), "worried")
        fr = V(lay, mv((700, 1450, 1350), (700, 1450, 1250), u)); fg = 0.4; tint = (0.88, 0.92, 1.0)
    elif name == "smile":
        lay = TR_FOG.copy(); cairn(lay, 700, 3206, 2.6, 12, 64, lerp(0.01, 0.22, max(0, u - 0.5) * 2))
        fr = V(lay, mv((700, 1250, 1000), (700, 1150, 760), u)); fg = 0.2; tint = (0.88, 0.92, 1.0); lc = (0.5, 0.35)
    elif name == "blink1":
        lay = TR_FOG.copy(); actor(lay, A.KEN, 700, 1180, 1.2, t, "closed" if 0.45 < u < 0.62 else "wide", "closed", (0, 0), "worried", ph=0.4, blink=False)
        fr = V(lay, mv((700, 1450, 1250), (700, 1400, 1100), u)); fg = 0.3; tint = (0.88, 0.92, 1.0); lc = (0.5, 0.35)
    elif name in ("closer1", "closer2"):
        k = 0.0 if name == "closer1" else 1.0; lay = TR_FOG.copy()
        for (x, x2, b, b2, s, sd) in ((150, 380, 1900, 2050, 0.7, 70), (1250, 1020, 1880, 2020, 0.68, 71), (360, 520, 1620, 1700, 0.48, 72), (1050, 900, 1600, 1680, 0.46, 73)):
            cairn(lay, lerp(x, x2, k), lerp(b, b2, k), 1.6 * s * (1 + 0.2 * k), 18, sd, 0.01 + 0.1 * k)
        fr = V(lay, (700, 1450, 1350)); fg = 0.35; tint = (0.88, 0.92, 1.0)
        fr = blink_black(fr, u, 0.0, 0.22)
    elif name == "names":
        lay = TR_FOG.copy(); cairn(lay, 700, 2350, 1.5, 9, 80, 0, ("carabiner",), True)
        fr = V(lay, mv((520, 2000, 760), (860, 1960, 760), u)); fg = 0.1; tint = (0.9, 0.93, 1.0); lc = (0.5, 0.45)
    elif name == "hikers":
        lay = TR_FOG.copy(); r = np.random.default_rng(3)
        spots = [(120, 1900, 0.62), (1280, 1880, 0.6), (300, 1650, 0.44), (1080, 1640, 0.42), (500, 1480, 0.32), (900, 1470, 0.3), (60, 1560, 0.38), (1350, 1560, 0.38)]
        for i, (x, b, s) in enumerate(sorted(spots, key=lambda p: p[1])):
            cairn(lay, x, b, 1.6 * s, 18, 90 + i, 0.01, (("cap",), ("glove",), ("carabiner",), ())[i % 4])
        body(lay, A.KEN, 700, 1800, 0.45, t, None, "wide", "closed", (0, 0), "worried")
        fr = V(lay, mv((700, 1450, 1350), (700, 1450, 1150), u)); fg = 0.42; tint = (0.86, 0.9, 1.0)
    elif name == "heavy":
        lay = TR_FOG.copy(); actor(lay, A.KEN, 700, 1160, 1.2, t, "down", "open" if u > 0.5 else "closed", (0, 0.8), "worried", ph=0.4)
        fr = V(lay, mv((700, 1450, 1250), (700, 1430, 1080), u)); fg = 0.3; tint = (0.88, 0.92, 1.0); lc = (0.5, 0.35)
    elif name == "hand":
        fr = hand(int(min(1, u * 1.15) * 24)); fr = V(fr, mv((540, 960, 1080), (540, 900, 960), u)); fr = shake(fr, t, 2.5); fg = 0.15; tint = (0.9, 0.93, 1.0); lc = (0.5, 0.4)
    elif name == "onemore":
        lay = TR_FOG.copy(); cairn(lay, 700, 2150, 0.62, 7, 99, 0.01, ("red",))
        for (x, b, s, sd) in ((200, 1900, 0.6, 70), (1220, 1880, 0.58, 71)): cairn(lay, x, b, 1.6 * s, 18, sd, 0.01)
        fr = V(lay, mv((700, 1450, 1350), (700, 1500, 1150), u)); fg = lerp(0.45, 0.25, u); tint = (0.88, 0.92, 1.0)
    elif name == "hiker_walk":
        lay = TR_DAY.copy(); body(lay, A.HIKER, 700, lerp(1750, 2050, u), lerp(0.42, 0.6, u), t, 0.8, "open", "smile", (0, 0), "neutral", 0.9)
        cairn(lay, 430, 2300, 0.5, 7, 99, 0.01, ("red",))
        fr = V(lay, mv((680, 1450, 1350), (650, 1500, 1250), u)); tint = (1.0, 0.98, 0.94); lc = (0.5, 0.4)
    elif name == "hiker_stop":
        lay = TR_DAY.copy(); actor(lay, A.HIKER, 760, 1150, 1.15, t, "down", "closed", (-0.4, 0.8), "raised", ph=0.9)
        fr = V(lay, mv((720, 1450, 1150), (740, 1420, 1050), u)); tint = (1.0, 0.98, 0.94); lc = (0.55, 0.32)
    elif name == "lastcairn":
        lay = TR_DAY.copy(); cairn(lay, 700, 2500, 1.25, 7, 99, 0.01 if u < 0.8 else 0.12, ("red",))
        fr = V(lay, mv((700, 1750, 1200), (700, 1700, 980), u)); tint = (0.98, 0.96, 0.94); lc = (0.5, 0.45); cap = t < Ed(21) + 0.3
    return fr, tint, cap, lc, fg

SWITCH_X, SWITCH_Y = A.SWITCH_CAIRN

F_END1 = ImageFont.truetype(K.FONT_SB, 104); F_END2 = ImageFont.truetype(K.FONT_B, 50); F_END3 = ImageFont.truetype(K.FONT_B, 54)
def end_card(u):
    im = Image.new("RGB", (W, H), (8, 9, 12)); d = ImageDraw.Draw(im)
    d.text((W / 2, 640), "DREAD ARCHIVE", font=F_END1, fill=(210, 20, 20), anchor="mm")
    d.text((W / 2, 760), "FILE: DON'T KNOCK THEM DOWN", font=F_END2, fill=(150, 146, 140), anchor="mm")
    d.multiline_text((W / 2, 960), "Have you ever knocked\none over?", font=F_END2, fill=(232, 226, 220), anchor="mm", align="center", spacing=20)
    d.text((W / 2, 1110), "Tell me in the comments.", font=F_END2, fill=(170, 166, 160), anchor="mm")
    d.rounded_rectangle((W / 2 - 260, 1260, W / 2 + 260, 1370), 55, fill=(200, 16, 16)); d.text((W / 2, 1315), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1460), "A new horror story every night", font=F_END2, fill=(150, 146, 140), anchor="mm")
    fr = np.array(im)
    return fade(fr, u / 0.4) if u < 0.4 else fr

def render(t):
    for (a, b, name) in SHOTS:
        if a <= t < b: break
    else: a, b, name = SHOTS[-1]
    u = (t - a) / max(1e-6, b - a)
    if name == "end": return K.finish(end_card(t - a), t)
    fr, tint, cap, lc, fg = frame(name, t, u)
    if fg > 0: fr = A.fog(fr, t, fg)
    if name not in ("scare0", "rewind"):
        fr = K.grade(fr, tint=tint); fr = X.film(fr); fr = X.moody(fr, lc[0], lc[1], 0.25, 0.38); fr = X.bloom(fr)
        if a > 0.1 and t - a < 0.15: fr = fade(fr, 0.35 + 0.65 * (t - a) / 0.15)
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=1680)
    return fr

def audio():
    from mix import Mix
    m = Mix(DUR, 8)
    m.drone(41, 0.34, gaps=[(SC0[1], L(6), 0.35), (Ed(19), END0, 0.3), (END0, DUR, 0.5)])
    m.wind(0, SC0[1], 0.22); m.wind(L(7) - 0.1, L(10) - 0.1, 0.16); m.wind(L(10) - 0.1, L(20) - 0.1, 0.28); m.wind(L(20) - 0.1, DUR, 0.12)
    m.gravel_steps(3.0, L(1) - 0.1, 0.5, 0.22)
    m.add(m.bp(m.noise(), 2500, 6000) * m.env(RW[0], RW[1], 0.02, 0.05), 0.12)                     # rewind squeal
    m.gravel_steps(RW[1], L(3) - 0.3, 0.55, 0.18)
    for s in (Ed(1) + 0.05, Ed(1) + 0.2): m.scare(s, "stone_click", 0.3)
    m.scare(SC0[0], "stone_stack", 0.95); m.scare(SC0[0] + 0.02, "reverse_swell", 0.01); m.scare(SC0[0], "metal_scrape", 0.25)
    m.add(m.bp(m.noise(), 3000, 7000) * m.env(L(4) + 2.4, L(5) + 2.0, 0.3, 0.3), 0.02)              # pencil scratching
    m.scare(L(6) - 0.1 + 0.42 * (L(7) - L(6)), "rock_tumble", 0.6)
    m.gravel_steps(L(7) - 0.1, L(7) + 1.9, 0.48, 0.2); m.gravel_steps(L(8) - 0.1, L(9) - 0.1, 0.5, 0.18)
    m.scare(L(10) + 2.0 + 0.5 * (L(11) - L(10) - 2.0), "rock_tumble", 0.65)
    for k, s in enumerate((Ed(11) - 1.6, Ed(11) - 1.1, Ed(11) - 0.5)): m.scare(s, "stone_click", 0.35 + 0.15 * k)
    m.heartbeat(L(11), L(13), 0.4)
    m.gravel_steps(L(12) - 0.1, L(13) + 2.6, 0.34, 0.24)
    m.whisper_tex(L(13), L(17), 0.07)
    for s in (L(14) + 1.4, L(14) + 2.4): m.scare(s, "stone_click", 0.5); m.knock(s + 0.02, 1, 0, 0.25)
    m.scare(L(18) - 0.1, "stone_grind", 0.55)
    m.scare(Ed(21) + 1.2, "stone_click", 0.6)                                                        # the last cairn's smile cracks, quietly
    m.scare(END0, "bell_toll", 0.25)
    m.write("vo/vo.npy", "audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(cv2.cvtColor(render(t), cv2.COLOR_RGB2BGR), (360, 640)) for t in ts]
        while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[0].replace(".py", "") + "_contact.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR)
    else:
        audio()
        cuts = [0.0, L(3) - 0.1, L(7) - 0.1, L(11) - 0.1, L(15) - 0.1, L(19) - 0.5, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep008-dont-knock-them-down.mp4", "audio.wav", jobs=2)
