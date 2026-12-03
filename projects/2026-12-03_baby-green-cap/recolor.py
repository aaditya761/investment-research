"""Recolour the yellow knit cap to match the baby's olive-green sweater, keeping the knit texture and shading.
Selects strongly saturated yellow/orange pixels (the cap) and rotates their hue to green.
Skin is also orange-ish but far less saturated, so it is left alone."""
import cv2
import numpy as np

# Sweater measured on the clip (chest + ribbed cuffs): hue ~34, saturation ~115, value ~82 in shade.
TARGET_H = 34      # OpenCV hue (0-180) of the sweater's olive green
S_SCALE = 0.47     # cap saturation ~250 -> ~118, like the sweater
V_SCALE = 0.62     # cap is brighter yellow; olive at the same light level is much darker
# Measured on the clip: cap = hue 13-26, saturation 171-255; warm cheek/chin skin = hue 5-15, sat up to ~197.
# So: normal cap pixels (hue >= 17, sat >= 150), plus the shadowed cap rim (hue 13-17) only when very saturated.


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
    # keep only the largest blob (the cap is one piece); drops stray yellow flecks on the clothes
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    if n > 1:
        big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        keep[lab == big] = 255
        # include the pom-pom's yellow fringe: yellowish pixels just above/around the cap top
        x, y, w, h = stats[big, :4]
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        band = np.zeros_like(m)
        band[max(0, y - 60): y + h // 4, max(0, x): x + w] = 255
        fringe = (hsv[..., 0] >= 12) & (hsv[..., 0] <= 36) & (hsv[..., 1] >= 70) & (band > 0)
        keep[fringe] = 255
    return cv2.GaussianBlur(keep, (7, 7), 0)


def recolor(bgr, subject=None):
    m = cap_mask(bgr, subject).astype(np.float32)[..., None] / 255
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    g = hsv.copy()
    g[..., 0] = TARGET_H + (hsv[..., 0] - 20) * 0.3    # keep a little hue variation from the knit
    g[..., 1] = np.clip(hsv[..., 1] * S_SCALE, 0, 255)
    g[..., 2] = np.clip(hsv[..., 2] * V_SCALE, 0, 255)
    green = cv2.cvtColor(np.clip(g, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    return (bgr * (1 - m) + green * m).astype(np.uint8)


if __name__ == "__main__":
    import sys
    im = cv2.imread(sys.argv[1])
    sub = cv2.imread(sys.argv[2], 0) if len(sys.argv) > 3 else None
    out = recolor(im, sub)
    cv2.imwrite(sys.argv[-1], cv2.resize(np.hstack([im, out])[200:1100], None, fx=0.5, fy=0.5))
