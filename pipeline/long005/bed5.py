"""Long #5 STAY OUT OF THE LIGHT: sound bed + effects (see sound_cues.md for every cue and why).
Bed palette (new vs the last 3 videos: musical saw + hearth, harmonium + birds, reed organ + rain): slow sea SURF against the point, a thin
wind in exterior/tower stretches, a low E drone, and a sparse plucked ZITHER in E minor (Karplus-Strong) in quiet stretches only.
build() adds the bed (it is normalised to mix.BED_PEAK and ducked under the voice by Mix.write); hits() adds every effect AFTER the
write so effects keep their level."""
import numpy as np, soundfile as sf
from mix import scare_sound, SR

def build(m, G):
    L, E, DUR, END0 = G["L"], G["E"], G["DUR"], G["END0"]
    m.surf(0.0, END0, 0.28, seed=12)                                   # the sea is always there on Skerrow
    m.wind(L(32), L(54), 0.10)                                         # ferry + the point by day
    m.wind(L(181), L(214), 0.08)                                       # inside the tower: wind in the lantern panes
    m.drone(41.2, 0.22, gaps=((G["TITLE"][0], G["TITLE"][1], 0.2), (G["SC_BIG"] - 1.5, G["SC_BIG"] + 3, 0.15), (G["SC_DELLA"] - 0.5, G["SC_DARK"] + 4, 0.15)))   # low E
    # zither only in the quiet, reflective stretches (never across a scare)
    for a, b, sd, low in ((G["TITLE"][1], L(32), 3, 1.0), (L(54), L(66), 5, 1.0), (L(79), L(85), 7, 0.94), (L(151), L(162), 9, 0.9), (L(218), L(235), 11, 0.89)):
        m.zither(a, b, 0.16, seed=sd, low=low)

def hits(path, G):
    L, E = G["L"], G["E"]
    y, sr = sf.read(path, dtype="float32")
    def put(t0, kind, g, seed=1, pan=0.0):
        x = scare_sound(kind, np.random.default_rng(seed)).astype(np.float32); x = x / (np.abs(x).max() + 1e-6) * g
        i = int(t0 * sr); n = min(len(x), len(y) - i)
        if n > 0: y[i:i + n, 0] += x[:n] * (1 - pan); y[i:i + n, 1] += x[:n] * (1 + pan)
    def heart(a, b, g=0.35):
        t = a; j = 0
        while t < b:
            for o, gg in ((0, 1.0), (0.22, 0.7)):
                n = int(0.18 * sr); k = np.arange(n) / sr; x = (np.sin(2 * np.pi * (48 + j % 3) * k) * np.exp(-k * 22)).astype(np.float32) * g * gg
                i = int((t + o) * sr); m = min(n, len(y) - i); y[i:i + m, 0] += x[:m]; y[i:i + m, 1] += x[:m]
            t += max(0.55, 0.95 - j * 0.04); j += 1
    def buzz(t0, g=0.22):
        for o in (0.0, 0.25):
            n = int(0.16 * sr); k = np.arange(n) / sr; rr = np.random.default_rng(int(t0 * 10))
            from scipy.signal import butter, sosfilt
            x = sosfilt(butter(2, [140, 260], "bandpass", fs=sr, output="sos"), rr.standard_normal(n)).astype(np.float32) * np.sin(np.pi * k / 0.16) * g * 3
            i = int((t0 + o) * sr); m = min(n, len(y) - i); y[i:i + m, 0] += x[:m]; y[i:i + m, 1] += x[:m]
    # hook: the beam passing over the village and Pete
    put(L(1) + 1.2, "beam_pass", 0.22, 1); put(L(4) + 0.3, "beam_pass", 0.26, 2)
    # sunset: face in the lens
    heart(SC := G["SC_LENS"] - 3.2, G["SC_LENS"], 0.3)
    put(G["SC_LENS"] - 0.03, "prism_shriek", 0.85, 3)
    # 11:52: the clockwork starts, the light comes on, sweeps through the cottage
    put(L(88) + 0.2, "lens_grind", 0.55, 4)
    put(G["SC_ON"] - 0.05, "beam_pass", 0.4, 5)
    put(L(90) + 0.1, "beam_pass", 0.3, 6); put(L(94) + 1.6, "beam_pass", 0.28, 7); put(L(95) + 0.7, "beam_pass", 0.3, 8)
    # Vane kept on the path
    heart(G["SC_VANE"] - 3.0, G["SC_VANE"] - 0.1, 0.3)
    put(G["SC_VANE"], "shadow_sear", 0.9, 9)
    # phone buzzing under the table
    buzz(L(111) + 0.7); buzz(L(113) + 0.2, 0.16)
    # the harbor bell rung, then cut off mid-ring
    for j in range(int((L(122) - 0.4 - (L(120) + 0.6)) / 1.1)):
        put(L(120) + 0.6 + j * 1.1, "harbor_bell", 0.18, 20 + j, -0.4)
    put(L(121) + 0.4, "beam_pass", 0.22, 10)
    # fake-out: Vita's pickup
    put(G["SC_FAKE"] - 1.6, "truck_arrive", 0.6, 11)
    # the tapes
    put(L(135) + 0.6, "tape_click", 0.35, 12); put(L(144) + 0.2, "tape_click", 0.3, 13); put(L(148) + 0.8, "tape_click", 0.3, 14)
    # every light on the island comes on
    put(G["SC_SURGE"] - 0.02, "grid_surge", 0.75, 15)
    # Della bolts the hatch; Vita levers it
    put(E(176) - 1.4, "bolt_slide", 0.5, 16); put(E(180) - 1.0, "bolt_slide", 0.55, 17)
    heart(G["SC_SLIP"] - 2.0, G["SC_SLIP"] + 2.5, 0.28)          # Vita's arm in the light: silence + heartbeat, no hit
    # the curtains
    for j, o in enumerate((0.5, 1.7, 2.9)): put(L(193) + o, "canvas_slide", 0.3, 30 + j)
    put(L(202) + 0.1, "canvas_slide", 0.42, 34); put(L(206) + 0.4, "canvas_slide", 0.42, 35)
    # BIG scare: it breaks out of the lens at Miles
    heart(G["SC_BIG"] - 3.5, G["SC_BIG"] - 0.1, 0.34)
    put(G["SC_BIG"] - 0.02, "lens_burst", 0.95, 18)
    # Della steps into the light
    put(G["SC_DELLA"] - 1.9, "reverse_swell", 0.7, 19)
    put(L(212) + 2.0, "canvas_slide", 0.5, 36)                    # the last curtain, all the way round
    # final sting: the desk lamp
    put(G["SC_LAMP"] - 0.02, "lamp_click", 0.55, 40)
    yy = 0.9 * np.tanh(y / 0.9); yy *= 0.88 / np.abs(yy).max()
    sf.write(path, yy, sr, subtype="PCM_16")
