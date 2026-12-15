"""Night Shift Tales ep.1 v3: creature, jump scare, narration-timed captions."""
import os, sys, json, math, functools, subprocess
os.environ["NOFIG"] = "1"
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render as R
from render import W, H, FPS, ease, lerp, cam, blend, shake

OUT = R.OUT
TL = json.load(open(f"{OUT}/vo/timeline.json"))
DUR = TL["total"]
rng = np.random.default_rng(21)

# ------------------------------------------------------------ creature sprites
def limb(d, pts, w0, w1, fill):
    n = len(pts) - 1
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        wa, wb = lerp(w0, w1, i / n), lerp(w0, w1, (i + 1) / n)
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        d.polygon([(a[0] + nx * wa, a[1] + ny * wa), (b[0] + nx * wb, b[1] + ny * wb),
                   (b[0] - nx * wb, b[1] - ny * wb), (a[0] - nx * wa, a[1] - ny * wa)], fill=fill)
        d.ellipse((b[0] - wb, b[1] - wb, b[0] + wb, b[1] + wb), fill=fill)

def hand(d, wx, wy, spread, length, fill, s):
    for k in range(5):
        ang = math.radians(90 + spread * (k - 2) / 2)
        j1 = (wx + math.cos(ang) * length * 0.5, wy + math.sin(ang) * length * 0.5)
        ang2 = ang + math.radians(12 * (k - 2))
        j2 = (j1[0] + math.cos(ang2) * length * 0.55, j1[1] + math.sin(ang2) * length * 0.55)
        limb(d, [(wx, wy), j1, j2], 5 * s, 2.2 * s, fill)

def build_body(S=2):
    w, h = 600 * S, 1800 * S
    rgb = Image.new("RGB", (w, h)); m = Image.new("L", (w, h))
    def both(fn):
        fn(ImageDraw.Draw(rgb), None); fn(ImageDraw.Draw(m), 255)
    SKIN, DRESS, LEG = (62, 60, 55), (14, 13, 16), (44, 42, 40)
    def draw(d, f):
        s = S
        limb(d, [(255 * s, 1150 * s), (245 * s, 1450 * s), (262 * s, 1760 * s)], 16 * s, 9 * s, f or LEG)
        limb(d, [(345 * s, 1150 * s), (360 * s, 1460 * s), (340 * s, 1760 * s)], 16 * s, 9 * s, f or LEG)
        limb(d, [(200 * s, 345 * s), (138 * s, 770 * s), (168 * s, 1200 * s)], 20 * s, 10 * s, f or SKIN)
        limb(d, [(405 * s, 330 * s), (478 * s, 720 * s), (446 * s, 1170 * s)], 20 * s, 10 * s, f or SKIN)
        hand(d, 168 * s, 1200 * s, 50, 200 * s, f or SKIN, s); hand(d, 446 * s, 1170 * s, 50, 210 * s, f or SKIN, s)
        hem = [(180, 1150)]
        for k, x in enumerate(range(180, 460, 22)): hem.append((x, 1180 + (70 if k % 2 else 0) + (k * 37 % 50)))
        hem.append((450, 1140))
        poly = [(195, 330), (300, 300), (410, 318), (440, 640), (415, 900), (460, 1150)] + hem[::-1] + [(150, 1150), (190, 880), (170, 620)]
        d.polygon([(x * s, y * s) for x, y in poly], fill=f or DRESS)
        limb(d, [(300 * s, 300 * s), (300 * s, 250 * s)], 22 * s, 20 * s, f or SKIN)  # neck
    both(draw)
    rgb = rgb.filter(ImageFilter.GaussianBlur(1.2)).resize((600, 1800), Image.LANCZOS)
    m = m.resize((600, 1800), Image.LANCZOS)
    return np.array(rgb), np.array(m).astype(np.float32) / 255

def build_head(S=2, big=False):
    w, h = 320 * S, 560 * S
    rgb = Image.new("RGB", (w, h)); m = Image.new("L", (w, h)); s = S
    d, dm = ImageDraw.Draw(rgb), ImageDraw.Draw(m)
    face = (150, 147, 135)
    for dd, f in ((d, face), (dm, 255)):
        dd.ellipse((95 * s, 50 * s, 225 * s, 240 * s), fill=f)
    # mouth: huge grin
    grin = [(98, 168), (130, 182), (160, 186), (190, 182), (226, 160), (214, 196), (180, 218), (140, 220), (108, 200)]
    d.polygon([(x * s, y * s) for x, y in grin], fill=(18, 4, 6))
    for x in range(106, 222, 7):
        d.line((x * s, (176 + 4 * math.sin(x)) * s, x * s, (186 + 3 * math.cos(x)) * s), fill=(210, 205, 180), width=2 * s)
        d.line((x * s, (204 + 3 * math.sin(x * 2)) * s, (x + 2) * s, (212 + 2 * math.cos(x)) * s), fill=(190, 185, 160), width=2 * s)
    # eyes: dark sockets + pinprick pupils
    for (ex, ey, r) in ((130, 128, 17), (190, 122, 20)):
        d.ellipse(((ex - r) * s, (ey - r * 0.8) * s, (ex + r) * s, (ey + r * 0.8) * s), fill=(6, 4, 4))
        d.ellipse(((ex - 3) * s, (ey - 3) * s, (ex + 3) * s, (ey + 3) * s), fill=(250, 245, 230))
    # hair: mass + strands draping over the face
    HAIR = (4, 4, 6)
    for dd, f in ((d, HAIR), (dm, 255)):
        dd.polygon([(x * s, y * s) for x, y in [(80, 120), (95, 40), (160, 22), (228, 42), (245, 130), (270, 540), (210, 470), (232, 160),
                                                  (214, 92), (160, 70), (112, 92), (95, 170), (112, 480), (50, 540)]], fill=f)
    r2 = np.random.default_rng(4)
    for _ in range(70):
        x0 = r2.uniform(100, 230); x1 = x0 + r2.uniform(-40, 40)
        top, bot = r2.uniform(60, 110), r2.uniform(250, 540)
        if 118 < x0 < 205 and r2.random() < 0.7: bot = r2.uniform(130, 175)  # strands over face, stop above grin
        pts = [(lerp(x0, x1, k / 6) + 4 * math.sin(k + x0), lerp(top, bot, k / 6)) for k in range(7)]
        for dd, f in ((d, HAIR), (dm, 255)): dd.line([(x * s, y * s) for x, y in pts], fill=f, width=int(r2.uniform(2, 5) * s))
    rgb = rgb.filter(ImageFilter.GaussianBlur(0.8)).resize((320, 560), Image.LANCZOS)
    m = m.resize((320, 560), Image.LANCZOS)
    return np.array(rgb), np.array(m).astype(np.float32) / 255

BODY = build_body(); HEAD = build_head()
NECK = (300, 262)       # neck top in body sprite
HEAD_PIVOT = (160, 230)  # chin in head sprite

def rim(rgb, m, col=(38, 48, 80), dx=-3):
    sh = np.roll(m, dx, axis=1); e = np.clip(m - sh, 0, 1)[..., None]
    return np.clip(rgb + e * np.array(col, np.float32), 0, 255).astype(np.uint8)

def creature(head_ang, scale, twitch=0.0):
    """compose body + rotated head; returns rgb, mask, anchor (feet center x, bottom y) in sprite coords"""
    cw, ch = 700, 1900
    rgb = np.zeros((ch, cw, 3), np.uint8); m = np.zeros((ch, cw), np.float32)
    ox, oy = 50, 100
    rgb[oy:oy + 1800, ox:ox + 600] = BODY[0]; m[oy:oy + 1800, ox:ox + 600] = BODY[1]
    hr, hm = HEAD
    M = cv2.getRotationMatrix2D(HEAD_PIVOT, head_ang + twitch, 1.0)
    M[0, 2] += ox + NECK[0] - HEAD_PIVOT[0]; M[1, 2] += oy + NECK[1] - HEAD_PIVOT[1]
    hr2 = cv2.warpAffine(hr, M, (cw, ch)); hm2 = cv2.warpAffine(hm, M, (cw, ch))
    rgb = blend(rgb, hr2, hm2); m = np.maximum(m, hm2)
    rgb = rim(rgb, m)
    if scale != 1.0:
        rgb = cv2.resize(rgb, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
        m = cv2.resize(m, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    return rgb, m, ((ox + 300) * scale, (oy + 1765) * scale)

def paste(dst, rgb, m, ax, ay, fx, fy, dim=1.0, clip_y=None):
    """place sprite so its anchor (ax,ay) lands at (fx,fy) in dst"""
    x0, y0 = int(round(fx - ax)), int(round(fy - ay)); h, w = m.shape
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if clip_y is not None: Y1 = min(Y1, clip_y)
    if X1 <= X0 or Y1 <= Y0: return dst
    sr = rgb[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; sm = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * dim
    if dim < 1: sr = (sr * 1).astype(np.uint8)
    dst[Y0:Y1, X0:X1] = blend(dst[Y0:Y1, X0:X1], sr, sm)
    return dst

# ------------------------------------------------------------ jump-scare face (full frame)
def build_face():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32)
    cx, cy, rx, ry = 540, 930, 430, 640
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    face = (d < 1).astype(np.float32)
    shade = np.clip(1.15 - d ** 1.4, 0, 1)
    blot = cv2.GaussianBlur(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 3)
    blot = cv2.resize(blot, (W, H))
    skin = np.array([168, 165, 150], np.float32)
    img += face[..., None] * np.clip(shade * 1.2, 0, 1)[..., None] * skin * (0.9 + 0.12 * blot[..., None])
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d2 = ImageDraw.Draw(pil)
    # veins / cracks
    for _ in range(26):
        x, y = rng.uniform(200, 880), rng.uniform(400, 1450); pts = [(x, y)]
        for _ in range(12): x += rng.normal(0, 14); y += rng.normal(0, 14); pts.append((x, y))
        d2.line(pts, fill=(90, 70, 80), width=2)
    # sockets
    for (ex, ey, rx2, ry2) in ((370, 760, 120, 95), (720, 735, 135, 110)):
        d2.ellipse((ex - rx2, ey - ry2, ex + rx2, ey + ry2), fill=(0, 0, 0))
    # grin
    grin = [(150, 1120), (300, 1200), (540, 1230), (780, 1195), (940, 1080), (900, 1260), (760, 1400), (540, 1450), (320, 1400), (190, 1260)]
    d2.polygon(grin, fill=(25, 0, 4))
    for x in range(200, 900, 26):
        top = 1170 + 0.00025 * (x - 540) ** 2 * -1 + 40
        d2.polygon([(x, top), (x + 20, top - 4), (x + 16, top + rng.uniform(40, 70)), (x + 4, top + rng.uniform(50, 80))], fill=(215, 205, 170))
        bot = 1380 - 0.0004 * (x - 540) ** 2
        d2.polygon([(x + 3, bot), (x + 19, bot + 3), (x + 15, bot - rng.uniform(35, 60)), (x + 6, bot - rng.uniform(40, 65))], fill=(195, 185, 150))
    # corner tears of the grin
    for sx, sy, k in ((150, 1120, -1), (940, 1080, 1)):
        d2.line([(sx, sy), (sx + k * 60, sy - 60), (sx + k * 90, sy - 140)], fill=(60, 0, 6), width=10)
    img = np.array(pil).astype(np.float32)
    img = cv2.GaussianBlur(img, (0, 0), 1.6)
    socket_blur = np.zeros((H, W), np.float32)
    for (ex, ey, rx2, ry2) in ((370, 760, 150, 125), (720, 735, 165, 140)):
        cv2.ellipse(socket_blur, (ex, ey), (rx2, ry2), 0, 0, 360, 1.0, -1)
    socket_blur = cv2.GaussianBlur(socket_blur, (0, 0), 30)
    img *= (1 - 0.85 * socket_blur[..., None])
    for (ex, ey) in ((378, 770), (712, 742)):
        cv2.circle(img, (ex, ey), 9, (255, 250, 235), -1, cv2.LINE_AA)
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d3 = ImageDraw.Draw(pil)
    r2 = np.random.default_rng(9)
    for _ in range(160):  # hair over edges and across the face
        x0 = r2.uniform(60, 1020); side = x0 < 300 or x0 > 780
        if not side and r2.random() < 0.93: continue
        pts = [(x0 + 30 * math.sin(k * 0.7 + x0) + k * r2.uniform(-6, 6), -50 + k * r2.uniform(110, 190)) for k in range(14)]
        d3.line(pts, fill=(3, 3, 5), width=int(r2.uniform(4, 14)))
    d3.ellipse((150, -350, 930, 470), fill=(3, 3, 5))
    return np.array(pil)

FACE = build_face()

def aberrate(fr, px):
    out = fr.copy(); out[..., 0] = np.roll(fr[..., 0], px, axis=1); out[..., 2] = np.roll(fr[..., 2], -px, axis=1); return out

# ------------------------------------------------------------ captions from narration timeline
CF = ImageFont.truetype(R.FB, 92)
def build_chunks():
    chunks = []
    for ln in TL["lines"]:
        words = ln["cap"].split(); wts = np.array([len(w) + 3 for w in words], np.float32)
        span = ln["end"] - ln["start"]; times = ln["start"] + np.concatenate([[0], np.cumsum(wts)[:-1]]) / wts.sum() * span
        groups, cur = [], []
        for i, w in enumerate(words):
            cur.append(i)
            if len(cur) >= 5 or (w[-1] in ".?!:,”" and len(cur) >= 2) or w.endswith("..."):
                groups.append(cur); cur = []
        if cur: groups.append(cur)
        for gi, g in enumerate(groups):
            end = times[groups[gi + 1][0]] if gi + 1 < len(groups) else ln["end"] + 0.25
            chunks.append({"words": [words[i].upper() for i in g], "times": [times[i] for i in g], "start": times[g[0]], "end": end})
    return chunks
CHUNKS = build_chunks()

@functools.lru_cache(maxsize=128)
def chunk_img(ci, cur):
    words = CHUNKS[ci]["words"]; tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    lines, line = [], []
    for k, w_ in enumerate(words):
        if line and tmp.textlength(" ".join(words[j] for j in line + [k]), font=CF) > 940: lines.append(line); line = []
        line.append(k)
    lines.append(line)
    img = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(img); lh = 112; y = (400 - lh * len(lines)) // 2
    sp = tmp.textlength(" ", font=CF)
    for line in lines:
        tw = tmp.textlength(" ".join(words[j] for j in line), font=CF); x = (W - tw) / 2
        for j in line:
            d.text((x, y), words[j], font=CF, fill=(255, 214, 0) if j == cur else (255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0))
            x += tmp.textlength(words[j], font=CF) + sp
        y += lh
    a = np.array(img); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255

def draw_caption(fr, t):
    for ci, c in enumerate(CHUNKS):
        if c["start"] <= t < c["end"]:
            cur = max(k for k, tt in enumerate(c["times"]) if tt <= t)
            rgb, m = chunk_img(ci, cur)
            y0 = 1300; fr[y0:y0 + 400] = blend(fr[y0:y0 + 400], rgb, m); return

# ------------------------------------------------------------ timeline
R.RINGS[:] = [(7.0, 8.4), (10.15, 10.6), (32.1, 33.2), (34.0, 34.6), (36.0, 36.5)]
T_LOB, T_PH, T_BED, T_HALL, T_DOOR, T_RED, T_APP, T_OUT, T_FACE, T_FACE_END, T_END = 0, 6.7, 10.6, 18.5, 24.6, 32.0, 36.5, 44.7, 45.6, 46.75, 47.0
JUMPS = [(37.2, 0.9), (39.6, 0.6), (41.6, 0.4), (43.5, 0.2)]  # (time it moves, depth s: 1 far .. 0 close)
def hall_pos(s):
    """feet position + height (layer coords) for depth s"""
    feet_y = lerp(2850, 1480, s ** 0.7); hgt = lerp(2300, 250, s ** 0.7)
    return 810, feet_y, hgt

def render(t):
    fr = None
    if t < T_PH:
        e = ease(t / T_PH); fr = R.lobby_frame(t, 1080, lerp(1920, 2000, e), lerp(2160, 1850, e), "idle")
    elif t < T_BED:
        e = ease((t - T_PH) / 2.6)
        fr = R.lobby_frame(t, lerp(1080, 1430, e), lerp(2000, 2330, e), lerp(1850, 960, e), "green" if t >= 7.0 else "idle")
    elif t < T_HALL:
        u = t - T_BED; snap = 16.9
        lay = R.BED.copy()
        ang = 14 + 1.5 * math.sin(u * 1.3)
        tw = 0.0
        if int(t * 30) % 37 == 0: tw = rng.uniform(-6, 6)
        if t >= snap: ang = -28 + 2 * math.sin(t * 40) * max(0, 1 - (t - snap) * 2)
        rgb, m, (ax, ay) = creature(ang, 0.62, tw)
        lay = paste(lay, rgb, m, ax, ay, 705, 2200, clip_y=2150)
        if t < snap:
            e = ease(u / (snap - T_BED)); cx, cy, vw = lerp(720, 710, e), lerp(1750, 1500, e), lerp(1620, 1000, e)
        else:
            e = ease((t - snap) / 0.5); cx, cy, vw = lerp(710, 650, e), lerp(1500, 1330, e), lerp(1000, 560, e)
            s_ = shake(t, 6); cx += s_[0]; cy += s_[1]
        fr, _ = cam(lay, cx, cy, vw)
        if snap <= t < snap + 0.12: fr = cv2.convertScaleAbs(fr, alpha=2.2)
    elif t < T_DOOR:
        e = (t - T_HALL) / (T_DOOR - T_HALL); bob = 6 * math.sin(t * 7.5); cy = lerp(1720, 1400, ease(e)) + bob; vw = lerp(1620, 980, e)
        base, _ = cam(R.HALL, 810, cy, vw); gl, _ = cam(R.HALLG, 810, cy, vw)
        f = R.flick(t, 0.25); fr = cv2.addWeighted(base, 0.55 + 0.45 * f, gl, f, 0)
    elif t < T_RED:
        e = ease((t - T_DOOR) / (T_RED - T_DOOR)); cx, cy, vw = 810, lerp(1700, 1950, e), lerp(1620, 1100, e)
        fr, M = cam(R.DOOR, cx, cy, vw)
        if 29.6 <= t < 31.6:
            k = M[0, 0]; gy0 = int(M[1, 2] + k * (R.GAP[1] - 2)); gy1 = int(M[1, 2] + k * (R.GAP[3] + 2))
            u = (t - 29.6) / 2.0; fx = lerp(R.GAP[0] - 150, R.GAP[2] + 150, ease(u))
            for off in (0, 140):
                xa = int(M[0, 2] + k * (fx - off)); cv2.ellipse(fr, (xa, (gy0 + gy1) // 2), (int(45 * k), int(16 * k)), 0, 0, 360, (8, 5, 3), -1)
        f = R.flick(t, 0.15, 5); fr = cv2.convertScaleAbs(fr, alpha=0.8 + 0.2 * f)
    elif t < T_APP:
        e = ease((t - T_RED) / (T_APP - T_RED)); fr = R.lobby_frame(t, 1430, 2330, lerp(900, 720, e), "red", red=0.6 + 0.4 * math.sin(t * 4) ** 2)
    elif t < T_OUT:
        cx, cy, vw = 810, 1450, lerp(1250, 1050, (t - T_APP) / (T_OUT - T_APP))
        f = R.flick(t, 0.45, 9)
        s = None
        for jt, js in JUMPS:
            if t >= jt: s = js
            if jt - 0.12 <= t < jt + 0.05: f = 0.0  # blackout while it moves
        base, M = cam(R.HALL, cx, cy, vw); gl, _ = cam(R.HALLG, cx, cy, vw)
        fr = cv2.addWeighted(base, 0.22 + 0.78 * f, gl, f, 0)
        if s is not None:
            x, fy, hgt = hall_pos(s); k = M[0, 0]
            sc = hgt * k / 1700.0
            ang = -20 + 4 * math.sin(t * 2) + (rng.uniform(-8, 8) if int(t * 30) % 11 == 0 else 0)
            rgb, m, (ax, ay) = creature(ang, sc)
            light = 0.25 + 0.75 * f
            rgb = (rgb * light).astype(np.uint8)
            fr = paste(fr, rgb, m, ax, ay, M[0, 2] + k * x, M[1, 2] + k * fy)
            if s <= 0.25:
                sx, sy = shake(t, 5); fr = np.roll(fr, int(sx), axis=1)
        if f == 0.0: fr = (fr * 0.06).astype(np.uint8)
    elif t < T_FACE:
        fr = np.zeros((H, W, 3), np.uint8)
    elif t < T_FACE_END:
        u = (t - T_FACE) / (T_FACE_END - T_FACE)
        z = 1.0 + 0.25 * ease(u); sx, sy = shake(t, 22)
        Mz = cv2.getRotationMatrix2D((540 + sx, 930 + sy), 2 * math.sin(t * 50), z)
        fr = cv2.warpAffine(FACE, Mz, (W, H))
        fr = aberrate(fr, int(10 + 14 * abs(math.sin(t * 31))))
        if u < 0.06: fr = cv2.add(fr, np.full_like(fr, 200))
        if int(t * 30) % 7 == 3: fr = cv2.convertScaleAbs(fr, alpha=0.5)
        for _ in range(4):
            y = int(rng.integers(0, H - 60)); hh = int(rng.integers(8, 50)); fr[y:y + hh] = np.roll(fr[y:y + hh], int(rng.integers(-80, 80)), axis=1)
    elif t < T_END:
        fr = np.zeros((H, W, 3), np.uint8)
    else:
        fr = R.end_card(t - T_END)
    for s0 in (T_BED, T_HALL, T_DOOR, T_RED, T_APP):
        if s0 <= t < s0 + 0.25: fr = cv2.convertScaleAbs(fr, alpha=(t - s0) / 0.25)
    if t < 0.4: fr = cv2.convertScaleAbs(fr, alpha=t / 0.4)
    fr = ((fr.astype(np.uint16) * R.VIG16) >> 8).astype(np.uint8)
    g = R.GRAIN[int(t * 30) % 6]; fr = cv2.subtract(cv2.add(fr, g), 8)
    if not (T_FACE <= t < T_FACE_END): draw_caption(fr, t)
    return fr

SCENES = [(0, T_BED), (T_BED, T_HALL), (T_HALL, T_DOOR), (T_DOOR, T_RED), (T_RED, T_APP), (T_APP, T_OUT), (T_OUT, T_END), (T_END, DUR)]

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in sys.argv[2:]:
            cv2.imwrite(f"{OUT}/v3_{ts}.jpg", cv2.cvtColor(render(float(ts)), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    else:
        lst = open(f"{OUT}/list3.txt", "w")
        for i, (a, b) in enumerate(SCENES):
            tmp, fin = f"{OUT}/tmp_v3_{i}.mp4", f"{OUT}/v3_s{i}.mp4"
            p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                  "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "14M",
                                  "-bufsize", "28M", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
            for n in range(round(a * FPS), round(b * FPS)):
                p.stdin.write(render(n / FPS).tobytes())
            p.stdin.close(); p.wait()
            if p.returncode == 0: os.replace(tmp, fin)
            lst.write(f"file '{fin}'\n"); print("scene", i, "done", flush=True)
        lst.close()
