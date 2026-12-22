"""Vertical cover (1080x1920) for ep013 Under the Ice, Part 1: the Underice's face pressed up under the ice above, terrified Dess big below, 2-3 heavy words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, ep13art as A

lay = A.ice_view("dawn", A.underice(1.0, 0.0), (700, 1000), 1.0, 0.0, A.ice_top("dawn", hole=False), glow_all=0.1)
fr = K.cam(lay, 700, 1080, 1000)[0]
fr = K.grade(fr, tint=(0.95, 0.98, 1.04)).copy()
X.put_actor(fr, A.dess_bust("scared", "wide", "gasp", (0.0, -0.5), "worried"), 540 - 500 * 1.0, 1580 - 400 * 1.0, 1.0, shadow=0.5)
fr = X.film(fr); fr = X.moody(fr, 0.5, 0.45, 0.15, 0.28); fr = X.bloom(fr)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.F_ANTON, 180)
for i, (s, col) in enumerate((("DON'T", (255, 255, 255)), ("KNOCK BACK", (140, 210, 255)))):
    y = 50 + i * 200; ff = f if i == 0 else ImageFont.truetype(A.F_ANTON, 160); w = d.textlength(s, font=ff); x = (1080 - w) / 2
    shd = Image.new("L", im.size, 0); ImageDraw.Draw(shd).text((x + 8, y + 10), s, font=ff, fill=255)
    im.paste((0, 0, 0), (0, 0), shd.filter(ImageFilter.GaussianBlur(8)))
    d.text((x, y), s, font=ff, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
d.text((1040, 1880), "PART 1", font=ImageFont.truetype(A.F_ANTON, 80), fill=(255, 255, 255), anchor="rd", stroke_width=6, stroke_fill=(0, 0, 0))
im.save("../../videos/ep013-under-the-ice-part-1-thumbnail.jpg", quality=90); print("ok")
