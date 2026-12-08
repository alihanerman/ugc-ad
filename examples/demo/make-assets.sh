#!/usr/bin/env bash
# Synthetic sources so you can test the install end to end without spending credits.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p sources
f() { ffmpeg -y -loglevel error "$@"; }
f -f lavfi -i "testsrc2=s=720x1280:r=24:d=12" -f lavfi -i "sine=f=220:d=12" -shortest -c:v libx264 -pix_fmt yuv420p -c:a aac sources/actor.mp4
f -f lavfi -i "smptehdbars=s=1170x2532:r=24:d=60" -c:v libx264 -pix_fmt yuv420p sources/rec-cfr.mp4
f -f lavfi -i "color=c=0x8a4b5c:s=1206x2622,drawbox=x=300:y=700:w=600:h=1200:color=0xE8B9A8:t=fill" -frames:v 1 sources/result.png
f -f lavfi -i "sine=f=110:d=30" -af "volume=0.3" sources/music.mp3
for s in shutter:1800 pop:900 whoosh:400; do f -f lavfi -i "sine=f=${s#*:}:d=0.3" -af "afade=t=out:d=0.3" "sources/sfx-${s%%:*}.mp3"; done
echo "sources ready: $(ls sources | tr '\n' ' ')"
