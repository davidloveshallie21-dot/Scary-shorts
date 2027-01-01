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

# ---------------------------------------------------------------- scare sound library (owner: don't reuse the same screech)
SCARES = ("violin_stab", "reverse_swell", "sub_drop", "metal_scrape", "choir", "static_burst", "bell_toll",
          "breath_rush", "piano_cluster", "wail", "creak_slam", "silence_click")

def _seg(dur): n = int(dur * SR); return n, np.arange(n) / SR

def scare_sound(kind, rng=None):
    """returns a mono numpy array (float) for one scare hit; the hit lands at 0.0 s unless noted (reverse_swell/breath_rush build UP to their end)"""
    r = rng or np.random.default_rng(7)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    if kind == "violin_stab":
        n, k = _seg(1.6); x = 0
        for f in (1244, 1318, 1760, 1864, 2489):
            ph = np.cumsum(2 * np.pi * f * (1 + 0.004 * np.sin(2 * np.pi * 6 * k)) / SR); x = x + (2 * ((ph / (2 * np.pi)) % 1) - 1)
        bow = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 14 * k))
        return np.tanh(1.4 * x / 5 * bow) * np.exp(-k * 1.6) * np.minimum(1, k * 200)
    if kind == "reverse_swell":
        n, k = _seg(2.2); x = bp(r.normal(0, 1, n), 1500, 9000) * 0.6 + 0.4 * np.sin(2 * np.pi * (200 + 400 * k) * k)
        return x * (k / k[-1]) ** 3 * (k < k[-1] - 0.01)
    if kind == "sub_drop":
        n, k = _seg(2.4); f = 30 + 110 * np.exp(-k * 3)
        return np.sin(np.cumsum(2 * np.pi * f / SR)) * np.exp(-k * 1.2) * 1.2 + 0.3 * bp(r.normal(0, 1, n), 40, 200) * np.exp(-k * 6)
    if kind == "metal_scrape":
        n, k = _seg(2.0); x = r.normal(0, 1, n) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * k) ** 2)
        y = sum(bp(x, f * 0.98, f * 1.02) for f in (523, 1307, 2210, 3530)) * 3
        return np.tanh(y) * np.minimum(1, k * 20) * np.exp(-k * 1.1)
    if kind == "choir":
        n, k = _seg(2.6); src = 0
        for f in (147, 156, 220, 233):
            ph = np.cumsum(2 * np.pi * f * (1 + 0.006 * np.sin(2 * np.pi * 5 * k + f)) / SR); src = src + (2 * ((ph / (2 * np.pi)) % 1) - 1)
        y = bp(src, 650, 1150) + 0.7 * bp(src, 1100, 1300) + 0.4 * bp(src, 2400, 2800)   # "ah" formants
        return y / 3 * np.minimum(1, k / 0.6) * np.exp(-np.maximum(0, k - 1.6) * 3)
    if kind == "static_burst":
        n, k = _seg(1.4); x = r.normal(0, 1, n)
        gate = (np.floor(k * 22) % 3 != 1).astype(float); crush = np.round(x * 4) / 4
        return crush * gate * np.exp(-k * 1.8) * 0.8 + 0.3 * np.sign(np.sin(2 * np.pi * 60 * k)) * np.exp(-k * 4)
    if kind == "bell_toll":
        n, k = _seg(4.0); f0 = 98
        return sum(a * np.sin(2 * np.pi * f0 * m * k) * np.exp(-k * d) for a, m, d in ((1, 1, 0.6), (0.6, 2.76, 0.9), (0.4, 5.4, 1.4), (0.3, 8.9, 2.0), (0.5, 0.5, 0.4))) / 2
    if kind == "breath_rush":
        n, k = _seg(1.8); x = bp(r.normal(0, 1, n), 800, 5000) * (k / k[-1]) ** 2
        return x * (1 + 0.5 * np.sin(2 * np.pi * 7 * k)) * (k < k[-1] - 0.02)
    if kind == "piano_cluster":
        n, k = _seg(3.0); x = 0
        for f in (55, 58.3, 61.7, 82.4, 87.3, 110, 116.5):
            x = x + sum(np.sin(2 * np.pi * f * h * k) / h for h in range(1, 7)) * np.exp(-k * (1.2 + f / 200))
        return np.tanh(x / 4 * 1.5) * np.minimum(1, k * 400)
    if kind == "wail":
        n, k = _seg(2.4); f = 620 + 260 * np.sin(np.pi * k / 2.4) + 12 * np.sin(2 * np.pi * 5.5 * k)
        return np.sin(np.cumsum(2 * np.pi * f / SR)) * np.sin(np.pi * k / 2.4) ** 1.5 * 0.7 + 0.15 * bp(r.normal(0, 1, n), 600, 2000) * np.sin(np.pi * k / 2.4)
    if kind == "creak_slam":
        n, k = _seg(2.2); f = 160 + 60 * np.sin(2 * np.pi * 0.8 * k)
        creak = bp(np.sign(np.sin(np.cumsum(2 * np.pi * f / SR))) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * k)) ** 2, 150, 2500) * (k < 1.2) * np.sin(np.pi * np.minimum(k, 1.2) / 1.2)
        slam = (r.normal(0, 1, n) * np.exp(-(k - 1.25).clip(0) * 25) + np.sin(2 * np.pi * 50 * k) * np.exp(-(k - 1.25).clip(0) * 6)) * (k >= 1.25)
        return creak * 0.6 + slam
    if kind == "silence_click":
        n, k = _seg(0.4); return np.sin(2 * np.pi * 2400 * k) * np.exp(-k * 120) * 0.5
    raise ValueError(kind)

def _scare(self, s, kind, g=0.6):
    """place a scare hit; for build-up sounds (reverse_swell, breath_rush) the END lands on s"""
    x = scare_sound(kind, self.rng); x = x / (np.max(np.abs(x)) + 1e-9)
    t0 = s - len(x) / SR if kind in ("reverse_swell", "breath_rush") else s
    self.hit(max(0.0, t0), x.astype(np.float32), g)
    if kind == "silence_click":   # duck everything else to near silence around the click
        a, b = int(max(0, s - 0.9) * SR), int(min(self.dur, s + 0.15) * SR); self.L[a:b] *= 0.05; self.R[a:b] *= 0.05
Mix.scare = _scare

# ---- added for long002 (The Empty Chair)
def _scare_v2(kind, rng=None):
    r = rng or np.random.default_rng(11)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    if kind == "wax_shriek":   # sizzle (water on a flame) rising into a thin squeal
        n, k = _seg(2.2); siz = bp(r.normal(0, 1, n), 3000, 9000) * (0.6 + 0.4 * (r.random(n) > 0.97)) * np.exp(-k * 0.8)
        f = 500 + 1900 * (1 - np.exp(-k * 2.2)); sq = np.sin(np.cumsum(2 * np.pi * f / SR)) * np.minimum(1, k * 3) * np.exp(-np.maximum(0, k - 1.2) * 3)
        return 0.7 * siz + 0.5 * np.tanh(2 * sq)
    if kind == "chair_drag":   # heavy wooden chair scraping slowly across floorboards
        n, k = _seg(2.6); stick = (np.sin(2 * np.pi * 7 * k) > 0.2).astype(float)
        x = bp(r.normal(0, 1, n), 120, 900) * stick + 0.4 * bp(np.sign(np.sin(2 * np.pi * (90 + 20 * np.sin(2 * np.pi * 1.3 * k)) * k)), 100, 1400) * stick
        return x * np.sin(np.pi * k / k[-1]) ** 0.5
    return None
_old_scare_sound = scare_sound
def scare_sound(kind, rng=None):
    v = _scare_v2(kind, rng)
    return v if v is not None else _old_scare_sound(kind, rng)
SCARES = SCARES + ("wax_shriek", "chair_drag")

# ---- added for long002 v2 (owner: no reused screech / shuffle / boom)
def _scare_v3(kind, rng=None):
    r = rng or np.random.default_rng(23)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    if kind == "wax_groan":    # the Guest: a deep, wet, gurgling groan sliding down in pitch, bubbles popping in it (no screech)
        n, k = _seg(3.2)
        f0 = 92 * np.exp(-k * 0.22) * (1 + 0.04 * np.sin(2 * np.pi * 5.5 * k))
        ph = np.cumsum(2 * np.pi * f0 / SR); saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
        va = bp(saw, 560, 840) + 0.6 * bp(saw, 900, 1300) + 0.2 * bp(saw, 2200, 2700)      # "aaah"
        vo = bp(saw, 280, 440) + 0.6 * bp(saw, 560, 840) + 0.1 * bp(saw, 2200, 2700)       # "oooh"
        x_ = k / k[-1]; voc = 2.2 * ((1 - x_) * va + x_ * vo)
        rough = 1 + 0.6 * lp(r.normal(0, 1, n), 30)
        bub = np.zeros(n)
        for s in r.uniform(0.1, 3.0, 40):                   # wet pops
            i = int(s * SR); m_ = int(0.03 * SR); kk = np.arange(m_) / SR
            if i + m_ < n: bub[i:i + m_] += np.sin(2 * np.pi * (300 + 900 * r.random()) * (1 + 6 * kk) * kk) * np.exp(-kk * 120)
        env = np.minimum(1, k * 4) * np.exp(-np.maximum(0, k - 2.2) * 2.5)
        return np.tanh(1.6 * voc * rough) * env + 0.35 * bub * env
    if kind == "steam_collapse":   # water thrown on a fire: a big steam hiss, then a low moan collapsing under it
        n, k = _seg(3.0)
        hiss = bp(r.normal(0, 1, n), 2500, 11000) * np.minimum(1, k * 12) * np.exp(-k * 0.9)
        crack = bp(r.normal(0, 1, n), 800, 4000) * (r.random(n) > 0.996) * np.exp(-k * 1.5) * 3
        f0 = 140 * np.exp(-k * 0.6); ph = np.cumsum(2 * np.pi * f0 / SR); moan = bp(np.sign(np.sin(ph)), 150, 900) * np.minimum(1, k * 2) * np.exp(-k * 0.7)
        return 0.8 * hiss + 0.4 * crack + 0.55 * moan
    if kind == "flame_whoomp":     # candles flaring at once: a soft low 'whoomp' of air and fire (replaces the old boom)
        n, k = _seg(1.2)
        air = lp(r.normal(0, 1, n), 400) * np.exp(-k * 5) * np.minimum(1, k * 60)
        roar = bp(r.normal(0, 1, n), 200, 1500) * np.exp(-k * 3.5) * np.minimum(1, k * 30) * 0.5
        return 1.6 * air + roar
    return None
_old_scare_sound_v2 = scare_sound
def scare_sound(kind, rng=None):
    v = _scare_v3(kind, rng)
    return v if v is not None else _old_scare_sound_v2(kind, rng)
SCARES = SCARES + ("wax_groan", "steam_collapse", "flame_whoomp")

def _stair_steps(self, a, b, step=0.32, g=0.4):
    """footsteps on old wooden stairs/boards: a hollow woody knock per step, some steps creak (replaces the old generic steps)"""
    r = self.rng
    for i, s in enumerate(np.arange(a, b, step)):
        n = int(0.25 * SR); k = np.arange(n) / SR; f = 160 + 90 * r.random()
        knock = (np.sin(2 * np.pi * f * k) + 0.5 * np.sin(2 * np.pi * f * 2.7 * k)) * np.exp(-k * 28) + 0.25 * self.bp(self.noise(n), 600, 3000) * np.exp(-k * 80)
        self.hit(s + r.uniform(-0.02, 0.02), knock.astype(np.float32), g, (-0.2 if i % 2 else 0.2))
        if r.random() < 0.35:   # board creak
            m_ = int(0.5 * SR); kk = np.arange(m_) / SR; fc = 420 + 200 * np.sin(2 * np.pi * 1.5 * kk)
            cr = self.bp(np.sign(np.sin(np.cumsum(2 * np.pi * fc / SR))) * (np.sin(2 * np.pi * 31 * kk) > 0), 300, 2500) * np.sin(np.pi * kk / kk[-1])
            self.hit(s + 0.05, g * 0.35 * cr)
def _drip_steps(self, a, b, step=0.9, g=0.45):
    """the Guest following: a heavy wet step (soft squelch + low thud), then wax drips plinking after it"""
    r = self.rng
    for s in np.arange(a, b, step):
        n = int(0.4 * SR); k = np.arange(n) / SR
        sq = self.lp(self.noise(n), 700) * np.exp(-k * 14) * (1 + np.sin(2 * np.pi * 9 * k)) + 0.8 * np.sin(2 * np.pi * 55 * k) * np.exp(-k * 12)
        self.hit(s, g * sq)
        for j in range(r.integers(2, 4)):
            m_ = int(0.08 * SR); kk = np.arange(m_) / SR; f = 1400 + 900 * r.random()
            self.hit(s + 0.12 + j * r.uniform(0.08, 0.2), g * 0.35 * np.sin(2 * np.pi * f * (1 - 2.5 * kk) * kk) * np.exp(-kk * 60))
Mix.stair_steps = _stair_steps; Mix.drip_steps = _drip_steps

# ---- added for ep007 (The Extra Guest)
def _scare_v4(kind, rng=None):
    r = rng or np.random.default_rng(37)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    if kind == "wing_swarm":     # hundreds of papery moth wings: dense fluttering that swells and bursts toward you
        n, k = _seg(2.4); x = np.zeros(n)
        for j in range(90):      # each moth: a buzz of soft paper flaps at its own wingbeat rate
            f = r.uniform(18, 46); ph = r.uniform(0, 1); g = r.uniform(0.3, 1.0)
            flap = np.clip(np.sin(2 * np.pi * (f * k + ph)), 0, 1) ** 6
            x += g * flap * bp(r.normal(0, 1, n), r.uniform(700, 1500), r.uniform(2500, 6000))
        swell = np.minimum(1, k * 1.6) ** 1.5 * np.exp(-np.maximum(0, k - 1.5) * 2.2)
        thump = lp(r.normal(0, 1, n), 120) * np.exp(-k * 6) * 4
        return x / 20 * swell + 0.5 * thump
    if kind == "flash_charge":   # an old camera flash charging (thin whine climbing) then a hard POP + crackle
        n, k = _seg(1.9); T = 1.35
        f = 1800 + 7200 * (k / T) ** 1.6
        whine = np.sin(np.cumsum(2 * np.pi * f / SR)) * (k < T) * np.minimum(1, k * 3) * (0.25 + 0.75 * k / T)
        pop = (r.normal(0, 1, n) * np.exp(-np.maximum(0, k - T) * 40) + 1.5 * lp(r.normal(0, 1, n), 200) * np.exp(-np.maximum(0, k - T) * 9)) * (k >= T)
        tick = bp(r.normal(0, 1, n), 3000, 9000) * (r.random(n) > 0.995) * (k >= T) * np.exp(-np.maximum(0, k - T) * 4)
        return 0.35 * whine + pop + 0.6 * tick
    return None
_old_scare_sound_v3 = scare_sound
def scare_sound(kind, rng=None):
    v = _scare_v4(kind, rng)
    return v if v is not None else _old_scare_sound_v3(kind, rng)
SCARES = SCARES + ("wing_swarm", "flash_charge")
def _flutter(self, a, b, g=0.2):
    """soft moth fluttering against a lampshade (bed texture)"""
    n = int((b - a) * SR); k = np.arange(n) / SR; x = np.zeros(n)
    for j in range(6):
        f = self.rng.uniform(20, 38); on = (np.sin(2 * np.pi * self.rng.uniform(0.3, 0.9) * k + j) > 0.2)
        x += np.clip(np.sin(2 * np.pi * f * k), 0, 1) ** 6 * on * self.bp(self.noise(n), 900, 4000)
    self.hit(a, (x / 4 * np.minimum(1, k * 2) * np.minimum(1, (k[-1] - k) * 2)).astype(np.float32), g)
Mix.flutter = _flutter

# ---- added for long003 (The Winter House: the Lodger, a jointed paper puppet)
def _scare_v5(kind, rng=None):
    r = rng or np.random.default_rng(53)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    if kind == "paper_unfold":   # a huge sheet of card snapping open in stages (pop-up book): crisp crackle, 4 hard card snaps, a low whump of air
        n, k = _seg(2.0); x = np.zeros(n)
        crk = bp(r.normal(0, 1, n), 1500, 9000) * (r.random(n) > 0.93) * np.exp(-k * 1.2) * 0.9
        for j, s in enumerate((0.0, 0.22, 0.4, 0.55)):
            i = int(s * SR); m = int(0.18 * SR); kk = np.arange(m) / SR
            snap = (bp(r.normal(0, 1, m), 400, 5000) * np.exp(-kk * 45) * 2.2 + np.sin(2 * np.pi * (120 - j * 15) * kk) * np.exp(-kk * 25))
            x[i:i + m] += snap * (0.7 + 0.15 * j)
        whump = lp(r.normal(0, 1, n), 160) * np.exp(-np.maximum(0, k - 0.55) * 5) * (k > 0.55) * 3
        return x + crk + whump
    if kind == "pin_tock":       # stiff flat feet on stairs: dry 'tock' with a tiny brass rattle
        n, k = _seg(0.35)
        return np.sin(2 * np.pi * 900 * k) * np.exp(-k * 90) + 0.6 * bp(r.normal(0, 1, n), 2000, 7000) * np.exp(-k * 40) + 0.3 * np.sin(2 * np.pi * 3400 * k) * np.exp(-k * 25)
    if kind == "card_slide":     # something flat sliding under a door / out of the fireplace: long dry paper hiss rising to a stop
        n, k = _seg(1.6)
        return bp(r.normal(0, 1, n), 1200, 6000) * np.minimum(1, k * 2) * (1 + 0.5 * np.sin(2 * np.pi * 6 * k)) * np.exp(-np.maximum(0, k - 1.3) * 12)
    return None
_old_scare_sound_v4 = scare_sound
def scare_sound(kind, rng=None):
    v = _scare_v5(kind, rng)
    return v if v is not None else _old_scare_sound_v4(kind, rng)
SCARES = SCARES + ("paper_unfold", "pin_tock", "card_slide")

# ---- long003: memory-light versions for 25+ minute mixes (the old ones built several full-length float64 arrays per call)
def _seg_t(self, a, b, pad=1.0):
    i0, i1 = max(0, int((a - pad) * SR)), min(self.N, int((b + pad) * SR)); return i0, i1, (np.arange(i0, i1) / SR).astype(np.float32)
def _env_seg(t, a, b, att, rel):
    return (np.clip((t - a) / max(att, 1e-3), 0, 1) * np.clip((b - t) / max(rel, 1e-3), 0, 1)).astype(np.float32)
def _wind_seg(self, a, b, g=0.3):
    i0, i1, t = _seg_t(self, a, b); x = self.bp(self.noise(i1 - i0), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * t + np.sin(2 * np.pi * 0.07 * t) * 3))
    x = x * _env_seg(t, a, b, 1.0, 1.0) * g / 1.2; pan = -0.2
    self.L[i0:i1] += x * (1 - pan) ** 0.5; self.R[i0:i1] += x * (1 + pan) ** 0.5
def _whisper_seg(self, a, b, g=0.3):
    i0, i1, t = _seg_t(self, a, b); syl = np.clip(np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 0.9 * t + 1), 0, 1) ** 1.5
    x = self.bp(self.noise(i1 - i0), 1800, 7000) * syl * _env_seg(t, a, b, 0.3, 0.5) * g / 1.2; pan = -0.4
    self.L[i0:i1] += x * (1 - pan) ** 0.5; self.R[i0:i1] += x * (1 + pan) ** 0.5
def _drone_chunked(self, base=49, g=0.55, gaps=()):
    zi = None; sos = butter(2, 180, "lowpass", fs=SR, output="sos")
    from scipy.signal import sosfilt_zi
    for i0 in range(0, self.N, 4_000_000):
        i1 = min(self.N, i0 + 4_000_000); t = (np.arange(i0, i1) / SR)
        nz = self.noise(i1 - i0)
        if zi is None: zi = sosfilt_zi(sos) * 0
        lpn, zi = sosfilt(sos, nz, zi=zi)
        d = 0.22 * (np.sin(2*np.pi*base*t) + 0.8*np.sin(2*np.pi*base*1.055*t) + 0.3*np.sin(2*np.pi*base*2.01*t)) + 0.5 * lpn
        v = np.clip(t/3, 0, 1) * (0.7 + 0.3*np.sin(2*np.pi*0.11*t)) * np.clip(1 + (t - self.dur*0.5)/self.dur, 1, 1.5)
        for a, b, lvl in gaps: v *= np.where((t > a) & (t < b), lvl, 1.0)
        v *= np.clip((self.dur - t)/2, 0, 1); x = (d * v * g / 1.2).astype(np.float32)
        self.L[i0:i1] += x; self.R[i0:i1] += x
# (owner, 2026-12-30: "the background sounds were way too loud in last week's shorts") write() normalizes the whole bed to
# BED_PEAK no matter what gains were passed, so this sets the bed level: it was 0.5 (2/3 of the narration peak), now 0.2,
# and the bed dips further under the voice. Put scare hits AFTER write() (see ep016 audio()) so they keep their punch.
BED_PEAK = 0.2
DUCK = 0.6
def _write_light(self, vo_path, out):
    N = self.N; vo = np.load(vo_path).astype(np.float32)[:N]; vo = np.pad(vo, (0, N - len(vo)))
    ir = (self.rng.normal(0, 1, int(0.9*SR))*np.exp(-np.arange(int(0.9*SR))/SR*7)).astype(np.float32); ir /= np.abs(ir).sum()/6
    vo = vo + 0.07 * oaconvolve(vo, ir)[:N].astype(np.float32)
    c = np.cumsum(np.abs(vo), dtype=np.float64); ve = np.empty(N, np.float32); h = 2400
    ve[:] = ((c[np.minimum(np.arange(N) + h, N - 1)] - c[np.maximum(np.arange(N) - h, 0)]) / 4800).astype(np.float32); del c
    duck = 1 - DUCK * np.clip(ve * 12, 0, 1); del ve
    self.L *= duck; self.R *= duck; del duck
    m = max(np.max(np.abs(self.L)), np.max(np.abs(self.R))); self.L /= m / BED_PEAK; self.R /= m / BED_PEAK; vo /= np.max(np.abs(vo)) / 0.75
    k = np.tanh(1.1)
    self.L = np.tanh((self.L + vo) * 1.1) / k; self.R = np.tanh((self.R + vo) * 1.1) / k; del vo
    m = max(np.max(np.abs(self.L)), np.max(np.abs(self.R))) / 0.92
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        for i0 in range(0, N, 2_000_000):
            i1 = min(N, i0 + 2_000_000); fr = np.empty((i1 - i0, 2), np.int16)
            fr[:, 0] = (self.L[i0:i1] / m * 32767).astype(np.int16); fr[:, 1] = (self.R[i0:i1] / m * 32767).astype(np.int16); w.writeframes(fr.tobytes())
Mix.wind = _wind_seg; Mix.whisper_tex = _whisper_seg; Mix.drone = _drone_chunked; Mix.write = _write_light

# ---- added for ep008 (Don't Knock Them Down: the Cairn Keeper)
def _scare_v6(kind, rng=None):
    r = rng or np.random.default_rng(61)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    def clack(n, f0, dec):
        k = np.arange(n) / SR
        return (np.sin(2 * np.pi * f0 * k) + 0.6 * np.sin(2 * np.pi * f0 * 2.37 * k) + 0.4 * np.sin(2 * np.pi * f0 * 3.9 * k)) * np.exp(-k * dec) + bp(r.normal(0, 1, n), 1500, 7000) * np.exp(-k * dec * 1.6) * 0.8
    if kind == "stone_stack":   # click . click . CLACK of flat stones set on each other, then a deep grinding settle and a low thud
        n, k = _seg(2.0); x = np.zeros(n)
        for s, f0, g in ((0.0, 1900, 0.6), (0.16, 1700, 0.7), (0.30, 900, 1.3)):
            i = int(s * SR); m = int(0.25 * SR); x[i:i + m] += clack(m, f0, 40) * g
        grind = lp(r.normal(0, 1, n), 400) * (1 + 0.8 * np.sign(np.sin(2 * np.pi * 23 * k))) * np.exp(-np.abs(k - 0.7) * 3) * (k > 0.3) * 1.6
        thud = np.sin(2 * np.pi * (52 - 18 * k) * k) * np.exp(-np.maximum(0, k - 0.32) * 4) * (k > 0.32) * 1.4
        return x + grind + thud
    if kind == "stone_click":   # one small flat stone set down on another
        n, k = _seg(0.3); return clack(n, r.uniform(1500, 2100), 55) * 0.8
    if kind == "rock_tumble":   # a kicked cairn: a dozen stones clattering down and rolling
        n, k = _seg(1.6); x = np.zeros(n)
        for j in range(16):
            s = r.uniform(0, 0.9) ** 1.6; i = int(s * SR); m = int(0.2 * SR); x[i:i + m] += clack(m, r.uniform(500, 1800), r.uniform(30, 60)) * r.uniform(0.3, 0.9) * (1 - s * 0.6)
        return x + lp(r.normal(0, 1, n), 700) * np.exp(-k * 2.5) * 0.5
    if kind == "stone_grind":   # stone forming under skin: slow crunching grind with a low moan
        n, k = _seg(3.6)
        crunch = bp(r.normal(0, 1, n), 300, 2500) * (r.random(n) > 0.985) * 3 + lp(r.normal(0, 1, n), 250) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * k)) * 0.8
        return (crunch + 0.25 * np.sin(2 * np.pi * (70 - 8 * k) * k)) * np.minimum(1, k) * np.minimum(1, (k[-1] - k) * 2)
    return None
_old_scare_sound_v5 = scare_sound
def scare_sound(kind, rng=None):
    v = _scare_v6(kind, rng)
    return v if v is not None else _old_scare_sound_v5(kind, rng)
SCARES = SCARES + ("stone_stack", "stone_click", "rock_tumble", "stone_grind")
def _gravel_steps(self, a, b, step=0.48, g=0.3):
    """boots on a gravel trail: short crunchy bursts"""
    s = a
    while s < b:
        n = int(0.16 * SR); k = np.arange(n) / SR
        x = self.bp(self.noise(n), 800, 5000) * (self.rng.random(n) > 0.6) * np.exp(-k * 18) + self.lp(self.noise(n), 300) * np.exp(-k * 30) * 0.6
        self.hit(s, x.astype(np.float32), g * self.rng.uniform(0.7, 1.0), self.rng.uniform(-0.2, 0.2)); s += step * self.rng.uniform(0.92, 1.08)
Mix.gravel_steps = _gravel_steps

# ---- added for ep009 (The 14th Step: the Stairwright)
def _scare_v7(kind, rng=None):
    r = rng or np.random.default_rng(91)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    if kind == "board_settle":   # one old wooden step bowing under heavy weight: a low wooden groan with a fibrous crackle (not a looped creak)
        n, k = _seg(1.5); f0 = r.uniform(70, 90)
        f = f0 * (1 + 0.25 * np.exp(-k * 3)) * (1 + 0.02 * np.sin(2 * np.pi * 5.3 * k))   # pitch sags as the board bows
        ph = 2 * np.pi * np.cumsum(f) / SR
        groan = (np.sin(ph) + 0.5 * np.sin(2 * ph + 0.3) + 0.3 * np.sin(3.1 * ph)) * (1 + 0.6 * r.normal(0, 1, n).cumsum() / np.sqrt(n))
        groan = bp(groan, 60, 900) * np.minimum(1, k / 0.12) * np.exp(-np.maximum(0, k - 0.5) * 2.2)
        fib = np.zeros(n); ts = np.sort(r.uniform(0.05, 0.9, 26)) ** 1.3
        for s in ts:   # wood fibres giving: tiny dry ticks, denser at the start of the load
            i = int(s * SR); m = int(0.012 * SR); fib[i:i + m] += r.normal(0, 1, m) * np.exp(-np.arange(m) / (m / 4)) * r.uniform(0.3, 1.0)
        thump = np.sin(2 * np.pi * 48 * k) * np.exp(-k * 9) * 0.8
        return 0.9 * groan + 0.55 * bp(fib, 1200, 6000) + thump
    if kind == "knuckle_count":   # soft dry knocks counting up the steps, each a little different, slowly coming closer
        n, k = _seg(3.6); x = np.zeros(n); s = 0.0
        for j in range(7):
            m = int(0.09 * SR); kk = np.arange(m) / SR; f0 = r.uniform(380, 620)
            knock = (np.sin(2 * np.pi * f0 * kk) + 0.5 * np.sin(2 * np.pi * f0 * 2.6 * kk)) * np.exp(-kk * r.uniform(70, 110)) + 0.5 * bp(r.normal(0, 1, m), 1500, 5000) * np.exp(-kk * 160)
            i = int(s * SR); x[i:i + m] += knock * (0.35 + 0.1 * j) * r.uniform(0.85, 1.1)
            s += r.uniform(0.42, 0.56) * (1 - j * 0.03)
        return lp(x, 3500)
    if kind == "timber_split":   # the scare: a deep splintering crack with a hollow low boom
        n, k = _seg(2.6)
        crack = r.normal(0, 1, n) * np.exp(-k * 14) * 1.6
        spl = np.zeros(n)
        for s in np.sort(r.uniform(0, 0.45, 40)):
            i = int(s * SR); m = int(0.02 * SR); spl[i:i + m] += r.normal(0, 1, m) * np.exp(-np.arange(m) / (m / 3)) * r.uniform(0.4, 1.2) * (1 - s)
        boom = np.sin(2 * np.pi * (44 + 30 * np.exp(-k * 6)) * k) * np.exp(-k * 1.6) * 1.5
        hollow = bp(r.normal(0, 1, n), 120, 320) * np.exp(-k * 2.5) * 1.2       # the hollow stairwell body resonating
        return bp(crack, 300, 7000) + bp(spl, 900, 8000) * 1.2 + boom + hollow
    return None
_old_scare_sound_v6 = scare_sound
def scare_sound(kind, rng=None):
    v = _scare_v7(kind, rng)
    return v if v is not None else _old_scare_sound_v6(kind, rng)
SCARES = SCARES + ("board_settle", "knuckle_count", "timber_split")

def _cello(self, a, b, freqs, g=0.2, swell=1.5):
    """(ep009) sparse low bowed-cello drone: sawtooth-like harmonics, slow bow swell, gentle vibrato and bow noise"""
    i0, i1 = max(0, int(a * SR)), min(self.N, int(b * SR)); t = np.arange(i1 - i0) / SR; x = np.zeros(i1 - i0)
    for f in freqs:
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.1 * t + f)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        x += sum(np.sin(h * ph) / h ** 1.3 for h in range(1, 9))
    x = sosfilt(butter(2, 1400, "lowpass", fs=SR, output="sos"), x) + 0.04 * self.bp(self.noise(i1 - i0), 300, 2000)
    e = np.minimum(1, t / swell) * np.minimum(1, (t[-1] - t) / swell) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.23 * t))
    x = (x * e * g / len(freqs)).astype(np.float32); self.L[i0:i1] += x * 0.95; self.R[i0:i1] += x * 1.05
Mix.cello = _cello

# ---- added for ep011 (Floor Four and a Half: the Attendant)
def _scare_v8(kind, rng=None):
    r = rng or np.random.default_rng(111)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    if kind == "cable_groan":   # elevator cables straining under the car: a deep bending metal moan with stick-slip creaks
        n, k = _seg(3.8); env = np.minimum(1, k / 0.9) * np.minimum(1, (k[-1] - k) / 1.2)
        bend = 1 + 0.06 * np.sin(np.pi * k / k[-1]) - 0.03 * (k / k[-1])
        x = np.zeros(n)
        for f, g in ((52, 1.0), (79.3, 0.6), (131.7, 0.45), (203.1, 0.3), (311.0, 0.18)):
            ph = 2 * np.pi * np.cumsum(f * bend * (1 + 0.004 * np.sin(2 * np.pi * r.uniform(0.3, 0.8) * k))) / SR
            x += g * np.sin(ph)
        slip = 0.65 + 0.35 * np.clip(np.sin(2 * np.pi * 5.7 * k + 2 * np.sin(2 * np.pi * 0.9 * k)), 0, 1) ** 3   # stick-slip judder
        strain = bp(r.normal(0, 1, n), 600, 1400) * 0.25 + bp(r.normal(0, 1, n), 1800, 2600) * 0.08                  # metal singing under load
        return np.tanh(1.3 * (x * slip + strain * slip)) * env
    if kind == "chime_wrong":   # the arrival chime: first note right, the second a quarter-tone flat, far too late and sagging
        n, k = _seg(4.2); x = np.zeros(n)
        def bell(f, t0, sag=0.0, g=1.0):
            i = int(t0 * SR); kk = k[: n - i]; ff = f * (1 - sag * np.minimum(1, kk / 2.5))
            y = sum(a * np.sin(2 * np.pi * np.cumsum(ff * p) / SR) * np.exp(-kk * d) for p, a, d in ((1, 1, 1.6), (2.76, 0.35, 3.4), (5.4, 0.15, 6.0), (0.5, 0.2, 1.0)))
            x[i:] += g * y * np.minimum(1, kk / 0.004)
        bell(659.3, 0.0); bell(523.3 * 2 ** (-0.5 / 12), 1.35, sag=0.035, g=0.9)
        return x * 0.6
    if kind == "doors_slam_echo":   # heavy steel elevator doors slamming shut, then a long cavernous echo down the shaft
        n, k = _seg(5.5)
        hit = r.normal(0, 1, n) * np.exp(-k * 40) * 1.4
        thump = np.sin(2 * np.pi * (42 + 40 * np.exp(-k * 12)) * k) * np.exp(-k * 3.5) * 1.6
        clang = sum(a * np.sin(2 * np.pi * f * k + r.uniform(0, 6)) * np.exp(-k * d) for f, a, d in ((182, 0.6, 3.0), (411, 0.45, 4.0), (733, 0.3, 5.5), (1187, 0.2, 7.0), (1730, 0.1, 9.0)))
        dry = bp(hit, 200, 6000) + thump + clang
        ir_n = int(3.6 * SR); kk = np.arange(ir_n) / SR
        ir = lp(r.normal(0, 1, ir_n), 1800) * np.exp(-kk * 1.5); ir[0] = 0
        for d_, g_ in ((0.33, 0.5), (0.78, 0.32), (1.36, 0.2), (2.1, 0.12)):   # discrete slaps off the shaft walls
            ir[int(d_ * SR)] += g_ * 60
        wet = oaconvolve(dry, ir)[:n]; wet = wet / (np.abs(wet).max() + 1e-9) * 0.7
        return dry / (np.abs(dry).max() + 1e-9) + wet
    return None
_old_scare_sound_v7 = scare_sound
def scare_sound(kind, rng=None):
    v = _scare_v8(kind, rng)
    return v if v is not None else _old_scare_sound_v7(kind, rng)
SCARES = SCARES + ("cable_groan", "chime_wrong", "doors_slam_echo")

def _lounge(self, a, b, g=0.2, warp0=0.0, warp1=0.0, seed=1):
    """(ep011) slow elevator-lounge jazz from a small car speaker: Rhodes-style comping (Dbmaj7 Bbm7 Ebm7 Ab7), brushed swish,
    plucked upright bass. warp 0..1 (interpolated a->b) detunes every note, adds tape wow, sags the pitch and slows the tempo."""
    r = np.random.default_rng(seed); i0, i1 = max(0, int(a * SR)), min(self.N, int(b * SR)); n = i1 - i0; out = np.zeros(n)
    CH = [(277.2, 349.2, 415.3, 523.3), (233.1, 277.2, 349.2, 415.3), (311.1, 370.0, 466.2, 554.4), (207.7, 261.6, 311.1, 370.0)]
    BASS = [(69.3, 87.3, 103.8, 87.3), (58.3, 69.3, 87.3, 98.0), (77.8, 92.5, 116.5, 92.5), (51.9, 65.4, 77.8, 92.5)]
    def note(t0, f, dur, kind, gain, w):
        j = int((t0 - a) * SR)
        if j >= n: return
        m = min(int(dur * SR), n - j); kk = np.arange(m) / SR
        tt = t0 + kk
        wow = 1 + w * (0.012 * np.sin(2 * np.pi * 0.55 * tt) + 0.006 * np.sin(2 * np.pi * 1.7 * tt + 1))
        f = f * 2 ** ((r.normal(0, 1) * 0.45 * w - 1.6 * w) / 12)
        ph = 2 * np.pi * np.cumsum(f * wow) / SR
        if kind == "ep":
            y = (np.sin(ph) + 0.25 * np.sin(2 * ph) * np.exp(-kk * 6) + 0.12 * np.sin(7.1 * ph) * np.exp(-kk * 14)) * np.exp(-kk * 1.4) * (1 + 0.18 * np.sin(2 * np.pi * 4.2 * kk))
        else:
            y = (np.sin(ph) + 0.35 * np.sin(2 * ph)) * np.exp(-kk * 4.0) * np.minimum(1, kk / 0.01)
        out[j:j + m] += y * gain * np.minimum(1, (m - np.arange(m)) / 2400)
    t = a; bar = 0
    while t < b:
        w = warp0 + (warp1 - warp0) * (t - a) / max(1e-6, b - a); beat = 60 / 64 * (1 + 0.4 * w)
        ch, bs = CH[bar % 4], BASS[bar % 4]
        for q in range(4):
            note(t + q * beat, bs[q], beat * 1.1, "bass", 0.55, w)
            if q in (1, 3):   # brushes on 2 and 4
                j = int((t + q * beat - a) * SR); m = min(int(0.35 * SR), n - j)
                if 0 <= j < n and m > 0: kk = np.arange(m) / SR; out[j:j + m] += self.bp(self.noise(m), 2500, 8000) * np.minimum(1, kk / 0.08) * np.exp(-kk * 9) * 0.08
        for (q, dd) in ((0.0, 1.4), (1.5, 2.3)):
            for f in ch: note(t + q * beat + r.uniform(0, 0.02), f, beat * dd + 0.8, "ep", 0.16, w)
        t += 4 * beat; bar += 1
    out = self.bp(out.astype(np.float32), 180, 4200)                       # the little speaker in the ceiling
    e = np.minimum(1, np.arange(n) / SR / 1.0) * np.minimum(1, (n - np.arange(n)) / SR / 1.0)
    x = (out * e * g).astype(np.float32); self.L[i0:i1] += x; self.R[i0:i1] += x * 0.96
Mix.lounge = _lounge

# ---- added for ep013/ep014 (Under the Ice, Parts 1 + 2: the Underice)
def _chirp(k, f0, f1, dur):
    """dispersive 'pyoo' sweep (high frequencies arrive first, like a wave travelling through lake ice)"""
    kk = np.minimum(k, dur); f = f0 * (f1 / f0) ** (kk / dur); return np.sin(2 * np.pi * np.cumsum(f) / SR)

def _scare_v9(kind, rng=None, dist=0.5):
    r = rng or np.random.default_rng(131)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    def verb(x, t60=2.0, g=0.35):
        n = int(t60 * SR); ir = r.normal(0, 1, n) * np.exp(-np.arange(n) / SR * 6.9 / t60); ir /= np.abs(ir).sum() / 8
        return x + g * oaconvolve(x, ir)[:len(x)]
    if kind == "ice_sing":   # lake ice shifting: dispersive descending 'pew' chirps, a deep distant whoomp, singing tail
        n, k = _seg(4.0); x = np.zeros(n)
        for t0, f0, f1, d, g in ((0.0, 3800, 260, 0.32, 1.0), (0.42, 3200, 340, 0.28, 0.6), (1.15, 4400, 220, 0.4, 0.8), (1.9, 2600, 400, 0.22, 0.35)):
            i = int(t0 * SR); kk = k[: n - i]; e = np.exp(-kk * 5.5) * np.minimum(1, kk / 0.002)
            x[i:] += g * _chirp(kk, f0, f1, d) * e
        x += 0.8 * np.sin(2 * np.pi * (48 + 20 * np.exp(-k * 6)) * k) * np.exp(-k * 2.6) * np.minimum(1, k / 0.05)
        return np.tanh(1.2 * verb(x, 2.8, 0.5)) * 0.8
    if kind == "under_knock":   # knuckles on the underside of the ice: knock . knock-knock . knock, muffled through it
        n, k = _seg(3.2); x = np.zeros(n)
        cut = 900 - 600 * dist
        for j, t0 in enumerate((0.0, 0.62, 0.86, 1.52)):
            i = max(0, int((t0 + r.uniform(-0.01, 0.01)) * SR)); kk = k[: n - i]
            f = r.uniform(70, 90) * (1.1 if j == 2 else 1.0)
            body = np.sin(2 * np.pi * f * kk) * np.exp(-kk * 28) + 0.6 * lp(r.normal(0, 1, len(kk)), cut) * np.exp(-kk * 60)
            ring = 0.22 * (1 - dist) * _chirp(kk, 2400 * r.uniform(0.9, 1.1), 500, 0.12) * np.exp(-kk * 14)   # the ice answers each knock
            x[i:] += body * r.uniform(0.85, 1.0) + ring
        x = lp(x, 1800 - 900 * dist)
        return verb(x, 1.6, 0.4) * (1.0 - 0.45 * dist)
    if kind == "ice_crack_ring":   # the ice splitting in a circle: a crackle racing round, a heavy boom, the whole sheet ringing
        n, k = _seg(5.0); x = np.zeros(n)
        for j in range(70):   # the crack running round the ring in 0.45 s
            t0 = 0.45 * (j / 70) ** 0.8 + r.uniform(0, 0.01); i = int(t0 * SR); kk = k[: n - i]
            x[i:] += r.uniform(0.4, 1.0) * bp(r.normal(0, 1, len(kk)), 1500, 7000) * np.exp(-kk * 160)
        x += 1.5 * np.sin(2 * np.pi * (36 + 50 * np.exp(-k * 9)) * k) * np.exp(-k * 2.2) * np.minimum(1, k / 0.004)
        x += 0.7 * lp(r.normal(0, 1, n), 200) * np.exp(-k * 3)
        for t0, f0 in ((0.05, 5200), (0.3, 4300), (0.7, 3600)):
            i = int(t0 * SR); kk = k[: n - i]; x[i:] += 0.5 * _chirp(kk, f0, 180, 0.6) * np.exp(-kk * 3.2)
        return np.tanh(1.4 * verb(x, 3.2, 0.55)) * 0.9
    if kind == "ice_slap":   # (Part 2 early scare) a big flat palm slamming the underside of the ice: dull deep thud, ice ringing, slosh
        n, k = _seg(3.6)
        x = 1.6 * np.sin(2 * np.pi * (44 + 70 * np.exp(-k * 18)) * k) * np.exp(-k * 7) * np.minimum(1, k / 0.002)
        x += 0.9 * lp(r.normal(0, 1, n), 500) * np.exp(-k * 30)
        x += 0.55 * _chirp(k, 4800, 300, 0.35) * np.exp(-k * 4.5) + 0.3 * _chirp(np.maximum(0, k - 0.18), 3000, 260, 0.3) * np.exp(-np.maximum(0, k - 0.18) * 5) * (k > 0.18)
        x += 0.25 * bp(r.normal(0, 1, n), 300, 1500) * np.exp(-((k - 0.5) / 0.25) ** 2)   # water sloshing under the sheet
        return np.tanh(1.5 * verb(x, 2.4, 0.45)) * 0.9
    if kind == "surface_gasp":   # (Part 2 final scare) water bursting up out of the hole, then a huge, long, wet inhale
        n, k = _seg(3.6); x = np.zeros(n)
        x += 1.2 * bp(r.normal(0, 1, n), 400, 5000) * np.exp(-k * 9) * np.minimum(1, k / 0.004)                   # the burst
        x += 1.0 * np.sin(2 * np.pi * (60 + 40 * np.exp(-k * 10)) * k) * np.exp(-k * 6)
        for j in range(60):   # droplets falling back
            t0 = r.uniform(0.15, 1.4); i = int(t0 * SR); kk = k[: n - i]; f = r.uniform(900, 3000)
            x[i:] += 0.12 * np.sin(2 * np.pi * f * (1 + 2 * kk) * kk) * np.exp(-kk * 60)
        t0, d = 0.25, 1.9; e = np.clip((k - t0) / d, 0, 1); env = (e ** 0.6) * (k < t0 + d) * np.minimum(1, (t0 + d - k) / 0.04)
        br = r.normal(0, 1, n); f1 = 600 + 900 * e
        breath = bp(br, 300, 3500) * 0.5 + bp(br, 900, 1600) * 1.2 * e + bp(br, 2200, 3200) * 0.6
        x += 1.3 * breath * env * (1 + 0.3 * np.sin(2 * np.pi * 7 * k))                                       # the inhale, rattling
        return np.tanh(1.3 * verb(x, 1.8, 0.3)) * 0.9
    return None

_old_scare_sound_v9 = scare_sound
def scare_sound(kind, rng=None, dist=0.5):
    v = _scare_v9(kind, rng, dist)
    return v if v is not None else _old_scare_sound_v9(kind, rng)
SCARES = SCARES + ("ice_sing", "under_knock", "ice_crack_ring", "ice_slap", "surface_gasp")

def _glass(self, a, b, g=0.15, notes=(1318.5, 1975.5, 1396.9), seed=1):
    """(ep013) very sparse high bowed-glass drones (wet finger on a glass rim): pure partials with slow beating, a breathy
    rim noise at the same pitch, long swells with silences between"""
    r = np.random.default_rng(seed); i0, i1, t = _seg_t(self, a, b, 0.0); n = i1 - i0; out = np.zeros(n, np.float32)
    span = b - a; nsw = max(1, int(span / 7)); 
    for j in range(nsw):
        f = notes[j % len(notes)] * r.uniform(0.995, 1.005); s0 = a + j * span / nsw + r.uniform(0, 1.5); d = r.uniform(4.5, 6.5)
        e = np.clip((t - s0) / (d * 0.45), 0, 1) * np.clip((s0 + d - t) / (d * 0.55), 0, 1); e = (e ** 1.6).astype(np.float32)
        tone = np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.0035 * t) + 0.18 * np.sin(2 * np.pi * f * 2.0 * t)
        rim = self.bp(self.noise(n), f * 0.97, f * 1.03) * 1.4
        out += ((tone * 0.5 + rim) * e).astype(np.float32)
    out *= _env_seg(t, a, b, 1.5, 2.0); self.L[i0:i1] += out * g; self.R[i0:i1] += out * g * 0.9
Mix.glass = _glass

def _cold_wind(self, a, b, g=0.25, seed=2):
    """(ep013) thin cold wind across open ice: hissing gusts plus a faint whistling resonance that wanders in pitch"""
    i0, i1, t = _seg_t(self, a, b, 0.0); n = i1 - i0
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * t + 1.3 * np.sin(2 * np.pi * 0.05 * t + seed))
    x = self.bp(self.noise(n), 900, 4200) * gust * 0.6 + self.bp(self.noise(n), 250, 700) * 0.5
    fw = 700 + 160 * np.sin(2 * np.pi * 0.07 * t + seed)
    whistle = np.sin(2 * np.pi * np.cumsum(fw) / SR) * 0.05 * gust ** 3
    x = (x + whistle) * _env_seg(t, a, b, 1.5, 1.5) * g
    self.L[i0:i1] += x.astype(np.float32); self.R[i0:i1] += (x * 0.92).astype(np.float32)
Mix.cold_wind = _cold_wind

# ---- added for ep015 (Facing the Road: the Husker)
def _harmonium(self, a, b, g=0.2, sag0=0.0, sag1=0.0, chords=((146.8, 174.6, 220.0), (130.8, 155.6, 196.0), (138.6, 164.8, 207.7))):
    """(ep015) slow old pump organ / harmonium: reedy odd-heavy partials, uneven bellows pressure (breathy swells, a faint
    wheeze), one chord every ~6 s; `sag` lowers pitch and pressure as the bellows fail (0 = healthy, 1 = sagging, wheezing)"""
    i0, i1, t = _seg_t(self, a, b, 0.0); n = i1 - i0; out = np.zeros(n, np.float32)
    span = max(0.1, b - a); sag = sag0 + (sag1 - sag0) * np.clip(t - a, 0, None) / span
    nc = max(1, int(span / 6.0))
    for j in range(nc):
        s0 = a + j * span / nc; d = span / nc + 0.8
        e = np.clip((t - s0) / 1.6, 0, 1) * np.clip((s0 + d - t) / 1.4, 0, 1)
        if not e.any(): continue
        press = (0.75 + 0.25 * np.sin(2 * np.pi * 0.31 * t + j)) * (1 - 0.35 * sag)
        for f in chords[j % len(chords)]:
            fr = f * (1 - 0.03 * sag) * (1 + 0.002 * np.sin(2 * np.pi * 0.9 * t + f))
            ph = 2 * np.pi * np.cumsum(fr) / SR
            reed = sum(np.sin(h * ph) / h ** (0.9 if h % 2 else 1.4) for h in range(1, 10))
            out += (reed * e * press / 3).astype(np.float32)
    out = sosfilt(butter(2, 2200, "lowpass", fs=SR, output="sos"), out).astype(np.float32)
    wheeze = self.bp(self.noise(n), 600, 2600) * (0.08 + 0.25 * sag) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.31 * t)) ** 4
    out = (out * 0.25 + wheeze) * _env_seg(t, a, b, 2.0, 2.0) * g
    self.L[i0:i1] += out.astype(np.float32); self.R[i0:i1] += (out * 0.94).astype(np.float32)
Mix.harmonium = _harmonium

def _birds(self, a, b, g=0.15, seed=1):
    """(ep015) dawn garden birdsong: sparse two-to-five-note whistled phrases (frequency-swept sines), spaced irregularly"""
    r = np.random.default_rng(seed); i0, i1, t = _seg_t(self, a, b, 0.0); n = i1 - i0; out = np.zeros(n, np.float32)
    s = a + r.uniform(0.2, 1.0)
    while s < b - 0.8:
        base = r.uniform(2400, 4200); pan = r.uniform(-0.6, 0.6)
        for k in range(r.integers(2, 6)):
            t0 = s + k * r.uniform(0.09, 0.16); d = r.uniform(0.05, 0.11); m = (t >= t0) & (t < t0 + d); kk = t[m] - t0
            f = base * (1 + r.uniform(-0.25, 0.3) * kk / d)
            out[m] += (np.sin(2 * np.pi * f * kk) * np.sin(np.pi * kk / d) * r.uniform(0.5, 1.0)).astype(np.float32)
        s += r.uniform(1.0, 2.6)
    out *= _env_seg(t, a, b, 0.5, 1.5) * g; self.L[i0:i1] += out; self.R[i0:i1] += out * 0.85
Mix.birds = _birds

def _scare_v10(kind, rng=None):
    r = rng or np.random.default_rng(150)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    if kind == "husk_drag":   # a husk scarecrow dragged across a lawn and gravel: dry rustling scrape in two pulls, crackles
        n, k = _seg(2.4); x = np.zeros(n)
        for t0, d in ((0.0, 0.9), (1.15, 1.0)):
            e = np.clip((k - t0) / 0.12, 0, 1) * np.clip((t0 + d - k) / 0.25, 0, 1)
            x += (bp(r.normal(0, 1, n), 1500, 7000) * 0.6 + bp(r.normal(0, 1, n), 200, 900) * 0.5) * e
            for j in range(30):
                i = int((t0 + r.uniform(0, d)) * SR); m = min(n - i, 600)
                if m > 0: x[i:i + m] += r.uniform(0.3, 0.8) * bp(r.normal(0, 1, m), 2000, 8000) * np.exp(-np.arange(m) / 80)
        return np.tanh(x) * 0.8
    if kind == "husk_burst":   # (scare) dry corn husks crushed in a burst of crackle, a hollow gourd knocking hard on glass
        n, k = _seg(2.6); x = np.zeros(n)
        x += 1.1 * bp(r.normal(0, 1, n), 1200, 9000) * np.exp(-k * 5) * np.minimum(1, k / 0.003)     # husk crush
        for j in range(120):
            i = int(r.uniform(0, 0.7) ** 1.6 * SR); m = min(n - i, 500)
            if m > 0: x[i:i + m] += r.uniform(0.3, 1.0) * bp(r.normal(0, 1, m), 2500, 9000) * np.exp(-np.arange(m) / 60)
        knock = np.zeros(n)   # the gourd: hollow woody resonance (two low modes) with a glass ring on top
        knock += np.sin(2 * np.pi * 180 * k) * np.exp(-k * 18) + 0.7 * np.sin(2 * np.pi * 410 * k) * np.exp(-k * 26)
        knock += 0.25 * (np.sin(2 * np.pi * 2350 * k) + 0.6 * np.sin(2 * np.pi * 3720 * k)) * np.exp(-k * 7)
        knock += 0.9 * lp(r.normal(0, 1, n), 300) * np.exp(-k * 40)
        x += 1.4 * knock
        tail = bp(r.normal(0, 1, n), 1500, 6000) * 0.25 * np.exp(-((k - 0.9) / 0.5) ** 2)                # husks settling
        return np.tanh(1.4 * (x + tail)) * 0.95
    return None

_old_scare_sound_v10 = scare_sound
def scare_sound(kind, rng=None, dist=0.5):
    v = _scare_v10(kind, rng)
    return v if v is not None else _old_scare_sound_v10(kind, rng, dist)
SCARES = SCARES + ("husk_drag", "husk_burst")

# ---- added for ep016 (The Wish Tin: the Answerer)
def _saw(self, a, b, g=0.2, notes=(293.7, 277.2, 261.6, 311.1, 246.9), seed=1, low=1.0):
    """(ep016) a bowed musical saw: one pure wavering tone that slides slowly between notes (portamento), wide slow vibrato,
    soft bow-noise, long gaps of near-silence between phrases; `low` scales the pitch (0.75 = the sagging reprise)"""
    r = np.random.default_rng(seed); i0, i1, t = _seg_t(self, a, b, 0.0); n = i1 - i0
    span = max(0.1, b - a); k = max(2, int(span / 4.5))
    knots_t = np.linspace(a, b, k + 1); knots_f = np.array([notes[j % len(notes)] for j in range(k + 1)]) * low
    f = np.interp(t, knots_t, knots_f)
    f = sosfilt(butter(1, 0.6, "lowpass", fs=SR, output="sos"), f - f[0]) + f[0]      # slow glides, never steps
    vib = 1 + 0.012 * np.sin(2 * np.pi * (4.6 + 0.8 * np.sin(2 * np.pi * 0.07 * t)) * t)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    amp = np.zeros(n, np.float32)
    for j in range(k):   # one phrase per knot: swell in, hold, fade, gap
        s0 = knots_t[j] + r.uniform(0.0, 0.6); d = (knots_t[j + 1] - knots_t[j]) * r.uniform(0.6, 0.85)
        amp += (np.clip((t - s0) / (d * 0.4), 0, 1) * np.clip((s0 + d - t) / (d * 0.35), 0, 1)).astype(np.float32)
    tone = np.sin(ph) + 0.08 * np.sin(2 * ph)
    bow = self.bp(self.noise(n), 900, 3000) * 0.05
    out = (tone * amp + bow * amp) * _env_seg(t, a, b, 1.0, 1.5) * g
    self.L[i0:i1] += out.astype(np.float32); self.R[i0:i1] += (out * 0.9).astype(np.float32)
Mix.saw = _saw

def _hearth_fire(self, a, b, g=0.2, seed=4):
    """(ep016) a wood-stove fire: low breathy roar + irregular pops and crackles (never a loop)"""
    r = np.random.default_rng(seed); i0, i1, t = _seg_t(self, a, b, 0.0); n = i1 - i0
    x = self.lp(self.noise(n), 500) * 0.6 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * t + seed))
    for j in range(int((b - a) * 9)):
        i = int(r.uniform(0, n - 900)); m = int(r.uniform(150, 900))
        x[i:i + m] += r.uniform(0.3, 1.3) * self.bp(self.noise(m), 1500, 7000) * np.exp(-np.arange(m) / (m / 5))
    x = x * _env_seg(t, a, b, 0.3, 0.6) * g
    self.L[i0:i1] += x.astype(np.float32); self.R[i0:i1] += (x * 0.9).astype(np.float32)
Mix.hearth_fire = _hearth_fire

def _scare_v11(kind, rng=None):
    r = rng or np.random.default_rng(160)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    if kind == "latch_puff":   # (fake-out) cast-iron stove latch clanks, the heavy door swings on a dry hinge, a soft whump of cold ash
        n, k = _seg(1.6); x = np.zeros(n)
        clank = sum(np.sin(2 * np.pi * f * k) * np.exp(-k * d) * a for f, d, a in ((520, 14, 1.0), (1370, 20, 0.6), (2890, 30, 0.35), (3710, 40, 0.25)))
        x += 1.1 * clank * (k < 0.6) + 0.6 * bp(r.normal(0, 1, n), 2000, 8000) * np.exp(-k * 60)
        hinge = np.sin(2 * np.pi * np.cumsum(700 + 400 * np.sin(np.pi * np.clip((k - 0.12) / 0.35, 0, 1))) / SR) * np.clip((k - 0.12) / 0.05, 0, 1) * np.clip((0.5 - k) / 0.08, 0, 1)
        x += 0.25 * hinge * (1 + 0.5 * bp(r.normal(0, 1, n), 600, 2000))
        whump = lp(r.normal(0, 1, n), 260) * np.exp(-((k - 0.42) / 0.18) ** 2) * 2.2
        x += whump + 0.35 * bp(r.normal(0, 1, n), 800, 4000) * np.exp(-((k - 0.5) / 0.25) ** 2)
        return np.tanh(x) * 0.9
    if kind == "paper_rustle":   # something folded small, stirring: a few dry paper crinkles in silence (tension, not a scare)
        n, k = _seg(1.0); x = np.zeros(n)
        for j in range(26):
            i = int((0.1 + 0.6 * r.random() ** 1.4) * SR); m = min(n - i, int(r.uniform(200, 900)))
            x[i:i + m] += r.uniform(0.2, 0.9) * bp(r.normal(0, 1, m), 2500, 9000) * np.exp(-np.arange(m) / (m / 4))
        return np.tanh(x * 1.2) * 0.7
    if kind == "ash_roar":   # (scare) a stove sucking air backwards then belching: dry paper crackle swelling into a roaring draft, a burst
        n, k = _seg(2.8); x = np.zeros(n)                                       # of fluttering burnt paper and a low iron boom
        roar = (lp(r.normal(0, 1, n), 700) * 1.4 + bp(r.normal(0, 1, n), 300, 2400) * 0.8)
        x += roar * np.exp(-k * 2.2) * np.minimum(1, k / 0.01)
        for j in range(200):
            i = int(r.uniform(0, 1.6) ** 1.5 / 1.6 ** 0.5 * SR); m = min(n - i, int(r.uniform(150, 700)))
            if m > 0: x[i:i + m] += r.uniform(0.3, 1.0) * bp(r.normal(0, 1, m), 2200, 9000) * np.exp(-np.arange(m) / (m / 5))
        boom = np.sin(2 * np.pi * 52 * k * (1 - 0.15 * k)) * np.exp(-k * 3.5) * 1.6 + np.sin(2 * np.pi * 310 * k) * np.exp(-k * 9) * 0.5
        x += boom
        return np.tanh(1.3 * x) * 0.95
    return None

_old_scare_sound_v11 = scare_sound
def scare_sound(kind, rng=None, dist=0.5):
    v = _scare_v11(kind, rng)
    return v if v is not None else _old_scare_sound_v11(kind, rng, dist)
SCARES = SCARES + ("latch_puff", "paper_rustle", "ash_roar")

# ================================================================ (long005 STAY OUT OF THE LIGHT) new sounds + bed
def _scare_v12(kind, rng=None):
    r = rng or np.random.default_rng(1205)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    def hp(x, f): return sosfilt(butter(2, f, "highpass", fs=SR, output="sos"), x)
    if kind == "prism_shriek":   # (scare) a wet finger on a huge glass rim: a glass-harmonica tone that bends UP into a shriek, beating partials,
        n, k = _seg(2.2)          # then a hard glass 'tink' crack as it cuts off (the face inside the lens)
        f = 880 * (1 + 0.9 * np.clip(k / 0.5, 0, 1) ** 2)
        ph = 2 * np.pi * np.cumsum(f) / SR
        tone = np.sin(ph) + 0.6 * np.sin(ph * 2.01) + 0.35 * np.sin(ph * 3.03) + 0.3 * np.sin(ph * 1.5 + 0.5 * np.sin(2 * np.pi * 7 * k))
        tone *= np.clip(k / 0.04, 0, 1) * np.exp(-np.clip(k - 0.6, 0, None) * 5)
        crack = np.zeros(n); i = int(0.55 * SR); m = n - i; kk = np.arange(m) / SR
        crack[i:] = sum(np.sin(2 * np.pi * fr_ * kk) * np.exp(-kk * d) for fr_, d in ((4200, 18), (6100, 26), (2700, 12))) + hp(r.normal(0, 1, m), 5000) * np.exp(-kk * 40)
        return np.tanh(0.8 * tone + 0.9 * crack) * 0.9
    if kind == "lens_grind":     # the old lens clockwork starting up after 40 years: heavy brass ratchet clunks speeding up, a deep grinding rumble,
        n, k = _seg(4.5); x = np.zeros(n)   # glass ringing faintly as it turns
        tt = 0.0; j = 0
        while tt < 4.2:
            i = int(tt * SR); m = min(n - i, int(0.25 * SR)); kk = np.arange(m) / SR
            x[i:i + m] += (np.sin(2 * np.pi * (180 + r.uniform(-30, 30)) * kk) * np.exp(-kk * 30) + 0.6 * bp(r.normal(0, 1, m), 800, 3000) * np.exp(-kk * 60)) * (0.6 + 0.4 * r.random())
            tt += max(0.12, 0.7 - j * 0.07); j += 1
        x += lp(r.normal(0, 1, n), 120) * 1.8 * np.clip(k / 1.5, 0, 1)
        ring = sum(np.sin(2 * np.pi * f_ * k + r.uniform(0, 6)) for f_ in (1318, 1661, 1975)) * 0.05 * np.clip((k - 1.5) / 2, 0, 1)
        return np.tanh(x + ring) * 0.85
    if kind == "shadow_sear":    # (scare) someone kept by the beam: a rising airy suck, a white-hot SEAR (bright filtered noise + high sine), then
        n, k = _seg(2.0)          # a hard cut to silence with a tiny sizzle tail (like a flashbulb)
        suck = bp(r.normal(0, 1, n), 400, 3000) * np.clip(k / 0.35, 0, 1) ** 2 * (k < 0.35)
        sear = (hp(r.normal(0, 1, n), 3000) * 1.2 + np.sin(2 * np.pi * 5200 * k) * 0.4 + lp(r.normal(0, 1, n), 200) * 1.5) * ((k >= 0.35) & (k < 0.62))
        sizzle = hp(r.normal(0, 1, n), 6000) * 0.25 * np.exp(-np.clip(k - 0.62, 0, None) * 4) * (k >= 0.62) * (r.random(n) < 0.08)
        return np.tanh(1.2 * (suck + sear + sizzle)) * 0.95
    if kind == "grid_surge":     # every light on the island coming on: a chain of relay clunks running away into the distance, then a rising
        n, k = _seg(3.2); x = np.zeros(n)   # mains hum (60 Hz + harmonics) and buzzing lamps
        for j in range(14):
            t0 = j * 0.16; i = int(t0 * SR); m = min(n - i, int(0.2 * SR)); kk = np.arange(m) / SR; g = 1.0 / (1 + j * 0.25)
            x[i:i + m] += g * (np.sin(2 * np.pi * (110 + j * 7) * kk) * np.exp(-kk * 35) + 0.7 * bp(r.normal(0, 1, m), 900, 4000) * np.exp(-kk * 80))
        hum = sum(np.sin(2 * np.pi * 60 * h * k) / h for h in (1, 2, 3, 5, 7)) * 0.35 * np.clip((k - 0.4) / 1.2, 0, 1)
        buzz = bp(r.normal(0, 1, n), 2000, 5000) * 0.12 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 120 * k))) * np.clip((k - 0.6) / 1.0, 0, 1)
        return np.tanh(x + hum + buzz) * 0.85
    if kind == "lens_burst":     # (BIG scare) the face breaking out through the lens: a cascade of thick glass shattering, a deep bell-like ring of
        n, k = _seg(3.0); x = np.zeros(n)   # heavy glass, a white-hot sear under it
        for j in range(160):
            i = int(r.uniform(0, 1.2) ** 1.6 / 1.2 ** 0.6 * SR); m = min(n - i, int(r.uniform(400, 2500))); kk = np.arange(m) / SR
            if m > 0: x[i:i + m] += r.uniform(0.2, 1.0) * np.sin(2 * np.pi * r.uniform(2500, 9000) * kk) * np.exp(-kk * r.uniform(20, 60))
        x += hp(r.normal(0, 1, n), 2500) * np.exp(-k * 6) * 1.2
        ring = sum(a * np.sin(2 * np.pi * f_ * k) * np.exp(-k * d) for f_, d, a in ((196, 0.9, 1.0), (311, 1.2, 0.6), (523, 1.6, 0.4), (740, 2.0, 0.3)))
        thump = lp(r.normal(0, 1, n), 150) * np.exp(-k * 8) * 2.0
        return np.tanh(0.9 * x + ring + thump) * 0.95
    if kind == "lamp_click":     # (quiet final sting) a desk-lamp switch clicking on by itself, a filament tick, a faint rising buzz
        n, k = _seg(1.6)
        click = (np.sin(2 * np.pi * 2400 * k) * np.exp(-k * 160) + hp(r.normal(0, 1, n), 3000) * np.exp(-k * 300)) * 1.0
        tick = np.zeros(n); i = int(0.18 * SR); tick[i:i + 300] = hp(r.normal(0, 1, 300), 5000) * 0.3
        buzz = np.sin(2 * np.pi * 120 * k) * 0.06 * np.clip((k - 0.2) / 0.8, 0, 1)
        return np.tanh(click + tick + buzz) * 0.8
    if kind == "truck_arrive":   # (fake-out) a pickup coming up the point road: engine rising, tires crunching gravel, braking stop
        n, k = _seg(3.0)
        f = 38 + 14 * np.clip(k / 1.6, 0, 1) - 10 * np.clip((k - 2.0) / 0.8, 0, 1)
        eng = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in (1, 2, 3, 4)) * (0.5 + 0.5 * lp(r.normal(0, 1, n), 20) * 3)
        gravel = bp(r.normal(0, 1, n), 1500, 6000) * (r.random(n) < 0.3) * 0.6
        env = np.clip(k / 1.8, 0.05, 1) * np.clip((3.0 - k) / 0.6, 0, 1)
        return np.tanh(1.2 * (eng * 0.6 + gravel) * env) * 0.8
    if kind == "beam_pass":      # texture: the beam passing - a low airy hum that swells and fades (no hit)
        n, k = _seg(2.6)
        x = bp(r.normal(0, 1, n), 200, 1200) * 0.5 + sum(np.sin(2 * np.pi * f_ * k) for f_ in (82.4, 123.5, 164.8)) * 0.25
        return x * np.sin(np.pi * k / 2.6) ** 2 * 0.6
    if kind == "canvas_slide":   # a heavy canvas curtain hauled along a brass rail: fabric hiss + brass rings rattling + a soft stop
        n, k = _seg(1.2)
        hiss = bp(r.normal(0, 1, n), 700, 4000) * np.sin(np.pi * np.clip(k / 0.9, 0, 1)) * 0.8
        rings = np.zeros(n)
        for j in range(int(r.integers(5, 9))):
            i = int(r.uniform(0.05, 0.85) * SR); m = min(n - i, 4000); kk = np.arange(m) / SR
            rings[i:i + m] += np.sin(2 * np.pi * r.uniform(1800, 3200) * kk) * np.exp(-kk * 50) * 0.4
        stop = lp(r.normal(0, 1, n), 300) * np.exp(-np.clip(k - 0.9, 0, None) * 30) * (k >= 0.9)
        return np.tanh(hiss + rings + stop) * 0.75
    if kind == "harbor_bell":    # one distant stroke of the harbor bell (vary with rng); bed5 rings several then cuts one off mid-ring
        n, k = _seg(2.5)
        x = sum(a * np.sin(2 * np.pi * f_ * k + r.uniform(0, 6)) * np.exp(-k * d) for f_, d, a in ((440, 1.2, 1.0), (523, 1.6, 0.5), (1120, 2.4, 0.4), (1490, 3.0, 0.3)))
        return lp(x * (1 + 0.02 * r.normal()), 2500) * 0.6
    if kind == "bolt_slide":     # an old iron bolt shot across a wooden hatch from above: scrape + clunk
        n, k = _seg(0.8)
        scrape = bp(r.normal(0, 1, n), 1000, 5000) * (k < 0.45) * 0.6
        clunk = (np.sin(2 * np.pi * 240 * k) * np.exp(-np.clip(k - 0.45, 0, None) * 30) + lp(r.normal(0, 1, n), 400) * np.exp(-np.clip(k - 0.45, 0, None) * 40)) * (k >= 0.45)
        return np.tanh(scrape + clunk) * 0.8
    if kind == "tape_click":     # a cassette deck PLAY key clunk + the tape hiss starting
        n, k = _seg(1.0)
        return np.tanh(np.sin(2 * np.pi * 900 * k) * np.exp(-k * 90) + lp(r.normal(0, 1, n), 700) * np.exp(-k * 60) + hp(r.normal(0, 1, n), 3000) * 0.05 * (k > 0.08)) * 0.7
    return None

_old_scare_sound_v12 = scare_sound
def scare_sound(kind, rng=None, dist=0.5):
    v = _scare_v12(kind, rng)
    return v if v is not None else _old_scare_sound_v12(kind, rng, dist)
SCARES = SCARES + ("prism_shriek", "lens_grind", "shadow_sear", "grid_surge", "lens_burst", "lamp_click", "truck_arrive", "canvas_slide", "bolt_slide")

def _surf(self, a, b, g=0.25, seed=12):
    """(long005 bed) slow sea surf against rocks: long low swells (8-13 s), foam hiss on each break; chunked, memory-light"""
    rr = np.random.default_rng(seed); t = a
    while t < b:
        per = rr.uniform(8, 13); dur = min(per + 2, b - t + 2); n = int(dur * SR); k = (np.arange(n) / SR).astype(np.float32)
        env = (np.sin(np.pi * np.clip(k / (per * 0.9), 0, 1)) ** 2).astype(np.float32)
        x = (sosfilt(butter(2, 300, "lowpass", fs=SR, output="sos"), rr.standard_normal(n)).astype(np.float32) * 1.6
             + sosfilt(butter(2, [1500, 7000], "bandpass", fs=SR, output="sos"), rr.standard_normal(n)).astype(np.float32) * np.clip((k - per * 0.4) / 1.0, 0, 1) * np.exp(-np.clip(k - per * 0.5, 0, None) * 0.8))
        i = int(t * SR); m = min(n, self.N - i)
        if m > 0: pan = rr.uniform(-0.3, 0.3); self.L[i:i + m] += g * (x * env)[:m] * (1 - pan); self.R[i:i + m] += g * (x * env)[:m] * (1 + pan)
        t += per
Mix.surf = _surf

def _zither(self, a, b, g=0.15, notes=(164.8, 196.0, 246.9, 329.6, 293.7, 220.0, 185.0), seed=3, low=1.0):
    """(long005 bed) sparse plucked zither in E minor (Karplus-Strong strings, long ringing decay), 3-6 notes then long silence"""
    rr = np.random.default_rng(seed); t = a + rr.uniform(0.5, 3)
    while t < b - 3:
        for j in range(int(rr.integers(3, 7))):
            f = notes[int(rr.integers(len(notes)))] * low; dur = 3.5; n = int(dur * SR); P = int(SR / f)
            buf = rr.uniform(-1, 1, P).astype(np.float32); out = np.zeros(n, np.float32)
            for s in range(0, n, P):
                m = min(P, n - s); out[s:s + m] = buf[:m]; buf = (0.5 * (buf + np.roll(buf, -1)) * 0.996).astype(np.float32)
            out = sosfilt(butter(2, 3000, "lowpass", fs=SR, output="sos"), out).astype(np.float32)
            i = int(t * SR); m = min(n, self.N - i)
            if m > 0: pan = rr.uniform(-0.4, 0.4); self.L[i:i + m] += g * out[:m] * (1 - pan); self.R[i:i + m] += g * out[:m] * (1 + pan)
            t += rr.uniform(0.5, 1.4)
        t += rr.uniform(9, 20)
Mix.zither = _zither

# ================================================================ (ep017 THE LAST WASH) new sounds + bed
def _scare_v13(kind, rng=None):
    r = rng or np.random.default_rng(1701)
    def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
    def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
    def hp(x, f): return sosfilt(butter(2, f, "highpass", fs=SR, output="sos"), x)
    if kind == "belt_halt":   # a car-wash conveyor jerking to a stop: heavy chain clank + jolt thump, then the motors winding DOWN to nothing
        n, k = _seg(3.2); x = np.zeros(n)
        clank = sum(np.sin(2 * np.pi * f * k) * np.exp(-k * d) * a for f, d, a in ((140, 9, 1.0), (410, 16, 0.6), (1130, 28, 0.35)))
        x += 1.2 * clank + 0.5 * bp(r.normal(0, 1, n), 700, 3000) * np.exp(-k * 30)
        x += lp(r.normal(0, 1, n), 120) * np.exp(-k * 12) * 3.0
        f = 110 * np.exp(-k * 1.1) + 18; ph = 2 * np.pi * np.cumsum(f) / SR     # motor hum sagging down
        mot = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sign(np.sin(3 * ph)) * 0.3) * np.clip(1 - k / 3.0, 0, 1) ** 1.5
        return np.tanh(x + 0.6 * mot) * 0.9
    if kind == "glass_squeak":   # a fingertip dragged across wet glass: one rubbery stuttering squeak (pitch varies per take via rng)
        d = r.uniform(0.35, 0.7); n, k = _seg(d); f0 = r.uniform(900, 1500)
        f = f0 * (1 + 0.25 * np.sin(2 * np.pi * r.uniform(1.5, 3) * k)); ph = 2 * np.pi * np.cumsum(f) / SR
        stut = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * r.uniform(28, 45) * k))
        x = (np.sin(ph) + 0.4 * np.sin(2 * ph)) * stut * np.sin(np.pi * k / d) ** 0.5
        return np.tanh(1.4 * (x + 0.15 * bp(r.normal(0, 1, n), 2000, 6000))) * 0.6
    if kind == "lock_pops":   # four car door lock posts popping up one after another (front to back): plastic-metal thunk + spring tick
        n, k = _seg(1.2); x = np.zeros(n)
        for j, t0 in enumerate((0.0, 0.11, 0.2, 0.34)):
            i = int(t0 * SR); m = n - i; kk = np.arange(m) / SR; g = (1.0, 0.75, 0.6, 0.45)[j]; fr_ = r.uniform(0.9, 1.15)
            x[i:] += g * (np.sin(2 * np.pi * 220 * fr_ * kk) * np.exp(-kk * 45) + 0.7 * bp(r.normal(0, 1, m), 1500, 5000) * np.exp(-kk * 120)
                          + 0.3 * np.sin(2 * np.pi * 3100 * fr_ * kk) * np.exp(-kk * 80))
        return np.tanh(x * 1.2) * 0.85
    if kind == "squeegee_shriek":   # (scare) a rubber squeegee blade dragged hard over wet glass, juddering up into a shriek, with a
        n, k = _seg(2.4); x = np.zeros(n)   # heavy slap of soaked cloth strips and a low wet thump on the hit
        f = 300 + 1500 * np.clip(k / 0.5, 0, 1) ** 1.6; jud = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (18 + 40 * np.clip(k / 0.5, 0, 1)) * k))
        ph = 2 * np.pi * np.cumsum(f) / SR
        blade = (np.sin(ph) + 0.6 * np.sin(2.02 * ph) + 0.35 * np.sin(3.1 * ph)) * jud * np.exp(-np.clip(k - 0.55, 0, None) * 4.5)
        x += 0.9 * blade
        slap = np.zeros(n)
        for j in range(12):
            i = int(r.uniform(0.0, 0.25) * SR); m = n - i; kk = np.arange(m) / SR
            slap[i:] += r.uniform(0.4, 1.0) * lp(r.normal(0, 1, m), 900) * np.exp(-kk * r.uniform(18, 35))
        x += 1.4 * slap + np.sin(2 * np.pi * 48 * k) * np.exp(-k * 4) * 1.5
        x += 0.35 * hp(r.normal(0, 1, n), 3000) * np.exp(-k * 3)   # water spray hiss
        return np.tanh(x) * 0.95
    return None
_old_scare_sound_v13 = scare_sound
def scare_sound(kind, rng=None, dist=0.5):
    v = _scare_v13(kind, rng)
    return v if v is not None else _old_scare_sound_v13(kind, rng, dist)
SCARES = SCARES + ("belt_halt", "glass_squeak", "lock_pops", "squeegee_shriek")

def _vibes(self, a, b, g=0.15, chords=((207.7, 246.9, 311.1), (185.0, 233.1, 277.2), (164.8, 207.7, 246.9), (155.6, 196.0, 246.9)), seed=7, low=1.0, rate=4.2):
    """(ep017) slow vibraphone with a motor tremolo: soft mallet chords in G# minor every ~4 s, long ringing decays, the
    tremolo rate wobbling; `low` sags the pitch (the reprise), `rate` is the tremolo speed"""
    r = np.random.default_rng(seed); i0, i1, t = _seg_t(self, a, b, 0.0); n = i1 - i0; out = np.zeros(n, np.float32)
    tt = a + 0.3; j = 0
    while tt < b - 1.0:
        for q, f in enumerate(chords[j % len(chords)]):
            s = tt + q * r.uniform(0.02, 0.12); kk = t - s; on = kk >= 0
            f2 = f * low * (1 + r.uniform(-0.002, 0.002))
            tone = (np.sin(2 * np.pi * f2 * kk) + 0.25 * np.sin(2 * np.pi * 4.0 * f2 * kk) * np.exp(-np.clip(kk, 0, None) * 6)) * np.exp(-np.clip(kk, 0, None) * 0.55)
            out += (tone * on * r.uniform(0.6, 1.0)).astype(np.float32)
        tt += r.uniform(3.6, 5.0); j += 1
    trem = 1 - 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * (rate + 0.4 * np.sin(2 * np.pi * 0.05 * t)) * t))
    out = out * trem * _env_seg(t, a, b, 0.8, 1.5) * g
    self.L[i0:i1] += out.astype(np.float32); self.R[i0:i1] += (out * 0.85).astype(np.float32)
Mix.vibes = _vibes

def _wash_spray(self, a, b, g=0.2, seed=5, dryer=False):
    """(ep017) inside a car wash tunnel: high-pressure water jets hissing and drumming on a car roof, the low thrum of the brush
    motors; dryer=True adds the roaring blower"""
    r = np.random.default_rng(seed); i0, i1, t = _seg_t(self, a, b, 0.0); n = i1 - i0
    jets = self.bp(self.noise(n), 1800, 8000) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.7 * t + seed))
    drum = self.lp(self.noise(n), 400) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.3 * t)))
    thrum = np.sin(2 * np.pi * 58 * t) * 0.25 + np.sin(2 * np.pi * 116 * t) * 0.1
    x = jets * 0.6 + drum * 0.8 + thrum
    if dryer: x += self.bp(self.noise(n), 200, 1500) * 1.4
    x = x * _env_seg(t, a, b, 0.2, 0.25) * g
    self.L[i0:i1] += x.astype(np.float32); self.R[i0:i1] += (x * 0.95).astype(np.float32)
Mix.wash_spray = _wash_spray
