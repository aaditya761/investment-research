"""Recolour the yellow knit cap to match the baby's olive-green sweater (v2).

v1 rotated the hue and squashed saturation/brightness, which flattened the knit into a clay-like
blob and left an orange halo at the face edge. v2 works in LAB:
  * colour (a, b) is set to the sweater's measured colour,
  * brightness is remapped into the sweater's range but keeps the cap's own shading,
  * the fine knit detail (L minus a blurred L) is boosted so the ribbing reads clearly,
  * a thin ring around the cap that is still orange is pulled in, removing the halo.
"""
import cv2
import numpy as np

# Sweater measured on the clip (OpenCV LAB, 0-255): L ~94 mean (58-163), a ~119, b ~147.
SWEATER_A, SWEATER_B = 117.0, 150.0
TARGET_L = 112.0        # a touch lighter than the sweater's mean: soft, cute sage-olive
L_SPREAD = 0.62         # cap L range (82-212) is wider than the sweater's
DETAIL = 1.7            # knit-texture boost
# Measured on the clip: cap = hue 13-26, saturation 171-255; warm cheek/chin skin = hue 5-15, sat up to ~197.


def cap_mask(bgr, subject=None):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    core = (h >= 17) & (h <= 36) & (s >= 150) & (v >= 60)
    rim = (h >= 13) & (h < 17) & (s >= 215) & (v >= 45)
    m = (core | rim).astype(np.uint8) * 255
    if subject is not None:
        m = cv2.bitwise_and(m, (subject > 127).astype(np.uint8) * 255)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    if n > 1:
        big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        keep[lab == big] = 255
        x, y, w, hh = stats[big, :4]
        band = np.zeros_like(m)
        band[max(0, y - 60): y + hh // 4, max(0, x): x + w] = 255
        fringe = (h >= 12) & (h <= 36) & (s >= 70) & (band > 0)
        keep[fringe] = 255
        # halo: orange-ish, fairly saturated pixels in a thin ring around the cap (the knit's edge)
        ring = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) & ~keep
        halo = (h >= 5) & (h <= 36) & (s >= 125) & (v <= 200) & (ring > 0)
        keep[halo] = 255
    return cv2.GaussianBlur(keep, (5, 5), 0)


def recolor(bgr, subject=None, mask=None):
    m8 = cap_mask(bgr, subject) if mask is None else mask
    m = m8.astype(np.float32)[..., None] / 255
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0]
    sel = m8 > 127
    mean_l = float(L[sel].mean()) if sel.any() else 150.0
    base = cv2.GaussianBlur(L, (0, 0), 3)
    detail = L - base
    L2 = TARGET_L + (base - mean_l) * L_SPREAD + detail * DETAIL
    # a little colour variation following shading: shadows slightly cooler/deeper, highlights warmer
    shade = (base - mean_l) / 60
    a2 = np.full_like(L, SWEATER_A) - 2 * shade
    b2 = SWEATER_B + 6 * shade
    green = cv2.cvtColor(np.clip(np.dstack([L2, a2, b2]), 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return (bgr * (1 - m) + green.astype(np.float32) * m).astype(np.uint8)


if __name__ == "__main__":
    import sys
    im = cv2.imread(sys.argv[1])
    sub = cv2.imread(sys.argv[2], 0) if len(sys.argv) > 3 else None
    out = recolor(im, sub)
    cv2.imwrite(sys.argv[-1], cv2.resize(np.hstack([im, out])[200:1100], None, fx=0.5, fy=0.5))
