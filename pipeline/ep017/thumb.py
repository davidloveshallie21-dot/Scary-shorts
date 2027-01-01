"""Vertical cover (1080x1920) for ep017 The Last Wash: the Mitter lunging above, terrified Teresa big below."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, ep17art as A

fr = K.cam(A.mitter_scare(1.0), 700, 1080, 1500)[0]
fr = K.grade(fr, tint=(0.96, 1.0, 1.06)).copy()
spr = R.person(A.TERESA, "scared", "wide", "gasp", (0.0, -0.4), "worried")
X.put_actor(fr, spr, 250 - 500 * 1.05, 1640 - 400 * 1.05, 1.05, shadow=0.5)
fr = X.film(fr); fr = X.moody(fr, 0.5, 0.5, 0.18, 0.28)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.F_ANTON, 170)
for i, (s, col) in enumerate((("DON'T SELL", (255, 255, 255)), ("ME, T", (120, 210, 255)))):
    y = 40 + i * 190; w = d.textlength(s, font=f); x = (1080 - w) / 2
    shd = Image.new("L", im.size, 0); ImageDraw.Draw(shd).text((x + 8, y + 10), s, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), shd.filter(ImageFilter.GaussianBlur(8)))
    d.text((x, y), s, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
im.save("../../videos/ep017-the-last-wash-thumbnail.jpg", quality=90); print("ok")
