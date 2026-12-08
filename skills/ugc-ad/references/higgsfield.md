# Getting the actor clip (Higgsfield)

## Recommended: Direct-to-Camera template, stock avatar

1. higgsfield.ai -> templates -> a UGC / Direct-to-Camera style template.
2. Pick a stock avatar that fits the audience. Paste the script (≤ 15 s per clip, 2–2.5 words per second).
3. Add a note on delivery: natural, small pauses between sentences (pauses become your cut points).
4. Read the Generate button for the credit cost before clicking (~105 credits for 15 s at 720p in Dec 2026).
5. Download, put it in `sources/actor.mp4`, then run `timeline.py` on it.

The avatar wears/holds the product only if the template allows a product image; otherwise the product appears
through the app recording (use a frame of the actor clip as the app's input photo).

## If you need your own character (more work, looked more AI in our test)

Prompt skeleton for Seedance 2.5 (labelled sections work better than one paragraph):

```
GLOBAL STYLE: Vertical 9:16, 5 seconds, selfie video on a phone front camera, handheld, natural light, natural skin, real-time motion.
CHARACTER: the woman from the reference image, same face and hair. Real, understated acting: reactions arrive a half-beat late.
LOCATION: <one room, described once>.
Shot 1 (0-3s): <action>. Hard cut.
Shot 2 (3-5s): <action>.
CAMERA: <distance, direction, no cuts inside a shot>.
AUDIO: room tone. No music, no speech.
POSITIVE LOCKS: one person only, same face throughout, no readable text, no logos, no subtitles.
```

- Do not write "slow": the model returns slow motion.
- One reference per fixed thing (face, room, product). More references make it worse.
- 480p to test, the final resolution only for prompts that work.

## Automation notes

- Higgsfield has an MCP server and a CLI; both always spend credits. "Unlimited" generations exist only in the web
  app, one at a time, and the toggle turns off on page reload.
- A browser agent cannot upload local files to Higgsfield (native file dialog); upload references by hand.
