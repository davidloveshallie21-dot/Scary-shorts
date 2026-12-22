"""CANDLEGRIM Short ep013 - UNDER THE ICE, PART 1 (folk horror / cryptid, third person, official realtoon style, vertical 1080x1920).
Structure: hook on the face under her boots (flash-forward), slow dread built on three knocks (far, seen, under her feet),
cliffhanger hit = the ice cracking in a ring around her; the last shot is the hook shot with the ring (loops).
usage: python3 ep13.py stills t1 t2 ... | sheet | audio | info | video"""
import sys, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R, lowbody as LB
import ep13art as A

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
KNOCK = (0.0, 0.62, 0.86, 1.52)          # Walt's knock: knock . knock-knock . knock (same onsets as mix 'under_knock')
K1 = Ed(7) + 0.25                        # 1st knock (far below, unseen) after "Then the line went slack."
SING = Ed(8) + 0.15                      # the ice sings
K2 = Ed(13) + 0.2                        # 2nd knock: we SEE the long fingers tap it
K3 = Ed(16) + 0.5                        # 3rd knock: right under her boots
CR = K3 + KNOCK[-1] + 0.4                # THE hit: the ice cracks in a ring round her
END0 = L(19) - 0.25; DUR = Ed(19) + 0.9
GRIM_T = (SING + 0.2, SING + 1.45)       # Grim peeks out of the shanty doorway in the wide shot
SPEECH = X.Speech(np.load("vo/vo.npy"))

def V(lay, c): return K.cam(lay, *c)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
def put_bust(lay, spr, hx, hy, sc, t, ph=0.0, breathe=True, shadow=0.45):
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph) if breathe else (1, 1, 0, 0), shadow=shadow); return lay
def put_full(lay, spr, x, feet, sc, t, walking=False, ph=0.0):
    X.put_actor(lay, spr, x - 500 * sc, feet - 2440 * sc, sc, (1, 1, 0, 0) if walking else X.breath(t, ph), 1.0, shadow=0.25); return lay
def knock_env(t, t0, w=0.09):
    """0..1 pulse at every knock of the rhythm starting at t0"""
    return max([math.exp(-((t - t0 - o) / w) ** 2) for o in KNOCK] + [0.0])

F_HOOK = ImageFont.truetype(A.F_ANTON, 92); F_HOOK2 = ImageFont.truetype(A.F_ANTON, 80)
F_CP = ImageFont.truetype(A.F_ANTON, 92); F_CP2 = ImageFont.truetype(A.F_ANTON, 60)
def hook_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 230), "SOMETHING UNDER THE ICE", font=F_HOOK2, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((W / 2, 350), "KNOWS MY HUSBAND'S KNOCK", font=F_HOOK2, fill=(140, 210, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def comment_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 120, W - 60, 480), 30, fill=(8, 12, 20))
    d.text((W / 2, 215), "COMMENT 1", font=F_CP, fill=(140, 210, 255), anchor="mm"); d.text((W / 2, 300), "if she should run", font=F_CP2, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 380), "COMMENT 2", font=F_CP2, fill=(140, 210, 255), anchor="mm"); d.text((W / 2, 445), "if she should knock back", font=ImageFont.truetype(A.F_ANTON, 54), fill=(255, 255, 255), anchor="mm")
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out

# ---------------------------------------------------------------- cached layers
@functools.lru_cache(maxsize=3)
def lake_blur(door=0.0): return A.backdrop(A.build_lake("dawn", door), 5)
@functools.lru_cache(maxsize=2)
def lake_grim():
    """the wide lake with the shanty door ajar and Grim peeking round the inside of the door jamb (tinted to the dark doorway)"""
    lay = A.build_lake("dawn", 0.45).copy(); s = 0.92
    d1 = A.SH_X - 40 * s; spr = A.grim_sprite("grim-peek-edge.png", 165, (0.7, 0.62, 0.6))
    w = spr[1].shape[1]; A.paste_sprite(lay, spr, d1 - w + 2, A.SH_Y - 300 * s + 40, 0.92)
    return lay
@functools.lru_cache(maxsize=4)
def boots_layer(): return None
@functools.lru_cache(maxsize=8)
def top(kind):
    if kind == "line": return A.ice_top("dawn", slack=0.0)
    if kind == "slack": return A.ice_top("dawn", slack=1.0)
    if kind == "frozen": return A.ice_top("dawn", slack=1.0, frozen=1.0)
    if kind == "half": return A.ice_top("dawn", slack=1.0, frozen=0.5)
    if kind == "bare": return A.ice_top("dawn", hole=False)
@functools.lru_cache(maxsize=4)
def dess_bucket(eyes="wide"):
    """Dess standing, bucket hanging from her right hand (screen right)"""
    rgb, m = A.dess_full(None, eyes, "gasp", (0.0, 0.3), "worried")
    c = A.Canvas(rgb.shape[1], rgb.shape[0]); A.bucket_side(c, 792, 1660, 0.95); b = c.done()
    hand = (rgb.copy(), m * 0)   # keep her hand in front of the handle
    yy, xx = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]]
    keep = m * ((yy > 1230) & (yy < 1370) & (xx > 700))
    out = A.over((rgb, m), b); out = (K.blend(out[0], rgb, keep), out[1])
    return out

def ui(press=0.0, tap=0.0): return A.underice(round(press, 1), round(tap, 1))

def pov_boots(t, glow, face_y, depth, ring_k=None):
    """her POV straight down at her boots and bucket; the face under the ice between them"""
    ring = A.ring_crack(round(min(1, ring_k), 1)) if ring_k is not None and ring_k > 0 else None
    return A.ice_view("dawn", ui(1.0, 0.0), (700, face_y), 1.0, depth, top("bare"), ring, boots=True, glow_all=glow)

# ---------------------------------------------------------------- shot list
def shots():
    return [
        (0.0, 2.6, "hook"), (2.6, L(1) - 0.1, "deep"),
        (L(1) - 0.1, L(1) + 2.3, "lake_walk"), (L(1) + 2.3, L(2) - 0.1, "dess_lake"),
        (L(2) - 0.1, L(2) + 2.2, "shanty_in"), (L(2) + 2.2, L(3) - 0.1, "photo"),
        (L(3) - 0.1, L(3) + 1.8, "photo2"), (L(3) + 1.8, L(4) - 0.1, "below_empty"),
        (L(4) - 0.1, L(4) + 2.6, "shanty_in2"), (L(4) + 2.6, L(5) - 0.1, "dess_close_in"),
        (L(5) - 0.1, L(6) - 0.1, "phone"),
        (L(6) - 0.1, L(6) + 1.9, "hole_line"), (L(6) + 1.9, L(7) - 0.1, "dess_rod"),
        (L(7) - 0.1, K1 - 0.15, "slack"), (K1 - 0.15, K1 + 1.6, "knock1"), (K1 + 1.6, L(8) + 1.8, "dess_freeze"),
        (L(8) + 1.8, L(9) - 0.1, "lake_wide"), (L(9) - 0.1, L(10) - 0.1, "dess_tell"),
        (L(10) - 0.1, L(11) - 0.1, "below_dess"), (L(11) - 0.1, L(12) - 0.2, "rising"),
        (L(12) - 0.2, L(12) + 3.1, "face"), (L(12) + 3.1, L(13) - 0.1, "ferns"),
        (L(13) - 0.1, L(14) - 0.1, "tap"), (L(14) - 0.1, L(15) - 0.1, "dess_horror"),
        (L(15) - 0.1, L(16) - 0.1, "frozen"), (L(16) - 0.1, K3 - 0.1, "stand"),
        (K3 - 0.1, L(17) - 0.1, "under_boots"), (L(17) - 0.1, L(18) - 0.2, "ring"),
        (L(18) - 0.2, END0, "loop"), (END0, DUR, "end")]
SHOTS = shots()

def frame(name, t, u, a, b):
    """returns (frame, tint, caption_on, light_centre, sub_bottom, graded)"""
    tint = (0.96, 0.97, 1.02); cap = True; lc = (0.5, 0.42); sb = 1700; gr = True
    if name == "hook":   # flash-forward: her boots, the bucket, the face pressed under the ice between them
        lay = pov_boots(t, 0.15, 1040, 0.05)
        fr = V(lay, mv((700, 1250, 1250), (700, 1200, 1120), u)); fr = hook_text(fr); cap = t > 1.4; lc = (0.5, 0.5); sb = 1820
    elif name == "deep":   # her line goes slack; far down, something pale
        lay = A.ice_view("dawn", ui(), (700, 1700), 0.55, 0.9, top("slack"))
        fr = V(lay, mv((700, 1250, 1300), (700, 1300, 1150), u)); fr = hook_text(fr, max(0, 1 - u * 4)) if u < 0.25 else fr; lc = (0.5, 0.5)
    elif name == "lake_walk":   # Dess crossing the ice to her shanty at dawn
        lay = A.build_lake("dawn").copy(); x = lerp(300, 470, u); ph = round(t * 1.5 * 16) * (2 * math.pi) / 16
        put_full(lay, A.dess_full(ph, X.blink_eyes("open", t), "closed", (0.4, 0.0)), x, 1960, 0.34, t, True)
        fr = V(lay, mv((700, 1450, 1250), (640, 1500, 1050), u)); lc = (0.4, 0.55)
    elif name == "dess_lake":
        lay = lake_blur().copy(); put_bust(lay, A.dess_bust("idle", X.blink_eyes("open", t, 0.4), "smile", (0.5, -0.1), "neutral"), 700, 1420, 1.25, t)
        fr = V(lay, mv((700, 1500, 1350), (700, 1480, 1250), u)); lc = (0.5, 0.45)
    elif name in ("shanty_in", "shanty_in2"):   # inside: Walt's photo pinned by the window
        lay = A.build_shanty_in().copy()
        look = (0.7, -0.3) if name == "shanty_in" else (0.6, -0.2)
        put_bust(lay, A.dess_bust("idle", X.blink_eyes("open" if name == "shanty_in" else "half", t, 0.2), SPEECH.mouth(t, ("smile", "smile")) if False else "smile", look, "worried"), 380, 1250, 1.1, t)
        cam = mv((700, 1150, 1250), (650, 1150, 1120), u) if name == "shanty_in" else mv((620, 1150, 1150), (600, 1150, 1050), u)
        fr = V(lay, cam); lc = (0.6, 0.35)
    elif name in ("photo", "photo2"):
        lay = A.build_shanty_in()
        fr = V(lay, mv((940, 735, 620), (940, 735, 520), u) if name == "photo" else mv((940, 735, 520), (940, 760, 430), u)); lc = (0.5, 0.4); sb = 1820
        if name == "photo2": tint = (0.9, 0.92, 1.0)
    elif name == "below_empty":   # "They never found him." - under the ice, looking up at a hole of light
        lay = A.from_below("dawn", None)
        fr = V(lay, mv((700, 1100, 1350), (700, 1000, 1250), u)); lc = (0.5, 0.25); tint = (0.92, 0.98, 1.05)
    elif name == "dess_close_in":
        lay = A.build_shanty_in().copy(); put_bust(lay, A.dess_bust("idle", X.blink_eyes("down", t), "closed", (0.3, 0.6), "worried"), 640, 1250, 1.1, t)
        fr = V(lay, mv((640, 1050, 900), (640, 1040, 820), u)); lc = (0.5, 0.35); sb = 1760
    elif name == "phone":
        lay = A.phone_shot([("me", "Home by noon, baby.\nFish fry tonight."), ("them", "ok Gma. be careful\non that ice")])
        fr = V(lay, mv((700, 1300, 1300), (700, 1250, 1150), u)); lc = (0.5, 0.45); sb = 1840
    elif name == "hole_line":   # the fresh hole, line straight down
        lay = A.ice_view("dawn", None, top=top("line"))
        fr = V(lay, mv((700, 1200, 1200), (700, 1180, 1000), u)); lc = (0.5, 0.45)
    elif name == "dess_rod":   # sitting on her bucket, jig rod in hand, sunrise behind
        lay = lake_blur().copy(); put_bust(lay, A.dess_bust("idle", X.blink_eyes("open", t, 0.7), "closed", (0.3, 0.7), "neutral"), 600, 1460, 1.25, t)
        c = A.Canvas(1400, 2400); c.stroke([(820, 2300), (1060, 1820), (1300, 1500)], 7, (40, 40, 46)); c.stroke([(1300, 1500), (1310, 2400)], 1.4, (236, 236, 230)); lay = A.comp(lay, c.done())
        fr = V(lay, mv((700, 1500, 1350), (720, 1500, 1250), u)); lc = (0.45, 0.45)
    elif name == "slack":
        lay = A.ice_view("dawn", None, top=top("slack"))
        fr = V(lay, mv((780, 1050, 1000), (760, 1080, 880), u)); lc = (0.5, 0.45)
    elif name == "knock1":   # the knock: the black water in the hole shivers with each one, a faint glow far below
        k = knock_env(t, K1); g = 0.04 + 0.12 * k
        lay = A.ice_view("dawn", ui(), (700, 1500), 0.5, 0.95, top("slack"), glow_all=g)
        fr = V(lay, (700, 1180, 900)); fr = shake(fr, t, 3 * k); lc = (0.5, 0.45); cap = False
    elif name == "dess_freeze":
        lay = lake_blur().copy(); put_bust(lay, A.dess_bust("idle", "wide", "closed", (0.0, 0.6), "worried"), 700, 1440, 1.3, t, breathe=False)
        fr = V(lay, mv((700, 1260, 1000), (700, 1250, 880), u)); lc = (0.5, 0.35); sb = 1780
    elif name == "lake_wide":   # the whole lake listens; the ice sings. (Grim in the shanty doorway)
        lay = lake_grim() if GRIM_T[0] - 0.4 <= t < GRIM_T[1] + 0.4 else A.build_lake("dawn", 0.45).copy()
        if t >= GRIM_T[1] or t < GRIM_T[0]: lay = A.build_lake("dawn", 0.45)
        fr = V(lay, mv((760, 1350, 1250), (780, 1330, 1150), u)); lc = (0.6, 0.5)
    elif name == "dess_tell":
        lay = lake_blur().copy(); put_bust(lay, A.dess_bust("idle", X.blink_eyes("open", t, 0.1), "closed", (-0.6, 0.2), "worried"), 700, 1440, 1.25, t)
        fr = V(lay, mv((700, 1450, 1250), (690, 1440, 1150), u)); lc = (0.5, 0.4)
    elif name == "below_dess":   # from under the water: her face looking down into the hole
        lay = A.from_below("dawn", "dess")
        fr = V(lay, mv((700, 1000, 1300), (700, 900, 1000), u)); lc = (0.5, 0.25); tint = (0.92, 0.98, 1.05)
    elif name == "rising":   # under the clear black ice, something pale rising
        d = lerp(0.9, 0.35, ease(u)); lay = A.ice_view("dawn", ui(), (700, lerp(1500, 1250, ease(u))), lerp(0.6, 0.85, u), d, top("slack"))
        fr = V(lay, mv((700, 1200, 1300), (700, 1150, 1200), u)); lc = (0.5, 0.5)
    elif name == "face":   # the face pressed to the ice: lantern eyes, the smile
        d = lerp(0.25, 0.0, ease(min(1, u * 1.5))); lay = A.ice_view("dawn", ui(1.0), (700, 1150), 1.0, d, top("bare"))
        fr = V(lay, mv((700, 1180, 700), (700, 1170, 560), u)); lc = (0.5, 0.5); sb = 1820
    elif name == "ferns":   # pull back: its hair spreading under the ice like frost
        lay = A.ice_view("dawn", ui(1.0), (700, 1150), 1.0, 0.0, top("bare"))
        fr = V(lay, mv((700, 1150, 800), (700, 1150, 1350), u)); lc = (0.5, 0.5); sb = 1850
    elif name == "tap":   # its long fingers tap the ice from below - Walt's knock
        k = knock_env(t, K2, 0.07); lay = A.ice_view("dawn", ui(1.0, round(k * 2) / 2), (700, 1150), 1.0, 0.0, top("bare"))
        hx, hy = 1000, 900
        fr = V(lay, mv((hx - 40, hy + 20, 820), (hx, hy, 700), u)); fr = shake(fr, t, 2.5 * k); lc = (0.5, 0.45); cap = t < K2 - 0.1
    elif name == "dess_horror":
        lay = lake_blur().copy(); put_bust(lay, A.dess_bust("scared", "wide", "gasp", (0.0, 0.7), "worried"), 700, 1440, 1.3, t, breathe=False)
        fr = V(lay, mv((700, 1300, 1050), (700, 1290, 960), u)); fr = shake(fr, t, 1.5); lc = (0.5, 0.35); sb = 1780
    elif name == "frozen":   # the hole has frozen over, solid, her line frozen in
        lay = A.ice_view("dawn", None, top=top("frozen"))
        fr = V(lay, mv((700, 1180, 1250), (700, 1180, 820), u)); lc = (0.5, 0.45)
    elif name == "stand":   # grabs the bucket, stands to run
        lay = A.build_lake("dawn", 0.0, False).copy(); rise = ease(min(1, u / 0.4))
        put_full(lay, dess_bucket(), 640, lerp(2080, 1990, rise), 0.42, t)
        fr = V(lay, mv((660, 1600, 1100), (660, 1560, 1020), u)); lc = (0.45, 0.45); sb = 1800
    elif name == "under_boots":   # silence; then the knock comes from right under her boots, the light coming up under them
        k = knock_env(t, K3); g = 0.1 + 0.25 * ease(min(1, max(0, (t - K3) / 1.6))) + 0.25 * k
        rk = (t - CR) / 0.45 if t >= CR else None
        lay = pov_boots(t, g, lerp(1250, 1040, ease(min(1, max(0, (t - K3 + 0.5) / 2.0)))), lerp(0.5, 0.05, ease(min(1, max(0, (t - K3 + 0.5) / 2.0)))), rk)
        fr = V(lay, (700, 1220, 1250)); amp = 3 * k + (26 * max(0, 1 - (t - CR) / 1.2) if t >= CR else 0)
        fr = shake(fr, t, amp); cap = False; lc = (0.5, 0.5)
        if CR <= t < CR + 0.07: fr = cv2.add(fr, np.full_like(fr, 150))
    elif name in ("ring", "loop"):   # the perfect ring round her; last shot = the hook shot with the ring (loops)
        lay = pov_boots(t, 0.45 + 0.08 * math.sin(t * 5), 1040, 0.05, 1.0)
        cam = mv((700, 1220, 1250), (700, 1230, 1350), u) if name == "ring" else mv((700, 1250, 1300), (700, 1250, 1250), u)
        fr = V(lay, cam); lc = (0.5, 0.5); sb = 1830
        if name == "loop": fr = comment_text(fr, min(1, u / 0.08)); cap = False
    return fr, tint, cap, lc, sb, gr

F_END1 = ImageFont.truetype(A.F_ANTON, 150); F_END2 = ImageFont.truetype(K.FONT_B, 50); F_END3 = ImageFont.truetype(K.FONT_B, 58)
F_ENDP = ImageFont.truetype(A.F_ANTON, 120)
GRIM_END = A.grim_sprite("grim-peek-edge.png", 640, (0.9, 0.9, 0.95))
def end_card(u):
    im = Image.new("RGB", (W, H), (6, 8, 12))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 320, 300, W / 2 + 320, 760), fill=70)
    im = Image.composite(Image.new("RGB", (W, H), (60, 36, 12)), im, g.filter(ImageFilter.GaussianBlur(80))); d = ImageDraw.Draw(im)
    d.text((W / 2, 470), "CANDLEGRIM", font=F_END1, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 590), "UNDER THE ICE · PART 1", font=F_END2, fill=(150, 160, 176), anchor="mm")
    d.text((W / 2, 760), "PART 2 TOMORROW", font=F_ENDP, fill=(140, 210, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    d.rounded_rectangle((W / 2 - 280, 900, W / 2 + 280, 1020), 60, fill=(200, 16, 16)); d.text((W / 2, 960), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1090), "so you don't miss it", font=F_END2, fill=(232, 226, 220), anchor="mm")
    d.text((W / 2, 1160), "a new full story every Friday", font=ImageFont.truetype(K.FONT_B, 44), fill=(190, 188, 184), anchor="mm")
    fr = np.array(im)
    slide = ease(min(1, max(0, (u - 0.6) / 0.8)))
    w = GRIM_END[1].shape[1]; A.paste_sprite(fr, GRIM_END, W - w * slide, 1240)
    return fade(fr, u / 0.4) if u < 0.4 else fr

def render(t):
    for (a, b, name) in SHOTS:
        if a <= t < b: break
    else: a, b, name = SHOTS[-1]
    u = (t - a) / max(1e-6, b - a)
    if name == "end": return K.finish(end_card(t - a), t)
    fr, tint, cap, lc, sb, gr = frame(name, t, u, a, b)
    fr = K.grade(fr, tint=tint); fr = X.film(fr); fr = X.moody(fr, lc[0], lc[1], 0.15, 0.28); fr = X.bloom(fr)
    if a > 0.1 and t - a < 0.1 and name not in ("under_boots", "knock1", "tap"): fr = fade(fr, 0.4 + 0.6 * (t - a) / 0.1)
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=sb)
    return fr

def audio():
    from mix import Mix, scare_sound
    import soundfile as sf
    m = Mix(DUR, 13)
    m.cold_wind(0.0, END0 + 0.5, 0.30, seed=1)                                  # thin cold wind across the open ice, the whole way
    m.glass(0.3, K1 - 0.5, 0.05, (1318.5, 1975.5, 1568.0), seed=1)             # very sparse bowed-glass drone (normal morning, faint)
    m.glass(L(10), K2 - 0.3, 0.07, (1396.9, 2093.0, 1318.5), seed=2)           # creeping in as she looks down, higher and closer
    m.glass(L(15), K3 - 0.5, 0.06, (1480.0, 2217.5), seed=3)                   # the frozen hole
    m.glass(L(17), END0 + 0.3, 0.06, (1318.5, 1975.5), seed=4)                 # over the ring / loop
    m.hit(K1, scare_sound("under_knock", np.random.default_rng(1), dist=0.85), 1.25)     # 1: far below, unseen
    m.hit(SING, scare_sound("ice_sing", np.random.default_rng(2)), 0.5)                  # the lake ice singing as it shifts
    m.hit(K2, scare_sound("under_knock", np.random.default_rng(3), dist=0.35), 0.95)    # 2: we see the fingers tap
    m.write("vo/vo.npy", "audio.wav")
    y, sf_ = sf.read("audio.wav")
    def add(t0, x, peak):
        nonlocal y
        x = x / np.abs(x).max() * peak; i = int(t0 * sf_); n = min(len(x), len(y) - i); y[i:i + n] += x[:n, None]
    add(K3, scare_sound("under_knock", np.random.default_rng(4), dist=0.0), 0.62)       # 3: right under her boots (in silence)
    add(CR, scare_sound("ice_crack_ring", np.random.default_rng(5)), 0.85)              # THE hit
    y = 0.86 * np.tanh(y / 0.86); y *= 0.62 / np.abs(y).max(); sf.write("audio.wav", y, sf_, subtype="PCM_16")

def sheet(path="ep13_contact.jpg", step=2.0, extra=()):
    ts = sorted(list(np.arange(0.4, DUR, step)) + [K1 + 0.3, K2 + 0.65, CR + 0.15, CR + 0.6, (GRIM_T[0] + GRIM_T[1]) / 2] + list(extra)); ims = []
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
        cv2.imwrite("ep13_stills.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "sheet": sheet()
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR, "K1", K1, "SING", SING, "K2", K2, "K3", K3, "CR", CR, "GRIM", GRIM_T)
    else:
        cuts = [0.0, L(5) - 0.1, L(10) - 0.1, L(16) - 0.1, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep013-under-the-ice-part-1.mp4", "audio.wav", jobs=1)
