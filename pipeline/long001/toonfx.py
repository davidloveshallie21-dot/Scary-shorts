"""Polish layer for the Night Shift Tales cartoon style (same art, more life):
- characters: breathing, idle sway, smooth 4-frame blinks, eye darts, lip-sync to the voice track, soft drop shadow
- camera: handheld drift, depth of field on close shots
- atmosphere: water caustics (aquarium/underwater light), dust motes in light, bloom on bright lights
Everything is cheap enough for 15-minute renders on 2 cores."""
import math, functools, numpy as np, cv2
from toonkit import blend

# ---------------------------------------------------------------- character life
def blink_eyes(eyes, t, ph=0.0, per=3.7):
    """smooth blink: open -> half -> closed -> closed -> half -> open; per-character phase; slightly irregular rhythm"""
    if eyes not in ("open", "wide", "half"): return eyes
    k = int((t + ph) // per); jit = ((k * 7919) % 13) / 13 * 1.4   # vary the interval a little
    p = (t + ph) % per - jit
    if 0 <= p < 0.034: return "half"
    if 0.034 <= p < 0.10: return "closed"
    if 0.10 <= p < 0.134: return "half"
    if k % 4 == 1 and 0.32 <= p < 0.454:  # occasional double blink
        return "closed" if 0.354 <= p < 0.42 else "half"
    return eyes

def eye_darts(look, t, ph=0.0, amt=0.25):
    """small quick saccades around a base look direction (quantized so sprite caches stay small)"""
    k = int((t + ph) / 1.3); r = np.random.default_rng(k + int(ph * 100))
    dx, dy = r.uniform(-1, 1) * amt, r.uniform(-1, 1) * amt * 0.5
    lx, ly = look[0] + dx, look[1] + dy
    return (round(max(-1, min(1, lx)) * 4) / 4, round(max(-1, min(1, ly)) * 4) / 4)

def breath(t, ph=0.0):
    """(sx, sy, dy_px_per_unit, rot_deg) for an idle bust"""
    b = math.sin(t * 1.75 + ph)
    return 1.0 - 0.003 * b, 1.0 + 0.011 * b, -4 * b, 0.7 * math.sin(t * 0.83 + ph * 2)

class Speech:
    """mouth openness from the voice track (per frame)"""
    def __init__(self, vo, sr=48000, fps=30, offset=0.0):
        hop = sr // fps; n = len(vo) // hop
        e = np.sqrt(np.mean(vo[:n * hop].reshape(n, hop) ** 2, 1)); e = e / (np.percentile(e[e > 1e-4], 95) + 1e-6)
        self.e = np.clip(np.convolve(e, np.ones(2) / 2, "same"), 0, 1); self.fps = fps; self.off = offset
    def level(self, t):
        i = int((t - self.off) * self.fps); return float(self.e[i]) if 0 <= i < len(self.e) else 0.0
    def mouth(self, t, shapes=("closed", "open", "gasp")):
        v = self.level(t)
        return shapes[0] if v < 0.14 else shapes[1] if (v < 0.6 or len(shapes) < 3) else shapes[2]

# ---------------------------------------------------------------- sprite paste with non-uniform scale, sway, drop shadow
def put_actor(dst, spr, x, y, sc, br=(1, 1, 0, 0), alpha=1.0, flip=False, rot=0.0, shadow=0.55, shadow_off=(18, 10)):
    """bust sprite with its bottom-center anchored; br = breath() tuple"""
    rgb, m = spr
    if flip: rgb, m = rgb[:, ::-1], m[:, ::-1]
    h, w = m.shape; sx, sy, dy, r0 = br
    nw, nh = max(2, int(w * sc * sx)), max(2, int(h * sc * sy))
    it = cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR
    rgb = cv2.resize(np.ascontiguousarray(rgb), (nw, nh), interpolation=it); m = cv2.resize(np.ascontiguousarray(m), (nw, nh), interpolation=it)
    ang = r0 + rot
    if abs(ang) > 0.05:  # rotate about bottom center
        M = cv2.getRotationMatrix2D((nw / 2, nh), ang, 1.0)
        rgb = cv2.warpAffine(rgb, M, (nw, nh)); m = cv2.warpAffine(m, M, (nw, nh))
    bx = x + w * sc / 2; by = y + h * sc  # bottom center from the old top-left convention
    x0, y0 = int(round(bx - nw / 2)), int(round(by - nh + dy * sc))
    H_, W_ = dst.shape[:2]
    if shadow > 0:
        ox, oy = int(shadow_off[0] * sc), int(shadow_off[1] * sc)
        sm = cv2.GaussianBlur(cv2.resize(m, (max(2, nw // 4), max(2, nh // 4))), (0, 0), 3)
        sm = cv2.resize(sm, (nw, nh)) * shadow * alpha
        _dark(dst, sm, x0 + ox, y0 + oy)
    a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W_, x0 + nw), min(H_, y0 + nh)
    if a1 <= a0 or b1 <= b0: return dst
    dst[b0:b1, a0:a1] = blend(dst[b0:b1, a0:a1], rgb[b0 - y0:b1 - y0, a0 - x0:a1 - x0], m[b0 - y0:b1 - y0, a0 - x0:a1 - x0] * alpha)
    return dst

def _dark(dst, sm, x0, y0):
    h, w = sm.shape; H_, W_ = dst.shape[:2]
    a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W_, x0 + w), min(H_, y0 + h)
    if a1 <= a0 or b1 <= b0: return
    k = 1 - sm[b0 - y0:b1 - y0, a0 - x0:a1 - x0, None]
    dst[b0:b1, a0:a1] = (dst[b0:b1, a0:a1] * k).astype(np.uint8)

# ---------------------------------------------------------------- camera
def handheld(c, t, amt=1.0):
    """slow, organic drift (a few px at 1080p) so locked shots still feel filmed"""
    k = c[2] / 1920 * amt
    return (c[0] + k * (7 * math.sin(t * 0.61) + 3 * math.sin(t * 1.73 + 1)), c[1] + k * (5 * math.sin(t * 0.47 + 2) + 2 * math.sin(t * 1.31)), c[2])

def dof(layer, vw, near=1500, far=800, max_sigma=3.2):
    """blur the set behind the characters on close shots (call before pasting characters)"""
    if vw >= near: return layer
    s = max_sigma * min(1.0, (near - vw) / (near - far))
    if s < 0.6: return layer
    sm = cv2.resize(layer, (layer.shape[1] // 2, layer.shape[0] // 2), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), s / 2)
    return cv2.resize(sm, (layer.shape[1], layer.shape[0]), interpolation=cv2.INTER_LINEAR)

# ---------------------------------------------------------------- atmosphere (applied in screen space, 1920x1080)
@functools.lru_cache(maxsize=1)
def _caustic_tex():
    h, w = 270, 480; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = np.zeros((h, w), np.float32); r = np.random.default_rng(1)
    for _ in range(9):
        a = r.uniform(0, math.pi); f = r.uniform(0.03, 0.07); p = r.uniform(0, 6)
        v += np.sin((xx * math.cos(a) + yy * math.sin(a)) * f + p)
    v = np.abs(v); v = np.clip(1 - v / 1.2, 0, 1) ** 3
    return np.tile(v, (2, 2))

def caustics(fr, t, strength=26, col=(0.6, 0.9, 1.0)):
    """rippling light from water above (aquarium rooms, tunnel)"""
    tex = _caustic_tex(); h, w = 270, 480
    ox, oy = int(t * 9) % w, int(t * 5) % h; ox2, oy2 = int(-t * 6) % w, int(t * 8) % h
    v = (tex[oy:oy + h, ox:ox + w] + tex[oy2:oy2 + h, ox2:ox2 + w]) * 0.5
    v = cv2.resize(v, (fr.shape[1], fr.shape[0]), interpolation=cv2.INTER_LINEAR)
    add = v[..., None] * np.array(col, np.float32) * strength
    return np.clip(fr.astype(np.float32) + add, 0, 255).astype(np.uint8)

_DUST = np.random.default_rng(7).random((70, 5)).astype(np.float32)
def dust(fr, t, amt=1.0, col=(255, 250, 230)):
    """slow floating dust motes catching the light"""
    ov = np.zeros((fr.shape[0] // 2, fr.shape[1] // 2), np.float32); H2, W2 = ov.shape
    for (x, y, s, sp, ph) in _DUST:
        px = (x * W2 + 18 * math.sin(t * 0.3 * (0.5 + sp) + ph * 6)) % W2; py = (y * H2 + t * (4 + 10 * sp)) % H2
        cv2.circle(ov, (int(px), int(py)), 1 + int(s * 2), 0.5 + 0.5 * math.sin(t * 2 + ph * 9), -1, cv2.LINE_AA)
    ov = cv2.GaussianBlur(ov, (0, 0), 1.2); ov = cv2.resize(ov, (fr.shape[1], fr.shape[0]))
    return np.clip(fr.astype(np.float32) + ov[..., None] * np.array(col, np.float32) * 0.55 * amt, 0, 255).astype(np.uint8)

def bloom(fr, thr=228, k=0.35):
    """soft glow around bright lights"""
    sm = cv2.resize(fr, (fr.shape[1] // 4, fr.shape[0] // 4), interpolation=cv2.INTER_AREA)
    hi = np.clip(sm.astype(np.float32) - thr, 0, 255) * (255 / (255 - thr))
    hi = cv2.GaussianBlur(hi, (0, 0), 6)
    return np.clip(fr.astype(np.float32) + cv2.resize(hi, (fr.shape[1], fr.shape[0])) * k, 0, 255).astype(np.uint8)
