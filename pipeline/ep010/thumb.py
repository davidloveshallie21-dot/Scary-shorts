"""Vertical cover (1080x1920) for ep010 The Last Walk-In: terrified Rosalind up front, the Tress looming behind her with its blades out, 3 heavy words."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import toonkit as K, toonfx as X, realtoon as R, ep10art as A

bg = cv2.GaussianBlur(K.cam(A.build_mirror_view(), 900, 1150, 1000)[0], (0, 0), 6)
fr = (bg * 0.7).astype(np.uint8)
t_rgb, t_a = A.tress(1.0, 1.0, 1.0, False, 0.0, 0)
X.put_actor(fr, (t_rgb, t_a), 540 - 600 * 0.8, 1760 - 1750 * 0.8, 0.8, shadow=0.0)   # the Tress fills the upper frame, blades raised
fr = A.drift(fr, 330, 380, 750, 900, 1.3, 30, 1.0)
fr = K.grade(fr, tint=(1.0, 0.92, 1.0)).copy()
spr = R.person(A.ROS, "scared", "wide", "gasp", (0.6, -0.2), "worried")
X.put_actor(fr, spr, 560 - 500 * 1.15, 1360 - 400 * 1.15, 1.15, shadow=0.5)              # Rosalind big at the bottom, the thing right behind her
fr = X.film(fr); fr = X.moody(fr, 0.5, 0.55, 0.15, 0.25)
im = Image.fromarray(fr); d = ImageDraw.Draw(im); f = ImageFont.truetype(A.F_ANTON, 150)
for i, (s, col) in enumerate((("DON'T", (255, 255, 255)), ("LOOK UP", (255, 70, 170)))):
    y = 30 + i * 170; w = d.textlength(s, font=f); x = (1080 - w) / 2
    shd = Image.new("L", im.size, 0); ImageDraw.Draw(shd).text((x + 8, y + 10), s, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), shd.filter(ImageFilter.GaussianBlur(8)))
    d.text((x, y), s, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
im.save("../../videos/ep010-last-walk-in-thumbnail.jpg", quality=90); print("ok")
