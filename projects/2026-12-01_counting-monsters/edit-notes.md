# Edit notes — Counting Monsters

## v1 (2026-12-01) → `exports/counting-monsters_shorts_v1.mp4`

**Story (28.5 s)**
| Time | Beat |
|---|---|
| 0.0–2.5 s | Hook: Blobby boings in: "Let's count the silly monsters!", then hops off |
| 2.5–18.5 s | 1–5: each monster drops in (squash and stretch), big number + word, voice counts. **Each monster has as many eyes as its number.** Gags: 1 waves "Hi!", 2 sneezes "ACHOO!" and knocks 1 into a somersault, 3 gets sunglasses "So cool!", 4 hiccups, 5 starts tiny and grows "Ta-da!" |
| 18.5–23 s | Recap: "Let's count again! 1, 2, 3, 4, 5" on the music beat; each monster jumps and gets a number badge |
| 23–26 s | Twist: music cuts out, Blobby photobombs from the bottom: "Hey! What about me?" → "6?! Six silly monsters!" |
| 26–28.5 s | Confetti, everyone dances and waves: "Yaaay! Bye bye!" |

**Decisions**
- Built in Remotion (`remotion/`). All timing lives in `remotion/src/timeline.json`, shared by the visuals and the audio mixer, so every sound lands on the exact frame of its animation.
- Audio is 100% original: SFX and music synthesized in `audio/build_soundtrack.py`; voice is Piper TTS with the public-domain "kristin" voice (`audio/make_voices.py`). Narrator slightly pitched up; monster lines pitched way up for a cartoon voice. Music ducks under speech.
- Font: Fredoka (SIL Open Font License), bundled locally.
- Loudness: -14.1 LUFS integrated, -1.3 dBTP true peak.
- No separate caption track: every spoken word is already shown on screen (big number + word, speech bubbles), and extra captions would clutter a kids' video.
- Checked: Whisper transcribed every voice line correctly.

## Rebuild
```bash
cd projects/2026-12-01_counting-monsters
python3 audio/make_voices.py          # needs piper + ~/.local/share/piper-voices/en_US-kristin-medium.onnx
python3 audio/build_soundtrack.py     # writes remotion/public/soundtrack.wav
cd remotion && npm install && npm run dev                                       # preview in Remotion Studio
npx remotion render CountingMonsters out/counting-monsters_raw.mp4            # then loudnorm to -14 LUFS into exports/
```

## Ideas for v2
- Hindi voice-over version ("Ek, do, teen, chaar, paanch!")
- Count to 10 as a longer video; same monsters as a recurring series

## Hindi v1 (2026-12-01) → `exports/counting-monsters-hindi_youtube-shorts_v1.mp4`

Same video, same gags; voice, on-screen words and bubbles in Hindi. 28.6 s, 1080x1920, -14.2 LUFS.

**Voice:** Kokoro TTS (Apache-2.0, commercial use OK), Hindi voice `hf_beta`. The Piper Hindi voices were
rejected: they are CC BY-NC-SA / IIT-M licensed (not allowed on a monetized channel).
- Kokoro drops a sentence-final consonant ("पांच" → "पा"), so numbers 1–5 are cut from
  "एक, दो, तीन, चार, पांच, छः!" (पांच is never last). The recap is the same count spoken slowly, stopped before "छः";
  the monster jumps follow the real word onsets.
- Twist changed for Hindi: Blobby: "हेलो! मुझे भी गिनो!" → narrator: "अब हो गए छह!"
- Known limit: the AI voice softens some consonants (तीन can sound like "दीन", पांच like "बांच"). The big numbers and
  words on screen carry the lesson anyway. Best upgrade: record your own voice (or a family member's) for the lines
  in `remotion/src/timeline_hi.json`. Save as `audio/voices_hi/<id>.wav` (48 kHz mono) and re-run
  `build_soundtrack.py hi`.

**Font:** Baloo 2 (SIL OFL) for Devanagari; no letter-spacing on Hindi (it would break the शिरोरेखा).

**Rebuild:** `audio/.venv/bin/python audio/make_voices_hi.py` → `python3 audio/build_soundtrack.py hi` →
`npx remotion render CountingMonstersHindi out/counting-monsters-hindi_raw.mp4` → loudnorm to -14 LUFS.
(Kokoro setup: `uv venv audio/.venv --python 3.12 && VIRTUAL_ENV=audio/.venv uv pip install --torch-backend cpu kokoro soundfile`, plus `espeak-ng`.)

### YouTube upload text (Hindi)
**Title:** मज़ेदार मॉन्स्टर्स के साथ गिनती सीखो! 1 से 5 तक 👾 | Hindi Counting for Kids #shorts

**Description:**
चलो बच्चों, मज़ेदार मॉन्स्टर्स के साथ 1 से 5 तक गिनती सीखें! 🎉
हर मॉन्स्टर की उतनी ही आँखें हैं जितना उसका नंबर — गिनो और देखो! 👀
एक, दो, तीन, चार, पांच... और फिर आया छह?! 😂

👍 वीडियो पसंद आया तो Like और Subscribe करें!
#hindicounting #kidslearning #गिनती #बच्चोंकेलिए #counting #kidsvideo #shorts

**Tags:** hindi counting, ginti, 1 se 5 tak ginti, kids learning hindi, counting for kids, बच्चों की गिनती, monsters counting, nursery learning

**Settings:** mark as "Made for kids" (YouTube requires this for children's content).
