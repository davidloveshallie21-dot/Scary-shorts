"""Dread Archive Short ep009 - THE 14TH STEP (forum confession, official realtoon style, vertical 1080x1920).
Structure: cold-open hook, slow dread, ONE mid scare (~49 s: a step's nosing lifts into a face), creepy twist ending, no final jump scare.
usage: python3 ep9.py stills t1 t2 ... | python3 ep9.py sheet | python3 ep9.py audio | python3 ep9.py info | python3 ep9.py video"""
import sys, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R, lowbody as LB
import ep9art as A

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
SC0 = Ed(10) + 0.65                    # the scare: the face lifts off the step (in the silence after line 10)
END0 = Ed(16) + 2.0; DUR = Ed(17) + 1.0
SPEECH = X.Speech(np.load("vo/vo.npy"))

# ---------------------------------------------------------------- helpers
def actor(lay, hx, hy, sc, t, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", pose="idle", ph=0.0, blink=True, talk=False):
    e = X.blink_eyes(eyes, t, ph) if blink else eyes
    if talk: mouth = SPEECH.mouth(t, ("closed", "talk", "open"))
    spr = R.person(A.DEV, pose, e, mouth, X.eye_darts(lk, t, ph, 0.15) if blink else lk, brows)
    X.put_actor(lay, spr, hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph))
    return lay
def body(lay, x, feet, sc, t, walk=None, eyes="open", mouth="closed", lk=(0, 0), brows="neutral", ph=0.0, pose="idle"):
    phs = None if walk is None else round(t * walk * 16) * (2 * math.pi) / 16
    spr = LB.full_body(A.DEV, A.DEV_LEGS, phs, X.blink_eyes(eyes, t, ph), mouth, tuple(lk), brows, pose)
    X.put_actor(lay, spr, x - 500 * sc, feet - 2520 * sc, sc, X.breath(t, ph) if phs is None else (1, 1, 0, 0), 1.0, shadow=0.3)
    return lay
def V(lay, c): return K.cam(lay, *c)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
F_HOOK = ImageFont.truetype(A.F_ANTON, 128); F_CNT = ImageFont.truetype(A.F_ANTON, 170); F_CNT2 = ImageFont.truetype(A.F_ANTON, 44)
def hook_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 250), "THERE WERE 13 STEPS.", font=F_HOOK, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((W / 2, 410), "TONIGHT THERE ARE 14.", font=F_HOOK, fill=(240, 200, 60), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def counter(fr, n, red=False):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W - 70, 160), "STEP", font=F_CNT2, fill=(230, 226, 214), anchor="rm", stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((W - 70, 290), str(n), font=F_CNT, fill=(236, 50, 40) if red else (255, 255, 255), anchor="rm", stroke_width=8, stroke_fill=(0, 0, 0))
    return np.array(im)
def side_feet(i):  # where Dev stands on step i in the side view
    x, y = A.nose(i); return x + A.RUN * 0.55, y + 2

@functools.lru_cache(maxsize=16)
def top_with(n, a=None, b=None, face=0.0, glasses=False, seed=0):
    lay = A.build_stairs_top(n, glasses).copy()
    if a is not None: lay = A.comp(lay, A.stairwright_top(n, a, b, round(face, 2), seed))
    return lay
@functools.lru_cache(maxsize=12)
def side_with(n, a=None, b=None, lift=0.0):
    lay = A.build_stairs_side(n).copy()
    if a is not None: lay = A.comp(lay, A.stairwright_side(n, a, b, round(lift, 2)))
    return lay

# ---------------------------------------------------------------- shot list
def shots():
    return [
        (0.0, 2.9, "hook"), (2.9, L(1) - 0.1, "hook_dev"), (L(1) - 0.1, L(2) - 0.1, "forum_op"),
        (L(2) - 0.1, L(2) + 2.6, "dev_intro"), (L(2) + 2.6, L(3) - 0.1, "stairs13"),
        (L(3) - 0.1, L(3) + 2.5, "count1"), (L(3) + 2.5, L(4) - 0.1, "count2"),
        (L(4) - 0.1, L(4) + 2.6, "step14"), (L(4) + 2.6, L(5) - 0.1, "shock"),
        (L(5) - 0.1, L(5) + 2.2, "forum_u1"), (L(5) + 2.2, L(6) - 0.1, "deep"),
        (L(6) - 0.1, L(6) + 2.2, "bed"), (L(6) + 2.2, L(7) - 0.1, "door"),
        (L(7) - 0.1, L(8) - 0.1, "phone"), (L(8) - 0.1, L(8) + 2.4, "foot1"), (L(8) + 2.4, L(9) - 0.1, "foot2"),
        (L(9) - 0.1, L(10) - 0.1, "fingers"), (L(10) - 0.1, SC0, "jumps"),
        (SC0, L(11) - 0.1, "scare"), (L(11) - 0.1, L(12) - 0.1, "react"), (L(12) - 0.1, L(13) - 0.1, "faceheld"),
        (L(13) - 0.1, L(14) - 0.1, "count31"), (L(14) - 0.1, L(14) + 2.1, "decide"), (L(14) + 2.1, L(15) - 0.1, "descend"),
        (L(15) - 0.1, Ed(16) - 0.3, "forum_u3"), (Ed(16) - 0.3, Ed(16) + 0.7, "replies"), (Ed(16) + 0.7, END0, "loop"), (END0, DUR, "end")]
SHOTS = shots()

def frame(name, t, u, a, b):
    """returns (frame, tint, caption_on, light_centre, sub_bottom, graded)"""
    tint = (1.0, 0.96, 0.84); cap = True; lc = (0.5, 0.42); sb = 1680; gr = True
    if name == "hook":   # the scariest frame first: the long flat thing on the stairs, its head lifting
        lay = top_with(14, 2, 13, 0.4)
        fr = V(lay, mv((700, 1250, 1300), (700, 1180, 1050), u)); fr = hook_text(fr); cap = t > 1.2
    elif name == "hook_dev":
        lay = side_with(14).copy(); actor(lay, 780, 560, 0.85, t, "wide", "closed", (0.7, 0.8), "worried", ph=0.3)
        fr = V(lay, mv((770, 720, 800), (775, 700, 760), u)); fr = hook_text(fr, max(0, 1 - u * 3)) if u < 0.34 else fr; lc = (0.45, 0.35)
    elif name.startswith("forum"):
        key = name.split("_")[1]
        if key == "u3":   # it types itself: no one at the keyboard
            k = A.POSTS["u3"][3]; ch = int(len(k) * min(1, max(0, (t - L(16) + 0.1) / (Ed(16) - L(16))))); fr = A.forum("u3", ch, 0, t > L(16) + 0.6)
        else:
            k = A.POSTS[key][3]; ch = int(len(k) * min(1, u / 0.85)); ch = (ch // 3) * 3; fr = A.forum(key, ch, 0, False)
        fr = V(fr, mv((540, 960, 1080), (540, 900, 980), u)); gr = False; sb = 1880
    elif name == "dev_intro":
        lay = A.build_living(False).copy(); body(lay, lerp(380, 560, u), 2290, 0.6, t, 0.9 if u < 0.85 else None, "open", "smile", (0.3, 0), "raised")
        fr = V(lay, mv((640, 1500, 1300), (660, 1520, 1180), u)); lc = (0.55, 0.4); tint = (1.0, 0.95, 0.86)
    elif name == "stairs13":
        lay = top_with(13); fr = V(lay, mv((700, 1300, 1300), (700, 1250, 1150), u)); lc = (0.5, 0.6)
    elif name == "count1":
        lay = side_with(13).copy(); i_f = lerp(6, 12, u); i = int(i_f); x, y = side_feet(i); x += (i_f - i) * 40
        body(lay, x, y, 0.4, t, 1.0, "down", "closed", (0, 0.6), "neutral")
        fr = V(lay, (x + 60, y - 420, 1150)); fr = counter(fr, min(13, i + 1)); lc = (0.5, 0.4)
    elif name == "count2":
        lay = side_with(13).copy(); x, y = side_feet(12); actor(lay, x, y - 850, 0.66, t, "half", "smile", (-0.3, 0.4), "neutral", ph=0.2, talk=True)
        fr = V(lay, mv((x, y - 790, 660), (x, y - 810, 620), u)); fr = counter(fr, 13); lc = (0.5, 0.35)
    elif name == "step14":
        lay = side_with(14).copy(); i_f = lerp(10, 13.2, u); i = min(13, int(i_f)); x, y = side_feet(i)
        body(lay, x, y, 0.4, t, 1.0 if u < 0.9 else None, "down" if u < 0.8 else "wide", "closed" if u < 0.8 else "gasp", (0, 0.7), "neutral" if u < 0.8 else "worried")
        fr = V(lay, (side_feet(12)[0] + 60, side_feet(12)[1] - 380, 1200)); fr = counter(fr, i + 1, i >= 13); lc = (0.5, 0.4)
        if 0.8 < u < 0.86: fr = shake(fr, t, 5)
    elif name == "shock":
        lay = side_with(14).copy(); x, y = side_feet(13); actor(lay, x, y - 850, 0.66, t, "wide", "gasp", (0, 0.9), "worried", ph=0.5)
        fr = V(lay, mv((x, y - 790, 660), (x, y - 810, 620), u)); fr = counter(fr, 14, True); lc = (0.5, 0.35); tint = (0.95, 0.94, 0.9)
    elif name == "deep":   # the floor is broken through; the stair keeps going below the house
        lay = side_with(17).copy(); x, y = side_feet(9); body(lay, x, y, 0.4, t, None, "down", "closed", (0.5, 0.8), "worried", 0.3)
        fr = V(lay, mv((2150, 2250, 1300), (2250, 2330, 1300), u)); lc = (0.35, 0.4); tint = (0.92, 0.94, 1.0)
    elif name == "bed":
        lay = A.build_living(True).copy(); actor(lay, 560, 1250, 1.1, t, "wide", "closed", (0.9, -0.1), "worried", ph=0.3, blink=u < 0.3)
        fr = V(lay, mv((640, 1450, 1000), (660, 1430, 960), u)); lc = (0.45, 0.45); tint = (0.84, 0.9, 1.05)
    elif name == "door":
        lay = A.build_living(True, 0.3)
        fr = V(lay, mv((1170, 1100, 760), (1170, 1080, 600), u)); lc = (0.5, 0.4); tint = (0.84, 0.9, 1.05)
    elif name == "phone":
        lay = side_with(17).copy(); actor(lay, 360, 600, 0.9, t, "down", "grim", (0.6, 0.9), "worried", "flash", ph=0.6)
        fr = V(lay, mv((450, 800, 780), (455, 790, 740), u)); lc = (0.4, 0.35)
    elif name in ("foot1", "foot2"):
        lay = top_with(17, 6, 16, 0.0, seed=1)
        c = (700, 1300, 1300) if name == "foot1" else (700, 1000, 800)
        fr = A.phone_ui(V(lay, mv(c, (c[0], c[1] - 40, c[2] * 0.92), u)), t, "02:41:%02d" % int(10 + u * 40)); gr = False
    elif name == "fingers":
        fr = A.stairwright_face(0.0, round(min(1, 0.3 + u * 0.9) * 14) / 14)
        fr = A.phone_ui(V(fr, mv((540, 960, 1080), (540, 1050, 860), u)), t, "03:02:%02d" % int(5 + u * 50)); gr = False
    elif name == "jumps":   # every time the camera glitches, it is one step higher
        k = min(3, int(u * 4)); pos = (5, 3, 1, 0)[k]; uu = u * 4 - k
        lay = top_with(17, pos, 16, 0.0 if k < 3 else 0.15, seed=1)
        fr = A.phone_ui(V(lay, (700, 1300 - k * 30, 1300 - k * 60)), t, ("03:17:44", "03:41:09", "04:02:51", "04:12:30")[k]); gr = False
        if uu < 0.08 and k > 0:   # a frame of torn video between jumps
            fr = np.roll(fr, int(80 * math.sin(t * 50)), 1); fr[::7] = 200
    elif name == "scare":
        lu = min(1, u / 0.12); fr = A.stairwright_face(round(ease(lu) * 20) / 20, 1.0)
        sc = lerp(900, 720, ease(min(1, u / 0.4))); fr = V(fr, (540, lerp(1150, 990, ease(lu)), sc)); fr = shake(fr, t, 28 * (1 - u * 0.7))
        cap = False; tint = (1.0, 0.94, 0.86)
        if u < 0.03: fr = cv2.add(fr, np.full_like(fr, 150))
    elif name == "react":
        lay = A.build_living(True).copy(); actor(lay, 600, 1200, 1.2, t, "wide", "gasp", (0, 0.3), "worried", "scared", ph=0.7, blink=False)
        fr = V(lay, mv((620, 1400, 1080), (620, 1380, 980), u)); fr = shake(fr, t, 2); lc = (0.5, 0.4); tint = (0.84, 0.92, 1.08)
    elif name == "faceheld":
        fr = A.stairwright_face(1.0, 1.0, 0.9); fr = V(fr, mv((540, 1000, 820), (540, 980, 680), u)); lc = (0.5, 0.45); tint = (1.0, 0.94, 0.86)
    elif name == "count31":
        lay = top_with(31); fr = V(lay, mv((700, 1300, 1300), (700, 1000, 900), u)); fr = counter(fr, 31, True); lc = (0.5, 0.55)
    elif name == "decide":
        lay = A.build_living(True, 0.5).copy(); actor(lay, 640, 1180, 1.2, t, "half", "grim", (0.8, 0), "angry", ph=0.2, talk=True)
        fr = V(lay, mv((700, 1380, 1100), (720, 1360, 1000), u)); lc = (0.5, 0.4); tint = (0.86, 0.9, 1.04)
    elif name == "descend":
        lay = side_with(31).copy(); i_f = lerp(2, 9, u); i = int(i_f); x, y = side_feet(i); x += (i_f - i) * 40
        body(lay, x, y, 0.4, t, 0.9, "wide", "closed", (0, 0.8), "worried")
        fr = V(lay, (x + 80, y - 380, 1150)); lc = (0.5, 0.4); tint = (0.92, 0.92, 0.98)
    elif name == "replies":
        fr = A.forum("u3", 999, 1 + int(u > 0.45), True); fr = V(fr, (540, 960, 1000)); gr = False; cap = False
    elif name == "loop":   # back to the stairs: his glasses on the top step, the runner lying there, its head starting to lift
        lay = top_with(40, 2, 39, round(lerp(0.0, 0.4, u), 1), True, 2)
        fr = V(lay, mv((700, 1300, 1300), (700, 1250, 1300), u)); cap = False; lc = (0.5, 0.6)
    return fr, tint, cap, lc, sb, gr

F_END1 = ImageFont.truetype(A.F_ANTON, 130); F_END2 = ImageFont.truetype(K.FONT_B, 50); F_END3 = ImageFont.truetype(K.FONT_B, 58)
def end_card(u):
    im = Image.new("RGB", (W, H), (8, 9, 12)); d = ImageDraw.Draw(im)
    d.text((W / 2, 640), "DREAD ARCHIVE", font=F_END1, fill=(210, 20, 20), anchor="mm")
    d.text((W / 2, 770), "FILE: THE 14TH STEP", font=F_END2, fill=(150, 146, 140), anchor="mm")
    d.rounded_rectangle((W / 2 - 280, 960, W / 2 + 280, 1080), 60, fill=(200, 16, 16)); d.text((W / 2, 1020), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1180), "a new full story every Friday", font=F_END2, fill=(232, 226, 220), anchor="mm")
    fr = np.array(im)
    return fade(fr, u / 0.4) if u < 0.4 else fr

def render(t):
    for (a, b, name) in SHOTS:
        if a <= t < b: break
    else: a, b, name = SHOTS[-1]
    u = (t - a) / max(1e-6, b - a)
    if name == "end": return K.finish(end_card(t - a), t)
    fr, tint, cap, lc, sb, gr = frame(name, t, u, a, b)
    if gr and name != "scare":
        fr = K.grade(fr, tint=tint); fr = X.film(fr); fr = X.moody(fr, lc[0], lc[1], 0.22, 0.34); fr = X.bloom(fr)
    if a > 0.1 and t - a < 0.12 and name != "scare": fr = fade(fr, 0.4 + 0.6 * (t - a) / 0.12)
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=sb)
    return fr

def audio():
    from mix import Mix
    m = Mix(DUR, 9)
    D2, F2, A2, D3, Bb1, Eb2 = 73.42, 87.31, 110.0, 146.83, 58.27, 77.78
    # sparse low cello bed, D minor, long silences, no percussion
    for (s, e, fs, g) in ((0.0, 5.2, (D2,), 0.55), (8.6, 14.2, (D2, A2), 0.45), (18.6, 23.0, (F2,), 0.4), (28.6, 34.5, (D2 / 2 * 1.0, D2), 0.5),
                          (40.8, 48.6, (Bb1, A2), 0.5), (51.2, 58.6, (D2, Eb2), 0.55), (62.2, 67.4, (F2, A2), 0.45), (69.0, 73.8, (D2 / 2, D2), 0.55), (END0 + 0.3, DUR, (D2, F2, A2), 0.35)):
        m.cello(s, e, fs, g, 1.4)
    m.buzz(0.0, 4.8, 0.035); m.buzz(L(14) + 2.1, L(15) - 0.1, 0.03)                            # the bare bulb humming over the stairwell
    m.scare(L(4) + 2.6 * 0.82 - 0.1, "board_settle", 0.85)                                        # his foot comes down on the 14th step
    m.scare(L(6) + 1.6, "knuckle_count", 0.55)                                                     # "little dry knocks, counting up the stairs"
    for k, s in enumerate((L(10) - 0.1 + (SC0 - L(10) + 0.1) * q for q in (0.25, 0.5, 0.75))):  # the footage skipping between jumps
        n = 2400; m.hit(s, (m.bp(m.noise(n), 1500, 6000) * np.exp(-np.arange(n) / 900)).astype(np.float32), 0.12 + 0.03 * k)
    m.scare(SC0, "timber_split", 1.0)                                                              # THE scare: the step's face splits up off the tread
    from mix import scare_sound
    m.hit(L(14) + 2.1 + 1.4, scare_sound("board_settle", np.random.default_rng(5)), 0.5)          # a different take: the first board under him tonight
    m.hit(Ed(16) + 1.0, scare_sound("knuckle_count", np.random.default_rng(23))[: int(48000 * 1.6)], 0.5)   # it starts counting again (loops into the hook)
    m.write("vo/vo.npy", "audio.wav")
    # the scare lands in silence: lift the timber split above the narration level, soft-limited (no clipping)
    import soundfile as sf
    y, sr = sf.read("audio.wav"); x = scare_sound("timber_split", np.random.default_rng(3)); x = x / np.abs(x).max() * 0.75
    i = int(SC0 * sr); n = min(len(x), len(y) - i); y[i:i + n] += x[:n, None]
    y = 0.86 * np.tanh(y / 0.86); y *= 0.84 / np.abs(y).max(); sf.write("audio.wav", y, sr, subtype="PCM_16")

def sheet(path="ep9_contact.jpg", step=2.0):
    ts = list(np.arange(0.4, DUR, step)) + [SC0 + 0.1, SC0 + 0.5]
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
        cv2.imwrite("ep9_stills.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "sheet": sheet()
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR, "SC0", SC0)
    else:
        cuts = [0.0, L(4) - 0.1, L(7) - 0.1, L(10) - 0.1, L(13) - 0.1, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep009-the-14th-step.mp4", "audio.wav", jobs=2)
