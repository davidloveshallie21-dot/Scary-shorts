"""CANDLEGRIM Short ep011 - FLOOR FOUR AND A HALF (liminal/cosmic, first person, official realtoon style, vertical 1080x1920).
Structure: hook on the 4½ button, steady dread, ONE jump scare (~51.5 s: the Attendant's face jammed in the closing doors),
quiet twist (Mom doesn't know him; he's wearing the uniform and can't stop smiling), last shot loops into the first.
usage: python3 ep11.py stills t1 t2 ... | sheet | audio | info | video"""
import sys, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R, lowbody as LB
import ep11art as A

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
SC0 = Ed(11) + 0.5                    # THE scare, in the silence after "I hit CLOSE."
END0 = L(20) - 0.25; DUR = Ed(20) + 0.9
GRIM_T = (L(8) + 3.55, L(8) + 4.85)   # Grim peeks round the far corner of the 4½ hallway
SPEECH = X.Speech(np.load("vo/vo.npy"))

# ---------------------------------------------------------------- helpers
def V(lay, c): return K.cam(lay, *c)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)

@functools.lru_cache(maxsize=96)
def arjun_bust(pose, eyes, mouth, lk, brows, kind="jacket"):
    if kind == "jacket": return A.backpack(A.puffy(R.person(A.ARJUN, pose, eyes, mouth, lk, brows)))
    if kind == "home": return A.paint_smile_only(R.person(A.ARJUN_HOME, pose, eyes, mouth, lk, brows))
    if kind == "uni": return A.uniform_overlay(R.person(A.ARJUN_UNI, pose, eyes, mouth, lk, brows), smile=False)
    if kind == "uni_smile": return A.uniform_overlay(R.person(A.ARJUN_UNI, pose, eyes, mouth, lk, brows), smile=True)
@functools.lru_cache(maxsize=48)
def arjun_full(ph, eyes, kind="jacket"):
    if kind == "jacket": return A.puffy(LB.full_body(A.ARJUN, A.ARJUN_LEGS, ph, eyes, "closed", (0.0, 0.1), "worried" if eyes == "wide" else "neutral"))
    return A.uniform_overlay(LB.full_body(A.ARJUN_UNI, LB.Legs((44, 22, 30), (20, 18, 22), "pants", shoe_kind="lace"), ph, "wide", "closed", (0.0, 0.0), "worried"), smile=True)
@functools.lru_cache(maxsize=12)
def mom_full(eyes, mouth, brows):
    return A.braid(LB.full_body(A.MOM, LB.Legs((70, 60, 66), (60, 40, 34), "pants", shoe_kind="flat"), None, eyes, mouth, (0.0, 0.1), brows))
@functools.lru_cache(maxsize=2)
def son_full():
    return A.paint_smile_only(LB.full_body(A.ARJUN_HOME, A.ARJUN_LEGS, None, "open", "closed", (0.0, 0.0), "neutral"))
BAG = A.grocery_bag(); BAG_T = A.grocery_bag(True, True)

def hand_pos(spr, side=1):
    """screen-right (side=1) hand of a sprite: centroid of skin pixels low on that side (sprite px)"""
    rgb, m = spr; y0, y1 = 1050, min(rgb.shape[0], 1500); reg = rgb[y0:y1].astype(np.float32)
    sk = np.array(A.ST["tan"], np.float32); d = np.abs(reg / (reg.sum(2, keepdims=True) + 1) - sk / sk.sum()).sum(2)
    ok = (d < 0.05) & (m[y0:y1] > 0.5) & (reg.sum(2) > 150)
    xs = np.arange(rgb.shape[1]); ok &= (xs[None] > 560) if side > 0 else (xs[None] < 440)
    yy, xx = np.nonzero(ok)
    if len(xx) < 20: return (500 + side * 240, 1260)
    return (float(xx.mean()), float(yy.mean() + y0))

def with_bag(spr, side=1):
    """the paper bag hanging from his hand (hand stays in front of the handles)"""
    rgb, m = spr; hx, hy = hand_pos(spr, side); hgt = max(rgb.shape[0], int(hy) + 400)
    r2 = np.zeros((hgt, rgb.shape[1], 3), np.uint8); m2 = np.zeros((hgt, rgb.shape[1]), np.float32)
    r2[:rgb.shape[0]] = rgb; m2[:rgb.shape[0]] = m
    br, bm = BAG; h_, w_ = bm.shape; x0, y0 = int(hx - 150), int(hy - 40)
    a0, b0, a1, b1 = max(0, x0), max(0, y0), min(rgb.shape[1], x0 + w_), min(hgt, y0 + h_)
    keep = r2.copy(); km = np.zeros_like(m2)
    yy, xx = np.mgrid[0:hgt, 0:rgb.shape[1]]; km = m2 * ((np.abs(yy - hy) < 60) & (np.abs(xx - hx) < 55))
    r2[b0:b1, a0:a1] = K.blend(r2[b0:b1, a0:a1], br[b0 - y0:b1 - y0, a0 - x0:a1 - x0], bm[b0 - y0:b1 - y0, a0 - x0:a1 - x0])
    m2[b0:b1, a0:a1] = np.maximum(m2[b0:b1, a0:a1], bm[b0 - y0:b1 - y0, a0 - x0:a1 - x0])
    r2 = K.blend(r2, keep, km)
    return r2, m2

def put_bust(lay, spr, hx, hy, sc, t, ph=0.0, breathe=True):
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph) if breathe else (1, 1, 0, 0)); return lay
def put_full(lay, spr, x, feet, sc, t, walking=False, ph=0.0):
    X.put_actor(lay, spr, x - 500 * sc, feet - 2440 * sc, sc, (1, 1, 0, 0) if walking else X.breath(t, ph), 1.0, shadow=0.3); return lay

F_HOOK = ImageFont.truetype(A.F_ANTON, 94); F_CP = ImageFont.truetype(A.F_ANTON, 92); F_CP2 = ImageFont.truetype(A.F_ANTON, 64)
def hook_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 230), "MY ELEVATOR HAS A FLOOR", font=F_HOOK, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((W / 2, 370), "THAT ISN'T THERE", font=F_HOOK, fill=(255, 186, 60), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def comment_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 120, W - 60, 470), 30, fill=(10, 8, 8))
    d.text((W / 2, 220), "COMMENT 1", font=F_CP, fill=(255, 186, 60), anchor="mm"); d.text((W / 2, 300), "if you'd press 4½", font=F_CP2, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 380), "COMMENT 2", font=F_CP2, fill=(255, 186, 60), anchor="mm"); d.text((W / 2, 440), "if you'd take the stairs forever", font=ImageFont.truetype(A.F_ANTON, 50), fill=(255, 255, 255), anchor="mm")
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out

# ---------------------------------------------------------------- sets with things in them
@functools.lru_cache(maxsize=24)
def panel_with(lit, tip, ang, glove, glow=1.0):
    lay = A.build_panel(lit, glow).copy()
    if tip is not None: lay = A.comp(lay, A.hand_point(tip, ang, 1.0, glove))
    return lay
ATT_SC = 0.54
@functools.lru_cache(maxsize=24)
def att_spr(neck=0.0, bend=0.0, tilt=0.0): return A.attendant(round(neck, 2), round(bend, 2), "doors", 300 / ATT_SC, tilt)
def pov(open_k, neck=0.0, bend=0.0, tilt=0.0, frame=True, who="att", beyond="pink"):
    if who == "att":
        rgb, m = att_spr(neck, bend, tilt); att = (rgb, m, 700, 2000, ATT_SC)
    elif who == "arjun":
        rgb, m = arjun_full(None, "wide", "uni"); att = (rgb, m, 700, 2000, 0.62, 2440)
    else: att = None
    lay = A.car_pov(open_k, beyond, att, frame)
    if who == "att" and frame and open_k > 0.97:   # gloved fingertips hooked round both door edges, on the inside of the frame
        c = A.Canvas(1400, 2400)
        hy = 2000 - (3250 - 1150 - 210) * ATT_SC - 40
        for sx in (-1, 1): A.glove_fingers(c, 700 + sx * 350, hy, 0.62, sx, 4)
        lay = A.comp(lay, c.done())
    return lay

def grim_paste(fr, t, cam):
    """hidden Grim: peeking round the right-hand corner far down the 4½ hallway (set coords -> screen through cam)"""
    if not (GRIM_T[0] <= t < GRIM_T[1]): return fr
    cx, cy, vw = cam; k = W / vw; vh = vw * H / W
    gh = 210 * k; spr = A.grim_sprite("grim-peek-edge.png", int(gh), (0.66, 0.54, 0.52))
    ex, ey = A.GRIM_EDGE; floor_y = A.P3(1, A.EYE, A.GAP_R[0])[1]
    sx = (ex - (cx - vw / 2)) * k; sy = (floor_y - (cy - vh / 2)) * k
    w = spr[1].shape[1]
    return A.paste_sprite(fr, spr, sx - w, sy - spr[1].shape[0], 0.95)

# ---------------------------------------------------------------- shot list
def shots():
    return [
        (0.0, 2.7, "hook"), (2.7, L(1) - 0.1, "car_intro"),
        (L(1) - 0.1, L(1) + 2.6, "walk"), (L(1) + 2.6, L(2) - 0.1, "neighbor"),
        (L(2) - 0.1, L(2) + 2.5, "door4c"), (L(2) + 2.5, L(3) - 0.1, "mom_peep"),
        (L(3) - 0.1, L(3) + 2.8, "car_bag"), (L(3) + 2.8, L(4) - 0.1, "panel45"),
        (L(4) - 0.1, L(5) - 0.1, "press"), (L(5) - 0.1, L(5) + 1.7, "dial"), (L(5) + 1.7, L(6) - 0.1, "look_up"),
        (L(6) - 0.1, L(6) + 2.4, "doors_open"), (L(6) + 2.4, L(7) - 0.1, "att_med"),
        (L(7) - 0.1, L(7) + 1.9, "gloves"), (L(7) + 1.9, L(8) - 0.1, "face"),
        (L(8) - 0.1, L(8) + 2.9, "hall1"), (L(8) + 2.9, L(9) - 0.1, "hall2"),
        (L(9) - 0.1, L(10) - 0.1, "lean"), (L(10) - 0.1, L(10) + 2.1, "look_away"), (L(10) + 2.1, L(11) - 0.1, "neck"),
        (L(11) - 0.1, Ed(11) + 0.05, "close_btn"), (Ed(11) + 0.05, SC0, "closing"), (SC0, SC0 + 2.0, "scare"),
        (SC0 + 2.0, L(13) - 0.1, "react"), (L(13) - 0.1, L(13) + 2.0, "hammer"), (L(13) + 2.0, L(14) - 0.1, "run"),
        (L(14) - 0.1, L(15) - 0.1, "mom_door"), (L(15) - 0.1, L(16) - 0.1, "son"),
        (L(16) - 0.1, L(16) + 2.4, "hands"), (L(16) + 2.4, L(17) - 0.1, "uni"), (L(17) - 0.1, L(18) - 0.3, "smile"),
        (L(18) - 0.3, L(19) - 0.1, "going"), (L(19) - 0.1, END0, "loop"), (END0, DUR, "end")]
SHOTS = shots()

def frame(name, t, u, a, b):
    """returns (frame, tint, caption_on, light_centre, sub_bottom, graded)"""
    tint = (1.0, 0.95, 0.86); cap = True; lc = (0.5, 0.42); sb = 1700; gr = True
    if name == "hook":   # the 4½ button glowing between 4 and 5, his finger hovering
        lay = panel_with(None, (A.PX + 120, A.BTN_Y["4½"] + 150), -32, False)
        fr = V(lay, mv((720, 1100, 1150), (720, 1060, 980), u)); fr = hook_text(fr); cap = t > 1.4; lc = (0.5, 0.5)
    elif name == "car_intro":
        lay = A.build_car_back().copy(); put_bust(lay, with_bag(arjun_bust("idle", X.blink_eyes("open", t), "closed", (0.8, -0.2), "worried")), 700, 1000, 1.15, t)
        fr = V(lay, mv((700, 1150, 1100), (700, 1150, 1000), u)); fr = hook_text(fr, max(0, 1 - u * 4)) if u < 0.25 else fr; lc = (0.5, 0.35)
    elif name == "walk":   # carrying a bag up the green 4th-floor hall
        lay = A.build_hall("green").copy(); d = lerp(1.9, 1.3, u); sc = 1.68 * A.FOC / d / 2270; feet = A.VP[1] + A.EYE * A.FOC / d
        ph = round(t * 1.7 * 16) * (2 * math.pi) / 16
        spr = with_bag(arjun_full(ph, X.blink_eyes("open", t)), 1)
        put_full(lay, spr, 700, feet, sc, t, True)
        fr = V(lay, (700, 1250, 980)); lc = (0.5, 0.4)
    elif name == "neighbor":
        lay = A.build_wall("2B", False, 0.8, "old").copy()
        put_bust(lay, R.person(A.NEIGHBOR, "idle", X.blink_eyes("open", t, 1.1), "smile", (-0.5, 0.1), "raised"), 760, 1200, 0.9, t, 0.4)
        put_bust(lay, with_bag(arjun_bust("idle", X.blink_eyes("open", t, 0.3), SPEECH.mouth(t, ("smile", "talk")), (0.8, 0), "raised")), 320, 1150, 1.0, t)
        fr = V(lay, mv((560, 1150, 1050), (580, 1140, 950), u)); lc = (0.5, 0.4)
    elif name == "door4c":   # home: 4C, Mom's marigold garland, the peephole lit (she's watching)
        lay = A.build_wall("4C", True, 0.0, peep=True); fr = V(lay, mv((700, 1300, 1300), (700, 1100, 820), u)); lc = (0.5, 0.45)
    elif name == "mom_peep":
        lay = A.build_entry().copy(); put_bust(lay, A.braid(R.person(A.MOM, "phone", X.blink_eyes("down", t), "smile", (0.4, 0.6), "neutral")), 600, 1080, 1.1, t, 0.8)
        fr = V(lay, mv((700, 1150, 1150), (690, 1150, 1050), u)); lc = (0.45, 0.4)
    elif name == "car_bag":
        lay = A.build_car_back().copy(); put_bust(lay, with_bag(arjun_bust("idle", X.blink_eyes("open", t, 0.5), SPEECH.mouth(t, ("closed", "talk")), (1.0, 0.3), "raised")), 640, 1000, 1.15, t)
        fr = V(lay, mv((680, 1150, 1100), (660, 1160, 1000), u)); lc = (0.45, 0.35)
    elif name == "panel45":   # the button is warm, as if just pressed; his finger closes in
        tip = (A.PX + lerp(220, 70, ease(u)), A.BTN_Y["4½"] + lerp(300, 90, ease(u)))
        lay = panel_with(None, (round(tip[0]), round(tip[1])), -32, False, round(lerp(0.8, 1.2, u), 1))
        fr = V(lay, mv((720, 1150, 1150), (720, 1000, 800), u)); lc = (0.5, 0.45)
    elif name == "press":
        p = min(1, u / 0.35); tip = (A.PX + lerp(70, 18, ease(p)), A.BTN_Y["4½"] + lerp(90, 14, ease(p)))
        lay = panel_with("4½" if p >= 1 else None, (round(tip[0]), round(tip[1])), -32, False)
        fr = V(lay, (720, 1000, 800)); lc = (0.5, 0.45)
        if 0.35 < u < 0.4: fr = shake(fr, t, 3)
    elif name == "dial":   # half a floor takes forty seconds: the needle crawls toward the scratched mark
        fr = V(A.dial(lerp(3.0, 3.45, u)), mv((700, 1250, 1250), (700, 1150, 1050), u)); lc = (0.5, 0.35); tint = (1.0, 0.93, 0.8)
    elif name == "look_up":
        lay = A.build_car_back(0.15).copy(); put_bust(lay, arjun_bust("idle", "wide", "closed", (0.2, -1.0), "worried"), 700, 980, 1.08, t)
        fr = V(lay, mv((700, 1150, 900), (700, 1120, 820), u)); lc = (0.5, 0.3); tint = (1.0, 0.92, 0.78)
    elif name == "doors_open":   # chime (wrong), the doors slide apart: he's holding them for me
        ok = ease(min(1, u / 0.6)); lay = pov(ok)
        fr = V(lay, mv((700, 1250, 1350), (700, 1230, 1250), u)); lc = (0.5, 0.45)
    elif name == "att_med":
        lay = pov(1.0); fr = V(lay, mv((700, 1150, 1150), (700, 1050, 900), u)); lc = (0.5, 0.35); sb = 1780
    elif name == "gloves":   # white gloves hooked round the door edge
        lay = pov(1.0); hy = 2000 - (3250 - 1150 - 210) * ATT_SC - 40
        fr = V(lay, mv((1000, hy + 120, 640), (1010, hy + 100, 560), u)); lc = (0.5, 0.4)
    elif name == "face":   # tilt up: way too tall, the painted smile
        lay = pov(1.0, frame=False); hy = 2000 - (3250 - 810) * ATT_SC
        fr = V(lay, mv((700, hy + 380, 600), (700, hy + 150, 480), u)); lc = (0.5, 0.3); sb = 1800
    elif name in ("hall1", "hall2"):   # every door is 4C, every peephole lit
        lay = A.build_hall("pink")
        cam = mv((700, 1150, 1350), (700, 1100, 1150), u) if name == "hall1" else mv((720, 1100, 1100), (740, 1090, 960), u)
        fr = V(lay, cam); fr = grim_paste(fr, t, cam); lc = (0.5, 0.4); tint = (1.0, 0.94, 0.9)
    elif name == "lean":   # he leans down: "Going down?"
        tl = lerp(0, 22, ease(min(1, u / 0.5))); lay = pov(1.0, 0.0, 0.0, tl, frame=False); hy = 2000 - (3250 - 810) * ATT_SC
        fr = V(lay, mv((700, hy + 200, 640), (720, hy + 210, 520), u)); lc = (0.5, 0.3); sb = 1800
    elif name == "look_away":
        lay = A.build_car_back(0.1).copy(); put_bust(lay, arjun_bust("idle", "open", "closed", (-1.0, 0.0), "worried"), 700, 980, 1.08, t, 0.0)
        fr = V(lay, mv((700, 1150, 900), (690, 1140, 860), u)); lc = (0.5, 0.3)
    elif name == "neck":   # one second later: the neck is longer, curling over, head tipped
        lay = pov(1.0, 0.62, 0.55, 0.0, frame=False)
        fr = V(lay, mv((760, 700, 1100), (800, 560, 950), u)); lc = (0.55, 0.25); sb = 1820
    elif name == "close_btn":
        p = min(1, u / 0.4); tip = (round(A.PX + 120 + lerp(160, 10, ease(p))), round(2060 + lerp(220, 10, ease(p))))
        lay = panel_with("close" if p >= 1 else None, tip, -20, False); fr = V(lay, (760, 1800, 820)); lc = (0.5, 0.5)
    elif name == "closing":   # silence while the doors slide shut on the smiling figure
        lay = pov(lerp(1.0, 0.42, u), 0.62, 0.55); fr = V(lay, (700, 1150, 1150)); cap = False; lc = (0.5, 0.4)
    elif name == "scare":
        k = ease(min(1, u / 0.1)); fr = A.attendant_scare(round(k * 10) / 10)
        fr = V(fr, (540, 960, lerp(1250, 1000, ease(min(1, u / 0.12))) if u < 0.12 else lerp(1000, 900, u)))
        fr = shake(fr, t, 30 * (1 - u * 0.75)); cap = False; tint = (1.0, 0.92, 0.84)
        if u < 0.035: fr = cv2.add(fr, np.full_like(fr, 160))
    elif name == "react":   # against the back wall, the bag dropped
        lay = A.build_car_back(0.1).copy(); A.paste_sprite(lay, BAG_T, 820, 1760)
        put_bust(lay, arjun_bust("scared", "wide", "gasp", (0.0, 0.2), "worried"), 640, 1080, 1.15, t, breathe=False)
        fr = V(lay, mv((680, 1250, 1100), (680, 1240, 1000), u)); fr = shake(fr, t, 3); lc = (0.5, 0.35)
    elif name == "hammer":   # hitting 4 until my finger hurt
        k = int(u * 7) % 2; tip = (round(A.PX + (60 if k else 14)), round(A.BTN_Y["4"] + (80 if k else 12)))
        lay = panel_with("4", tip, -32, False); fr = V(lay, mv((720, 1250, 900), (720, 1230, 860), u)); fr = shake(fr, t, 4 if k == 0 else 0); lc = (0.5, 0.45)
    elif name == "run":   # our real hallway
        lay = A.build_hall("green").copy(); d = lerp(2.4, 1.3, u); sc = 1.68 * A.FOC / d / 2270; feet = A.VP[1] + A.EYE * A.FOC / d
        ph = round(t * 3.0 * 16) * (2 * math.pi) / 16
        put_full(lay, arjun_full(ph, "wide"), 700, feet, sc, t, True)
        fr = V(lay, mv((700, 1250, 1050), (700, 1300, 980), u)); lc = (0.5, 0.42)
    elif name == "mom_door":   # Mom opens the door and looks at me like a stranger
        lay = A.build_wall("4C", False, 0.85, "apt").copy()
        spr = mom_full(X.blink_eyes("open", t, 0.6), "closed" if u < 0.5 else "grim", "raised" if u < 0.5 else "worried")
        put_full(lay, spr, 700, 2080, 0.56, t)
        fr = V(lay, mv((700, 1300, 900), (700, 1150, 680), u)); lc = (0.5, 0.35); sb = 1800
    elif name == "son":   # her son came home an hour ago (his olive jacket already on the hook)
        lay = A.build_entry(True, 0.18).copy(); put_full(lay, son_full(), 760, 2250, 0.62, t, ph=2.0)
        fr = V(lay, mv((700, 1450, 1350), (760, 1150, 800), u)); lc = (0.55, 0.35); tint = (0.95, 0.92, 0.88)
    elif name == "hands":
        fr = V(A.pov_hands(), mv((540, 960, 1080), (540, 1000, 980), u)); lc = (0.5, 0.5)
        if u < 0.06: fr = shake(fr, t, 6)
    elif name in ("uni", "smile"):
        lay = A.build_wall("4C", True, 0.0, peep=True).copy()
        if name == "uni": spr = arjun_bust("idle", "wide", "gasp", (0.0, 0.6), "worried", "uni"); cam = mv((700, 1250, 1000), (700, 1200, 900), u)
        else: spr = arjun_bust("idle", "wide", "closed", (0.0, 0.0), "worried", "uni_smile"); cam = mv((700, 1250, 860), (700, 1230, 700), u)
        put_bust(lay, spr, 700, 1150, 1.0, t, 0.3); fr = V(lay, cam); lc = (0.5, 0.33); sb = 1800 if name == "uni" else 1840
    elif name == "going":   # "Going down?" - now I'm the one holding the doors
        lay = pov(1.0, who="arjun"); fr = V(lay, mv((700, 1200, 1250), (700, 1150, 1100), u)); lc = (0.5, 0.4)
    elif name == "loop":   # a white-gloved finger beside the 4½ button: same shot as the hook
        lay = panel_with(None, (A.PX + 120, A.BTN_Y["4½"] + 150), -32, True)
        fr = V(lay, mv((720, 1100, 980), (720, 1060, 1150), u)); fr = comment_text(fr, min(1, u / 0.08)); cap = False; lc = (0.5, 0.5)
    return fr, tint, cap, lc, sb, gr

F_END1 = ImageFont.truetype(A.F_ANTON, 150); F_END2 = ImageFont.truetype(K.FONT_B, 50); F_END3 = ImageFont.truetype(K.FONT_B, 58)
GRIM_END = A.grim_sprite("grim-peek-edge.png", 640, (0.9, 0.86, 0.84))
def end_card(u):
    im = Image.new("RGB", (W, H), (8, 8, 10)); d = ImageDraw.Draw(im)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 300, 360, W / 2 + 300, 760), fill=60)   # candle-warm glow behind the name
    im = Image.composite(Image.new("RGB", (W, H), (60, 36, 12)), im, g.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(80))); d = ImageDraw.Draw(im)
    d.text((W / 2, 560), "CANDLEGRIM", font=F_END1, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 690), "FLOOR FOUR AND A HALF", font=F_END2, fill=(150, 146, 140), anchor="mm")
    d.rounded_rectangle((W / 2 - 280, 860, W / 2 + 280, 980), 60, fill=(200, 16, 16)); d.text((W / 2, 920), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1060), "a new full story every Friday", font=F_END2, fill=(232, 226, 220), anchor="mm")
    d.text((W / 2, 1140), "hit like if it got you", font=ImageFont.truetype(K.FONT_B, 48), fill=(200, 196, 190), anchor="mm")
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
    if gr and name != "scare":
        fr = K.grade(fr, tint=tint); fr = X.film(fr); fr = X.moody(fr, lc[0], lc[1], 0.2, 0.32); fr = X.bloom(fr)
    elif name == "scare": fr = K.grade(fr, tint=tint)
    if a > 0.1 and t - a < 0.1 and name not in ("scare", "press", "closing"): fr = fade(fr, 0.4 + 0.6 * (t - a) / 0.1)
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=sb)
    return fr

def audio():
    from mix import Mix, scare_sound
    import soundfile as sf
    m = Mix(DUR, 11)
    # warped slow elevator-lounge jazz (diegetic: the car's speaker), detuning as the car goes where it shouldn't
    m.lounge(0.0, L(4) + 0.6, 0.30, warp0=0.0, warp1=0.25, seed=1)                 # the normal ride, slowly sagging
    m.lounge(L(5) - 0.1, L(6) - 0.4, 0.22, warp0=0.45, warp1=0.75, seed=2)        # half a floor: it melts
    m.lounge(L(6) + 0.4, L(10) + 1.0, 0.16, warp0=0.8, warp1=1.0, seed=3)         # on 4½, barely a song any more
    m.lounge(L(18) - 0.3, END0 + 0.4, 0.22, warp0=1.0, warp1=1.0, seed=4)         # it's his music now (loop)
    m.hit(L(5) - 0.05, scare_sound("cable_groan", np.random.default_rng(5)), 0.75)   # "half a floor took forty seconds"
    m.hit(L(6) - 0.45, scare_sound("chime_wrong", np.random.default_rng(6)), 0.6)    # arrival on 4½: one note wrong, too slow
    m.write("vo/vo.npy", "audio.wav")
    y, sr = sf.read("audio.wav")
    x = scare_sound("doors_slam_echo", np.random.default_rng(3)); x = x / np.abs(x).max() * 0.8   # the scare lands in silence, above the voice level
    i = int(SC0 * sr); n = min(len(x), len(y) - i); y[i:i + n] += x[:n, None]
    y = 0.86 * np.tanh(y / 0.86); y *= 0.84 / np.abs(y).max(); sf.write("audio.wav", y, sr, subtype="PCM_16")

def sheet(path="ep11_contact.jpg", step=2.0, extra=()):
    ts = sorted(list(np.arange(0.4, DUR, step)) + [SC0 + 0.1, SC0 + 0.6, (GRIM_T[0] + GRIM_T[1]) / 2] + list(extra)); ims = []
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
        cv2.imwrite("ep11_stills.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "sheet": sheet()
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR, "SC0", SC0, "GRIM", GRIM_T)
    else:
        cuts = [0.0, L(4) - 0.1, L(8) - 0.1, SC0 + 2.0, L(16) - 0.1, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep011-floor-four-and-a-half.mp4", "audio.wav", jobs=1)
