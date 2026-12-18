"""YouTube thumbnail for long #3 (1280x720): scared Marcus big on the left, the Lodger leaning out of the Winter House on the right, 3 heavy words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonfx as X, realtoon as R, long3art as A

ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
SW, SH = A.SW, A.SH
bg = X.enrich_set(A.build_living(True)).astype(np.float32)
yy, xx = np.mgrid[0:SH, 0:SW]
pool = np.exp(-(((xx - 1650) / 750.0) ** 2 + ((yy - 620) / 600.0) ** 2))[..., None]
lay = np.clip(bg * (0.22 + 0.7 * pool) * np.array([1.0, 0.95, 0.9]), 0, 255).astype(np.uint8)
# the Winter House, big, window 23 open on the bedroom door
P = {i: v for i, v in {1: "yard", 2: "cat", 3: "rosie", 4: "fire", 7: "yard_l", 12: "hall_step", 20: "landing", 23: "bed_door"}.items()}
X.put_actor(lay, A.winter_house(set(P), P), 1380, 200, 0.62, shadow=0.6)
# the Lodger looming behind it, grinning
X.put_actor(lay, A.lodger("grin", 0.6, 0.2, "reach"), 2050 - 500 * 0.78, 40 - 330 * 0.78 + 260, 0.78, shadow=0.5)
# Marcus, big, terrified, foreground left
X.put_actor(lay, R.person(A.MARCUS, "scared", "wide", "gasp", (0.9, 0.0), "worried"), 560 - 500 * 1.5, 560 - 400 * 1.5, 1.5, shadow=0.6)
fr = cv2.resize(lay, (1280, 720), interpolation=cv2.INTER_AREA)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(ANTON, 104)
y = 720 - 160
for s, col in (("ONE WINDOW CLOSER", (240, 36, 36)),):
    w = d.textlength(s, font=f); x = (1280 - w) / 2
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).text((x + 6, y + 8), s, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
    d.text((x, y), s, font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0))
im.save("/home/claude/long003-thumbnail.jpg", quality=92)
print("ok")
