"""CANDLEGRIM Short ep015 - FACING THE ROAD (haunted object / folk occult, first person, official realtoon style, vertical 1080x1920).
Structure: hook on the scarecrow staring at a window; quiet day-by-day escalation (head turns, holes walk toward the back
door) with NO fake-out; ONE scare (~54 s: the Husker's face pressed to the kitchen glass, husk_burst); twist: June is now a
scarecrow on the farm stand's stake; loop: a new buyer's garden, the same stare at a window.
usage: python3 ep15.py stills t1 t2 ... | sheet | audio | info | video"""
import sys, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R, lowbody as LB
import ep15art as A

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
SC0 = Ed(9) + 0.95; SC1 = SC0 + 1.1
END0 = L(15) - 0.25; DUR = Ed(15) + 0.9
GRIM_T = (L(2) + 3.0, L(2) + 4.2)     # Grim peeks from behind the far fence post at the farm stand

def V(lay, c): return K.cam(lay, *c)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)

@functools.lru_cache(maxsize=48)
def june(pose, eyes, mouth, lk, brows): return R.person(A.JUNE, pose, eyes, mouth, lk, brows)
@functools.lru_cache(maxsize=8)
def june_full(eyes, mouth="closed", lk=(0.0, 0.0), brows="neutral"): return LB.full_body(A.JUNE, A.JUNE_LEGS, None, eyes, mouth, lk, brows)
@functools.lru_cache(maxsize=4)
def buyer_full(): return LB.full_body(A.BUYER, A.BUYER_LEGS, None, "open", "smile", (-0.5, 0.0), "raised")
def put_bust(lay, spr, hx, hy, sc, t, ph=0.0):
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph)); return lay
def put_full(lay, spr, x, feet, sc, t, ph=0.0):
    X.put_actor(lay, spr, x - 500 * sc, feet - 2440 * sc, sc, X.breath(t, ph), 1.0, shadow=0.3); return lay
def mouth(t, base="closed"):
    return "talk" if base == "talk" else base

F_HOOK = ImageFont.truetype(A.F_ANTON, 104); F_DAY = ImageFont.truetype(A.F_ANTON, 120)
F_CP = ImageFont.truetype(A.F_ANTON, 92); F_CP2 = ImageFont.truetype(A.F_ANTON, 58)
def hook_text(fr):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 210), "EVERY MORNING", font=F_HOOK, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((W / 2, 345), "IT FACES A NEW WINDOW", font=ImageFont.truetype(A.F_ANTON, 92), fill=(245, 190, 40), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    return np.array(im)
def day_label(fr, n, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 230), f"DAY {n}", font=F_DAY, fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def comment_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 110, W - 60, 470), 30, fill=(12, 10, 8))
    d.text((W / 2, 205), "COMMENT 1", font=F_CP, fill=(245, 190, 40), anchor="mm"); d.text((W / 2, 285), "if you'd burn him on day one", font=F_CP2, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 370), "COMMENT 2", font=F_CP2, fill=(130, 200, 150), anchor="mm"); d.text((W / 2, 432), "if you'd just close the curtains", font=ImageFont.truetype(A.F_ANTON, 50), fill=(255, 255, 255), anchor="mm")
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out

def shots():
    return [
        (0.0, L(1) - 0.1, "hook"),
        (L(1) - 0.1, L(1) + 2.3, "june_intro"), (L(1) + 2.3, L(2) - 0.1, "june_garden"),
        (L(2) - 0.1, L(2) + 4.6, "stand"), (L(2) + 4.6, L(3) - 0.1, "stand_face"),
        (L(3) - 0.1, L(4) - 0.1, "plant"),
        (L(4) - 0.1, L(4) + 2.4, "day2"), (L(4) + 2.4, L(5) - 0.1, "june_window"),
        (L(5) - 0.1, L(5) + 2.0, "day3"), (L(5) + 2.0, L(6) - 0.1, "face3"),
        (L(6) - 0.1, L(6) + 3.0, "day4"), (L(6) + 3.0, L(7) - 0.1, "holes2"),
        (L(7) - 0.1, L(8) - 0.1, "day5"),
        (L(8) - 0.1, L(8) + 2.3, "curb"), (L(8) + 2.3, L(9) - 0.1, "june_night"),
        (L(9) - 0.1, L(9) + 2.4, "coffee"), (L(9) + 2.4, SC0, "empty"),
        (SC0, SC1, "scare"), (SC1, L(10) - 0.1, "black"),
        (L(10) - 0.1, L(10) + 2.6, "fog"), (L(10) + 2.6, L(11) - 0.1, "june_after"),
        (L(11) - 0.1, L(12) - 0.1, "straw"),
        (L(12) - 0.1, L(12) + 3.0, "stand_june"), (L(12) + 3.0, L(13) - 0.1, "june_close"),
        (L(13) - 0.1, L(13) + 2.4, "buyer"), (L(13) + 2.4, END0, "loop"), (END0, DUR, "end")]
SHOTS = shots()
DAWN = (1.04, 0.98, 0.96); KIT = (1.04, 0.98, 0.9); NIGHT = (0.84, 0.9, 1.1); NOON = (1.04, 1.0, 0.92)

def frame(name, t, u):
    tint = DAWN; cap = True; lc = (0.5, 0.42); sb = 1720
    if name == "hook":
        fr = V(A.build_yard("kitchen"), mv((520, 1150, 1100), (420, 900, 760), u)); fr = hook_text(fr); cap = t > 1.4; lc = (0.35, 0.4)
    elif name == "june_intro":
        lay = A.build_kitchen("garden").copy(); put_bust(lay, june("idle", X.blink_eyes("open", t), "smile", (0.0, 0.0), "raised"), 700, 1420, 1.2, t)
        fr = V(lay, mv((700, 1350, 1150), (700, 1330, 1000), u)); tint = KIT; lc = (0.5, 0.35)
    elif name == "june_garden":   # in the new garden, before the scarecrow
        lay = A.build_yard(empty=True, post=False).copy(); put_full(lay, june_full(X.blink_eyes("open", t), "smile", (0.4, 0.0)), 520, 2200, 0.62, t)
        fr = V(lay, mv((620, 1600, 1300), (600, 1650, 1150), u)); lc = (0.4, 0.5)
    elif name == "stand":
        g = GRIM_T[0] <= t < GRIM_T[1]
        fr = V(A.build_stand(True, False, g), mv((760, 1500, 1350), (880, 1480, 1150), u)); tint = NOON; lc = (0.6, 0.45)
    elif name == "stand_face":
        fr = V(A.husker_face((0.0, 0.1), (200, 186, 140)), mv((700, 1150, 1300), (700, 1100, 1050), u)); tint = NOON; lc = (0.5, 0.4)
    elif name == "plant":   # day one: planted in the tomatoes, facing the kitchen; June beside it, pleased
        lay = A.build_yard("kitchen").copy(); put_full(lay, june_full(X.blink_eyes("open", t, 0.4), "smile", (-0.5, 0.0)), 700, 2230, 0.6, t)
        fr = V(lay, mv((560, 1500, 1350), (540, 1480, 1200), u)); lc = (0.4, 0.45)
    elif name in ("day2", "day3", "day4", "day5"):
        n = int(name[-1]); look = {2: "living", 3: "spare", 4: "bedroom", 5: "bedroom"}[n]; holes = {2: 0, 3: 0, 4: 2, 5: 4}[n]
        lay = A.build_yard(look, holes)
        cams = {2: ((560, 1400, 1300), (520, 1300, 1150)), 3: ((620, 1250, 1350), (560, 1150, 1150)),
                4: ((640, 1300, 1400), (560, 1150, 1150)), 5: ((520, 1700, 900), (860, 1640, 1000))}[n]
        fr = V(lay, mv(*cams, u)); fr = day_label(fr, n, min(1, u * 6)); lc = (0.45, 0.45)
    elif name == "june_window":
        lay = A.build_kitchen("day").copy(); put_bust(lay, june("idle", X.blink_eyes("open", t, 0.8), "closed", (0.0, -0.2), "worried"), 1020, 1440, 1.15, t)
        fr = V(lay, mv((780, 1250, 1150), (800, 1250, 1050), u)); tint = KIT; lc = (0.55, 0.35)
    elif name == "face3":   # the stake hasn't moved. Only his head.
        fr = V(A.husker_face(A.LOOK["spare"]), mv((700, 1150, 1250), (700, 1080, 1000), u)); lc = (0.5, 0.4)
    elif name == "holes2":
        fr = V(A.build_yard("bedroom", 2), mv((560, 1950, 800), (620, 1900, 700), u)); lc = (0.5, 0.5)
    elif name == "curb":
        fr = V(A.build_curb(), mv((600, 1500, 1300), (640, 1520, 1150), u)); tint = NIGHT; lc = (0.3, 0.6)
    elif name == "june_night":
        lay = A.build_kitchen("night", True).copy(); put_bust(lay, june("hand_cheek", X.blink_eyes("wide", t), "closed", (-0.4, 0.0), "worried"), 640, 1440, 1.15, t)
        fr = V(lay, mv((700, 1300, 1150), (690, 1290, 1020), u)); tint = (0.92, 0.9, 0.96); lc = (0.5, 0.38)
    elif name == "coffee":
        lay = A.build_kitchen("empty_day").copy(); put_bust(lay, june("idle", X.blink_eyes("half", t), "closed", (0.3, -0.2), "neutral"), 1020, 1440, 1.15, t)
        fr = V(lay, mv((780, 1250, 1150), (760, 1200, 1000), u)); tint = KIT; lc = (0.55, 0.35)
    elif name == "empty":   # through the window: the empty stake (silence)
        fr = V(A.build_kitchen("empty_day"), mv((620, 900, 900), (560, 960, 640), u)); tint = KIT; lc = (0.45, 0.45); cap = t < Ed(9) + 0.2
    elif name == "scare":
        k = ease(min(1, u / 0.15)); fr = V(A.husker_glass(round(k * 10) / 10), (700, 1150, lerp(1300, 1000, k)))
        fr = shake(fr, t, 28 * (1 - u * 0.7)); cap = False; tint = (1.0, 0.96, 0.92)
        if u < 0.05: fr = cv2.add(fr, np.full_like(fr, 140))
    elif name == "black":
        fr = np.zeros((H, W, 3), np.uint8); cap = False
    elif name == "fog":
        fr = V(A.glass_fog(), mv((560, 1170, 700), (560, 1180, 520), u)); tint = KIT; lc = (0.5, 0.45)
    elif name == "june_after":
        lay = A.build_kitchen("empty_day").copy(); put_bust(lay, june("scared", "wide", "gasp", (0.0, 0.0), "worried"), 700, 1440, 1.2, t)
        fr = V(lay, mv((700, 1300, 1100), (700, 1300, 980), u)); fr = shake(fr, t, 4); tint = KIT; lc = (0.5, 0.35)
    elif name == "straw":   # dark: husk and straw filling the frame
        fr = V(A.husker_face((0.0, 0.0)), mv((700, 1700, 900), (700, 1900, 600), u)); fr = (fr * 0.35).astype(np.uint8); tint = (0.9, 0.86, 0.8); lc = (0.5, 0.5)
    elif name == "stand_june":
        fr = V(A.build_stand(False, True), mv((800, 1500, 1350), (1080, 1300, 1000), u)); tint = NOON; lc = (0.7, 0.4)
    elif name == "june_close":   # her cardigan, her hair clip, a gourd for a face
        fr = V(A.build_stand(False, True), mv((1260, 1000, 640), (1260, 960, 520), u)); tint = NOON; lc = (0.5, 0.4)
    elif name == "buyer":
        lay = A.build_stand(False, True).copy(); put_full(lay, buyer_full(), 700, 2230, 0.62, t)
        fr = V(lay, mv((900, 1550, 1300), (960, 1500, 1180), u)); tint = NOON; lc = (0.55, 0.45)
    elif name == "loop":   # his garden, his slate-blue house: June faces his kitchen window
        fr = V(A.build_yard("kitchen", cardigan=True, blue=True), mv((420, 950, 780), (520, 1150, 1100), u)); lc = (0.35, 0.4)
        if t >= L(14) - 0.1: fr = comment_text(fr, min(1, (t - L(14) + 0.1) / 0.25)); cap = False
    return fr, tint, cap, lc, sb

F_END1 = ImageFont.truetype(A.F_ANTON, 150); F_END2 = ImageFont.truetype(K.FONT_B, 50); F_END3 = ImageFont.truetype(K.FONT_B, 58)
GRIM_END = A.grim_sprite("grim-peek-edge.png", 640, (0.9, 0.86, 0.84))
def end_card(u):
    im = Image.new("RGB", (W, H), (8, 8, 10))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 300, 360, W / 2 + 300, 760), fill=60)
    im = Image.composite(Image.new("RGB", (W, H), (60, 36, 12)), im, g.filter(ImageFilter.GaussianBlur(80))); d = ImageDraw.Draw(im)
    d.text((W / 2, 560), "CANDLEGRIM", font=F_END1, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 690), "FACING THE ROAD", font=F_END2, fill=(150, 146, 140), anchor="mm")
    d.rounded_rectangle((W / 2 - 280, 860, W / 2 + 280, 980), 60, fill=(200, 16, 16)); d.text((W / 2, 920), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1060), "a new full story every Friday", font=F_END2, fill=(232, 226, 220), anchor="mm")
    d.text((W / 2, 1140), "tap like if you're closing the curtains", font=ImageFont.truetype(K.FONT_B, 42), fill=(200, 196, 190), anchor="mm")
    fr = np.array(im)
    slide = ease(min(1, max(0, (u - 0.6) / 0.8))); w = GRIM_END[1].shape[1]; A.paste_sprite(fr, GRIM_END, W - w * slide, 1230)
    return fade(fr, u / 0.4) if u < 0.4 else fr

def render(t):
    for (a, b, name) in SHOTS:
        if a <= t < b: break
    else: a, b, name = SHOTS[-1]
    u = (t - a) / max(1e-6, b - a)
    if name == "end": return K.finish(end_card(t - a), t)
    fr, tint, cap, lc, sb = frame(name, t, u)
    if name == "scare": fr = K.grade(fr, tint=tint)
    elif name != "black":
        fr = K.grade(fr, tint=tint); fr = X.film(fr); fr = X.moody(fr, lc[0], lc[1], 0.18, 0.28); fr = X.bloom(fr)
    if a > 0.1 and t - a < 0.1 and name not in ("scare", "black"): fr = fade(fr, 0.4 + 0.6 * (t - a) / 0.1)
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=sb)
    return fr

def audio():
    from mix import Mix, scare_sound
    import soundfile as sf
    m = Mix(DUR, 15)
    m.harmonium(0.0, SC0 - 2.6, 0.17, sag0=0.0, sag1=0.8)              # pump-organ bed, the bellows slowly failing
    m.birds(0.0, L(4) + 1.5, 0.16, seed=3)                              # dawn birdsong, days one and two only
    m.harmonium(L(12) - 0.3, END0 + 0.3, 0.16, sag0=0.9, sag1=1.0)      # the twist and loop: the same bed, sagged
    m.write("vo/vo.npy", "audio.wav")
    y, sr = sf.read("audio.wav")
    def put(t0, x, g):
        x = x / np.abs(x).max() * g; i = int(t0 * sr); n = min(len(x), len(y) - i); y[i:i + n] += x[:n, None]
    put(L(8) + 0.4, scare_sound("husk_drag", np.random.default_rng(8)), 0.4)   # dragging him to the curb
    put(SC0 - 0.02, scare_sound("husk_burst", np.random.default_rng(5)), 0.9) # the scare: dry husk crackle + hollow gourd knock on glass
    yy = 0.86 * np.tanh(y / 0.86); yy *= 0.84 / np.abs(yy).max(); sf.write("audio.wav", yy, sr, subtype="PCM_16")

def sheet(path="ep15_contact.jpg", step=2.0, extra=()):
    ts = sorted(list(np.arange(0.4, DUR, step)) + [SC0 + 0.1, SC0 + 0.6, (GRIM_T[0] + GRIM_T[1]) / 2] + list(extra)); ims = []
    for t in ts:
        im = cv2.resize(cv2.cvtColor(render(t), cv2.COLOR_RGB2BGR), (270, 480))
        cv2.putText(im, f"{t:.1f}", (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2, cv2.LINE_AA); ims.append(im)
    while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
    rows = [np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)]
    for k in range(0, len(rows), 3): cv2.imwrite(path.replace(".jpg", f"_{k // 3}.jpg"), np.vstack(rows[k:k + 3]))

if __name__ == "__main__":
    if sys.argv[1] == "sheet": sheet()
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR, "SC0", SC0, "GRIM", GRIM_T)
    else:
        cuts = [0.0, L(5) - 0.1, L(9) - 0.1, L(12) - 0.1, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep015-facing-the-road.mp4", "audio.wav", jobs=2)
