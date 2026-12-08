# Rules that came from real failures

Each rule below cost us a version. Read them before writing a plan, and fix the plan when it breaks one.

## Format

1. **Phone video, not a film.** In app categories the ads that keep running (months, many variants) are UGC:
   one person, their own room, a text hook in the first frame, 40–60% of the time on real app screens with the
   person's face in a corner. A cinematic short with cards in between read as "a slideshow" and was thrown away.
2. **Study the category first.** Before writing anything, open the Meta Ad Library
   (`facebook.com/ads/library/?active_status=all&media_type=video&q=<keyword>`) and decode 3–5 ads that have run
   longest. Long run time and many variants are the signal; spend is not visible.
3. **9:16, 20–30 s, English unless told otherwise.** Captions in the platform's style (bold, short, outlined).

## Story

4. **List everything the product does before you write.** The first cut of our reference ad left out a third
   feature (video) that the founder thought was the best one. Ask for the full list; build the script around it.
5. **The actor's voice is the spine.** Write the script first, one short sentence per feature
   (2–2.5 words per second). Screens play under the sentence that names them, at real speed, with the face in a
   corner. Screens cut on a music beat with no voice felt like slides.
6. **Hook in the first frame, not the first sentence.** The first frame must make someone curious with the sound
   off and no text. A question the viewer can answer in the comments ("1, 2 or 3?") at the end earns comments.
7. **The product is the answer to the problem in the hook,** not an add-on after it.

## Actor

8. **Use a ready-made talking avatar** (Higgsfield's Direct-to-Camera template with a stock avatar) over a
   character you generate. Our generated character still looked AI; the stock avatar did not.
9. **The AI actor never claims to be a customer.** No "I tried it", "I bought it", "this is me". Second person
   or POV only. This is fake-testimonial territory (FTC). Turn on each platform's AI label when posting.
10. **Real product output only.** Any result shown (a try-on, an edited photo) must come out of the real app.
    Use a frame of the actor clip as the input photo so the result matches the person on screen.

## Screen recording

11. **Record with a clean test account.** Our first recording showed real people's photos in the gallery and a
    developer job id; we had to cut around them. A clean account removes that work.
12. **Simulator video is variable frame rate.** Convert to constant 24 fps before cutting (`record-ios.sh` does it).
13. **Never write "in seconds" or "instantly"** if it is not true. Shorten waits with a "~1 min later" pill.
14. **No other brand names** on screen (store links show store names: upload a photo instead).

## Edit

15. **Overlays ride on top of video; full-screen cards are only the 1–2 closing shots.** Keep cards under 25%.
16. **Change the stimulus every 2–3 s** (motion, caption, sound), but not the world (room, light).
17. **Grade the app screens up** (contrast 1.1, saturation 1.3, light unsharp) or they look dull next to the actor;
    grade the actor gently (saturation 1.15) so skin stays natural.
18. **Mix:** voice up front, music low under the voice and rising when the voice ends, a drop on the first big
    reveal, short SFX (shutter, pop, whoosh, shimmer) on taps and transitions. Master to −14 LUFS, peak ≤ −1 dBTP.

## Money

19. **Every credit-spending step shows the number and waits for a yes.** A yes covers that one call only.
20. **Try cheap first.** 480p/short tests, then the final resolution for what works. Rerolls are the biggest leak.
21. **Higgsfield "Unlimited" is web-only and manual;** the MCP and CLI always spend credits. The toggle turns off
    when the page reloads: read the Generate button before every click.
