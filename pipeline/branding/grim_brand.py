"""Banner (2560x1440) + profile picture (800x800) from the owner's 'Grim' peeker artwork.
usage: python3 -I grim_brand.py source.png outdir"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
src = Image.open(SRC).convert("RGB")
PANEL = (8, 125, 856, 1168)                     # the square painted scene inside the sheet (left part)
panel = src.crop(PANEL)                         # 848 x 1043
pw, ph = panel.size
BG = (11, 9, 9)

def feather(size, left=0, top=0, right=0, bottom=0):
    """alpha mask that fades to 0 over the given number of pixels on each side"""
    w, h = size; m = np.ones((h, w), np.float32)
    for n, sl in ((left, lambda k: (slice(None), k)), (right, lambda k: (slice(None), w - 1 - k)),
                  (top, lambda k: (k, slice(None))), (bottom, lambda k: (h - 1 - k, slice(None)))):
        for k in range(n): m[sl(k)] *= (k / n) ** 1.5
    return Image.fromarray((m * 255).astype(np.uint8))

# ---------------------------------------------------------------- profile picture (circle-safe)
# centre the circle on the eye + teeth + hand; drop the candle
cx, cy, r = 470 - PANEL[0], 560 - PANEL[1], 372
pp = panel.crop((cx - r, cy - r, cx + r, cy + r))
canvas = Image.new("RGB", pp.size, BG); canvas.paste(pp, (0, 0), feather(pp.size, top=40))   # head is cut at the panel top: soften it
pp = canvas.resize((800, 800), Image.LANCZOS)
pp.save(f"{OUT}/candlegrim-profile-picture.png")
yy, xx = np.mgrid[0:800, 0:800]; circ = (xx - 400) ** 2 + (yy - 400) ** 2 < 400 ** 2
pv = np.array(pp).copy(); pv[~circ] = 255
prev = Image.new("RGB", (540, 400), (255, 255, 255))
prev.paste(Image.fromarray(pv).resize((400, 400), Image.LANCZOS), (0, 0)); prev.paste(Image.fromarray(pv).resize((64, 64), Image.LANCZOS), (450, 168))
prev.save(f"{OUT}/profile-preview.jpg", quality=90)

# ---------------------------------------------------------------- banner 2560 x 1440, safe area 1546 x 423 centred
W, H = 2560, 1440
ban = Image.new("RGB", (W, H), BG)
# Grim peeking in on the right: crop face/hand/door, scale so the eye + teeth sit inside the safe band (y 508-931)
crop = panel.crop((190, 0, pw, ph)); s = 1.20
crop = crop.resize((int(crop.width * s), int(crop.height * s)), Image.LANCZOS)
eye_y = (400 - PANEL[1]) * s
x0, y0 = 1460, int(610 - eye_y)
ban.paste(crop, (x0, y0), feather(crop.size, left=260, top=200, bottom=120))
# the candle on the left, glowing beside the title
cand = panel.crop((20, 600, 205, ph)); cs = 1.15
cand = cand.resize((int(cand.width * cs), int(cand.height * cs)), Image.LANCZOS)
ban.paste(cand, (250, 1440 - cand.height - 40), feather(cand.size, left=60, top=120, right=80, bottom=40))
a = np.array(ban).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W]
for (gx, gy, rx, ry, col) in ((420, 980, 700, 520, (70, 40, 14)), (1900, 640, 700, 600, (20, 12, 8))):
    a += np.exp(-(((xx - gx) / rx) ** 2 + ((yy - gy) / ry) ** 2))[..., None] * np.array(col, np.float32)
v = 1 - 0.45 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2, 0, 1)
ban = Image.fromarray((a * v[..., None]).clip(0, 255).astype(np.uint8))

# title: CANDLE (bone white) GRIM (blood red) + tagline, inside the safe area left of Grim
d = ImageDraw.Draw(ban); f = ImageFont.truetype(ANTON, 200); fs = ImageFont.truetype(ANTON, 50)
t1, t2 = "CANDLE", "GRIM"; w1 = d.textlength(t1, font=f); w2 = d.textlength(t2, font=f)
tx = 1110 - (w1 + w2) / 2; ty = 560
sh = Image.new("L", ban.size, 0); ImageDraw.Draw(sh).text((tx + 10, ty + 14), t1 + t2, font=f, fill=255)
ban.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
d.text((tx, ty), t1, font=f, fill=(236, 228, 210), stroke_width=7, stroke_fill=(8, 6, 6))
d.text((tx + w1, ty), t2, font=f, fill=(196, 26, 30), stroke_width=7, stroke_fill=(8, 6, 6))
tag = "ANIMATED HORROR  ·  NEW SHORT DAILY  ·  FULL STORY FRIDAYS"
d.text((1110 - d.textlength(tag, font=fs) / 2, ty + 238), tag, font=fs, fill=(206, 194, 172), stroke_width=3, stroke_fill=(8, 6, 6))
ban.save(f"{OUT}/candlegrim-banner.png")
pv = np.array(ban).copy(); sx, sy = (W - 1546) // 2, (H - 423) // 2
pv[sy:sy + 4, sx:sx + 1546] = (0, 255, 0); pv[sy + 419:sy + 423, sx:sx + 1546] = (0, 255, 0)
pv[sy:sy + 423, sx:sx + 4] = (0, 255, 0); pv[sy:sy + 423, sx + 1542:sx + 1546] = (0, 255, 0)
Image.fromarray(pv).resize((1280, 720), Image.LANCZOS).save(f"{OUT}/banner-safe-area-preview.jpg", quality=88)
print("ok")
