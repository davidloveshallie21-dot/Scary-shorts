"""Vertical cover (1080x1920) for ep012 Someone Drew Mine: the Gift-Giver in the door gap above, terrified Mateo big below, 2 heavy words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, ep12art as A

fr = A.giver_gap(1.0, 0.5)
fr = K.cam(fr, 540, 760, 1250)[0]
fr = K.grade(fr, tint=(0.92, 0.95, 1.06)).copy()
spr = A.mateo_fix(R.person(A.MATEO, "scared", "wide", "gasp", (0.0, -0.4), "worried"))
X.put_actor(fr, spr, 520 - 500 * 0.92, 1560 - 400 * 0.92, 0.92, shadow=0.5)
gb = A.scale_spr(A.gift_box(0.0), 0.55); A.paste_sprite(fr, gb, 600, 1480)
fr = X.film(fr); fr = X.moody(fr, 0.5, 0.45, 0.2, 0.3)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.F_ANTON, 190)
for i, (s, col) in enumerate((("ALREADY", (255, 255, 255)), ("HOME", (236, 40, 40)))):
    y = 50 + i * 215; w = d.textlength(s, font=f); x = (1080 - w) / 2
    shd = Image.new("L", im.size, 0); ImageDraw.Draw(shd).text((x + 8, y + 10), s, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), shd.filter(ImageFilter.GaussianBlur(8)))
    d.text((x, y), s, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
im.save("../../videos/ep012-secret-santa-thumbnail.jpg", quality=90); print("ok")
