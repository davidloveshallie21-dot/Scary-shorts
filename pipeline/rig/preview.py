"""~28 s preview of the rig animation on the long001 sets: walk cycle, head turns, smooth blinks, lip-sync, run, mimic walk.
run from pipeline/long001 (uses its sets + voice clips):  python3 ../rig/preview.py"""
import sys, os, math, numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.getcwd()); sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
import toonkit as K
from toonkit import W, H, ease, lerp
import long1art as A
import rig as R

INES, WALT, COPY = R.Rig(R.INES), R.Rig(R.WALT), R.Rig(R.INES_COPY)
SR = 48000
w57, _ = sf.read("long1vo/fx57.wav"); w58, _ = sf.read("long1vo/fx58.wav")
WALT_T0 = 12.6
walt_vo = np.concatenate([np.zeros(int(0.3 * SR)), w57, np.zeros(int(0.5 * SR)), w58])
ENV = R.lipsync_env(walt_vo)
DUR = 29.0

def mv(a, b, u): e = ease(u); return tuple(lerp(x, y, e) for x, y in zip(a, b))
def V(lay, c): return K.cam(lay, *c)[0]

def tunnel_bg(t, mode="n", fish=True):
    BG, FG = A.TUN[mode]; lay = BG.copy()
    if fish:
        for i, (k, c, Lf, y, sp) in enumerate([("fish", (230, 150, 50), 150, 260, 160), ("shark", (110, 120, 130), 520, 160, -110), ("fish", (220, 220, 80), 120, 420, 200),
                                               ("ray", (80, 100, 110), 380, 520, 90), ("fish", (60, 120, 220), 140, 330, -170), ("grouper", (120, 116, 100), 420, 600, -60)]):
            x = (t * sp + i * 537) % 3200 - 400 if sp > 0 else 2800 - ((t * -sp + i * 537) % 3200)
            A.put(lay, A.fish(k, c, Lf), x, y + 20 * math.sin(t + i), 1.0, 1.0, sp > 0)
    A.put(lay, FG, 0, 0); return lay

def render(t):
    if t < 7.0:   # walk through the tunnel, looking up at the fish
        u = t / 7.0; lay = tunnel_bg(t)
        x = lerp(500, 1800, u); lk = (0.6, -0.9) if 2.0 < t < 5.0 else (0.8, 0)
        INES.draw(lay, x, 1300, 0.95, t, "walk", 0.75, look=lk, arms="flash", prop="flashlight", tilt=-6 if 2.2 < t < 4.8 else 0, speed=0.9)
        fr = V(lay, (lerp(800, 1600, ease(u)), 700, 1900)); tint = (0.8, 0.9, 1.02)
    elif t < 12.6:  # medium: breathing, blinking, slow head turn over the shoulder, eyes widen
        u = (t - 7.0) / 5.6; lay = A.JELLY["n"].copy()
        for i, (x0, y0, x1, y1) in enumerate(A.JT):
            for j in range(5): A.put(lay, A.jelly(((220, 150, 230), (240, 170, 120), (150, 200, 250))[i], int(t * 2 + j) % 2), x0 + 60 + j * 70, y0 + 80 + ((j * 131 + t * 20) % 500), 0.75, 0.9)
        turn = lerp(0.5, -1.0, ease((u - 0.25) / 0.45)); eyes = "wide" if u > 0.7 else "open"; mouth = "gasp" if u > 0.8 else "closed"
        INES.draw(lay, 1200, 1500, 1.25, t, "idle", turn, look=(-1 if u > 0.5 else 0.3, 0), eyes=eyes, mouth=mouth, arms="down", arms_to="hands_up", arms_k=(u - 0.78) * 5)
        fr = V(lay, mv((1200, 650, 1400), (1200, 560, 1050), u)); tint = (0.8, 0.9, 1.02)
    elif t < 20.0:  # Walt talks on the phone: mouth follows his voice
        u = (t - 12.6) / 7.4; lay = A.HOME.copy()
        ts = t - WALT_T0
        WALT.draw(lay, 1000, 1620, 1.35, ts, "idle", 0.25, look=(0.6, 0), reach="ear", prop="phone", mouth="auto", speech=ENV, eyes="half" if 15 < t < 15.9 else "open")
        fr = V(lay, mv((1050, 650, 1500), (1000, 560, 1150), u)); tint = (0.95, 0.88, 0.8)
    elif t < 26.0:  # red tunnel: she runs, the copy follows, copying her walk
        u = (t - 20.0) / 6.0; lay = tunnel_bg(t, "r", False)
        cx = lerp(1700, 700, u)
        COPY.draw(lay, cx + 700, 1300, 0.95, t, "walk", -0.75, arms="down", mouth="grin", speed=1.2, alpha=0.95)
        INES.draw(lay, cx, 1300, 0.95, t, "run", -0.75, look=(1, 0) if u > 0.5 else (-1, 0), eyes="wide", mouth="gasp", speed=1.6)
        fr = V(lay, (lerp(1500, 1000, ease(u)), 700, 1900)); tint = (1.0, 0.85, 0.85)
        fr = K.grade(fr, tint=tint, red=0.35); return finish(fr, t)
    else:  # the copy turns to camera
        u = (t - 26.0) / 3.0; lay = tunnel_bg(t, "r", False)
        COPY.draw(lay, 1200, 1500, 1.25, t, "idle", lerp(-1.0, 0.0, ease(u * 2)), look=(0, 0), mouth="grin", eyes="open")
        fr = V(lay, mv((1200, 600, 1300), (1200, 520, 900), u)); fr = K.grade(fr, tint=(1.0, 0.85, 0.85), red=0.4)
        if u > 0.85: fr = K.fade(fr, (1 - u) / 0.15)
        return finish(fr, t)
    fr = K.grade(fr, tint=tint); return finish(fr, t)

LBL = None
def finish(fr, t):
    global LBL
    if LBL is None:
        from PIL import Image, ImageDraw, ImageFont
        im = Image.new("RGBA", (W, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(K.FONT_B, 34)
        d.rounded_rectangle((30, 16, 520, 70), 10, fill=(0, 0, 0, 150)); d.text((48, 24), "ANIMATION PREVIEW (new rig)", font=f, fill=(255, 255, 255, 255))
        a = np.array(im); LBL = (a[..., :3].copy(), a[..., 3].astype(np.float32) / 255)
    for a, b in ((6.9, 7.1), (12.5, 12.7), (19.9, 20.1), (25.9, 26.1)):
        if a <= t < b: fr = K.fade(fr, 0.4)
    fr = K.finish(fr, t); fr[0:80] = K.blend(fr[0:80], *LBL); return fr

def audio():
    from mix import Mix
    m = Mix(DUR, 3)
    m.drone(48, 0.35); m.add(m.bp(m.noise(), 400, 1800) * (np.clip(np.sin(2 * np.pi * 1.7 * m.t), 0, 1) ** 3) * m.env(0, 12.6, 1, 1), 0.06)
    m.steps(0.3, 7.0, 1 / 1.8, 0.35); m.steps(20.0, 26.0, 1 / 3.2, 0.45)
    wet = lambda a, b: [m.hit(s, 0.4 * m.bp(m.noise(5000), 300, 2500) * np.exp(-np.arange(5000) / 600)) for s in np.arange(a, b, 1 / 2.4)]
    wet(20.2, 26.0); m.heartbeat(20.0, 26.0, 0.5); m.sting(26.2, 28.5, 0.3)
    vo = np.zeros(int(DUR * SR), np.float32); i = int(WALT_T0 * SR); vo[i:i + len(walt_vo)] = walt_vo[:len(vo) - i]
    np.save("/tmp/claude-0/prev_vo.npy", vo); m.write("/tmp/claude-0/prev_vo.npy", "/tmp/claude-0/prev_audio.wav")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills": K.contact(render, sys.argv[2:], "/tmp/claude-0/s/prev.jpg")
    else:
        audio(); K.encode(render, [(0, 7), (7, 12.6), (12.6, 20), (20, 26), (26, DUR)], "/tmp/claude-0/prevwork", "/tmp/claude-0/rig-preview.mp4", "/tmp/claude-0/prev_audio.wav")
