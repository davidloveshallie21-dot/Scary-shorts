"""Vertical cover (1080x1920) for ep014 Under the Ice, Part 2: the Underice breaking the surface above, terrified Theo big below, 3 heavy words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, ep13art as A, ep14art as B

fr = K.cam(B.burst_frame(1.0), 700, 1150, 1250)[0]
fr = K.grade(fr, tint=(0.95, 0.98, 1.05)).copy()
X.put_actor(fr, A.theo_bust("scared", "wide", "gasp", (0.0, -0.5), "worried"), 540 - 500 * 1.0, 1600 - 400 * 1.0, 1.0, shadow=0.5)
fr = X.film(fr); fr = X.moody(fr, 0.5, 0.45, 0.15, 0.28); fr = X.bloom(fr)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.F_ANTON, 190)
for i, (s, col) in enumerate((("IT CAME", (255, 255, 255)), ("UP", (140, 210, 255)))):
    y = 40 + i * 210; w = d.textlength(s, font=f); x = (1080 - w) / 2
    shd = Image.new("L", im.size, 0); ImageDraw.Draw(shd).text((x + 8, y + 10), s, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), shd.filter(ImageFilter.GaussianBlur(8)))
    d.text((x, y), s, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
d.text((1040, 1880), "PART 2", font=ImageFont.truetype(A.F_ANTON, 80), fill=(255, 255, 255), anchor="rd", stroke_width=6, stroke_fill=(0, 0, 0))
im.save("../../videos/ep014-under-the-ice-part-2-thumbnail.jpg", quality=90); print("ok")
