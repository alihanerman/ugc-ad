#!/usr/bin/env bash
# Downloads the three open-licensed (SIL OFL 1.1) fonts the templates use, from Fontsource.
set -euo pipefail
dir="$(cd "$(dirname "$0")/.." && pwd)/fonts"; mkdir -p "$dir"
for spec in inter:latin-600-normal bebas-neue:latin-400-normal montserrat:latin-600-normal; do
  fam="${spec%%:*}"; var="${spec#*:}"; out="$dir/$fam-$var.woff2"
  [ -s "$out" ] || curl -sfL -o "$out" "https://cdn.jsdelivr.net/fontsource/fonts/$fam@latest/$var.woff2"
  echo "ok  $out"
done
