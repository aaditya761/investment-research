"""Track the baby through the video with SAM 2 (facebook/sam2.1-hiera-small, Apache-2.0) and save
soft masks to work/masks/NNNN.png. Positive clicks = baby, negative clicks = the adult holding her.
Usage: python segment.py [--test]   (--test: first frame only, writes a preview)"""
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from transformers import Sam2VideoModel, Sam2VideoProcessor

TEST = "--test" in sys.argv
FR = sorted(Path("work/frames").glob("*.jpg"))
OUT = Path("work/masks"); OUT.mkdir(exist_ok=True)
POS = [[560, 450], [580, 650], [560, 900], [200, 1200], [760, 1100], [430, 920]]
NEG = [[470, 1450], [300, 1650], [920, 1800], [480, 1250], [100, 1000]]

torch.set_num_threads(4)
SCALE = 0.5   # SAM 2 resizes to 1024 px internally, so half-res frames lose nothing and save memory
CHUNK = 70    # frames per inference session (keeps RAM bounded); each chunk starts from the last mask
model = Sam2VideoModel.from_pretrained("facebook/sam2.1-hiera-small").eval()
proc = Sam2VideoProcessor.from_pretrained("facebook/sam2.1-hiera-small")
W, H = Image.open(FR[0]).size
load = lambda f: Image.open(f).convert("RGB").resize((int(W * SCALE), int(H * SCALE)))


def to_prob(sess, pred):
    m = proc.post_process_masks([pred], original_sizes=[[sess.video_height, sess.video_width]], binarize=False)[0]
    prob = torch.sigmoid(m[0, 0]).numpy()
    return np.array(Image.fromarray((prob * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR))


def run_chunk(start, prev_mask):
    frames = [load(f) for f in FR[start:start + CHUNK]]
    sess = proc.init_video_session(video=frames, inference_device="cpu", dtype=torch.float32)
    if prev_mask is None:
        pts = [[[x * SCALE, y * SCALE] for x, y in POS + NEG]]
        proc.add_inputs_to_inference_session(inference_session=sess, frame_idx=0, obj_ids=1,
                                             input_points=[pts], input_labels=[[[1] * len(POS) + [0] * len(NEG)]])
    else:
        small = np.array(Image.fromarray(prev_mask).resize(frames[0].size)) > 127
        proc.add_inputs_to_inference_session(inference_session=sess, frame_idx=0, obj_ids=1, input_masks=small)
    last = None
    with torch.inference_mode():
        out = model(inference_session=sess, frame_idx=0)
        res = {0: to_prob(sess, out.pred_masks)}
        if TEST:
            return frames, res
        for o in model.propagate_in_video_iterator(sess):
            res[o.frame_idx] = to_prob(sess, o.pred_masks)
    for k, prob in res.items():
        Image.fromarray(prob).save(OUT / f"{start + k + 1:04d}.png")
        last = prob
    return frames, res


if TEST:
    frames, res = run_chunk(0, None)
    im = np.array(Image.open(FR[0]).convert("RGB")).astype(float)
    im[res[0] < 128] *= 0.25
    Image.fromarray(im.astype(np.uint8)).resize((540, 960)).save(sys.argv[-1])
    sys.exit()

prev, start = None, 0
while start < len(FR):
    _, res = run_chunk(start, prev)
    prev = res[max(res)]
    print(f"frames {start + 1}-{start + len(res)} done", flush=True)
    if start + len(res) >= len(FR):
        break
    start += len(res) - 1   # overlap one frame: the last mask seeds the next chunk
print("done")
