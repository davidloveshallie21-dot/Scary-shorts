"""Shared helpers for Night Shift Tales episodes (built on render.py / render2.py)."""
import os, json, math, subprocess, functools
os.environ["NOFIG"] = "1"
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import render as R
import render2 as V
from render import W, H, FPS, ease, lerp, cam, blend, shake

def set_timeline(path):
    V.TL = json.load(open(path)); V.CHUNKS = V.build_chunks(); V.chunk_img.cache_clear(); return V.TL

def finish(fr, t, caption=True):
    fr = ((fr.astype(np.uint16) * R.VIG16) >> 8).astype(np.uint8)
    g = R.GRAIN[int(t * 30) % 6]; fr = cv2.subtract(cv2.add(fr, g), 8)
    if caption: V.draw_caption(fr, t)
    return fr

def fade(fr, a): return cv2.convertScaleAbs(fr, alpha=max(0.0, min(1.0, a)))

def noise_tex(w, h, scale, seed):
    r = np.random.default_rng(seed)
    s = r.normal(0, 1, (h // scale + 2, w // scale + 2)).astype(np.float32)
    s = cv2.GaussianBlur(s, (0, 0), 1.5)
    s = cv2.resize(s, (w, h), interpolation=cv2.INTER_CUBIC)
    s = (s - s.min()) / (s.max() - s.min()); return s

FOG = (noise_tex(W * 2, H * 2, 90, 5) * 255).astype(np.uint8)
def fog(fr, t, amt=0.35, col=(150, 150, 150)):
    ox = int(t * 40) % W; oy = int(t * 15) % H
    f = FOG[oy:oy + H, ox:ox + W].astype(np.float32) / 255 * amt
    return blend(fr, np.full_like(fr, col), f)

def whip(fr, k=60):
    return cv2.blur(fr, (k, 1))

@functools.lru_cache(maxsize=4)
def end_base(lines):
    im = Image.new("RGB", (W, H), (4, 3, 4)); d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(R.FSB, 104); f2 = ImageFont.truetype(R.FB, 60); f3 = ImageFont.truetype(R.FB, 54)
    rows = [("NIGHT SHIFT", f1, 700, (210, 20, 20)), ("TALES", f1, 820, (210, 20, 20))]
    for i, ln in enumerate(lines): rows.append((ln, f2, 1060 + 80 * i, (230, 225, 220)))
    for txt, f, y, c in rows:
        tw = d.textlength(txt, font=f); d.text(((W - tw) / 2, y), txt, font=f, fill=c)
    d.rounded_rectangle((290, 1330, 790, 1440), 55, fill=(200, 16, 16))
    tw = d.textlength("FOLLOW", font=f3); d.text(((W - tw) / 2, 1355), "FOLLOW", font=f3, fill=(255, 255, 255))
    return np.array(im)

def end_card(u, lines):
    fr = end_base(tuple(lines)).copy(); r = np.random.default_rng(int(u * 30))
    if u < 0.5 or 1.6 < u < 1.75:
        for _ in range(7):
            y = int(r.integers(600, 1300)); h = int(r.integers(10, 60)); fr[y:y + h] = np.roll(fr[y:y + h], int(r.integers(-60, 60)), axis=1)
    return fade(fr, u / 0.3) if u < 0.3 else fr

def scare(base_face, t, t0, t1, tint=None):
    u = (t - t0) / (t1 - t0); rng = np.random.default_rng(int(t * 30))
    z = 1.0 + 0.25 * ease(u); sx, sy = shake(t, 22)
    Mz = cv2.getRotationMatrix2D((540 + sx, 930 + sy), 2 * math.sin(t * 50), z)
    fr = cv2.warpAffine(base_face, Mz, (W, H))
    if tint is not None: fr = cv2.multiply(fr, np.array(list(tint) + [0], np.float64))
    fr = V.aberrate(fr, int(10 + 14 * abs(math.sin(t * 31))))
    if u < 0.06: fr = cv2.add(fr, np.full_like(fr, 200))
    if int(t * 30) % 7 == 3: fr = fade(fr, 0.5)
    for _ in range(4):
        y = int(rng.integers(0, H - 60)); hh = int(rng.integers(8, 50)); fr[y:y + hh] = np.roll(fr[y:y + hh], int(rng.integers(-80, 80)), axis=1)
    return fr

def encode(render, scenes, workdir, out_mp4, audio_wav):
    lst = open(f"{workdir}/list.txt", "w")
    for i, (a, b) in enumerate(scenes):
        tmp, fin = f"{workdir}/tmp_{i}.mp4", f"{workdir}/s{i}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "14M",
                              "-bufsize", "28M", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for n in range(round(a * FPS), round(b * FPS)): p.stdin.write(render(n / FPS).tobytes())
        p.stdin.close(); p.wait()
        if p.returncode == 0: os.replace(tmp, fin)
        lst.write(f"file '{os.path.abspath(fin)}'\n"); print("scene", i, "done", flush=True)
    lst.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{workdir}/list.txt", "-c", "copy", f"{workdir}/silent.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{workdir}/silent.mp4", "-i", audio_wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{workdir}/final_tmp.mp4"], check=True)
    os.replace(f"{workdir}/final_tmp.mp4", out_mp4)

def stills(render, ts, prefix):
    ims = [cv2.resize(cv2.cvtColor(render(float(t)), cv2.COLOR_RGB2BGR), (360, 640)) for t in ts]
    while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
    rows = [np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]
    cv2.imwrite(f"{prefix}_contact.jpg", np.vstack(rows))
