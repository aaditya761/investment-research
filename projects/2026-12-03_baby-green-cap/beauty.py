"""Gentle 'bright and soft' look for the baby: lifts light on the skin, slightly less redness,
light smoothing and a soft glow. Keeps the baby's natural skin tone (no heavy whitening)."""
import cv2
import numpy as np


def skin_mask(bgr, subject, cap):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    skin = (h <= 20) & (s >= 35) & (s <= 200) & (v >= 40)
    skin &= subject > 127
    skin &= cap < 60
    m = skin.astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return cv2.GaussianBlur(m, (21, 21), 0).astype(np.float32)[..., None] / 255


def pompom(bgr, cap):
    """Brighten the white pom-pom on top of the cap so it reads fluffy and clean."""
    ys, xs = np.nonzero(cap > 127)
    if len(ys) == 0:
        return bgr
    top, cx = ys.min(), int(np.median(xs[ys < ys.min() + 40]))
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    region = np.zeros(cap.shape, np.uint8)
    cv2.circle(region, (cx, top), 55, 255, -1)
    white = (hsv[..., 1] < 70) & (hsv[..., 2] > 120) & (region > 0)
    m = cv2.GaussianBlur(white.astype(np.uint8) * 255, (9, 9), 0).astype(np.float32)[..., None] / 255
    bright = np.clip(bgr.astype(np.float32) * 1.12 + 18, 0, 255)
    return (bgr * (1 - m) + bright * m).astype(np.uint8)


def beauty(bgr, subject, cap):
    out = pompom(bgr, cap)
    m = skin_mask(out, subject, cap)
    lab = cv2.cvtColor(out, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, a, b = cv2.split(lab)
    L2 = np.clip(L * 1.10 + 10, 0, 255)          # brighter, more even light on the face
    a2 = 128 + (a - 128) * 0.88                   # a touch less redness
    lifted = cv2.cvtColor(cv2.merge([L2, a2, b]).astype(np.uint8), cv2.COLOR_LAB2BGR)
    smooth = cv2.bilateralFilter(lifted, 9, 40, 9)
    skin = cv2.addWeighted(lifted, 0.6, smooth, 0.4, 0)   # light smoothing, keeps detail
    out = (out * (1 - m) + skin * m).astype(np.uint8)
    # soft glow over the whole baby
    glow = cv2.GaussianBlur(out, (0, 0), 12)
    sub = cv2.GaussianBlur(subject, (5, 5), 0).astype(np.float32)[..., None] / 255
    screen = 255 - (255 - out.astype(np.float32)) * (255 - glow.astype(np.float32)) / 255
    out = (out * (1 - 0.18 * sub) + screen * 0.18 * sub).astype(np.uint8)
    return out


if __name__ == "__main__":
    import sys
    import recolor as R
    im = cv2.imread(sys.argv[1]); sub = cv2.imread(sys.argv[2], 0)
    rc = R.recolor(im, sub)
    cap = R.cap_mask(im, sub)
    out = beauty(rc, sub, cap)
    cv2.imwrite(sys.argv[3], cv2.resize(np.hstack([im, rc, out])[250:1050], None, fx=0.4, fy=0.4))
