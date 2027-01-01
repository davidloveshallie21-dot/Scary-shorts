"""Natural narration with Kokoro (neural TTS).
usage: python3 make_vo3.py lines.json outdir [match_timeline.json]
lines.json: [[spoken text, caption, pause, voice], ...]; voice: narr|narrphone|woman|guard|man|manclose
With match_timeline.json, each line is time-fitted to the old line's start/length so an existing video stays in sync.
Needs kokoro.onnx + voices.bin (github.com/thewh1teagle/kokoro-onnx releases, model-files-v1.0) next to this script."""
import sys, os, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
K = Kokoro(os.path.join(HERE, "kokoro.onnx"), os.path.join(HERE, "voices.bin"))
SR = 48000
PHONE = "highpass=f=300,lowpass=f=3400,acrusher=bits=11:mix=0.2,"
VOICES = {  # kokoro voice, speed, ffmpeg chain (before tempo fit)
    "narr": ("am_michael", 1.0, ""),
    "narrphone": ("am_michael", 1.0, PHONE),
    "woman": ("af_bella", 0.95, PHONE),
    "guard": ("bm_george", 1.0, PHONE),
    "man": ("am_fenrir", 0.95, "asetrate=24000*0.86,aresample=24000," + PHONE),
    "manclose": ("am_fenrir", 0.92, "asetrate=24000*0.85,aresample=24000,highpass=f=100,"),
    "ghost": ("af_bella", 0.9, "asetrate=24000*0.9,aresample=24000,highpass=f=150,"),
    # long004 (The Last Load)
    "lou": ("af_sarah", 0.97, "asetrate=24000*0.95,aresample=24000,"),
    "benny": ("am_liam", 1.02, ""),
    "wendell": ("am_onyx", 0.9, "asetrate=24000*0.95,aresample=24000,"),
    "kasia": ("af_nova", 1.0, ""),
    # long005 (Stay Out of the Light)
    "della": ("af_kore", 0.96, "asetrate=24000*0.96,aresample=24000,"),
    "vita": ("af_river", 1.02, ""),
    "vane": ("bm_lewis", 1.0, ""),
    "ezra": ("am_fenrir", 0.9, "asetrate=24000*0.88,aresample=24000,highpass=f=180,lowpass=f=4200,acrusher=bits=12:mix=0.15,"),
}
def ff(inp, out, chain):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", inp, "-af", chain.rstrip(",") or "anull", "-ac", "1", "-ar", str(SR), out], check=True)
def spoken(txt):
    import re
    txt = re.sub(r'\b([AP])\.? ?M\b\.?', lambda m: m.group(1) + 'M', txt)
    return txt
def trim(a):
    nz = np.nonzero(np.abs(a) > 0.01)[0]; return a[max(0, nz[0] - 200): nz[-1] + 1200]

LINES = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
MATCH = json.load(open(sys.argv[3]))["lines"] if len(sys.argv) > 3 else None
t = 0.6; out = []; chunks = []
for i, ln in enumerate(LINES):
    say, cap, pause, voice = ln[:4]
    kv, spd, chain = VOICES[voice]
    a, sr = K.create(spoken(say), voice=kv, speed=spd, lang="en-us")
    sf.write(f"{OUT}/raw{i}.wav", a, sr); ff(f"{OUT}/raw{i}.wav", f"{OUT}/fx{i}.wav", chain)
    a = trim(sf.read(f"{OUT}/fx{i}.wav")[0])
    if MATCH:
        tgt = MATCH[i]["end"] - MATCH[i]["start"]; r = len(a) / SR / tgt
        if r > 1.0:  # only speed up (never slow down), and only if the line would overrun its slot
            ff(f"{OUT}/fx{i}.wav", f"{OUT}/fit{i}.wav", f"atempo={min(r, 1.15):.4f}"); a = trim(sf.read(f"{OUT}/fit{i}.wav")[0])
        start = MATCH[i]["start"]
        nxt = MATCH[i + 1]["start"] - 0.08 if i + 1 < len(MATCH) else None
        if nxt and start + len(a) / SR > nxt:
            n = int((nxt - start) * SR); a = a[:n]; f = min(2400, n); a[-f:] *= np.linspace(1, 0, f)
    else:
        start = t
    if voice in ("woman", "manclose", "ghost"):
        e = np.convolve(np.abs(a), np.ones(400) / 400, "same")
        hiss = sosfilt(butter(2, [2000, 7000], "bandpass", fs=SR, output="sos"), np.random.default_rng(i).normal(0, 1, len(a)))
        a = 0.85 * a + 0.8 * e * hiss
    d = len(a) / SR
    out.append({"start": round(start, 3), "end": round(start + d, 3), "cap": cap}); chunks.append((start, a)); t = start + d + pause
total = (MATCH and json.load(open(sys.argv[3]))["total"]) or t + 0.4
vo = np.zeros(int(total * SR) + SR)
for s, a in chunks: i = int(s * SR); vo[i:i + len(a)] += a[: len(vo) - i]
vo /= np.max(np.abs(vo)) / 0.95
np.save(f"{OUT}/vo.npy", vo.astype(np.float32))
json.dump({"lines": out, "total": round(total, 3)}, open(f"{OUT}/timeline.json", "w"), indent=1)
for o in out: print(f'{o["start"]:6.2f}-{o["end"]:6.2f} {o["cap"]}')
