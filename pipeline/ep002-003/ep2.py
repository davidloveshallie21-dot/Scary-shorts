"""Episode 2: Room 408, Part 2."""
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import nst
from nst import R, V, W, H, ease, lerp, cam, blend, shake, fade
TL = nst.set_timeline("ep2vo_k/timeline.json"); DUR = TL["total"]
rng = np.random.default_rng(2)

# ---------------- elevator (1296x2304)
def build_elev():
    LW, LH = 1296, 2304
    tex = nst.noise_tex(LW, LH, 6, 1)
    streak = cv2.resize(np.random.default_rng(3).normal(0, 1, (1, LW)).astype(np.float32), (LW, LH))
    base = np.zeros((LH, LW, 3), np.float32) + np.array([58, 60, 64], np.float32)
    base *= (0.85 + 0.1 * tex[..., None] + 0.05 * streak[..., None])
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    light = Image.new("RGB", (LW, LH)); dl = ImageDraw.Draw(light)
    d.polygon([(0, 0), (180, 250), (180, 2050), (0, LH)], fill=(40, 42, 45)); d.polygon([(LW, 0), (LW - 180, 250), (LW - 180, 2050), (LW, LH)], fill=(36, 38, 41))
    d.rectangle((0, 0, LW, 250), fill=(30, 30, 32)); d.rectangle((300, 60, 996, 190), fill=(215, 215, 205))
    dl.rectangle((240, 40, 1056, 300), fill=(190, 190, 170))
    d.polygon([(0, LH), (LW, LH), (LW - 180, 2050), (180, 2050)], fill=(22, 20, 18))
    d.rectangle((330, 560, 966, 2050), fill=(78, 80, 84)); d.line((648, 560, 648, 2050), fill=(20, 20, 22), width=6)
    for x in (330, 966): d.line((x, 560, x, 2050), fill=(30, 30, 32), width=10)
    d.rectangle((520, 360, 776, 500), fill=(8, 6, 6))
    d.rectangle((1060, 900, 1100, 1500), fill=(48, 50, 54))
    for i in range(8):
        y = 940 + i * 70; d.ellipse((1065, y, 1095, y + 30), fill=(90, 90, 92))
    d.rectangle((180, 1300, LW - 180, 1320), fill=(95, 95, 100))
    return cv2.add(np.array(im), nst.V.R.glow(np.array(light), 80))
ELEV = build_elev()
DIG = ImageFont.truetype(R.FB, 110)
def elev_frame(t):
    lay = ELEV.copy(); floor = 1 + sum(t >= x for x in (6.4, 7.6, 8.8))
    im = Image.fromarray(lay[340:520, 500:800]); d = ImageDraw.Draw(im)
    s = str(floor); tw = d.textlength(s, font=DIG); d.text((150 - tw / 2, 18), s, font=DIG, fill=(255, 40, 30))
    lay[340:520, 500:800] = np.array(im)
    lit = 1095; y = 940 + (7 - 3) * 70; cv2.circle(lay, (1080, y + 15), 16, (255, 190, 90), -1, cv2.LINE_AA)
    e = ease((t - 5.3) / 5.0); f = R.flick(t, 0.15, 3)
    fr, _ = cam(lay, 648 + 4 * math.sin(t * 9), lerp(1240, 1120, e), lerp(1296, 1120, e))
    if 9.9 <= t < 10.3: fr = fade(fr, 1 - (t - 9.9) / 0.4 * 0.6)
    return fade(fr, 0.75 + 0.25 * f)

# ---------------- door with torn tape (1620x2880)
def build_door2():
    LW, LH = 1620, 2880
    im = R.vgrad(LW, LH, (36, 32, 20), (20, 18, 11)); d = ImageDraw.Draw(im)
    for x in range(0, LW, 90): d.line((x, 0, x, 2500), fill=(30, 27, 16), width=10)
    d.rectangle((0, 2500, LW, LH), fill=(40, 9, 11))
    d.rectangle((300, 640, 1320, 2500), fill=(20, 12, 7)); d.rectangle((360, 700, 1260, 2482), fill=(40, 22, 12))
    for b in ((430, 780, 1190, 1380), (430, 1480, 1190, 2400)): d.rectangle(b, outline=(26, 15, 8), width=18)
    d.rectangle((700, 880, 920, 1000), fill=(110, 84, 34))
    f = ImageFont.truetype(R.FSB, 86); tw = d.textlength("408", font=f); d.text((810 - tw / 2, 885), "408", font=f, fill=(30, 20, 8))
    d.ellipse((1120, 1620, 1190, 1690), fill=(140, 110, 45))
    for (x, y, ang, ln) in ((330, 1350, -70, 420), (300, 1650, -95, 300), (1290, 1300, -110, 380), (1310, 1750, -80, 260)):
        band = Image.new("RGBA", (ln, 110), (215, 176, 20, 255)); db = ImageDraw.Draw(band)
        db.text((10, 18), "DO NOT ENT", font=ImageFont.truetype(R.FB, 66), fill=(12, 10, 6))
        rb = band.rotate(ang, expand=True, resample=Image.BICUBIC); im.paste(rb, (x - rb.width // 2, y), rb)
    # soot around the frame
    soot = Image.new("L", (LW, LH), 0); ds = ImageDraw.Draw(soot); ds.rectangle((300, 600, 1320, 2500), fill=255)
    soot = np.array(soot.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(70))).astype(np.float32) / 255
    a = np.array(im).astype(np.float32) * (1 - 0.35 * soot[..., None] * (1 - nst.noise_tex(LW, LH, 40, 8)[..., None]))
    return np.clip(a, 0, 255).astype(np.uint8)
DOOR2 = build_door2()
def door_frame(t):
    lay = DOOR2.copy(); slit = 4 + (60 * ease((t - 17.4) / 0.5) if t >= 17.4 else 0)
    lay[700:2482, int(1260 - slit):1262] = (2, 2, 2)
    e = ease((t - 14.2) / 5.3); cx, cy, vw = 810, lerp(1700, 1650, e), lerp(1620, 1150, e)
    if t >= 17.4:
        cx, cy = lerp(810, 1100, ease((t - 17.4) / 0.6)), 1600; vw = lerp(1150, 800, ease((t - 17.4) / 0.6))
        s = shake(t, 5 * max(0, 1 - (t - 17.4))); cx += s[0]; cy += s[1]
    fr, _ = cam(lay, cx, cy, vw); return fade(fr, 0.8 + 0.2 * R.flick(t, 0.2, 4))

# ---------------- burned room (1620x2880)
MIR = (810, 1000, 230, 330)
def build_burn():
    LW, LH = 1620, 2880
    tex = nst.noise_tex(LW, LH, 30, 11); tex2 = nst.noise_tex(LW, LH, 8, 12)
    g = np.linspace(1, 0.35, LH, dtype=np.float32)[:, None]
    base = (np.array([34, 25, 18], np.float32) * (g * (0.5 + 0.7 * tex) * (0.85 + 0.3 * tex2))[..., None])
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    light = Image.new("RGB", (LW, LH)); dl = ImageDraw.Draw(light)
    r = np.random.default_rng(13)
    for _ in range(14):
        x, y = r.uniform(0, LW), r.uniform(300, 1800); pts = [(x + r.uniform(-90, 90), y + r.uniform(-140, 140)) for _ in range(7)]
        d.polygon(pts, fill=(40, 31, 22))
    d.rectangle((0, 1950, LW, LH), fill=(13, 10, 8))
    # boarded window
    d.rectangle((120, 500, 520, 1150), fill=(6, 8, 14))
    for i, y in enumerate((540, 690, 840, 990)):
        dl.rectangle((130, y + 105, 510, y + 118), fill=(40, 60, 120))
        d.polygon([(100, y), (540, y + 20 - 30 * (i % 2)), (540, y + 110), (100, y + 95)], fill=(30, 20, 13))
    # mirror
    x, y, rx, ry = MIR
    d.ellipse((x - rx - 34, y - ry - 34, x + rx + 34, y + ry + 34), fill=(58, 42, 18)); d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(22, 24, 28))
    d.line((x - 120, y - 200, x + 60, y + 40), fill=(48, 52, 58), width=10)
    # burned bed
    d.rectangle((80, 1850, 900, 1950), fill=(10, 8, 7)); d.rectangle((80, 1600, 130, 2350), fill=(8, 6, 5)); d.rectangle((860, 1700, 900, 2350), fill=(8, 6, 5))
    for k in range(9): d.line([(120 + k * 90 + (25 if j % 2 else 0), 1950 + j * 40) for j in range(9)], fill=(26, 22, 18), width=5)
    # nightstand + phone
    d.rectangle((1130, 1900, 1520, 2380), fill=(16, 11, 8)); d.rectangle((1110, 1880, 1540, 1915), fill=(24, 16, 11))
    d.rounded_rectangle((1180, 1760, 1460, 1890), 30, fill=(16, 16, 18)); d.rounded_rectangle((1160, 1705, 1480, 1785), 38, fill=(22, 22, 25))
    d.rectangle((1240, 1800, 1400, 1845), fill=(6, 12, 8)); ft = ImageFont.truetype(R.FB, 34); d.text((1262, 1804), "DESK", font=ft, fill=(90, 255, 130))
    dl.rectangle((1230, 1790, 1410, 1855), fill=(40, 140, 70))
    emb = Image.new("RGB", (LW, LH)); de = ImageDraw.Draw(emb)
    for _ in range(260):
        ex, ey = r.uniform(0, LW), r.uniform(1300, LH); s = r.uniform(2, 6)
        de.ellipse((ex - s, ey - s, ex + s, ey + s), fill=(255, int(r.uniform(80, 150)), 20))
    embers = cv2.add(np.array(emb), R.glow(np.array(emb), 18) * 3)
    return np.array(im), R.glow(np.array(light), 50), embers
BURN, BURNG, EMB = build_burn()
BURNF = cv2.flip(BURN, 1)
def burn_cam(cx, cy, vw, t, dark=1.0):
    a, M = cam(BURN, cx, cy, vw); g, _ = cam(BURNG, cx, cy, vw); e, _ = cam(EMB, cx, cy, vw)
    fl = 0.6 + 0.4 * math.sin(t * 5.3) * math.sin(t * 2.1)
    fr = cv2.addWeighted(a, dark, g, 0.9 * dark, 0); return cv2.addWeighted(fr, 1.0, e, fl * dark, 0), M

def clerk_mask(cx, cy, s):
    m = np.zeros((H, W), np.float32)
    cv2.ellipse(m, (int(cx), int(cy)), (int(120 * s), int(155 * s)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    cv2.rectangle(m, (int(cx - 60 * s), int(cy + 100 * s)), (int(cx + 60 * s), int(cy + 260 * s)), 1.0, -1)
    cv2.ellipse(m, (int(cx), int(cy + 520 * s)), (int(470 * s), int(320 * s)), 0, 180, 360, 1.0, -1, cv2.LINE_AA)
    m[int(cy + 520 * s):] = np.where(m[int(cy + 520 * s):] > 0, 1, m[int(cy + 520 * s):])
    m[int(cy + 515 * s):, max(0, int(cx - 470 * s)):int(cx + 470 * s)] = 1.0
    return cv2.GaussianBlur(m, (0, 0), 2)
CLERK = clerk_mask(360, 1200, 1.0)
REFL = np.clip((np.array([40, 46, 60], np.float32) * (0.6 + 0.6 * nst.noise_tex(W, H, 60, 21))[..., None]) * np.linspace(1.2, 0.5, H, dtype=np.float32)[:, None, None], 0, 255).astype(np.uint8)
RIM = np.clip(CLERK - np.roll(CLERK, -6, axis=1), 0, 1)
MEAN = np.zeros((H, W), np.float32)
def mirror_frame(t, phase):
    vw = lerp(640, 600, ease((t - 25.6) / 4.8)) if phase == 1 else lerp(600, 520, ease((t - 43.1) / 2.8))
    fr, M = burn_cam(810, 1010, vw, t)
    k = M[0, 0]; mx, my = M[0, 2] + k * MIR[0], M[1, 2] + k * MIR[1]
    refl = REFL.copy()
    if phase == 1:
        a = ease((t - 26.8) / 1.8); rgb, m, (ax, ay) = V.creature(-16 + 3 * math.sin(t * 1.7), 1.0)
        refl = V.paste(refl, np.clip(rgb * 1.4, 0, 255).astype(np.uint8), m * a, ax, ay, 690, 2430)
    else:
        tw = rng.uniform(-5, 5) if int(t * 30) % 9 == 0 else 0
        rgb, m, (ax, ay) = V.creature(-30 + tw, 1.4); refl = V.paste(refl, np.clip(rgb * 1.4, 0, 255).astype(np.uint8), m, ax, ay, 600, 3150)
    refl = blend(refl, np.full_like(refl, 4), CLERK * 0.97)
    refl = cv2.add(refl, (RIM[..., None] * np.array([70, 80, 110])).astype(np.uint8))
    if phase == 2:
        hm = m.copy(); hm[int(560 * 1.4):] = 0
        refl = V.paste(refl, np.clip(rgb * 1.4, 0, 255).astype(np.uint8), hm, ax, ay, 600, 3150)
    mask = np.zeros((H, W), np.float32)
    cv2.ellipse(mask, (int(mx), int(my)), (int(MIR[2] * k), int(MIR[3] * k)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    mask = cv2.GaussianBlur(mask, (0, 0), 3)
    fr = blend(fr, refl, mask * 0.92)
    return fr

def render(t):
    if t < 5.3:
        e = ease(t / 5.3); fr = R.lobby_frame(t, lerp(1080, 1080, e), lerp(1700, 1150, e), lerp(2000, 1150, e), "idle")
    elif t < 10.3: fr = elev_frame(t)
    elif t < 14.2:
        e = (t - 10.3) / 3.9; bob = 6 * math.sin(t * 7.5); cy = lerp(1720, 1450, ease(e)) + bob; vw = lerp(1620, 1150, e)
        a, _ = cam(R.HALL, 810, cy, vw); g, _ = cam(R.HALLG, 810, cy, vw); f = R.flick(t, 0.3, 7)
        fr = cv2.addWeighted(a, 0.4 + 0.3 * f, g, 0.6 * f, 0); fr = nst.fog(fr, t, 0.45, (90, 85, 80))
    elif t < 19.5: fr = door_frame(t)
    elif t < 25.6:
        if t < 23.6: e = ease((t - 19.5) / 4.1); cx, cy, vw = lerp(500, 900, e), lerp(1500, 1450, e), 1300
        else: e = ease((t - 23.6) / 2.0); cx, cy, vw = lerp(900, 810, e), lerp(1450, 1010, e), lerp(1300, 640, e)
        fr, _ = burn_cam(cx, cy, vw, t); fr = nst.fog(fr, t, 0.2, (60, 50, 45))
    elif t < 30.4:
        fr = mirror_frame(t, 1)
        if 28.0 <= t < 28.1: fr = cv2.convertScaleAbs(fr, alpha=1.8)
    elif t < 33.0:
        u = (t - 30.4); cx = lerp(1400, 700, ease(u / 0.35)); s = shake(t, 4)
        fr, _ = burn_cam(cx + s[0], 1500 + s[1], 1200, t)
        if u < 0.35: fr = nst.whip(fr, 80)
    elif t < 43.1:
        e = ease((t - 33.0) / 10.0); cx, cy, vw = lerp(1250, 1320, e), lerp(1700, 1800, e), lerp(900, 560, e)
        if R.ringing(t): s = shake(t, 9); cx += s[0]; cy += s[1]
        fr, _ = burn_cam(cx, cy, vw, t)
        if t >= 38.9:
            red = min(1, (t - 38.9) / 2); fr = cv2.multiply(fr, np.array([1.0, 1 - 0.4 * red, 1 - 0.4 * red, 0]))
    elif t < 46.0:
        fr = mirror_frame(t, 2)
        if t >= 45.5: fr = fade(fr, 0.0 if int(t * 30) % 3 else 0.6)
    elif t < 46.4: fr = np.zeros((H, W, 3), np.uint8)
    elif t < 47.5: fr = nst.scare(V.FACE, t, 46.4, 47.5, tint=(1.0, 0.7, 0.7))
    elif t < 47.8: fr = np.zeros((H, W, 3), np.uint8)
    else: fr = nst.end_card(t - 47.8, ("Part 3 tomorrow.",))
    for s0 in (10.3, 14.2, 19.5, 25.6, 43.1):
        if s0 <= t < s0 + 0.25: fr = fade(fr, (t - s0) / 0.25)
    if t < 0.4: fr = fade(fr, t / 0.4)
    return nst.finish(fr, t, caption=t < 46.4)

R.RINGS[:] = [(33.2, 34.0), (34.3, 35.1)]
SCENES = [(0, 10.3), (10.3, 19.5), (19.5, 25.6), (25.6, 33.0), (33.0, 43.1), (43.1, 47.8), (47.8, DUR)]

def audio():
    from mix import Mix
    m = Mix(DUR, 2); m.drone(46, 0.55, gaps=[(46.0, 46.4, 0.03), (47.5, DUR, 0.4)])
    m.ticks(0.5, 5.3); m.add(m.lp(m.noise(), 300) * m.env(5.3, 10.3, 0.3, 0.2), 0.35)
    for s in (6.4, 7.6, 8.8): m.thud(s, 0.15, 60)
    m.ding(9.9, 0.3); m.wind(10.3, 19.5, 0.35); m.steps(10.5, 14.2); m.buzz(10.3, 14.2, 0.05)
    m.heartbeat(14.4, 17.3, 0.6); m.creak(17.4, 1.4, 0.55); m.thud(17.4, 0.4)
    m.crackles(19.5, 33.0, 40, 0.12); m.wind(19.5, 46.0, 0.2)
    m.sting(28.0, 30.2, 0.35); m.boom(28.0, 0.5); m.whoosh(30.35, 0.45, 0.6)
    m.ring(33.2, 34.0, g=0.2); m.ring(34.3, 35.1, g=0.2); m.heartbeat(35.5, 43.0, 0.7)
    m.whisper_tex(43.1, 45.8, 0.35); m.riser(43.2, 45.9, 0.16)
    m.sting(46.4, 47.5, 0.55, (1180, 1251, 1663, 1777, 2349, 2490)); m.boom(46.4, 1.1); m.scream_burst(46.4, 47.5, 0.45)
    for s in (47.8, 47.95, 48.1): m.hit(s, 0.2 * m.noise(3000))
    m.write("ep2vo/vo.npy", "ep2_audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "stills": nst.stills(render, sys.argv[2:], "ep2")
    else:
        audio(); import os; os.makedirs("ep2work", exist_ok=True)
        nst.encode(render, SCENES, "ep2work", "/home/claude/ep002-room-408-part-2.mp4", "ep2_audio.wav")
