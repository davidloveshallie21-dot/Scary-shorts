"""Episode 6: Dryer Nine (cartoon style). Structure: mid-story FAKE-OUT scare (sweater, 32s) then the REAL scare near the end (74s), creepy morning epilogue."""
import sys, math, numpy as np, cv2
import toonkit as K
from toonkit import W, H, ease, lerp, cam, blend, paste, shake, fade
import ep6art as A
TL, SUBS = K.build_subs("ep6vo/timeline.json"); END0 = 86.4; DUR = TL["total"] + 0.6
FAKE0, FAKE1 = 31.9, 33.4
SCARE0, SCARE1 = 74.3, 76.4
TINT = (0.78, 0.88, 0.95)

def pc(lay, cx, cy, vw): return cam(lay, cx, cy, vw)[0]

def drum_ang(t, t0, spin=2.2):  # spin-up from t0
    if t < t0: return 0.0
    d = t - t0; return spin * (d * d / 2 if d < 1 else 0.5 + (d - 1))

def dryer(t, ang=0.0, items=(), base=None, dark=1.0, inner=None, rattle=0.0):
    lay = (base if base is not None else A.DRY).copy()
    A.porthole(lay, A.DRC, A.DRR, ang, items, dark, inner)
    return lay

def flash_face(sub):
    rgb, m = A.tangle(1.1); return paste(sub, rgb, m, sub.shape[1] / 2 - 550 * 0.62, sub.shape[0] / 2 - 600 * 0.62, 0.62)

def eyes_in_dark(op, blink=False):
    def f(sub):
        if op <= 0: return sub
        n = sub.shape[0]; ov = sub.copy()
        for ex in (-0.16, 0.16):
            c = (int(n / 2 + ex * n), int(n * 0.55))
            if blink: cv2.line(ov, (c[0] - 34, c[1]), (c[0] + 34, c[1]), (200, 200, 190), 5, cv2.LINE_AA)
            else:
                cv2.ellipse(ov, c, (34, 20), 0, 0, 360, (214, 214, 200), -1, cv2.LINE_AA); cv2.circle(ov, c, 9, (8, 6, 8), -1, cv2.LINE_AA)
        return cv2.addWeighted(sub, 1 - op, ov, op, 0)
    return f

def nina_at(lay, x, y, sc, *a, rot=0.0, alpha=1.0, flip=False):
    rgb, m = A.nina(*a)
    if flip: rgb, m = rgb[:, ::-1].copy(), m[:, ::-1].copy()
    return paste(lay, rgb, m, x, y, sc, rot, alpha)

def blink(t, *ts): return any(s <= t < s + 0.13 for s in ts)

def render(t):
    tint = TINT; red = 0.0
    if t < 3.0:  # hook: dryer nine, cord hanging loose, a face flickers in the glass
        u = ease(t / 3.0); lay = dryer(t, 0, inner=flash_face if 1.15 < t < 1.3 else None)
        fr = pc(lay, lerp(760, 680, u), lerp(1500, 1050, u), lerp(1000, 860, u))
        if t < 0.3: fr = fade(fr, t / 0.3)
        if 1.15 < t < 1.3: fr = np.roll(fr, 18, axis=1)
    elif t < 6.0:  # it starts to spin
        u = ease((t - 3.0) / 3.0); ang = drum_ang(t, 3.6)
        lay = dryer(t, ang, A.tumble_items(ang, A.DRR) if t > 3.6 else A.tumble_items(0, A.DRR))
        s = shake(t, 6 * min(1, max(0, t - 4))); fr = pc(lay, 648 + s[0], 1150 + s[1], lerp(1100, 760, u))
    elif t < 9.0:  # the laundromat, wide
        u = ease((t - 6.0) / 3.0); lay = A.LAUND_L.copy()
        lay = nina_at(lay, 500, 1150, 1.0, "idle", "closed" if blink(t, 7.6) else "half", "closed", (-0.5, 0.6))
        fr = pc(lay, lerp(1000, 810, u), 1440, 1620)
    elif t < 11.8:
        u = ease((t - 9.0) / 2.8); lay = A.LAUND_L.copy()
        lay = nina_at(lay, 500, 1150, 1.0, "idle", "closed" if blink(t, 10.4) else "open", "closed", (0.2, 0.2))
        fr = pc(lay, lerp(820, 880, u), lerp(1700, 1640, u), lerp(1100, 900, u))
    elif t < 15.0:  # the note
        u = ease((t - 11.8) / 3.2); fr = pc(dryer(t), lerp(560, 620, u), lerp(1700, 1920, u), lerp(1100, 800, u))
    elif t < 17.7:  # she thought it was a joke
        u = ease((t - 15.0) / 2.7); lay = A.LAUND_L.copy()
        late = t > 16.4
        lay = nina_at(lay, 500, 1150, 1.0, "idle", "wide" if late else ("closed" if blink(t, 15.6) else "half"), "closed" if late else "smile", (1.0, -0.2) if late else (-0.3, 0.3))
        fr = pc(lay, 880, lerp(1680, 1640, u), lerp(800, 680, u))
    elif t < 20.2:  # THUMP THUMP THUMP
        ang = drum_ang(t, 15.0, 2.6); jolt = sum(max(0, 1 - (t - s) / 0.25) for s in (17.95, 18.55, 19.15) if t >= s)
        lay = dryer(t, ang, A.tumble_items(ang, A.DRR, (3, 4)))
        s = shake(t, 22 * jolt + 3); fr = pc(lay, 648 + s[0], 1150 + s[1], lerp(1000, 900, ease((t - 17.7) / 2.5)))
    elif t < 22.6:  # she turns toward it
        u = ease((t - 20.2) / 2.4); lay = A.LAUND_L.copy(); ang = drum_ang(t, 15.0, 2.6)
        cx, cy, r = A.PH_L[8]; A.porthole(lay, (cx, cy), int(r), ang, A.tumble_items(ang, int(r), (3, 4)))
        lay = nina_at(lay, 500, 1150, 1.0, "idle", "wide", "open", (1.0, -0.6))
        fr = pc(lay, lerp(900, 1180, u), lerp(1500, 1250, u), lerp(1500, 1150, u))
    elif t < 25.6:  # behind the machine: unplugged
        u = ease((t - 22.6) / 3.0); fr = pc(A.BEHIND, lerp(840, 820, u), lerp(900, 1780, u), lerp(900, 1000, u)); tint = (0.74, 0.84, 0.92)
    elif t < 28.5:  # and the drum kept turning
        u = ease((t - 25.6) / 2.9); ang = drum_ang(t, 15.0, 2.6)
        fr = pc(dryer(t, ang, A.tumble_items(ang, A.DRR, (3, 4))), lerp(648, 660, u), lerp(1250, 1160, u), lerp(1296, 1000, u))
    elif t < FAKE0:  # face to the glass
        u = ease((t - 28.5) / 3.4); ang = drum_ang(t, 15.0, 2.6) if t < 30.5 else drum_ang(30.5, 15.0, 2.6)
        lay = dryer(t, ang, A.tumble_items(ang, A.DRR, (3, 4)))
        lay = nina_at(lay, 640, 460, 1.3, "idle", "closed" if blink(t, 29.4) else "open", "closed", (-1.0, 0.2))
        fr = pc(lay, lerp(900, 830, u), lerp(1100, 1060, u), lerp(1100, 860, u))
    elif t < FAKE1:  # FAKE-OUT: something slams the glass
        u = (t - FAKE0) / (FAKE1 - FAKE0); hit = min(1.0, max(0.0, (t - 32.05) / 0.12))
        rgb, m = A.sweater(); sc = lerp(0.25, 0.95, ease(hit))
        lay = dryer(t, 0, [(rgb, m, 0, 0, sc, 6 * (1 - hit))] if t > 31.95 else [])
        s = shake(t, 30 * max(0, 1 - (t - 32.05) / 0.9)) if t > 32.05 else (0, 0)
        fr = pc(lay, 648 + s[0], 1150 + s[1], 900)
        if 32.05 <= t < 32.12: fr = cv2.add(fr, np.full_like(fr, 170))
        red = 0.25 * max(0, 1 - u)
    elif t < 35.1:  # she screams
        u = (t - FAKE1) / 1.7; lay = A.LAUND_L.copy()
        lay = nina_at(lay, 500, 1150 + 80 * ease(u), 1.0, "scared", "wide", "gasp", (0, -0.2), rot=lerp(0, -8, ease(u)))
        s = shake(t, 14 * max(0, 1 - u)); fr = pc(lay, 880 + s[0], 1700 + s[1], 800)
    elif t < 38.4:  # then she laughs
        u = ease((t - 35.1) / 3.3); lay = A.LAUND_L.copy()
        if t < 36.0: a = ("scared", "wide", "gasp", (0, 0))
        elif t < 37.3: a = ("idle", "happy", "laugh", (0, 0))
        else: a = ("idle", "half", "smile", (-0.8, 0.4))
        lay = nina_at(lay, 500, 1150 + (6 * math.sin(t * 20) if 36 < t < 37.3 else 0), 1.0, *a)
        fr = pc(lay, 880, lerp(1660, 1620, u), lerp(760, 820, u))
    elif t < 42.6:  # just a sweater
        u = ease((t - 38.4) / 4.2); rgb, m = A.sweater()
        lay = dryer(t, 0, [(rgb, m, 0, 0, 0.95, 0)])
        fr = pc(lay, 648, lerp(1150, 1080, u), lerp(1150, 820, u))
    elif t < 46.6:  # slides down the glass
        u = ease((t - 43.6) / 2.8); rgb, m = A.sweater()
        lay = dryer(t, 0, [(rgb, m, 0, 600 * u, 0.95, 4 * u)], dark=lerp(1.0, 0.5, u))
        fr = pc(lay, 648, 1150, lerp(900, 760, ease((t - 42.6) / 4))); tint = (0.74, 0.84, 0.92)
    elif t < 50.0:  # something blinked
        u = ease((t - 46.6) / 3.4); op = ease((t - 47.7) / 1.0)
        lay = dryer(t, 0, dark=0.35, inner=eyes_in_dark(op, blink(t, 48.95)))
        fr = pc(lay, 648, 1150, lerp(900, 640, u)); tint = (0.7, 0.8, 0.9)
    elif t < 52.6:  # the door clicks open
        u = ease((t - 50.3) / 1.4); lay = dryer(t, 0, dark=0.35, inner=eyes_in_dark(1.0))
        if t > 50.3:
            cx, cy = A.DRC; R = 470; crop = lay[cy - R:cy + R, cx - R:cx + R].copy()
            mk = np.zeros((2 * R, 2 * R), np.float32); cv2.circle(mk, (R, R), R, 1.0, -1, cv2.LINE_AA)
            hole = lay.copy(); cv2.circle(hole, (cx, cy), 410, (8, 8, 10), -1, cv2.LINE_AA)
            sub = eyes_in_dark(1.0)(np.full((820, 820, 3), 8, np.uint8)); hm = np.zeros((820, 820), np.float32); cv2.circle(hm, (410, 410), 405, 1, -1, cv2.LINE_AA)
            hole[cy - 410:cy + 410, cx - 410:cx + 410] = blend(hole[cy - 410:cy + 410, cx - 410:cx + 410], sub, hm)
            k = max(0.08, math.cos(u * 1.35)); wdt = max(8, int(2 * R * k))
            dc = cv2.resize(crop, (wdt, 2 * R)); dm = cv2.resize(mk, (wdt, 2 * R)) * 0.98
            x0 = cx - R; hole[cy - R:cy + R, x0:x0 + wdt] = blend(hole[cy - R:cy + R, x0:x0 + wdt], dc, dm); lay = hole
        s = shake(t, 8) if 50.3 < t < 50.5 else (0, 0)
        fr = pc(lay, 648 + s[0], 1150 + s[1], lerp(1000, 1180, ease((t - 50.0) / 2.6))); tint = (0.72, 0.82, 0.92)
    elif t < 57.9:  # the sock hand crawls toward her shoes
        u = (t - 52.6) / 5.3; lay = A.FLOORS.copy(); rgb, m = A.sock_hand(int(t * 4) % 2)
        lay = paste(lay, rgb, m, lerp(-380, 320, ease(u)), lerp(600, 760, ease(u)) + 10 * math.sin(t * 8), 0.95, rot=lerp(10, -4, u))
        if t < 55.2: fr = pc(lay, lerp(560, 640, ease(u * 2)), 1100, 1296)
        else: v = ease((t - 55.2) / 2.7); fr = pc(lay, lerp(600, 720, v), lerp(1050, 1100, v), lerp(1150, 1000, v))
        tint = (0.72, 0.84, 0.92)
    elif t < 62.3:  # she runs; lights die row by row
        n_off = sum(1 for s0 in (59.9, 60.6, 61.3) if t > s0)
        if 59.6 < t < 59.9 and int(t * 30) % 2: n_off = 0.6
        u = ease((t - 57.9) / 4.4); lay = A.laund_lights(n_off)
        lay = nina_at(lay, lerp(1100, 300, u), 1150 + 25 * abs(math.sin(t * 9)), 1.0, "scared", "wide", "gasp", (-1, 0), rot=6 * math.sin(t * 9))
        fr = pc(lay, lerp(1150, 650, u), 1500, 1500)
    elif t < 65.2:  # every dryer begins to spin
        u = ease((t - 62.3) / 2.9); lay = A.ROW.copy()
        for i, (cx, cy, r) in enumerate(A.ROWP):
            st = 62.6 + 0.18 * (len(A.ROWP) - i); ang = drum_ang(t, st, 3.0)
            A.porthole(lay, (cx, cy), r, ang, A.tumble_items(ang + i, r, (i % 5, (i + 2) % 5)) if t > st else [], 0.85)
        s = shake(t, 4); fr = pc(lay, lerp(420, 560, u) + s[0], 1050 + s[1], lerp(1150, 950, u)); tint = (0.85, 0.95, 1.0)
    elif t < SCARE0:  # the reflection
        lay = A.FRONT.copy(); refl = A.FRONT.copy()
        ta = ease((t - 68.4) / 3.0); g = 1.0 + 0.45 * ease((t - 73.7) / 0.5)
        if ta > 0:
            rgb, m = A.tangle(g, "closed" if blink(t, 72.6) else "open"); refl = paste(refl, rgb, m, 520, 380, 0.75, alpha=ta)
        refl = nina_at(refl, 120, 560, 0.95, "idle", "wide" if t > 70.6 else "open", "closed" if t < 72.0 else "open", (0.3, 0) if t < 70.6 else (1.0, 0), flip=True)
        lay = blend(lay, refl, A.GLASS_M * 0.62)
        if t < 68.6: u = ease((t - 65.2) / 3.4); fr = pc(lay, lerp(648, 600, u), lerp(1150, 1000, u), lerp(1296, 1050, u))
        elif t < 71.8: u = ease((t - 68.6) / 3.2); fr = pc(lay, lerp(520, 640, u), lerp(1060, 1000, u), lerp(940, 860, u))
        else: u = ease((t - 71.8) / 2.5); fr = pc(lay, lerp(690, 710, u), lerp(960, 920, u), lerp(980, 820, u))
        tint = (0.8, 0.8, 0.96)
    elif t < SCARE1:  # REAL SCARE
        u = (t - SCARE0) / (SCARE1 - SCARE0); bg = fade(pc(A.FRONT, 648, 1000, 800), 0.35)
        rgb, m = A.tangle(1.5); sc = lerp(0.9, 2.1, ease(min(1, u * 3.5))); sx, sy = shake(t, 30 * (1 - u * 0.6))
        fr = paste(bg, rgb, m, W / 2 - 550 * sc + sx, H * 0.42 - 600 * sc + sy + 300 * (1 - min(1, u * 3.5)), sc, rot=5 * math.sin(t * 11))
        fr = fr.copy(); fr[..., 0] = np.roll(fr[..., 0], 16, axis=1); fr[..., 2] = np.roll(fr[..., 2], -16, axis=1)
        if u < 0.04: fr = cv2.add(fr, np.full_like(fr, 210))
        r = np.random.default_rng(int(t * 30))
        for _ in range(3):
            y = int(r.integers(0, H - 60)); hh = int(r.integers(8, 50)); fr[y:y + hh] = np.roll(fr[y:y + hh], int(r.integers(-80, 80)), axis=1)
        red = 0.3 * (1 - u)
        if t > SCARE1 - 0.25: fr = fade(fr, (SCARE1 - t) / 0.25)
    elif t < 80.0:  # morning
        u = ease((t - 76.4) / 3.6); ang = drum_ang(t, 70.0, 1.8)
        lay = dryer(t, ang, A.tumble_items(ang, A.DRR, (0,), yellow=True, scale=1.1), base=A.DRY_M)
        fr = pc(lay, 648, lerp(1250, 1150, u), lerp(1296, 1100, u)); tint = (1.0, 0.94, 0.82)
        if t < 77.4: fr = fade(fr, (t - 76.4) / 1.0)
    elif t < 83.8:
        u = ease((t - 80.0) / 3.8); ang = drum_ang(t, 70.0, 1.8)
        lay = dryer(t, ang, A.tumble_items(ang, A.DRR, (0, 2), yellow=True, scale=1.1), base=A.DRY_M)
        fr = pc(lay, lerp(640, 660, u), lerp(1150, 1170, u), lerp(1000, 760, u)); tint = (1.0, 0.94, 0.82)
    elif t < END0:  # missing socks... and it is still in there
        u = ease((t - 83.8) / 2.6); lay = A.DRY_M.copy(); rgb, m = A.tangle(1.0 + 0.3 * u, "closed" if t < 84.8 else "open")
        A.porthole(lay, A.DRC, A.DRR, 0.4, [(rgb, m, 0, 120, 0.5, 0)], 0.6)
        fr = pc(lay, 648, lerp(1180, 1170, u), lerp(900, 700, u)); tint = (0.96, 0.9, 0.84)
    else:
        return K.finish(K.end_card(t - END0, ("Where do the missing", "socks go?", "New story every night.")), t)
    fr = K.grade(fr, tint=tint, red=red)
    for s0 in (6.0, 11.8, 15.0, 17.7, 22.6, 25.6, 28.5, 35.1, 38.4, 46.6, 52.6, 57.9, 62.3, 65.2, 80.0, 83.8):
        if s0 <= t < s0 + 0.22: fr = fade(fr, (t - s0) / 0.22)
    if END0 - 0.4 < t < END0: fr = fade(fr, (END0 - t) / 0.4)
    show = not (FAKE0 <= t < 33.8 or SCARE0 - 0.05 <= t < SCARE1 + 0.1)
    return K.finish(fr, t, SUBS if show else None)

SCENES = [(0, 11.8), (11.8, 22.6), (22.6, 35.1), (35.1, 46.6), (46.6, 57.9), (57.9, 65.2), (65.2, 76.4), (76.4, END0), (END0, DUR)]

def audio():
    from mix import Mix
    m = Mix(DUR, 6); t = m.t
    m.drone(52, 0.45, gaps=[(FAKE0, 33.0, 0.3), (SCARE0, SCARE1, 1.4), (76.4, 83.8, 0.35), (END0, DUR, 0.4)])
    m.buzz(0.5, 60.6, 0.035)  # fluorescent hum until the lights die
    # dryer hum + tumbling thumps whenever the drum turns
    hum = np.sin(2 * np.pi * 58 * t) + 0.5 * m.lp(m.noise(), 300)
    for a, b, g in ((3.6, 31.0, 0.10), (62.6, 65.2, 0.16), (76.4, 83.8, 0.09)): m.add(hum * m.env(a, b, 0.6, 0.4), g)
    for s in np.arange(4.4, 30.5, 0.62):
        if not (17.7 < s < 19.6): m.thud(s, 0.18, 60)
    for s in (17.95, 18.55, 19.15): m.thud(s, 0.75, 50); m.knock(s, 1, 0, 0.3)
    for s in np.arange(62.8, 65.1, 0.21): m.thud(s, 0.16, 60 + 20 * m.rng.random())
    for s in np.arange(77.0, 83.6, 0.7): m.thud(s, 0.12, 60)
    m.whoosh(1.1, 0.3, 0.3); m.sting(1.15, 1.45, 0.18)
    m.heartbeat(28.6, 31.9, 0.5)
    m.sting(32.05, 32.9, 0.45); m.thud(32.05, 0.95, 40); m.boom(32.05, 0.7); m.scream_burst(32.05, 32.5, 0.25)
    m.riser(29.5, 31.95, 0.08)
    m.whisper_tex(47.0, 50.0, 0.18)
    m.knock(50.3, 1, 0, 0.6); m.creak(50.4, 1.5, 0.35)
    m.add(m.bp(m.noise(), 300, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * 4 * t)) ** 3 * m.env(52.6, 57.9, 0.4, 0.4), 0.10)  # fabric drag
    m.steps(58.2, 60.0, 0.24, 0.45)
    for s in (59.9, 60.6, 61.3): m.thud(s, 0.4, 90)
    for s in (60.2, 60.5, 60.8): m.knock(s, 1, 0, 0.35)  # chained door rattles
    m.heartbeat(65.4, 74.2, 0.6); m.whisper_tex(69.0, 74.0, 0.22); m.riser(72.4, 74.3, 0.1)
    m.sting(SCARE0, SCARE0 + 1.9, 0.6, (1180, 1251, 1663, 1777, 2349, 2490)); m.boom(SCARE0, 1.1); m.scream_burst(SCARE0, SCARE0 + 1.2, 0.5); m.whoosh(SCARE0 - 0.12, 0.4, 0.6)
    m.ding(83.0, 0.15)
    m.write("ep6vo/vo.npy", "ep6_audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "stills": K.contact(render, sys.argv[2:], "ep6_contact.jpg")
    else:
        audio(); K.encode(render, SCENES, "ep6work", "/home/claude/ep006-dryer-nine.mp4", "ep6_audio.wav")
