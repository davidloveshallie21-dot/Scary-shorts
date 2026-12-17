"""Sound design toolkit: build a stereo bed, then duck it under narration."""
import numpy as np, wave
from scipy.signal import butter, sosfilt, oaconvolve
SR = 48000

class Mix:
    def __init__(self, dur, seed=1):
        self.N = int(SR * dur); self.t = (np.arange(self.N) / SR).astype(np.float32); self.L = np.zeros(self.N, np.float32); self.R = np.zeros(self.N, np.float32)
        self.rng = np.random.default_rng(seed); self.dur = dur
    def noise(self, n=None): return self.rng.standard_normal(n or self.N, dtype=np.float32)
    def bp(self, x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x).astype(np.float32)
    def lp(self, x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x).astype(np.float32)
    def env(self, a, b, att=0.05, rel=0.1):
        e = np.zeros(self.N, np.float32); i0, i1 = int(a * SR), min(self.N, int(b * SR)); seg = np.ones(max(1, i1 - i0))
        na, nr = min(len(seg), int(att * SR)), min(len(seg), int(rel * SR))
        if na: seg[:na] = np.linspace(0, 1, na)
        if nr: seg[-nr:] = np.minimum(seg[-nr:], np.linspace(1, 0, nr))
        e[i0:i0 + len(seg)] = seg; return e
    def add(self, x, g=1.0, pan=0.0):
        self.L += x * g * (1 - pan) ** 0.5 / 1.2; self.R += x * g * (1 + pan) ** 0.5 / 1.2
    def hit(self, s, x, g=1.0, pan=0.0):
        i = int(s * SR); n = min(len(x), self.N - i)
        if n > 0: self.L[i:i + n] += g * x[:n] * (1 - pan) ** 0.5; self.R[i:i + n] += g * x[:n] * (1 + pan) ** 0.5
    # --- building blocks
    def drone(self, base=49, g=0.55, gaps=()):
        t = self.t
        d = 0.22 * (np.sin(2*np.pi*base*t) + 0.8*np.sin(2*np.pi*base*1.055*t) + 0.3*np.sin(2*np.pi*base*2.01*t)) + 0.5*self.lp(self.noise(), 180)
        v = np.clip(t/3, 0, 1) * (0.7 + 0.3*np.sin(2*np.pi*0.11*t)) * np.clip(1 + (t - self.dur*0.5)/self.dur, 1, 1.5)
        for a, b, lvl in gaps: v *= np.where((t > a) & (t < b), lvl, 1.0)
        v *= np.clip((self.dur - t)/2, 0, 1); self.add(d*v, g)
    def ring(self, a, b, harsh=False, g=0.16, f=(440, 480)):
        t = self.t; tone = np.sin(2*np.pi*f[0]*t) + np.sin(2*np.pi*f[1]*t) + 0.4*np.sin(2*np.pi*f[0]*3*t)
        x = tone * (0.5 + 0.5*np.sign(np.sin(2*np.pi*22*t))) * self.env(a, b, 0.01, 0.08)
        self.add(np.tanh(3*x) if harsh else x, g, 0.1)
    def ticks(self, a, b, step=1.0, g=0.3):
        for s in np.arange(a, b, step): self.hit(s, self.bp(self.noise(900), 2000, 6000) * np.exp(-np.arange(900)/120), g)
    def steps(self, a, b, step=0.53, g=0.45):
        for s in np.arange(a, b, step):
            k = np.arange(6000)/SR; self.hit(s, g*(np.sin(2*np.pi*70*k)*np.exp(-k*35) + 0.3*self.lp(self.noise(6000), 900)*np.exp(-k*60)))
    def heartbeat(self, a, b, g=0.8):
        s = a
        while s < b:
            for off, gg in ((0, 0.9), (0.18, 0.6)):
                k = np.arange(9000)/SR; self.hit(s + off, g*gg*np.sin(2*np.pi*52*k)*np.exp(-k*18))
            s += max(0.5, 0.95 - 0.05*(s - a))
    def buzz(self, a, b, g=0.05):
        t = self.t; self.add(sum(np.sin(2*np.pi*120*k*t)/k for k in range(1, 6)) * self.env(a, b, 0.2, 0.05), g)
    def crackles(self, a, b, n=12, g=0.22):
        for s in self.rng.uniform(a, b, n): self.hit(s, g*self.noise(2400)*np.exp(-np.arange(2400)/400))
    def wind(self, a, b, g=0.3):
        t = self.t; x = self.bp(self.noise(), 200, 900) * (0.6 + 0.4*np.sin(2*np.pi*0.2*t + np.sin(2*np.pi*0.07*t)*3))
        self.add(x*self.env(a, b, 1.0, 1.0), g, -0.2)
    def creak(self, s, dur=1.2, g=0.4):
        n = int(dur*SR); k = np.arange(n)/SR; f = 180 + 120*np.sin(2*np.pi*0.7*k) + 40*self.rng.normal(0, 1, n).cumsum()/np.sqrt(n)
        x = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)) * (0.5 + 0.5*np.sin(2*np.pi*11*k))**2 * np.sin(np.pi*k/dur)
        self.hit(s, self.bp(x, 150, 2500), g)
    def ding(self, s, g=0.25):
        n = int(1.5*SR); k = np.arange(n)/SR; self.hit(s, g*(np.sin(2*np.pi*1318*k) + 0.5*np.sin(2*np.pi*2637*k))*np.exp(-k*3))
    def knock(self, s, count=3, gap=0.28, g=0.8):
        for i in range(count):
            n = 5000; k = np.arange(n)/SR; self.hit(s + i*gap, g*(np.sin(2*np.pi*160*k)*np.exp(-k*45) + 0.4*self.bp(self.noise(n), 800, 3000)*np.exp(-k*70)))
    def whoosh(self, s, dur=0.5, g=0.5):
        n = int(dur*SR); k = np.arange(n)/SR; self.hit(s, g*self.bp(self.noise(n), 300, 3000)*np.sin(np.pi*k/dur)**2)
    def thud(self, s, g=0.6, f=45):
        n = int(0.5*SR); k = np.arange(n)/SR; self.hit(s, g*(self.noise(n)*np.exp(-k*25) + np.sin(2*np.pi*f*k)*np.exp(-k*6)))
    def sting(self, a, b, g=0.4, freqs=(1180, 1251, 1663, 1777)):
        t = self.t; st = sum(np.sin(2*np.pi*f*t + 0.004*f*np.sin(2*np.pi*13*t)) for f in freqs)
        self.add(np.tanh(1.5*st/3) * self.env(a, b, 0.004, 0.3), g)
    def boom(self, s, g=1.0):
        t = self.t; k = np.clip(t - s, 0, None); self.add(np.sin(2*np.pi*(36 + 70*np.exp(-k*8))*k)*np.exp(-k*2)*(t >= s), g)
    def riser(self, a, b, g=0.14):
        t = self.t; r = np.sin(2*np.pi*(250 + 1100*np.clip((t - a)/(b - a), 0, 1))*t)
        self.add(r*self.env(a, b, b - a - 0.05, 0.02)*0.4 + self.bp(self.noise(), 2000, 9000)*self.env(a, b, b - a - 0.05, 0.02), g)
    def scream_burst(self, a, b, g=0.4):
        self.add(self.bp(self.noise(), 300, 9000)*self.env(a, b, 0.003, 0.25), g)
    def whisper_tex(self, a, b, g=0.3):
        t = self.t; syl = np.clip(np.sin(2*np.pi*3.1*t)*np.sin(2*np.pi*0.9*t + 1), 0, 1)**1.5
        self.add(self.bp(self.noise(), 1800, 7000)*syl*self.env(a, b, 0.3, 0.5), g, -0.4)
    # --- final mix
    def write(self, vo_path, out):
        N = self.N; vo = np.load(vo_path).astype(np.float32)[:N]; vo = np.pad(vo, (0, N - len(vo)))
        ir = self.rng.normal(0, 1, int(0.9*SR))*np.exp(-np.arange(int(0.9*SR))/SR*7); ir /= np.abs(ir).sum()/6
        vo = (vo + 0.07*oaconvolve(vo, ir)[:N]).astype(np.float32)
        ve = np.convolve(np.abs(vo), np.ones(4800)/4800, "same"); duck = 1 - 0.45*np.clip(ve*12, 0, 1)
        L, R = self.L*duck, self.R*duck; m = max(np.max(np.abs(L)), np.max(np.abs(R)))
        L /= m/0.5; R /= m/0.5; vo /= np.max(np.abs(vo))/0.75
        mx = np.stack([L + vo, R + vo], 1); mx = np.tanh(mx*1.1)/np.tanh(1.1); mx /= np.max(np.abs(mx))/0.92
        with wave.open(out, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mx*32767).astype(np.int16).tobytes())
