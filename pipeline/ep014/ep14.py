"""CANDLEGRIM Short ep014 - UNDER THE ICE, PART 2 (folk horror / cryptid, third person, official realtoon style, vertical 1080x1920).
Structure (differs from Part 1's single end hit): hook at the hole, EARLY scare at ~25 s (a palm slams the ice under his hand),
the family-knock twist, FINAL scare at ~69.6 s (the Underice breaks the surface for the first time), quiet loop ending:
Theo is one of the kept now, and already knows which knock to use.
usage: python3 ep14.py stills t1 t2 ... | sheet | audio | info | video"""
import sys, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R, lowbody as LB
import ep13art as A, ep14art as B

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
KNOCK = (0.0, 0.62, 0.86, 1.52)
SC1 = Ed(4) + 1.0                   # early scare: the palm slams the underside of the ice right under his glove
SING = Ed(3) + 0.05                 # the ice sings as he looks at the ring
KH = Ed(6) + 0.3                    # the knock from the fresh hole (grandpa's rhythm)
CHORUS = L(12) + 0.3                # dozens of them knocking their own family's knocks
SC2 = Ed(13) + 1.1                  # FINAL scare: it breaks the surface
KT = Ed(15) - 0.75                  # Theo's own knock (the loop)
END0 = L(17) - 0.25; DUR = Ed(17) + 0.9
GRIM_T = (L(1) + 0.9, L(1) + 2.15)  # Grim standing far off on the shore treeline
SPEECH = X.Speech(np.load("vo/vo.npy"))

def V(lay, c): return K.cam(lay, *c)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
def put_bust(lay, spr, hx, hy, sc, t, ph=0.0, breathe=True, shadow=0.45):
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph) if breathe else (1, 1, 0, 0), shadow=shadow); return lay
def put_full(lay, spr, x, feet, sc, t, walking=False, ph=0.0):
    X.put_actor(lay, spr, x - 500 * sc, feet - 2440 * sc, sc, (1, 1, 0, 0) if walking else X.breath(t, ph), 1.0, shadow=0.25); return lay
def knock_env(t, t0, w=0.09): return max([math.exp(-((t - t0 - o) / w) ** 2) for o in KNOCK] + [0.0])

F_HOOK = ImageFont.truetype(A.F_ANTON, 96); F_HOOK2 = ImageFont.truetype(A.F_ANTON, 84)
F_CP = ImageFont.truetype(A.F_ANTON, 92); F_CP2 = ImageFont.truetype(A.F_ANTON, 56)
def hook_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 220), "PART 2:", font=F_HOOK, fill=(140, 210, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((W / 2, 340), "GRANDMA NEVER CAME HOME", font=F_HOOK2, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def comment_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 120, W - 50, 490), 30, fill=(8, 12, 20))
    d.text((W / 2, 215), "COMMENT 1", font=F_CP, fill=(140, 210, 255), anchor="mm"); d.text((W / 2, 300), "if you'd look down that hole", font=F_CP2, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 385), "COMMENT 2", font=ImageFont.truetype(A.F_ANTON, 60), fill=(140, 210, 255), anchor="mm"); d.text((W / 2, 455), "if you'd never set foot on ice again", font=ImageFont.truetype(A.F_ANTON, 50), fill=(255, 255, 255), anchor="mm")
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out

# ---------------------------------------------------------------- cached layers
@functools.lru_cache(maxsize=2)
def lake_dusk_blur(): return A.backdrop(A.build_lake("dusk", 1.0, False), 6)
@functools.lru_cache(maxsize=2)
def lake_dusk_grim():
    """the dusk lake; Grim standing far off at the edge of the spruce on the shore, right of the truck, tinted to the blue dark"""
    lay = A.build_lake("dusk", 1.0, False).copy()
    spr = A.grim_sprite("grim-full-body.png", 130, (0.62, 0.66, 0.76)); A.paste_sprite(lay, spr, 470, A.HZ - 130 + 14, 0.95)
    return lay
def lit_below(fr_lay, k=1.0):
    """cold light coming up from the hole onto whoever kneels over it (bottom of the frame)"""
    Hd, Wd = fr_lay.shape[:2]; yy = np.arange(Hd, dtype=np.float32)[:, None, None] / Hd
    g = np.clip((yy - 0.45) / 0.55, 0, 1) ** 1.5 * k
    return np.clip(fr_lay.astype(np.float32) * (1 + 0.15 * g) + g * np.array((20, 60, 110), np.float32), 0, 255).astype(np.uint8)
def theo_kneel(t, eyes="down", mouth="closed", lk=(0.0, 0.8), brows="worried", pose="flash", glow=1.0, breathe=True):
    lay = lake_dusk_blur().copy(); put_bust(lay, A.theo_bust(pose, eyes, mouth, lk, brows), 700, 1420, 1.25, t, breathe=breathe)
    return lit_below(lay, glow)
def kept(name):
    return {"dess": B.kept_dess(), "walt": B.kept_walt(), "theo": B.kept_theo()}[name] if not isinstance(name, int) else B.kept_stranger(name)
def crowd(base, rise=1.0):
    """dozens of the kept under the ice: strangers and the Underice itself further down, Grandpa and Grandma nearest"""
    pos = [(0, 260, 520, 0.42), (1, 1120, 560, 0.4), (2, 200, 1900, 0.44), (3, 1180, 1850, 0.38), (4, 650, 300, 0.36), (5, 820, 2150, 0.36),
           (0, 1250, 1150, 0.3), (2, 120, 1250, 0.3)]
    for i, x, y, s in pos: base = A.under_composite(base, kept(i), x, y, s, lerp(0.95, 0.45, rise))
    base = A.under_composite(base, A.underice(0.0, 0.0), 700, 1500, 0.55, lerp(0.95, 0.6, rise))
    base = A.under_composite(base, kept("walt"), 950, 1250, 0.62, lerp(0.9, 0.2, rise))
    base = A.under_composite(base, kept("dess"), 520, 900, 0.7, lerp(0.8, 0.12, rise))
    return base
@functools.lru_cache(maxsize=4)
def crowd_frame(rise_q):
    base = crowd(A.ice_base("dusk").copy(), rise_q / 4)
    return A.comp(np.clip(base, 0, 255).astype(np.uint8), B.top2("bare"))

def sleeve(c, x, y):
    """his green puffer sleeve coming in from the bottom of the frame: tapered, quilted, a knit cuff at the glove"""
    c.shape([(x - 96, y), (x + 96, y), (x + 150, y + 400), (x + 170, 2450), (x - 170, 2450), (x - 150, y + 400)], A.PUFF_G, 2.6)
    c.shape([(x + 50, y + 20), (x + 96, y), (x + 150, y + 400), (x + 170, 2450), (x + 90, 2450), (x + 80, y + 400)], sh_(A.PUFF_G, 0.8), 0)
    for k in range(1, 9):
        yy = y + k * 120; w = 96 + min(1, (yy - y) / 400) * 60
        c.stroke([(x - w, yy), (x, yy + 18), (x + w, yy)], 2.2, sh_(A.PUFF_G, 0.6))
    c.shape([(x - 92, y - 30), (x + 92, y - 30), (x + 98, y + 30), (x - 98, y + 30)], (40, 44, 50), 2.0, smooth=False)
def sh_(c, k): return tuple(int(v * k) for v in c)

# ---------------------------------------------------------------- shot list
def shots():
    return [
        (0.0, 2.8, "hook"), (2.8, L(1) - 0.1, "walk"),
        (L(1) - 0.1, L(1) + 2.3, "lake_grim"), (L(1) + 2.3, L(2) - 0.1, "shanty_door"),
        (L(2) - 0.1, L(2) + 2.2, "bucket"), (L(2) + 2.2, L(3) - 0.1, "cap"),
        (L(3) - 0.1, L(3) + 2.6, "ringscar"), (L(3) + 2.6, L(4) - 0.1, "theo_look"),
        (L(4) - 0.1, SC1, "wipe"), (SC1, SC1 + 1.2, "slap"),
        (SC1 + 1.2, L(5) + 2.0, "theo_fall"), (L(5) + 2.0, L(6) - 0.1, "print"),
        (L(6) - 0.1, L(6) + 2.4, "theo_turn"), (L(6) + 2.4, KH - 0.1, "hole"), (KH - 0.1, L(7) - 0.1, "knock"),
        (L(7) - 0.1, L(7) + 2.9, "theo_know"), (L(7) + 2.9, L(8) - 0.1, "hole_glow"),
        (L(8) - 0.1, L(9) - 0.1, "crawl"), (L(9) - 0.1, L(9) + 3.0, "grandma"), (L(9) + 3.0, L(10) - 0.1, "grandma_close"),
        (L(10) - 0.1, L(11) - 0.1, "eyes"), (L(11) - 0.1, L(11) + 3.0, "crowd"), (L(11) + 3.0, L(12) - 0.1, "walt"),
        (L(12) - 0.1, L(13) - 0.1, "chorus"), (L(13) - 0.1, L(13) + 2.4, "theo_horror"), (L(13) + 2.4, SC2, "still"),
        (SC2, L(14) - 0.1, "burst"), (L(14) - 0.1, L(15) - 0.1, "theo_kept"), (L(15) - 0.1, L(16), "theo_tap"),
        (L(16), END0, "loop"), (END0, DUR, "end")]
SHOTS = shots()

def frame(name, t, u, a, b):
    tint = (0.92, 0.96, 1.06); cap = True; lc = (0.5, 0.42); sb = 1700; gr = True
    if name == "hook":   # Theo kneeling over a hole, light coming up out of it
        fr = V(theo_kneel(t, "down", "closed"), mv((700, 1450, 1300), (700, 1420, 1180), u)); fr = hook_text(fr); cap = t > 1.5; sb = 1840
    elif name == "walk":   # out on the ice at blue hour, phone light on
        lay = A.build_lake("dusk", 1.0, False).copy(); x = lerp(330, 520, u); ph = round(t * 1.8 * 16) * (2 * math.pi) / 16
        put_full(lay, A.theo_full(ph, X.blink_eyes("open", t), "closed", (0.5, 0.0), "worried"), x, 1980, 0.36, t, True)
        fr = V(lay, mv((700, 1450, 1250), (660, 1500, 1050), u)); fr = hook_text(fr, max(0, 1 - u * 4)) if u < 0.25 else fr; lc = (0.45, 0.55)
    elif name == "lake_grim":   # her truck at the landing, the shanty door open (Grim far off on the treeline)
        lay = lake_dusk_grim() if GRIM_T[0] <= t < GRIM_T[1] else A.build_lake("dusk", 1.0, False)
        fr = V(lay, mv((560, 1250, 1300), (580, 1240, 1180), u)); lc = (0.4, 0.45)
    elif name == "shanty_door":
        fr = V(A.build_lake("dusk", 1.0, False), mv((820, 1420, 700), (820, 1430, 560), u)); lc = (0.5, 0.45); sb = 1800
    elif name in ("bucket", "cap", "ringscar"):
        lay = A.ice_view("dusk", None, top=B.top2("ring" if name == "ringscar" else "bucket"), extra=B.props_layer("ring"))
        cam = {"bucket": mv((480, 920, 800), (460, 930, 680), u), "cap": mv((960, 1550, 760), (960, 1550, 620), u), "ringscar": mv((700, 1200, 900), (700, 1200, 1350), u)}[name]
        fr = V(lay, cam); lc = (0.5, 0.45)
    elif name == "theo_look":
        fr = V(theo_kneel(t, X.blink_eyes("down", t), "closed", (0.0, 0.8), "worried", "idle", 0.4), mv((700, 1420, 1250), (700, 1400, 1150), u))
    elif name == "wipe":   # wiping the frost off the ring with his glove; a pale shape far under it
        gx = 700 + 90 * math.sin(t * 5); c = A.Canvas(1400, 2400); A.glove_top(c, gx, 1250, 1.3, 0, (44, 84, 58))
        sleeve(c, gx, 1460)
        d = lerp(0.95, 0.7, u); lay = A.ice_view("dusk", A.underice(0.0, 0.0), (700, 1500), 0.8, d, B.top2("ring"), extra=c.done())
        fr = V(lay, (700, 1250, 1000)); lc = (0.5, 0.5); cap = t < Ed(4) + 0.2
    elif name == "slap":   # the palm slams up flat against the ice right under his glove
        k = ease(min(1, u / 0.12)); c = A.Canvas(1400, 2400); A.glove_top(c, 700, 1250 + 60 * k, 1.3, 0, (44, 84, 58))
        sleeve(c, 700, 1460 + 60 * k)
        star = A.Canvas(1400, 2400); r = np.random.default_rng(3)
        for j in range(14): A._crack(star, r, 700, 1200, j / 14 * 6.28, r.uniform(160, 420), 3.0, (236, 246, 255, 255))
        hand = A.Canvas(1400, 2400); A.ui_hand(hand, 700, 1300, 1.9, 0, 0.0, 1.2)
        hrgb, hm = hand.done(); gh = cv2.GaussianBlur(hm, (0, 0), 30)
        spr = (hrgb, hm, np.stack([gh * 60, gh * 110, gh * 160], 2).astype(np.float16))
        base = A.ice_base("dusk").copy()
        M = np.float32([[1, 0, 0], [0, 1, 0]]); base = A.under_composite(base, spr, 700, 760, 1.0, lerp(0.5, 0.0, k))
        lay = A.comp(np.clip(base, 0, 255).astype(np.uint8), B.top2("ring")); lay = A.comp(lay, star.done()) if k > 0.5 else lay; lay = A.comp(lay, c.done())
        fr = V(lay, (700, 1250, lerp(1000, 900, u))); fr = shake(fr, t, 28 * (1 - u)); cap = False; lc = (0.5, 0.5)
        if u < 0.05: fr = cv2.add(fr, np.full_like(fr, 140))
    elif name == "theo_fall":
        fr = V(theo_kneel(t, "wide", "gasp", (0.0, 0.5), "worried", "scared", 0.6, False), mv((700, 1380, 1200), (700, 1340, 1300), u)); fr = shake(fr, t, 4 * (1 - u)); sb = 1800
    elif name == "print":   # where it hit: a star of cracks, and frost in the shape of a long hand
        star = A.Canvas(1400, 2400); r = np.random.default_rng(3)
        for j in range(14): A._crack(star, r, 700, 1200, j / 14 * 6.28, r.uniform(160, 420), 3.0, (236, 246, 255, 255))
        A.ui_hand(star, 700, 1300, 1.9, 0, 0.0, 1.2)
        rgb, m = star.done(); m = m * 0.5
        lay = A.ice_view("dusk", None, top=B.top2("ring"), extra=(rgb, m))
        fr = V(lay, mv((700, 1150, 1100), (700, 1150, 950), u)); lc = (0.5, 0.45)
    elif name == "theo_turn":
        fr = V(theo_kneel(t, "wide", "closed", (-0.9, 0.2), "worried", "flash", 0.3), mv((700, 1400, 1200), (680, 1400, 1100), u))
    elif name in ("hole", "knock", "hole_glow"):   # the fresh hole; the knock ripples the black water
        ages = [t - KH - o for o in KNOCK] if name == "knock" else []
        g = 0.0 if name == "hole" else (0.06 + 0.05 * knock_env(t, KH) if name == "knock" else lerp(0.06, 0.16, u))
        lay = A.ice_view("dusk", B.kept_dess(), (700, 1150), 0.9, 0.85 if name != "hole_glow" else lerp(0.85, 0.6, u), B.top2("hole"), extra=B.ripples(ages), glow_all=g)
        fr = V(lay, mv((700, 1200, 1100), (700, 1180, 900), u) if name != "knock" else (700, 1180, 900)); lc = (0.5, 0.45)
        if name == "knock": fr = shake(fr, t, 2.5 * knock_env(t, KH)); cap = False
    elif name == "theo_know":
        fr = V(theo_kneel(t, X.blink_eyes("wide", t), "closed", (0.0, 0.4), "worried", "idle", 0.5), mv((700, 1350, 1000), (700, 1340, 900), u)); sb = 1780
    elif name == "crawl":   # he crawls over and shines his light down
        fr = V(theo_kneel(t, "down", "open", (0.0, 0.9), "worried", "flash", 1.0), mv((700, 1450, 1250), (700, 1500, 1100), u))
    elif name in ("grandma", "grandma_close", "eyes"):   # Grandma under the water, glasses on their cord, smiling up at him
        d = {"grandma": lerp(0.5, 0.15, u), "grandma_close": 0.06, "eyes": 0.0}[name]
        lay = A.ice_view("dusk", B.kept_dess(), (700, 1150), 0.95, d, B.top2("hole"), glow_all=0.08)
        cam = {"grandma": mv((700, 1180, 1100), (700, 1180, 950), u), "grandma_close": mv((700, 1150, 800), (700, 1150, 700), u), "eyes": mv((700, 1110, 620), (700, 1105, 480), u)}[name]
        fr = V(lay, cam); lc = (0.5, 0.45); sb = 1820
    elif name == "crowd":   # pull back: more faces rising under the ice, dozens
        fr = V(crowd_frame(min(4, 1 + int(u * 4))), mv((700, 1200, 1000), (700, 1200, 1400), u)); lc = (0.5, 0.5); sb = 1850
    elif name == "walt":
        fr = V(crowd_frame(4), mv((960, 1250, 760), (950, 1240, 640), u)); lc = (0.5, 0.45); sb = 1820
    elif name == "chorus":   # every one of them knocking: their long fingers on the ice
        k = knock_env(t, CHORUS, 0.07); lay = A.ice_view("dusk", A.underice(1.0, round(k * 2) / 2), (700, 1150), 1.0, 0.1, B.top2("bare"))
        base = lay; fr = V(base, mv((900, 1050, 1300), (900, 1000, 1150), u)); fr = shake(fr, t, 1.5 * k); lc = (0.5, 0.45)
    elif name == "theo_horror":
        fr = V(theo_kneel(t, "wide", "gasp", (0.0, 0.8), "worried", "scared", 1.2, False), mv((700, 1340, 1000), (700, 1330, 880), u)); sb = 1780
    elif name == "still":   # silence: the black water in the hole goes perfectly still
        lay = A.ice_view("dusk", None, top=B.top2("hole")); fr = V(lay, (700, 1180, lerp(900, 820, u))); cap = False; lc = (0.5, 0.45)
    elif name == "burst":   # it breaks the surface for the first time
        k = ease(min(1, u / 0.12)); fr = V(B.burst_frame(round(k * 5) / 5), (700, 1200, lerp(1300, 1150, ease(min(1, u / 0.15)))))
        fr = shake(fr, t, 30 * (1 - u * 0.8)); cap = False; tint = (0.95, 0.98, 1.05)
        if u < 0.04: fr = cv2.add(fr, np.full_like(fr, 170))
    elif name in ("theo_kept", "theo_tap"):   # Theo under the ice now, beside Grandma; his long fingers learning the knock
        base = A.ice_base("dusk").copy(); base = A.under_composite(base, B.kept_dess(), 1050, 800, 0.62, 0.35)
        base = A.under_composite(base, B.kept_theo(), 640, 1150, 0.95, 0.05)
        k = knock_env(t, KT, 0.07) if name == "theo_tap" else 0.0
        hc = A.Canvas(1400, 2400); A.ui_hand(hc, 1060, 1500, 0.9, 20, k, 1.0); hr, hm = hc.done(); gh = cv2.GaussianBlur(hm, (0, 0), 20)
        base = A.under_composite(base, (hr, hm, np.stack([gh * 40, gh * 80, gh * 130], 2).astype(np.float16)), 700, 760, 1.0, 0.1)
        lay = A.comp(np.clip(base, 0, 255).astype(np.uint8), B.top2("bare"))
        fr = V(lay, mv((700, 1200, 1250), (720, 1180, 1050), u) if name == "theo_kept" else mv((900, 1300, 1000), (920, 1320, 900), u)); lc = (0.5, 0.45)
        if name == "theo_tap": fr = shake(fr, t, 2 * k); sb = 1800
    elif name == "loop":   # back to the hook frame: someone kneeling over the hole, light coming up out of it
        fr = V(theo_kneel(t, "down", "closed"), mv((700, 1420, 1180), (700, 1450, 1300), u)); fr = comment_text(fr, min(1, u / 0.08)); cap = False
    return fr, tint, cap, lc, sb, gr

F_END1 = ImageFont.truetype(A.F_ANTON, 150); F_END2 = ImageFont.truetype(K.FONT_B, 50); F_END3 = ImageFont.truetype(K.FONT_B, 58)
GRIM_END = A.grim_sprite("grim-peek-edge.png", 640, (0.9, 0.9, 0.95))
def end_card(u):
    im = Image.new("RGB", (W, H), (6, 8, 12))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 320, 340, W / 2 + 320, 780), fill=70)
    im = Image.composite(Image.new("RGB", (W, H), (60, 36, 12)), im, g.filter(ImageFilter.GaussianBlur(80))); d = ImageDraw.Draw(im)
    d.text((W / 2, 540), "CANDLEGRIM", font=F_END1, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 665), "UNDER THE ICE · PART 2", font=F_END2, fill=(150, 160, 176), anchor="mm")
    d.rounded_rectangle((W / 2 - 280, 840, W / 2 + 280, 960), 60, fill=(200, 16, 16)); d.text((W / 2, 900), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1040), "a new full story every Friday", font=F_END2, fill=(232, 226, 220), anchor="mm")
    d.text((W / 2, 1120), "hit like if it got you", font=ImageFont.truetype(K.FONT_B, 48), fill=(200, 196, 190), anchor="mm")
    fr = np.array(im)
    slide = ease(min(1, max(0, (u - 0.6) / 0.8)))
    w = GRIM_END[1].shape[1]; A.paste_sprite(fr, GRIM_END, W - w * slide, 1230)
    return fade(fr, u / 0.4) if u < 0.4 else fr

def render(t):
    for (a, b, name) in SHOTS:
        if a <= t < b: break
    else: a, b, name = SHOTS[-1]
    u = (t - a) / max(1e-6, b - a)
    if name == "end": return K.finish(end_card(t - a), t)
    fr, tint, cap, lc, sb, gr = frame(name, t, u, a, b)
    fr = K.grade(fr, tint=tint); fr = X.film(fr); fr = X.moody(fr, lc[0], lc[1], 0.15, 0.28); fr = X.bloom(fr)
    if a > 0.1 and t - a < 0.1 and name not in ("slap", "burst", "knock", "theo_tap", "chorus"): fr = fade(fr, 0.4 + 0.6 * (t - a) / 0.1)
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=sb)
    return fr

def audio():
    from mix import Mix, scare_sound
    import soundfile as sf
    m = Mix(DUR, 14)
    m.cold_wind(0.0, END0 + 0.5, 0.34, seed=5)                                  # the wind, colder and steadier at blue hour
    m.glass(0.3, SC1 - 0.6, 0.05, (1244.5, 1864.7), seed=5)                    # bowed-glass drone, a half step lower than Part 1
    m.glass(L(8), SC2 - 1.2, 0.07, (1244.5, 1864.7, 1661.2), seed=6)
    m.glass(L(14), END0 + 0.3, 0.06, (1318.5, 1975.5), seed=7)                 # Part 1's notes come back as Theo joins them
    m.hit(SING, scare_sound("ice_sing", np.random.default_rng(12)), 0.45)                 # the ice sings over the ring scar
    m.hit(KH, scare_sound("under_knock", np.random.default_rng(13), dist=0.2), 1.4)       # grandpa's knock, from the fresh hole
    for j, (dt, dd, g) in enumerate(((0.0, 0.5, 0.45), (0.37, 0.7, 0.35), (0.81, 0.6, 0.3), (1.13, 0.85, 0.25), (1.6, 0.75, 0.22))):   # a chorus of other families' knocks
        m.hit(CHORUS + dt, scare_sound("under_knock", np.random.default_rng(20 + j), dist=dd), g, pan=(-0.6, 0.5, -0.2, 0.7, 0.1)[j])
    m.hit(KT, scare_sound("under_knock", np.random.default_rng(31), dist=0.4), 0.9)      # Theo's own knock (the loop)
    m.write("vo/vo.npy", "audio.wav")
    y, sr = sf.read("audio.wav")
    def add(t0, x, peak):
        nonlocal y
        x = x / np.abs(x).max() * peak; i = int(t0 * sr); n = min(len(x), len(y) - i); y[i:i + n] += x[:n, None]
    add(SC1, scare_sound("ice_slap", np.random.default_rng(14)), 0.8)                     # early scare
    add(SC2, scare_sound("surface_gasp", np.random.default_rng(15)), 0.85)                # FINAL scare
    y = 0.86 * np.tanh(y / 0.86); y *= 0.62 / np.abs(y).max(); sf.write("audio.wav", y, sr, subtype="PCM_16")

def sheet(path="ep14_contact.jpg", step=2.0, extra=()):
    ts = sorted(list(np.arange(0.4, DUR, step)) + [SC1 + 0.1, SC1 + 0.5, KH + 0.7, SC2 + 0.15, SC2 + 0.8, (GRIM_T[0] + GRIM_T[1]) / 2] + list(extra)); ims = []
    for t in ts:
        im = cv2.resize(cv2.cvtColor(render(t), cv2.COLOR_RGB2BGR), (270, 480))
        cv2.putText(im, f"{t:.1f}", (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2, cv2.LINE_AA); ims.append(im)
    while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
    rows = [np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)]
    for k in range(0, len(rows), 3): cv2.imwrite(path.replace(".jpg", f"_{k // 3}.jpg"), np.vstack(rows[k:k + 3]))

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(cv2.cvtColor(render(t), cv2.COLOR_RGB2BGR), (360, 640)) for t in ts]
        while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite("ep14_stills.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "sheet": sheet()
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR, "SC1", SC1, "KH", KH, "CHORUS", CHORUS, "SC2", SC2, "KT", KT, "GRIM", GRIM_T)
    else:
        cuts = [0.0, L(5) - 0.1, L(9) - 0.1, L(13) - 0.1, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep014-under-the-ice-part-2.mp4", "audio.wav", jobs=1)
