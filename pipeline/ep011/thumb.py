"""Vertical cover (1080x1920) for ep011 Floor Four and a Half: the Attendant's painted smile jammed in the elevator doors above, terrified Arjun big below, 2 heavy words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, ep11art as A

fr = A.attendant_scare(1.0)
fr = K.cam(fr, 540, 1120, 1000)[0]
fr = K.grade(fr, tint=(1.0, 0.93, 0.84)).copy()
spr = A.backpack(A.puffy(R.person(A.ARJUN, "scared", "wide", "gasp", (0.0, -0.4), "worried")))
X.put_actor(fr, spr, 540 - 500 * 1.0, 1560 - 400 * 1.0, 1.0, shadow=0.5)
fr = X.film(fr); fr = X.moody(fr, 0.5, 0.45, 0.2, 0.3)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.F_ANTON, 190)
for i, (s, col) in enumerate((("GOING", (255, 255, 255)), ("DOWN?", (240, 36, 36)))):
    y = 60 + i * 215; w = d.textlength(s, font=f); x = (1080 - w) / 2
    shd = Image.new("L", im.size, 0); ImageDraw.Draw(shd).text((x + 8, y + 10), s, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), shd.filter(ImageFilter.GaussianBlur(8)))
    d.text((x, y), s, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
im.save("../../videos/ep011-floor-four-and-a-half-thumbnail.jpg", quality=90); print("ok")
