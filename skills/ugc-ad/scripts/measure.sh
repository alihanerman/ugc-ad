#!/usr/bin/env bash
# Objective checks on a finished ad: duration, cuts, loudness, first frame, contact sheet.
# Usage: measure.sh final.mp4 [report.json from build]   -> prints a summary, writes <name>-first.png and <name>-sheet.png
set -euo pipefail
export LC_ALL=C
v="$1"; rep="${2:-}"; base="${v%.*}"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v")
cuts=$(ffmpeg -hide_banner -i "$v" -vf "select='gt(scene,0.30)',showinfo" -an -f null - 2>&1 | grep -c "pts_time" || true)
lufs=$(ffmpeg -hide_banner -i "$v" -af ebur128=peak=true -f null - 2>&1 | awk '/Integrated loudness/{f=1} f&&/I:/{print $2; exit}')
peak=$(ffmpeg -hide_banner -i "$v" -af ebur128=peak=true -f null - 2>&1 | awk '/True peak/{f=1} f&&/Peak:/{print $2; exit}')
ffmpeg -v error -y -i "$v" -frames:v 1 "$base-first.png"
ffmpeg -v error -y -i "$v" -vf "fps=1,scale=180:-1,tile=6x5" -frames:v 1 "$base-sheet.png"
printf "duration   %.1f s (target 20-30)\nscene cuts %s, avg shot %.1f s (reference ad: 12 cuts in 26.6 s; under 1.5 s avg feels like a slideshow)\nloudness   %s LUFS (target -14 +/-1), true peak %s dBTP (target <= -1)\n" \
  "$dur" "$cuts" "$(python3 -c "print($dur/($cuts+1))")" "$lufs" "$peak"
[ -n "$rep" ] && python3 -c "import json;r=json.load(open('$rep'));print(f\"screen share {r['screen_share']*100:.0f}% (target 40-60%)\ncard share   {r['card_share']*100:.0f}% (target <= 25%)\")"
echo "first frame $base-first.png  (should make you curious with no sound and no text)"
echo "sheet       $base-sheet.png"
