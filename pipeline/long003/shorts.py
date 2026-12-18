"""Two vertical teaser Shorts (1080x1920) cut from the long video: the landscape picture big in the middle over a blurred fill,
a hook line on top, and a 3 s 'full story on the channel' end card.  usage: python3 shorts.py long.mp4 outdir"""
import sys, json, subprocess, os
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1], sys.argv[2]
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
OFF = 4.0
LN = json.load(open("long3vo/timeline.json"))["lines"]
def L(i): return LN[i]["start"] + OFF
def E(i): return LN[i]["end"] + OFF
CUTS = {
    "short1-the-yard": ("HE WAS ONE WINDOW\nCLOSER EVERY DAY", [(L(0) - 0.2, E(6) + 0.8), (L(62) - 0.3, E(71) + 1.0)]),
    "short2-it-stood-up": ("IT SLID UNDER\nTHE BLANKET...", [(L(125) - 0.3, E(138) + 1.0)]),
}
def card(path):
    im = Image.new("RGB", (1080, 1920), (8, 6, 10)); d = ImageDraw.Draw(im)
    for y, s, size, col in ((640, "DREAD ARCHIVE", 110, (210, 20, 20)), (820, "FILE #003", 70, (226, 220, 214)), (950, "THE WINTER HOUSE", 96, (236, 230, 220)),
                            (1180, "Full story on the channel", 64, (200, 196, 190))):
        d.text((540, y), s, font=ImageFont.truetype(ANTON, size), fill=col, anchor="mm")
    im.save(path)
os.makedirs(OUT, exist_ok=True); card(f"{OUT}/card.png")
for name, (hook, segs) in CUTS.items():
    hk = f"{OUT}/{name}_hook.png"; im = Image.new("RGBA", (1080, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.multiline_text((540, 300), hook, font=ImageFont.truetype(ANTON, 104), fill=(240, 36, 36), anchor="mm", align="center", stroke_width=7, stroke_fill=(0, 0, 0), spacing=10); im.save(hk)
    ins, fc = [], ""
    for k, (a, b) in enumerate(segs):
        ins += ["-ss", f"{a:.2f}", "-to", f"{b:.2f}", "-i", SRC]
    ins += ["-loop", "1", "-t", "3", "-i", f"{OUT}/card.png", "-f", "lavfi", "-t", "3", "-i", "anullsrc=r=48000:cl=stereo", "-i", hk]
    n = len(segs)
    for k in range(n):
        fc += (f"[{k}:v]split[a{k}][b{k}];[a{k}]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:4,eq=brightness=-0.18[bg{k}];"
               f"[b{k}]scale=1080:-2[fg{k}];[bg{k}][fg{k}]overlay=0:(H-h)/2+80[m{k}];[m{k}][{n + 2}:v]overlay=0:120,setsar=1,fps=30[v{k}];")
    fc += f"[{n}:v]scale=1080:1920,setsar=1,fps=30,format=yuv420p[vc];"
    fc += "".join(f"[v{k}][{k}:a]" for k in range(n)) + f"[vc][{n + 1}:a]concat=n={n + 1}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                    "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"{OUT}/long003-{name}.mp4"], check=True)
    print(name, "ok")
