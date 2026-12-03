"""Cute music-box + pizzicato tune with SFX, synthesized from scratch (copyright-free).
Event times (frames @30fps) must match remotion/src/BabyEdit.tsx. Output: remotion/public/music.wav"""
import wave
from pathlib import Path

import numpy as np

SR, FPS, FRAMES = 48000, 30, 350
N = int(FRAMES / FPS * SR) + SR // 2
rng = np.random.default_rng(3)
t = lambda d: np.arange(int(d * SR)) / SR
note = lambda m: 440 * 2 ** ((m - 69) / 12)


def env(n, a=0.003, d=0.3):
    e = np.exp(-np.arange(n) / SR / d)
    k = max(1, int(a * SR)); e[:k] *= np.linspace(0, 1, k)
    return e


def musicbox(f, dur=0.9):
    tt = t(dur)
    s = np.sin(2 * np.pi * f * tt) + 0.45 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 6) + 0.2 * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 9)
    return s * env(len(tt), 0.002, 0.35)


def pizz(f, dur=0.35):
    tt = t(dur)
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * env(len(tt), 0.004, 0.12)


def pop():
    tt = t(0.08); f = 500 + 1100 * (tt / 0.08) ** 0.5
    return 0.7 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), 0.001, 0.025)


def sparkle():
    out = np.zeros(int(0.9 * SR))
    for k, m in enumerate([84, 88, 91, 96, 100]):
        s = musicbox(note(m), 0.5) * 0.35
        st = int(k * 0.06 * SR); out[st:st + len(s)] += s[: len(out) - st]
    return out


def whoosh(d=0.45):
    n = rng.standard_normal(int(d * SR)); y = 0; out = np.zeros_like(n); tt = t(d)
    al = 0.02 + 0.2 * np.sin(np.pi * tt / d) ** 2
    for i in range(len(n)):
        y += al[i] * (n[i] - y); out[i] = y
    return out * np.sin(np.pi * tt / d)


bpm = 100; beat = 60 / bpm
mus = np.zeros(N)
# I - vi - IV - V in F major, 4 beats each
chords = [(53, [65, 69, 72]), (50, [62, 65, 69]), (46, [58, 62, 65]), (48, [60, 64, 67])]
melody = [[77, None, 76, 77, 81, None, 79, 77], [74, None, 77, 76, 74, None, 72, None],
          [70, 72, 74, None, 77, None, 74, 72], [72, None, 76, 79, 84, None, 81, 79]]
for b in range(int(N / SR / (4 * beat)) + 1):
    bass, tri = chords[b % 4]; b0 = b * 4 * beat
    for q in range(4):
        st = int((b0 + q * beat) * SR)
        p = 0.5 * pizz(note(bass), 0.4); mus[st:st + len(p)] += p[: max(0, N - st)]
        st2 = int((b0 + q * beat + beat / 2) * SR)
        for m in tri:
            c = 0.12 * pizz(note(m), 0.25); mus[st2:st2 + len(c)] += c[: max(0, N - st2)]
    for e, m in enumerate(melody[b % 4]):
        if m is None: continue
        st = int((b0 + e * beat / 2) * SR)
        s = 0.3 * musicbox(note(m)); mus[st:st + len(s)] += s[: max(0, N - st)]

sfx = np.zeros(N)
def place(clip, frame, g=1.0):
    st = int(frame / FPS * SR); end = min(N, st + len(clip)); sfx[st:end] += g * clip[: end - st]

place(pop(), 4); place(pop(), 16)              # hook lines pop in
place(whoosh(), 84, 0.5); place(pop(), 92)     # "wait for it"
place(whoosh(0.35), 250, 0.6); place(sparkle(), 258)   # laugh punch-in
place(pop(), 300, 0.8)                         # CTA
mix = 0.55 * mus + 0.6 * sfx
fade = int(0.4 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
mix = mix[: int(FRAMES / FPS * SR)]
mix /= np.abs(mix).max() * 1.12
out = Path("remotion/public/music.wav")
with wave.open(str(out), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())
print("wrote", out, f"{len(mix) / SR:.2f}s")
