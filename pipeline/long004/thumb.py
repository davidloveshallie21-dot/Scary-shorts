"""YouTube thumbnail for long #4 (1280x720): scared Lou big on the left, the Tenant's porcelain face jammed in the nailed wardrobe's gap on the right, 3 heavy words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonfx as X, realtoon as R, long4art as A
import toonkit as K
SW, SH = A.SW, A.SH
lay = (X.enrich_set(A.build_landing()) * 0.35).astype(np.uint8)
X.put_actor(lay, A.wardrobe("closed", nails=True), 1650 - 360 * 1.9, 2350 - 1460 * 1.9 + 320, 1.9, shadow=0)
gap = 170; cv2.rectangle(lay, (1650 - gap // 2, 0), (1650 + gap // 2, SH), (6, 5, 8), -1)
c = A.Canvas(SW, SH); A.face_plate(c, 1650, 560, 1.75, 0.7, -8, 0.5)
for s_ in (-1, 1): A.wire_hand(c, (1650 + s_ * gap * 0.4, 720), s_ * 80, 1.6, 0.3, 1.2)
r, m = c.done(); lay = K.blend(lay, r, m)
yy, xx = np.mgrid[0:SH, 0:SW]
pool = np.exp(-(((xx - 1650) / 600.0) ** 2 + ((yy - 600) / 500.0) ** 2))[..., None]
lay = np.clip(lay * (0.6 + 0.8 * pool), 0, 255).astype(np.uint8)
X.put_actor(lay, R.person(A.LOU, "scared", "wide", "gasp", (0.9, 0.0), "worried"), 560 - 500 * 1.5, 560 - 400 * 1.5, 1.5, shadow=0.6)
fr = cv2.resize(lay, (1280, 720), interpolation=cv2.INTER_AREA)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.ANTON, 112)
s = "DON'T MOVE IT"; w = d.textlength(s, font=f); x = (1280 - w) / 2; y = 720 - 165
sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).text((x + 6, y + 8), s, font=f, fill=255)
im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
d.text((x, y), s, font=f, fill=(240, 36, 36), stroke_width=6, stroke_fill=(0, 0, 0))
im.save("out/long4-thumbnail.jpg", quality=92); print("ok")
