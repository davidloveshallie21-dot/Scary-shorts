"""Episode 4: Room 408 Part 3 (cartoon style)."""
import sys, math, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import toonkit as K
from toonkit import W, H, Toon, ease, lerp, cam, blend, paste, shake, fade, INK, LW
TL, SUBS = K.build_subs("ep4vo/timeline.json"); DUR = TL["total"]
rng = np.random.default_rng(4)

# ---------------- sets
RW, RH = 1620, 2880
def build_room():
    t = Toon(RW, RH, (80, 88, 76))
    t.vgrad((92, 100, 86), (64, 70, 60), 0, 2000)
    for x in range(30, RW, 90): t.line([(x, 0), (x, 2000)], (78, 86, 72), 6)
    t.rect((-10, 1960, RW + 10, 2010), (70, 48, 34))
    t.vgrad((96, 66, 46), (60, 40, 28), 2010, RH)
    for y in range(2010, RH, 110): t.line([(0, y), (RW, y)], (54, 36, 26), 3)
    # window + curtains
    t.rect((180, 520, 640, 1220), (30, 40, 74)); t.lit("rectangle", (160, 500, 660, 1240), (40, 50, 90))
    t.ell((470, 600, 560, 690), (232, 228, 206), 2); t.line([(410, 520), (410, 1220)], INK, 8); t.line([(180, 870), (640, 870)], INK, 8)
    t.poly([(130, 470), (300, 470), (260, 1300), (110, 1300)], (120, 36, 44)); t.poly([(520, 470), (690, 470), (710, 1300), (560, 1300)], (104, 30, 38))
    t.rect((100, 450, 720, 480), (70, 48, 34))
    # calendar
    t.rect((1180, 560, 1460, 900), (236, 232, 220)); t.rect((1180, 560, 1460, 650), (150, 30, 36)); t.text((1320, 575), "MARCH", 44, (250, 246, 236), anchor="ma")
    for r in range(4):
        for c in range(5): t.rect((1200 + c * 50, 670 + r * 52, 1240 + c * 50, 712 + r * 52), None, 2)
    # bed
    t.rect((700, 1280, 1420, 1700), (70, 44, 30)); t.rect((740, 1320, 1380, 1660), (84, 54, 36))
    t.poly([(640, 1650), (1480, 1650), (1560, 2250), (560, 2250)], (226, 226, 218)); t.poly([(1060, 1650), (1480, 1650), (1560, 2250), (1100, 2250)], (196, 196, 190), 0)
    t.poly([(640, 1650), (1480, 1650), (1560, 2250), (560, 2250)], None)
    t.rect((760, 1580, 1060, 1720), (240, 240, 234), LW, 30); t.rect((1080, 1580, 1380, 1720), (232, 232, 226), LW, 30)
    t.poly([(560, 1900), (1560, 1900), (1580, 2300), (540, 2300)], (150, 40, 50)); t.line([(560, 1900), (1560, 1900)], INK, 4)
    # nightstand + lamp + phone
    t.rect((250, 1640, 560, 2100), (82, 52, 34)); t.rect((280, 1720, 530, 1880), None); t.ell((395, 1790, 415, 1810), (190, 150, 70), 2)
    t.rect((370, 1380, 390, 1640), (180, 150, 70)); t.poly([(290, 1400), (470, 1400), (430, 1260), (330, 1260)], (226, 206, 160))
    t.lit("polygon", [(250, 1400), (510, 1400), (620, 1700), (140, 1700)], (170, 130, 70)); t.lit("ellipse", (300, 1230, 460, 1420), (200, 170, 100))
    t.rect((420, 1560, 540, 1640), (30, 30, 34), LW, 14); t.rect((410, 1530, 550, 1572), (38, 38, 42), LW, 18)
    # dresser + flowers
    t.rect((1180, 1300, 1560, 1700), (82, 52, 34)); t.rect((1210, 1340, 1530, 1480), None); t.rect((1210, 1510, 1530, 1650), None)
    t.poly([(1330, 1300), (1410, 1300), (1400, 1180), (1340, 1180)], (120, 150, 170))
    for (x, y, c) in ((1330, 1090, (200, 40, 60)), (1380, 1060, (236, 230, 220)), (1420, 1110, (200, 40, 60)), (1360, 1130, (236, 200, 90))):
        t.line([(1370, 1180), (x, y)], (60, 100, 60), 4); t.ell((x - 30, y - 30, x + 30, y + 30), c)
    return t.done(70)
ROOM = build_room()
PHONE_DISP = (420, 1560, 540, 1640)

def build_floor():
    t = Toon(RW, RH, (90, 62, 44)); t.vgrad((96, 66, 46), (70, 46, 32))
    for y in range(0, RH, 120): t.line([(0, y), (RW, y)], (58, 40, 28), 4)
    for k in range(40): x = rng.uniform(0, RW); y = rng.integers(0, RH // 120) * 120; t.line([(x, y), (x, y + 120)], (58, 40, 28), 3)
    t.lit("ellipse", (100, 300, 1500, 1800), (60, 40, 30))
    return t.done(90)
FLOOR = build_floor()

def build_cal():
    t = Toon(1296, 2304, (84, 92, 78)); t.vgrad((92, 100, 86), (60, 66, 56))
    for x in range(20, 1296, 90): t.line([(x, 0), (x, 2304)], (78, 86, 72), 6)
    t.rect((200, 520, 1100, 1650), (238, 234, 222)); t.rect((200, 520, 1100, 760), (150, 30, 36)); t.text((650, 570), "MARCH", 130, (250, 246, 236), anchor="ma")
    for r in range(5):
        for c in range(7):
            x, y = 230 + c * 122, 800 + r * 165; t.rect((x, y, x + 110, y + 150), None, 2); n = r * 7 + c - 2
            if 1 <= n <= 31: t.text((x + 10, y + 8), str(n), 34, (70, 60, 60))
    t.ell((230 + 4 * 122 - 14, 800 + 2 * 165 - 14, 230 + 4 * 122 + 124, 800 + 2 * 165 + 164), None, 9, ink=(200, 20, 30))
    t.line([(650, 470), (650, 520)], INK, 6); t.ell((635, 450, 665, 480), (150, 150, 150))
    return t.done()
CAL = build_cal()

def build_door():
    t = Toon(1296, 2304, (84, 92, 78)); t.vgrad((90, 98, 84), (58, 64, 54), 0, 1900)
    t.vgrad((96, 66, 46), (66, 44, 30), 1900, 2304)
    t.rect((300, 260, 1000, 1910), (60, 40, 28)); t.rect((350, 300, 950, 1900), (104, 70, 46))
    for b in ((420, 380, 880, 1000), (420, 1100, 880, 1800)): t.rect(b, None, 4)
    t.ell((630, 520, 670, 560), (40, 40, 44))
    t.rect((560, 1150, 740, 1190), (170, 140, 70)); t.line([(740, 1170), (820, 1240)], (150, 120, 60), 8)
    t.rect((560, 230, 740, 250), (230, 230, 226), 2)
    t.ell((590, 60, 710, 140), (236, 236, 230))
    t.lit("rectangle", (340, 1890, 960, 1915), (120, 90, 50))
    return t.done()
DOOR = build_door()
HANDLE = Toon(220, 120, sprite=True); HANDLE.rect((10, 30, 120, 80), (180, 150, 70), LW, 10); HANDLE.poly([(110, 40), (210, 70), (205, 90), (110, 70)], (170, 140, 64)); HANDLE = HANDLE.done()

def build_mirror_wall():
    t = Toon(1296, 2304, (84, 92, 78)); t.vgrad((90, 98, 84), (52, 58, 50))
    for x in range(20, 1296, 90): t.line([(x, 0), (x, 2304)], (76, 84, 70), 6)
    t.ell((158, 300, 1138, 1800), (150, 118, 60), 8); t.ell((210, 350, 1086, 1750), (60, 66, 80))
    t.lit("ellipse", (100, 240, 1196, 1860), (40, 34, 20))
    return t.done()
MWALL = build_mirror_wall()
MIRROR_C, MIRROR_R = (648, 1050), (438, 700)

FONT_LCD = ImageFont.truetype(K.FONT_B, 22)
def room_with_phone(text, col=(120, 240, 140)):
    lay = ROOM.copy(); x0, y0, x1, y1 = PHONE_DISP
    im = Image.fromarray(lay[y0 + 12:y0 + 52, x0 + 12:x1 - 12]); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width, im.height), fill=(16, 34, 22)); d.text((4, 8), text, font=FONT_LCD, fill=col)
    lay[y0 + 12:y0 + 52, x0 + 12:x1 - 12] = np.array(im); return lay

SMOKE = None
def smoke_layer(t, h_frac):
    global SMOKE
    if SMOKE is None:
        s = cv2.resize(rng.normal(0, 1, (60, 30)).astype(np.float32), (W, H * 2), interpolation=cv2.INTER_CUBIC)
        SMOKE = cv2.normalize(cv2.GaussianBlur(s, (0, 0), 25), None, 0, 1, cv2.NORM_MINMAX)
    oy = int(t * 160) % H; s = SMOKE[H - oy:2 * H - oy]
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    m = np.clip((yy - (1 - h_frac)) / 0.25, 0, 1) * (0.35 + 0.65 * s)
    return np.clip(m, 0, 0.9)

def alarm_red(t): return 0.6 * (1 if int(t * 2.5) % 2 == 0 else 0.15)

def render(t):
    red = 0.0
    if t < 6.0:  # waking on the floor
        lay = FLOOR.copy()
        eyes = "closed" if t < 3.0 else ("half" if t < 3.5 else "open")
        if 4.6 < t < 4.75: eyes = "closed"
        rgb, m = K.clerk("idle", eyes, "closed")
        lay = paste(lay, rgb, m, 300, 700, 1.0, rot=-90)
        e = ease(t / 6.0); fr, _ = cam(lay, lerp(760, 800, e), lerp(1380, 1420, e), lerp(820, 1100, e))
        if t < 2.8: fr = fade(fr, 0.35 + 0.65 * (t / 2.8)); fr = cv2.GaussianBlur(fr, (0, 0), max(0.1, 6 * (1 - t / 2.8)))
    elif t < 11.6:
        e = ease((t - 6.0) / 5.6); fr, _ = cam(ROOM, lerp(600, 1050, e), lerp(1550, 1500, e), 1300)
    elif t < 14.6:
        e = ease((t - 11.6) / 3.0); fr, _ = cam(CAL, lerp(650, 700, e), lerp(1100, 1180, e), lerp(1296, 760, e))
        if t > 12.6: fr = cv2.convertScaleAbs(fr, alpha=1.0, beta=0)
    elif t < 18.4:
        red = alarm_red(t); u = ease((t - 14.6) / 3.8)
        lay = ROOM.copy(); look = (0.2, -1.0)
        rgb, m = K.clerk("idle", "wide", "open" if t > 16 else "closed", look)
        lay = paste(lay, rgb, m, 440, 1380, 1.25)
        fr, _ = cam(lay, 920, lerp(1900, 1850, u), lerp(1300, 1150, u))
    elif t < 22.1:
        red = alarm_red(t); lay = DOOR.copy(); dx = dy = 0
        for rt in (19.0, 19.5, 20.0, 20.6, 21.1):
            if rt <= t < rt + 0.22: dx, dy = shake(t, 12)
        lay = paste(lay, *HANDLE, 556 + dx, 1135 + dy)
        e = ease((t - 18.4) / 3.7); fr, _ = cam(lay, 650, lerp(1150, 1200, e), lerp(1296, 900, e))
        sx, sy = (dx * 0.6, dy * 0.6); fr = np.roll(fr, int(sx), axis=1)
    elif t < 24.4:
        red = alarm_red(t) * 0.6
        lay = room_with_phone("LINE 408" if int(t * 4) % 2 else "")
        cx, cy = 470, 1560
        if 22.3 <= t < 24.2: s = shake(t, 7); cx += s[0]; cy += s[1]
        fr, _ = cam(lay, cx, cy, lerp(900, 700, ease((t - 22.1) / 2.3)))
    elif t < 29.3:
        red = alarm_red(t) * 0.5
        lay = room_with_phone("LINE 408")
        eyes = "wide" if t > 26.0 else "open"
        if 27.8 < t < 27.95: eyes = "closed"
        rgb, m = K.clerk("phone", eyes, "gasp" if t > 26.2 else "closed", (0.1, 0.1))
        lay = paste(lay, rgb, m, 300, 1250, 1.3)
        e = ease((t - 24.4) / 4.9); fr, _ = cam(lay, 800, lerp(1900, 1800, e), lerp(1250, 1000, e))
    elif t < 36.2:
        red = alarm_red(t) * 0.4
        refl = (ROOM * np.array([0.55, 0.55, 0.7])).astype(np.uint8)
        refl, _ = cam(refl, 900, 1700, 1400, out=(1296, 2304))
        rgb, m = K.clerk("phone", "wide", "gasp", (-0.6, 0))
        if t >= 31.0:
            close = ease((t - 34.2) / 0.8) if t >= 34.2 else 0.0
            a = ease((t - 31.0) / 1.2); grgb, gm = K.ghost(0, 1.0 + 0.3 * close)
            sc = lerp(0.95, 1.2, close)
            refl = paste(refl, grgb, gm, lerp(548, 420, close), lerp(472, 830, close), sc, rot=lerp(-6, -14, close), alpha=a)
        refl = paste(refl, rgb, m, 150, 760, 1.15)
        mask = np.zeros((2304, 1296), np.float32); cv2.ellipse(mask, MIRROR_C, MIRROR_R, 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        lay = blend(MWALL, refl, cv2.GaussianBlur(mask, (0, 0), 3) * 0.92)
        lay = cv2.add(lay, (cv2.GaussianBlur(mask, (0, 0), 120)[..., None] * np.array([18, 18, 26])).astype(np.uint8))
        e = ease((t - 29.3) / 6.9); fr, _ = cam(lay, 648, lerp(1150, 1000, e), lerp(1296, 980, e))
        if 31.0 <= t < 31.08: fr = cv2.convertScaleAbs(fr, alpha=1.8)
    elif t < 39.0:
        red = alarm_red(t) * 0.6
        e = ease((t - 36.2) / 2.8); fr, _ = cam(DOOR, 650, lerp(1800, 1750, e), lerp(1100, 900, e))
        sm = smoke_layer(t, lerp(0.15, 0.55, (t - 36.2) / 2.8)); fr = blend(fr, np.full_like(fr, 150), sm)
    elif t < 42.9:
        red = alarm_red(t) * 0.6
        digits = "555-0100"; n = int((t - 39.0) / 0.32); txt = ("DIAL " + digits[:max(0, n)]) if n < 10 else "FRONT DESK"
        lay = room_with_phone(txt[:10], (255, 90, 80) if n >= 10 else (120, 240, 140))
        fr, _ = cam(lay, 480, 1600, lerp(620, 420, ease((t - 39.0) / 3.9)))
        sm = smoke_layer(t, 0.7); fr = blend(fr, np.full_like(fr, 140), sm * 0.8)
    elif t < 44.2:
        u = (t - 42.9) / 1.3; grgb, gm = K.ghost(0, 1.35)
        bg = np.zeros((H, W, 3), np.uint8) + 6
        sx, sy = shake(t, 20)
        fr = paste(bg, grgb, gm, -1500 + sx, -50 + sy, lerp(5.2, 6.0, ease(u)))
        fr = fr.copy(); fr[..., 0] = np.roll(fr[..., 0], 12, axis=1); fr[..., 2] = np.roll(fr[..., 2], -12, axis=1)
        if u < 0.06: fr = cv2.add(fr, np.full_like(fr, 190))
        r = np.random.default_rng(int(t * 30))
        for _ in range(4):
            y = int(r.integers(0, H - 60)); hh = int(r.integers(8, 50)); fr[y:y + hh] = np.roll(fr[y:y + hh], int(r.integers(-80, 80)), axis=1)
        red = 0.35
    else:
        return K.finish(K.end_card(t - 44.2), t)
    fr = K.grade(fr, red=red)
    for s0 in (6.0, 11.6, 14.6, 18.4, 29.3, 36.2):
        if s0 <= t < s0 + 0.25: fr = fade(fr, (t - s0) / 0.25)
    if t < 0.5: fr = fade(fr, t / 0.5)
    return K.finish(fr, t, SUBS if t < 42.9 else None)

SCENES = [(0, 11.6), (11.6, 18.4), (18.4, 24.4), (24.4, 29.3), (29.3, 36.2), (36.2, 42.9), (42.9, DUR)]

def audio():
    from mix import Mix
    m = Mix(DUR, 4); t = m.t
    m.drone(47, 0.5, gaps=[(42.9, 44.2, 1.0), (44.2, DUR, 0.4)])
    m.add(m.lp(m.noise(), 500) * m.env(0, 5.0, 0.5, 1.5), 0.15)
    m.ticks(6.2, 11.6, 1.0, 0.2)
    beep = np.sign(np.sin(2 * np.pi * 3100 * t)) * (np.sin(2 * np.pi * 2.5 * t) > 0)
    m.add(m.bp(beep, 2000, 5000) * np.clip((t - 14.8) * 4, 0, 1) * (t < 42.9), 0.05)
    for rt in (19.0, 19.5, 20.0, 20.6, 21.1): m.knock(rt, 2, 0.08, 0.5)
    m.ring(22.3, 24.2, g=0.2); m.heartbeat(24.6, 31.0, 0.7)
    m.sting(31.0, 33.0, 0.35); m.boom(31.0, 0.5); m.whisper_tex(34.2, 35.8, 0.35)
    m.add(m.lp(m.noise(), 400) * m.env(36.2, 42.9, 1.0, 0.2), 0.25); m.crackles(36.2, 42.9, 30, 0.12)
    for i in range(8):
        f1, f2 = [(697, 1209), (770, 1336), (852, 1477), (941, 1633)][i % 4]; s = 39.0 + i * 0.32
        m.add((np.sin(2 * np.pi * f1 * t) + np.sin(2 * np.pi * f2 * t)) * m.env(s, s + 0.18, 0.01, 0.02), 0.07)
    m.ring(42.0, 42.85, g=0.12, f=(400, 450)); m.riser(40.0, 42.9, 0.13)
    m.sting(42.9, 44.2, 0.55, (1180, 1251, 1663, 1777, 2349, 2490)); m.boom(42.9, 1.1); m.scream_burst(42.9, 44.2, 0.45)
    m.write("ep4vo/vo.npy", "ep4_audio.wav")

if __name__ == "__main__":
    if sys.argv[1] == "stills": K.contact(render, sys.argv[2:], "ep4_contact.jpg")
    else:
        audio(); K.encode(render, SCENES, "ep4work", "/home/claude/ep004-room-408-part-3.mp4", "ep4_audio.wav")
