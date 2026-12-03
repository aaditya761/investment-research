"""'Fair & cute' look for the baby (v2).

v1 used a blur + screen glow, which made the face grey and hazy. v2:
  * brightens skin with a gamma curve (lifts midtones without washing out), slightly less yellow,
  * very light skin smoothing, then sharpens the whole baby so eyes and smile are crisp,
  * soft rosy blush on the cheeks (face found as the skin inside the cap's hood),
  * catchlight-style brightening of the eyes area is avoided (looks fake); just clarity,
  * a fluffy white pom-pom on the cap's tip (drawn), for the cute factor.
"""
import cv2
import numpy as np


def skin_mask(bgr, subject, cap):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    skin = ((h <= 20) | (h >= 170)) & (s >= 30) & (s <= 205) & (v >= 40)
    skin &= subject > 127
    skin &= cap < 60
    m = skin.astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return m


def face_box(skin8, cap):
    """Largest skin blob inside the cap's horizontal extent and below its top = the face."""
    ys, xs = np.nonzero(cap > 127)
    if len(ys) == 0:
        return None
    reg = np.zeros_like(skin8)
    reg[ys.min():ys.max() + 40, xs.min():xs.max()] = 255
    f = cv2.bitwise_and(skin8, reg)
    n, lab, st, _ = cv2.connectedComponentsWithStats(f)
    if n < 2:
        return None
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return tuple(int(v) for v in st[k, :4])


def blush(out, box):
    x, y, w, h = box
    layer = np.zeros(out.shape[:2], np.float32)
    r = max(10, int(w * 0.13))
    for cx in (x + int(w * 0.24), x + int(w * 0.76)):
        cv2.circle(layer, (cx, y + int(h * 0.60)), r, 1.0, -1)
    layer = cv2.GaussianBlur(layer, (0, 0), r * 0.7)[..., None] * 0.22
    pink = np.array([150, 140, 255], np.float32)   # BGR rosy pink
    return out * (1 - layer) + pink * layer


def _pompom_sprite(r=60, seed=7):
    """Soft, fluffy white yarn ball: fuzzy noisy edge, fine fur texture, light from the top-left."""
    rng = np.random.default_rng(seed)
    S = r * 3
    c = S / 2
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    d = np.hypot(xx - c, yy - c)
    ang = np.arctan2(yy - c, xx - c)
    lobes = 1 + 0.06 * np.sin(5 * ang + 1.3) + 0.04 * np.sin(9 * ang + 0.4)   # slightly lumpy outline
    fur = cv2.GaussianBlur(rng.standard_normal((S, S)).astype(np.float32), (0, 0), 2.2)
    fur /= fur.std()
    a = np.clip((r * lobes - d) / 6 + 0.5 + 0.35 * fur * np.clip(d / r, 0.5, 1.2), 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), 0.6)
    lit = np.clip(0.5 + 0.5 * (-(xx - c) * 0.7 - (yy - c)) / r, 0, 1)
    sph = np.sqrt(np.clip(1 - (d / (r * 1.05)) ** 2, 0, 1))          # rounded ball shading
    tex = cv2.GaussianBlur(rng.standard_normal((S, S)).astype(np.float32), (0, 0), 0.9)
    g = 150 + 75 * lit + 35 * sph + 10 * tex
    img = np.dstack([g - 5, g - 2, g])                                 # BGR, faintly warm white
    return np.clip(img, 0, 255), a


_SPRITE = _pompom_sprite()


def add_pompom(out, alpha, top_xy, r=60):
    """Composite the fluffy pom-pom centred a little above the cap tip. Returns (img, alpha)."""
    spr, sa = _SPRITE
    if r != 60:
        S = r * 3
        spr, sa = cv2.resize(spr, (S, S)), cv2.resize(sa, (S, S))
    S = spr.shape[0]
    cx, cy = int(round(top_xy[0])), int(round(top_xy[1] + r * 0.15))
    x0, y0 = cx - S // 2, cy - S // 2
    H, W = out.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + S), min(H, y0 + S)
    if xa >= xb or ya >= yb:
        return out, alpha
    sp = spr[ya - y0:yb - y0, xa - x0:xb - x0]
    m = sa[ya - y0:yb - y0, xa - x0:xb - x0][..., None]
    o = out.astype(np.float32)
    o[ya:yb, xa:xb] = o[ya:yb, xa:xb] * (1 - m) + sp * m
    al = alpha.astype(np.float32)
    al[ya:yb, xa:xb] = np.maximum(al[ya:yb, xa:xb], m[..., 0] * 255)
    return o.astype(np.uint8), al.astype(np.uint8)


def beauty(bgr, subject, cap, box=None):
    skin8 = skin_mask(bgr, subject, cap)
    m = cv2.GaussianBlur(skin8, (21, 21), 0).astype(np.float32)[..., None] / 255
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, a, b = cv2.split(lab)
    L2 = 255 * (L / 255) ** 0.78 + 4                # lifts midtones: fairer, still natural contrast
    a2 = 128 + (a - 128) * 0.95 + 1.5               # keep healthy pink
    b2 = 128 + (b - 128) * 0.85                     # less yellow/sallow
    lifted = cv2.cvtColor(np.clip(cv2.merge([L2, a2, b2]), 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    smooth = cv2.bilateralFilter(lifted, 7, 30, 7)
    skin = cv2.addWeighted(lifted, 0.75, smooth, 0.25, 0)
    out = bgr * (1 - m) + skin.astype(np.float32) * m
    if box is None:
        box = face_box(skin8, cap)
    if box is not None:
        out = blush(out, box)
    out = np.clip(out, 0, 255).astype(np.uint8)
    # clarity: unsharp mask over the baby
    soft = cv2.GaussianBlur(out, (0, 0), 2.0)
    sharp = cv2.addWeighted(out, 1.6, soft, -0.6, 0)
    sub = (subject > 127).astype(np.float32)[..., None]
    out = (out * (1 - sub) + sharp * sub)
    # gentle overall lift + vibrance on the baby (bright, happy look)
    out = np.clip(out * 1.03 + 4, 0, 255).astype(np.uint8)
    return out


if __name__ == "__main__":
    import sys
    import recolor as R
    im = cv2.imread(sys.argv[1]); sub = cv2.imread(sys.argv[2], 0)
    cap = R.cap_mask(im, sub)
    rc = R.recolor(im, sub, cap)
    out = beauty(rc, sub, cap)
    ys, xs = np.nonzero(cap > 127)
    out, _ = add_pompom(out, sub, (np.median(xs[ys < ys.min() + 30]), ys.min()))
    cv2.imwrite(sys.argv[3], np.hstack([im, out])[150:1050, :].copy()[:, list(range(200, 900)) + list(range(1280, 1980))])
