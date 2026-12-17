"""Night Shift Tales cut-out character rig: full-body characters that walk, run, turn their heads, breathe, blink smoothly
and lip-sync to a voice track. Same look as the toolkit (thin ink outlines, flat color + cel shade).

    from rig import Rig, Style, lipsync_env
    ines = Rig(Style(skin=(196,146,110), hair_style="bob", top=(52,82,68), ...))
    ines.draw(layer, x, y_ground, scale, t, act="walk", turn=0.7, look=(0.5,0), arms="flash", eyes="open", mouth="auto", speech=env)

Everything is drawn into `layer` (RGB uint8, any size) at character position x (feet center) and ground line y.
Height at scale 1.0 is ~1000 px (feet to top of head)."""
import math, functools, numpy as np, cv2
from dataclasses import dataclass, field, astuple
from toonkit import Toon, INK, LW, shade, blend

# ---------------------------------------------------------------- style
@dataclass(frozen=True)
class Style:
    skin: tuple = (226, 196, 172)
    hair: tuple = (96, 62, 40)
    hair_style: str = "short"      # short | bob | ponytail | long | bald | cap | curly
    hair_accent: tuple = None       # e.g. a silver streak (bob) or scrunchie color (ponytail)
    top: tuple = (44, 52, 78)       # jacket / shirt
    top_style: str = "jacket"       # jacket | hoodie | coat | shirt
    collar: tuple = (200, 204, 200)
    pants: tuple = (40, 44, 60)
    shoes: tuple = (30, 30, 34)
    badge: bool = False
    mustache: tuple = None          # color, or None
    beard: tuple = None
    glasses: bool = False
    hat: tuple = None               # cap color (with hair_style "cap")
    eye_col: tuple = (40, 26, 18)
    lip: tuple = (150, 70, 70)
    gray_skin_eyes: bool = False    # monster copy: black eyes, gray skin should be passed in skin

def _sd(c, k=0.8): return shade(c, k)

# ---------------------------------------------------------------- pivot paste (only touches the covered region)
def put_pivot(dst, spr, pivot, pos, ang=0.0, sc=1.0, alpha=1.0, flip=False):
    """paste sprite so that its `pivot` (sprite px) lands on `pos` (dst px), rotated by ang (deg, clockwise) and scaled"""
    rgb, m = spr; h, w = m.shape
    px, py = pivot
    if flip: rgb, m = rgb[:, ::-1], m[:, ::-1]; px = w - px; ang = -ang
    a = math.radians(ang); ca, sa = math.cos(a) * sc, math.sin(a) * sc
    M = np.float32([[ca, -sa, pos[0] - ca * px + sa * py], [sa, ca, pos[1] - sa * px - ca * py]])
    cs = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ M.T
    x0, y0 = int(max(0, math.floor(cs[:, 0].min()))), int(max(0, math.floor(cs[:, 1].min())))
    x1, y1 = int(min(dst.shape[1], math.ceil(cs[:, 0].max()))), int(min(dst.shape[0], math.ceil(cs[:, 1].max())))
    if x1 <= x0 or y1 <= y0: return dst
    M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    r2 = cv2.warpAffine(np.ascontiguousarray(rgb), M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    m2 = cv2.warpAffine(np.ascontiguousarray(m), M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    dst[y0:y1, x0:x1] = blend(dst[y0:y1, x0:x1], r2, m2 * alpha)
    return dst

# ---------------------------------------------------------------- part sprites (cached per style)
HEAD_W, HEAD_H, HEAD_PIV = 420, 520, (210, 430)   # pivot = neck point
HEAD_K = 0.74  # head drawn at 74% so the body reads as an adult
@functools.lru_cache(maxsize=2048)
def head(st: Style, turn=0.0, eyes="open", mouth="closed", look=(0.0, 0.0)):
    """turn: -1 (facing screen-left) .. 1 (facing screen-right), quantized by the caller; eyes: open|wide|half|closed|down|black"""
    t = Toon(HEAD_W, HEAD_H, sprite=True); cx, cy = 210, 250
    sk, skd = st.skin, _sd(st.skin, 0.82)
    tx = turn * 34   # features shift toward facing side
    X = lambda x: cx + x; Y = lambda y: cy + y; pt = lambda pts: [(X(x), Y(y)) for x, y in pts]
    hs = st.hair_style
    # back hair (behind head)
    if hs in ("bob", "long"):
        L = 150 if hs == "bob" else 330
        t.poly(pt([(-118 - tx * 0.3, -20), (-112, L), (112, L), (118 - tx * 0.3, -20), (0, -150)]), st.hair)
    if hs == "ponytail":
        sx = -1 if turn > 0 else 1
        t.poly(pt([(sx * 60, -150), (sx * 150, -110), (sx * 170, 20), (sx * 150, 160), (sx * 110, 200), (sx * 115, 40), (sx * 90, -80)]), st.hair)
    # neck
    t.poly(pt([(-38 + tx * 0.2, 120), (38 + tx * 0.2, 120), (44, 190), (-44, 190)]), skd)
    # ears (far ear hidden when turned)
    for k in (-1, 1):
        if turn * k < -0.5: continue
        ex = k * (112 - abs(turn) * 18) - tx * 0.6
        t.ell((X(ex - 18), Y(-20), X(ex + 18), Y(46)), sk if k < 0 else skd)
    # skull/face: jaw swings with turn
    jw = 100 - abs(turn) * 8
    head = pt([(-108, -100), (-112, 0), (-96 + tx * 0.5, 80), (-58 + tx * 0.8, 140), (-20 + tx, 166), (20 + tx, 166), (58 + tx * 0.8, 140), (96 + tx * 0.5, 80), (112, 0), (108, -100),
               (66, -162), (0, -178), (-66, -162)])
    t.poly(head, sk)
    shx = -1 if turn > 0.25 else 1   # shaded side is the side turned away
    t.poly(pt([(shx * 60, -150), (shx * 108, -100), (shx * 112, 0), (shx * 96, 80), (shx * 58, 140), (shx * 30 + tx, 162), (shx * 62 + tx * 0.5, 70), (shx * 78, -20)]), skd, 0)
    t.poly(head, None)
    # brows / eyes
    worried = eyes == "wide"; by = -62 if worried else -54
    sep = 52 - abs(turn) * 10
    for k in (-1, 1):
        ex = k * sep + tx; far = (turn * k < -0.3); ew = 28 * (0.75 if far else 1.0)
        t.line(pt([(ex - ew - 4, by + 6 * k * 0 + (4 if worried and k > 0 else 0)), (ex, by - 4), (ex + ew + 4, by + (4 if worried and k < 0 else 0))]), st.hair if hs not in ("bald", "cap") else _sd(st.skin, 0.55), 5)
        if st.gray_skin_eyes or eyes == "black":
            t.ell((X(ex - ew - 6), Y(-62), X(ex + ew + 6), Y(4)), (8, 8, 12), 3); t.ell((X(ex - 10), Y(-46), X(ex - 2), Y(-38)), (230, 236, 240), 0); continue
        if eyes == "closed":
            t.arc((X(ex - ew), Y(-40), X(ex + ew), Y(-10)), 20, 160, INK, 4); continue
        top = {"half": -32, "wide": -56, "down": -30, "squint": -30}.get(eyes, -46)
        t.ell((X(ex - ew), Y(top), X(ex + ew), Y(-8)), (246, 242, 236))
        pr = 6 if worried else 9
        lx, ly = (look[0], 0.8) if eyes == "down" else look
        px, py = ex + lx * ew * 0.45 + turn * 4, (top - 8) / 2 + ly * 8
        t.ell((X(px - pr), Y(py - pr), X(px + pr), Y(py + pr)), st.eye_col, 0); t.ell((X(px - 2), Y(py - 5), X(px + 2), Y(py - 1)), (255, 255, 255), 0)
        if eyes in ("half", "down", "squint"):
            t.poly(pt([(ex - ew - 2, top - 2), (ex + ew + 2, top - 2), (ex + ew + 2, top + 9), (ex - ew - 2, top + 9)]), sk, 0); t.line(pt([(ex - ew, top + 8), (ex + ew, top + 8)]), INK, 4)
        else: t.arc((X(ex - ew - 2), Y(top - 4), X(ex + ew + 2), Y(-10)), 200, 340, INK, 5)
    if st.glasses:
        for k in (-1, 1): t.ell((X(k * sep + tx - 34), Y(-60), X(k * sep + tx + 34), Y(-2)), None, 4, (40, 36, 40))
        t.line(pt([(-sep + tx + 34, -32), (sep + tx - 34, -32)]), (40, 36, 40), 4)
    # nose: points toward the facing side
    nx = tx * 1.4
    t.line(pt([(nx - 2, -18), (nx + turn * 14 - 8, 40), (nx + turn * 18, 50), (nx + 14 + turn * 6, 44)]), _sd(skd, 0.82), 4)
    # mouth
    mx, my = tx * 1.1, 98; LIP = st.lip
    if st.mustache: pass
    if mouth == "closed": t.line(pt([(mx - 24, my), (mx, my + 3), (mx + 24, my)]), LIP, 5)
    elif mouth == "smile": t.arc((X(mx - 32), Y(my - 30), X(mx + 32), Y(my + 10)), 20, 160, LIP, 5)
    elif mouth == "small": t.ell((X(mx - 14), Y(my - 6), X(mx + 14), Y(my + 10)), (100, 34, 40), 3)
    elif mouth == "open": t.poly(pt([(mx - 26, my - 8), (mx, my - 12), (mx + 26, my - 8), (mx + 18, my + 16), (mx, my + 22), (mx - 18, my + 16)]), (100, 34, 40)); t.line(pt([(mx - 18, my - 6), (mx + 18, my - 6)]), (240, 236, 230), 4)
    elif mouth == "wide": t.poly(pt([(mx - 30, my - 12), (mx, my - 16), (mx + 30, my - 12), (mx + 22, my + 26), (mx, my + 34), (mx - 22, my + 26)]), (90, 28, 36)); t.line(pt([(mx - 22, my - 10), (mx + 22, my - 10)]), (240, 236, 230), 5)
    elif mouth == "grin":
        gw = 96
        t.poly(pt([(mx - gw, my - 30), (mx - gw * 0.5, my - 8), (mx, my - 4), (mx + gw * 0.5, my - 8), (mx + gw, my - 30), (mx + gw * 0.7, my + 26), (mx, my + 44), (mx - gw * 0.7, my + 26)]), (50, 12, 20))
        for x in np.linspace(-gw * 0.85, gw * 0.85, 13): t.line(pt([(mx + x, my - 14 + 0.002 * x * x), (mx + x + 3, my + 4 + 0.001 * x * x)]), (236, 232, 214), 4)
    else: t.ell((X(mx - 20), Y(my - 14), X(mx + 20), Y(my + 36)), (86, 26, 34))  # gasp
    if st.mustache:
        t.poly(pt([(mx - 66, my - 10), (mx - 40, my - 36), (mx, my - 30), (mx + 40, my - 36), (mx + 66, my - 10), (mx + 40, my - 18), (mx, my - 14), (mx - 40, my - 18)]), st.mustache)
    if st.beard:
        t.poly(pt([(-100 + tx * 0.5, 40), (-60 + tx * 0.8, 140), (tx, 176), (60 + tx * 0.8, 140), (100 + tx * 0.5, 40), (70 + tx, 120), (tx, 140), (-70 + tx, 120)]), st.beard)
    # front hair
    if hs == "bob":
        t.poly(pt([(-122, 110), (-128, -40), (-110, -150), (-50, -196), (16, -204), (80, -186), (122, -140), (134, -40), (128, 110), (104, 120), (104, -40), (84, -104), (44, -90), (-6, -104), (-50, -84), (-84, -98), (-104, -40), (-98, 120)]), st.hair)
        if st.hair_accent: t.poly(pt([(-42 + tx * 0.3, -192), (-6 + tx * 0.3, -202), (-42 + tx * 0.3, -104), (-78 + tx * 0.3, -86), (-64 + tx * 0.3, -140)]), st.hair_accent, 2)
    elif hs in ("short", "long", "ponytail", "curly"):
        t.poly(pt([(-114, -30), (-122, -110), (-90, -172), (-30, -202), (40, -200), (98, -172), (124, -110), (116, -30), (104, -84), (84, -104), (66, -70), (40, -104), (10, -66), (-20, -104), (-50, -68), (-80, -104), (-100, -80)]), st.hair)
        if hs == "curly":
            for (x, y, r) in ((-100, -150, 32), (-50, -196, 36), (10, -208, 36), (66, -192, 34), (108, -140, 30), (-120, -90, 26), (124, -86, 24)): t.ell((X(x - r), Y(y - r), X(x + r), Y(y + r)), st.hair)
        if hs == "ponytail" and st.hair_accent: t.rect((X(-10), Y(-214), X(22), Y(-190)), st.hair_accent, 2, 6)
    elif hs == "cap":
        hc = st.hat or (40, 52, 80)
        for k in (-1, 1): t.poly(pt([(k * 106, -90), (k * 122, -30), (k * 110, 30), (k * 98, -40)]), st.hair, 2)
        t.poly(pt([(-118, -86), (-106, -168), (-40, -212), (40, -212), (106, -168), (118, -86)]), hc)
        t.poly(pt([(-122 + tx * 0.6, -94), (122 + tx * 0.6, -94), (140 + tx * 1.6, -66), (-140 + tx * 1.6, -66)]), _sd(hc, 0.75))
    return t.done()

def _limb(L, w0, w1, col, end=None, end_col=None):
    """tapered limb hanging from pivot (px, w0/2): w0 wide at the top, w1 at the bottom, rounded joints"""
    W_ = int(max(w0, w1) * 2.6 + 40); t = Toon(W_, int(L + w0 + 90), sprite=True); px, py = W_ / 2, w0 / 2 + 4
    t.ell((px - w0 / 2, py - w0 / 2, px + w0 / 2, py + w0 / 2), col)
    t.ell((px - w1 / 2, py + L - w1 / 2, px + w1 / 2, py + L + w1 / 2), col)
    body = [(px - w0 / 2, py), (px + w0 / 2, py), (px + w1 / 2, py + L), (px - w1 / 2, py + L)]
    t.poly(body, col, 0); t.line([(px - w0 / 2, py), (px - w1 / 2, py + L)], INK, LW); t.line([(px + w0 / 2, py), (px + w1 / 2, py + L)], INK, LW)
    t.poly([(px + w0 * 0.12, py), (px + w0 / 2 - 3, py), (px + w1 / 2 - 3, py + L), (px + w1 * 0.12, py + L)], _sd(col, 0.8), 0)
    if end == "hand":
        sk = end_col; hy = py + L + w1 * 0.3
        t.poly([(px - w1 * 0.55, hy - 6), (px + w1 * 0.55, hy - 6), (px + w1 * 0.7, hy + w1 * 0.9), (px + w1 * 0.2, hy + w1 * 1.35), (px - w1 * 0.45, hy + w1 * 1.2), (px - w1 * 0.7, hy + w1 * 0.6)], sk)
        t.line([(px - w1 * 0.62, hy + w1 * 0.35), (px - w1 * 0.95, hy + w1 * 0.8)], sk, int(w1 * 0.35)); t.line([(px - w1 * 0.62, hy + w1 * 0.35), (px - w1 * 0.95, hy + w1 * 0.8)], INK, 2)
        t.rect((px - w1 * 0.58, py + L - w1 * 0.25, px + w1 * 0.58, py + L + w1 * 0.25), _sd(col, 0.85), 2, 6)  # cuff
    if end == "shoe":
        sy = py + L + w1 * 0.2
        t.poly([(px - w1 * 0.6, sy - 10), (px + w1 * 0.5, sy - 10), (px + w1 * 1.1, sy + 8), (px + w1 * 1.5, sy + 26), (px + w1 * 1.5, sy + 40), (px - w1 * 0.65, sy + 40)], end_col)
        t.line([(px - w1 * 0.65, sy + 32), (px + w1 * 1.5, sy + 32)], _sd(end_col, 0.6), 3)
    return t.done(), (px, py)

@functools.lru_cache(maxsize=256)
def parts(st: Style):
    P = {}
    sleeve = st.top
    P["uarm"] = _limb(165, 58, 46, sleeve)
    P["farm"] = _limb(150, 46, 38, sleeve, "hand", st.skin)
    P["thigh"] = _limb(215, 76, 58, st.pants)
    P["shin"] = _limb(200, 58, 44, st.pants, "shoe", st.shoes)
    return P

TOR_W, TOR_H, TOR_PIV = 420, 520, (210, 460)  # pivot = hip center
@functools.lru_cache(maxsize=64)
def torso(st: Style, turn_q=0.0):
    t = Toon(TOR_W, TOR_H, sprite=True); cx, hip = 210, 460
    sq = 1 - abs(turn_q) * 0.18; X = lambda x: cx + x * sq
    top, topd = st.top, _sd(st.top, 0.78)
    body = [(X(-125), 120), (X(125), 120), (X(108), 300), (X(100), hip + 10), (X(-100), hip + 10), (X(-108), 300)]
    if st.top_style == "coat": body = [(X(-130), 120), (X(130), 120), (X(122), 320), (X(128), hip + 60), (X(-128), hip + 60), (X(-122), 320)]
    t.poly(body, top)
    shx = -1 if turn_q > 0.25 else 1
    t.poly([(X(shx * 40), 126), (X(shx * 125), 120), (X(shx * 108), 300), (X(shx * 100), hip + 10), (X(shx * 40), hip + 10)], topd, 0)
    t.poly(body, None)
    nx = cx + turn_q * 26
    if st.top_style in ("jacket", "coat"):
        t.poly([(nx - 46, 112), (nx, 196), (nx + 46, 112)], st.collar)
        t.poly([(nx - 66, 112), (nx - 6, 220), (nx - 70, 280), (nx - 104, 124)], topd); t.poly([(nx + 66, 112), (nx + 6, 220), (nx + 70, 280), (nx + 104, 124)], _sd(topd, 0.9))
        t.line([(nx, 206), (nx, hip + 6)], _sd(topd, 0.75), 4)
        if st.top_style == "coat":
            for k in range(3): t.ell((nx - 9, 260 + k * 60, nx + 9, 278 + k * 60), (40, 30, 24), 0)
    elif st.top_style == "hoodie":
        t.poly([(nx - 110, 110), (nx - 50, 160), (nx + 50, 160), (nx + 110, 110), (nx + 80, 84), (nx - 80, 84)], topd)
        for k in (-1, 1): t.line([(nx + k * 26, 160), (nx + k * 30, 250)], (240, 236, 226), 5)
        t.poly([(nx - 80, 340), (nx + 80, 340), (nx + 96, 430), (nx - 96, 430)], topd)
    else:
        t.poly([(nx - 40, 112), (nx, 150), (nx + 40, 112)], st.collar)
    if st.badge:
        bx = nx - 62 - turn_q * 10
        t.poly([(bx - 20, 190), (bx + 16, 186), (bx + 18, 220), (bx - 2, 236), (bx - 22, 220)], (206, 210, 220), 2)
    t.rect((X(-102), hip - 14, X(102), hip + 14), _sd(st.pants, 0.7), 2)  # belt line
    return t.done()

# ---------------------------------------------------------------- poses
# arm angles in degrees: (upper, fore) measured from straight down; positive = swing toward the facing direction
ARM_POSES = {
    "down": ((4, 6), (4, 6)),
    "flash": ((70, 20), (6, 8)),          # near arm forward holding a flashlight
    "phone": ((30, 140), (4, 6)),         # near hand up at the ear
    "hands_up": ((120, 75), (115, 80)),   # both hands up by the face
    "reach": ((85, 5), (10, 10)),
    "touch_head": ((160, 40), (4, 6)),
    "cross": ((20, 110), (20, 110)),
}

def lipsync_env(vo, sr=48000, fps=30, smooth=2):
    """vo: mono voice array (only the character's own lines). returns per-frame mouth openness 0..1"""
    n = int(len(vo) / sr * fps) + 1; hop = sr // fps
    e = np.array([np.sqrt(np.mean(vo[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(vo) else 0 for i in range(n)])
    if e.max() > 0: e = e / np.percentile(e[e > 0], 95)
    if smooth: e = np.convolve(e, np.ones(smooth) / smooth, "same")
    return np.clip(e, 0, 1)

def mouth_from(env, t, fps=30, shapes=("closed", "small", "open", "wide")):
    if env is None: return shapes[0]
    i = int(t * fps)
    if i < 0 or i >= len(env): return shapes[0]
    v = env[i]; return shapes[0] if v < 0.12 else shapes[1] if v < 0.35 else shapes[2] if v < 0.7 else shapes[3]

def smooth_blink(t, off=0.0, per=3.7):
    """returns eyes override during a blink: half -> closed -> half (5 frames)"""
    p = (t + off) % per
    if p < 0.033: return "half"
    if p < 0.10: return "closed"
    if p < 0.14: return "half"
    return None

# ---------------------------------------------------------------- the rig
class Rig:
    def __init__(self, style: Style):
        self.st = style; self.P = parts(style)

    def draw(self, dst, x, y, sc=1.0, t=0.0, act="idle", turn=0.0, look=(0.0, 0.0), arms="down", arms_to=None, arms_k=0.0,
             eyes="open", mouth="closed", speech=None, blink=True, tilt=0.0, alpha=1.0, phase=0.0, speed=1.0, lean=0.0, prop=None, reach=None):
        """act: idle | walk | run | sneak | shiver ; turn -1..1 ; arms: preset name (blend toward arms_to by arms_k);
        mouth: shape name or 'auto' (lip-sync from `speech` env) ; prop: 'flashlight' | 'phone' | None
        reach: near hand target (x, y) in layer px (2-bone IK), or "ear" / "mouth" / "head" relative to the head"""
        st = self.st; P = self.P
        d = 1 if turn >= 0 else -1
        # --- body motion
        ph = (t * speed + phase) * 2 * math.pi
        legA = legB = 0.0; kneeA = kneeB = 0.0; bob = 0.0; swing = 0.0; lean_ = lean
        if act == "walk":
            legA, legB = 26 * math.sin(ph), -26 * math.sin(ph)
            kneeA, kneeB = 28 * max(0, -math.cos(ph)), 28 * max(0, math.cos(ph))
            bob = -10 * abs(math.cos(ph)); swing = 22 * math.sin(ph); lean_ += 3
        elif act == "sneak":
            legA, legB = 16 * math.sin(ph), -16 * math.sin(ph)
            kneeA, kneeB = 18 + 14 * max(0, -math.cos(ph)), 18 + 14 * max(0, math.cos(ph))
            bob = 24 - 6 * abs(math.cos(ph)); swing = 8 * math.sin(ph); lean_ += 8
        elif act == "run":
            legA, legB = 46 * math.sin(ph), -46 * math.sin(ph)
            kneeA, kneeB = 70 * max(0, -math.cos(ph)) + 10, 70 * max(0, math.cos(ph)) + 10
            bob = -22 * abs(math.cos(ph)); swing = 48 * math.sin(ph); lean_ += 12
        elif act == "shiver":
            bob = 2 * math.sin(t * 40)
        breath = math.sin(t * 1.7 + phase)
        if act in ("idle", "shiver"): bob += 3 * breath
        hip = (x, y - 448 * sc + bob * sc)
        tor_ang = lean_ * d + (1.2 * breath if act == "idle" else 0)
        # --- arm angles
        (ua_n, fa_n), (ua_f, fa_f) = ARM_POSES[arms]
        if arms_to:
            (b1, b2), (b3, b4) = ARM_POSES[arms_to]; k = max(0.0, min(1.0, arms_k)); k = k * k * (3 - 2 * k)
            ua_n, fa_n, ua_f, fa_f = ua_n + (b1 - ua_n) * k, fa_n + (b2 - fa_n) * k, ua_f + (b3 - ua_f) * k, fa_f + (b4 - fa_f) * k
        if arms == "down" and (arms_to in (None, "down") or arms_k <= 0):
            ua_n, ua_f = ua_n - swing, ua_f + swing; fa_n += abs(swing) * 0.4; fa_f += abs(swing) * 0.4
            if act == "run": fa_n, fa_f = 80, 80
        # --- helpers
        def rot(p, ang, origin):
            a = math.radians(ang); px, py = p[0] - origin[0], p[1] - origin[1]
            return (origin[0] + px * math.cos(a) - py * math.sin(a), origin[1] + px * math.sin(a) + py * math.cos(a))
        tq = round(turn * 4) / 4
        squ = 1 - abs(tq) * 0.18
        sh_n = rot((hip[0] + d * 100 * squ * sc, hip[1] - 310 * sc), tor_ang, hip)   # near shoulder (facing side)
        sh_f = rot((hip[0] - d * 100 * squ * sc, hip[1] - 310 * sc), tor_ang, hip)
        neck = rot((hip[0] + tq * 26 * sc, hip[1] - 350 * sc), tor_ang, hip)
        hp_n = (hip[0] + d * 52 * squ * sc, hip[1]); hp_f = (hip[0] - d * 52 * squ * sc, hip[1])
        def leg(hp, a_th, a_kn, far):
            spr, pv = P["thigh"]; a1 = -a_th * d
            knee = rot((hp[0], hp[1] + 215 * sc), a1, hp)
            put_pivot(dst, (shade_spr(spr, far)), pv, hp, a1, sc, alpha, flip=d < 0)
            spr2, pv2 = P["shin"]; a2 = a1 + a_kn * d
            put_pivot(dst, shade_spr(spr2, far), pv2, knee, a2, sc, alpha, flip=d < 0)
        def arm(sh, ua, fa, far, ik=None):
            spr, pv = P["uarm"]; a1 = -ua * d
            if ik is not None:
                L1, L2 = 165 * sc, 190 * sc; dx, dy = ik[0] - sh[0], ik[1] - sh[1]; dd = max(1e-3, min(L1 + L2 - 1, math.hypot(dx, dy)))
                th = math.atan2(-dx, dy); al = math.acos(max(-1, min(1, (L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd))))
                a1 = math.degrees(th + al * d)
            el = rot((sh[0], sh[1] + 165 * sc), a1, sh)
            put_pivot(dst, shade_spr(spr, far), pv, sh, a1, sc, alpha, flip=d < 0)
            spr2, pv2 = P["farm"]; a2 = a1 - fa * d
            if ik is not None: a2 = math.degrees(math.atan2(-(ik[0] - el[0]), ik[1] - el[1]))
            put_pivot(dst, shade_spr(spr2, far), pv2, el, a2, sc, alpha, flip=d < 0)
            hand = rot((el[0], el[1] + 170 * sc), a2, el)
            return hand, a2
        # --- draw back to front
        leg(hp_f, legB, kneeB, True)
        arm(sh_f, ua_f, fa_f, True)
        leg(hp_n, legA, kneeA, False)
        put_pivot(dst, torso(st, tq), TOR_PIV, hip, tor_ang, sc, alpha)
        # head
        e = eyes
        if blink and e in ("open", "wide", "half", "down"):
            b = smooth_blink(t, phase)
            if b: e = b
        m = mouth_from(speech, t) if mouth == "auto" else mouth
        lq = (round(look[0] * 4) / 4, round(look[1] * 4) / 4)
        hd = head(st, tq, e, m, lq)
        hang = tor_ang + tilt + (1.5 * math.sin(t * 1.3 + phase) if act == "idle" else 0)
        put_pivot(dst, hd, HEAD_PIV, (neck[0], neck[1] + 34 * sc), hang, sc * HEAD_K, alpha)
        ik = reach
        if isinstance(reach, str):
            hy = {"ear": -70, "mouth": 10, "head": -300}[reach]; hx = {"ear": 125, "mouth": 40, "head": 40}[reach]
            ik = rot((neck[0] + d * hx * sc * HEAD_K, neck[1] + hy * sc * HEAD_K), hang, neck)
        hand, a2 = arm(sh_n, ua_n, fa_n, False, ik)
        if prop == "flashlight":
            fl = _flashlight(); put_pivot(dst, fl, (20, 30), hand, a2 - 90 * d if d > 0 else a2 + 90, sc, alpha, flip=d < 0)
        elif prop == "phone":
            put_pivot(dst, _phone(), (30, 150), hand, 0 + tilt, sc * 0.55, alpha)
        return dict(hand=hand, neck=neck, hip=hip)

@functools.lru_cache(maxsize=4)
def _flashlight():
    t = Toon(200, 60, sprite=True); t.rect((10, 12, 150, 48), (60, 60, 66), LW, 10); t.ell((140, 4, 190, 56), (250, 240, 200), LW)
    return t.done()
@functools.lru_cache(maxsize=4)
def _phone():
    t = Toon(60, 240, sprite=True); t.rect((8, 8, 52, 232), (230, 226, 210), LW, 22); return t.done()

_SH = {}
def shade_spr(spr, far):
    if not far: return spr
    k = id(spr[0])
    if k not in _SH: _SH[k] = ((spr[0].astype(np.float32) * 0.72).astype(np.uint8), spr[1])
    return _SH[k]

# ---------------------------------------------------------------- ready-made styles (same characters as the art files)
INES = Style(skin=(196, 146, 110), hair=(26, 22, 28), hair_style="bob", hair_accent=(196, 198, 210), top=(52, 82, 68), collar=(200, 204, 200),
             pants=(36, 40, 50), shoes=(24, 24, 28), badge=True)
INES_COPY = Style(skin=(146, 160, 164), hair=(26, 22, 28), hair_style="bob", hair_accent=(196, 198, 210), top=(52, 82, 68), pants=(36, 40, 50), badge=True, gray_skin_eyes=True)
WALT = Style(skin=(232, 196, 176), hair=(226, 226, 222), hair_style="cap", hat=(40, 52, 80), top=(112, 82, 58), top_style="coat", collar=(150, 40, 40),
             pants=(60, 56, 50), shoes=(40, 30, 24), mustache=(236, 236, 232), lip=(150, 80, 80))
CLERK = Style(skin=(226, 196, 172), hair=(96, 62, 40), hair_style="curly", top=(44, 52, 78), collar=(70, 96, 130))
NINA = Style(skin=(224, 180, 142), hair=(30, 24, 32), hair_style="ponytail", hair_accent=(200, 40, 110), top=(224, 166, 48), top_style="hoodie", pants=(50, 70, 110), shoes=(230, 230, 226))
JANITOR = Style(skin=(120, 82, 60), hair=(170, 170, 170), hair_style="bald", top=(110, 116, 70), top_style="shirt", pants=(110, 116, 70), beard=(180, 180, 180), glasses=True)
