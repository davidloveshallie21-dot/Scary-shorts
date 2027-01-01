"""Full-body characters for the official realtoon style (front view).

The upper body comes from realtoon.person(..., full=True): the top ends at the hip with a rounded hem.
This module draws what is under it: waistband/belt, hips, crotch, thighs, knees, calves, the trouser hem
breaking over the shoes, and real front-view shoes (toes turned slightly out, sole, toe cap, laces).

full_body(look, legs, phase=None, eyes, mouth, lk, brows, pose) -> (rgb float32, mask) 1000 x HT, floor at FLOOR.
phase None = standing; a float = walk cycle (2*pi = two steps), legs + arms alternate, body bobs.
"""
import math, functools, numpy as np, cv2
from dataclasses import dataclass
from PIL import Image, ImageDraw
import realtoon as R
from toonkit import chaikin

INK = R.INK; SS = 2
W, HT, FLOOR = 1000, 2520, 2440
HEM = 1262            # abs y of the top's hem (rel 866 + head centre 400)
CROTCH = 1420


@dataclass(frozen=True)
class Legs:
    pants: tuple = (44, 48, 62)
    shoe: tuple = (36, 30, 28)
    style: str = "pants"          # pants | jeans | skirt
    skirt: tuple = None
    skirt_len: float = 0.62       # 0 = just below the hem, 1 = floor
    sole: tuple = (200, 196, 186)
    shoe_kind: str = "lace"       # lace | sneaker | boot | flat
    belt: tuple = None


def _sh(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)


class _C:
    def __init__(self):
        self.im = Image.new("RGBA", (W * SS, HT * SS), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
        self.sh = Image.new("L", (W * SS, HT * SS), 0); self.sd = ImageDraw.Draw(self.sh)
    def poly(self, pts, fill, lw=R.LINE, smooth=2):
        p = chaikin(pts, smooth, closed=True) if smooth else pts
        q = [(x * SS, y * SS) for x, y in p]
        self.d.polygon(q, fill=fill + (255,))
        if lw: self.d.line(q + [q[0]], fill=INK + (255,), width=lw * SS, joint="curve")
    def line(self, pts, col=INK, lw=1.0, smooth=2):
        p = chaikin(pts, smooth, closed=False) if smooth and len(pts) > 2 else pts
        self.d.line([(x * SS, y * SS) for x, y in p], fill=col + (255,), width=max(1, int(lw * SS)), joint="curve")
    def shadow(self, pts, k=110, smooth=2):
        p = chaikin(pts, smooth, closed=True) if smooth else pts
        self.sd.polygon([(x * SS, y * SS) for x, y in p], fill=k)
    def done(self):
        a = np.array(self.im.resize((W, HT), Image.LANCZOS)).astype(np.float32)
        rgb, m = a[..., :3], a[..., 3] / 255
        s = cv2.GaussianBlur(np.array(self.sh.resize((W, HT), Image.BILINEAR)).astype(np.float32) / 255, (0, 0), 1.4) * m
        return rgb * (1 - 0.34 * s)[..., None], m


def _hip_halfwidth(m):
    """half-width of the top at its hem, from the central run of the upper sprite's mask (hands excluded)"""
    row = m[HEM - 30] > 0.5
    if not row[500]: return 150
    l = r = 500
    while l > 0 and row[l - 1]: l -= 1
    while r < W - 1 and row[r + 1]: r += 1
    return max(120, (r - l) / 2 - 4)


def _rot(pts, c, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]


def _leg(hw, phase, side, female):
    """key points of one leg (side -1 = screen-left). lift 0..1 = this leg is stepping toward camera."""
    lift = fwd = 0.0
    if phase is not None:
        a = phase + (0 if side < 0 else math.pi)
        lift = max(0.0, math.sin(a)); fwd = math.cos(a)
    L = FLOOR - CROTCH
    hip = (500 + side * hw * 1.02, HEM + 40)
    thigh = (500 + side * hw * (1.04 if female else 0.98), CROTCH)                  # outer thigh at crotch height
    kx = 500 + side * hw * 0.44 - side * 8 * lift; ky = CROTCH + L * 0.46 - 100 * lift
    ax = 500 + side * hw * 0.50 - side * 4 * lift; ay = FLOOR - 118 - 140 * lift + 22 * fwd
    return dict(hip=hip, thigh=thigh, knee=(kx, ky), ankle=(ax, ay), lift=lift, fwd=fwd)


def _shoe(c, ax, ay, side, legs, k=1.0, hw=150):
    """front view shoe, toes turned out (classic standing V): heel tucked under the ankle, toe box pointing down-and-out,
    visible sole edge, toe-cap seam, sheen, laces on the vamp. Mirrored per side."""
    w = hw * 0.50 * k; h = 120 * k; top = ay - 12
    S = lambda pts: [(ax + side * u * w, top + v * h) for u, v in pts]
    body = S([(-0.50, 0.0), (0.44, 0.0), (0.80, 0.30), (1.06, 0.62), (1.02, 0.84), (0.72, 0.98), (0.20, 1.00), (-0.30, 0.94), (-0.62, 0.78), (-0.66, 0.40)])
    sole = S([(-0.66, 0.74), (-0.30, 0.90), (0.20, 0.96), (0.72, 0.94), (1.04, 0.80), (1.10, 0.88), (0.76, 1.06), (0.20, 1.10), (-0.32, 1.05), (-0.70, 0.86)])
    col = legs.shoe
    c.poly(body, col, R.LINE)
    c.poly(sole, legs.sole, R.FINE)
    c.line(S([(-0.40, 0.70), (0.20, 0.56), (0.80, 0.58), (0.98, 0.66)]), _sh(col, 0.55), 1.3)                 # toe-cap seam
    c.line(S([(0.10, 0.80), (0.55, 0.76), (0.80, 0.70)]), _sh(col, 2.0) if sum(col) < 300 else _sh(col, 1.1), 2.4)   # sheen on the toe
    if legs.shoe_kind in ("lace", "sneaker"):
        lc = _sh(col, 0.5) if legs.shoe_kind == "lace" else (240, 240, 236)
        for k_ in range(3):
            c.line(S([(-0.26 + k_ * 0.12, 0.12 + k_ * 0.12), (0.26 + k_ * 0.12, 0.08 + k_ * 0.12)]), lc, 1.6, smooth=0)
        if legs.shoe_kind == "sneaker": c.line(S([(-0.60, 0.62), (0.0, 0.70), (0.9, 0.66)]), (180, 180, 176), 1.4)  # side stripe
    if legs.shoe_kind == "boot":
        c.line(S([(-0.55, 0.16), (0.55, 0.16)]), _sh(col, 0.6), 1.2, smooth=0)
    c.shadow(S([(-0.50, 0.0), (0.0, 0.0), (-0.1, 0.6), (-0.3, 0.94), (-0.62, 0.78), (-0.66, 0.40)]) if side > 0 else
             S([(0.44, 0.0), (0.80, 0.30), (1.06, 0.62), (1.02, 0.84), (0.6, 0.6), (0.2, 0.0)]), 130)


def lower_body(look, legs, phase, hw):
    c = _C(); fem = look.female
    G = {s: _leg(hw, phase, s, fem) for s in (-1, 1)}
    col = legs.pants if legs.style != "skirt" else _sh(look.skin, 0.62)   # under a skirt: dark stockings
    if legs.style == "skirt": col = (52, 46, 48)
    # shoes first: the trouser hems break over them
    for s in sorted((-1, 1), key=lambda s: G[s]["lift"]):
        g = G[s]; k = 1.0 + 0.05 * g["lift"] + 0.03 * g["fwd"]
        _shoe(c, g["ankle"][0], g["ankle"][1], s, legs, k, hw)
    # one continuous trouser outline: waist -> hips -> outer thigh -> knee -> calf -> hem -> inner leg -> crotch -> other leg
    def side_pts(s, g, outer=True):
        (kx, ky), (ax, ay) = g["knee"], g["ankle"]
        kw = hw * (0.36 if fem else 0.35); cw = hw * (0.40 if fem else 0.39); aw = hw * 0.27
        if legs.style == "skirt": kw *= 0.74; cw *= 0.78; aw *= 0.74
        if look.build in ("buff", "heavy"): kw *= 1.16; cw *= 1.18; aw *= 1.08
        hem_y = ay + 4
        cy = ky + (ay - ky) * 0.30
        if outer:
            return [(500 + s * hw * 0.98, HEM - 50), g["hip"], g["thigh"], (500 + s * hw * 0.86, CROTCH + (ky - CROTCH) * 0.45), (kx + s * kw, ky), (kx + s * cw * 1.02 + s * 6, cy), (ax + s * aw * 1.08, hem_y - 40),
                    (ax + s * aw * 1.12, hem_y)]
        return [(ax - s * aw * 1.12, hem_y), (ax - s * aw * 1.06, hem_y - 40), (kx - s * cw * 0.96, cy), (kx - s * kw * 0.92, ky), (500 + s * 10, CROTCH + 46)]
    def hem_pts(s, g):
        (ax, ay) = g["ankle"]; aw = hw * 0.27 * (0.74 if legs.style == "skirt" else 1); hem_y = ay + 4
        return [(ax + s * aw * 1.12, hem_y), (ax + s * aw * 0.5, hem_y + 14), (ax - s * aw * 0.5, hem_y + 14), (ax - s * aw * 1.12, hem_y)]
    L_, R_ = G[-1], G[1]
    left = side_pts(-1, L_) + hem_pts(-1, L_)[1:3] + side_pts(-1, L_, False)
    right_inner = side_pts(1, R_, False)[::-1]                       # crotch -> knee -> hem (inner side of right leg)
    right = right_inner + hem_pts(1, R_)[::-1][1:3] + side_pts(1, R_)[::-1]
    c.poly(left + [(500, CROTCH + 28)] + right, col, R.LINE)
    # where the two legs overlap when one steps forward, redraw the stepping leg on top
    for s in (-1, 1):
        g = G[s]
        if g["lift"] > 0.25:
            pts = side_pts(s, g)[2:] + hem_pts(s, g)[1:3] + side_pts(s, g, False) + [(500 + s * 4, CROTCH + 10)]
            c.poly(pts, col, R.LINE)
    shade = _sh(col, 0.55)
    for s in (-1, 1):
        g = G[s]; (kx, ky), (ax, ay) = g["knee"], g["ankle"]; lift = g["lift"]; kw = hw * 0.4
        # shadow on the side away from the light (light from screen-left) + inner thigh
        c.shadow([(g["thigh"][0] - s * 26 if s > 0 else g["thigh"][0] + 26, CROTCH), (kx + kw * 0.95, ky), (ax + hw * 0.3, ay), (ax + hw * 0.06, ay), (kx + kw * 0.2, ky), (500 + 14 * s, CROTCH + 40)] if s > 0 else
                 [(500 - 12, CROTCH + 40), (kx + kw * 0.85, ky), (ax + hw * 0.32, ay), (ax + hw * 0.16, ay), (kx + kw * 0.5, ky), (500 - 40, CROTCH + 30)], 80)
        if legs.style == "skirt": continue
        c.line([(kx - kw * 0.55, ky - 12 - 22 * lift), (kx - 4, ky - 2 - 24 * lift), (kx + kw * 0.5, ky - 14 - 22 * lift)], shade, 1.4)        # knee creases
        c.line([(kx - kw * 0.35, ky + 30), (kx + kw * 0.05, ky + 40)], _sh(col, 0.62), 1.0)
        c.line([(ax - hw * 0.24, ay - 26), (ax - hw * 0.04, ay - 12), (ax + hw * 0.2, ay - 28)], _sh(col, 0.6), 1.2)                            # break over the shoe
        c.line([(500 + s * hw * 0.45, CROTCH - 40), (kx - s * 6, ky - 110)], _sh(col, 0.78), 1.0)                                                     # front crease
        c.line([(500 + s * 30, CROTCH + 20), (500 + s * hw * 0.5, CROTCH + 70)], shade, 1.2)                                                           # crotch fold
        if legs.style == "jeans":
            c.line([g["hip"], g["thigh"], (kx + s * kw * 1.0, ky), (ax + s * hw * 0.33, ay + 4)], _sh(col, 1.4), 1.0)                                # outer seam stitching
            c.line([(500 + s * hw * 0.86, HEM + 6), (500 + s * hw * 0.55, HEM + 26), (500 + s * hw * 0.40, HEM + 4)], _sh(col, 0.55), 1.4)            # front pocket
    if legs.style != "skirt":
        c.line([(500, HEM - 4), (500, CROTCH - 20), (488, CROTCH + 14)], shade, 1.4)                                                                  # fly
        c.line([(512, HEM - 4), (512, CROTCH - 40), (500, CROTCH - 6)], _sh(col, 0.7), 1.0)
        if legs.belt:
            c.poly([(500 - hw * 1.0, HEM - 26), (500 + hw * 1.0, HEM - 26), (500 + hw * 1.01, HEM + 4), (500 - hw * 1.01, HEM + 4)], legs.belt, R.FINE, smooth=0)
    else:
        sk = legs.skirt or legs.pants
        yb = HEM + (FLOOR - HEM) * legs.skirt_len
        sw = 0 if phase is None else 16 * math.sin(phase)
        fl = hw * 1.30
        pts = [(500 - hw * 0.98, HEM - 50), (500 + hw * 0.98, HEM - 50), (500 + hw * 1.06, HEM + 80), (500 + fl + sw, yb - 18), (500 + fl * 0.5 + sw, yb + 8), (500 + sw, yb - 2),
               (500 - fl * 0.5 + sw, yb + 8), (500 - fl + sw, yb - 18), (500 - hw * 1.06, HEM + 80)]
        c.poly(pts, sk, R.LINE)
        for k in (-0.6, -0.2, 0.25, 0.65):
            c.line([(500 + hw * k * 0.9, HEM + 60), (500 + fl * k * 0.95 + sw, yb - 10)], _sh(sk, 0.6), 1.2)
        c.shadow([(500 + hw * 0.3, HEM), (500 + hw, HEM), (500 + fl + sw, yb - 18), (500 + fl * 0.35 + sw, yb)], 110)
    return c.done()


@functools.lru_cache(maxsize=256)
def _upper(look, pose, eyes, mouth, lk, brows):
    return R.person(look, pose, eyes, mouth, lk, brows, True)


def full_body(look, legs, phase=None, eyes="open", mouth="closed", lk=(0.0, 0.0), brows="neutral", pose="idle"):
    if phase is not None and pose == "idle":
        pose = "walk%d" % int(round(4 * math.sin(phase)))
    up_rgb, up_m = _upper(look, pose, eyes, mouth, tuple(lk), brows)
    hw = _hip_halfwidth(up_m)
    bob = 0 if phase is None else -12 * abs(math.cos(phase))
    lo_rgb, lo_m = lower_body(look, legs, phase, hw)
    rgb, m = lo_rgb, lo_m.copy()
    oy = int(round(bob)); h = up_rgb.shape[0]
    up = np.zeros((HT, W, 3), np.float32); um = np.zeros((HT, W), np.float32)
    up[max(0, oy):h + oy] = up_rgb[max(0, -oy):].astype(np.float32); um[max(0, oy):h + oy] = up_m[max(0, -oy):]
    rgb = rgb * (1 - um[..., None]) + up * um[..., None]; m = np.maximum(m, um)
    return np.clip(rgb, 0, 255).astype(np.uint8), m.astype(np.float32)
