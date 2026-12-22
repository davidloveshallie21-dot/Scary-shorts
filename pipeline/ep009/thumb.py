"""Vertical cover (1080x1920) for ep009 The 14th Step: terrified Dev up front, the Stairwright's face lifting off a step behind him, 2 heavy words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, ep9art as A

fr = A.stairwright_face(1.0, 1.0)
fr = K.cam(fr, 540, 1050, 900)[0]                       # the face fills the upper middle
fr = K.grade(fr, tint=(1.0, 0.94, 0.84)).copy()
spr = R.person(A.DEV, "scared", "wide", "gasp", (0.0, -0.2), "worried")
X.put_actor(fr, spr, 540 - 500 * 1.15, 1330 - 400 * 1.15, 1.15, shadow=0.5)   # Dev big, bottom, the face looming over him
fr = X.film(fr); fr = X.moody(fr, 0.5, 0.45, 0.2, 0.3)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.F_ANTON, 200)
for i, (s, col) in enumerate((("DON'T", (255, 255, 255)), ("COUNT", (240, 36, 36)))):
    y = 70 + i * 230; w = d.textlength(s, font=f); x = (1080 - w) / 2
    shd = Image.new("L", im.size, 0); ImageDraw.Draw(shd).text((x + 8, y + 10), s, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), shd.filter(ImageFilter.GaussianBlur(8)))
    d.text((x, y), s, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
im.save("../../videos/ep009-the-14th-step-thumbnail.jpg", quality=90); print("ok")
