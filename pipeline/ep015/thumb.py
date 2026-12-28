"""Vertical cover (1080x1920) for ep015 Facing the Road: the Husker's face against the window above, terrified June big below."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, ep15art as A

fr = K.cam(A.husker_glass(1.0), 700, 1050, 1250)[0]
fr = K.grade(fr, tint=(1.0, 0.96, 0.9)).copy()
spr = R.person(A.JUNE, "scared", "wide", "gasp", (0.0, -0.4), "worried")
X.put_actor(fr, spr, 560 - 500 * 1.35, 1500 - 400 * 1.35, 1.35, shadow=0.5)
fr = X.film(fr); fr = X.moody(fr, 0.5, 0.45, 0.18, 0.28)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.F_ANTON, 180)
for i, (s, col) in enumerate((("IT MOVED", (255, 255, 255)), ("CLOSER", (245, 190, 40)))):
    y = 40 + i * 200; w = d.textlength(s, font=f); x = (1080 - w) / 2
    shd = Image.new("L", im.size, 0); ImageDraw.Draw(shd).text((x + 8, y + 10), s, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), shd.filter(ImageFilter.GaussianBlur(8)))
    d.text((x, y), s, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
im.save("../../videos/ep015-facing-the-road-thumbnail.jpg", quality=90); print("ok")
