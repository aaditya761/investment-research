"""Synthesize SFX + background music and mix them with the voice lines into one soundtrack.

Everything is generated from scratch here (no third-party audio), so it is copyright-free.
Event timing comes from remotion/src/timeline.json, so audio stays frame-locked to the visuals.
Output: remotion/public/soundtrack.wav (48 kHz stereo). Run make_voices.py first.
Hindi:  python3 build_soundtrack.py hi   (uses timeline_hi.json + voices_hi/, writes soundtrack_hi.wav)
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
SUFFIX = "" if LANG == "en" else f"_{LANG}"
TL = json.loads((HERE.parent / f"remotion/src/timeline{SUFFIX}.json").read_text())
SR = 48000
FPS = TL["fps"]
N = int(TL["durationInFrames"] / FPS * SR)
rng = np.random.default_rng(7)


def t(sec):
    return np.arange(int(sec * SR)) / SR


def env(n, attack=0.005, decay=None):
    e = np.ones(n)
    a = max(1, int(attack * SR))
    e[:a] = np.linspace(0, 1, a)
    if decay:
        e *= np.exp(-np.arange(n) / SR / decay)
    return e


def sweep(f0, f1, dur, shape="sine", curve=1.0):
    tt = t(dur)
    f = f0 + (f1 - f0) * (tt / dur) ** curve
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if shape == "sine" else np.sign(np.sin(ph)) * 0.5


# ----------------------------------------------------------------------------- SFX
def boing():
    tt = t(0.55)
    f = 140 + 220 * np.exp(-tt * 7) * (1 + 0.35 * np.sin(2 * np.pi * 18 * tt))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return 0.8 * (np.sin(ph) + 0.25 * np.sin(2 * ph)) * env(len(tt), 0.003, 0.18)


def pop():
    s = sweep(500, 1400, 0.07, curve=0.5) * env(int(0.07 * SR), 0.001, 0.025)
    n = rng.standard_normal(int(0.03 * SR)) * env(int(0.03 * SR), 0.001, 0.006)
    out = np.zeros(len(s))
    out += s
    out[: len(n)] += 0.5 * n
    return 0.7 * out


def chime(base=880):
    tt = t(0.9)
    out = np.zeros(len(tt))
    for k, (f, a) in enumerate([(base, 1), (base * 1.5, 0.6), (base * 2, 0.35)]):
        d = np.zeros(len(tt))
        st = int(k * 0.06 * SR)
        d[st:] = np.sin(2 * np.pi * f * tt[: len(tt) - st]) * env(len(tt) - st, 0.002, 0.25)
        out += a * d
    return 0.35 * out


def slide(up=True, dur=0.45):
    s = sweep(350, 1300, dur, curve=1.4) if up else sweep(1300, 300, dur, curve=0.7)
    vib = 1 + 0.08 * np.sin(2 * np.pi * 6 * t(dur))
    return 0.35 * s * vib * env(len(s), 0.02, dur * 0.9)


def hic():
    return 0.6 * sweep(300, 900, 0.09, curve=0.6) * env(int(0.09 * SR), 0.002, 0.03)


def whoosh(dur=0.5):
    n = rng.standard_normal(int(dur * SR))
    # moving low-pass: one-pole filter whose cutoff rises then falls
    out = np.zeros_like(n)
    y = 0.0
    tt = t(dur)
    alpha = 0.02 + 0.25 * np.sin(np.pi * tt / dur) ** 2
    for i in range(len(n)):
        y += alpha[i] * (n[i] - y)
        out[i] = y
    return 0.9 * out * np.sin(np.pi * tt / dur)


def sparkle():
    out = np.zeros(int(0.6 * SR))
    for k, f in enumerate([1568, 2093, 2637, 3136]):
        st = int(k * 0.07 * SR)
        s = np.sin(2 * np.pi * f * t(0.3)) * env(int(0.3 * SR), 0.001, 0.08)
        out[st: st + len(s)] += 0.25 * s
    return out


def confetti():
    out = np.zeros(int(1.0 * SR))
    for k in range(9):
        st = int(rng.uniform(0, 0.6) * SR)
        p = pop() * rng.uniform(0.4, 0.9)
        out[st: st + len(p)] += p
    return out + 0.6 * np.pad(chime(1047), (0, max(0, len(out) - len(chime(1047)))))[: len(out)]


# ----------------------------------------------------------------------------- music
def pluck(freq, dur, bright=1.0):
    tt = t(dur)
    s = np.sin(2 * np.pi * freq * tt) + 0.3 * bright * np.sin(4 * np.pi * freq * tt) + 0.12 * np.sin(6 * np.pi * freq * tt)
    return s * env(len(tt), 0.004, 0.22)


def music():
    bpm = 120
    beat = 60 / bpm
    out = np.zeros(N)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    # I - V - vi - IV in C, one bar (4 beats) each
    chords = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
    # bouncy melody per chord (8 eighth-notes; None = rest)
    mel = [
        [72, None, 76, 79, 76, None, 72, 74],
        [74, None, 71, 74, 79, None, 77, 76],
        [76, None, 72, 76, 81, 79, 76, None],
        [77, 76, 74, None, 72, None, 74, 76],
    ]
    bars = int(N / SR / (4 * beat)) + 1
    for b in range(bars):
        bass, triad = chords[b % 4]
        b0 = b * 4 * beat
        for q in range(4):  # bass on beats, chord stabs on off-beats
            st = int((b0 + q * beat) * SR)
            bs = 0.5 * np.sin(2 * np.pi * note(bass) * t(beat * 0.9)) * env(int(beat * 0.9 * SR), 0.005, 0.25)
            out[st: st + len(bs)] += bs[: max(0, N - st)]
            st2 = int((b0 + q * beat + beat / 2) * SR)
            for m in triad:
                c = 0.12 * pluck(note(m), beat * 0.4, 0.5)
                out[st2: st2 + len(c)] += c[: max(0, N - st2)]
            hh = rng.standard_normal(int(0.03 * SR)) * env(int(0.03 * SR), 0.001, 0.008)
            out[st2: st2 + len(hh)] += 0.08 * hh[: max(0, N - st2)]
        for e, m in enumerate(mel[b % 4]):
            if m is None:
                continue
            st = int((b0 + e * beat / 2) * SR)
            p = 0.28 * pluck(note(m), beat * 0.6)
            out[st: st + len(p)] += p[: max(0, N - st)]
    return out


# ----------------------------------------------------------------------------- mix
def f2s(frame):
    return int(frame / FPS * SR)


def place(track, clip, frame, gain=1.0):
    st = f2s(frame)
    end = min(N, st + len(clip))
    if st < N:
        track[st:end] += gain * clip[: end - st]


def read_wav(p):
    with wave.open(str(p)) as w:
        assert w.getframerate() == SR, p
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    return a


sfx = np.zeros(N)
vox = np.zeros(N)
h, tw, en = TL["hook"], TL["twist"], TL["ending"]

place(sfx, boing(), h["blobbyLand"])
place(sfx, slide(up=True), h["blobbyLeave"])
for i, m in enumerate(TL["monsters"]):
    s = TL["countStart"] + i * TL["countStep"]
    place(sfx, whoosh(0.35), s - 4, 0.25)
    place(sfx, boing(), s + 12)
    place(sfx, pop(), s + 14)
    place(sfx, chime(660 * 2 ** (i * 2 / 12)), s + 15, 0.8)  # chime rises with each number
    g = s + m["gagAt"]
    if m["gag"] == "wave":
        place(sfx, sparkle(), g, 0.6)
    elif m["gag"] == "sneeze":
        place(sfx, whoosh(0.5), g + 6, 0.5)
        place(sfx, boing(), g + 14, 0.6)
    elif m["gag"] == "shades":
        place(sfx, slide(up=False, dur=0.35), g)
        place(sfx, sparkle(), g + 12)
    elif m["gag"] == "hiccup":
        for k in (0, 16, 32):
            place(sfx, hic(), g + k)
    elif m["gag"] == "grow":
        place(sfx, slide(up=True, dur=0.6), g)
        place(sfx, pop(), g + 18)
for i, b in enumerate(TL["recap"]["beats"]):
    place(sfx, pop(), b, 0.8)
    place(sfx, chime(660 * 2 ** (i * 2 / 12)), b, 0.4)
place(sfx, slide(up=False, dur=0.4), tw["blobbyEnter"] - 2, 0.9)  # record-stop gag
place(sfx, whoosh(0.4), tw["blobbyEnter"], 0.6)
place(sfx, boing(), tw["blobbyEnter"] + 13)
place(sfx, pop(), tw["six"])
place(sfx, chime(1047), tw["six"], 0.8)
place(sfx, confetti(), en["from"])

for v in TL["voice"]:
    place(vox, read_wav(HERE / f"voices{SUFFIX}" / f"{v['id']}.wav"), v["at"])

# Music: ducked under voice, cut for the comedy pause, back for the finale.
mus = music()
active = np.convolve((np.abs(vox) > 0.01).astype(float), np.ones(int(0.25 * SR)), "same") > 0
duck = np.where(active, 0.45, 1.0)
k = int(0.08 * SR)
duck = np.convolve(duck, np.ones(k) / k, "same")
gate = np.ones(N)
a, b = f2s(tw["blobbyEnter"]), f2s(tw["six"])
gate[a:b] = 0
gate[a - 2400: a] = np.linspace(1, 0, 2400)
mix = 0.32 * mus * duck * gate + 0.55 * sfx + 1.0 * vox

mix /= np.max(np.abs(mix)) * 1.12  # headroom; final loudness is set with ffmpeg loudnorm
stereo = np.stack([mix, mix], axis=1)
out = HERE.parent / f"remotion/public/soundtrack{SUFFIX}.wav"
out.parent.mkdir(exist_ok=True)
with wave.open(str(out), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((stereo * 32767).astype(np.int16).tobytes())
print(f"wrote {out} ({N / SR:.2f}s)")
