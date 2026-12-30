"""CANDLEGRIM Short ep016 - THE WISH TIN (forum confession / occult, first person, official realtoon style, vertical 1080x1920).
Structure: hook on two ember eyes in the stove; forum-post updates; slow dread through the wish slips and their ash answers;
FAKE-OUT (~55 s: the stove latch clanks and cold ash puffs out); REAL scare (~61 s: the Answerer bursts out of the stove,
ash_roar); quiet creepy twist (UPDATE 3 posted by the thing itself); loop back to the eyes in the stove.
usage: python3 ep16.py stills t1 t2 ... | sheet | audio | info | video"""
import sys, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R, lowbody as LB
import ep16art as A

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
FO = Ed(9) + 0.05                      # fake-out: latch clank + cold ash puff
SC0 = Ed(10) + 0.7; SC1 = SC0 + 1.1    # the real scare, in the silence after line 10
END0 = L(16) - 0.25; DUR = Ed(16) + 0.9
GRIM_T = (12.0, 13.2)                  # Grim peeks round the attic chimney

def V(lay, c):
    cx, cy, vw = c; vh = vw * H / W; lh, lw = lay.shape[:2]
    if vh <= lh: cy = min(max(cy, vh / 2), lh - vh / 2)      # keep the view inside the set (no smeared edge rows)
    if vw <= lw: cx = min(max(cx, vw / 2), lw - vw / 2)
    return K.cam(lay, cx, cy, vw)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)

@functools.lru_cache(maxsize=48)
def person(who, pose, eyes, mouth, lk, brows): return R.person({"g": A.GRAHAM, "i": A.IMANI}[who], pose, eyes, mouth, lk, brows)
@functools.lru_cache(maxsize=6)
def graham_full(eyes, lk=(0.0, 0.0), brows="neutral"): return LB.full_body(A.GRAHAM, A.GRAHAM_LEGS, None, eyes, "closed", lk, brows)
def bust(lay, who, hx, hy, sc, t, pose="idle", eyes="open", mouth="closed", lk=(0.0, 0.0), brows="neutral", ph=0.0, blink=True):
    e = X.blink_eyes(eyes, t, ph) if blink else eyes
    X.put_actor(lay, person(who, pose, e, mouth, X.eye_darts(lk, t, ph, 0.12) if blink else lk, brows), hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, ph))
    return lay
def full(lay, spr, x, feet, sc, t, ph=0.0):
    X.put_actor(lay, spr, x - 500 * sc, feet - 2440 * sc, sc, X.breath(t, ph), 1.0, shadow=0.3); return lay

F_HOOK = ImageFont.truetype(A.F_ANTON, 112); F_HOOK2 = ImageFont.truetype(A.F_ANTON, 100)
F_CP = ImageFont.truetype(A.F_ANTON, 92); F_CP2 = ImageFont.truetype(A.F_ANTON, 56)
def hook_text(fr):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 220), "WE BURNED OUR WISHES", font=F_HOOK, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((W / 2, 360), "SOMETHING WROTE BACK", font=F_HOOK2, fill=(255, 150, 50), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    return np.array(im)
def comment_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 110, W - 60, 470), 30, fill=(12, 10, 8))
    d.text((W / 2, 200), "COMMENT 1", font=F_CP, fill=(255, 150, 50), anchor="mm"); d.text((W / 2, 282), "if you'd burn the tin", font=F_CP2, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 368), "COMMENT 2", font=F_CP2, fill=(160, 190, 220), anchor="mm"); d.text((W / 2, 428), "if you'd read yours first", font=ImageFont.truetype(A.F_ANTON, 50), fill=(255, 255, 255), anchor="mm")
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out
def forum_shot(key, t, a, b, typed=None, replies=0, u=0.0):
    n = len(A.POSTS[key][3]); ch = n if typed is None else int(min(n, max(0, (t - typed[0]) / max(0.1, typed[1] - typed[0]) * n)))
    fr = A.forum(key, ch, replies)
    z = lerp(1.0, 1.06, ease(u)); fr = cv2.resize(fr, None, fx=z, fy=z)
    y0 = int((fr.shape[0] - H) * 0.35); x0 = (fr.shape[1] - W) // 2
    return fr[y0:y0 + H, x0:x0 + W].copy()
def ash_puff(fr, u):
    """cold gray ash blowing out of the stove door toward camera"""
    r = np.random.default_rng(11); m = np.zeros(fr.shape[:2], np.float32)
    for q in range(160):
        a = r.uniform(-math.pi, math.pi); sp = r.uniform(200, 900); d = sp * (1 - math.exp(-4 * u))
        x = 540 + math.cos(a) * d + r.uniform(-60, 60); y = 1150 + math.sin(a) * d * 0.7 - 120 * u
        cv2.circle(m, (int(x), int(y)), int(r.uniform(20, 70) * (0.6 + u)), 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 30)[..., None] * 0.75 * (1 - u) ** 0.7
    return (fr * (1 - m) + m * np.array([150, 146, 140])).astype(np.uint8)

def shots():
    return [
        (0.0, 3.2, "hook"), (3.2, 5.4, "flash"), (5.4, L(1) - 0.1, "tin_open"),
        (L(1) - 0.1, L(2) - 0.1, "forum_op"),
        (L(2) - 0.1, L(2) + 3.6, "attic"), (L(2) + 3.6, L(3) - 0.1, "tin2"),
        (L(3) - 0.1, L(4) - 0.1, "fan"),
        (L(4) - 0.1, L(4) + 1.9, "dad_front"), (L(4) + 1.9, L(4) + 3.6, "dad_back"), (L(4) + 3.6, L(5) - 0.1, "photo"),
        (L(5) - 0.1, L(5) + 2.0, "mom_front"), (L(5) + 2.0, L(5) + 3.6, "mom_back"), (L(5) + 3.6, L(6) - 0.1, "g_attic"),
        (L(6) - 0.1, L(6) + 2.2, "forum_u1"), (L(6) + 2.2, L(7) - 0.1, "smear"),
        (L(7) - 0.1, L(7) + 2.6, "tonight_front"), (L(7) + 2.6, L(8) - 0.1, "g_wide"),
        (L(8) - 0.1, L(9) - 0.1, "tonight_read"),
        (L(9) - 0.1, L(9) + 1.6, "forum_u2"), (L(9) + 1.6, L(9) + 4.4, "living"), (L(9) + 4.4, FO, "stove_shut"), (FO, L(10) - 0.1, "fakeout"),
        (L(10) - 0.1, SC0, "inside"), (SC0, SC1, "scare"), (SC1, L(11) - 0.1, "black"),
        (L(11) - 0.1, L(11) + 1.8, "scared"), (L(11) + 1.8, L(12) - 0.1, "hearth"),
        (L(12) - 0.1, L(13) - 0.1, "mine_back"),
        (L(13) - 0.1, L(14) - 0.1, "forum_u3"), (L(14) - 0.1, L(15) - 0.1, "forum_u3b"),
        (L(15) - 0.1, END0, "loop"), (END0, DUR, "end")]
SHOTS = shots()
ATTIC = (1.05, 0.98, 0.9); NYE = (0.96, 0.96, 1.04); PAPER = (1.04, 1.0, 0.94)
HOOK_CAM = (760, 1460, 1050)

def frame(name, t, u, a, b):
    tint = NYE; cap = True; lc = (0.5, 0.42); sb = 1720; gr = True
    if name == "hook":
        fr = V(A.stove_close("ajar", 0.0, 1.0), mv((760, 1450, 1250), HOOK_CAM, u)); fr = hook_text(fr); cap = t > 1.4; lc = (0.55, 0.5)
    elif name == "flash":   # every New Year's: the paper slip in the fire (warm, faded memory)
        fr = V(A.build_living(1.0, "12:00", True, True), mv((700, 1450, 1000), (700, 1500, 820), u)); tint = (1.06, 0.98, 0.86); lc = (0.5, 0.55)
    elif name == "tin_open":
        fr = V(A.tin_close(), mv((700, 1300, 1300), (700, 1400, 1000), u)); tint = ATTIC; lc = (0.5, 0.55)
    elif name in ("forum_op", "forum_u1", "forum_u2"):
        k = name.split("_")[1]; fr = forum_shot(k, t, a, b, (a + 0.3, b - 0.4), 0, u); gr = False; sb = 1780
    elif name == "forum_u3":
        fr = forum_shot("u3", t, a, b, (b + 10, b + 11), 0, u); gr = False; sb = 1780
    elif name == "forum_u3b":
        n = len(A.POSTS["u3"][3]); t1 = a + (b - a) * 0.7
        rep = 0 if t < t1 else min(3, 1 + int((t - t1) / 0.35))
        fr = forum_shot("u3", t, a, b, (a + 0.1, t1), rep, u); gr = False; cap = False
    elif name == "attic":
        g = GRIM_T[0] <= t < GRIM_T[1]
        lay = A.build_attic(g).copy(); full(lay, graham_full(X.blink_eyes("open", t), (0.6, 0.2), "worried"), 720, 2240, 0.62, t)
        fr = V(lay, mv((700, 1500, 1350), (720, 1520, 1200), u)); tint = ATTIC; lc = (0.5, 0.4)
    elif name == "tin2":
        fr = V(A.tin_close(), mv((700, 1420, 900), (700, 1430, 760), u)); tint = ATTIC; lc = (0.5, 0.55)
    elif name == "fan":
        fr = V(A.card_fan(), mv((700, 1150, 1350), (700, 1150, 1150), u)); tint = ATTIC; lc = (0.5, 0.5)
    elif name in ("dad_front", "mom_front", "tonight_front"):
        k = name.split("_")[0]; fr = V(A.wish_card(k, "front"), mv((700, 1200, 1250), (700, 1200, 1120), u)); tint = PAPER; lc = (0.5, 0.5)
    elif name in ("dad_back", "mom_back"):
        k = name.split("_")[0]; fr = V(A.wish_card(k, "back"), mv((700, 1200, 1150), (700, 1200, 1040), u)); tint = PAPER; lc = (0.5, 0.5)
    elif name == "photo":
        fr = V(A.dad_photo(), mv((700, 1150, 1250), (700, 1050, 900), u)); tint = ATTIC; lc = (0.5, 0.45)
    elif name == "g_attic":
        lay = A.build_attic(False).copy(); bust(lay, "g", 760, 1300, 1.15, t, "idle", "open", "closed", (0.0, 0.5), "worried")
        fr = V(lay, mv((760, 1420, 1150), (760, 1400, 1020), u)); tint = ATTIC; lc = (0.5, 0.35)
    elif name == "smear":   # it comes off on your fingers: smeared soot and fingerprints
        fr = V(A.wish_card("mom", "back", 1.0), mv((700, 1200, 1000), (760, 1180, 820), u)); tint = PAPER; lc = (0.5, 0.5)
    elif name == "g_wide":
        lay = A.build_attic(False).copy(); bust(lay, "g", 700, 1300, 1.15, t, "hand_cheek", "wide", "closed", (0.0, 0.4), "worried")
        fr = V(lay, mv((700, 1400, 1100), (700, 1380, 960), u)); fr = shake(fr, t, 2); tint = ATTIC; lc = (0.5, 0.35)
    elif name == "tonight_read":
        fr = V(A.wish_card("tonight", "front"), mv((700, 1220, 1000), (700, 1220, 860), u)); tint = PAPER; lc = (0.5, 0.5)
    elif name in ("living", "scared"):
        lay = A.build_living(1.0 if name == "scared" else 0.0, "11:59" if name == "living" else "12:00").copy()
        if name == "living":
            bust(lay, "i", 1030, 1420, 0.95, t, "idle", "open", "closed", (-0.6, 0.0), "angry", 0.7)
            bust(lay, "g", 380, 1400, 1.0, t, "idle", "open", "closed", (0.5, 0.1), "worried")
        else:
            bust(lay, "i", 1030, 1420, 0.95, t, "scared", "wide", "gasp", (-0.7, 0.1), "worried", 0.7)
            bust(lay, "g", 380, 1430, 1.0, t, "scared", "wide", "gasp", (0.6, 0.2), "worried"); lay = shake(cv2.resize(lay, (W, H)), t, 0) if False else lay
        fr = V(lay, mv((700, 1420, 1400), (700, 1420, 1260), u)); lc = (0.5, 0.45)
        if name == "scared": fr = shake(fr, t, 5)
    elif name == "stove_shut":
        fr = V(A.stove_close("closed"), mv((700, 1450, 1400), (700, 1450, 1150), u)); lc = (0.5, 0.5)
    elif name == "fakeout":
        fr = V(A.stove_close("open"), (700, 1450, 1150)); fr = ash_puff(fr, u); fr = shake(fr, t, 18 * (1 - u)); lc = (0.5, 0.5)
    elif name == "inside":   # the fire is out; something folded small on the cold ash (silence)
        fr = V(A.stove_close("open", 0.15), mv((700, 1450, 1150), (720, 1680, 640), u)); lc = (0.5, 0.6); cap = t < Ed(10) + 0.2
    elif name == "scare":
        k = ease(min(1, u / 0.15)); fr = V(A.answerer_scare(round(k * 10) / 10), (700, 1180, lerp(1350, 1050, k)))
        fr = shake(fr, t, 28 * (1 - u * 0.7)); cap = False; tint = (1.04, 0.96, 0.9)
        if u < 0.05: fr = cv2.add(fr, np.full_like(fr, 150))
        gr = "scare"
    elif name == "black":
        fr = np.zeros((H, W, 3), np.uint8); cap = False; gr = False
    elif name == "hearth":
        fr = V(A.stove_close("open", 0.0, 0.0, True), mv((660, 1700, 800), (660, 1860, 600), u)); lc = (0.5, 0.6); sb = 760
    elif name == "mine_back":
        fr = V(A.wish_card("tonight", "back", 0.0, True), mv((700, 1200, 1250), (700, 1230, 1050), u)); tint = (1.04, 0.96, 0.9); lc = (0.5, 0.5)
    elif name == "loop":   # the stove again, door ajar, the slip on the hearth; pull back to the hook framing, eyes waking
        fr = V(A.stove_close("ajar", 0.0, round(min(1, u * 1.5), 1), True), mv((700, 1700, 1300), HOOK_CAM, u)); lc = (0.55, 0.5)
        fr = comment_text(fr, min(1, (t - a) / 0.25)); cap = False
    return fr, tint, cap, lc, sb, gr

F_END1 = ImageFont.truetype(A.F_ANTON, 150); F_END2 = ImageFont.truetype(K.FONT_B, 50); F_END3 = ImageFont.truetype(K.FONT_B, 58)
GRIM_END = A.grim_sprite("grim-peek-edge.png", 640, (0.9, 0.86, 0.84))
def end_card(u):
    im = Image.new("RGB", (W, H), (8, 8, 10))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 300, 360, W / 2 + 300, 760), fill=60)
    im = Image.composite(Image.new("RGB", (W, H), (60, 36, 12)), im, g.filter(ImageFilter.GaussianBlur(80))); d = ImageDraw.Draw(im)
    d.text((W / 2, 560), "CANDLEGRIM", font=F_END1, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 690), "THE WISH TIN", font=F_END2, fill=(150, 146, 140), anchor="mm")
    d.rounded_rectangle((W / 2 - 280, 860, W / 2 + 280, 980), 60, fill=(200, 16, 16)); d.text((W / 2, 920), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1060), "a new full story every Friday", font=F_END2, fill=(232, 226, 220), anchor="mm")
    d.text((W / 2, 1140), "hit like if you're keeping your wish secret", font=ImageFont.truetype(K.FONT_B, 40), fill=(200, 196, 190), anchor="mm")
    fr = np.array(im)
    slide = ease(min(1, max(0, (u - 0.6) / 0.8))); w = GRIM_END[1].shape[1]; A.paste_sprite(fr, GRIM_END, W - w * slide, 1230)
    return fade(fr, u / 0.4) if u < 0.4 else fr

def render(t):
    for (a, b, name) in SHOTS:
        if a <= t < b: break
    else: a, b, name = SHOTS[-1]
    u = (t - a) / max(1e-6, b - a)
    if name == "end": return K.finish(end_card(t - a), t)
    fr, tint, cap, lc, sb, gr = frame(name, t, u, a, b)
    if gr == "scare": fr = K.grade(fr, tint=tint)
    elif gr:
        fr = K.grade(fr, tint=tint); fr = X.film(fr); fr = X.moody(fr, lc[0], lc[1], 0.18, 0.28); fr = X.bloom(fr)
    if a > 0.1 and t - a < 0.1 and name not in ("scare", "black", "fakeout"): fr = fade(fr, 0.4 + 0.6 * (t - a) / 0.1)
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=sb)
    return fr

def audio():
    from mix import Mix, scare_sound
    import soundfile as sf
    m = Mix(DUR, 16)
    m.hearth_fire(3.2, 5.5, 0.22)                                      # the flashback: the wish in a roaring stove (on screen)
    m.saw(0.0, FO - 1.2, 0.16, seed=2)                                 # bowed musical saw bed, wavering, gaps of near-silence
    m.saw(L(13) - 0.2, END0 + 0.4, 0.12, seed=5, low=0.75)             # the same saw, sagged lower, for UPDATE 3 and the loop
    m.write("vo/vo.npy", "audio.wav")
    y, sr = sf.read("audio.wav")
    def put(t0, x, g):
        x = x / np.abs(x).max() * g; i = int(t0 * sr); n = min(len(x), len(y) - i); y[i:i + n] += x[:n, None]
    put(FO - 0.02, scare_sound("latch_puff", np.random.default_rng(3)), 0.7)      # fake-out: latch clank, hinge, cold ash whump
    put(SC0 - 1.15, scare_sound("paper_rustle", np.random.default_rng(6)), 0.25)  # the folded thing stirring, in silence
    put(SC0 - 0.02, scare_sound("ash_roar", np.random.default_rng(9)), 0.92)      # THE scare: the stove belches it out at us
    yy = 0.86 * np.tanh(y / 0.86); yy *= 0.84 / np.abs(yy).max(); sf.write("audio.wav", yy, sr, subtype="PCM_16")

def sheet(path="ep16_contact.jpg", step=2.0, extra=()):
    mids = [(a + b) / 2 for a, b, n in SHOTS]
    ts = sorted(set([round(x, 2) for x in list(np.arange(0.4, DUR, step)) + mids + [SC0 + 0.1, SC0 + 0.6, (GRIM_T[0] + GRIM_T[1]) / 2, FO + 0.15] + list(extra)])); ims = []
    for t in ts:
        im = cv2.resize(cv2.cvtColor(render(t), cv2.COLOR_RGB2BGR), (270, 480))
        cv2.putText(im, f"{t:.1f}", (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2, cv2.LINE_AA); ims.append(im)
    while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
    rows = [np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)]
    for k in range(0, len(rows), 3): cv2.imwrite(path.replace(".jpg", f"_{k // 3}.jpg"), np.vstack(rows[k:k + 3]))

if __name__ == "__main__":
    if sys.argv[1] == "sheet": sheet()
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(cv2.cvtColor(render(t), cv2.COLOR_RGB2BGR), (360, 640)) for t in ts]
        while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite("ep16_stills.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR, "FO", FO, "SC0", SC0, "GRIM", GRIM_T)
    else:
        cuts = [0.0, L(5) - 0.1, L(9) - 0.1, L(12) - 0.1, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep016-the-wish-tin.mp4", "audio.wav", jobs=2)
