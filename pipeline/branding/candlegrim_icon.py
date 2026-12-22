"""Candlegrim profile picture (800x800, shown as a circle): a dripping candle with a grim face carved into the wax.
usage: python3 candlegrim_icon.py outdir"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
S, K = 800, 3                     # draw at 3x, downsample for smooth edges
Z = S * K
def P(pts): return [(x * K, y * K) for x, y in pts]

# background: dark ember-red radial glow behind the flame
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
r = np.sqrt((xx - 400) ** 2 + (yy - 250) ** 2) / 560
bg = np.stack([60 * (1 - r) + 10, 22 * (1 - r) + 7, 18 * (1 - r) + 9], -1).clip(0, 255)
im = Image.fromarray(bg.astype(np.uint8)).resize((Z, Z), Image.BICUBIC).convert("RGBA")
d = ImageDraw.Draw(im)

INK = (14, 10, 10)
WAX, WAX_S, WAX_H = (232, 220, 190), (186, 166, 136), (250, 242, 220)
# candle body with an uneven melted top
body = [(270, 800), (270, 360), (296, 338), (330, 352), (360, 330), (400, 346), (440, 326), (476, 350), (510, 334), (530, 360), (530, 800)]
d.polygon(P(body), fill=WAX, outline=INK, width=7 * K)
# shading: right side shadow, left highlight
d.polygon(P([(470, 352), (510, 334), (530, 360), (530, 800), (478, 800)]), fill=WAX_S)
d.polygon(P([(290, 380), (308, 372), (308, 800), (290, 800)]), fill=WAX_H)
# drips over the rim
for x, ln in ((300, 120), (362, 70), (452, 150), (512, 95)):
    d.rounded_rectangle(P([(x - 13, 335), (x + 13, 335 + ln)]), radius=13 * K, fill=WAX, outline=INK, width=6 * K)
    d.ellipse(P([(x - 15, 325 + ln), (x + 15, 352 + ln)]), fill=WAX, outline=INK, width=6 * K)
# re-draw the body outline over the drips
d.line(P(body + [body[0]]), fill=INK, width=7 * K, joint="curve")

# carved face: hollow slanted eyes, wax tears, a long jagged grin
for ex, flip in ((350, 1), (450, -1)):
    eye = [(ex - 40 * flip, 470), (ex + 30 * flip, 452), (ex + 36 * flip, 500), (ex - 30 * flip, 508)]
    d.polygon(P(eye), fill=(26, 12, 10), outline=INK, width=6 * K)
    d.ellipse(P([(ex - 9, 474), (ex + 9, 492)]), fill=(255, 200, 120))          # ember glint deep in the socket
for x, y0, ln in ((338, 512, 70), (462, 512, 110)):                                 # tears of wax
    d.rounded_rectangle(P([(x - 7, y0), (x + 7, y0 + ln)]), radius=7 * K, fill=WAX_S, outline=INK, width=4 * K)
grin = [(300, 590), (330, 604), (350, 590), (372, 610), (400, 594), (428, 612), (452, 592), (474, 606), (502, 588),
        (494, 640), (472, 630), (452, 652), (428, 634), (400, 656), (372, 636), (350, 654), (330, 634), (308, 646)]
d.polygon(P(grin), fill=(26, 12, 10), outline=INK, width=6 * K)

# wick + big flame
d.line(P([(400, 336), (402, 300)]), fill=INK, width=8 * K)
flame = [(400, 120), (436, 196), (448, 250), (432, 290), (400, 306), (368, 290), (352, 250), (364, 196)]
inner = [(402, 190), (420, 240), (414, 278), (400, 290), (386, 278), (380, 240)]

im = im.resize((S, S), Image.LANCZOS)
arr = np.array(im)[..., :3].astype(np.float32)
# flame glow (additive), drawn before the crisp flame
for (cx, cy, rx, ry, col) in ((400, 230, 300, 300, (150, 80, 20)), (400, 230, 110, 140, (200, 130, 50))):
    g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))[..., None]
    arr += g * np.array(col, np.float32)
# warm light falling on the top of the candle
g = np.exp(-(((xx - 400) / 220) ** 2 + ((yy - 380) / 140) ** 2))[..., None]
arr *= 1 + 0.25 * g
im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).resize((Z, Z), Image.BICUBIC)
d = ImageDraw.Draw(im)
d.polygon(P(flame), fill=(255, 168, 64), outline=(120, 50, 10), width=5 * K)
d.polygon(P(inner), fill=(255, 238, 190))
im = im.resize((S, S), Image.LANCZOS)

# thin blood-red rim so it pops in the circle crop
arr = np.array(im).astype(np.float32)
rr = np.sqrt((xx - 400) ** 2 + (yy - 400) ** 2)
ring = ((rr > 378) & (rr < 392))[..., None]
arr = np.where(ring, np.array([170, 24, 28], np.float32), arr)
n = np.random.default_rng(3).normal(0, 4, arr.shape[:2])[..., None]
im = Image.fromarray((arr + n).clip(0, 255).astype(np.uint8))
im.save(f"{OUT}/candlegrim-profile-picture.png")

# preview: circle crop big + tiny (how it looks next to a comment)
circ = rr < 400
pv = np.array(im).copy(); pv[~circ] = 255
big = Image.fromarray(pv).resize((400, 400), Image.LANCZOS); small = Image.fromarray(pv).resize((60, 60), Image.LANCZOS)
sheet = Image.new("RGB", (520, 400), (255, 255, 255)); sheet.paste(big, (0, 0)); sheet.paste(small, (440, 170))
sheet.save(f"{OUT}/profile-preview.jpg", quality=90)
print("ok")
