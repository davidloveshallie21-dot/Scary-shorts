"""Detailed props/sets in the realtoon style: proper fish (curved bodies, fins, belly countershading, gills, real eyes,
species markings) and Walt's living room (wallpaper, framed sepia photo of a diver, pleated lamp, curtains, shelf, clock).
fish(kind, col, L, mouth) keeps the old signature: head faces LEFT, sprite ~ (1.3L x 0.75L)."""
import functools, math, numpy as np
from PIL import Image, ImageDraw
from rt2 import Canvas, spline, sh, SS, INK

def _clip_draw(c, body_pts, draw_fn):
    """draw something (bands, spots) clipped to a body outline"""
    lay = Image.new("RGBA", c.im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    draw_fn(d)
    mk = Image.new("L", c.im.size, 0); ImageDraw.Draw(mk).polygon([(x * SS, y * SS) for x, y in spline(body_pts)], fill=255)
    a = Image.composite(lay.getchannel("A"), Image.new("L", c.im.size, 0), mk)
    c.im.paste(lay, (0, 0), a)

def _poly_s(pts): return [(x * SS, y * SS) for x, y in spline(pts)]

@functools.lru_cache(maxsize=48)
def fish(kind="fish", col=(220, 140, 60), L=160, mouth=0):
    W, H = int(L * 1.3) + 8, int(L * 0.8) + 8
    c = Canvas(W, H); U = lambda u, v: (4 + u * (W - 8), 4 + v * (H - 8))
    col = tuple(col); dark, light = sh(col, 0.62), tuple(min(255, int(v * 0.55 + 120)) for v in col)
    lw = max(1.2, L / 140)
    if kind == "shark":
        body = [U(0.0, 0.52), U(0.08, 0.40), U(0.3, 0.32), U(0.6, 0.36), U(0.8, 0.44), U(0.86, 0.48), U(0.86, 0.54), U(0.62, 0.62), U(0.3, 0.66), U(0.1, 0.62)]
        c.shape([U(0.82, 0.47), U(1.0, 0.08), U(0.94, 0.48), U(0.98, 0.72), U(0.84, 0.54)], col, lw, smooth=False)        # tail, long upper lobe
        c.shape([U(0.36, 0.34), U(0.46, 0.04), U(0.52, 0.06), U(0.56, 0.36)], col, lw)                                       # dorsal
        c.shape(body, col, lw)
        _clip_draw(c, body, lambda d: d.polygon(_poly_s([U(0.0, 0.56), U(0.3, 0.52), U(0.7, 0.5), U(0.9, 0.56), U(0.6, 0.7), U(0.2, 0.72)]), fill=(222, 226, 228, 255)))
        c.shape([U(0.28, 0.6), U(0.44, 0.92), U(0.38, 0.62)], col, lw)                                                       # pectoral
        for k in range(4): c.stroke([U(0.2 + k * 0.025, 0.44), U(0.21 + k * 0.025, 0.56)], lw * 0.8, dark)                 # gill slits
        c.ell((*U(0.07, 0.43), *U(0.1, 0.48)), (20, 20, 24)); c.stroke([U(0.02, 0.58), U(0.1, 0.6)], lw, (40, 30, 30))
        return c.done()
    if kind == "ray":
        body = [U(0.06, 0.5), U(0.3, 0.12), U(0.5, 0.06), U(0.62, 0.3), U(0.68, 0.5), U(0.62, 0.7), U(0.5, 0.94), U(0.3, 0.88)]
        c.stroke([U(0.66, 0.5), U(0.84, 0.52), U(1.0, 0.56)], lw * 1.6, dark)
        c.shape(body, col, lw)
        _clip_draw(c, body, lambda d: [d.ellipse([*map(lambda q: q * SS, U(0.2 + (k % 4) * 0.1, 0.3 + (k // 4) * 0.14)), *map(lambda q: q * SS, U(0.23 + (k % 4) * 0.1, 0.36 + (k // 4) * 0.14))], fill=light + (255,)) for k in range(12)])
        c.stroke([U(0.14, 0.5), U(0.4, 0.5), U(0.6, 0.5)], lw * 0.8, dark)
        for v in (0.44, 0.56): c.ell((*U(0.18, v - 0.02), *U(0.21, v + 0.02)), (20, 20, 24))
        return c.done()
    big = kind == "grouper"
    if big:
        body = [U(0.02, 0.56), U(0.1, 0.32), U(0.3, 0.16), U(0.55, 0.16), U(0.74, 0.3), U(0.8, 0.44), U(0.8, 0.58), U(0.7, 0.74), U(0.45, 0.88), U(0.2, 0.84), U(0.06, 0.72)]
        c.shape([U(0.76, 0.36), U(0.98, 0.22), U(1.0, 0.5), U(0.98, 0.78), U(0.76, 0.66)], dark, lw)                           # rounded tail
        c.shape([U(0.2, 0.2), U(0.32, 0.04), U(0.5, 0.02), U(0.66, 0.08), U(0.74, 0.28), U(0.5, 0.18)], dark, lw)            # spiny dorsal
        for k in range(6): c.stroke([U(0.28 + k * 0.07, 0.17), U(0.3 + k * 0.07, 0.04)], lw * 0.7, sh(dark, 0.7))
    else:
        body = [U(0.04, 0.5), U(0.18, 0.28), U(0.45, 0.14), U(0.72, 0.3), U(0.8, 0.42), U(0.8, 0.58), U(0.7, 0.72), U(0.42, 0.84), U(0.14, 0.68)]
        c.shape([U(0.78, 0.44), U(0.98, 0.16), U(0.92, 0.5), U(0.98, 0.84), U(0.78, 0.56)], dark, lw)                          # forked tail
        c.shape([U(0.3, 0.17), U(0.42, 0.02), U(0.62, 0.08), U(0.72, 0.3)], dark, lw)
        c.shape([U(0.44, 0.82), U(0.56, 0.98), U(0.64, 0.76)], dark, lw)                                                       # anal fin
    c.shape(body, col, lw)
    def marks(d):
        d.polygon(_poly_s([U(0.0, 0.62), U(0.3, 0.6), U(0.7, 0.56), U(0.8, 0.62), U(0.5, 0.9), U(0.1, 0.8)]), fill=light + (255,))   # pale belly
        if big:
            r = np.random.default_rng(int(sum(col)))
            for _ in range(26):
                u, v = r.uniform(0.12, 0.76), r.uniform(0.22, 0.78); s = r.uniform(0.02, 0.035)
                d.ellipse([*map(lambda q: q * SS, U(u - s, v - s * 1.2)), *map(lambda q: q * SS, U(u + s, v + s * 1.2))], fill=dark + (255,))
        else:
            for u0 in (0.34, 0.56):  # two vertical bands
                d.polygon(_poly_s([U(u0, 0.0), U(u0 + 0.07, 0.0), U(u0 + 0.05, 1.0), U(u0 - 0.02, 1.0)]), fill=(sh(col, 0.55) if sum(col) > 400 else light) + (255,))
    _clip_draw(c, body, marks)
    c.shape(body, None, lw)
    c.shape([U(0.3, 0.5), U(0.42, 0.44), U(0.46, 0.6), U(0.36, 0.62)], sh(col, 0.85), lw * 0.8)                                # pectoral fin
    c.stroke([U(0.26, 0.3), U(0.22, 0.5), U(0.27, 0.7)], lw, dark)                                                             # gill line
    ex, ey, er = (0.15, 0.4, 0.06) if big else (0.15, 0.42, 0.07)
    c.ell((*U(ex - er * 0.6, ey - er), *U(ex + er * 0.6, ey + er)), (236, 232, 214), lw * 0.8)
    c.ell((*U(ex - er * 0.32, ey - er * 0.55), *U(ex + er * 0.32, ey + er * 0.55)), (14, 12, 14))
    c.ell((*U(ex - er * 0.2, ey - er * 0.45), *U(ex - er * 0.02, ey - er * 0.15)), (250, 250, 250))
    if big:
        if mouth: c.shape([U(0.0, 0.5), U(0.1, 0.52), U(0.12, 0.66), U(0.02, 0.74)], (70, 30, 34), lw)
        c.stroke([U(0.0, 0.56), U(0.12, 0.6), U(0.16, 0.56)], lw * 1.4, sh(dark, 0.8))                                       # heavy lip
    else:
        c.stroke([U(0.04, 0.52), U(0.1, 0.54)], lw, sh(dark, 0.8))
    return c.done()

def build_home(SW=2400, SH=1350):
    """Walt's living room at night"""
    c = Canvas(SW, SH)
    WALL, WALL2 = (74, 66, 62), (66, 58, 56)
    c.shape([(0, 0), (SW, 0), (SW, 1000), (0, 1000)], WALL, 0, smooth=False)
    for x in range(0, SW, 60): c.d.rectangle((x * SS, 0, (x + 30) * SS, 820 * SS), fill=WALL2 + (255,))        # striped wallpaper
    for x in range(30, SW, 120):
        for y in range(40, 820, 90): c.ell((x - 5, y - 5, x + 5, y + 5), (84, 74, 70))                       # little wallpaper motif
    c.shape([(0, 820), (SW, 820), (SW, 1000), (0, 1000)], (88, 66, 50), 2, smooth=False)                       # wainscot
    c.shape([(0, 812), (SW, 812), (SW, 832), (0, 832)], (110, 84, 62), 2, smooth=False)
    for x in range(0, SW, 200): c.stroke([(x, 840), (x, 1000)], 1.4, (60, 46, 36))
    c.shape([(0, 1000), (SW, 1000), (SW, SH), (0, SH)], (56, 44, 38), 0, smooth=False)                        # floor boards
    for y in (1060, 1140, 1240): c.stroke([(0, y), (SW, y)], 1.2, (44, 34, 30))
    # ---- window with curtains + moon
    c.shape([(1480, 160), (2060, 160), (2060, 760), (1480, 760)], (96, 84, 76), 2.4, smooth=False)
    c.shape([(1510, 190), (2030, 190), (2030, 730), (1510, 730)], (22, 30, 54), 2, smooth=False)
    c.ell((1840, 240, 1940, 340), (222, 220, 206), 1.5)
    for k in range(18): c.ell((1530 + (k * 97) % 480, 210 + (k * 53) % 260, 1534 + (k * 97) % 480, 214 + (k * 53) % 260), (200, 200, 210))
    c.stroke([(1770, 190), (1770, 730)], 8, (96, 84, 76)); c.stroke([(1510, 460), (2030, 460)], 8, (96, 84, 76))
    c.shape([(1510, 730), (2030, 730), (2050, 770), (1490, 770)], (110, 96, 86), 2, smooth=False)            # sill
    for side, x0 in ((-1, 1440), (1, 2100)):
        cur = [(x0 - 60, 130), (x0 + 60, 130), (x0 + 66, 500), (x0 + 74, 880), (x0 + 40, 870), (x0 + 10, 884), (x0 - 24, 870), (x0 - 74, 880), (x0 - 66, 500)]
        c.shape(cur, (120, 96, 70), 2.2, smooth=False)
        for k in range(4): c.stroke([(x0 - 40 + k * 26, 140), (x0 - 44 + k * 28, 500), (x0 - 50 + k * 32, 872)], 1.2, (90, 70, 52))
        c.shape([(x0 + 40 * side, 160), (x0 + 60 * side, 160), (x0 + 66 * side, 870), (x0 + 46 * side, 870)], (100, 78, 56), 0, smooth=False)
    c.stroke([(1340, 128), (2200, 128)], 5, (60, 50, 44))
    # ---- framed sepia photo: a young diver on a dock, helmet under his arm
    c.shape([(280, 250), (600, 250), (600, 650), (280, 650)], (96, 70, 46), 2.6, smooth=False)
    c.shape([(304, 274), (576, 274), (576, 626), (304, 626)], (214, 202, 178), 1.6, smooth=False)            # mat
    c.shape([(330, 300), (550, 300), (550, 600), (330, 600)], (168, 146, 112), 1.6, smooth=False)            # photo
    c.shape([(330, 300), (550, 300), (550, 430), (330, 430)], (196, 176, 140), 0, smooth=False)              # sky
    c.shape([(330, 430), (550, 430), (550, 500), (330, 500)], (130, 112, 86), 0, smooth=False)               # sea
    for y in (446, 466, 486): c.stroke([(340, y), (400, y - 2), (460, y)], 1.0, (110, 94, 72))
    c.shape([(330, 500), (550, 500), (550, 600), (330, 600)], (112, 90, 66), 0, smooth=False)                # dock
    for x in range(330, 550, 22): c.stroke([(x, 500), (x - 6, 600)], 1.0, (90, 72, 52))
    D = (70, 58, 46)
    c.shape([(424, 400), (456, 400), (466, 470), (470, 560), (452, 560), (440, 500), (428, 560), (410, 560), (414, 470)], D, 1.2)   # diving suit
    c.ell((426, 364, 454, 398), (150, 126, 96), 1.2)                                                          # face
    c.ell((468, 440, 512, 484), (150, 120, 70), 1.4); c.ell((478, 450, 502, 474), (90, 80, 70), 1.0)          # brass helmet under the arm
    c.shape([(330, 300), (550, 300), (550, 600), (330, 600)], None, 1.4, smooth=False)
    c.stroke([(304, 274), (360, 274)], 3, (236, 226, 200))                                                    # glass glint
    # ---- shelf with books + clock
    c.shape([(700, 360), (1180, 360), (1180, 382), (700, 382)], (100, 76, 54), 2, smooth=False)
    x = 712
    for k, (w, h, cc) in enumerate([(30, 120, (90, 50, 40)), (24, 104, (60, 70, 90)), (36, 128, (110, 96, 60)), (26, 96, (70, 86, 70)), (30, 116, (100, 60, 50)), (40, 92, (120, 110, 90))]):
        c.shape([(x, 360 - h), (x + w, 360 - h), (x + w, 360), (x, 360)], cc, 1.6, smooth=False); c.stroke([(x + 4, 360 - h + 14), (x + w - 4, 360 - h + 14)], 1, sh(cc, 0.6)); x += w + 4
    c.ell((1020, 230, 1140, 350), (150, 120, 80), 2); c.ell((1032, 242, 1128, 338), (226, 220, 200), 1.4)
    c.stroke([(1080, 290), (1080, 256)], 2.4); c.stroke([(1080, 290), (1104, 300)], 2.0)
    # ---- floor lamp: pleated shade, glowing
    c.stroke([(820, 1010), (820, 640)], 6, (50, 40, 32)); c.shape([(760, 1000), (880, 1000), (870, 1020), (770, 1020)], (50, 40, 32), 1.6, smooth=False)
    shade = [(730, 650), (910, 650), (870, 520), (770, 520)]
    c.shape(shade, (224, 196, 130), 2.2, smooth=False)
    for k in range(7): c.stroke([(744 + k * 26, 650), (776 + k * 16, 520)], 1.1, (190, 160, 100))
    c.shape([(740, 650), (900, 650), (880, 664), (760, 664)], (250, 230, 170), 1.4, smooth=False)
    # ---- armchair edge (left foreground)
    c.shape([(-40, 760), (180, 740), (240, 800), (240, 1100), (-40, 1120)], (92, 52, 44), 2.4)
    c.stroke([(0, 820), (200, 800)], 1.4, (70, 40, 34)); c.stroke([(120, 860), (150, 1060)], 1.2, (70, 40, 34))
    rgb, m = c.done()
    # warm lamp glow + cool moonlight
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    glow = np.exp(-(((xx - 820) / 520) ** 2 + ((yy - 640) / 420) ** 2))[..., None] * np.array([70, 50, 20], np.float32)
    moon = np.exp(-(((xx - 1770) / 400) ** 2 + ((yy - 700) / 500) ** 2))[..., None] * np.array([10, 16, 34], np.float32)
    return np.clip(rgb.astype(np.float32) * 0.85 + glow + moon, 0, 255).astype(np.uint8)
