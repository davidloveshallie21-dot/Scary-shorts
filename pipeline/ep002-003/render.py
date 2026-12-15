"""Night Shift Tales ep.1 - animated faceless Short (1080x1920, 30fps).
Usage: python3 render.py stills t1 t2 ...   |  python3 render.py video
"""
import sys, math, os, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
OUT = os.path.dirname(os.path.abspath(__file__))
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FSB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
rng = np.random.default_rng(3)

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t

def glow(img_rgb_np, k):
    """blur at quarter size and upscale (cheap wide glow)"""
    h, w = img_rgb_np.shape[:2]
    s = cv2.resize(img_rgb_np, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), k / 4)
    return cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR)

def vgrad(w, h, top, bot):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    g = np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    return Image.fromarray(np.repeat(g, w, 1).astype(np.uint8))

def rr(d, box, r, fill): d.rounded_rectangle(box, r, fill=fill)

# ---------------------------------------------------------------- LOBBY (2160x3840)
def build_lobby():
    LW, LH = 2160, 3840
    im = vgrad(LW, LH, (26, 20, 17), (10, 8, 8)); d = ImageDraw.Draw(im)
    light = Image.new("RGB", (LW, LH)); dl = ImageDraw.Draw(light)
    # wainscot
    d.rectangle((0, 2000, LW, 2450), fill=(16, 11, 9)); d.line((0, 2000, LW, 2000), fill=(40, 28, 20), width=10)
    # key cabinet
    d.rectangle((560, 680, 1600, 1520), fill=(34, 21, 13))
    for r in range(5):
        for c in range(8):
            x0, y0 = 600 + c * 124, 720 + r * 158
            d.rectangle((x0, y0, x0 + 104, y0 + 136), fill=(14, 9, 6))
            if (r * 8 + c) % 3 != 1:
                d.ellipse((x0 + 44, y0 + 30, x0 + 60, y0 + 46), fill=(120, 90, 40))
                d.rectangle((x0 + 49, y0 + 46, x0 + 55, y0 + 100), fill=(90, 70, 35))
    # painting
    d.rectangle((140, 880, 470, 1320), fill=(70, 52, 24)); d.rectangle((175, 915, 435, 1285), fill=(14, 22, 16))
    d.ellipse((250, 1000, 360, 1110), fill=(24, 30, 26))
    # window + moonlight
    d.rectangle((1740, 640, 2090, 1520), fill=(18, 26, 44))
    dl.rectangle((1760, 660, 2070, 1500), fill=(40, 60, 110))
    d.rectangle((1905, 640, 1925, 1520), fill=(10, 8, 8)); d.rectangle((1740, 1070, 2090, 1090), fill=(10, 8, 8))
    d.ellipse((1960, 760, 2040, 840), fill=(170, 180, 200)); dl.ellipse((1940, 740, 2060, 860), fill=(120, 130, 170))
    # desk
    d.rectangle((0, 2450, LW, 2610), fill=(72, 40, 21)); d.line((0, 2450, LW, 2450), fill=(110, 66, 35), width=8)
    d.rectangle((0, 2610, LW, LH), fill=(34, 19, 10))
    for x in range(120, LW, 520): d.rectangle((x, 2720, x + 400, 3600), outline=(24, 13, 7), width=14)
    # bell + ledger on desk
    d.ellipse((880, 2390, 1020, 2470), fill=(140, 110, 50)); d.ellipse((935, 2370, 965, 2395), fill=(160, 130, 60))
    d.polygon([(200, 2470), (760, 2470), (720, 2540), (160, 2540)], fill=(150, 140, 120))
    # lamp
    d.rectangle((420, 2420, 640, 2465), fill=(110, 85, 35)); d.rectangle((520, 2160, 540, 2420), fill=(110, 85, 35))
    d.polygon([(330, 2170), (730, 2170), (660, 2040), (400, 2040)], fill=(18, 62, 34))
    dl.polygon([(340, 2175), (720, 2175), (950, 2520), (90, 2520)], fill=(150, 100, 45))
    dl.ellipse((180, 2420, 880, 2560), fill=(255, 190, 110))
    lob = np.array(im); lt = glow(np.array(light), 90)
    lob = cv2.add(lob, lt)
    # phone layer variants
    def phone(disp, col):
        p = Image.new("RGB", (LW, LH)); m = Image.new("L", (LW, LH)); dp = ImageDraw.Draw(p); dm = ImageDraw.Draw(m)
        g = Image.new("RGB", (LW, LH)); dg = ImageDraw.Draw(g)
        for dd, f in ((dp, None), (dm, 255)):
            rr(dd, (1150, 2240, 1710, 2530), 50, f or (24, 23, 26))
            rr(dd, (1090, 2150, 1770, 2270), 55, f or (32, 31, 35))
        dp.line((1180, 2245, 1680, 2245), fill=(60, 58, 64), width=6)
        dp.line((1120, 2155, 1740, 2155), fill=(70, 68, 74), width=6)
        rr(dp, (1250, 2310, 1610, 2420), 12, (8, 14, 10))
        f = ImageFont.truetype(FB, 70)
        if disp:
            tw = dp.textlength(disp, font=f)
            dp.text((1430 - tw / 2, 2325), disp, font=f, fill=col)
            rr(dg, (1250, 2310, 1610, 2420), 12, tuple(int(c * 0.8) for c in col))
        for i in range(6):
            rr(dp, (1250 + i * 62, 2450, 1300 + i * 62, 2490), 8, (50, 48, 54))
        return np.array(p), np.array(m).astype(np.float32) / 255.0, glow(np.array(g), 60)
    phones = {"idle": phone("", (0, 0, 0)), "green": phone("RM 408", (90, 255, 130)), "red": phone("RM 408", (255, 40, 40))}
    return lob, phones

# ---------------------------------------------------------------- BEDROOM (1620x2880)
def build_bedroom():
    LW, LH = 1620, 2880
    im = vgrad(LW, LH, (12, 14, 24), (6, 6, 12)); d = ImageDraw.Draw(im)
    light = Image.new("RGB", (LW, LH)); dl = ImageDraw.Draw(light)
    d.rectangle((0, 1900, LW, LH), fill=(8, 8, 14))
    d.rectangle((880, 680, 1360, 1520), fill=(50, 64, 98))
    dl.rectangle((900, 700, 1340, 1500), fill=(70, 90, 150))
    dl.polygon([(900, 1500), (1340, 1500), (1150, 2300), (380, 2300)], fill=(30, 40, 75))
    d.rectangle((1110, 680, 1130, 1520), fill=(8, 9, 14)); d.rectangle((880, 1090, 1360, 1110), fill=(8, 9, 14))
    d.polygon([(820, 620), (960, 620), (920, 1620), (800, 1620)], fill=(16, 14, 26))
    d.polygon([(1280, 620), (1420, 620), (1440, 1620), (1330, 1620)], fill=(16, 14, 26))
    base = cv2.add(np.array(im), glow(np.array(light), 70))
    im = Image.fromarray(base); d = ImageDraw.Draw(im)
    # figure (dark silhouette, long hair, long arms)
    F = (2, 2, 4)
    if os.environ.get("NOFIG"): d = ImageDraw.Draw(Image.new("RGB", (LW, LH)))
    d.ellipse((655, 1140, 755, 1270), fill=F)
    d.polygon([(640, 1180), (770, 1180), (800, 1420), (610, 1420)], fill=F)           # hair
    d.polygon([(600, 1300), (810, 1300), (780, 2150), (630, 2150)], fill=F)           # body
    d.polygon([(600, 1305), (625, 1310), (590, 1930), (566, 1925)], fill=F)           # arm L
    d.polygon([(785, 1310), (810, 1305), (846, 1925), (822, 1930)], fill=F)           # arm R
    # footboard + blanket foreground
    d = ImageDraw.Draw(im)
    d.rectangle((0, 2150, LW, 2250), fill=(22, 14, 10)); d.line((0, 2150, LW, 2150), fill=(45, 30, 20), width=8)
    d.polygon([(0, 2380), (500, 2300), (1000, 2330), (1620, 2280), (1620, LH), (0, LH)], fill=(26, 28, 42))
    for x in (300, 700, 1150): d.line((x, 2330, x - 120, LH), fill=(18, 19, 30), width=14)
    return np.array(im)

# ---------------------------------------------------------------- HALLWAY (1620x2880)
HB = (700, 1180, 920, 1480)  # back wall rect
def build_hall():
    LW, LH = 1620, 2880
    im = Image.new("RGB", (LW, LH)); d = ImageDraw.Draw(im)
    light = Image.new("RGB", (LW, LH)); dl = ImageDraw.Draw(light)
    x0, y0, x1, y1 = HB
    d.polygon([(0, 0), (LW, 0), (x1, y0), (x0, y0)], fill=(16, 14, 12))
    d.polygon([(0, LH), (LW, LH), (x1, y1), (x0, y1)], fill=(58, 12, 14))
    d.polygon([(0, 0), (x0, y0), (x0, y1), (0, LH)], fill=(44, 40, 24))
    d.polygon([(LW, 0), (x1, y0), (x1, y1), (LW, LH)], fill=(38, 34, 21))
    d.rectangle(HB, fill=(30, 27, 17))
    for i in range(1, 12):  # carpet stripes
        fx = i / 12; d.line((lerp(0, LW, fx), LH, lerp(x0, x1, fx), y1), fill=(42, 8, 10), width=6)
    def wallpt(side, s, h):  # h: 0 floor .. 1 ceiling
        if side == 0: x = lerp(0, x0, s)
        else: x = lerp(LW, x1, s)
        top = lerp(0, y0, s); bot = lerp(LH, y1, s)
        return (x, lerp(bot, top, h))
    for s in np.linspace(0.05, 0.95, 26):  # wallpaper stripes
        for side in (0, 1):
            a, b = wallpt(side, s, 0.0), wallpt(side, s, 1.0)
            d.line((a, b), fill=(36, 32, 19), width=max(1, int(8 * (1 - s))))
    for s1 in (0.18, 0.48, 0.68, 0.81):
        s2 = s1 + 0.11 * (1 - s1)
        for side in (0, 1):
            q = [wallpt(side, s1, 0), wallpt(side, s2, 0), wallpt(side, s2, 0.72), wallpt(side, s1, 0.72)]
            d.polygon(q, fill=(40, 22, 12), outline=(22, 12, 6))
            px, py = wallpt(side, (s1 + s2) / 2, 0.55)
            r = 14 * (1 - s1); d.rectangle((px - r, py - r * 0.6, px + r, py + r * 0.6), fill=(120, 95, 40))
    for s in (0.12, 0.42, 0.63, 0.78, 0.88):  # ceiling lights
        cy = lerp(0, y0, s) + 30 * (1 - s); w = lerp(300, 40, s); hh = w * 0.22
        d.ellipse((810 - w / 2, cy - hh / 2, 810 + w / 2, cy + hh / 2), fill=(230, 215, 180))
        dl.ellipse((810 - w, cy - hh, 810 + w, cy + hh * 4), fill=(200, 170, 110))
    # back door 408
    d.rectangle((745, 1235, 875, 1480), fill=(42, 24, 13), outline=(22, 12, 6), width=4)
    d.rectangle((790, 1270, 830, 1290), fill=(140, 110, 45))
    d.ellipse((855, 1350, 865, 1360), fill=(150, 120, 50))
    gl = glow(np.array(light), 110)
    # figure layer (RGBA as rgb+mask) standing in front of back door
    fm = Image.new("L", (LW, LH)); df = ImageDraw.Draw(fm)
    df.ellipse((797, 1232, 823, 1266), fill=255)
    df.polygon([(780, 1268), (840, 1268), (834, 1470), (786, 1470)], fill=255)
    df.polygon([(780, 1270), (788, 1272), (778, 1420), (771, 1418)], fill=255)
    df.polygon([(832, 1272), (840, 1270), (849, 1418), (842, 1420)], fill=255)
    fmask = cv2.GaussianBlur(np.array(fm), (0, 0), 1.2).astype(np.float32) / 255.0
    return np.array(im), gl, fmask

# ---------------------------------------------------------------- DOOR 408 (1620x2880)
GAP = (360, 2482, 1260, 2506)
def build_door():
    LW, LH = 1620, 2880
    im = vgrad(LW, LH, (40, 36, 22), (26, 23, 14)); d = ImageDraw.Draw(im)
    light = Image.new("RGB", (LW, LH)); dl = ImageDraw.Draw(light)
    for x in range(0, LW, 90): d.line((x, 0, x, 2500), fill=(33, 30, 18), width=10)
    d.rectangle((0, 2500, LW, LH), fill=(52, 11, 13))
    d.rectangle((300, 640, 1320, 2500), fill=(24, 14, 8))
    d.rectangle((360, 700, 1260, 2482), fill=(46, 26, 14))
    for b in ((430, 780, 1190, 1380), (430, 1480, 1190, 2400)):
        d.rectangle(b, outline=(30, 17, 9), width=18)
    d.rectangle((700, 880, 920, 1000), fill=(120, 92, 38))
    f = ImageFont.truetype(FSB, 86); tw = d.textlength("408", font=f)
    d.text((810 - tw / 2, 885), "408", font=f, fill=(30, 20, 8))
    d.ellipse((795, 1120, 825, 1150), fill=(90, 70, 30))
    d.ellipse((1120, 1620, 1190, 1690), fill=(150, 118, 48)); d.rectangle((1110, 1645, 1160, 1665), fill=(130, 100, 40))
    d.rectangle(GAP, fill=(255, 205, 130))
    dl.polygon([(360, 2500), (1260, 2500), (1500, 2700), (120, 2700)], fill=(140, 90, 40))
    # caution tape
    band = Image.new("RGBA", (2000, 130), (228, 188, 22, 255)); db = ImageDraw.Draw(band)
    ft = ImageFont.truetype(FB, 72); x = 10
    while x < 2000:
        db.text((x, 22), "DO NOT ENTER", font=ft, fill=(12, 10, 6)); x += db.textlength("DO NOT ENTER", font=ft) + 80
    for ang in (24, -20):
        rb = band.rotate(ang, expand=True, resample=Image.BICUBIC)
        im.paste(rb, (810 - rb.width // 2, 1560 - rb.height // 2), rb)
    return cv2.add(np.array(im), glow(np.array(light), 60))

# ---------------------------------------------------------------- helpers
def cam(layer, cx, cy, vw, interp=cv2.INTER_LINEAR):
    k = W / vw; vh = vw * H / W
    M = np.float32([[k, 0, -k * (cx - vw / 2)], [0, k, -k * (cy - vh / 2)]])
    return cv2.warpAffine(layer, M, (W, H), flags=interp, borderMode=cv2.BORDER_REPLICATE), M

def blend(base, fg, m):
    m3 = m[..., None]
    return (base.astype(np.float32) * (1 - m3) + fg.astype(np.float32) * m3).astype(np.uint8)

def shake(t, amp, seed=0):
    return amp * math.sin(t * 91 + seed) * math.cos(t * 37), amp * math.sin(t * 73 + 1 + seed)

RINGS = [(6.0, 7.6), (8.4, 10.0), (30.3, 31.9), (32.6, 34.2)]
def ringing(t): return any(a <= t < b for a, b in RINGS)

CAPS = [(0.3, 2.1, "3:12 AM."), (2.2, 3.8, "Night shift."), (3.9, 5.4, "Old hotel."),
        (6.0, 8.0, "Then the phone rang."), (8.2, 10.8, "Room 408."),
        (11.0, 12.6, "A woman whispered:"), (12.7, 16.8, "“Someone is standing at the foot of my bed.”"),
        (17.0, 18.8, "I sent security up."), (19.0, 20.8, "Two minutes later..."),
        (21.0, 23.8, "“Room 408 is empty.”"), (24.0, 27.0, "“It's been sealed since March.”"),
        (27.2, 29.8, "So who called me?"), (30.2, 32.0, "Then it rang again."), (32.2, 34.8, "Room 408."),
        (35.2, 36.8, "A man's voice:"), (37.0, 39.4, "“She's not alone anymore.”")]
CF = ImageFont.truetype(FB, 96)

@functools.lru_cache(maxsize=64)
def cap_img(i, nshow):
    words = CAPS[i][2].upper().split()
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    lines, cur = [], []
    for w_ in words:
        if cur and tmp.textlength(" ".join(cur + [w_]), font=CF) > 930: lines.append(cur); cur = []
        cur.append(w_)
    lines.append(cur)
    img = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    lh = 118; y = (520 - lh * len(lines)) // 2; k = 0
    sp = tmp.textlength(" ", font=CF)
    for ln in lines:
        tw = tmp.textlength(" ".join(ln), font=CF); x = (W - tw) / 2
        for w_ in ln:
            if k < nshow:
                col = (255, 214, 0) if k == nshow - 1 else (255, 255, 255)
                d.text((x, y), w_, font=CF, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
            x += tmp.textlength(w_, font=CF) + sp; k += 1
        y += lh
    a = np.array(img)
    return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255.0

def draw_caption(fr, t):
    for i, (a, b, txt) in enumerate(CAPS):
        if a <= t < b:
            n = len(txt.split()); per = min(0.32, (b - a) * 0.75 / n)
            nshow = min(n, int((t - a) / per) + 1)
            rgb, m = cap_img(i, nshow)
            pop = 1.0 + 0.12 * max(0.0, 1 - (t - a) / 0.12)
            if pop > 1.001:
                rgb = cv2.resize(rgb, None, fx=pop, fy=pop); m = cv2.resize(m, None, fx=pop, fy=pop)
                oy, ox = (rgb.shape[0] - 520) // 2, (rgb.shape[1] - W) // 2
                rgb, m = rgb[oy:oy + 520, ox:ox + W], m[oy:oy + 520, ox:ox + W]
            y0 = 1240
            fr[y0:y0 + 520] = blend(fr[y0:y0 + 520], rgb, m)
            return

# ---------------------------------------------------------------- per-frame render
print("building layers...", flush=True)
LOB, PH = build_lobby(); BED = build_bedroom(); HALL, HALLG, FIG = build_hall(); DOOR = build_door()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.15 - 0.85 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.62)) ** 2), 0.25, 1.0)
VIG16 = (VIG * 256).astype(np.uint16)[..., None]
GRAIN = [rng.integers(0, 16, (H, W, 1), dtype=np.uint8).repeat(3, 2) for _ in range(6)]
def flick(t, strength, seed=0):
    v = math.sin(t * 13.1 + seed) + math.sin(t * 29.7 + 2 * seed) + math.sin(t * 7.3)
    r = (int(t * 30) * 2654435761 + seed) % 97
    out = 1.0 - (strength if r < strength * 40 else 0.0)
    return out * (1 - 0.06 * strength * v)

def lobby_frame(t, cx, cy, vw, var, red=0.0):
    sx, sy = shake(t, 10 * vw / 2160) if ringing(t) else (0, 0)
    fr, M = cam(LOB, cx, cy, vw)
    p, m, g = PH[var]
    pr, _ = cam(p, cx - sx, cy - sy, vw); pm, _ = cam(m, cx - sx, cy - sy, vw); pg, _ = cam(g, cx - sx, cy - sy, vw)
    fr = blend(fr, pr, pm)
    pulse = (0.6 + 0.4 * math.sin(t * 20)) if ringing(t) else 0.5
    fr = cv2.addWeighted(fr, 1.0, pg, pulse, 0)
    if red > 0:
        tint = np.zeros_like(fr); tint[..., 0] = int(70 * red)
        fr = cv2.add(cv2.multiply(fr, np.array([1.0, 1 - 0.45 * red, 1 - 0.45 * red, 0])), tint)
    return fr

def render(t):
    black = None
    if t < 5.5:  # lobby wide push-in
        e = ease(t / 5.5); fr = lobby_frame(t, 1080, lerp(1920, 2000, e), lerp(2160, 1850, e), "idle")
    elif t < 11.0:
        e = ease((t - 5.5) / 3.0)
        fr = lobby_frame(t, lerp(1080, 1430, e), lerp(2000, 2330, e), lerp(1850, 960, e), "green" if t >= 6.0 else "idle")
    elif t < 17.0:
        e = ease((t - 11) / 6.0); fr, _ = cam(BED, lerp(720, 705, e), lerp(1750, 1600, e), lerp(1620, 1050, e))
    elif t < 24.0:
        e = (t - 17) / 7.0; bob = 6 * math.sin(t * 7.5)
        base, _ = cam(HALL, 810, lerp(1720, 1400, ease(e)) + bob, lerp(1620, 980, e))
        gl, _ = cam(HALLG, 810, lerp(1720, 1400, ease(e)) + bob, lerp(1620, 980, e))
        f = flick(t, 0.25); fr = cv2.addWeighted(base, 0.55 + 0.45 * f, gl, f, 0)
    elif t < 30.0:
        e = ease((t - 24) / 6.0); cx, cy, vw = 810, lerp(1700, 1900, e), lerp(1620, 1200, e)
        fr, M = cam(DOOR, cx, cy, vw)
        if 26.2 <= t < 29.2:  # shadow of feet passing behind the gap
            k = M[0, 0]; gy0 = int(M[1, 2] + k * (GAP[1] - 2)); gy1 = int(M[1, 2] + k * (GAP[3] + 2))
            u = (t - 26.2) / 3.0; fx = lerp(GAP[0] - 150, GAP[2] + 150, u)
            for off in (0, 140):
                xa = int(M[0, 2] + k * (fx - off)); cv2.ellipse(fr, (xa, (gy0 + gy1) // 2), (int(45 * k), int(16 * k)), 0, 0, 360, (8, 5, 3), -1)
        f = flick(t, 0.15, 5); fr = cv2.convertScaleAbs(fr, alpha=0.8 + 0.2 * f)
    elif t < 35.0:
        e = ease((t - 30) / 5.0); fr = lobby_frame(t, 1430, 2330, lerp(900, 720, e), "red", red=0.6 + 0.4 * math.sin(t * 4) ** 2)
    elif t < 42.0:
        f = flick(t, 0.5, 9)
        if t < 40.2:
            e = (t - 35) / 5.2; cx, cy, vw = 810, 1390, lerp(900, 760, e)
            fa = ease((t - 36.4) / 1.6) * (0.35 if t < 38.6 else 1.0)
            if 38.6 <= t < 39.6: fa = 1.0
            if t >= 39.6: f = 0.0  # lights die
        else:
            u = (t - 40.2) / 1.0; cx, cy, vw = 810, 1340, lerp(300, 230, u)
            fa = 1.0; f = 1.0 if (int(t * 30) % 4 < 2) else 0.2
            s = shake(t, 9); cx += s[0]; cy += s[1]
        base, M = cam(HALL, cx, cy, vw); gl, _ = cam(HALLG, cx, cy, vw)
        fr = cv2.addWeighted(base, 0.25 + 0.75 * f, gl, f, 0)
        fm, _ = cam(FIG, cx, cy, vw)
        fr = blend(fr, np.zeros_like(fr), fm * fa)
        if t >= 40.2:  # eyes
            k = M[0, 0]
            for ex in (806, 815):
                cv2.circle(fr, (int(M[0, 2] + k * ex), int(M[1, 2] + k * 1247)), max(2, int(1.6 * k)), (235, 235, 225), -1, cv2.LINE_AA)
        if t >= 41.2: black = True
    else:
        black = True
    if black:
        fr = np.zeros((H, W, 3), np.uint8)
        if t >= 42.0:
            fr = end_card(t - 42.0)
    # scene fade-ins
    for s0 in (11.0, 17.0, 24.0, 30.0, 35.0):
        if s0 <= t < s0 + 0.25: fr = cv2.convertScaleAbs(fr, alpha=(t - s0) / 0.25)
    if t < 0.4: fr = cv2.convertScaleAbs(fr, alpha=t / 0.4)
    fr = ((fr.astype(np.uint16) * VIG16) >> 8).astype(np.uint8)
    g = GRAIN[int(t * 30) % 6]; fr = cv2.subtract(cv2.add(fr, g), 8)
    draw_caption(fr, t)
    return fr

@functools.lru_cache(maxsize=1)
def end_base():
    im = Image.new("RGB", (W, H), (4, 3, 4)); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(FSB, 104); f2 = ImageFont.truetype(FB, 60); f3 = ImageFont.truetype(FB, 54)
    for txt, f, y, c in (("NIGHT SHIFT", f1, 700, (210, 20, 20)), ("TALES", f1, 820, (210, 20, 20)),
                         ("A new horror story", f2, 1060, (230, 225, 220)), ("every night.", f2, 1140, (230, 225, 220))):
        tw = d.textlength(txt, font=f); d.text(((W - tw) / 2, y), txt, font=f, fill=c)
    rr(d, (290, 1330, 790, 1440), 55, (200, 16, 16))
    tw = d.textlength("FOLLOW", font=f3); d.text(((W - tw) / 2, 1355), "FOLLOW", font=f3, fill=(255, 255, 255))
    return np.array(im)

def end_card(u):
    fr = end_base().copy()
    if u < 0.5 or 1.6 < u < 1.75:
        for _ in range(7):
            y = int(rng.integers(600, 1300)); h = int(rng.integers(10, 60)); dx = int(rng.integers(-60, 60))
            fr[y:y + h] = np.roll(fr[y:y + h], dx, axis=1)
    if u < 0.3: fr = cv2.convertScaleAbs(fr, alpha=u / 0.3)
    return fr

DUR = 45.5
SCENES = [(0, 11.0), (11.0, 17.0), (17.0, 24.0), (24.0, 30.0), (30.0, 35.0), (35.0, 42.0), (42.0, DUR)]

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in sys.argv[2:]:
            cv2.imwrite(f"{OUT}/still_{ts}.jpg", cv2.cvtColor(render(float(ts)), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    else:
        lst = open(f"{OUT}/list.txt", "w")
        for i, (a, b) in enumerate(SCENES):
            tmp, fin = f"{OUT}/tmp_s{i}.mp4", f"{OUT}/s{i}.mp4"
            p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                  "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                                  "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
            n0, n1 = round(a * FPS), round(b * FPS)
            for n in range(n0, n1):
                p.stdin.write(render(n / FPS).tobytes())
            p.stdin.close(); p.wait()
            if p.returncode == 0: os.replace(tmp, fin)
            lst.write(f"file '{fin}'\n"); print("scene", i, "done", flush=True)
        lst.close()
