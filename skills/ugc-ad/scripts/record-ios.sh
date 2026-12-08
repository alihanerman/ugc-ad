#!/usr/bin/env bash
# Records the booted iOS Simulator while you (or a Maestro flow) use the app, then makes a constant-frame-rate copy.
# Usage: record-ios.sh out.mp4 [maestro-flow.yaml]
#   Without a flow: recording runs until you press Enter.
#   With a flow: Maestro drives the app; each `takeScreenshot: <name>` step becomes a marker (seconds from start)
#   in out.markers.json, so film.toml can point at exact moments instead of scrubbing the video.
# Simulator recordings are variable frame rate (no frames while the screen is still): the -cfr.mp4 copy fixes that.
set -euo pipefail
out="$1"; flow="${2:-}"; base="${out%.*}"; raw="$base-raw.mp4"
xcrun simctl io booted recordVideo --codec=h264 --force "$raw" & rec=$!
sleep 1.5; t0=$(python3 -c 'import time; print(time.time())')
if [ -n "$flow" ]; then
  shots=$(mktemp -d)
  (cd "$shots" && maestro test "$(cd "$(dirname "$flow")" && pwd)/$(basename "$flow")") || echo "maestro flow failed; keeping the recording"
else
  read -r -p "Recording. Use the app, then press Enter to stop. "
fi
kill -INT $rec; wait $rec 2>/dev/null || true
ffmpeg -y -loglevel error -i "$raw" -vf fps=24 -c:v libx264 -crf 14 -pix_fmt yuv420p "$base-cfr.mp4"
if [ -n "$flow" ]; then
  python3 - "$shots" "$t0" "$base.markers.json" <<'PY'
import json, pathlib, sys
d, t0, out = pathlib.Path(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
m = {p.stem: round(p.stat().st_mtime - t0, 2) for p in sorted(d.rglob("*.png"), key=lambda p: p.stat().st_mtime)}
json.dump(m, open(out, "w"), indent=1); print(out, m)
PY
fi
echo "$base-cfr.mp4"
