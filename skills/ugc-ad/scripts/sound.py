#!/usr/bin/env python3
"""ElevenLabs music and sound effects. Every call spends credits: print the plan, then run with --yes.

Usage:
  sound.py music "upbeat pop, 100 BPM, instrumental, clear drop around 10 s" --seconds 30 --out ses/music.mp3 [--yes]
  sound.py sfx "camera shutter click" --seconds 1 --out ses/sfx-shutter.mp3 [--yes]
Key: ELEVENLABS_API_KEY (env or .env in the current folder).
Docs: https://elevenlabs.io/docs/api-reference/music/compose , /text-to-sound-effects/convert
"""
import argparse, json, os, pathlib, sys, urllib.request

API = "https://api.elevenlabs.io/v1"


def key():
    env = pathlib.Path(".env")
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("ELEVENLABS_API_KEY="): os.environ.setdefault("ELEVENLABS_API_KEY", line.split("=", 1)[1].strip().strip('"'))
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k: sys.exit("ELEVENLABS_API_KEY is not set.")
    return k


def post(path, body, out):
    req = urllib.request.Request(f"{API}{path}", json.dumps(body).encode(),
                                 {"xi-api-key": key(), "Content-Type": "application/json", "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req) as r: data = r.read()
    out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(data); print(f"wrote {out} ({len(data) // 1024} KB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("kind", choices=["music", "sfx"]); ap.add_argument("prompt")
    ap.add_argument("--seconds", type=float, required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--yes", action="store_true", help="actually call the API (spends credits)")
    a = ap.parse_args(); out = pathlib.Path(a.out)
    if a.kind == "music":
        body = {"prompt": a.prompt, "music_length_ms": int(a.seconds * 1000), "force_instrumental": True}
        path, note = "/music", "music: credits scale with length (about 900 for 30 s on our account in Dec 2026)"
    else:
        body = {"text": a.prompt, "duration_seconds": a.seconds, "prompt_influence": 0.5}
        path, note = "/sound-generation", "sfx: a few dozen credits each (68 on our account in Dec 2026)"
    print(f"POST {API}{path} {json.dumps(body)}\n{note}")
    if not a.yes: sys.exit("dry run. Show this to the user, get a yes, then add --yes.")
    post(path, body, out)
