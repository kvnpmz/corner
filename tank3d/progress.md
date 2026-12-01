# progress

## Where we are — 2026-11-30

`out/tank-dead-zone.mp4` is finished and every gate passes: `python3 check.py` → 23/23, exit 0.
Scorecard is written next to the mp4. Blind review done twice (second pass on the near-final cut,
hook fixed after it).

## Current state

- 29.964 s, 1080×1920, 30 fps, −16.7 LUFS, TP −2.1 dBFS, 25.8 MB.
- 10 shots over 3 sets; 899 frames; re-render of any three frames is md5-identical.
- Voice: kokoro `am_michael` at speed 0.870, auto-tuned from 1.0 in three passes to land 30.0 s.

## Next, in order of value

1. Crest legibility: put something *at* 60 m (a second hull, a marker post) so the far arc has an
   object. Also try tilting the crest face 2° brighter than the plateau so the break reads in a
   still.
2. Motion on the two "talking" beats (6.3–9.0 s, 20.5–24.5 s): animate the gun down to its stop and
   let it fail; that is one moving part and no new geometry.
3. Hook, second beat at 2.6 s: swing the turret toward the crate and stall at the depression limit.
4. Sound: "cannot" three times in 18.1–24.5 s. Rewrite shot 8 to "On a crest, the slope outruns the
   gun." and re-measure reading speed.

## If a gate breaks

`check.py` names the gate and the measured value. The three that broke most during this build were
`caption card 2–4 words`, `true peak`, and `same spec + seed ⇒ identical frames` — see lessons.md.
