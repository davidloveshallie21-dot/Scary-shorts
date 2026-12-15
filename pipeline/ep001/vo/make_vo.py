import subprocess, json, wave, numpy as np
# (spoken text for the voice, caption text, pause after in seconds, voice speed)
LINES = [
    ("It was three twelve A M. My first month on the night desk, at the Halvern Hotel.", "3:12 AM. My first month on the night desk at the Halvern Hotel.", 0.5),
    ("Then the phone rang.", "Then the phone rang.", 0.35),
    ("Room four oh eight.", "Room 408.", 0.6),
    ("A woman was whispering.", "A woman was whispering.", 0.3),
    ("Please. Someone is standing at the foot of my bed.", "“Please. Someone is standing at the foot of my bed.”", 0.35),
    ("And it won't stop smiling.", "“And it won't stop smiling.”", 0.7),
    ("I sent security up right away.", "I sent security up right away.", 0.4),
    ("Two minutes later, he called me back.", "Two minutes later, he called me back.", 0.3),
    ("Room four oh eight is empty. It's been sealed since the fire in March.", "“Room 408 is empty. It's been sealed since the fire in March.”", 0.6),
    ("So who called me?", "So who called me?", 0.9),
    ("Then the phone rang again.", "Then the phone rang again.", 0.3),
    ("Room four oh eight.", "Room 408.", 0.6),
    ("This time, a man's voice.", "This time... a man's voice.", 0.4),
    ("She's not alone anymore.", "“She's not alone anymore.”", 0.5),
    ("Then the lights went out.", "Then the lights went out.", 2.2),
    ("Follow. If you want to know what was waiting in the dark.", "Follow if you want to know what was waiting in the dark.", 0.6),
]
SR = 48000
t = 0.6; out = []; chunks = []
VOICE = {4: "woman", 5: "woman", 8: "guard", 13: "man"}
PHONE = "highpass=f=320,lowpass=f=3200,acrusher=bits=10:mix=0.3,"
FX = {"narr": ("rms", "asetrate=16000*0.9,aresample=48000,atempo=0.93,highpass=f=80,lowpass=f=5000,equalizer=f=180:t=q:w=1:g=5,"),
      "woman": ("slt", "asetrate=16000*0.96,aresample=48000,atempo=0.9,tremolo=f=6:d=0.15," + PHONE),
      "guard": ("kal16", "asetrate=16000*0.94,aresample=48000,atempo=0.98," + PHONE),
      "man": ("awb", "asetrate=16000*0.7,aresample=48000,atempo=0.85,acrusher=bits=8:mix=0.25," + PHONE)}
for i, (say, cap, pause) in enumerate(LINES):
    f = f"line{i}.wav"
    open(f"line{i}.txt", "w").write(say)
    v, af = FX[VOICE.get(i, "narr")]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"flite=textfile=line{i}.txt:voice={v}",
                    "-af", af + "acompressor=threshold=0.1:ratio=4:makeup=2",
                    "-ac", "1", "-ar", str(SR), f], check=True)
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    nz = np.nonzero(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 200): nz[-1] + 800]
    if VOICE.get(i) == "woman":  # breathy whisper layer following the voice envelope
        from scipy.signal import butter, sosfilt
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
np.save("vo.npy", vo.astype(np.float32))
json.dump({"lines": out, "total": round(total, 3)}, open("timeline.json", "w"), indent=1)
print(json.dumps(out, indent=0)); print("total", total)
