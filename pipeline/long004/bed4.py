"""Long #4 THE LAST LOAD: sound bed + effects. Memory-light (segment-based) for a ~28 min mix.
Bed palette (new): freezing rain on the house + a low F drone + sparse, slow REED-ORGAN (harmonium) swells in F minor, long silences between.
Effects (all new, see sound_cues.md): hanger_swarm, dolly_squeal, wardrobe_creak, wardrobe_slam, rolldoor_crash, dolly_thunk, hanger_burst, door_drift, phone buzz."""
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi
from mix import SR

def _seg(dur): n = int(dur * SR); return n, (np.arange(n) / SR).astype(np.float32)
def _bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x).astype(np.float32)
def _lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x).astype(np.float32)
RNG = np.random.default_rng(404)
def _noise(n): return RNG.standard_normal(n).astype(np.float32)

def add_at(m, s, x, g=1.0, pan=0.0):
    i = int(s * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), m.N - i)
    if n > 0: m.L[i:i + n] += g * x[:n] * (1 - pan) ** 0.5; m.R[i:i + n] += g * x[:n] * (1 + pan) ** 0.5

# ---------------------------------------------------------------- bed
def rain(m, a, b, g, lo=900, hi=6500, pan=0.15):
    """steady rain hiss + low roof rumble, built in chunks with filter state carried over"""
    sos1 = butter(2, [lo, hi], "bandpass", fs=SR, output="sos"); sos2 = butter(2, 260, "lowpass", fs=SR, output="sos")
    z1 = sosfilt_zi(sos1) * 0; z2 = sosfilt_zi(sos2) * 0
    i0, i1 = int(a * SR), min(m.N, int(b * SR))
    for c0 in range(i0, i1, 2_000_000):
        c1 = min(i1, c0 + 2_000_000); nz = _noise(c1 - c0); t = (np.arange(c0, c1) / SR).astype(np.float32)
        h, z1 = sosfilt(sos1, nz, zi=z1); r, z2 = sosfilt(sos2, _noise(c1 - c0), zi=z2)
        env = np.clip((t - a) / 3, 0, 1) * np.clip((b - t) / 3, 0, 1) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.07 * t))
        x = ((0.7 * h + 1.6 * r) * env * g).astype(np.float32)
        m.L[c0:c1] += x * (1 - pan) ** 0.5; m.R[c0:c1] += x * (1 + pan) ** 0.5

def reed(m, s, dur, freqs, g=0.06):
    """a slow reed-organ chord: swell in, hold, fade; slightly detuned reeds beating"""
    n, t = _seg(dur); x = np.zeros(n, np.float32)
    for f in freqs:
        for k in range(1, 9):
            for det in (-0.7, 0.6):
                x += np.sin(2 * np.pi * (f * k + det * k * 0.5) * t + k).astype(np.float32) / (k ** 1.25)
    env = np.clip(t / (dur * 0.4), 0, 1) ** 1.5 * np.clip((dur - t) / (dur * 0.35), 0, 1) ** 1.2
    trem = 0.85 + 0.15 * np.sin(2 * np.pi * 4.6 * t)
    x = _lp(x, 1400) * env * trem
    add_at(m, s, x / (np.max(np.abs(x)) + 1e-6), g, -0.1)

# ---------------------------------------------------------------- effects
def buzz(m, s, g=0.25):
    for o in (0, 0.22):
        n, t = _seg(0.16); add_at(m, s + o, _bp(_noise(n), 140, 260) * np.sin(np.pi * t / 0.16), g)

def hangers(n_, spread, rng, lo=1800, hi=5200):
    """wire hangers knocking together: many short bright inharmonic tings"""
    n, t = _seg(spread + 0.8); x = np.zeros(n, np.float32)
    for _ in range(n_):
        o = int(rng.uniform(0, spread) * SR); kk = t[: n - o]; fs = rng.uniform(lo, hi, 3)
        x[o:] += sum(np.sin(2 * np.pi * fi * kk + rng.uniform(0, 6)) for fi in fs) * np.exp(-kk * rng.uniform(10, 24)) * rng.uniform(0.3, 1.0)
    return x / (np.max(np.abs(x)) + 1e-6)

def hanger_swarm(m, s, g=0.6):
    """early scare: a rack of coats lurches, dozens of wire hangers jangle at once, then keep swinging"""
    rng = np.random.default_rng(11)
    add_at(m, s, hangers(40, 0.35, rng), g)
    add_at(m, s + 0.3, hangers(18, 2.2, rng), g * 0.35, 0.2)
    n, t = _seg(0.6); add_at(m, s, _lp(_noise(n), 500) * np.exp(-t * 12), g * 0.9)        # the wooden rack foot thumping the truck floor

def tinkle(m, s, dur=2.5, g=0.08, seed=3):
    add_at(m, s, hangers(int(dur * 2.5), dur, np.random.default_rng(seed), 2400, 3600), g, 0.25)

def dolly_squeal(m, s, g=0.45):
    """fake-out: the bad-wheel dolly rolling down the sloped hall: a rhythmic metal squeal + rumble of hard wheels on boards"""
    n, t = _seg(2.0); rot = 0.5 + 0.5 * np.sin(2 * np.pi * (2.2 + 1.2 * t) * t)
    f = 1650 + 260 * np.sin(2 * np.pi * 0.9 * t) + 80 * np.sin(2 * np.pi * 7 * t)
    sq = np.sin(2 * np.pi * np.cumsum(f) / SR).astype(np.float32) * rot ** 3
    rum = _lp(_noise(n), 220) * 1.4
    env = np.clip(t / 0.15, 0, 1) * np.clip((2.0 - t) / 0.5, 0, 1)
    add_at(m, s, (0.5 * sq + rum) * env, g, 0.3)
    n2, t2 = _seg(0.4); add_at(m, s + 1.75, _lp(_noise(n2), 400) * np.exp(-t2 * 18), g * 0.8, 0.3)   # it bumps the wall

def wardrobe_creak(m, s, g=0.4):
    """the nailed door forced open: slow low stick-slip groan of old walnut on dry hinges"""
    n, t = _seg(2.4); rng = np.random.default_rng(5)
    f = 95 + 40 * np.sin(2 * np.pi * 0.35 * t) + 12 * np.cumsum(rng.normal(0, 1, n)) / np.sqrt(n)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 6.5 * t)) ** 2
    add_at(m, s, _bp(x.astype(np.float32), 120, 1600) * np.sin(np.pi * t / 2.4), g)

def wardrobe_slam(m, s, g=0.8):
    n, t = _seg(1.2)
    x = _lp(_noise(n), 900) * np.exp(-t * 20) + 0.9 * np.sin(2 * np.pi * (70 + 50 * np.exp(-t * 14)) * t) * np.exp(-t * 4)
    add_at(m, s, x, g)
    add_at(m, s + 0.05, hangers(10, 0.4, np.random.default_rng(8)), g * 0.25)              # the coats inside rattle

def rolldoor_crash(m, s, g=0.8):
    """the truck's roll-up door comes down by itself: slat rattle accelerating, then a metal slam"""
    n, t = _seg(1.6); x = np.zeros(n, np.float32); rng = np.random.default_rng(9)
    tt = 0.0; step = 0.07
    while tt < 0.9:
        o = int(tt * SR); kk = t[: n - o]; x[o:] += _bp(_noise(n - o), 600, 3000) * np.exp(-kk * 60) * 0.6; tt += step; step = max(0.018, step * 0.9)
    o = int(0.95 * SR); kk = t[: n - o]
    x[o:] += (_bp(_noise(n - o), 300, 5000) * np.exp(-kk * 6) * 1.2 + np.sin(2 * np.pi * 52 * kk) * np.exp(-kk * 5) + sum(np.sin(2 * np.pi * f * kk) for f in (430, 611, 977)) * np.exp(-kk * 3) * 0.25)
    add_at(m, s - 0.95, x, g, -0.2)

def dolly_thunk(m, s, g=0.35, k=0):
    """the loaded dolly dropping one stair: wheels + heavy load thunk (each one a slightly different take)"""
    n, t = _seg(0.5); f = 58 + 9 * (k % 3)
    add_at(m, s, np.sin(2 * np.pi * f * t) * np.exp(-t * 11) + 0.4 * _lp(_noise(n), 700 + 120 * (k % 4)) * np.exp(-t * 30), g)

def hanger_burst(m, s, g=1.0):
    """BIG scare: the nailed doors bang an inch and a mass of wire fingers/hangers clatters out with the face"""
    n, t = _seg(2.2); rng = np.random.default_rng(7)
    wood = _lp(_noise(n), 600) * np.exp(-t * 14) * 1.2 + np.sin(2 * np.pi * (55 + 40 * np.exp(-t * 9)) * t) * np.exp(-t * 3.0)
    add_at(m, s, wood, g); add_at(m, s, hangers(30, 0.55, rng), 0.6 * g)
    add_at(m, s + 0.02, _bp(_noise(n), 400, 7000) * np.exp(-t * 4), g * 0.4)

def door_drift(m, s, g=0.25):
    """final sting: an unnailed wardrobe door drifting open on its own: a thin, very slow hinge whine, then a single wire tick"""
    n, t = _seg(3.2); f = 620 + 140 * t + 30 * np.sin(2 * np.pi * 1.3 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR).astype(np.float32) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)) ** 4
    add_at(m, s, _bp(x, 400, 3000) * np.sin(np.pi * t / 3.2), g)
    tinkle(m, s + 3.0, 0.5, g * 0.6, 21)

def heartbeat(m, a, b, g=0.4):
    s = a
    while s < b:
        for off, gg in ((0, 0.9), (0.18, 0.6)):
            n, t = _seg(0.19); add_at(m, s + off, np.sin(2 * np.pi * 52 * t) * np.exp(-t * 18), g * gg)
        s += max(0.55, 0.95 - 0.04 * (s - a))

def boom(m, s, g=0.6):
    n, t = _seg(3.0); add_at(m, s, np.sin(2 * np.pi * (36 + 70 * np.exp(-t * 8)) * t) * np.exp(-t * 2), g)

# ---------------------------------------------------------------- the cue sheet
def build(m, G):
    L, E = G["L"], G["E"]; DUR, END0, TITLE = G["DUR"], G["END0"], G["TITLE"]
    SC = {k: G[k] for k in ("SC_EARLY", "SC_FAKE", "SC_OPEN", "SC_SLAM", "SC_ROLL", "SC_BIG", "SC_DRIFT")}
    LINES = G["LINES"]
    DAWN = L(238)
    m.drone(43.65, 0.26, gaps=[(TITLE[0], TITLE[1], 0.4), (SC["SC_ROLL"], SC["SC_ROLL"] + 2, 1.4), (SC["SC_BIG"] - 6, SC["SC_BIG"] + 3, 1.5), (DAWN, END0, 0.55), (END0, DUR, 0.35)])
    # freezing rain on the house all night (louder for the hook's footage and the exterior stretches), dripping after dawn
    rain(m, 0, DAWN + 4, 0.035)
    for a, b in ((L(10), E(13)), (L(28), E(30)), (L(55), E(57)), (L(91), E(91)), (L(156), E(160)), (L(241), E(241)), (L(247), E(250))):
        rain(m, a, b + 1, 0.04 if a < DAWN else 0.015, 600, 7000, -0.15)
    for k, s in enumerate(np.arange(DAWN + 2, L(247), 1.7)):                                  # ice dripping off the porch rail (narrated)
        n, t = _seg(0.15); add_at(m, s + 0.3 * np.sin(k), np.sin(2 * np.pi * (1500 + 90 * (k % 5)) * t) * np.exp(-t * 40), 0.04, 0.3)
    # reed organ swells in the quiet stretches (never across a scare)
    FM = [(87.31, 103.83, 130.81), (69.30, 103.83, 138.59), (77.78, 116.54, 155.56), (87.31, 110.0, 130.81), (65.41, 98.0, 130.81)]
    marks = [L(8), L(21), L(31), L(47), L(66), L(80), L(93), L(115), L(137), L(166), L(178), L(200), L(214), L(242), L(250), L(258)]
    scs = sorted(SC.values())
    for j, s in enumerate(marks):
        dur = 11.0 + 3 * (j % 3)
        if any(s - 1 < x < s + dur + 1 for x in scs): continue
        reed(m, s, dur, FM[j % len(FM)], 0.05 if j % 2 else 0.065)
    # texts arriving (the client only ever texts)
    for i, ln in enumerate(LINES):
        if ln[4] == "text": buzz(m, L(i) - 0.2, 0.22)
    # the hook: Kasia's footage, hangers barely touching up where the fourth carrier is
    tinkle(m, L(3) + 0.5, 3.0, 0.06, 1); tinkle(m, L(4) + 0.8, 2.5, 0.07, 2)
    # early scare: the coat rack in the truck
    heartbeat(m, SC["SC_EARLY"] - 5.0, SC["SC_EARLY"] - 0.2, 0.3)
    hanger_swarm(m, SC["SC_EARLY"], 0.65)
    tinkle(m, L(60) + 0.3, 3.0, 0.07, 4)                                                       # its coats still swinging, strapped down
    # fake-out: the dolly rolls down the hall
    heartbeat(m, SC["SC_FAKE"] - 4.0, SC["SC_FAKE"] - 0.3, 0.3)
    dolly_squeal(m, SC["SC_FAKE"], 0.45)
    # the inch gap, then the wardrobe opened, then slammed
    tinkle(m, L(109) + 0.5, 2.5, 0.05, 6); tinkle(m, L(111) + 0.4, 2.0, 0.06, 7)
    heartbeat(m, SC["SC_OPEN"] - 5.0, SC["SC_OPEN"] - 0.2, 0.35)
    wardrobe_creak(m, SC["SC_OPEN"], 0.4)
    wardrobe_slam(m, SC["SC_SLAM"], 0.8)
    # doors lock: the roll door crashes down
    heartbeat(m, SC["SC_ROLL"] - 4.0, SC["SC_ROLL"] - 1.2, 0.3)
    rolldoor_crash(m, SC["SC_ROLL"], 0.75)
    # 3:12 AM couch again (hangers up at the top end)
    tinkle(m, L(170) + 0.5, 3.0, 0.06, 8)
    # Benny on the stairs with the dolly
    for k, s in enumerate(np.arange(L(186) + 0.4, E(189), 1.25)): dolly_thunk(m, s, 0.3, k)
    # Wendell carries it back up: each step heavier
    for k, s in enumerate(np.arange(L(210) + 0.5, E(212), 1.6)): dolly_thunk(m, s, 0.22 + 0.02 * min(k, 8), k + 2)
    # the last hour: silence, then the big scare
    heartbeat(m, SC["SC_BIG"] - 7.0, SC["SC_BIG"] - 0.15, 0.45)
    hanger_burst(m, SC["SC_BIG"], 1.0)
    # final sting
    door_drift(m, SC["SC_DRIFT"], 0.28)
    boom(m, TITLE[0] - 0.05, 0.5)
