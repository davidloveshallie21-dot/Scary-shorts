"""Episode 5: The Return Slot (cartoon style). Structure: cold-open jump scare at 3s, slow burn, quiet ending (no jump scare)."""
import sys, math, numpy as np, cv2
import toonkit as K
from toonkit import W, H, ease, lerp, cam, blend, paste, shake, fade
import ep5art as A
TL, SUBS = K.build_subs("ep5vo/timeline.json"); DUR = TL["total"] + 1.0
SCARE0, SCARE1, END0 = 3.05, 4.9, 76.8
rng = np.random.default_rng(55)

def slot_door(lift=0.0, rattle=0.0, t=0.0, eye=0.0, fingers=False):
    lay = A.DOORC.copy(); x0, y0, x1, y1 = A.SLOT
    if eye > 0:  # a pale eye in the dark slot
        ov = lay.copy(); cx, cy = 690, 1262
        cv2.ellipse(ov, (cx, cy), (52, 22), 0, 0, 360, (200, 200, 186), -1, cv2.LINE_AA)
        cv2.circle(ov, (cx + 6, cy), 14, (10, 8, 10), -1, cv2.LINE_AA); cv2.circle(ov, (cx + 10, cy - 5), 4, (255, 255, 255), -1, cv2.LINE_AA)
        lay = blend(lay, ov, np.full(lay.shape[:2], eye * min(1.0, lift * 1.5), np.float32))
    rgb, m = A.flap_sprite(); h = max(8, int(m.shape[0] * (1 - 0.82 * lift)))
    rgb = cv2.resize(rgb, (m.shape[1], h)); m = cv2.resize(m, (m.shape[1], h))
    dx, dy = shake(t, 5 * rattle) if rattle else (0, 0)
    lay = paste(lay, rgb, m, x0 + dx, y0 - 2 + dy)
    if fingers:
        frgb, fm = A.fingers_sprite(); lay = paste(lay, frgb, fm, 500, y0 + h - 40)
    return lay

def page_cam(lay, cx, cy, vw): return cam(lay, cx, cy, vw)[0]

def render(t):
    red = 0.0; tint = (0.82, 0.76, 0.92)
    if t < SCARE0:  # cold open: the flap lifts
        rat = 1.0 if t < 1.2 else 0.0; lift = ease((t - 1.2) / 1.8) if t > 1.2 else 0.0
        lay = slot_door(lift, rat, t, eye=ease((t - 2.3) / 0.5), fingers=t > 1.2)
        fr = page_cam(lay, 650, lerp(1150, 1250, ease(t / 3.05)), lerp(1100, 620, ease(t / 3.05)))
        if t < 0.4: fr = fade(fr, t / 0.4)
    elif t < SCARE1:  # JUMP SCARE
        u = (t - SCARE0) / (SCARE1 - SCARE0); bg = slot_door(1.0, 0, t)
        bg = page_cam(bg, 650, 1250, 520); bg = fade(bg, 0.5)
        sx, sy = shake(t, 26 * (1 - u * 0.6)); sc = lerp(1.1, 1.75, ease(min(1, u * 3)))
        rgb, m = A.big_hand(); hw, hh = 1000 * sc, 1400 * sc
        fr = paste(bg, rgb, m, W / 2 - hw / 2 + sx, H * 0.62 - hh * 0.45 + sy + 260 * (1 - min(1, u * 3)), sc, rot=8 * math.sin(t * 9))
        fr = fr.copy(); fr[..., 0] = np.roll(fr[..., 0], 14, axis=1); fr[..., 2] = np.roll(fr[..., 2], -14, axis=1)
        if u < 0.05: fr = cv2.add(fr, np.full_like(fr, 200))
        r = np.random.default_rng(int(t * 30))
        for _ in range(3):
            y = int(r.integers(0, H - 60)); hh2 = int(r.integers(8, 50)); fr[y:y + hh2] = np.roll(fr[y:y + hh2], int(r.integers(-70, 70)), axis=1)
        red = 0.08
    elif t < 6.6:  # he falls back
        u = (t - SCARE1) / 1.7; lay = A.HALL_L.copy()
        rgb, m = A.janitor("idle", "wide", "gasp", (0, -0.3))
        lay = paste(lay, rgb, m, 430, 1500 + 120 * ease(u), 1.3, rot=lerp(0, 14, ease(u * 1.5)))
        sx, sy = shake(t, 14 * max(0, 1 - u * 2))
        fr = page_cam(lay, 810 + sx, 2100 + sy, lerp(1000, 1150, ease(u)))
    elif t < 10.2:  # establishing: mopping, flashback
        u = (t - 6.6) / 3.6; lay = A.HALL_L.copy()
        eyes = "closed" if 8.3 < t < 8.45 else "half"
        rgb, m = A.janitor("mop", eyes, "closed", (0.4, 0.6))
        lay = paste(lay, rgb, m, lerp(820, 700, ease(u)), 1450 + 12 * math.sin(t * 5), 1.2, rot=3 * math.sin(t * 2.6))
        fr = page_cam(lay, lerp(980, 800, ease(u)), 1800, lerp(1300, 1250, ease(u)))
    elif t < 13.9:  # the note
        u = ease((t - 10.2) / 3.7); fr = page_cam(slot_door(), lerp(640, 655, u), lerp(1300, 1030, u), lerp(1296, 760, u))
    elif t < 15.4:  # 2 AM
        u = ease((t - 13.9) / 1.5); lay = A.CLOCK.copy(); a = math.radians((int(t * 1) % 60) * 6)
        cv2.line(lay, (648, 1050), (int(648 + math.sin(a) * 360), int(1050 - math.cos(a) * 360)), (170, 30, 30), 5, cv2.LINE_AA)
        fr = page_cam(lay, 648, 1050, lerp(1150, 950, u))
    elif t < 17.4:  # rattling
        u = ease((t - 15.4) / 2.0); lay = slot_door(0, 1.0, t)
        fr = page_cam(lay, 650, 1250, lerp(900, 700, u))
    elif t < 21.7:  # on the floor; the book slides out
        u = (t - 17.4) / 4.3; lay = A.FLOOR.copy()
        rgb, m = A.janitor("idle", "wide", "open" if t < 18.6 else "closed", (0.6, -0.8))
        lay = paste(lay, rgb, m, -80, 1250, 1.3, rot=-16)
        b = ease((t - 18.6) / 0.6); br, bm = A.book_sprite()
        if t > 18.6:
            lay = paste(lay, br, bm, 640 + 330 * b, lerp(560, 1450, b), lerp(0.4, 1.0, b), rot=lerp(0, 22, b), alpha=min(1, b * 4))
        cu = ease((t - 19.6) / 2.1); fr = page_cam(lay, lerp(620, 860, cu), lerp(1600, 1700, cu), lerp(1550, 1000, cu))
        if 19.2 <= t < 19.4: s = shake(t, 10); fr = np.roll(fr, int(s[1]), axis=0)
    elif t < 24.9:
        u = ease((t - 21.7) / 3.2); M = cv2.getRotationMatrix2D((648, 1150), lerp(-4, 4, u), 1.0)
        lay = cv2.warpAffine(A.BOOKC, M, (1296, 2304), borderMode=cv2.BORDER_REPLICATE)
        fr = page_cam(lay, 660, 1150, lerp(1296, 980, u))
    elif t < 29.0:  # reading, by the desk lamp
        u = ease((t - 24.9) / 4.1); lay = A.HALL_L.copy()
        eyes = "wide" if t > 27.4 else "half"
        if 26.0 < t < 26.15: eyes = "closed"
        rgb, m = A.janitor("book", eyes, "closed" if t < 27.6 else "open", (0, 0.8) if t < 27.4 else (0, 0))
        lay = paste(lay, rgb, m, 440, 1180, 1.1)
        fr = page_cam(lay, 860, lerp(1700, 1660, u), lerp(1150, 900, u))
    elif t < 32.6:
        u = ease((t - 29.0) / 3.6); a = min(1, (t - 29.0) / 0.6)
        fr = page_cam(A.page_with([0], {0: a}), lerp(380, 400, u), lerp(560, 520, u), lerp(820, 700, u))
    elif t < 34.8:  # his face, reading
        u = ease((t - 32.6) / 2.2); lay = A.HALL_L.copy()
        rgb, m = A.janitor("book", "half", "closed", (lerp(-0.8, 0.8, (t * 0.9) % 1), 0.8))
        lay = paste(lay, rgb, m, 440, 1180, 1.1)
        fr = page_cam(lay, 858, lerp(1800, 1817, u), lerp(950, 900, u))
    elif t < 37.1:
        u = ease((t - 34.8) / 2.3); a = min(1, (t - 34.8) / 0.5)
        fr = page_cam(A.page_with([0, 1], {1: a}), lerp(380, 390, u), lerp(740, 860, u), lerp(760, 720, u))
    elif t < 42.9:
        u = ease((t - 37.1) / 5.8); a = min(1, (t - 37.1) / 0.6)
        fr = page_cam(A.page_with([0, 1, 2], {2: a}), lerp(390, 420, u), lerp(1050, 1260, u), lerp(800, 560, u))
        if t > 40.5: fr = cv2.add(fr, np.zeros_like(fr)); red = 0.25 * ease((t - 40.5) / 2)
    elif t < 44.2:
        u = ease((t - 42.9) / 1.3); lay = A.HALL_L.copy()
        rgb, m = A.janitor("watch", "wide", "closed", (0.9, -0.4)); lay = paste(lay, rgb, m, 440, 1180, 1.1)
        fr = page_cam(lay, 880, 1650, lerp(1000, 860, u))
    elif t < 45.9:
        u = ease((t - 44.2) / 1.7); fr = page_cam(A.WATCH, 700, 1200, lerp(1100, 860, u))
    elif t < 52.6:  # ink writes itself
        n = int(min(1, max(0, (t - 46.4) / (53.6 - 46.4))) * len(A.ENTRIES[3][2])); u = ease((t - 45.9) / 6.7)
        lay = A.page_with([0, 1, 2], partial=(3, n))
        if t < 50.0: fr = page_cam(lay, lerp(900, 930, u), lerp(470, 520, u), 620)
        else: fr = page_cam(lay, 860, lerp(620, 700, u), lerp(900, 980, u))
    elif t < 55.1:  # he looks up at the lights
        u = ease((t - 52.6) / 2.5); lay = A.HALL_L.copy()
        rgb, m = A.janitor("book", "wide", "closed", (0, -1.0)); lay = paste(lay, rgb, m, 440, 1180, 1.1)
        fr = page_cam(lay, 830, lerp(1500, 1380, u), lerp(800, 1000, u))
        if t > 54.5 and int(t * 20) % 3 == 0: fr = fade(fr, 0.55)
    elif t < 58.1:  # lights go out
        n_off = 0.0
        for k, s0 in enumerate((55.5, 56.2, 56.9)):
            if t > s0: n_off = k + 1
        if 55.3 < t < 55.5 and int(t * 30) % 2: n_off = 0.6
        u = ease((t - 55.1) / 3.0); fr = page_cam(A.hall_lights(n_off), 810, lerp(1450, 1400, u), lerp(1620, 1450, u))
        tint = (0.7, 0.72, 0.9)
    elif t < 63.6:  # something putting books back
        u = (t - 58.1) / 5.5; lay = A.AISLE.copy()
        frgb, fm = A.figure(); sc = 0.42; fx, fy = 520, 520
        arm_ang = -40 + 50 * (0.5 + 0.5 * math.sin((t - 58.1) * 1.2))
        argb, am = A.figure_arm()
        lay = paste(lay, argb, am, fx + 410 * sc - 600 * sc, fy + 470 * sc - 600 * sc, sc, rot=arm_ang)
        lay = paste(lay, frgb, fm, fx, fy, sc)
        if t < 61.0: fr = page_cam(lay, 648, lerp(1150, 1100, ease(u * 2)), lerp(1296, 1100, ease(u * 2)))
        else: fr = page_cam(lay, lerp(640, 600, ease((t - 61) / 2.6)), lerp(900, 870, ease((t - 61) / 2.6)), lerp(700, 560, ease((t - 61) / 2.6)))
        tint = (0.7, 0.76, 0.86)
    elif t < 67.1:  # closet
        u = ease((t - 63.6) / 3.5); lay = A.CLOSET.copy()
        rgb, m = A.janitor("book", "wide", "open" if t < 65 else "closed", (0.9, 0)); lay = paste(lay, rgb, m, 120, 800, 1.15)
        fr = page_cam(lay, lerp(600, 540, u), lerp(1280, 1400, u), lerp(1100, 1000, u))
        if t < 64.3: s = shake(t, 18 * (1 - (t - 63.6) / 0.7)); fr = np.roll(fr, int(s[0]), axis=1)
        if t < 63.75: fr = fade(fr, (t - 63.6) / 0.15)
    elif t < 72.9:  # the new line, by flashlight
        n = int(min(1, max(0, (t - 69.2) / 4.4)) * len(A.ENTRIES[4][2]))
        lay = A.page_with([0, 1, 2, 3], partial=(4, n)).astype(np.float32)
        yy, xx = np.mgrid[0:2304, 0:1296].astype(np.float32); bx, by = 900 + 60 * math.sin(t * 0.7), 1300
        beam = np.clip(1.3 - np.hypot(xx - bx, yy - by) / 520, 0.12, 1.0)
        lay = (lay * beam[..., None] * np.array([1.0, 0.92, 0.78])).astype(np.uint8)
        u = ease((t - 67.1) / 5.8); fr = page_cam(lay, lerp(880, 930, u), lerp(1150, 1320, u), lerp(1000, 680, u))
    elif t < 74.8:  # his eyes slide to the door
        u = ease((t - 72.9) / 1.9); lay = A.CLOSET.copy()
        rgb, m = A.janitor("book", "wide", "closed", (lerp(0, 1.0, u), 0)); lay = paste(lay, rgb, m, 120, 800, 1.15)
        fr = page_cam(lay, 557, lerp(1470, 1484, u), lerp(720, 680, u))
    elif t < END0:  # the knob turns. quietly.
        u = (t - 74.8) / 2.0; lay = A.KNOBSET.copy(); rgb, m = A.knob_sprite()
        lay = paste(lay, rgb, m, 348, 800, 1.0, rot=-38 * ease(u))
        fr = page_cam(lay, 648, 1100, lerp(1000, 820, ease(u)))
    else:
        return K.finish(K.end_card(t - END0, ("Never open the slot.", "A new story every night.")), t)
    fr = K.grade(fr, tint=tint, red=red)
    for s0 in (6.6, 10.2, 13.9, 21.7, 24.9, 29.0, 42.9, 45.9, 52.6, 58.1, 67.1, 74.8):
        if s0 <= t < s0 + 0.25: fr = fade(fr, (t - s0) / 0.25)
    if END0 - 0.4 < t < END0: fr = fade(fr, (END0 - t) / 0.4)
    show = not (SCARE0 <= t < SCARE0 + 1.5)
    return K.finish(fr, t, SUBS if show else None)

SCENES = [(0, 6.6), (6.6, 17.4), (17.4, 29.0), (29.0, 42.9), (42.9, 55.1), (55.1, 63.6), (63.6, END0), (END0, DUR)]

def audio():
    from mix import Mix
    m = Mix(DUR, 5); t = m.t
    m.drone(44, 0.5, gaps=[(SCARE0, SCARE1, 1.3), (END0, DUR, 0.4)])
    def rattle(a, b, g=0.35):
        for s in np.arange(a, b, 0.07) + m.rng.uniform(0, 0.03, len(np.arange(a, b, 0.07))):
            m.hit(s, m.bp(m.noise(1600), 1500, 6000) * np.exp(-np.arange(1600) / 260), g * m.rng.uniform(0.5, 1))
    rattle(0.2, 1.2); m.creak(1.3, 1.7, 0.35)
    m.sting(SCARE0, SCARE0 + 1.8, 0.55, (1180, 1251, 1663, 1777, 2349, 2490)); m.boom(SCARE0, 1.1); m.scream_burst(SCARE0, SCARE0 + 1.1, 0.45); m.whoosh(SCARE0 - 0.1, 0.4, 0.6)
    m.thud(SCARE1 + 0.3, 0.7)
    m.buzz(6.6, 56.9, 0.03)
    m.add(m.bp(m.noise(), 400, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t)) ** 2 * m.env(6.6, 10.2, 0.3, 0.3), 0.12)
    m.ticks(13.9, 15.4, 1.0, 0.3); rattle(15.4, 17.3, 0.3)
    m.thud(19.2, 0.5, 70)
    m.whoosh(25.2, 0.35, 0.2); m.heartbeat(37.1, 46.0, 0.6)
    for s in (44.3, 44.55): m.add(np.sin(2 * np.pi * 2600 * t) * m.env(s, s + 0.12, 0.005, 0.01), 0.07)
    m.add(m.bp(m.noise(), 3000, 8000) * (np.sin(2 * np.pi * 7 * t) > 0.3) * m.env(46.4, 53.6, 0.3, 0.3), 0.06)
    m.whisper_tex(47.0, 53.6, 0.22)
    for s in (55.5, 56.2, 56.9): m.thud(s, 0.35, 90)
    for s in (59.4, 60.9, 62.4): m.thud(s, 0.22, 60)
    m.steps(63.0, 63.6, 0.15, 0.4); m.thud(63.62, 0.7); m.ticks(64.2, 64.3, 1.0, 0.4)
    m.heartbeat(67.1, 76.5, 0.55); m.whisper_tex(70.8, 75.0, 0.18)
    m.creak(74.9, 1.8, 0.22)
    m.write("ep5vo/vo.npy", "ep5_audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "stills": K.contact(render, sys.argv[2:], "ep5_contact.jpg")
    else:
        audio(); K.encode(render, SCENES, "ep5work", "/home/claude/ep005-the-return-slot.mp4", "ep5_audio.wav")
