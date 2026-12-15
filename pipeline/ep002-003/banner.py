import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BW, BH = 2560, 1440
rng = np.random.default_rng(66)

def noise(w, h, sc, seed):
    r = np.random.default_rng(seed); s = r.normal(0, 1, (h // sc + 2, w // sc + 2)).astype(np.float32)
    s = cv2.resize(cv2.GaussianBlur(s, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_CUBIC); return (s - s.min()) / (s.max() - s.min())

# background: near-black with red haze, fog, faint grain
yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
d = np.sqrt(((xx - BW / 2) / (BW * 0.45)) ** 2 + ((yy - BH / 2) / (BH * 0.55)) ** 2)
bg = np.zeros((BH, BW, 3), np.float32)
haze = np.clip(1 - d, 0, 1) ** 1.6
bg += haze[..., None] * np.array([70, 6, 10]) + 6
fog = noise(BW, BH, 120, 3); bg += (fog ** 2)[..., None] * np.array([28, 24, 26])
# tree-line / hotel silhouettes along the bottom
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
pts = [(0, BH)]
for x in range(0, BW + 30, 30): pts.append((x, 1180 - 90 * abs(math.sin(x * 0.004)) - 50 * abs(math.sin(x * 0.021)) - rng.uniform(0, 40)))
pts.append((BW, BH)); dr.polygon(pts, fill=(3, 2, 3))
dr.rectangle((2190, 940, 2390, 1300), fill=(3, 2, 3)); dr.polygon([(2170, 950), (2290, 850), (2410, 950)], fill=(3, 2, 3))
for wy in (990, 1080, 1170):
    for wx in (2220, 2280, 2340): dr.rectangle((wx, wy, wx + 28, wy + 44), fill=(60, 40, 20) if (wx + wy) % 3 else (150, 110, 50))
dr.rectangle((360, 900, 382, 1300), fill=(3, 2, 3)); dr.ellipse((330, 880, 412, 920), fill=(3, 2, 3))
base = np.array(im).astype(np.float32)

# title: big streaky dripping red letters
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", 188)
text = "SCARY SHORTS"
tmp = ImageDraw.Draw(Image.new("L", (1, 1))); bb = tmp.textbbox((0, 0), text, font=font)
tw, th = bb[2] - bb[0], bb[3] - bb[1]
mask = Image.new("L", (BW, BH), 0); md = ImageDraw.Draw(mask)
tx, ty = (BW - tw) // 2 - bb[0], 640 - bb[1] - th // 2
md.text((tx, ty), text, font=font, fill=255)
m = np.array(mask).astype(np.float32) / 255
# rough the edges
rough = noise(BW, BH, 6, 9); m = np.clip(m * (0.9 + 0.2 * rough) * 1.2 - 0.05, 0, 1)
# drips from the bottom edges of the letters
mi = (m > 0.5).astype(np.uint8); drip = np.zeros_like(m)
cols = np.where(mi.any(0))[0]
for x in cols[::7]:
    if rng.random() < 0.38:
        ys = np.where(mi[:, x])[0]; y0 = ys.max()
        ln = int(rng.choice([rng.uniform(20, 55), rng.uniform(55, 130)], p=[0.6, 0.4])); w_ = rng.uniform(4, 9)
        cv2.line(drip, (int(x), int(y0 - 5)), (int(x), int(y0 + ln)), 1.0, int(w_), cv2.LINE_AA)
        cv2.circle(drip, (int(x), int(y0 + ln)), int(w_ * 0.9), 1.0, -1, cv2.LINE_AA)
m = np.clip(m + drip, 0, 1)
m = cv2.GaussianBlur(m, (0, 0), 1.0)
# vertical streak texture inside the letters (wet, uneven paint)
streak = cv2.resize(rng.normal(0, 1, (1, BW // 4)).astype(np.float32), (BW, BH))
vgrad = np.linspace(0, 1, BH, dtype=np.float32)[:, None]
shade = np.clip(0.75 + 0.18 * streak + 0.2 * (noise(BW, BH, 25, 4) - 0.5) - 0.15 * (vgrad - 0.35), 0.45, 1.1)
red = np.stack([215 * shade, 14 * shade, 18 * shade], -1)
hl = np.clip(np.roll(m, 4, axis=0) - m, 0, 1)  # top-edge wet highlight
glow = cv2.GaussianBlur(m, (0, 0), 35)[..., None] * np.array([120, 0, 6])
shadow = cv2.GaussianBlur(np.roll(np.roll(m, 14, 0), 10, 1), (0, 0), 10)[..., None]
out = base * (1 - 0.75 * shadow) + glow
out = out * (1 - m[..., None]) + red * m[..., None]
out += hl[..., None] * np.array([90, 40, 40])
# tagline
pil = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(pil)
f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
tag = "A NEW HORROR STORY EVERY DAY"
spaced = " ".join(tag)
w2 = dr.textlength(spaced, font=f2)
dr.text(((BW - w2) / 2, 850), spaced, font=f2, fill=(225, 218, 210))
out = np.array(pil).astype(np.float32)
out += rng.normal(0, 5, out.shape)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save("/home/claude/Scary Shorts banner 2560x1440.png")
# safe-area check copy (1546x423 centered)
chk = np.clip(out, 0, 255).astype(np.uint8).copy()
cv2.rectangle(chk, ((BW - 1546) // 2, (BH - 423) // 2), ((BW + 1546) // 2, (BH + 423) // 2), (0, 255, 0), 4)
Image.fromarray(chk).resize((1280, 720)).save("/home/claude/eps/banner_check.jpg")
