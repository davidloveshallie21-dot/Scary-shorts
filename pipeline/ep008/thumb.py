"""Vertical cover (1080x1920) for ep008 Don't Knock Them Down: scared Kenji up front, the Cairn Keeper looming in the fog, 2 heavy words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, entities as E, ep8art as A

lay = A.build_trail("fog")
for (x, b, s, sd) in ((150, 1950, 0.95, 70), (1280, 1900, 0.9, 71)):
    X.put_actor(lay, E.trail_cairn(18, sd, 0.12), x - 350 * s, b - 1960 * s, s, shadow=0.3)
ks = 1.45   # the Keeper looms behind him, smile open
X.put_actor(lay, E.cairn_keeper(0.8, 1, "reach"), 900 - 500 * ks, 1250 + 1116 * ks - 2160 * ks + 0, ks, shadow=0)
fr = K.cam(lay, 700, 1400, 1350)[0]
fr = A.fog(fr, 3.0, 0.3)
# Kenji, big, terrified, lower left, eyes cutting back toward it
spr = R.person(A.KEN, "scared", "wide", "gasp", (0.9, -0.3), "worried")
X.put_actor(fr, spr, 360 - 500 * 1.25, 1260 - 400 * 1.25, 1.25, shadow=0.5)
fr = K.grade(fr, tint=(0.9, 0.94, 1.0)); fr = X.film(fr); fr = X.moody(fr, 0.55, 0.42, 0.2, 0.3)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.F_ANTON, 190)
for i, (s, col) in enumerate((("THEY'RE", (255, 255, 255)), ("COUNTING", (240, 36, 36)))):
    y = 120 + i * 220; w = d.textlength(s, font=f); x = (1080 - w) / 2
    shd = Image.new("L", im.size, 0); ImageDraw.Draw(shd).text((x + 8, y + 10), s, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), shd.filter(ImageFilter.GaussianBlur(8)))
    d.text((x, y), s, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
im.save("ep008-thumbnail.jpg", quality=92); print("ok")
