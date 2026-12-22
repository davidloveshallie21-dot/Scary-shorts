"""CANDLEGRIM Short ep010 - THE LAST WALK-IN (occult / body horror, third person, official realtoon style, vertical 1080x1920).
Structure: hook on the photo of herself, slow escalation, FAKE-OUT at ~32.6 s (the hair dryer drops off its hook), the REAL scare late
at ~64.7 s (the mirror), looping ending (another salon, another photo).
usage: python3 ep10.py stills t1 t2 ... | sheet | audio | info | video"""
import sys, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R, lowbody as LB
import ep10art as A

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
FO = Ed(7) + 0.45                      # fake-out: the dryer slips off its hook (in the silence after line 7)
SC0 = Ed(15) + 0.5                     # THE scare: the mirror (in the silence after "...and looked up.")
GRIM0, GRIM1 = L(6) + 0.25, L(6) + 1.45    # Grim in the back-room doorway, reflected in the mirror
END0 = Ed(20) + 0.25; DUR = Ed(21) + 1.0

# ---------------------------------------------------------------- helpers
def V(lay, c): return K.cam(lay, *c)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
def q(x, n=10): return round(x * n) / n
def ros_body(lay, x, feet, sc, t, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", ph=0.0, shadow=0.3):
    spr = LB.full_body(A.ROS, A.ROS_LEGS, None, X.blink_eyes(eyes, t, ph), mouth, tuple(lk), brows, pose)
    X.put_actor(lay, spr, x - 500 * sc, feet - 2520 * sc, sc, X.breath(t, ph), 1.0, shadow=shadow)
def ros_bust(fr, hx, hy, sc, t, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", ph=0.0, blink=True):
    e = X.blink_eyes(eyes, t, ph) if blink else eyes
    spr = R.person(A.ROS, pose, e, mouth, X.eye_darts(lk, t, ph, 0.12) if blink else tuple(lk), brows)
    X.put_actor(fr, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph), shadow=0.4)
def put(lay, spr, cx, base, sc, base_y_in_spr, alpha=1.0):
    rgb, a = spr; X.put_actor(lay, (rgb, a), cx - a.shape[1] / 2 * sc, base - base_y_in_spr * sc, sc, (1, 1, 0, 0), alpha, shadow=0.25)
def blur_bg(layer, c, sig=10, k=0.8):
    fr = V(layer, c); return (cv2.GaussianBlur(fr, (0, 0), sig) * k).astype(np.uint8)

# Grim (channel mascot): owner art, only scaled + darkened to the doorway's light, no sound
_G = np.array(Image.open("../shared/mascot/grim-peek-edge.png").convert("RGBA"))
GRIM = (cv2.resize(_G[..., :3], (118, 394), interpolation=cv2.INTER_AREA), cv2.resize(_G[..., 3].astype(np.float32) / 255, (118, 394), interpolation=cv2.INTER_AREA))
GRIM_DIM = (np.clip(GRIM[0].astype(np.float32) * np.array([0.5, 0.4, 0.5]), 0, 255).astype(np.uint8), GRIM[1])
def grim_in_door(lay):   # right edge lined up with the inner right jamb of the back-room doorway, in the dark
    x1 = A.DOOR[2]; A.comp(lay, GRIM_DIM[0], GRIM_DIM[1], x1 - 118, 860, 0.92)

# mirror shots: a strip of the vanity frame + bulbs around the picture tells the viewer we're looking INTO the mirror
_MF = None
def mirror_frame(fr):
    global _MF
    if _MF is None:
        m = np.zeros((H, W), np.float32); m[:, :34] = 1; m[:, -34:] = 1; m[:30] = 1
        rgb = np.zeros((H, W, 3), np.uint8); rgb[:] = (226, 220, 208)
        bulbs = np.zeros((H, W), np.float32)
        for y in range(120, H, 230):
            for x in (17, W - 17): cv2.circle(bulbs, (x, y), 15, 1.0, -1)
        for x in range(120, W, 230): cv2.circle(bulbs, (x, 15), 13, 1.0, -1)
        _MF = (rgb, m, bulbs)
    rgb, m, bulbs = _MF
    out = K.blend(fr, rgb, m * 0.92); out = K.blend(out, np.full_like(out, (255, 236, 190)), bulbs)
    return A.glow(out, bulbs, (255, 190, 110), 22, 0.55)

CHAIR = (560, 1600, 0.85)      # chair sprite placement in the mirror view: centre x, seat y, scale (sprite seat at 1130)
def chair(lay, who="client", hl=0.0, photo=False, mouth="smile"):
    cx, seat, sc = CHAIR; put(lay, A.chair_sprite(who, q(hl), photo, 0, mouth), cx, seat, sc, 1130)
def tress_at(lay, x, base, sc, rise=1.0, arms=0.0, blades=1.0, dressed=False, lean=0.0, t=0.0, smoke=1.0):
    spr = A.tress(q(rise, 20), q(arms), q(blades), dressed, q(lean), 0)
    put(lay, spr, x, base, sc, 1750)
    if smoke > 0 and rise > 0.3:   # strands drifting off it like smoke
        top = base - (1750 - 100) * sc * rise
        lay[:] = A.drift(lay, int(x - 260 * sc), int(top - 120), int(x + 260 * sc), int(top + 700 * sc), t, 26, smoke)

def mirror_scene(t, hl=0.0, ros=None, tr=None, who="client", photo=False, grim=False, dark=0.0):
    lay = A.build_mirror_view(dark).copy()
    if grim: grim_in_door(lay)
    if tr: tress_at(lay, t=t, **tr)
    if ros: ros_body(lay, **ros, t=t)
    if who: chair(lay, who, hl, photo)
    return lay

F_HOOK = ImageFont.truetype(A.F_ANTON, 120); F_CM = ImageFont.truetype(A.F_ANTON, 112); F_CM2 = ImageFont.truetype(A.F_ANTON, 84)
def hook_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 230), "SHE WANTED HER HAIR.", font=F_HOOK, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((W / 2, 380), "THEN HER FACE.", font=F_HOOK, fill=(255, 80, 170), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def comment_card(fr, u):
    fr = (fr * 0.42).astype(np.uint8); im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 560), "COMMENT", font=F_CM, fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    for i, (n, s, col) in enumerate((("1", "IF YOU'D FINISH THE CUT", (255, 255, 255)), ("2", "IF YOU'D RUN", (255, 80, 170)))):
        if u > 0.05 + i * 0.3:
            y = 820 + i * 260
            d.rounded_rectangle((90, y - 80, 250, y + 80), 30, fill=col); d.text((170, y), n, font=F_CM, fill=(20, 16, 20), anchor="mm")
            d.text((290, y), s, font=F_CM2 if len(s) > 14 else F_CM, fill=col, anchor="lm", stroke_width=6, stroke_fill=(0, 0, 0))
    return np.array(im)

# ---------------------------------------------------------------- shot list
def shots():
    return [
        (0.0, 2.0, "hook"), (2.0, L(1) - 0.1, "ext_walkin"), (L(1) - 0.1, L(2) - 0.1, "exactly"),
        (L(2) - 0.1, L(2) + 2.0, "photo_close"), (L(2) + 2.0, L(3) - 0.1, "ros_react1"),
        (L(3) - 0.1, L(3) + 2.7, "room_wide"), (L(3) + 2.7, L(4) - 0.1, "ros_resolve"),
        (L(4) - 0.1, L(4) + 2.5, "client_head"), (L(4) + 2.5, L(5) - 0.1, "client_hair"),
        (L(5) - 0.1, L(5) + 2.0, "cut1"), (L(5) + 2.0, L(6) - 0.1, "grown"),
        (L(6) - 0.1, L(7) - 0.1, "faster"),
        (L(7) - 0.1, L(7) + 2.6, "sweep"), (L(7) + 2.6, FO - 0.3, "pile"),
        (FO - 0.3, FO + 0.85, "dryer"), (FO + 0.85, L(8) - 0.1, "startle"),
        (L(8) - 0.1, L(8) + 1.8, "dangle"), (L(8) + 1.8, L(9) - 0.1, "relief"),
        (L(9) - 0.1, L(10) - 0.1, "sit_up"), (L(10) - 0.1, L(10) + 2.8, "rise"), (L(10) + 2.8, L(11) - 0.1, "tress_full"),
        (L(11) - 0.1, L(12) - 0.1, "blades"),
        (L(12) - 0.1, L(12) + 3.0, "slide"), (L(12) + 3.0, L(13) - 0.1, "behind"),
        (L(13) - 0.1, L(14) - 0.1, "finish"), (L(14) - 0.1, L(15) - 0.1, "lastcut"), (L(15) - 0.1, SC0, "look_up"),
        (SC0, L(16) - 0.15, "scare"), (L(16) - 0.15, L(17) - 0.1, "mirror_hold"), (L(17) - 0.1, L(18) - 0.1, "hands"),
        (L(18) - 0.1, L(19) - 0.1, "ext2"), (L(19) - 0.1, L(20) - 0.1, "exactly2"), (L(20) - 0.1, END0, "comment"), (END0, DUR, "end")]
SHOTS = shots()

def frame(name, t, u, a, b):
    """returns (frame, tint, caption_on, light_centre, sub_bottom, graded)"""
    tint = (1.0, 0.94, 0.98); cap = True; lc = (0.5, 0.42); sb = 1700; gr = True
    if name == "hook":   # the scariest frame first: her own photo held out by fingers that are too long
        fr = V(A.hand_photo("ros"), mv((600, 1000, 1120), (650, 1000, 980), u)); fr = hook_text(fr); cap = False; lc = (0.55, 0.45)
    elif name == "ext_walkin":   # the salon at night; the last walk-in standing at the door
        lay = A.build_exterior(0).copy(); put(lay, A.client_stand(), 1150, 1990, 0.62, 2520)
        fr = V(lay, mv((670, 1200, 1340), (790, 1330, 1200), u)); fr = hook_text(fr, max(0, 1 - u * 4)) if u < 0.25 else fr; lc = (0.5, 0.45); tint = (0.92, 0.9, 1.04)
    elif name == "exactly":
        lay = mirror_scene(t, 0.0, dict(x=860, feet=1820, sc=0.52, eyes="half", lk=(-0.6, 0.6), brows="raised"), photo=True)
        fr = mirror_frame(V(lay, mv((700, 1180, 1000), (690, 1170, 940), u)))
    elif name == "photo_close":
        fr = V(A.hand_photo("ros"), mv((790, 1050, 760), (800, 1060, 640), u)); lc = (0.6, 0.45)
    elif name == "ros_react1":
        fr = blur_bg(A.build_mirror_view(), (800, 1100, 900)); ros_bust(fr, 540, 760, 1.55, t, "wide", "closed", (0, 0.5), "worried", ph=0.4)
        fr = V(fr, mv((540, 960, 1080), (540, 930, 1020), u)); lc = (0.5, 0.38)
    elif name == "room_wide":   # she snaps the cape, picks up her shears: the client from behind, hair over the chair to the floor
        lay = A.build_room().copy(); ros_body(lay, 330, 2230, 0.62, t, "open", "closed", (0.6, 0.4), "neutral", "cut" if u > 0.35 else "idle", 0.2)
        put(lay, A.client_back(0.0), 760, 1720, 0.72, 1130)
        fr = V(lay, mv((650, 1240, 1300), (620, 1340, 1180), u)); lc = (0.45, 0.42)
    elif name == "ros_resolve":
        fr = blur_bg(A.build_room(), (700, 900, 900), 9); ros_bust(fr, 520, 760, 1.5, t, "open", "grim", (0.4, 0.3), "neutral", "cut", ph=0.1)
        fr = V(fr, mv((540, 980, 1080), (540, 960, 1000), u)); lc = (0.5, 0.4)
    elif name == "client_head":   # her face hidden; one eye watching through the gap
        lay = mirror_scene(t, 0.0, dict(x=860, feet=1820, sc=0.52, eyes="down", lk=(-0.5, 0.8), pose="cut"))
        fr = mirror_frame(V(lay, mv((580, 1080, 560), (575, 1070, 480), u))); sb = 1800
    elif name == "client_hair":   # tilt down to where her hair lies on the tile
        lay = mirror_scene(t, 0.1, dict(x=860, feet=1820, sc=0.52, eyes="down", lk=(-0.5, 0.8), pose="cut"))
        fr = mirror_frame(V(lay, mv((600, 1400, 700), (600, 1600, 760), u)))
    elif name == "cut1":
        op = 1.0 - ease(min(1, max(0, (u - 0.45) / 0.2)))
        fr = V(A.cut_close(0.0, q(op, 5)), mv((620, 1100, 1150), (620, 1080, 1050), u)); lc = (0.5, 0.5)
    elif name == "grown":   # it has grown back past where she cut
        lay = mirror_scene(t, q(0.2 + 0.4 * u), dict(x=860, feet=1820, sc=0.52, eyes="wide", lk=(-0.4, 0.9), brows="worried", pose="cut2"))
        fr = mirror_frame(V(lay, mv((660, 1200, 1000), (640, 1260, 1000), u)))
    elif name == "faster":   # wide in the mirror: she cuts faster, the hair spreads over the tile (Grim in the back-room door, ~1 s)
        pose = "cut" if int(t * 5) % 2 else "cut2"
        lay = mirror_scene(t, q(0.6 + 0.4 * u), dict(x=860, feet=1820, sc=0.52, eyes="wide", lk=(-0.5, 0.8), brows="angry", pose=pose), grim=GRIM0 <= t < GRIM1)
        fr = mirror_frame(V(lay, mv((800, 1200, 1180), (790, 1210, 1120), u)))
    elif name == "sweep":   # she sweeps it all into the corner pile
        lay = A.build_mirror_view().copy(); tress_at(lay, A.PILE[0], A.PILE[1], 0.62, 0.0, smoke=0)
        ros_body(lay, lerp(900, 980, u), 1860, 0.54, t, "down", "closed", (0.6, 0.7), "neutral", "sweep", 0.3)
        chair(lay, "empty")
        fr = mirror_frame(V(lay, mv((850, 1300, 1100), (900, 1320, 1000), u)))
    elif name == "pile":     # every colour of hair, a whole week of it
        lay = A.build_mirror_view().copy(); tress_at(lay, A.PILE[0], A.PILE[1], 0.62, 0.0, smoke=0)
        fr = mirror_frame(V(lay, mv((1080, 1560, 640), (1110, 1580, 560), u))); sb = 1800
    elif name == "dryer":    # FAKE-OUT: the hair dryer drops off its holder and swings on its cord
        lay = A.build_room().copy(); hx, hy = A.DRYER_HOLD; ds = A.dryer_sprite()
        fall = max(0.0, (t - FO) / 0.32)
        if fall <= 0: lay = K.paste(lay, ds[0], ds[1], hx - 126, hy - 110, 0.7)
        else:
            k = min(1, fall); ang = lerp(0, 160, ease(k)) + (0 if k < 1 else 30 * math.sin((t - FO - 0.32) * 9) * math.exp(-(t - FO) * 1.5))
            yy = lerp(hy - 110, hy + 150, ease(k)); lay = K.paste(lay, ds[0], ds[1], hx - 126, yy, 0.7, ang)
            cv2.line(lay, (hx + 18, 1140), (int(hx), int(yy + 200)), (40, 38, 46), 5, cv2.LINE_AA)
        fr = V(lay, (1040, 1180, 700))
        if 0 <= t - FO - 0.3 < 0.25: fr = shake(fr, t, 14)
        lc = (0.6, 0.45); cap = False
    elif name == "startle":
        fr = blur_bg(A.build_room(), (900, 1000, 900), 10); ros_bust(fr, 520, 760, 1.5, t, "wide", "gasp", (0.8, 0.0), "worried", "scared", 0.5, blink=False)
        fr = shake(V(fr, mv((540, 960, 1020), (540, 960, 980), u)), t, 6 * (1 - u)); cap = False
    elif name == "dangle":
        lay = A.build_room().copy(); hx, hy = A.DRYER_HOLD; ds = A.dryer_sprite(); ang = 160 + 12 * math.sin((t - FO) * 3) * math.exp(-(t - FO) * 0.5)
        lay = K.paste(lay, ds[0], ds[1], hx - 126, hy + 150, 0.7, ang); cv2.line(lay, (hx + 18, 1140), (hx, hy + 350), (40, 38, 46), 5, cv2.LINE_AA)
        fr = V(lay, mv((1010, 1250, 760), (1040, 1260, 700), u)); lc = (0.6, 0.45)
    elif name == "relief":   # she laughs at herself; behind her, over her shoulder, the corner is still just a pile
        fr = blur_bg(A.mirror_scene_bg(), (950, 1300, 900), 6, 0.85); ros_bust(fr, 430, 800, 1.45, t, "half", "smile", (-0.3, 0.2), "raised", "hand_cheek", 0.6)
        fr = V(fr, mv((540, 960, 1080), (540, 940, 1030), u)); lc = (0.42, 0.4)
    elif name == "sit_up":   # in the mirror, behind her back, the pile sits up
        rise = 0.5 * ease(u)
        lay = mirror_scene(t, 0.3, dict(x=860, feet=1820, sc=0.52, eyes="down", lk=(-0.5, 0.8), pose="cut"), tr=dict(x=A.PILE[0], base=A.PILE[1], sc=0.62, rise=rise))
        fr = mirror_frame(V(lay, mv((880, 1170, 1150), (940, 1170, 900), u)))
    elif name == "rise":
        lay = mirror_scene(t, 0.3, dict(x=860, feet=1820, sc=0.52, eyes="down", lk=(-0.5, 0.8), pose="cut2"), tr=dict(x=A.PILE[0], base=A.PILE[1], sc=0.72, rise=0.5 + 0.5 * ease(u)))
        fr = mirror_frame(V(lay, mv((940, 1170, 900), (940, 1100, 900), u)))
    elif name == "tress_full":   # every client's hair, packed into one tall shape
        bg = blur_bg(A.build_mirror_view(), (1000, 1300, 800), 8, 0.6)
        tress_at(bg, 560, 1900, 0.95, 1.0, 0.0, 0.0, t=t)
        fr = V(bg, mv((540, 1000, 1080), (540, 800, 820), u)); lc = (0.45, 0.35); tint = (0.96, 0.92, 1.0)
    elif name == "blades":
        ext = ease(min(1, u / 0.8)); fr = V(A.blade_close(q(ext)), mv((600, 1000, 1120), (620, 1120, 1050), u)); lc = (0.5, 0.5)
    elif name == "slide":   # it slides across the tile like hair pulled down a drain
        k = ease(min(1, u / 0.95)); x = lerp(A.PILE[0], 1030, k); base = lerp(A.PILE[1], 1790, k); sc = lerp(0.72, 0.8, k)
        lay = mirror_scene(t, 0.4, dict(x=860, feet=1820, sc=0.52, eyes="down", lk=(-0.5, 0.8), pose="cut"),
                           tr=dict(x=x, base=base, sc=sc, rise=1.0, blades=1.0, lean=-0.12 * math.sin(math.pi * k)))
        for i in range(14):   # a trail of loose strands on the tile behind it
            xx = int(lerp(A.PILE[0], x, i / 14)); yy = int(lerp(A.PILE[1], base, i / 14)) + 8
            cv2.line(lay, (xx - 30, yy), (xx + 26, yy + 3), A.HAIR_PAL[i % len(A.HAIR_PAL)], 2, cv2.LINE_AA)
        fr = mirror_frame(V(lay, (820, 1160, 1150)))
    elif name == "behind":   # right behind her: she freezes with the shears in her hand
        lay = mirror_scene(t, 0.4, dict(x=860, feet=1820, sc=0.52, eyes="wide", lk=(0.0, 0.2), brows="worried", pose="cut2"),
                           tr=dict(x=1030, base=1790, sc=0.8, rise=1.0, blades=1.0))
        fr = mirror_frame(V(lay, mv((900, 980, 900), (900, 930, 800), u))); lc = (0.5, 0.35); sb = 1800
    elif name == "finish":   # "Don't stop. Finish it."
        lay = mirror_scene(t, 0.4, dict(x=860, feet=1820, sc=0.52, eyes="wide", lk=(-0.5, 0.6), brows="worried", pose="cut2"), tr=dict(x=1030, base=1790, sc=0.8, rise=1.0, blades=1.0))
        fr = mirror_frame(V(lay, mv((580, 1060, 520), (576, 1050, 440), u))); sb = 1820
    elif name == "lastcut":
        op = 1.0 - ease(min(1, max(0, (u - 0.35) / 0.2)))
        fr = V(A.cut_close(0.15, q(op, 5)), mv((620, 1100, 1050), (620, 1100, 980), u)); lc = (0.5, 0.5)
    elif name == "look_up":   # she sets the scissors down... and looks up (silence)
        up = t > L(15) + 1.4
        fr = blur_bg(A.build_room(), (700, 800, 900), 10); ros_bust(fr, 540, 760, 1.55, t, "wide" if up else "down", "closed", (0, -0.4) if up else (0, 0.9), "worried" if up else "neutral", "idle", 0.3, blink=not up)
        fr = V(fr, mv((540, 960, 1080), (540, 880, 860), min(1, (t - a) / max(0.1, SC0 - a)))); cap = t < Ed(15) + 0.3; lc = (0.5, 0.36)
    elif name == "scare":   # THE MIRROR: she is in the chair, wearing the cape... the one standing behind it, holding the scissors, is hair
        k = ease(min(1, u / 0.18))
        lay = mirror_scene(t, 0.0, None, tr=dict(x=870, base=1820, sc=0.8, rise=1.0, arms=k, blades=1.0, dressed=True), who="copy")
        fr = V(lay, (lerp(720, 700, k), lerp(1200, 1140, k), lerp(960, 880, k))); fr = shake(fr, t, 30 * (1 - u * 0.7)); fr = mirror_frame(fr)
        cap = False; tint = (1.0, 0.95, 0.98)
        if u < 0.04: fr = cv2.add(fr, np.full_like(fr, 150))
    elif name == "mirror_hold":   # her own face, smiling in the chair
        lay = mirror_scene(t, 0.0, None, tr=dict(x=870, base=1820, sc=0.8, rise=1.0, arms=1.0, blades=1.0, dressed=True), who="copy")
        fr = mirror_frame(V(lay, mv((700, 1140, 880), (575, 1060, 560), u))); sb = 1820
    elif name == "hands":   # nothing but hair
        p = min(1, 0.15 + u * 1.0); fr = A.hands_turn(q(p, 8)); fr = A.drift(fr, 250, 300, 950, 1200, t, 30, 1.0)
        fr = V(fr, mv((600, 1000, 1200), (600, 900, 1050), u)); lc = (0.5, 0.45); tint = (0.95, 0.92, 1.0)
    elif name == "ext2":   # somewhere tonight: another salon, the same tall thin woman at the door
        lay = A.build_exterior(1).copy(); put(lay, A.client_stand(), lerp(700, 1150, ease(u)), 1990, 0.62, 2520)
        fr = V(lay, mv((670, 1200, 1340), (790, 1330, 1200), u)); tint = (0.9, 0.94, 1.06); lc = (0.5, 0.45)
    elif name == "exactly2":   # the loop: another photo held out (= the opening frame)
        fr = V(A.hand_photo("next"), mv((650, 1000, 980), (620, 1000, 1080), u)); tint = (0.92, 0.95, 1.06)
    elif name == "comment":
        fr = V(A.hand_photo("next"), (620, 1000, 1080)); fr = comment_card(fr, u); cap = False; gr = False
    return fr, tint, cap, lc, sb, gr

A.mirror_scene_bg = lambda: _bg_pile()
@functools.lru_cache(maxsize=1)
def _bg_pile():
    lay = A.build_mirror_view().copy(); tress_at(lay, A.PILE[0], A.PILE[1], 0.62, 0.0, smoke=0); return lay

F_END1 = ImageFont.truetype(A.F_ANTON, 150); F_END2 = ImageFont.truetype(K.FONT_B, 48); F_END3 = ImageFont.truetype(K.FONT_B, 56)
_GE = np.array(Image.open("../shared/mascot/grim-peek-edge.png").convert("RGBA"))
GRIM_END = (cv2.resize(_GE[..., :3], (240, 801), interpolation=cv2.INTER_AREA), cv2.resize(_GE[..., 3].astype(np.float32) / 255, (240, 801), interpolation=cv2.INTER_AREA))
def end_card(u, t):
    im = Image.new("RGB", (W, H), (10, 8, 12)); d = ImageDraw.Draw(im)
    fl = 0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 5.3)
    d.text((W / 2, 600), "CANDLEGRIM", font=F_END1, fill=(int(250 * fl), int(196 * fl), int(110 * fl)), anchor="mm")
    d.text((W / 2, 730), "TALE: THE LAST WALK-IN", font=F_END2, fill=(150, 146, 140), anchor="mm")
    d.rounded_rectangle((W / 2 - 300, 930, W / 2 + 300, 1050), 60, fill=(200, 16, 16)); d.text((W / 2, 990), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1140), "a new full story every Friday", font=F_END2, fill=(232, 226, 220), anchor="mm")
    d.text((W / 2, 1240), "if that got you, hit LIKE", font=F_END2, fill=(255, 120, 190), anchor="mm")
    fr = np.array(im)
    m = np.zeros((H, W), np.float32); cv2.circle(m, (W // 2, 420), 10, 1.0, -1); fr = A.glow(fr, m, (255, 170, 80), 60 * fl, 1.2)   # a candle point of light above the name
    slide = ease(min(1, max(0, (u - 0.25) / 0.8)))   # Grim peeks in from the right edge
    A.comp(fr, GRIM_END[0], GRIM_END[1], W - 240 * slide - 10, 1150, 1.0)
    return fade(fr, u / 0.4) if u < 0.4 else fr

def render(t):
    for (a, b, name) in SHOTS:
        if a <= t < b: break
    else: a, b, name = SHOTS[-1]
    u = (t - a) / max(1e-6, b - a)
    if name == "end": return K.finish(end_card(t - a, t), t)
    fr, tint, cap, lc, sb, gr = frame(name, t, u, a, b)
    if gr and name != "scare":
        fr = K.grade(fr, tint=tint); fr = X.film(fr); fr = X.moody(fr, lc[0], lc[1], 0.18, 0.28); fr = X.bloom(fr)
    if a > 0.1 and t - a < 0.12 and name not in ("scare", "dryer"): fr = fade(fr, 0.4 + 0.6 * (t - a) / 0.12)
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=sb)
    return fr

def audio():
    from mix import Mix, scare_sound
    m = Mix(DUR, 10); rng = np.random.default_rng
    m.fluoro(0.0, DUR - 0.2, 0.09)                                                     # the salon's humming tube light, the whole way through
    m.lounge(0.0, Ed(15) + 0.1, 0.20, warp=(0.0, 1.0, L(9), L(15)))                  # the little counter radio: slowed lounge chords, warping as it rises
    m.lounge(L(18) - 0.1, END0, 0.12, warp=(0.8, 1.0, L(18), END0), seed=3)          # another salon's radio, same chords
    m.hit(L(5) - 0.1 + 2.0 * 0.53, scare_sound("shear_snip", rng(1)), 0.55)            # the shears closing on screen (the first inch)
    m.hit(FO + 0.28, scare_sound("dryer_clatter", rng(2)), 0.8)                        # FAKE-OUT: the dryer hits the counter and swings on its cord
    m.hit(L(9) - 0.1, scare_sound("hair_hiss", rng(3))[: int(48000 * 3.0)], 0.5)      # the pile sitting up: dry strands dragging, rising
    x = scare_sound("hair_hiss", rng(4)); x = x[: int(48000 * 3.2)].copy(); x[-2400:] *= np.linspace(1, 0, 2400)
    m.hit(L(12) - 0.1, x, 0.6)                                                         # it slides over the tile and stops dead behind her
    m.hit(L(14) - 0.1 + (L(15) - L(14)) * 0.376, scare_sound("shear_snip", rng(5)), 0.6)   # the last cut (a different take)
    m.write("vo/vo.npy", "audio.wav")
    import soundfile as sf   # the scare lands in silence: blade_sweep on top of the mix, soft-limited (no clipping)
    y, sr = sf.read("audio.wav"); s = scare_sound("blade_sweep", rng(6)); s = s / np.abs(s).max() * 0.8
    i = int(SC0 * sr) - int(0.18 * sr); n = min(len(s), len(y) - i); y[i:i + n] += s[:n, None]
    y = 0.88 * np.tanh(y / 0.88); y *= 0.84 / np.abs(y).max(); sf.write("audio.wav", y, sr, subtype="PCM_16")

def sheet(path="ep10_contact.jpg", step=2.0):
    ts = list(np.arange(0.4, DUR, step)) + [FO + 0.1, FO + 0.4, SC0 + 0.1, SC0 + 0.5, (GRIM0 + GRIM1) / 2, END0 + 2.5]
    ts = sorted(ts); ims = []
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
        cv2.imwrite("ep10_stills.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "sheet": sheet()
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR, "FO", FO, "SC0", SC0, "GRIM", GRIM0, GRIM1)
    else:
        cuts = [0.0, L(4) - 0.1, L(7) - 0.1, L(10) - 0.1, L(13) - 0.1, L(17) - 0.1, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep010-last-walk-in.mp4", "audio.wav", jobs=1)
