# tools

The video editing toolchain and helper scripts.

| What | How to use |
|---|---|
| `setup.sh` | `bash tools/setup.sh` installs anything missing, then tests everything and prints a checklist. `bash tools/setup.sh --check` only runs the tests. |
| `media_search.py` | Search and download free music and SFX with a license file for each. See below. |
| `remotion-starter/` | Remotion (React → video) starter. `cd tools/remotion-starter && npm run dev` opens Remotion Studio; `npx remotion render MyComp out/video.mp4` renders. |
| `hyperframes-starter/` | HyperFrames (HTML + GSAP → video) starter. `npm run dev` previews, `npm run check` validates, `npm run render` renders to `renders/`. |

Copy a starter into `projects/<your-project>/` to start a new animated video rather than editing the starter itself.

## Command-line tools

```bash
ffmpeg -i in.mp4 ...                                       # cut, convert, burn captions, loudnorm
yt-dlp "<url>" -o "raw-videos/%(title)s.%(ext)s"           # download a video (only content you have rights to use)
whisper clip.mp4 --model small.en --output_format srt      # transcript + captions (.srt/.vtt/.txt/.json)
```

Whisper models: `tiny`/`base` are fast; `small`/`medium` are more accurate; `large-v3`/`turbo` are best but slow on CPU. Add `.en` for English-only footage.

## Music and sound effects (`media_search.py`)

```bash
python3 tools/media_search.py search "whoosh" --type sfx                 # Openverse (Freesound sounds)
python3 tools/media_search.py search "lofi" --type music --max-duration 180   # Openverse (Jamendo music)
python3 tools/media_search.py search "thunder" --source commons          # Wikimedia Commons
python3 tools/media_search.py search "door slam" --source freesound      # needs FREESOUND_API_KEY
python3 tools/media_search.py download openverse:<id> [--to assets/sfx]
```

- By default, results are limited to **commercial-safe licenses** (CC0, Public Domain, CC BY, CC BY-SA). Use `--any-license` to include NonCommercial/NoDerivatives.
- Each download goes to `assets/sfx/` or `assets/music/`, with a `<file>.LICENSE.txt` that holds the attribution line for your video description (needed for CC BY / BY-SA).
- Openverse with no key allows 100 requests a minute and 1,000 a day per IP. For more, register a free key at https://api.openverse.org/v1/#tag/auth and set `OPENVERSE_CLIENT_ID` and `OPENVERSE_CLIENT_SECRET`.
- Freesound (optional): get a free key at https://freesound.org/apiv2/apply and set `FREESOUND_API_KEY`.

## Agent skills

The official HyperFrames and Remotion agent skills are installed in `.claude/skills/` (tracked in `skills-lock.json`). Update them with:

```bash
npx skills add heygen-com/hyperframes --skill '*' -a claude-code -y --copy
npx skills add remotion-dev/skills --skill '*' -a claude-code -y --copy
```
