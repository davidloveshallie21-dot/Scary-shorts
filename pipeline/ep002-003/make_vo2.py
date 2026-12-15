"""usage: python3 make_vo2.py lines.json outdir  -> outdir/vo.npy, outdir/timeline.json
lines.json: [[say, caption, pause, voice], ...]  voice in narr|woman|guard|man|narrphone"""
import subprocess, json, wave, sys, os, numpy as np
from scipy.signal import butter, sosfilt
LINES = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
SR = 48000
PHONE = "highpass=f=320,lowpass=f=3200,acrusher=bits=10:mix=0.3,"
NARR = "asetrate=16000*0.9,aresample=48000,atempo=0.93,"
FX = {"narr": ("rms", NARR + "highpass=f=80,lowpass=f=5000,equalizer=f=180:t=q:w=1:g=5,"),
      "narrphone": ("rms", NARR + PHONE),
      "woman": ("slt", "asetrate=16000*0.96,aresample=48000,atempo=0.9,tremolo=f=6:d=0.15," + PHONE),
      "guard": ("kal16", "asetrate=16000*0.94,aresample=48000,atempo=0.98," + PHONE),
      "man": ("awb", "asetrate=16000*0.7,aresample=48000,atempo=0.85,acrusher=bits=8:mix=0.25," + PHONE),
      "manclose": ("awb", "asetrate=16000*0.68,aresample=48000,atempo=0.82,highpass=f=120,lowpass=f=4000,")}
t = 0.6; out = []; chunks = []
for i, (say, cap, pause, voice) in enumerate(LINES):
    f = f"{OUT}/line{i}.wav"; open(f"{OUT}/line{i}.txt", "w").write(say)
    v, af = FX[voice]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"flite=textfile={OUT}/line{i}.txt:voice={v}",
                    "-af", af + "acompressor=threshold=0.1:ratio=4:makeup=2", "-ac", "1", "-ar", str(SR), f], check=True)
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    nz = np.nonzero(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 200): nz[-1] + 800]
    if voice in ("woman", "manclose"):
        e = np.convolve(np.abs(a), np.ones(400) / 400, "same")
        nz2 = sosfilt(butter(2, [2000, 7000], "bandpass", fs=SR, output="sos"), np.random.default_rng(i).normal(0, 1, len(a)))
        a = 0.55 * a + 2.2 * e * nz2
    d = len(a) / SR
    out.append({"start": round(t, 3), "end": round(t + d, 3), "cap": cap})
    chunks.append((t, a)); t += d + pause
total = t + 0.4
vo = np.zeros(int(total * SR) + SR)
for s, a in chunks: i = int(s * SR); vo[i:i + len(a)] += a
vo /= np.max(np.abs(vo)) / 0.95
np.save(f"{OUT}/vo.npy", vo.astype(np.float32))
json.dump({"lines": out, "total": round(total, 3)}, open(f"{OUT}/timeline.json", "w"), indent=1)
for o in out: print(f'{o["start"]:6.2f}-{o["end"]:6.2f} {o["cap"]}')
print("total", round(total, 2))
