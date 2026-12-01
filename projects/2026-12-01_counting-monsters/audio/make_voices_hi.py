"""Hindi voice lines with Kokoro TTS (Apache-2.0, voice hf_beta). Run with audio/.venv/bin/python.

Kokoro pronounces Hindi numbers much more clearly inside a sentence than as lone words, so the
numbers are cut out of counting sentences ("एक! दो! तीन! चार! पांच!") with silence detection.
Writes audio/voices_hi/<id>.wav (48 kHz mono) and prints each clip's length in frames.
"""
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

HERE = Path(__file__).parent
OUT = HERE / "voices_hi"
OUT.mkdir(exist_ok=True)
SR = 24000
FPS = 30
VOICE = "hf_beta"
pipe = KPipeline(lang_code="h", repo_id="hexgrad/Kokoro-82M")


def tts(text, speed=0.9):
    return np.concatenate([r.audio.numpy() for r in pipe(text, voice=VOICE, speed=speed)])


def words_by_dips(a, n, expect=None, win=0.45):
    """Split speech into n words by cutting at the n-1 quietest loudness dips.
    `expect` = expected boundary positions as fractions of the phrase (default: evenly spaced).
    Returns (chunks, trimmed_audio, onset_seconds_of_each_word)."""
    w = int(0.01 * SR)
    rms = np.array([np.sqrt(np.mean(a[i:i + w] ** 2)) for i in range(0, len(a) - w, w)])
    on = np.flatnonzero(rms > 0.01)
    lo, hi = on[0], min(len(rms), on[-1] + 16)  # keep a 150 ms tail for soft endings like "च"
    seg = rms[lo:hi]
    # Look for each boundary only near where it is expected (words are roughly even length),
    # so a dip inside a word (e.g. before the "च" in "पांच") is never chosen.
    cuts = []
    for k in range(1, n):
        mid = int(len(seg) * (expect[k - 1] if expect else k / n))
        half = int(len(seg) / n * win)
        lo_k, hi_k = max(1, mid - half), min(len(seg) - 1, mid + half)
        cuts.append(lo_k + int(np.argmin(seg[lo_k:hi_k])))
    cuts = sorted(cuts)
    a = a[lo * w: hi * w]
    edges = [0] + [c * w for c in cuts] + [len(a)]
    return [a[edges[k]: edges[k + 1]] for k in range(n)], a, [e / SR for e in edges[:-1]]


def save(name, a, pitch=1.0):
    raw = OUT / f"{name}_raw.wav"
    sf.write(raw, a, SR)
    trim = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,"
            "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse")
    af = f"asetrate={int(SR * pitch)},aresample=48000,atempo={1 / pitch:.4f},{trim}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ac", "1", "-ar", "48000",
                    str(OUT / f"{name}.wav")], check=True)
    raw.unlink()
    d = sf.info(str(OUT / f"{name}.wav")).duration
    print(f"{name:7} {d:5.2f}s {d * FPS:4.0f}f")
    return d


lens = {}
# Numbers: Kokoro swallows a sentence-final consonant (the "च" of "पांच"), so numbers 1-5 are cut
# from a count that runs on to "छः" (so "पांच" is never last). Commas give clean gaps between words.
nums, _, _ = words_by_dips(tts("एक, दो, तीन, चार, पांच, छः!", 0.8), 6)
for k in range(5):
    lens[f"n{k + 1}"] = save(f"n{k + 1}", nums[k], 1.04)
# Recap: the same count spoken slowly, stopped just before "छः"; word onsets drive the monster jumps.
_, rec, rec_on = words_by_dips(tts("एक, दो, तीन, चार, पांच, छः!", 0.7), 6)
lens["recap"] = save("recap", rec[: int(rec_on[5] * SR)], 1.04)
rec_on = rec_on[:5]
# Twist payoff, spoken whole (no cutting): "now there are six!"
lens["six"] = save("six", tts("अब हो गए छह!", 0.85), 1.04)

lines = {  # id: (text, who)
    "intro": ("चलो, मज़ेदार मॉन्स्टर्स गिनते हैं!", "narrator"),
    "hi": ("नमस्ते!", "monster"),
    "achoo": ("आ... छू!", "monster"),
    "cool": ("एकदम कूल!", "monster"),
    "tada": ("मैं बड़ा हो गया!", "monster"),
    "again": ("फिर से गिनो!", "narrator"),
    "me": ("हेलो! मुझे भी गिनो!", "monster"),
    "bye": ("येए! टाटा, बाय बाय!", "narrator"),
}
for k, (text, who) in lines.items():
    lens[k] = save(k, tts(text, 1.0 if who == "monster" else 0.95), 1.35 if who == "monster" else 1.04)

onsets = [round(t * FPS) for t in rec_on]
(OUT / "lengths.json").write_text(json.dumps({"frames": {k: round(v * FPS) for k, v in lens.items()},
                                             "recapOnsets": onsets}, indent=1))
print("recap word onsets (frames):", onsets)
