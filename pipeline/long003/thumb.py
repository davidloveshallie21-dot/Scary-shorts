"""YouTube thumbnail for long #2 (1280x720): scared Maya + the Guest in the empty chair + 3 words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonfx as X, realtoon as R, long2art as A, toonkit as K

ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
SW, SH = A.SW, A.SH

bg = X.enrich_set(A.build_parlor()).astype(np.float32)
# dark room with a warm candle pool behind the chair
yy, xx = np.mgrid[0:SH, 0:SW]
pool = np.exp(-(((xx - 1650) / 700.0) ** 2 + ((yy - 700) / 600.0) ** 2))[..., None]
bg = bg * (0.16 + 0.7 * pool) * np.array([1.05, 0.95, 0.8])
lay = np.clip(bg, 0, 255).astype(np.uint8)

# the Guest seated in the chair (right), wearing a half-formed face
ch = A.chair_sprite("MAYA") if hasattr(A, "chair_sprite") else None
if ch is not None: X.put_actor(lay, ch, 1700 - ch[1].shape[1] * 0.55, 1350 - ch[1].shape[0] * 1.1, 1.1, shadow=0.6)
g = A.guest("slide", 1.0)
gs = 0.95; gx, gy = 1700 - 500 * gs, 60
X.put_actor(lay, g, gx, gy, gs, shadow=0.5)
A.wick_flames(lay, gx, gy, gs, 0.4)

# Maya, big, terrified, foreground left, looking back at it
spr = R.person(A.MAYA, "scared", "wide", "gasp", (0.9, 0.1), "worried")
X.put_actor(lay, spr, 600 - 500 * 1.5, 520 - 400 * 1.5, 1.5, shadow=0.6)
tab = A.table_sprite(); X.put_actor(lay, tab, 1200 - tab[1].shape[1] * 0.5, SH - tab[1].shape[0] * 0.9 + 60, 1.0, shadow=0.4)

fr = cv2.resize(lay, (1280, 720), interpolation=cv2.INTER_AREA)
fr = K.grade(fr, (1.0, 0.92, 0.85)) if fr.shape[:2] == (K.H, K.W) else fr
im = Image.fromarray(fr)

# 3-word hook, top right, heavy and readable on a phone
d = ImageDraw.Draw(im)
f = ImageFont.truetype(ANTON, 112)
lines = [("MY SEAT WAS SAVED", (240, 36, 36))]
y = 720 - 175
for s, col in lines:
    w = d.textlength(s, font=f); x = 1280 - 40 - w
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).text((x + 6, y + 8), s, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
    d.text((x, y), s, font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0))
    y += 160
im.save("/home/claude/long002-thumbnail.jpg", quality=92)
print("ok")
