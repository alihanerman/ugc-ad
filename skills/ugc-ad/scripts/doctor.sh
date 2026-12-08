#!/usr/bin/env bash
# Checks everything the pipeline needs. Prints one line per item; exit 1 if a required item is missing.
here="$(cd "$(dirname "$0")" && pwd)"; fail=0
ok()   { printf "  ok    %s\n" "$1"; }
miss() { printf "  MISS  %s  -> %s\n" "$1" "$2"; [ "$3" = req ] && fail=1; }
echo "Required"
command -v python3 >/dev/null && python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' \
  && ok "python3 >= 3.11 ($(python3 -V 2>&1))" || miss "python3 >= 3.11" "brew install python" req
command -v ffmpeg >/dev/null && ok "ffmpeg" || miss "ffmpeg" "brew install ffmpeg" req
command -v ffprobe >/dev/null && ok "ffprobe" || miss "ffprobe" "comes with ffmpeg" req
chrome=$(python3 -c "import sys; sys.path.insert(0,'$here'); import build; print(build.find_chrome())" 2>/dev/null)
if [ -n "$chrome" ]; then
  tmp=$(mktemp -d); flag=--headless=new; [[ "$chrome" == *headless-shell* ]] && flag=
  "$chrome" $flag --disable-gpu --user-data-dir="$tmp/p" --screenshot="$tmp/s.png" about:blank >/dev/null 2>&1
  [ -s "$tmp/s.png" ] && ok "chrome renders ($chrome)" \
    || miss "chrome found but cannot render" "run from a normal Terminal (agent sandboxes and detached sessions block Chrome), or set CHROME=" req
  rm -rf "$tmp"
else miss "chrome/chromium" "install Chrome or: npx playwright install chromium-headless-shell" req; fi
n=$(ls "$here/../fonts/"*.woff2 2>/dev/null | wc -l | tr -d ' ')
[ "$n" -ge 3 ] && ok "fonts ($n)" || miss "fonts" "bash $here/fetch-fonts.sh" req
echo "Accounts (keys from env or .env in the film folder)"
[ -f .env ] && set -a && . ./.env && set +a
[ -n "${ELEVENLABS_API_KEY:-}" ] && ok "ELEVENLABS_API_KEY set" || miss "ELEVENLABS_API_KEY" "music + sfx (sound.py); or make them in the web app" opt
echo "  info  Higgsfield: used in the web app (or its MCP/CLI, which always costs credits)"
echo "Optional"
python3 -c 'import whisperx' 2>/dev/null && ok "whisperx" \
  || { python3 -c 'import faster_whisper' 2>/dev/null && ok "faster-whisper"; } \
  || { [ -n "${OPENAI_API_KEY:-}" ] && ok "OPENAI_API_KEY (whisper API)"; } \
  || miss "speech timestamps" "pip install faster-whisper (local) or set OPENAI_API_KEY" opt
command -v xcrun >/dev/null && ok "xcrun simctl (iOS screen recording)" || miss "xcrun" "Xcode, only for iOS app recording" opt
command -v maestro >/dev/null && ok "maestro" || miss "maestro" "only to script the app flow: curl -Ls https://get.maestro.mobile.dev | bash" opt
exit $fail
