# Edit notes — Baby in matching cap

## How it's made
1. `segment.py`: SAM 2 (facebook/sam2.1-hiera-small, Apache-2.0) tracks the baby through every frame from
   clicks on the baby (positive) and on the adult's arm/lap (negative). Run in 70-frame chunks on half-res frames
   (full-res in one session ran out of memory). Output: `work/masks/`.
2. `recolor.py`: the yellow cap becomes the sweater's olive green (measured from the sweater: hue ~34, sat ~115).
   Only very saturated yellow inside the baby mask is changed, the largest blob only, so skin and clothes are
   untouched. An earlier bright-green version leaked onto the warm cheek skin; the selection rule was tightened.
3. `beauty.py`: gentle "bright and soft" look: more light on the skin, slightly less redness, light smoothing,
   soft glow; brighter white pom-pom. The baby's natural skin tone is kept (no heavy whitening).
4. `composite.py`: cut-out + stabilization (torso pinned in place) + gap fill, written as RGBA PNGs to
   `remotion/public/baby/`.
5. `music.py`: music-box + pizzicato tune and SFX, synthesized (copyright-free).
6. `remotion/`: nursery backdrop, wicker basket with a fluffy blanket rim (it hides where the hand was), captions,
   hearts, sparkles, punch-in zoom on the laugh.

## Decisions
- "Sitting without the person": the hand can't be removed and replaced with real legs, so the baby sits in a
  photo-shoot basket; the blanket rim covers the area the hand was holding.
- Original audio dropped: it was nearly silent room noise (-41.7 LUFS).

## v1 export — 2026-12-03
- `exports/baby-matching-cap_shorts-reels_v1.mp4`: 1080x1920, H.264, 30 fps, 11.7 s, -13.9 LUFS / -1.5 dBTP.
- All 350 SAM2 masks checked (adult arm/face excluded through the end); composite.py run on all frames.
- Captions set to `white-space: nowrap` with smaller sizes so emojis no longer wrap onto a second line.

## v2 exports — 2026-12-03 (user disliked v1's cap and face look; kept the basket)
- Cap: LAB recolor to the sweater's measured colour, keeping the cap's shading, with the knit detail boosted 1.7x. A ring rule removes the orange halo at the face edge.
- Fluffy procedural white pom-pom on the cap tip; its position is smoothed per frame.
- Face: gamma lift (fairer but natural), less yellow, light smoothing, soft cheek blush, mild sharpening. The v1 haze/glow is removed.
- Scene: warm window light and soft vignette.
- Platform endings: Reels "Follow for daily cuteness", Shorts/YouTube "Subscribe for more".
- 16:9 layout: scene centred, blurred copy filling the sides, captions in the side columns.
- Rendered at CRF 14, x264 slow, JPEG 95; loudnorm -14 LUFS / -1.5 dBTP; AAC 256k.
- exports/baby-matching-cap_instagram-reels_v2.mp4 (1080x1920)
- exports/baby-matching-cap_youtube-shorts_v2.mp4 (1080x1920)
- exports/baby-matching-cap_youtube_v2.mp4 (1920x1080)
