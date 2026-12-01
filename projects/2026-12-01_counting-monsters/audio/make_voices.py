"""Generate voice lines with Piper TTS (public-domain 'kristin' voice) from remotion/src/timeline.json.
Narrator: slightly brighter pitch. Monster: high, fast cartoon voice. Leading/trailing silence trimmed."""
import json, os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
TL = json.loads((HERE.parent / "remotion/src/timeline.json").read_text())
MODEL = Path.home() / ".local/share/piper-voices/en_US-kristin-medium.onnx"
OUT = HERE / "voices"; OUT.mkdir(exist_ok=True)
STYLE = {  # piper length_scale (lower = faster), pitch factor
    "narrator": (0.85, 1.08),
    "monster": (0.75, 1.45),
}
trim = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,"
        "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse")
for v in TL["voice"]:
    ls, pitch = STYLE[v["who"]]
    raw = OUT / f"{v['id']}_raw.wav"
    subprocess.run(["piper", "-m", str(MODEL), "--length_scale", str(ls), "-f", str(raw)],
                   input=v["text"].encode(), check=True, capture_output=True)
    sr = 22050
    af = f"asetrate={int(sr*pitch)},aresample=48000,atempo={1/pitch:.4f},{trim}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ac", "1", "-ar", "48000",
                    str(OUT / f"{v['id']}.wav")], check=True)
    raw.unlink()
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", str(OUT / f"{v['id']}.wav")]))
    print(f"{v['id']:6} {d:5.2f}s ({d*TL['fps']:4.0f}f)  {v['text']}")
