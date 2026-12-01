# CLAUDE.md — AI Video Editing Workspace

This folder is my AI video editing workspace. Read this first before any video task.

> Note: this repo also contains the `themescan` investment research project (`themescan/`, `tests/`, `*.yaml`,
> `logs/`, root `README.md`). Leave those alone during video work unless I ask.

## Where my files live

| Folder | Contents | Rules |
|---|---|---|
| `raw-videos/` | Original, unedited footage | **Never modify, overwrite or delete.** Read-only source. |
| `references/` | Scripts, transcripts, briefs, shot lists, facts | Use for *what* the video says. |
| `inspirations/` | Style examples (videos, links, thumbnails) | Use for *how* it should look/feel. Never use as footage. |
| `brand-kit/` | Logos, colors, style guide, intro/outro templates | Apply to every video. |
| `assets/music/` | Background tracks | Check for a license file before using. |
| `assets/sfx/` | Sound effects | |
| `assets/images/` | Stills, overlays, B-roll photos | |
| `assets/fonts/` | Font files | Use the brand fonts from `brand-kit/`. |
| `skills/` | Written editing workflows | If a skill matches the task, follow it. |
| `projects/` | One folder per video (`YYYY-MM-DD_short-name/`) | All work-in-progress goes here. |
| `exports/` | Final renders only | Name `project_platform_vN.ext`. |

## How I like my videos edited

_Defaults — edit these to match your taste._

- **Hook first:** the first 3 seconds must grab attention; cut any slow intro.
- **Pacing:** tight. Remove silences, "ums", false starts and repeated takes.
- **Captions:** on by default, burned in, in brand font and colors; highlight key words.
- **Audio:** voice around -14 LUFS integrated for online platforms; music ducked well under speech; subtle SFX on cuts/text pops, never overpowering.
- **Branding:** logo/watermark and brand colors from `brand-kit/`; use brand intro/outro if one exists.
- **Formats:** 16:9 1920x1080 for YouTube; 9:16 1080x1920 for Shorts/Reels/TikTok. H.264 MP4, 30 fps unless the source differs.
- **Style:** match whatever is in `inspirations/` for the project; when unsure, ask.

## Workflow

1. Start a project: create `projects/YYYY-MM-DD_short-name/` with a `brief.md` (goal, platform, length, audience, deadline).
2. Check `references/` for the script and `inspirations/` for style.
3. Check `skills/` for a matching workflow and follow it.
4. Work only inside the project folder; reference clips from `raw-videos/` without altering them.
5. Render finals to `exports/`; log decisions and versions in the project's `edit-notes.md`.
6. Before deleting or overwriting anything, ask me.

## Toolchain (see `tools/README.md`)

- **FFmpeg**: cutting, converting, burning captions, loudness (`loudnorm=I=-14`).
- **yt-dlp**: downloading reference or source clips (only content I have rights to use).
- **Whisper** (`whisper`): transcripts and `.srt` captions; use `small.en` or better for final captions.
- **Remotion** (`tools/remotion-starter/`) and **HyperFrames** (`tools/hyperframes-starter/`): animated titles, motion graphics, captions as code. Their agent skills are in `.claude/skills/`.
- **Music/SFX**: `python3 tools/media_search.py` (Openverse, Wikimedia Commons, optional Freesound). Commercial-safe licenses only by default. Always keep the `.LICENSE.txt` and add CC BY attributions to the video description.
- If something seems broken, run `bash tools/setup.sh` (installs anything missing, then tests everything).
- CLI tools install to `~/.local/bin`; add it to `PATH` if `yt-dlp` or `whisper` isn't found.

## Notes

- Large media (video and uncompressed audio, everything in `raw-videos/`, `exports/` and `projects/*/working/`) is git-ignored; only READMEs and notes are committed.
