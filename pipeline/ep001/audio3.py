import numpy as np, wave, json
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; TL = json.load(open("vo/timeline.json")); DUR = TL["total"]; N = int(SR * DUR)
rng = np.random.default_rng(11); t = np.arange(N) / SR
L = np.zeros(N); R = np.zeros(N)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
def env(a, b, att=0.05, rel=0.1):
    e = np.zeros(N); i0, i1 = int(a * SR), min(N, int(b * SR)); seg = np.ones(i1 - i0)
    na, nr = int(att * SR), int(rel * SR); seg[:na] = np.linspace(0, 1, na); seg[-nr:] = np.linspace(1, 0, nr); e[i0:i1] = seg; return e
def add(x, pan=0.0, g=1.0):
    global L, R
    L += x * g * (1 - pan) ** 0.5 / 1.2; R += x * g * (1 + pan) ** 0.5 / 1.2
def hit(s, x, g=1.0):
    i = int(s * SR); n = min(len(x), N - i); L[i:i + n] += g * x[:n]; R[i:i + n] += g * x[:n]
FACE0, FACE1, OUT0 = 45.6, 46.75, 44.7
drone = 0.22 * (np.sin(2*np.pi*49*t) + 0.8*np.sin(2*np.pi*51.7*t) + 0.3*np.sin(2*np.pi*98.5*t)) + 0.5 * lp(rng.normal(0,1,N), 180)
dv = np.clip(t/3,0,1) * (0.7 + 0.3*np.sin(2*np.pi*0.11*t)) * np.clip(1 + (t-30)/14*0.6, 1, 1.6)
dv *= np.where((t > OUT0) & (t < FACE0), 0.03, 1.0) * np.where(t > FACE1, 0.4, 1.0) * np.clip((DUR - t)/2, 0, 1)
add(drone * dv, g=0.55)
for s in np.arange(0.5, 10.6, 1.0): hit(s, 0.3 * bp(rng.normal(0,1,900),2000,6000) * np.exp(-np.arange(900)/120))
def ring(a, b, harsh=False, g=0.16):
    tone = np.sin(2*np.pi*440*t) + np.sin(2*np.pi*480*t) + 0.4*np.sin(2*np.pi*1320*t)
    x = tone * (0.5 + 0.5*np.sign(np.sin(2*np.pi*22*t))) * env(a, b, 0.01, 0.08)
    if harsh: x = np.tanh(3*x)
    add(x, pan=0.1, g=g)
for a, b in [(7.0, 8.4), (10.15, 10.6)]: ring(a, b)
for a, b in [(32.1, 33.2), (34.0, 34.6), (36.0, 36.5)]: ring(a, b, True, 0.18)
# creature breath + low growl in bedroom, snap crack + stinger on "smiling"
add(bp(rng.normal(0,1,N),300,1500) * (0.5+0.5*np.sin(2*np.pi*0.45*t))**3 * env(11.0, 18.4, 1.0, 0.3), pan=-0.2, g=0.5)
k = np.arange(int(0.08*SR))/SR; hit(16.9, 0.9*rng.normal(0,1,len(k))*np.exp(-k*60))
st = sum(np.sin(2*np.pi*f*t + 0.004*f*np.sin(2*np.pi*13*t)) for f in (1180,1251,1663,1777)) * env(16.9, 18.3, 0.005, 0.6)
add(np.tanh(st/2), g=0.22)
buzz = sum(np.sin(2*np.pi*120*k2*t)/k2 for k2 in range(1,6))
for a, b, g in [(18.5,24.6,0.05),(24.6,32,0.03),(36.5,OUT0,0.08)]: add(buzz*env(a,b,0.2,0.05), g=g)
for s in np.arange(18.8, 24.6, 0.53):
    k = np.arange(6000)/SR; hit(s, 0.45*(np.sin(2*np.pi*70*k)*np.exp(-k*35) + 0.3*lp(rng.normal(0,1,6000),900)*np.exp(-k*60)))
s = 24.9
while s < 31.8:
    for off, g in ((0,0.9),(0.18,0.6)):
        k = np.arange(9000)/SR; hit(s+off, 0.8*g*np.sin(2*np.pi*52*k)*np.exp(-k*18))
    s += 0.95 - 0.05*(s-24.9)
add(lp(rng.normal(0,1,N),600)*(0.5+0.5*np.sin(2*np.pi*1.6*t))*env(29.6,31.6,0.3,0.4), g=0.5)
# approach: each jump = blackout crack + whoosh, getting louder
for i, jt in enumerate((37.2, 39.6, 41.6, 43.5)):
    n = int(0.5*SR); k = np.arange(n)/SR
    hit(jt-0.12, (0.4+0.25*i) * (rng.normal(0,1,n)*np.exp(-k*25) + np.sin(2*np.pi*(45+i*5)*k)*np.exp(-k*6)))
for s2 in rng.uniform(36.5, OUT0, 18): hit(s2, 0.22*rng.normal(0,1,2400)*np.exp(-np.arange(2400)/400))
rise = np.sin(2*np.pi*(250 + 1100*np.clip((t-41.5)/3.2,0,1))*t)
add(rise*env(41.5, OUT0, 3.0, 0.02)*0.4 + bp(rng.normal(0,1,N),2000,9000)*env(41.5, OUT0, 3.0, 0.02), g=0.14)
# face scare
sting = sum(np.sin(2*np.pi*f*t + 0.004*f*np.sin(2*np.pi*14*t)) for f in (1180,1251,1663,1777,2349,2490))
add(np.tanh(1.6*sting/3)*env(FACE0, FACE1, 0.003, 0.2), g=0.55)
bk = np.clip(t-FACE0,0,None); add(np.sin(2*np.pi*(36+70*np.exp(-bk*8))*bk)*np.exp(-bk*2)*(t>=FACE0), g=1.1)
add(bp(rng.normal(0,1,N),300,9000)*env(FACE0, FACE1, 0.003, 0.25), g=0.45)
for s2 in (47.0, 47.15, 47.3): hit(s2, 0.2*rng.normal(0,1,3000))
# narration: small room reverb, duck the bed under it
vo = np.load("vo/vo.npy").astype(np.float64)[:N]; vo = np.pad(vo, (0, N-len(vo)))
ir = rng.normal(0,1,int(0.9*SR))*np.exp(-np.arange(int(0.9*SR))/SR*7); ir /= np.abs(ir).sum()/6
vo = vo + 0.18*fftconvolve(vo, ir)[:N]
ve = np.convolve(np.abs(vo), np.ones(4800)/4800, "same"); duck = 1 - 0.45*np.clip(ve*12,0,1)
L *= duck; R *= duck
L /= np.max(np.abs(L))/0.5; R /= np.max(np.abs(R))/0.5
vo /= np.max(np.abs(vo))/0.75
L += vo; R += vo
mx = np.stack([L,R],1); mx = np.tanh(mx*1.1)/np.tanh(1.1); mx /= np.max(np.abs(mx))/0.92
with wave.open("audio3.wav","wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mx*32767).astype(np.int16).tobytes())
print("ok", DUR)
