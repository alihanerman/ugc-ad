# ugc-ad

A Claude Code plugin that makes a 20–30 second vertical UGC-style ad for an app: a talking avatar explains the
product while the real app plays with the avatar's face in a corner, captions on top, music and sound effects
under it, a "1, 2 or 3?" grid and an end card. Built from a real ad that took three versions to get right; the
rules it learned are in [`skills/ugc-ad/references/rules.md`](skills/ugc-ad/references/rules.md).

```
product + hook -> script -> avatar clip (Higgsfield) -> speech timestamps -> app recordings -> music/SFX (ElevenLabs)
              -> film.toml -> build.py (ffmpeg + headless Chrome) -> measure + independent critique -> hook variants
```

## Install

```
/plugin marketplace add <owner>/ugc-ad
/plugin install ugc-ad@ugc-ad
```

For a private repo, log in to GitHub first (`gh auth login`). Update later with `/plugin marketplace update ugc-ad`.

## Requirements

| | Needed for | Install |
|---|---|---|
| Python ≥ 3.11, ffmpeg | everything | `brew install python ffmpeg` |
| Chrome or Chromium | rendering captions | Chrome, or `npx playwright install chromium-headless-shell` |
| Fonts (OFL) | captions | `bash skills/ugc-ad/scripts/fetch-fonts.sh` |
| faster-whisper or an OpenAI key | speech timestamps | `pip install faster-whisper` (Python ≤ 3.12 venv recommended) |
| Higgsfield account | the avatar clip | web app; ~105 credits per 15 s clip at 720p (Dec 2026) |
| ElevenLabs account + API key | music and SFX | Creator plan was enough; ~1,200 credits per ad |
| Xcode + Simulator, Maestro | only for iOS app recording | Xcode; `curl -Ls https://get.maestro.mobile.dev \| bash` |

Check your machine from your film folder: `bash <plugin>/skills/ugc-ad/scripts/doctor.sh`.

Run builds from a normal terminal. Agent sandboxes and detached sessions can block Chrome from starting;
`doctor.sh` tells you when that happens.

## Use

In Claude Code, in an empty folder for the ad:

```
/ugc-ad <your product: repo path, URL or a description>
```

Claude walks the steps in [`SKILL.md`](skills/ugc-ad/SKILL.md), keeps `STATUS.md` in the folder, and stops for
your yes before anything that spends credits and before the taste calls (hook, script, avatar, final cut).
Run it again later and it continues where it stopped.

## Try it without spending anything

```
cd examples/demo
bash make-assets.sh                        # synthetic video, audio and images
python3 ../../skills/ugc-ad/scripts/build.py film.toml
bash ../../skills/ugc-ad/scripts/measure.sh demo.mp4 _cache/report.json
```

## What's inside

| Path | What |
|---|---|
| `skills/ugc-ad/SKILL.md` | the pipeline: steps, gates, folder layout |
| `agents/` | marketer (brief, hooks), writer (script, shot plan), editor (film.toml, build), critic (independent review) |
| `skills/ugc-ad/scripts/build.py` | the renderer: shot types `actor`, `screen`, `screen_face`, `still`, `grid`, `end`, `html` |
| `skills/ugc-ad/scripts/timeline.py` | speech -> phrases -> cut points |
| `skills/ugc-ad/scripts/record-ios.sh` | Simulator recording (+ Maestro markers), constant frame rate copy |
| `skills/ugc-ad/scripts/sound.py` | ElevenLabs music and SFX, dry run by default |
| `skills/ugc-ad/scripts/measure.sh` | duration, cuts, loudness, first frame, contact sheet, screen share |
| `skills/ugc-ad/templates/` | `film.toml`, `brief.md`, Maestro flow, typing overlay |
| `skills/ugc-ad/references/` | rules, case study with time and cost, Higgsfield guide |

## Rules you should know before posting

- The AI actor never claims to be a customer ("I tried", "I bought"). Second person or POV only.
- Results on screen must be real output of your product.
- Turn on the platform's AI-content label.
- Check the terms of the tools you use (Higgsfield, ElevenLabs) for commercial use on your plan.

## License

MIT. Fonts are downloaded at setup from Fontsource under the SIL Open Font License.
