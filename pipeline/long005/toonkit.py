"""Night Shift Tales cartoon toolkit: semi-realistic 2D look (thin ink lines, flat color + cel shade, muted night grade),
RGBA character sprites with expressions, camera moves, subtitle-box captions timed to narration."""
import math, json, functools, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1920, 1080, 30  # LANDSCAPE (long-form)
INK = (30, 24, 30); LW = 3; S = 2
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def shade(c, k): return tuple(int(v * k) for v in c)

def chaikin(pts, it=2, closed=True):
    p = [tuple(map(float, q)) for q in pts]
    for _ in range(it):
        out = []; n = len(p); rng = range(n) if closed else range(n - 1)
        if not closed: out.append(p[0])
        for i in rng:
            a, b = p[i], p[(i + 1) % n]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        if not closed: out.append(p[-1])
        p = out
    return p

class Toon:
    """Draw at 2x with ink outlines. sprite=True also records an alpha mask."""
    def __init__(self, w, h, bg=(0, 0, 0), sprite=False):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w * S, h * S), bg); self.d = ImageDraw.Draw(self.im)
        self.mask = Image.new("L", (w * S, h * S), 0) if sprite else None; self.md = ImageDraw.Draw(self.mask) if sprite else None
        self.glow = Image.new("RGB", (w * S, h * S)); self.g = ImageDraw.Draw(self.glow)
    def _p(self, pts): return [(x * S, y * S) for x, y in pts]
    def _b(self, b): return tuple(v * S for v in b)
    def _both(self, fn, *a, fill=None, outline=None, width=0, **k):
        fn(self.d)(*a, fill=fill, outline=outline, width=width, **k)
        if self.md is not None: fn(self.md)(*a, fill=255 if fill is not None else None, outline=255 if outline is not None else None, width=width, **k)
    smooth = False  # set True on character sprites: rounded organic outlines instead of polygons
    def poly(self, pts, fill, ow=LW, ink=INK):
        if self.smooth and len(pts) >= 4: pts = chaikin(pts, 2)
        self._both(lambda d: d.polygon, self._p(pts), fill=fill, outline=ink if ow else None, width=ow * S if ow else 0)
    def ell(self, b, fill, ow=LW, ink=INK):
        self._both(lambda d: d.ellipse, self._b(b), fill=fill, outline=ink if ow else None, width=ow * S if ow else 0)
    def rect(self, b, fill, ow=LW, r=0, ink=INK):
        if r: self._both(lambda d: d.rounded_rectangle, self._b(b), r * S, fill=fill, outline=ink if ow else None, width=ow * S if ow else 0)
        else: self._both(lambda d: d.rectangle, self._b(b), fill=fill, outline=ink if ow else None, width=ow * S if ow else 0)
    def line(self, pts, col=INK, w=LW):
        if self.smooth and len(pts) >= 3: pts = chaikin(pts, 2, closed=False)
        self.d.line(self._p(pts), fill=col, width=w * S, joint="curve")
        if self.md is not None: self.md.line(self._p(pts), fill=255, width=w * S, joint="curve")
    def arc(self, b, a0, a1, col=INK, w=LW):
        self.d.arc(self._b(b), a0, a1, fill=col, width=w * S)
        if self.md is not None: self.md.arc(self._b(b), a0, a1, fill=255, width=w * S)
    def lit(self, kind, args, col):
        getattr(self.g, kind)(self._p(args) if kind == "polygon" else self._b(args), fill=col)
    def text(self, xy, s, size, fill, font=FONT_B, ow=0, anchor="la"):
        f = ImageFont.truetype(font, size * S); self.d.text((xy[0] * S, xy[1] * S), s, font=f, fill=fill, stroke_width=ow * S, stroke_fill=INK, anchor=anchor)
    def vgrad(self, top, bot, y0=0, y1=None):
        y1 = y1 or self.h
        for y in range(y0 * S, y1 * S, 6):
            k = (y - y0 * S) / max(1, (y1 - y0) * S); self.d.rectangle((0, y, self.w * S, y + 6), fill=tuple(int(a + (b - a) * k) for a, b in zip(top, bot)))
    def done(self, glow_k=60):
        a = np.array(self.im.resize((self.w, self.h), Image.LANCZOS))
        g = np.array(self.glow.resize((self.w // 4, self.h // 4), Image.BILINEAR))
        g = cv2.resize(cv2.GaussianBlur(g, (0, 0), glow_k / 4), (self.w, self.h)); a = cv2.add(a, g)
        if self.mask is None: return a
        m = np.array(self.mask.resize((self.w, self.h), Image.LANCZOS)).astype(np.float32) / 255
        return a, m

# ---------------------------------------------------------------- compositing / camera / grade
def cam(layer, cx, cy, vw, out=(W, H)):
    k = out[0] / vw; vh = vw * out[1] / out[0]
    M = np.float32([[k, 0, -k * (cx - vw / 2)], [0, k, -k * (cy - vh / 2)]])
    return cv2.warpAffine(layer, M, out, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), M

def blend(base, fg, m):
    m3 = m[..., None]; return (base.astype(np.float32) * (1 - m3) + fg.astype(np.float32) * m3).astype(np.uint8)

def paste(dst, rgb, m, x, y, scale=1.0, rot=0.0, alpha=1.0):
    """place sprite with its top-left at (x, y) after scaling; rotation is about the sprite center"""
    h, w = m.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
    M[0, 2] += x + w * scale / 2 - w / 2; M[1, 2] += y + h * scale / 2 - h / 2
    rgb2 = cv2.warpAffine(rgb, M, (dst.shape[1], dst.shape[0])); m2 = cv2.warpAffine(m, M, (dst.shape[1], dst.shape[0]))
    return blend(dst, rgb2, m2 * alpha)

def shake(t, amp, seed=0): return amp * math.sin(t * 91 + seed) * math.cos(t * 37), amp * math.sin(t * 73 + 1 + seed)

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.1 - 0.8 * (((XX - W / 2) / (W * 0.7)) ** 2 + ((YY - H * 0.5) / (H * 0.75)) ** 2), 0.3, 1)[..., None]
def grade(fr, tint=(0.82, 0.76, 0.92), red=0.0):
    t = np.array(tint, np.float32)
    if red: t = t * np.array([1 + 0.3 * red, 1 - 0.45 * red, 1 - 0.45 * red])
    out = fr.astype(np.float32) * t * VIG
    if red: out[..., 0] += 25 * red
    return np.clip(out, 0, 255).astype(np.uint8)

def fade(fr, a): return cv2.convertScaleAbs(fr, alpha=max(0.0, min(1.0, a)))

# ---------------------------------------------------------------- subtitle captions (reference style: sentence box)
SUBF = ImageFont.truetype(FONT, 44)
def build_subs(tl_path, max_chars=46, offset=0.0):
    tl = json.load(open(tl_path)); subs = []
    for ln in tl["lines"]:
        words = ln["cap"].split(); pages, cur = [], []
        for w in words:
            if len(" ".join(cur + [w])) > max_chars * 2 and cur: pages.append(cur); cur = []
            cur.append(w)
        if cur: pages.append(cur)
        tot = sum(len(" ".join(p)) for p in pages); t0 = ln["start"]; span = ln["end"] - ln["start"]
        for p in pages:
            d = span * len(" ".join(p)) / tot
            lines, cl = [], []
            for w in p:
                if len(" ".join(cl + [w])) > max_chars and cl: lines.append(" ".join(cl)); cl = []
                cl.append(w)
            lines.append(" ".join(cl)); subs.append((t0 + offset, t0 + offset + d + 0.15, tuple(lines))); t0 += d
    return tl, subs

@functools.lru_cache(maxsize=64)
def sub_img(lines):
    img = Image.new("RGBA", (W, 20 + 64 * len(lines)), (0, 0, 0, 0)); d = ImageDraw.Draw(img); y = 10
    for ln in lines:
        w = d.textlength(ln, font=SUBF); x = (W - w) / 2
        d.rounded_rectangle((x - 16, y - 6, x + w + 16, y + 56), 8, fill=(0, 0, 0, 165)); d.text((x, y), ln, font=SUBF, fill=(246, 246, 246)); y += 64
    a = np.array(img); return a[..., :3].copy(), a[..., 3].astype(np.float32) / 255

def draw_subs(fr, t, subs, bottom=1046):
    for a, b, lines in subs:
        if a <= t < b:
            rgb, m = sub_img(lines); y0 = bottom - m.shape[0]; fr[y0:bottom] = blend(fr[y0:bottom], rgb, m); return fr
    return fr

GRAIN = [np.random.default_rng(i).integers(0, 7, (H, W, 1), dtype=np.uint8).repeat(3, 2) for i in range(4)]   # (long004) lighter grain, changes every 3 frames (smaller file)
def finish(fr, t, subs=None):
    fr = cv2.subtract(cv2.add(fr, GRAIN[int(t * 10) % 4]), 3)
    if subs: fr = draw_subs(fr, t, subs)
    return fr

# ---------------------------------------------------------------- the night clerk (recurring protagonist)
SKIN, SKIN_D = (226, 196, 172), (190, 156, 134)
HAIR, HAIR_D = (96, 62, 40), (66, 42, 28)
CW, CH = 760, 1300  # sprite box; head center at (380, 420)
@functools.lru_cache(maxsize=32)
def clerk(pose="idle", eyes="open", mouth="closed", look=(0, 0)):
    """pose: idle | phone ; eyes: open | wide | half | closed ; mouth: closed | open | gasp ; look: pupil offset (-1..1)"""
    t = Toon(CW, CH, sprite=True); cx, cy = 380, 420
    X = lambda x: cx + x; Y = lambda y: cy + y; pt = lambda pts: [(X(x), Y(y)) for x, y in pts]
    t.poly(pt([(-260, 330), (260, 330), (330, 900), (-330, 900)]), (44, 52, 78))
    t.poly(pt([(-90, 300), (0, 420), (90, 300), (70, 900), (-70, 900)]), (70, 96, 130))
    t.poly(pt([(-110, 300), (-20, 470), (-150, 560), (-200, 330)]), (52, 62, 92)); t.poly(pt([(110, 300), (20, 470), (150, 560), (200, 330)]), (40, 48, 72))
    t.rect((X(-185), Y(600), X(-95), Y(632)), (210, 200, 170), 2); t.text((X(-178), Y(603)), "STAFF", 18, (40, 40, 50))
    t.poly(pt([(-62, 170), (62, 170), (75, 330), (0, 380), (-75, 330)]), SKIN_D)
    head = pt([(-150, -150), (-160, 0), (-140, 110), (-95, 200), (-40, 245), (40, 245), (95, 200), (140, 110), (160, 0), (150, -150), (90, -230), (0, -250), (-90, -230)])
    t.poly(head, SKIN); t.poly(pt([(70, -200), (150, -150), (160, 0), (140, 110), (95, 200), (40, 245), (80, 120), (110, -20)]), SKIN_D, 0); t.poly(head, None)
    for k in (-1, 1): t.ell((X(k * 160 - 28), Y(-40), X(k * 160 + 28), Y(70)), SKIN if k < 0 else SKIN_D)
    t.poly(pt([(-165, -60), (-185, -170), (-150, -270), (-70, -330), (20, -345), (110, -320), (180, -250), (195, -140), (168, -50), (150, -150), (100, -215), (30, -200), (-40, -220), (-110, -190), (-150, -130)]), HAIR)
    for (x, y, r) in ((-150, -250, 45), (-80, -310, 50), (10, -330, 52), (95, -305, 48), (160, -240, 42), (-175, -170, 35), (185, -160, 34)):
        t.ell((X(x - r), Y(y - r), X(x + r), Y(y + r)), HAIR)
    t.poly(pt([(-140, -190), (-90, -290), (0, -310), (100, -280), (150, -200), (100, -230), (20, -250), (-60, -240)]), HAIR, 0)
    for k in range(6): t.arc((X(-150 + k * 50), Y(-300), X(-100 + k * 50), Y(-250)), 180, 330, HAIR_D, 3)
    worried = eyes in ("wide",)
    by = -112 if worried else -100
    t.line(pt([(-120, by + 15), (-80, by), (-35, by + (5 if worried else 10))]), HAIR_D, 7); t.line(pt([(35, by + (5 if worried else 10)), (80, by), (120, by + 15)]), HAIR_D, 7)
    for ex in (-78, 78):
        if eyes == "closed":
            t.arc((X(ex - 48), Y(-60), X(ex + 48), Y(-10)), 20, 160, INK, 5); continue
        top = -75 if eyes != "half" else -50
        if eyes == "wide": top = -85
        t.ell((X(ex - 48), Y(top), X(ex + 48), Y(-5)), (244, 240, 232))
        pr = 8 if eyes == "wide" else 11; px, py = ex + look[0] * 22, (top - 5) / 2 - 2 + look[1] * 14
        t.ell((X(px - pr), Y(py - pr), X(px + pr), Y(py + pr)), (40, 30, 30), 0)
        if eyes == "half": t.poly(pt([(ex - 50, top - 2), (ex + 50, top - 2), (ex + 50, top + 12), (ex - 50, top + 12)]), SKIN, 0); t.line(pt([(ex - 48, top + 10), (ex + 48, top + 10)]), INK, 4)
        else: t.arc((X(ex - 50), Y(top - 7), X(ex + 50), Y(-10)), 200, 340, INK, 5)
    t.line(pt([(-8, -30), (-20, 60), (-5, 78), (22, 70)]), shade(SKIN_D, 0.8), 4)
    if mouth == "closed": t.line(pt([(-38, 140), (0, 136), (38, 140)]), (120, 60, 60), 5)
    elif mouth == "open":
        t.poly(pt([(-40, 130), (0, 122), (40, 130), (28, 152), (0, 158), (-28, 152)]), (110, 46, 52)); t.line(pt([(-30, 135), (30, 135)]), (240, 236, 230), 4)
    else: t.ell((X(-28), Y(118), X(28), Y(178)), (90, 36, 42))
    if pose == "phone":
        t.rect((X(150), Y(-120), X(240), Y(150)), (28, 28, 32), LW, 36)
        t.poly(pt([(130, 40), (230, 0), (290, 60), (280, 200), (190, 230), (140, 160)]), SKIN)
        for k in range(3): t.line(pt([(200, 30 + k * 45), (270, 40 + k * 45)]), shade(SKIN_D, 0.85), 3)
    return t.done()

# ---------------------------------------------------------------- the smiling woman (recurring ghost)
GW, GH = 700, 1500
@functools.lru_cache(maxsize=16)
def ghost(tilt_hair=0, grin=1.0):
    t = Toon(GW, GH, sprite=True); cx = 350
    PALE, PALE_D, GOWN, GOWN_D, HAIRC = (206, 210, 204), (164, 170, 166), (196, 196, 188), (150, 150, 146), (14, 12, 16)
    t.poly([(cx - 150, 1500), (cx - 130, 520), (cx - 90, 430), (cx + 90, 430), (cx + 130, 520), (cx + 160, 1500)], GOWN)
    t.poly([(cx + 20, 440), (cx + 90, 430), (cx + 130, 520), (cx + 160, 1500), (cx + 40, 1500)], GOWN_D, 0)
    t.poly([(cx - 150, 1500), (cx - 130, 520), (cx - 90, 430), (cx + 90, 430), (cx + 130, 520), (cx + 160, 1500)], None)
    for k in range(5): t.line([(cx - 110 + k * 55, 640), (cx - 120 + k * 60, 1490)], GOWN_D, 3)
    for side in (-1, 1):  # long arms, long fingers
        t.poly([(cx + side * 120, 470), (cx + side * 150, 470), (cx + side * 175, 1000), (cx + side * 150, 1005)], PALE)
        for f in range(4): t.line([(cx + side * 162, 1000), (cx + side * (150 + f * 12), 1130 + f * 6)], PALE_D, 6)
    t.poly([(cx - 30, 330), (cx + 30, 330), (cx + 34, 440), (cx - 34, 440)], PALE_D)
    t.ell((cx - 105, 110, cx + 105, 370), PALE)
    # face: black eyes, huge grin
    for ex in (-42, 42):
        t.ell((cx + ex - 26, 200, cx + ex + 26, 236), (8, 6, 8), 2); t.ell((cx + ex - 3, 214, cx + ex + 3, 220), (240, 240, 235), 0)
    gw = 72 * grin
    t.poly([(cx - gw, 282), (cx - gw * 0.5, 300), (cx, 306), (cx + gw * 0.5, 300), (cx + gw, 282), (cx + gw * 0.7, 318), (cx, 336), (cx - gw * 0.7, 318)], (70, 14, 22))
    for x in np.linspace(cx - gw * 0.85, cx + gw * 0.8, 9): t.line([(x, 296 + 0.004 * (x - cx) ** 2 * 0.3), (x + 3, 309)], (236, 232, 210), 4)
    # long wet hair draping
    t.poly([(cx - 120, 220), (cx - 110, 120), (cx - 40, 80), (cx + 50, 80), (cx + 115, 130), (cx + 125, 230), (cx + 150 + tilt_hair, 760), (cx + 70, 700), (cx + 90, 230), (cx + 50, 150), (cx - 50, 150), (cx - 85, 230), (cx - 70, 700), (cx - 150 + tilt_hair, 780)], HAIRC)
    for k in range(9): t.line([(cx - 115 + k * 4, 240 + k * 50), (cx - 140 + k * 2, 300 + k * 52)], (40, 36, 44), 2)
    return t.done()

# ---------------------------------------------------------------- end card + encode
def end_card(u, lines=("A new story every night.",)):
    im = Image.new("RGB", (W, H), (8, 6, 10)); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(FONT_SB, 120); f2 = ImageFont.truetype(FONT_B, 54); f3 = ImageFont.truetype(FONT_B, 50)
    rows = [("DREAD ARCHIVE", f1, 300, (210, 20, 20))] + [(l, f2, 500 + 74 * i, (232, 226, 220)) for i, l in enumerate(lines)]
    for txt, f, y, c in rows:
        w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=c)
    d.rounded_rectangle((W / 2 - 250, 760, W / 2 + 250, 860), 50, fill=(200, 16, 16)); w = d.textlength("SUBSCRIBE", font=f3); d.text(((W - w) / 2, 783), "SUBSCRIBE", font=f3, fill=(255, 255, 255))
    fr = np.array(im)
    return fade(fr, u / 0.4) if u < 0.4 else fr

def _enc_worker(render, items, workdir):
    for i, a, b in items:
        tmp, fin = f"{workdir}/tmp_{i}.mp4", os.path.abspath(f"{workdir}/s{i}.mp4")
        if os.path.exists(fin): print("scene", i, "cached", flush=True); continue
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-tune", "animation", "-crf", "23", "-maxrate", "1900k", "-bufsize", "3800k", "-pix_fmt", "yuv420p", "-threads", "1", tmp], stdin=subprocess.PIPE)
        for n in range(round(a * FPS), round(b * FPS)): p.stdin.write(render(n / FPS).tobytes())
        p.stdin.close(); p.wait(); os.replace(tmp, fin); print("scene", i, "done", flush=True)

def encode_par(render, scenes, workdir, out_mp4, audio_wav, jobs=2):
    """renders scene chunks in `jobs` forked processes (resumable: finished chunks are kept), then joins + muxes"""
    import multiprocessing as mp
    os.makedirs(workdir, exist_ok=True)
    items = [(i, a, b) for i, (a, b) in enumerate(scenes)]
    groups = [items[k::jobs] for k in range(jobs)]
    ps = [mp.get_context("fork").Process(target=_enc_worker, args=(render, g, workdir)) for g in groups]
    for p in ps: p.start()
    for p in ps: p.join()
    with open(f"{workdir}/list.txt", "w") as lst:
        for i, _, _ in items: lst.write(f"file '{os.path.abspath(f'{workdir}/s{i}.mp4')}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{workdir}/list.txt", "-c", "copy", f"{workdir}/silent.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{workdir}/silent.mp4", "-i", audio_wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", f"{workdir}/final.mp4"], check=True)
    os.replace(f"{workdir}/final.mp4", out_mp4)

def encode(render, scenes, workdir, out_mp4, audio_wav):
    os.makedirs(workdir, exist_ok=True); lst = open(f"{workdir}/list.txt", "w")
    for i, (a, b) in enumerate(scenes):
        tmp, fin = f"{workdir}/tmp_{i}.mp4", os.path.abspath(f"{workdir}/s{i}.mp4")
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-tune", "animation", "-crf", "18", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for n in range(round(a * FPS), round(b * FPS)): p.stdin.write(render(n / FPS).tobytes())
        p.stdin.close(); p.wait(); os.replace(tmp, fin); lst.write(f"file '{fin}'\n"); print("scene", i, "done", flush=True)
    lst.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{workdir}/list.txt", "-c", "copy", f"{workdir}/silent.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{workdir}/silent.mp4", "-i", audio_wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", f"{workdir}/final.mp4"], check=True)
    os.replace(f"{workdir}/final.mp4", out_mp4)

def contact(render, ts, path):
    ims = [cv2.resize(cv2.cvtColor(render(float(t)), cv2.COLOR_RGB2BGR), (480, 270)) for t in ts]
    while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(path, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]))
