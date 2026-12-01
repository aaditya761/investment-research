#!/usr/bin/env bash
# Install (only what's missing) and verify the AI video editing toolchain.
#
#   bash tools/setup.sh           # install missing tools, then run all checks
#   bash tools/setup.sh --check   # only run the checks
#
# Tools: FFmpeg, yt-dlp, Whisper (openai-whisper), Remotion, HyperFrames,
#        media search (Openverse / Wikimedia Commons / Freesound) via tools/media_search.py
# Needs: Node 22+ (npm/npx), Python 3.10+, internet. Linux or macOS.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
export PATH="$HOME/.local/bin:$PATH"
CHECK_ONLY=0
[[ "${1:-}" == "--check" ]] && CHECK_ONLY=1

have() { command -v "$1" >/dev/null 2>&1; }
say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }

install_missing() {
  say "Checking what is already installed"

  # FFmpeg ---------------------------------------------------------------
  if have ffmpeg && have ffprobe; then echo "ffmpeg: already installed ($(ffmpeg -version | head -1 | cut -d' ' -f3))"
  else
    echo "ffmpeg: installing"
    if have brew; then brew install ffmpeg
    elif have apt-get; then sudo apt-get update && sudo apt-get install -y ffmpeg
    else echo "  install FFmpeg from https://ffmpeg.org/download.html"; fi
  fi

  # uv (used to install Python CLI tools in isolated envs) ---------------
  if ! have uv; then
    echo "uv: installing (https://docs.astral.sh/uv/)"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
  fi

  # yt-dlp ---------------------------------------------------------------
  if have yt-dlp; then echo "yt-dlp: already installed ($(yt-dlp --version)), updating"; uv tool upgrade yt-dlp >/dev/null 2>&1 || true
  else echo "yt-dlp: installing"; uv tool install "yt-dlp[default]"; fi
  # YouTube needs a JavaScript runtime; use Node, which Remotion/HyperFrames need anyway.
  # no-certifi = trust the operating system's certificate store (works behind corporate proxies).
  mkdir -p "$HOME/.config/yt-dlp"
  grep -q -- "--js-runtimes" "$HOME/.config/yt-dlp/config" 2>/dev/null || \
    printf -- '--js-runtimes node\n--compat-options no-certifi\n' >> "$HOME/.config/yt-dlp/config"

  # Whisper --------------------------------------------------------------
  if have whisper; then echo "whisper: already installed"
  else
    echo "whisper: installing openai-whisper"
    if have nvidia-smi; then uv tool install openai-whisper --torch-backend auto
    else uv tool install openai-whisper --torch-backend cpu; fi   # CPU-only torch is much smaller
  fi

  # Remotion + HyperFrames starter projects ------------------------------
  if [[ -d "$ROOT/tools/remotion-starter/node_modules" ]]; then echo "remotion: starter deps already installed"
  else echo "remotion: installing starter deps"; (cd "$ROOT/tools/remotion-starter" && npm install --no-audit --no-fund); fi
  echo "hyperframes: runs via npx (pinned in tools/hyperframes-starter/package.json), nothing to install"
}

# ------------------------------------------------------------------------ checks
declare -a RESULTS
record() { RESULTS+=("$1|$2|$3"); }

run_checks() {
  say "Running tests"

  # FFmpeg: encode a test clip with burned-in captions + loudness normalisation
  printf '1\n00:00:00,000 --> 00:00:02,000\nCaption test\n' > "$TMP/t.srt"
  if ffmpeg -v error -f lavfi -i testsrc2=size=640x360:rate=30:duration=2 -f lavfi -i sine=frequency=440:duration=2 \
       -vf "subtitles=$TMP/t.srt" -af loudnorm=I=-14 -c:v libx264 -c:a aac -shortest -y "$TMP/ff.mp4" 2>"$TMP/ff.err" \
     && [[ -s "$TMP/ff.mp4" ]]; then
    record "FFmpeg" OK "$(ffmpeg -version | head -1 | cut -d' ' -f3); H.264 + AAC encode, burned captions, loudnorm"
  else record "FFmpeg" FAIL "$(head -c 200 "$TMP/ff.err")"; fi

  # yt-dlp: real download (direct file) + YouTube metadata
  if yt-dlp -q --no-warnings -o "$TMP/jfk.%(ext)s" "https://raw.githubusercontent.com/openai/whisper/main/tests/jfk.flac" 2>"$TMP/y.err" \
     && [[ -s "$TMP/jfk.flac" ]]; then
    yt=$(timeout 120 yt-dlp --no-warnings --simulate --print "%(title)s" "https://www.youtube.com/watch?v=jNQXAC9IVRw" 2>/dev/null || true)
    record "yt-dlp" OK "$(yt-dlp --version); file download OK; YouTube metadata: ${yt:-FAILED}"
  else record "yt-dlp" FAIL "$(head -c 200 "$TMP/y.err")"; fi

  # Whisper: transcribe the downloaded speech sample to .srt
  if [[ -s "$TMP/jfk.flac" ]] && whisper "$TMP/jfk.flac" --model base.en --language en --output_format srt \
       --output_dir "$TMP" --fp16 False >/dev/null 2>"$TMP/w.err" && grep -qi "ask not" "$TMP/jfk.srt"; then
    record "Whisper" OK "base.en model; transcript: \"$(sed -n 3p "$TMP/jfk.srt" | cut -c1-60)...\""
  else record "Whisper" FAIL "$(tail -c 200 "$TMP/w.err" 2>/dev/null)"; fi

  # Remotion: render 2 s test composition
  if (cd "$ROOT/tools/remotion-starter" && timeout 500 npx remotion render MyComp "$TMP/remotion.mp4" >"$TMP/r.log" 2>&1) \
     && [[ -s "$TMP/remotion.mp4" ]]; then
    record "Remotion" OK "v$(cd "$ROOT/tools/remotion-starter" && node -p 'require("remotion/package.json").version'); rendered test MP4"
  else record "Remotion" FAIL "$(tail -c 200 "$TMP/r.log")"; fi

  # HyperFrames: render 3 s test composition
  if (cd "$ROOT/tools/hyperframes-starter" && timeout 500 npx --yes hyperframes@0.10.4 render -o "$TMP/hf.mp4" >"$TMP/h.log" 2>&1) \
     && [[ -s "$TMP/hf.mp4" ]]; then
    record "HyperFrames" OK "v0.10.4; rendered test MP4"
  else record "HyperFrames" FAIL "$(grep -iE 'error|fail' "$TMP/h.log" | tail -2 | head -c 200)"; fi

  # Media search
  if out=$(python3 "$ROOT/tools/media_search.py" search whoosh --type sfx -n 3 2>&1) && [[ "$out" == openverse:* ]]; then
    record "Openverse (music + SFX)" OK "search returns results"
  else record "Openverse (music + SFX)" FAIL "$(echo "$out" | head -c 200)"; fi
  if out=$(python3 "$ROOT/tools/media_search.py" search thunder --source commons -n 3 2>&1) && [[ "$out" == commons:* ]]; then
    record "Wikimedia Commons (SFX)" OK "search returns results"
  else record "Wikimedia Commons (SFX)" FAIL "$(echo "$out" | head -c 200)"; fi
  if [[ -n "${FREESOUND_API_KEY:-}" ]]; then
    if out=$(python3 "$ROOT/tools/media_search.py" search whoosh --source freesound -n 3 2>&1) && [[ "$out" == freesound:* ]]; then
      record "Freesound (SFX)" OK "search returns results"
    else record "Freesound (SFX)" FAIL "$(echo "$out" | head -c 200)"; fi
  else record "Freesound (SFX)" SKIP "optional: set FREESOUND_API_KEY (free at freesound.org/apiv2/apply)"; fi

  say "Checklist"
  for r in "${RESULTS[@]}"; do
    IFS='|' read -r name status detail <<<"$r"
    case $status in OK) mark="[x]";; SKIP) mark="[-]";; *) mark="[ ]";; esac
    printf '%s %-26s %-5s %s\n' "$mark" "$name" "$status" "$detail"
  done
}

[[ $CHECK_ONLY -eq 0 ]] && install_missing
run_checks
