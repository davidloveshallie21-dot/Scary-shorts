"""Episode 3: Pump Four (gas station)."""
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import nst
from nst import R, V, W, H, ease, lerp, cam, blend, shake, fade
TL = nst.set_timeline("ep3vo_k/timeline.json"); DUR = TL["total"]
rng = np.random.default_rng(3)

def glowadd(img, light, k=60): return cv2.add(img, R.glow(light, k))

# ---------------- the man's face (full frame, also shrunk for the window)
def build_man_face():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy, rx, ry = 540, 900, 400, 600
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    face = (d < 1).astype(np.float32); shade = np.clip(1.2 - d ** 1.3, 0, 1)
    blot = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (H // 10, W // 10)).astype(np.float32), (0, 0), 2), (W, H))
    img = face[..., None] * shade[..., None] * np.array([182, 186, 180], np.float32) * (0.92 + 0.1 * blot[..., None])
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d2 = ImageDraw.Draw(pil)
    for (ex, ey) in ((365, 760), (715, 760)):  # deep brow shadows + white eyes
        d2.ellipse((ex - 150, ey - 95, ex + 150, ey + 95), fill=(70, 72, 70))
    for (ex, ey) in ((365, 770), (715, 770)):
        d2.ellipse((ex - 95, ey - 58, ex + 95, ey + 58), fill=(238, 238, 230))
        for k in range(7):
            a = k * 0.9; d2.line([(ex + 92 * math.cos(a), ey + 55 * math.sin(a)), (ex + 55 * math.cos(a + 0.2), ey + 33 * math.sin(a + 0.25))], fill=(170, 40, 40), width=3)
    d2.polygon([(520, 870), (560, 870), (585, 1000), (495, 1000)], fill=(150, 152, 148))
    d2.ellipse((500, 985, 528, 1005), fill=(30, 20, 20)); d2.ellipse((552, 985, 580, 1005), fill=(30, 20, 20))
    # stretched closed grin, gums + teeth
    top = [(160, 1110), (350, 1150), (540, 1165), (730, 1150), (920, 1110)]
    bot = [(920, 1110), (760, 1250), (540, 1285), (320, 1250), (160, 1110)]
    d2.polygon(top + bot[1:], fill=(120, 30, 40))
    for x in range(190, 900, 30):
        yt = 1130 + 0.00012 * (x - 540) ** 2 * -1 + 25; yb = 1255 - 0.0004 * (x - 540) ** 2
        d2.rectangle((x, yt, x + 25, yb), fill=(225, 220, 195))
    d2.line([(160, 1110), (540, 1205), (920, 1110)], fill=(40, 10, 14), width=7)
    for sx, k in ((160, -1), (920, 1)):
        d2.line([(sx, 1110), (sx + k * 50, 1060), (sx + k * 70, 990)], fill=(90, 70, 70), width=6)
    img = cv2.GaussianBlur(np.array(pil).astype(np.float32), (0, 0), 1.5)
    dark = np.zeros((H, W), np.float32)
    for (x, y, a, b) in ((270, 1030, 120, 190), (810, 1030, 120, 190), (180, 640, 90, 200), (900, 640, 90, 200), (540, 1420, 260, 90)):
        cv2.ellipse(dark, (x, y), (a, b), 0, 0, 360, 1.0, -1)
    dark = cv2.GaussianBlur(dark, (0, 0), 45)
    for k in range(4):
        y = 420 + k * 45; cv2.ellipse(dark, (540, y + 200), (230 - k * 20, 200), 0, 230, 310, 0.6, 3)
    edge = np.clip(1.25 - d ** 0.9, 0, 1)
    img *= (1 - 0.7 * dark[..., None]) * (0.35 + 0.65 * edge[..., None]) * np.array([0.9, 0.97, 0.92])
    return np.clip(img, 0, 255).astype(np.uint8), cv2.GaussianBlur(face, (0, 0), 3)
MFACE, MMASK = build_man_face()

# ---------------- exterior (1620x2880)
def build_ext():
    LW, LH = 1620, 2880
    im = R.vgrad(LW, LH, (5, 6, 12), (14, 14, 20)); d = ImageDraw.Draw(im); L = Image.new("RGB", (LW, LH)); dl = ImageDraw.Draw(L)
    d.polygon([(0, 1320)] + [(x, 1300 - 60 * abs(math.sin(x * 0.013)) - 30 * abs(math.sin(x * 0.05))) for x in range(0, LW + 40, 40)] + [(LW, 1500), (0, 1500)], fill=(4, 5, 7))
    d.rectangle((0, 1480, LW, LH), fill=(20, 20, 22))
    for x in range(-400, 2000, 260): d.line((x, LH, 810 + (x - 810) * 0.25, 1480), fill=(60, 58, 40), width=6)
    d.rectangle((0, 1050, 420, 1500), fill=(28, 26, 24)); d.rectangle((40, 1150, 380, 1380), fill=(170, 150, 100)); dl.rectangle((40, 1150, 380, 1380), fill=(150, 120, 60))
    for x in (130, 220, 310): d.rectangle((x, 1150, x + 8, 1380), fill=(40, 36, 30))
    d.rectangle((300, 980, 1500, 1060), fill=(200, 20, 22)); d.rectangle((300, 1060, 1500, 1085), fill=(210, 210, 205))
    for x in range(360, 1460, 180): d.rectangle((x, 1085, x + 90, 1100), fill=(255, 255, 240)); dl.rectangle((x - 60, 1085, x + 150, 1560), fill=(110, 110, 100))
    for x in (420, 1360): d.rectangle((x, 1085, x + 40, 1560), fill=(160, 160, 155))
    for x, n in ((640, "3"), (1060, "4")):
        d.rectangle((x, 1330, x + 120, 1590), fill=(150, 20, 22)); d.rectangle((x + 15, 1350, x + 105, 1420), fill=(20, 30, 20))
        d.text((x + 42, 1430), n, font=ImageFont.truetype(R.FB, 60), fill=(240, 240, 240))
    d.rectangle((1480, 400, 1500, 1500), fill=(30, 30, 32)); d.rectangle((1330, 380, 1590, 560), fill=(20, 18, 18))
    f = ImageFont.truetype(R.FB, 70); d.text((1350, 420), "OPEN", font=f, fill=(255, 60, 50)); d.text((1360, 490), "24 HR", font=ImageFont.truetype(R.FB, 48), fill=(255, 200, 80))
    dl.rectangle((1330, 380, 1590, 560), fill=(180, 40, 30))
    return glowadd(np.array(im), np.array(L), 90)
EXT = build_ext()

def car_sprite(s):
    w, h = int(640 * s), int(300 * s)
    img = Image.new("RGB", (w, h)); m = Image.new("L", (w, h)); d, dm = ImageDraw.Draw(img), ImageDraw.Draw(m)
    for dd, f in ((d, (10, 10, 12)), (dm, 255)):
        dd.rounded_rectangle((0, int(110 * s), w, h), int(40 * s), fill=f); dd.polygon([(int(110 * s), int(120 * s)), (int(190 * s), int(10 * s)), (int(450 * s), int(10 * s)), (int(530 * s), int(120 * s))], fill=f)
    d.polygon([(int(140 * s), int(115 * s)), (int(205 * s), int(28 * s)), (int(435 * s), int(28 * s)), (int(500 * s), int(115 * s))], fill=(18, 20, 26))
    for x in (60, 480): d.ellipse((int(x * s), int(150 * s), int((x + 100) * s), int(200 * s)), fill=(255, 250, 225))
    return np.array(img), np.array(m).astype(np.float32) / 255

def headlight_glow(fr, pts, r, a):
    L = np.zeros_like(fr)
    for (x, y) in pts: cv2.circle(L, (int(x), int(y)), int(r), (255, 240, 200), -1)
    return cv2.addWeighted(fr, 1.0, R.glow(L, r * 2.5), a, 0)

def ext_frame(t):
    e = ease(t / 9.4); cx, cy, vw = lerp(810, 900, e), lerp(1500, 1450, e), lerp(1620, 1250, e)
    fr, M = cam(EXT, cx, cy, vw); k = M[0, 0]
    if t >= 5.4:
        u = ease((t - 5.4) / 2.6); s = lerp(0.2, 0.75, u) * k
        x = lerp(1500, 1120, u); y = lerp(1520, 1640, u)
        rgb, m = car_sprite(max(0.05, s)); ox, oy = M[0, 2] + k * x, M[1, 2] + k * y
        fr = V.paste(fr, rgb, m, rgb.shape[1] / 2, rgb.shape[0], ox, oy)
        fr = headlight_glow(fr, [(ox - rgb.shape[1] * 0.33, oy - rgb.shape[0] * 0.25), (ox + rgb.shape[1] * 0.33, oy - rgb.shape[0] * 0.25)], max(6, 40 * s), 1.4)
    return nst.fog(fr, t, 0.25, (70, 70, 80))

# ---------------- window view from behind the counter (1296x2304)
def build_window():
    LW, LH = 1296, 2304
    im = R.vgrad(LW, LH, (8, 9, 14), (14, 14, 18)); d = ImageDraw.Draw(im); L = Image.new("RGB", (LW, LH)); dl = ImageDraw.Draw(L)
    d.rectangle((0, 1380, LW, 1620), fill=(18, 18, 20))
    for x in range(0, LW, 200): dl.rectangle((x + 40, 760, x + 120, 775), fill=(160, 160, 140))
    d.rectangle((0, 0, LW, 420), fill=(30, 28, 26)); d.rectangle((0, 0, 110, LH), fill=(30, 28, 26)); d.rectangle((LW - 110, 0, LW, LH), fill=(30, 28, 26))
    d.rectangle((630, 420, 666, 1700), fill=(38, 36, 34)); d.rectangle((0, 1680, LW, 1720), fill=(38, 36, 34))
    d.rectangle((0, 1720, LW, LH), fill=(46, 40, 34)); d.rectangle((0, 1880, LW, 1900), fill=(70, 62, 52))
    d.rectangle((120, 1580, 420, 1880), fill=(22, 22, 24)); d.rectangle((150, 1610, 390, 1700), fill=(20, 40, 30))
    d.text((170, 1625), "$0.00", font=ImageFont.truetype(R.FB, 52), fill=(90, 230, 120))
    for i in range(6): d.line((120 + i * 220, 420, 200 + i * 220, 1680), fill=(26, 28, 34), width=3)
    img = glowadd(np.array(im), np.array(L), 40)
    car, cm = car_sprite(0.55); h, w = cm.shape
    img = V.paste(img, car, cm, w / 2, h, 880, 1440)
    img = headlight_glow(img, [(880 - w * 0.33, 1440 - h * 0.25), (880 + w * 0.33, 1440 - h * 0.25)], 26, 1.6)
    return img
WIN = build_window()
MF_SMALL = cv2.resize((MFACE * 0.75).astype(np.uint8), (int(W * 0.62), int(H * 0.62)), interpolation=cv2.INTER_AREA)
MM_SMALL = cv2.resize(MMASK, (int(W * 0.62), int(H * 0.62)), interpolation=cv2.INTER_AREA)
def hands_layer():
    img = np.zeros((2304, 1296, 3), np.uint8); m = np.zeros((2304, 1296), np.float32)
    for hx, sgn in ((340, -1), (960, 1)):
        for tgt, val in ((img, (120, 126, 120)), (m, 1.0)):
            cv2.ellipse(tgt, (hx, 1180), (80, 105), 0, 0, 360, val, -1, cv2.LINE_AA)
            for k in range(4):
                ang = math.radians(-90 + sgn * (-35 + 22 * k)); x2 = hx + math.cos(ang) * 230; y2 = 1120 + math.sin(ang) * 230
                cv2.line(tgt, (hx + int(sgn * (k - 1.5) * 35), 1100), (int(x2), int(y2)), val, 22, cv2.LINE_AA)
    return img, cv2.GaussianBlur(m, (0, 0), 2)
HANDS = hands_layer()
def window_frame(t, man=False):
    lay = WIN.copy()
    if man:
        lay = V.paste(lay, MF_SMALL, MM_SMALL, MF_SMALL.shape[1] / 2, MF_SMALL.shape[0] / 2, 650, 1000)
        lay = blend(lay, HANDS[0], HANDS[1])
        lay = (lay * 1.0).astype(np.uint8)
    if not man:
        e = ease((t - 9.4) / 4.8); cx, cy, vw = 648, lerp(1300, 1150, e), lerp(1296, 1100, e)
    else:
        e = ease((t - 14.2) / 5.7); cx, cy, vw = 648, lerp(1100, 1000, e), lerp(1100, 760, e)
    for kt in (12.0, 12.3, 12.6):
        if kt <= t < kt + 0.12: s = shake(t, 14); cx += s[0]; cy += s[1]
    fr, _ = cam(lay, cx, cy, vw)
    if man and t < 14.3: fr = cv2.convertScaleAbs(fr, alpha=2.0)
    return fade(fr, 0.85 + 0.15 * R.flick(t, 0.15, 2))

# ---------------- lock panel
def build_lock():
    im = R.vgrad(1296, 2304, (40, 38, 34), (26, 24, 22)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((300, 600, 996, 1700), 40, fill=(70, 70, 72)); d.rounded_rectangle((330, 630, 966, 1670), 30, fill=(52, 52, 55))
    d.rectangle((400, 700, 896, 860), fill=(8, 8, 8))
    d.text((440, 1560), "DOOR CONTROL", font=ImageFont.truetype(R.FB, 54), fill=(200, 200, 190))
    return np.array(im)
LOCK = build_lock(); LF = ImageFont.truetype(R.FB, 84)
def lock_frame(t):
    lay = LOCK.copy(); locked = t >= 20.6
    im = Image.fromarray(lay[700:860, 400:896]); d = ImageDraw.Draw(im)
    txt, col = ("LOCKED", (255, 40, 30)) if locked else ("OPEN", (60, 255, 110)); tw = d.textlength(txt, font=LF)
    d.text((248 - tw / 2, 30), txt, font=LF, fill=col); lay[700:860, 400:896] = np.array(im)
    press = 1.0 if 20.4 <= t < 20.7 else 0.0
    r = int(230 - 20 * press)
    cv2.circle(lay, (648, 1200), 260, (30, 30, 30), -1, cv2.LINE_AA); cv2.circle(lay, (648, 1200 + int(10 * press)), r, (200, 20, 20) if locked else (150, 20, 20), -1, cv2.LINE_AA)
    L = np.zeros_like(lay); cv2.circle(L, (648, 1200), 240, (255, 40, 30) if locked else (80, 10, 10), -1); cv2.rectangle(L, (400, 700), (896, 860), col, -1)
    lay = cv2.add(lay, (R.glow(L, 60) * 0.7).astype(np.uint8))
    e = ease((t - 19.9) / 3.3); cx, cy, vw = 648, lerp(1150, 1100, e), lerp(1200, 1000, e)
    if 20.4 <= t < 20.8: s = shake(t, 10); cx += s[0]; cy += s[1]
    fr, _ = cam(lay, cx, cy, vw); return fr

# ---------------- CCTV
TS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 40)
def build_cam2():
    """grayscale high-angle view facing the clerk at the counter (1296x2304)"""
    im = Image.new("L", (1296, 2304), 40); d = ImageDraw.Draw(im)
    for i in range(5):  # shelves behind
        y = 300 + i * 140; d.rectangle((0, y, 1296, y + 18), fill=70)
        for x in range(0, 1296, 60): d.rectangle((x + 5, y - 90, x + 45, y), fill=55 + (x * 7 % 40))
    d.rectangle((0, 1000, 1296, 1100), fill=30)
    return np.array(im)
CAM2 = build_cam2()
def clerk_gray(lay):
    cv2.ellipse(lay, (648, 1430), (150, 175), 0, 0, 360, 30, -1, cv2.LINE_AA)
    cv2.ellipse(lay, (648, 1470), (125, 120), 0, 0, 180, 120, -1, cv2.LINE_AA)
    cv2.ellipse(lay, (648, 1850), (420, 300), 0, 180, 360, 55, -1, cv2.LINE_AA); cv2.rectangle(lay, (228, 1850), (1068, 2304), 55, -1)
    cv2.rectangle(lay, (0, 1950), (1296, 2304), 95, -1); cv2.rectangle(lay, (0, 1950), (1296, 1975), 140, -1)
    cv2.rectangle(lay, (240, 1890), (470, 2000), 60, -1); cv2.rectangle(lay, (826, 1890), (1056, 2000), 60, -1)
def man_gray(lay, hx, hy, s=1.0):
    cv2.rectangle(lay, (int(hx - 260 * s), int(hy + 180 * s)), (int(hx + 260 * s), 2304), 18, -1)
    cv2.ellipse(lay, (int(hx), int(hy + 200 * s)), (int(270 * s), int(120 * s)), 0, 180, 360, 18, -1, cv2.LINE_AA)
    cv2.rectangle(lay, (int(hx - 45 * s), int(hy + 60 * s)), (int(hx + 45 * s), int(hy + 200 * s)), 150, -1)
    cv2.ellipse(lay, (int(hx), int(hy)), (int(115 * s), int(150 * s)), 0, 0, 360, 190, -1, cv2.LINE_AA)
    for ex in (-45, 45): cv2.ellipse(lay, (int(hx + ex * s), int(hy - 20 * s)), (int(26 * s), int(16 * s)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    cv2.ellipse(lay, (int(hx), int(hy + 70 * s)), (int(80 * s), int(28 * s)), 0, 0, 180, 25, -1, cv2.LINE_AA)
    for k in range(-3, 4): cv2.line(lay, (int(hx + k * 20 * s), int(hy + 72 * s)), (int(hx + k * 20 * s), int(hy + 90 * s)), 230, max(1, int(4 * s)))
def cctv_post(g, t, cam_label):
    g = cv2.add(g, rng.integers(0, 40, g.shape, dtype=np.uint8)); g[::4] = (g[::4] * 0.6).astype(np.uint8)
    fr = cv2.merge([(g * 0.85).astype(np.uint8), g, (g * 0.85).astype(np.uint8)])
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    sec = int(7 + t); d.text((60, 300), f"{cam_label}", font=TS, fill=(235, 235, 235))
    d.text((60, 1600 + 0), f"12-16-2026 02:{14 + sec // 60:02d}:{sec % 60:02d}", font=TS, fill=(235, 235, 235))
    if int(t * 2) % 2 == 0: d.ellipse((900, 305, 935, 340), fill=(255, 30, 30)); d.text((950, 300), "REC", font=TS, fill=(235, 235, 235))
    return np.array(im)
def cam2_view(t):
    lay = CAM2.copy()
    if t >= 30.9:
        if t < 36.6: man_gray(lay, 880, 1080, 0.95)
        else:
            u = ease((t - 36.6) / 3.5); man_gray(lay, lerp(880, 800, u), lerp(1080, 1330, u), lerp(0.95, 1.05, u))
    clerk_gray(lay)
    if t >= 36.6:
        u = ease((t - 36.6) / 3.5); hx, hy = lerp(880, 800, u), lerp(1080, 1330, u); s = lerp(0.95, 1.05, u)
        if u > 0.6:  # his head comes in front of the clerk's shoulder line
            sub = lay.copy(); man_gray(sub, hx, hy, s); mask = np.zeros(lay.shape, np.uint8)
            cv2.ellipse(mask, (int(hx), int(hy)), (int(118 * s), int(152 * s)), 0, 0, 360, 255, -1); lay = np.where(mask > 0, sub, lay)
    return lay

def monitor_frame(t):
    fr = np.zeros((H, W, 3), np.uint8) + 12
    cv2.rectangle(fr, (30, 420), (1050, 1260), (28, 28, 30), -1)
    feeds = []
    e1, _ = cam(EXT, 1100, 1500, 1000); g1 = cv2.cvtColor(e1, cv2.COLOR_RGB2GRAY); g1 = cv2.convertScaleAbs(g1, alpha=1.6)
    feeds.append(g1)
    feeds.append(cam2_view(t))
    a3 = np.full((2304, 1296), 35, np.uint8)
    for i in range(6): cv2.line(a3, (648, 700), (i * 260 - 50, 2304), 80, 30)
    feeds.append(a3)
    w4, _ = cam(WIN, 648, 1150, 1296); feeds.append(cv2.convertScaleAbs(cv2.cvtColor(w4, cv2.COLOR_RGB2GRAY), alpha=1.8))
    zoom = ease((t - 26.5) / 3.4) if t >= 26.5 else 0.0
    for i, g in enumerate(feeds):
        fw, fh = 480, 400; x0, y0 = 60 + (i % 2) * 480, 440 + (i // 2) * 400
        crop = cv2.resize(g, (fw, fh), interpolation=cv2.INTER_AREA)
        crop = cv2.add(crop, rng.integers(0, 30, crop.shape, dtype=np.uint8)); crop[::3] = (crop[::3] * 0.7).astype(np.uint8)
        fr[y0:y0 + fh, x0:x0 + fw] = cv2.merge([(crop * 0.85).astype(np.uint8), crop, (crop * 0.85).astype(np.uint8)])
        cv2.putText(fr, f"CAM {i + 1}", (x0 + 12, y0 + 34), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (235, 235, 235), 2, cv2.LINE_AA)
    cv2.line(fr, (540, 440), (540, 1240), (5, 5, 5), 4); cv2.line(fr, (60, 840), (1020, 840), (5, 5, 5), 4)
    if zoom > 0:
        cx, cy, vw = lerp(540, 780, zoom), lerp(940, 1040, zoom), lerp(1080, 470, zoom)
        fr, _ = cam(fr, cx, cy, vw)
    e = ease((t - 23.2) / 3.3) if t < 26.5 else 1.0
    if t < 26.5: fr, _ = cam(fr, 540, lerp(1000, 940, e), lerp(1250, 1080, e))
    return fr

def cam2_full(t):
    lay = cam2_view(t)
    e = ease((t - 30.0) / 6.0) if t < 36.6 else 1.0
    if t < 36.6: cx, cy, vw = 648, lerp(1250, 1180, e), lerp(1296, 1150, e)
    else:
        u = ease((t - 36.6) / 4.5); cx, cy, vw = lerp(648, 720, u), lerp(1180, 1380, u), lerp(1150, 700, u)
    s = shake(t, 3); g, _ = cam(lay, cx + s[0], cy + s[1], vw)
    fr = cctv_post(g, t, "CAM 2")
    if 30.9 <= t < 31.05 or (int(t * 30) % 23 == 0 and t > 31):
        for _ in range(6):
            y = int(rng.integers(0, H - 60)); hh = int(rng.integers(10, 60)); fr[y:y + hh] = np.roll(fr[y:y + hh], int(rng.integers(-90, 90)), axis=1)
    return fr

def render(t):
    if t < 9.4: fr = ext_frame(t)
    elif t < 14.2: fr = window_frame(t, False)
    elif t < 19.9: fr = window_frame(t, True)
    elif t < 23.2: fr = lock_frame(t)
    elif t < 30.0: fr = monitor_frame(t)
    elif t < 43.5: fr = cam2_full(t)
    elif t < 43.7: fr = np.zeros((H, W, 3), np.uint8)
    elif t < 44.9: fr = nst.scare(MFACE, t, 43.7, 44.9)
    elif t < 45.2: fr = np.zeros((H, W, 3), np.uint8)
    else: fr = nst.end_card(t - 45.2, ("A new horror story", "every night."))
    for s0 in (9.4, 19.9, 23.2, 30.0):
        if s0 <= t < s0 + 0.2: fr = fade(fr, (t - s0) / 0.2)
    if t < 0.4: fr = fade(fr, t / 0.4)
    return nst.finish(fr, t, caption=t < 43.7)

SCENES = [(0, 9.4), (9.4, 19.9), (19.9, 30.0), (30.0, 36.6), (36.6, 43.5), (43.5, 45.2), (45.2, DUR)]

def audio():
    from mix import Mix
    m = Mix(DUR, 3); m.drone(52, 0.5, gaps=[(43.5, 43.7, 0.03), (44.9, DUR, 0.4)])
    m.wind(0, 9.4, 0.3); m.buzz(0, 30.0, 0.04)
    t = m.t; eng = (np.sin(2*np.pi*38*t) + 0.5*np.sin(2*np.pi*76*t)) * (0.6 + 0.4*np.sin(2*np.pi*9*t)); m.add(m.lp(eng, 200)*m.env(5.4, 11.5, 1.5, 1.5), 0.35)
    m.add(m.bp(m.noise(), 200, 900)*m.env(5.4, 8.2, 1.5, 0.6), 0.2)
    m.knock(12.0, 3, 0.3, 0.9); m.thud(14.2, 0.6); m.sting(14.25, 15.6, 0.3); m.heartbeat(14.6, 19.9, 0.6)
    m.thud(20.5, 0.5, 70); m.hit(20.5, 0.4*m.bp(m.noise(2400), 1500, 5000)*np.exp(-np.arange(2400)/300))
    m.add(m.bp(m.noise(), 3000, 8000)*m.env(23.2, 43.5, 0.3, 0.1), 0.04)
    m.thud(30.9, 0.5); m.sting(30.9, 32.5, 0.3, (900, 951, 1263, 1377)); m.heartbeat(32.0, 43.3, 0.75)
    m.riser(38.5, 43.5, 0.14); m.whisper_tex(36.6, 40.6, 0.3)
    m.sting(43.7, 44.9, 0.55, (1180, 1251, 1663, 1777, 2349, 2490)); m.boom(43.7, 1.1); m.scream_burst(43.7, 44.9, 0.45)
    for s in (45.2, 45.35, 45.5): m.hit(s, 0.2 * m.noise(3000))
    m.write("ep3vo/vo.npy", "ep3_audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "stills": nst.stills(render, sys.argv[2:], "ep3")
    else:
        audio(); import os; os.makedirs("ep3work", exist_ok=True)
        nst.encode(render, SCENES, "ep3work", "/home/claude/ep003-pump-four.mp4", "ep3_audio.wav")
