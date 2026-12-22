"""CANDLEGRIM Short ep012 - SOMEONE DREW MINE (realistic human threat, first person, official realtoon style, vertical 1080x1920).
Structure: hook on the gift with the blurred figure one desk behind, five gifts escalating with NO scare, silence at his door,
the deadbolt turns from the inside, ONE sharp scare (~72 s: the Gift-Giver in the door gap, a party blower at the lens),
short aftermath, the last shot (the same gift, at the motel door) loops into the first.
usage: python3 ep12.py stills t1 t2 ... | sheet | audio | info | video"""
import sys, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R, lowbody as LB
import ep12art as A

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
T_BOLT = Ed(14) + 0.7                  # the deadbolt turns from the inside (key_turn)
T_OPEN = T_BOLT + 1.3                  # the door drifts open onto black
SC0 = T_OPEN + 1.15                    # THE scare
SC1 = SC0 + 1.0                        # hard thud + cut to black
END0 = L(17) - 0.25; DUR = Ed(17) + 0.9
GRIM_T = (L(9) + 2.95, L(9) + 4.25)    # Grim peeks round the break-room door jamb in Joanne's group photo
SPEECH = X.Speech(np.load("vo/vo.npy"))

# ---------------------------------------------------------------- helpers
def V(lay, c): return K.cam(lay, *c)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)

@functools.lru_cache(maxsize=64)
def mateo(pose, eyes, mouth, lk, brows, hat=False):
    s = A.mateo_fix(R.person(A.MATEO, pose, eyes, mouth, lk, brows))
    return A.paper_hat(s) if hat else s
@functools.lru_cache(maxsize=32)
def mateo_full(ph, eyes, lk=(0.0, 0.0), keys=False):
    s = A.mateo_fix(LB.full_body(A.MATEO, A.MATEO_LEGS, ph, eyes, "closed", lk, "worried"))
    if keys: s = A.hold_prop(s, A.scale_spr(A.spare_key(), 0.32), 640, 1240)
    return s
@functools.lru_cache(maxsize=16)
def joanne(eyes, mouth, brows, prop=None, lk=(0.0, 0.0)):
    s = R.person(A.JOANNE, "idle", eyes, mouth, lk, brows)
    if prop == "hat": s = A.hold_prop(s, A.santa_hat_bowl(), 200, 840)
    if prop == "list": s = A.hold_prop(s, A.clipboard(), 290, 760)
    return s
@functools.lru_cache(maxsize=4)
def party_pair():
    d = A.paper_hat(R.person(A.DARNELL, "idle", "open", "smile", (0.0, 0.0), "raised"), stripe=(60, 90, 170))
    p = A.paper_hat(R.person(A.PRIYA, "idle", "open", "smile", (0.0, 0.0), "raised"), tilt=8)
    return d, p
CHAIR = A.chair_hat()
@functools.lru_cache(maxsize=16)
def mateo_blur(s): return A.blur_spr(mateo("idle", "open", "closed", (-0.6, 0.0), "worried"), s)
_DW = {}
def DW(key, *args, **kw):
    """cached desk close-ups (the item sprites are arrays, so key them by name)"""
    if key not in _DW: _DW[key] = A.desk_with(*args, **kw)
    return _DW[key]
def once(key, fn):
    if key not in _DW: _DW[key] = fn()
    return _DW[key]

def put_bust(lay, spr, hx, hy, sc, t, ph=0.0, breathe=True):
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph) if breathe else (1, 1, 0, 0)); return lay
def put_full(lay, spr, x, feet, sc, t, walking=False, ph=0.0):
    X.put_actor(lay, spr, x - 500 * sc, feet - 2440 * sc, sc, (1, 1, 0, 0) if walking else X.breath(t, ph), 1.0, shadow=0.3); return lay

F_HOOK = ImageFont.truetype(A.F_ANTON, 100); F_CP = ImageFont.truetype(A.F_ANTON, 92); F_CP2 = ImageFont.truetype(A.F_ANTON, 60)
def hook_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 220), "I DIDN'T DRAW A NAME.", font=F_HOOK, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((W / 2, 360), "SOMEONE DREW MINE.", font=F_HOOK, fill=(236, 52, 52), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def comment_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 120, W - 60, 470), 30, fill=(10, 8, 8))
    d.text((W / 2, 215), "COMMENT 1", font=F_CP, fill=(236, 60, 60), anchor="mm"); d.text((W / 2, 295), "if you'd open the last gift", font=F_CP2, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 378), "COMMENT 2", font=F_CP2, fill=(110, 200, 120), anchor="mm"); d.text((W / 2, 438), "if you'd move out tonight", font=ImageFont.truetype(A.F_ANTON, 52), fill=(255, 255, 255), anchor="mm")
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def phone_ui(fr):
    """Joanne's phone camera framing the group: rounded viewfinder corners, a shutter button"""
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    for (x, y, sx, sy) in ((70, 260, 1, 1), (W - 70, 260, -1, 1), (70, 1560, 1, -1), (W - 70, 1560, -1, -1)):
        d.line([(x, y + sy * 90), (x, y), (x + sx * 90, y)], fill=(255, 255, 255), width=6)
    d.ellipse((W / 2 - 70, 1640, W / 2 + 70, 1780), outline=(255, 255, 255), width=8); d.ellipse((W / 2 - 52, 1658, W / 2 + 52, 1762), fill=(240, 240, 240))
    d.text((W / 2, 200), "PHOTO", font=ImageFont.truetype(A.F_SANS_B, 36), fill=(255, 214, 80), anchor="mm")
    return np.array(im)

# ---------------------------------------------------------------- composed layers
OFF_T = (1.0, 0.98, 0.92)
@functools.lru_cache(maxsize=24)
def office(giver=True, gx=1000, turn=0.25, bb=7.0, bg=4.5, papers=True): return A.office_layer(giver, gx, turn, bb, bg, papers)
@functools.lru_cache(maxsize=4)
def gift_shot(where="office"):
    """hook / loop: the wrapped gift close-up with the tall blurred figure behind"""
    if where == "office": return A.desk_with(None, 0.0, giver=True)
    img = A.blur(A.build_motel_walk(), 5).copy()
    A.giver_behind(img, 900, 560, 0.42, 5.0, 0.1, (1.0, 0.8, 0.6))
    c = A.Canvas(1400, 2400); c.shape([(160, 1700), (1240, 1700), (1300, 2420), (100, 2420)], (120, 90, 70), 2.0, smooth=False)   # doormat
    img = A.comp(img, c.done())
    A.paste_sprite(img, A.gift_box(0.0), 700 - 450, 1950 - 860)
    return A.light_pool(img, 700, 1600, 800, 800, 0.6, 0.5, (40, 20, 0))
@functools.lru_cache(maxsize=4)
def breakroom_group(grim=False):
    lay = A.build_breakroom().copy(); d, p = party_pair()
    if grim:   # Grim in the dark doorway, peeking round its right-hand jamb (hidden detail)
        g = A.grim_sprite("grim-peek-edge.png", 330, (0.72, 0.6, 0.5)); A.paste_sprite(lay, g, A.DOOR_E - g[1].shape[1], 1010, 0.95)
    X.put_actor(lay, p, 900 - 500 * 0.74, 1290 - 400 * 0.74, 0.74)
    X.put_actor(lay, d, 300 - 500 * 0.8, 1290 - 400 * 0.8, 0.8)
    X.put_actor(lay, mateo("idle", "open", "smile", (0.0, 0.0), "neutral", True), 610 - 500 * 0.8, 1310 - 400 * 0.8, 0.8)
    return lay

# ---------------------------------------------------------------- shot list
def shots():
    return [
        (0.0, 2.7, "hook"), (2.7, L(1) - 0.1, "office_wide"),
        (L(1) - 0.1, L(2) - 0.1, "mateo_intro"),
        (L(2) - 0.1, L(2) + 2.4, "joanne_hat"), (L(2) + 2.4, L(3) - 0.1, "mateo_late"),
        (L(3) - 0.1, L(3) + 2.4, "gift_mon"), (L(3) + 2.4, L(3) + 5.0, "candy"), (L(3) + 5.0, L(4) - 0.1, "mateo_candy"),
        (L(4) - 0.1, L(5) - 0.1, "photo_door"),
        (L(5) - 0.1, L(6) - 0.1, "photo_asleep"),
        (L(6) - 0.1, L(6) + 2.6, "mateo_back"), (L(6) + 2.6, L(7) - 0.1, "rack"),
        (L(7) - 0.1, L(7) + 2.8, "key"), (L(7) + 2.8, L(8) - 0.1, "key_close"),
        (L(8) - 0.1, L(8) + 1.7, "hall_pot"), (L(8) + 1.7, L(9) - 0.1, "pot_close"),
        (L(9) - 0.1, L(9) + 2.6, "party"), (L(9) + 2.6, L(10) - 0.1, "photo"),
        (L(10) - 0.1, L(10) + 2.1, "tree_gift"), (L(10) + 2.1, L(11) - 0.1, "tag"),
        (L(11) - 0.1, L(11) + 2.3, "card"), (L(11) + 2.3, L(12) - 0.1, "mateo_party"),
        (L(12) - 0.1, L(12) + 2.9, "joanne_list"), (L(12) + 2.9, L(13) - 0.1, "empty_desk"),
        (L(13) - 0.1, L(14) - 0.1, "exterior"),
        (L(14) - 0.1, T_BOLT - 0.3, "door_keys"), (T_BOLT - 0.3, T_OPEN, "bolt"), (T_OPEN, SC0, "door_open"),
        (SC0, SC1, "scare"), (SC1, L(15) + 0.2, "black"),
        (L(15) + 0.2, L(15) + 1.4, "run"), (L(15) + 1.4, L(15) + 3.3, "motel"), (L(15) + 3.3, END0, "loop"), (END0, DUR, "end")]
SHOTS = shots()

def frame(name, t, u, a, b):
    """returns (frame, tint, caption_on, light_centre, sub_bottom)"""
    tint = OFF_T; cap = True; lc = (0.5, 0.42); sb = 1720
    if name == "hook":
        fr = V(gift_shot("office"), mv((760, 1260, 1000), (760, 1250, 900), u)); fr = hook_text(fr); cap = t > 1.5; lc = (0.5, 0.55)
    elif name == "office_wide":   # Mateo looks at the gift; the tall figure one desk behind
        lay = office().copy(); put_bust(lay, mateo("idle", X.blink_eyes("open", t), "closed", (0.4, 0.5), "worried"), 520, 1350, 1.25, t); lay = A.desk_front(lay, 2060)
        A.paste_sprite(lay, A.scale_spr(A.gift_box(0.0), 0.7), 860, 1500)
        fr = V(lay, mv((720, 1250, 1350), (700, 1240, 1250), u)); lc = (0.45, 0.4)
    elif name == "mateo_intro":
        lay = office(True, 1080, 0.1).copy(); put_bust(lay, mateo("idle", X.blink_eyes("open", t), "closed", X.eye_darts((0.0, 0.0), t), "neutral"), 640, 1300, 1.3, t)
        lay = A.desk_front(lay, 2080); fr = V(lay, mv((660, 1150, 1000), (660, 1120, 880), u)); lc = (0.45, 0.35); sb = 1780
    elif name == "joanne_hat":   # Joanne with the Santa-hat draw bowl
        lay = office(False).copy(); put_bust(lay, joanne(X.blink_eyes("open", t, 0.7), "smile", "raised", "hat", (-0.4, 0.0)), 700, 1220, 1.15, t, 0.5)
        fr = V(lay, mv((700, 1300, 1150), (700, 1250, 1000), u)); lc = (0.5, 0.35)
    elif name == "mateo_late":
        lay = office(True, 1040, 0.2).copy(); put_bust(lay, mateo("idle", X.blink_eyes("down", t), "grim", (0.0, 0.0), "neutral"), 620, 1300, 1.3, t)
        lay = A.desk_front(lay, 2080); fr = V(lay, mv((680, 1150, 900), (680, 1160, 960), u)); lc = (0.45, 0.35); sb = 1780
    elif name == "gift_mon":
        fr = V(DW("mon", None, 0.0, giver=True), mv((720, 1450, 1150), (720, 1500, 900), u)); lc = (0.5, 0.55)
    elif name == "candy":
        fr = V(DW("candy", A.candy(), 1.0), mv((720, 1420, 900), (720, 1440, 720), u)); lc = (0.5, 0.5)
    elif name == "mateo_candy":
        lay = office(True, 1000, 0.3).copy(); put_bust(lay, mateo("idle", "down", "closed", (0.0, 0.0), "worried"), 640, 1300, 1.3, t)
        lay = A.desk_front(lay, 2080); fr = V(lay, mv((650, 1120, 880), (650, 1100, 800), u)); lc = (0.45, 0.33); sb = 1790
    elif name == "photo_door":
        fr = V(DW("door", A.polaroid(A.photo_door()), 1.0), mv((720, 1420, 1000), (710, 1380, 700), u)); lc = (0.5, 0.45)
    elif name == "photo_asleep":   # he hesitates, then opens it (tape_tear): a photo of himself asleep
        if u < 0.22: lay = DW("wed0", None, 0.0); cam = (720, 1500, 900)
        else: lay = DW("asleep", A.polaroid(A.photo_asleep(), rot=3), 1.0); cam = mv((720, 1420, 1000), (720, 1370, 660), (u - 0.22) / 0.78)
        fr = V(lay, cam); lc = (0.5, 0.45); tint = (0.96, 0.98, 1.04)
    elif name == "mateo_back":   # Mateo sharp in front; one desk behind, the tall figure, out of focus
        lay = office(True, 980, 0.35, 7, 4.5).copy(); put_bust(lay, mateo("idle", "open", "closed", (-0.6, 0.0), "worried"), 380, 1330, 1.2, t)
        lay = A.desk_front(lay, 2080); fr = V(lay, mv((700, 1150, 1300), (720, 1120, 1150), u)); lc = (0.4, 0.35)
    elif name == "rack":   # rack focus onto him: tall, gray coat, paper hat, never facing us
        k = ease(u); bgb = lerp(4.5, 1.2, k)
        lay = office(True, 980, 0.35, 7, round(bgb * 2) / 2).copy()
        put_bust(lay, mateo_blur(round(lerp(1, 7, k) * 2) / 2), 380, 1330, 1.2, t)
        fr = V(lay, mv((820, 1000, 1050), (960, 900, 700), u)); lc = (0.65, 0.3); tint = (0.98, 0.98, 1.0)
    elif name == "key":
        fr = V(DW("key", A.spare_key(), 1.0), mv((720, 1450, 1000), (720, 1420, 820), u)); lc = (0.5, 0.5)
    elif name == "key_close":
        fr = V(DW("key", A.spare_key(), 1.0), mv((700, 1440, 640), (690, 1440, 520), u)); lc = (0.5, 0.5)
    elif name == "hall_pot":   # at night, by his door: the pot
        lay = A.build_hallway(True, True, packed=True).copy(); put_full(lay, mateo_full(None, "down", (-0.6, 0.6)), 640, 2150, 0.6, t)
        fr = V(lay, mv((560, 1550, 1350), (420, 1600, 1150), u)); tint = (0.86, 0.92, 1.08); lc = (0.4, 0.5)
    elif name == "pot_close":   # the dirt packed back down, neat, finger dimples
        fr = V(once("pot", lambda: A.pot_close(True)), mv((700, 1200, 1350), (700, 1180, 1000), u)); tint = (0.88, 0.94, 1.08); lc = (0.5, 0.5)
    elif name == "party":   # Joanne's phone framing everyone in paper hats
        fr = V(breakroom_group(False), mv((700, 1300, 1350), (700, 1280, 1300), u)); fr = phone_ui(fr); lc = (0.5, 0.4); tint = (1.02, 0.96, 0.88)
    elif name == "photo":   # FLASH: the photo (Grim is in the doorway, behind the crowd)
        fr = V(breakroom_group(GRIM_T[0] <= t < GRIM_T[1]), mv((700, 1300, 1350), (720, 1290, 1240), u)); lc = (0.5, 0.4); tint = (1.04, 0.98, 0.9)
        if u < 0.12: fr = cv2.addWeighted(fr, 1 - (0.12 - u) / 0.12 * 0.8, np.full_like(fr, 255), (0.12 - u) / 0.12 * 0.8, 0)
    elif name == "tree_gift":   # the last gift under the break-room tree; he opens it (tape_tear)
        fr = V(DW("tree", None, 0.0, kind="tree"), mv((720, 1500, 1150), (720, 1520, 900), u)); lc = (0.5, 0.55); tint = (1.02, 0.96, 0.88)
    elif name == "tag":   # his own handwriting, the loop on his M
        fr = V(once("tag", A.tag_close), mv((720, 1100, 1300), (680, 1100, 1000), u)); lc = (0.5, 0.45); tint = (1.02, 0.96, 0.9)
    elif name == "card":
        fr = V(once("card", A.card_close), mv((720, 1250, 1350), (720, 1260, 1150), u)); lc = (0.5, 0.45); tint = (1.02, 0.97, 0.9)
    elif name == "mateo_party":
        lay = A.build_breakroom().copy(); put_bust(lay, mateo("idle", "wide", "closed", (0.0, 0.3), "worried", True), 640, 1250, 1.2, t, breathe=False)
        fr = V(lay, mv((660, 1200, 1100), (660, 1160, 900), u)); lc = (0.45, 0.33); tint = (1.0, 0.95, 0.88); sb = 1790
    elif name == "joanne_list":   # 41 names, not him
        lay = A.build_breakroom().copy(); put_bust(lay, joanne(X.blink_eyes("open", t, 1.3), "grim" if u > 0.4 else "closed", "worried", "list", (0.0, 0.4)), 700, 1200, 1.15, t, 0.5)
        fr = V(lay, mv((700, 1300, 1150), (700, 1250, 980), u)); lc = (0.5, 0.33); tint = (1.0, 0.95, 0.88); sb = 1800
    elif name == "empty_desk":   # his spot one desk back: empty, a paper hat folded on the chair
        lay = office(False, papers=False).copy(); A.paste_sprite(lay, A.scale_spr(CHAIR, 1.2), 700 - 420, 1300)
        fr = V(lay, mv((720, 1650, 1250), (720, 1750, 950), u)); lc = (0.5, 0.5)
    elif name == "exterior":   # every light off when he left; his living-room window is lit
        fr = V(A.build_exterior(), mv((700, 1300, 1400), (700, 1060, 800), u)); fr = X.dust(fr, t * 0.5, 1.6, (240, 244, 255)); tint = (0.9, 0.94, 1.08); lc = (0.5, 0.45)
    elif name == "door_keys":   # he stands at his door with his keys out (silence)
        lay = A.build_hallway(True, True).copy(); put_full(lay, mateo_full(None, X.blink_eyes("open", t, 0.5), (0.4, 0.0), True), 980, 2160, 0.6, t)
        fr = V(lay, mv((760, 1500, 1350), (760, 1450, 1150), u)); tint = (0.86, 0.92, 1.08); lc = (0.55, 0.45); cap = t < Ed(14) + 0.2
    elif name == "bolt":   # the deadbolt slides back by itself (turned from the inside)
        k = ease(min(1, max(0, (t - T_BOLT) / 0.7)))
        fr = V(A.bolt_close(round(k * 10) / 10), (720, 1200, 900)); tint = (0.86, 0.92, 1.08); lc = (0.5, 0.5); cap = False
    elif name == "door_open":   # the door drifts open onto black
        ok = 0.32 * ease(min(1, u / 0.7))
        fr = V(A.build_hallway(True, True, round(ok, 2)), mv((700, 1450, 1250), (680, 1430, 1050), u)); tint = (0.84, 0.9, 1.08); lc = (0.45, 0.45); cap = False
    elif name == "scare":
        k = ease(min(1, u / 0.12)); bl = ease(min(1, u / 0.35)) if u < 0.5 else 1 - 0.65 * ease((u - 0.5) / 0.4)   # the blower deflates with the sound
        fr = A.giver_gap(round(k * 10) / 10, round(bl * 10) / 10)
        fr = V(fr, (540, 960, lerp(1250, 1000, ease(min(1, u / 0.12))) if u < 0.12 else lerp(1000, 920, u)))
        fr = shake(fr, t, 30 * (1 - u * 0.7)); cap = False; tint = (0.9, 0.94, 1.06)
        if u < 0.04: fr = cv2.add(fr, np.full_like(fr, 150))
    elif name == "black":
        fr = np.zeros((H, W, 3), np.uint8); cap = t > L(15) - 0.05
    elif name == "run":   # I ran
        ph = round(t * 3.2 * 16) * (2 * math.pi) / 16
        lay = A.build_hallway(True, True, 0.32).copy(); put_full(lay, mateo_full(ph, "wide"), 700, 2200 + 120 * u, lerp(0.6, 0.85, u), t, True)
        fr = V(lay, (700, 1500, 1300)); fr = shake(fr, t, 10); tint = (0.84, 0.9, 1.08); lc = (0.5, 0.4)
    elif name == "motel":
        lay = A.build_motel_room().copy(); put_bust(lay, mateo("idle", X.blink_eyes("wide", t), "closed", (0.6, 0.1), "worried"), 640, 1280, 1.2, t)
        fr = V(lay, mv((700, 1250, 1150), (690, 1200, 980), u)); tint = (1.04, 0.94, 0.84); lc = (0.4, 0.35); sb = 1790
    elif name == "loop":   # the same gift as the hook, outside the motel door; the tall figure far down the walkway
        fr = V(gift_shot("motel"), mv((760, 1250, 900), (760, 1260, 1000), u)); tint = (1.04, 0.94, 0.84); lc = (0.5, 0.55)
        if t >= L(16) - 0.1: fr = comment_text(fr, min(1, (t - L(16) + 0.1) / 0.25)); cap = False
    return fr, tint, cap, lc, sb

F_END1 = ImageFont.truetype(A.F_ANTON, 150); F_END2 = ImageFont.truetype(K.FONT_B, 50); F_END3 = ImageFont.truetype(K.FONT_B, 58)
GRIM_END = A.grim_sprite("grim-peek-edge.png", 640, (0.9, 0.86, 0.84))
def end_card(u):
    im = Image.new("RGB", (W, H), (8, 8, 10))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 300, 360, W / 2 + 300, 760), fill=60)
    im = Image.composite(Image.new("RGB", (W, H), (60, 36, 12)), im, g.filter(ImageFilter.GaussianBlur(80))); d = ImageDraw.Draw(im)
    d.text((W / 2, 560), "CANDLEGRIM", font=F_END1, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 690), "SOMEONE DREW MINE", font=F_END2, fill=(150, 146, 140), anchor="mm")
    d.rounded_rectangle((W / 2 - 280, 860, W / 2 + 280, 980), 60, fill=(200, 16, 16)); d.text((W / 2, 920), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1060), "a new full story every Friday", font=F_END2, fill=(232, 226, 220), anchor="mm")
    d.text((W / 2, 1140), "hit like if it got under your skin", font=ImageFont.truetype(K.FONT_B, 44), fill=(200, 196, 190), anchor="mm")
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
    fr, tint, cap, lc, sb = frame(name, t, u, a, b)
    if name == "scare": fr = K.grade(fr, tint=tint)
    elif name != "black":
        fr = K.grade(fr, tint=tint); fr = X.film(fr); fr = X.moody(fr, lc[0], lc[1], 0.2, 0.32); fr = X.bloom(fr)
    if a > 0.1 and t - a < 0.1 and name not in ("scare", "black", "bolt", "photo", "door_open"): fr = fade(fr, 0.4 + 0.6 * (t - a) / 0.1)
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=sb)
    return fr

def audio():
    from mix import Mix, scare_sound
    import soundfile as sf
    m = Mix(DUR, 12)
    # the music box winds down across the week; it stops dead at his door
    m.music_box(0.0, L(6) - 0.2, 0.30, warp0=0.0, warp1=0.35, seed=1)
    m.music_box(L(6) - 0.2, L(9) - 0.3, 0.26, warp0=0.35, warp1=0.6, seed=2, start_note=12)
    m.music_box(L(9) - 0.3, L(12) + 1.0, 0.24, warp0=0.55, warp1=0.8, seed=3, start_note=24)
    m.music_box(L(12) + 1.0, Ed(14) + 0.3, 0.2, warp0=0.85, warp1=1.0, seed=4, start_note=30)
    m.music_box(L(15) + 3.3, END0 + 0.5, 0.18, warp0=1.0, warp1=1.0, seed=5, start_note=0)            # the loop: barely turning
    m.hit(L(5) - 0.45, scare_sound("tape_tear", np.random.default_rng(21)), 0.55)                        # Wednesday's gift, opened slowly
    m.hit(L(10) + 1.0, scare_sound("tape_tear", np.random.default_rng(37)), 0.6)                         # the last gift (a different take)
    m.write("vo/vo.npy", "audio.wav")
    y, sf_ = sf.read("audio.wav")
    def put(t0, x, g):
        x = x / np.abs(x).max() * g; i = int(t0 * sf_); n = min(len(x), len(y) - i); y[i:i + n] += x[:n, None]
    put(T_BOLT - 0.02, scare_sound("key_turn", np.random.default_rng(4)), 0.55)                           # the lock turning from the inside
    hx = scare_sound("party_horn_dead", np.random.default_rng(5)); put(SC0, hx, 0.85)                      # the scare (thud lands on the cut to black)
    yy = 0.86 * np.tanh(y / 0.86); yy *= 0.84 / np.abs(yy).max(); sf.write("audio.wav", yy, sf_, subtype="PCM_16")

def sheet(path="ep12_contact.jpg", step=2.0, extra=()):
    ts = sorted(list(np.arange(0.4, DUR, step)) + [SC0 + 0.1, SC0 + 0.5, (GRIM_T[0] + GRIM_T[1]) / 2, T_BOLT + 0.5, T_OPEN + 0.8] + list(extra)); ims = []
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
        cv2.imwrite("ep12_stills.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "sheet": sheet()
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR, "SC0", SC0, "GRIM", GRIM_T, "BOLT", T_BOLT)
    else:
        cuts = [0.0, L(4) - 0.1, L(8) - 0.1, L(13) - 0.1, SC1, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep012-secret-santa.mp4", "audio.wav", jobs=1)
