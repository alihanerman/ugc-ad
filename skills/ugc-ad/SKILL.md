---
name: ugc-ad
description: Makes a 20–30 s vertical UGC-style app ad (Reels/TikTok) from a product - category scan, brief and hooks, actor script, a talking-avatar clip (Higgsfield), real app screen recordings, music and SFX (ElevenLabs), a scripted edit (ffmpeg + headless Chrome), measurement and an independent critique, then hook variants. Use when someone wants an ad, promo or UGC video for an app or product, or invokes /ugc-ad. Resumes from the film folder's STATUS.md.
---

# UGC ad

Input: a product (repo, site, or a description) and an output folder. Output: `final.mp4` plus hook variants.
Everything lives in the film folder; `STATUS.md` there says which step is done, what is waiting and what was spent.
When invoked again, read `STATUS.md` and continue from the first unfinished step.

Paths below are relative to this skill's folder (`scripts/`, `templates/`, `references/`).

## Before anything

1. Run `bash scripts/doctor.sh` from the film folder. Fix every MISS marked required before going on.
   If Chrome is found but cannot render, the session cannot reach the window server (agent sandboxes,
   detached terminals): ask the user to run `build.py` in a normal Terminal and continue from there.
2. Read `references/rules.md`. Every plan you write must respect it; when one breaks a rule, fix the plan.
3. Read `references/case-study.md` once: it shows the target result and where time and money went.

## Gates (never skip)

- **Money:** any step that spends credits (Higgsfield, ElevenLabs, the app's paid AI calls) shows the exact call and
  the expected cost, then waits for a yes. A yes covers that one call. `sound.py` is a dry run without `--yes`.
- **Taste:** the user picks the hook, approves the script, approves the avatar, and watches the final.
- **Claims:** product claims come from the product (code, site, brief), never invented.

## Folder

```
<film>/
  STATUS.md      step table + spend log (update after every step)
  brief.md       from templates/brief.md
  script.md      actor script + shot plan
  film.toml      from templates/film.toml
  sources/       actor.mp4, recordings (*-cfr.mp4), stills, music, sfx  (the only hand-edited media)
  overlays/      custom html overlays
  timeline.json  from timeline.py
  _cache/        build output, safe to delete
  final.mp4, final-H2.mp4, final-H3.mp4
```

## Steps

| # | Step | Who | Output | Gate |
|---|---|---|---|---|
| 1 | Category scan + brief + 3 hooks | `ugc-marketer` agent | `brief.md` | user picks a hook |
| 2 | Actor script + shot plan | `ugc-writer` agent | `script.md` | user approves the script |
| 3 | Actor clip | user in Higgsfield, guided by `references/higgsfield.md` | `sources/actor.mp4` | money |
| 4 | Timeline | `python3 scripts/timeline.py sources/actor.mp4` | `timeline.json`, cut points | — |
| 5 | App recordings + real results | `scripts/record-ios.sh` (or the user's own recording) | `sources/*-cfr.mp4`, result stills | money if the app's AI costs |
| 6 | Music + SFX | `scripts/sound.py` (dry run, then `--yes`) | `sources/*.mp3` | money |
| 7 | Edit | `ugc-editor` agent writes `film.toml`, runs `scripts/build.py film.toml` | `final.mp4` | — |
| 8 | Measure + critique | `scripts/measure.sh final.mp4 _cache/report.json`, then `ugc-critic` agent | verdict | back to the failing step |
| 9 | Variants | copy `film.toml` per hook, swap the first shots | `final-H2.mp4`, `final-H3.mp4` | user watches |

Notes per step:

- **1.** The brief must list every feature. Ask the user "anything else it does?" before closing it.
- **2.** One sentence per feature, 2–2.5 words per second, 15 s max per clip, a short pause between sentences.
  The plan maps each sentence to what is on screen while it is said. Second person or POV only.
- **4.** Cuts from `timeline.py` are a starting point; nudge a cut 0.2–0.4 s earlier when a screen should appear
  just before the sentence that names it. Our hand-tuned cuts were within 0.4 s of the automatic ones.
- **5.** Use a clean test account. Use a frame of the actor clip as the app's input photo
  (`ffmpeg -ss 3.5 -i sources/actor.mp4 -frames:v 1 sources/person.png`). Write down the time of each moment
  you need (`record-ios.sh` with a Maestro flow does it for you: `*.markers.json`). Never use ranges that show
  permission dialogs, other people's photos or developer text.
- **7.** Build time is a few minutes (every caption is rendered frame by frame). Chrome may flash in the Dock.
- **8.** The critic gets only the files (video, first frame, sheet, measurements, brief), never your opinion.
  One critique round is enough; more rounds cost a lot and rarely change the verdict.

## When done

Add what you learned to `references/rules.md` in this skill's repo (or tell the user to open a PR), and write the
final spend into `STATUS.md`.
