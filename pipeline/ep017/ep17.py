"""CANDLEGRIM Short ep017 - THE LAST WASH (third person, supernatural/grief haunting, official realtoon style, vertical 1080x1920).
Structure: hook on the foamed windshield (the eye in the wiped hole); slow burn with NO mid scare; false relief (she drives out
into the dusk); ONE late scare in the back seat (~77 s, squeegee_shriek); loop back to the windshield.
usage: python3 ep17.py stills t1 t2 ... | sheet | audio | info | video"""
import sys, math, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K
from toonkit import W, H, ease, lerp, fade
import toonfx as X, realtoon as R
import ep17art as A

K.SUBF = ImageFont.truetype(K.FONT, 50)
TL, SUBS = K.build_subs("vo/timeline.json", max_chars=30)
LN = TL["lines"]
def L(i): return LN[i]["start"]
def Ed(i): return LN[i]["end"]
STOP = L(4) + 2.8                       # the conveyor jerks to a stop
LOCK = Ed(10) + 0.12                    # the four locks pop up
WR0, WR1 = L(8) + 0.3, L(9) - 0.15      # letters written in the foam
SC0 = Ed(14) + 1.2; SC1 = SC0 + 1.1     # THE scare (back seat), in the silence after "Don't sell me, T."
END0 = L(16) - 0.25; DUR = Ed(16) + 0.9
GRIM_T = (16.3, 17.6)                   # Grim in the dark office doorway beside the tunnel

def V(lay, c):
    cx, cy, vw = c; vh = vw * H / W; lh, lw = lay.shape[:2]
    if vh <= lh: cy = min(max(cy, vh / 2), lh - vh / 2)
    if vw <= lw: cx = min(max(cx, vw / 2), lw - vw / 2)
    return K.cam(lay, cx, cy, vw)[0]
def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def shake(fr, t, amp):
    dx, dy = K.shake(t, amp); return cv2.warpAffine(fr, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
def q(x, s=0.1): return round(round(x / s) * s, 3)

@functools.lru_cache(maxsize=32)
def person(pose, eyes, mouth, lk, brows): return R.person(A.TERESA, pose, eyes, mouth, lk, brows)
def teresa(light, t, pose="idle", eyes="open", mouth="closed", lk=(0.0, 0.0), brows="neutral", sc=1.15, hx=700, hy=1250):
    lay = A.car_interior_side(light).copy()
    e = X.blink_eyes(eyes, t, 0.3); lk2 = X.eye_darts(lk, t, 0.3, 0.12)
    X.put_actor(lay, person(pose, e, mouth, lk2, brows), hx - 500 * sc, hy - 400 * sc, sc, X.breath(t, 0.3))
    return lay

F_HOOK = ImageFont.truetype(A.F_ANTON, 112); F_HOOK2 = ImageFont.truetype(A.F_ANTON, 104)
F_CP = ImageFont.truetype(A.F_ANTON, 92); F_CP2 = ImageFont.truetype(A.F_ANTON, 56)
def hook_text(fr):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 250), "THE CAR WASH STOPPED", font=F_HOOK, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((W / 2, 385), "THE BRUSHES DIDN'T", font=F_HOOK2, fill=(120, 210, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    return np.array(im)
def comment_text(fr, a=1.0):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 110, W - 60, 470), 30, fill=(10, 12, 18))
    d.text((W / 2, 200), "COMMENT 1", font=F_CP, fill=(120, 210, 255), anchor="mm"); d.text((W / 2, 282), "if you'd stay in the car", font=F_CP2, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 368), "COMMENT 2", font=F_CP2, fill=(255, 120, 110), anchor="mm"); d.text((W / 2, 428), "if you'd run for the exit", font=ImageFont.truetype(A.F_ANTON, 50), fill=(255, 255, 255), anchor="mm")
    out = np.array(im); return cv2.addWeighted(out, a, fr, 1 - a, 0) if a < 1 else out

def shots():
    return [
        (0.0, L(1) - 0.1, "hook"),
        (L(1) - 0.1, L(1) + 2.6, "t_dusk"), (L(1) + 2.6, L(1) + 4.6, "photo"), (L(1) + 4.6, L(2) + 2.0, "backwin"), (L(2) + 2.0, L(3) - 0.1, "backwin2"),
        (L(3) - 0.1, L(3) + 3.4, "entrance"), (L(3) + 3.4, L(4) - 0.1, "booth"),
        (L(4) - 0.1, STOP, "tunnel_blue"), (STOP, L(4) + 4.6, "tunnel_red"), (L(4) + 4.6, L(5) - 0.1, "t_red"),
        (L(5) - 0.1, L(6) - 0.1, "ws_slide"),
        (L(6) - 0.1, L(6) + 2.0, "ws_many"), (L(6) + 2.0, L(7) - 0.1, "t_many"),
        (L(7) - 0.1, L(8) - 0.1, "ws_hole"),
        (L(8) - 0.1, L(9) - 0.1, "ws_write"),
        (L(9) - 0.1, L(9) + 1.9, "ws_words"), (L(9) + 1.9, L(10) - 0.1, "t_wide"),
        (L(10) - 0.1, L(11) - 0.1, "locks"),
        (L(11) - 0.1, L(11) + 2.6, "tunnel_go"), (L(11) + 2.6, L(11) + 5.0, "exit"), (L(11) + 5.0, L(12) - 0.1, "t_out"),
        (L(12) - 0.1, L(12) + 2.6, "mirror_clean"), (L(12) + 2.6, L(13) - 0.1, "rear_clean"),
        (L(13) - 0.1, L(14) - 0.1, "rear_fog"),
        (L(14) - 0.1, Ed(14) + 0.45, "rear_words"), (Ed(14) + 0.45, SC0, "mirror_thing"),
        (SC0, SC1, "scare"), (SC1, L(15) - 0.1, "black"),
        (L(15) - 0.1, END0, "loop"), (END0, DUR, "end")]
SHOTS = shots()
BLUE = (0.92, 0.98, 1.08); RED = (1.08, 0.9, 0.9); DUSK = (1.0, 0.96, 1.04)
HOOK_CAM = (700, 1150, 1400)

def frame(name, t, u, a, b):
    tint = BLUE; cap = True; lc = (0.5, 0.42); sb = 1720; gr = True
    if name == "hook":
        fr = V(A.windshield("stopped", 1.0, 0.6, 11, 22, q(20 * math.sin(t * 1.5), 10), True, True, True), mv((700, 1100, 1250), HOOK_CAM, u))
        fr = hook_text(fr); cap = t > 1.4; tint = RED; lc = (0.5, 0.42)
    elif name == "t_dusk":
        fr = V(teresa("dusk", t, "idle", "open", "closed", (0.4, 0.2), "worried"), mv((700, 1400, 1300), (700, 1380, 1150), u)); tint = DUSK; lc = (0.5, 0.35)
    elif name == "photo":
        fr = V(A.ray_photo_close(), mv((700, 1150, 1300), (700, 1100, 1120), u)); tint = DUSK; lc = (0.5, 0.45)
    elif name == "backwin":
        fr = V(A.back_window("dusty"), mv((700, 1300, 1400), (700, 1200, 1250), u)); tint = DUSK; lc = (0.5, 0.45)
    elif name == "backwin2":
        fr = V(A.back_window("dusty"), mv((700, 1150, 1000), (720, 1140, 860), u)); tint = DUSK; lc = (0.5, 0.5)
    elif name == "entrance":
        g = GRIM_T[0] <= t < GRIM_T[1]
        fr = V(A.entrance_car(g, 0.0, q(u * 0.5, 0.1)), mv((700, 1500, 1400), (720, 1480, 1300), u)); tint = DUSK; lc = (0.5, 0.55)
    elif name == "booth":
        fr = V(A.entrance_car(False, q(min(1, u * 1.6), 0.1), 0.6), mv((1130, 1500, 700), (1130, 1500, 640), u)); tint = DUSK; lc = (0.55, 0.5)
    elif name in ("tunnel_blue", "tunnel_go"):
        fr = V(A.tunnel(False, q(t * 3 % 2, 0.2)), mv((700, 1300, 1400), (700, 1350, 1200), u)); tint = BLUE; lc = (0.5, 0.35)
        if name == "tunnel_go" and u < 0.08: fr = shake(fr, t, 10)
    elif name == "tunnel_red":
        fr = V(A.tunnel(True, 0.0), (700, 1350, 1200)); tint = RED; lc = (0.5, 0.35)
        if u < 0.15: fr = shake(fr, t, 14 * (1 - u / 0.15))
    elif name == "t_red":
        fr = V(teresa("red", t, "idle", "wide", "closed", (0.5, -0.3), "worried"), mv((700, 1400, 1250), (700, 1380, 1100), u)); tint = RED; lc = (0.5, 0.35)
    elif name == "ws_slide":
        fr = V(A.windshield("stopped", 1.0, 0.0, 0, 10, q(60 * math.sin(t * 0.9), 10), True, True, False), mv((700, 1150, 1400), (700, 1100, 1250), u)); tint = RED
    elif name == "ws_many":
        fr = V(A.windshield("stopped", 1.0, 0.0, 0, 24, q(40 * math.sin(t * 0.9), 10), True, True, False), mv((700, 1100, 1250), (700, 1150, 1400), u)); tint = RED
    elif name == "t_many":
        fr = V(teresa("red", t, "hand_cheek", "wide", "closed", (0.3, -0.4), "worried"), mv((700, 1400, 1150), (700, 1380, 1050), u)); fr = shake(fr, t, 2); tint = RED; lc = (0.5, 0.35)
    elif name == "ws_hole":
        h = q(max(0.05, min(1, (u - 0.15) / 0.6)), 0.1)
        fr = V(A.windshield("stopped", 1.0, h, 0, 14, 0, True, True, u > 0.8), mv((700, 1050, 1250), (700, 900, 900), u)); tint = RED; lc = (0.5, 0.4)
    elif name == "ws_write":
        n = int(min(11, max(0, (t - WR0) / (WR1 - WR0) * 11)))
        fr = V(A.windshield("stopped", 1.0, 1.0, n, 14, 0, True, True, True), mv((700, 1100, 1150), (700, 1150, 1050), u)); tint = RED; lc = (0.5, 0.5)
    elif name == "ws_words":
        fr = V(A.windshield("stopped", 1.0, 1.0, 11, 14, 0, True, True, True), mv((700, 1150, 1050), (700, 1150, 1300), u)); tint = RED; lc = (0.5, 0.5)
    elif name == "t_wide":
        fr = V(teresa("red", t, "scared", "wide", "gasp", (0.0, -0.3), "worried"), mv((700, 1400, 1150), (700, 1380, 1000), u)); fr = shake(fr, t, 3); tint = RED; lc = (0.5, 0.35)
    elif name == "locks":
        up = 0.0 if t < LOCK else min(1.0, (t - LOCK) / 0.08)
        fr = V(A.door_locks(q(up, 0.5)), mv((650, 1080, 760), (650, 1060, 640), u)); tint = RED; lc = (0.5, 0.5)
        if LOCK <= t < LOCK + 0.25: fr = shake(fr, t, 8)
    elif name == "exit":
        fr = V(A.exit_shot(q(u, 0.1)), mv((700, 1400, 1400), (700, 1550, 1300), u)); tint = DUSK; lc = (0.5, 0.5)
    elif name == "t_out":
        fr = V(teresa("out", t, "hand_cheek", "half", "open", (0.0, 0.2), "worried"), mv((700, 1400, 1250), (700, 1380, 1120), u)); tint = DUSK; lc = (0.5, 0.35)
    elif name == "mirror_clean":
        fr = V(A.mirror_close("clean"), mv((700, 900, 1400), (700, 760, 1150), u)); tint = DUSK; lc = (0.5, 0.35)
    elif name == "rear_clean":
        fr = V(A.rear_inside(0.0, 0.0), mv((700, 1100, 1400), (700, 1000, 1250), u)); tint = DUSK; lc = (0.5, 0.4)
    elif name == "rear_fog":
        tx = q(max(0, min(1, (u - 0.35) / 0.55)), 0.0625)
        fr = V(A.rear_inside(0.8, tx), mv((700, 1000, 1250), (700, 900, 1100), u)); tint = DUSK; lc = (0.5, 0.4)
    elif name == "rear_words":
        fr = V(A.rear_inside(0.8, 1.0), mv((700, 900, 1100), (700, 880, 960), u)); tint = DUSK; lc = (0.5, 0.4); sb = 1780
    elif name == "mirror_thing":   # in the silence: her eyes go to the mirror; something sits in the middle seat
        fr = V(A.mirror_close("thing"), mv((700, 720, 1250), (700, 720, 1050), u)); tint = DUSK; lc = (0.5, 0.35); cap = False
    elif name == "scare":
        k = ease(min(1, u / 0.15)); fr = V(A.mitter_scare(q(k, 0.1)), (700, 1150, lerp(1400, 1100, k)))
        fr = shake(fr, t, 28 * (1 - u * 0.7)); cap = False; tint = (0.96, 1.0, 1.06)
        if u < 0.05: fr = cv2.add(fr, np.full_like(fr, 150))
        gr = "scare"
    elif name == "black":
        fr = np.zeros((H, W, 3), np.uint8); cap = False; gr = False
    elif name == "loop":   # back to the windshield: foam, strips, the wiped hole, the eye - the hook framing
        fr = V(A.windshield("stopped", 1.0, 0.6, 11, 22, q(20 * math.sin(t * 1.5), 10), True, True, True), mv((700, 1150, 1100), HOOK_CAM, u))
        fr = comment_text(fr, min(1, (t - a) / 0.25)); cap = False; tint = RED
    return fr, tint, cap, lc, sb, gr

F_END1 = ImageFont.truetype(A.F_ANTON, 150); F_END2 = ImageFont.truetype(K.FONT_B, 50); F_END3 = ImageFont.truetype(K.FONT_B, 58)
GRIM_END = A.grim_sprite("grim-peek-edge.png", 640, (0.9, 0.86, 0.84))
def end_card(u):
    im = Image.new("RGB", (W, H), (8, 8, 10))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 300, 360, W / 2 + 300, 760), fill=60)
    im = Image.composite(Image.new("RGB", (W, H), (60, 36, 12)), im, g.filter(ImageFilter.GaussianBlur(80))); d = ImageDraw.Draw(im)
    d.text((W / 2, 560), "CANDLEGRIM", font=F_END1, fill=(240, 196, 110), anchor="mm")
    d.text((W / 2, 690), "THE LAST WASH", font=F_END2, fill=(150, 146, 140), anchor="mm")
    d.rounded_rectangle((W / 2 - 280, 860, W / 2 + 280, 980), 60, fill=(200, 16, 16)); d.text((W / 2, 920), "SUBSCRIBE", font=F_END3, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1060), "a new full story every Friday", font=F_END2, fill=(232, 226, 220), anchor="mm")
    d.text((W / 2, 1140), "hit like if that one got you", font=ImageFont.truetype(K.FONT_B, 42), fill=(200, 196, 190), anchor="mm")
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
    if a > 0.1 and t - a < 0.1 and name not in ("scare", "black", "tunnel_red"): fr = fade(fr, 0.4 + 0.6 * (t - a) / 0.1)
    fr = cv2.subtract(cv2.add(fr, K.GRAIN[int(t * 30) % 4]), 6)
    if cap: fr = K.draw_subs(fr, t, SUBS, bottom=sb)
    return fr

def audio():
    from mix import Mix, scare_sound
    import soundfile as sf
    m = Mix(DUR, 17)
    m.vibes(0.0, STOP - 0.4, 0.15, seed=7)                              # bed: slow tremolo vibraphone, G# minor
    m.wash_spray(L(4) - 0.1, STOP, 0.22)                                # inside the tunnel: jets, brushes (on screen)
    m.wash_spray(L(11) - 0.1, L(11) + 5.0, 0.22, seed=8, dryer=True)    # belt restarts: rinse + dryer roar, out the exit
    m.vibes(L(11) + 5.0, SC0 - 1.6, 0.13, seed=11, low=0.94, rate=3.1)  # the same vibes, sagged, for the false relief / mirror
    m.write("vo/vo.npy", "audio.wav")
    y, sr = sf.read("audio.wav")
    def put(t0, x, g):
        x = x / np.abs(x).max() * g; i = int(t0 * sr); n = min(len(x), len(y) - i); y[i:i + n] += x[:n, None]
    put(STOP - 0.03, scare_sound("belt_halt", np.random.default_rng(2)), 0.55)          # the conveyor jerks to a stop, motors die
    for j, tt in enumerate((WR0 + 0.2, WR0 + (WR1 - WR0) * 0.45, WR0 + (WR1 - WR0) * 0.8)):   # three different squeaks of a fingertip on wet glass
        put(tt, scare_sound("glass_squeak", np.random.default_rng(40 + j)), 0.16 + 0.03 * j)
    put(LOCK - 0.01, scare_sound("lock_pops", np.random.default_rng(5)), 0.5)          # all four lock posts pop up
    put(SC0 - 0.02, scare_sound("squeegee_shriek", np.random.default_rng(9)), 0.92)     # THE scare: it lunges from the back seat
    yy = 0.86 * np.tanh(y / 0.86); yy *= 0.84 / np.abs(yy).max(); sf.write("audio.wav", yy, sr, subtype="PCM_16")

def sheet(path="ep17_contact.jpg", extra=()):
    mids = []
    for a, b, n in SHOTS: mids += [a + 0.15 * (b - a), (a + b) / 2, a + 0.85 * (b - a)]
    ts = sorted(set([round(x, 2) for x in mids + [SC0 + 0.1, SC0 + 0.6, (GRIM_T[0] + GRIM_T[1]) / 2, LOCK + 0.1, STOP + 0.1] + list(extra)])); ims = []
    for t in ts:
        im = cv2.resize(cv2.cvtColor(render(t), cv2.COLOR_RGB2BGR), (216, 384))
        cv2.putText(im, f"{t:.1f}", (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2, cv2.LINE_AA); ims.append(im)
    while len(ims) % 10: ims.append(np.zeros_like(ims[0]))
    rows = [np.hstack(ims[i:i + 10]) for i in range(0, len(ims), 10)]
    for k in range(0, len(rows), 3): cv2.imwrite(path.replace(".jpg", f"_{k // 3}.jpg"), np.vstack(rows[k:k + 3]))

if __name__ == "__main__":
    if sys.argv[1] == "sheet": sheet()
    elif sys.argv[1] == "audio": audio()
    elif sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [cv2.resize(cv2.cvtColor(render(t), cv2.COLOR_RGB2BGR), (360, 640)) for t in ts]
        while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite("ep17_stills.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]))
    elif sys.argv[1] == "info":
        for a, b, n in SHOTS: print(f"{a:6.2f} {b:6.2f} {b - a:5.2f} {n}")
        print("DUR", DUR, "STOP", STOP, "LOCK", LOCK, "SC0", SC0, "GRIM", GRIM_T)
    else:
        cuts = [0.0, L(5) - 0.1, L(9) - 0.1, L(12) - 0.1, DUR]
        K.encode_par(render, list(zip(cuts[:-1], cuts[1:])), "work", "../../videos/ep017-the-last-wash.mp4", "audio.wav", jobs=2)
