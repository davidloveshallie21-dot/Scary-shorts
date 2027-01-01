"""YouTube thumbnail for long #5 (1280x720): Della terrified big on the left, the Bright Man's burning lens face + prism fingers on the right, 4 Anton words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonfx as X, realtoon as R, long5art as A
SW, SH = A.SW, A.SH
lay = (A.build_lantern("night", 7, lit=False) * 0.5).astype(np.uint8)
spr = A.bright_man(0.9, 1.0, 1.2)
X.put_actor(lay, spr, 1700 - 500 * 1.15, 700 - 320 * 1.15, 1.15, shadow=0)
lay = A.glow_at(lay, [(1700, 700)], 200, A.LIGHT, 0.5)
X.put_actor(lay, R.person(A.DELLA, "scared", "wide", "gasp", (0.9, -0.1), "worried"), 560 - 500 * 1.5, 560 - 400 * 1.5, 1.5, shadow=0.6)
fr = cv2.resize(lay, (1280, 720), interpolation=cv2.INTER_AREA)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.ANTON, 118)
s = "STAY IN THE DARK"; w = d.textlength(s, font=f); x = (1280 - w) / 2; y = 720 - 170
shd = Image.new("L", im.size, 0); ImageDraw.Draw(shd).text((x + 6, y + 8), s, font=f, fill=255)
im.paste((0, 0, 0), (0, 0), shd.filter(ImageFilter.GaussianBlur(6)))
d.text((x, y), s, font=f, fill=(255, 214, 60), stroke_width=6, stroke_fill=(0, 0, 0))
im.save("out/long5-thumbnail.jpg", quality=92); print("ok")
