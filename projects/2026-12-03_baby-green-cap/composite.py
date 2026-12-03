"""Build the baby-only layer: matching cap + soft look, cut out, stabilized, gaps filled.

Pass 1 measures where the baby's torso is in every frame (anchor) and where the holding hand
reaches up to (wedge top). Pass 2 writes RGBA PNGs to remotion/public/baby/NNNN.png with the
torso pinned to one spot, so the baby can "sit" on a cushion that stays still.

Usage: python composite.py [first_n_frames]
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

import beauty as B
import recolor as R

FR = sorted(Path("work/frames").glob("*.jpg"))
MK = Path("work/masks")
OUT = Path("remotion/public/baby"); OUT.mkdir(parents=True, exist_ok=True)
N = int(sys.argv[1]) if len(sys.argv) > 1 else len(FR)
W, H = 1080, 1920
ANCHOR = (540, 1000)     # where the torso centre sits in the output frame
TORSO_ROWS = 300         # torso band height below the cap


def clean_alpha(prob):
    a = (prob > 127).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(a)
    if n > 1:
        a = (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    a = cv2.erode(a, np.ones((3, 3), np.uint8))
    return a


def measure(i):
    im = cv2.imread(str(FR[i])); prob = cv2.imread(str(MK / f"{i + 1:04d}.png"), 0)
    a = clean_alpha(prob)
    cap = R.cap_mask(im, prob)
    ys = np.nonzero(cap > 127)[0]
    cap_bottom = int(ys.max()) if len(ys) else int(np.nonzero(a)[0].min() + 400)
    band = a.copy(); band[:cap_bottom] = 0; band[cap_bottom + TORSO_ROWS:] = 0
    yy, xx = np.nonzero(band)
    cx, cy = (float(xx.mean()), float(yy.mean())) if len(xx) else (W / 2, H / 2)
    # hand wedge: gap inside the silhouette below the torso, opening downwards
    hull = cv2.morphologyEx(a, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (91, 91)))
    gap = (hull > 0) & (a == 0)
    gy = np.nonzero(gap[cap_bottom:])[0]
    wedge_top = int(cap_bottom + gy.min()) if len(gy) else int(cy + 200)
    top = None
    if len(ys):
        xs = np.nonzero(cap > 127)[1]
        top = (float(np.median(xs[ys < ys.min() + 30])), float(ys.min()))
    box = B.face_box(B.skin_mask(im, prob, cap), cap)
    return {"cx": cx, "cy": cy, "cap_bottom": cap_bottom, "wedge_top": wedge_top, "top": top, "box": box}


def fill_smooth(vals, k=9):
    """Smooth a per-frame series that may contain None (fills gaps from neighbours)."""
    arr = np.array([np.nan if v is None else v for v in vals], float)
    idx = np.arange(len(arr)); ok = ~np.isnan(arr)
    arr = np.interp(idx, idx[ok], arr[ok]) if ok.any() else np.zeros(len(arr))
    return smooth(arr, k)


def smooth(v, k=7):
    v = np.asarray(v, float)
    pad = np.pad(v, (k // 2, k // 2), mode="edge")
    med = np.array([np.median(pad[j:j + k]) for j in range(len(v))])
    pad = np.pad(med, (k // 2, k // 2), mode="edge")
    return np.convolve(pad, np.ones(k) / k, "valid")


def render(i, dx, dy, basket_top, top, box):
    im = cv2.imread(str(FR[i])); prob = cv2.imread(str(MK / f"{i + 1:04d}.png"), 0)
    cap = R.cap_mask(im, prob)
    look = B.beauty(R.recolor(im, prob, cap), prob, cap, box)
    a = clean_alpha(prob) * 255
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    look = cv2.warpAffine(look, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)
    # fill gaps inside the silhouette above the cushion line (where the hand was)
    filled = cv2.morphologyEx(a, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71)))
    hole = ((filled > 127) & (a < 128)).astype(np.uint8) * 255
    hole[: int(basket_top - 260)] = 0          # only the lower torso / hip area
    if hole.any():
        look = cv2.inpaint(look, cv2.dilate(hole, np.ones((5, 5), np.uint8)), 9, cv2.INPAINT_TELEA)
        a = np.maximum(a, hole)
    a = cv2.GaussianBlur(a, (5, 5), 0)
    look, a = B.add_pompom(look, a, (top[0] + dx, top[1] + dy))
    rgba = np.dstack([look, a])
    cv2.imwrite(str(OUT / f"{i + 1:04d}.png"), rgba, [cv2.IMWRITE_PNG_COMPRESSION, 3])


if __name__ == "__main__":
    stats = [measure(i) for i in range(N)]
    cx, cy = smooth([s["cx"] for s in stats]), smooth([s["cy"] for s in stats])
    dxs, dys = ANCHOR[0] - cx, ANCHOR[1] - cy
    # cushion line: highest the hand wedge ever reaches (in stabilized coordinates), plus a margin
    tops = [s["wedge_top"] + dy for s, dy in zip(stats, dys)]
    basket_top = float(np.percentile(tops, 15)) + 25
    json.dump({"basketTop": basket_top, "anchor": ANCHOR, "frames": N,
               "wedgeTops": [round(t) for t in tops], "dx": [round(v, 1) for v in dxs], "dy": [round(v, 1) for v in dys]},
              open("work/stabilize.json", "w"))
    json.dump({"frames": N}, open("remotion/src/babyMeta.json", "w"))
    print(f"basket top y={basket_top:.0f}; shift range x {dxs.min():.0f}..{dxs.max():.0f}, y {dys.min():.0f}..{dys.max():.0f}")
    tx = fill_smooth([s["top"][0] if s["top"] else None for s in stats])
    ty = fill_smooth([s["top"][1] if s["top"] else None for s in stats])
    bx = [fill_smooth([s["box"][k] if s["box"] else None for s in stats], 11) for k in range(4)]
    for i in range(N):
        render(i, dxs[i], dys[i], basket_top, (tx[i], ty[i]), tuple(int(v[i]) for v in bx))
        if i % 50 == 0:
            print("rendered", i + 1, flush=True)
    print("done")
