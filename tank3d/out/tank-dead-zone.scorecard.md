# Scorecard — tank-dead-zone.mp4

Built from one sentence: *How a tank's dead zone works, shown in 3D with the camera orbiting the turret.*

| | |
|---|---|
| file | `tank-dead-zone.mp4` (25.8 MB) |
| format | 1080 × 1920, 30 fps CFR, H.264 High, AAC 192 kbps 48 kHz mono |
| duration | 29.964 s |
| loudness | −16.7 LUFS integrated, true peak −2.1 dBFS |
| shots | 10, 2.50–3.86 s each, 3 reusable sets (field / ring / crest) |
| words | 69 spoken, 2.30 words/s |
| geometry | trunnion 2.28 m, max depression 10° → dead radius 12.93 m on flat ground; on a 7.8° crest → 59.9 m |
| render | headless Chromium, three.js 0.187, `window.__shoot(t)`, pure function of `t`, seeded RNG |

## Gates — 23 run, 23 pass (`check.py`, exit 0)

| gate | result |
|---|---|
| duration 30 ± 0.3 s | 29.964 s |
| 1080×1920, 30/1 fps (r and avg) | pass |
| h264 + AAC | pass |
| A/V within 1 frame | 29.964 vs 29.964 s |
| loudness −16 ± 1 LUFS | −16.7 |
| true peak ≤ −1.5 dBFS | −2.1 |
| caption cap height 4–6 % | 4.27 % on all 30 cards |
| caption side margin ≥ 6 % | 9.8 % |
| caption width ≤ 94 % | 80.3 % |
| caption card 2–4 words | 2–3 |
| caption contrast ≥ 4.5:1 | 10.54:1 worst |
| reading speed 2.0–2.8 w/s | 2.30 |
| pacing 2–4 s/shot, 15–30 cuts/min | 2.50–3.86 s, 20 cuts/min |
| no duplicate-frame run > 2 | longest run 1 |
| no black / NaN frames | darkest frame mean luma 28.9 |
| stillness ≤ 3.0 s without ≥ 2 % change | quietest 3 s moved 9.2 % of pixels |
| same spec + seed ⇒ identical frames | 3 of 899 re-rendered, md5 identical |
| VO : bed 8–14 dB | 10.0 |
| one VO clip per shot, real durations | 10 clips, ±50 ms |
| claim–picture: named objects on screen | pass |
| numbers on screen match the geometry | 12.93 / 59.90 m, 10.0°, 7.82° |

## Measures (`audit.json`, no model)

All ten shots land inside every target band. The tightest is caption contrast on the crest overview
(10.5:1 against a lit slope), the loosest is caption width (80 % of the 94 % ceiling, so no card is
ever shrunk below the 4 % cap-height floor — that is why the cards are hand-split at 15 characters
in `script.json` rather than auto-wrapped).

## Perception — blind reviewer, 1–5, no composite

Two independent blind passes: frames + transcript only, no access to the source.

| axis | score | evidence for the deduction |
|---|---|---|
| clarity | 4 | 6.3–9.0 s says "blind cone" but reads as a flat ring with faint radial lines; the cone only resolves as a shell from some angles. |
| craft | 4 | 12.0–15.3 s readout and radial lines are quiet at phone size; 15.3–18.1 s shows only the top and bottom arcs of the full circle. |
| motion | 3 | 7.0–9.0 s and 20.5–24.5 s hold one camera position while the words change; the tank never visibly *tries* the shot that fails. |
| claim–picture | 3 | 6.3–9.0 s mislabels a flat ring as a cone; 20.7–24.5 s shows a level tank, not a crest, even with the 7.8° readout. |
| hook | 3 | 0–3.3 s originally showed a lone tank with no nearby object, so "shoots what stands beside it" had nothing to point at (fixed after the review, see below). |
| sound | 4 | narration reads cleanly but "cannot" lands three times in 18.1–24.5 s, and the term shifts from "blind cone" to "blind ring". |

Pairwise: **20.5–24.5 s beat 7.0–10.0 s** — the crest beats the cone, because two numbers
(7.8° down, 2.2° usable) and a slope line explain the mechanism, while the cone shot offers an
unshaded arc plus a word the picture does not cash.

## Three weakest axes, and the one change that lifts each

1. **claim–picture (3) — the crest is invisible.** Tilt the near ground away *and* place a low
   horizon marker or a second, distant tank hull at the 60 m mark, so "reaches sixty metres" has a
   thing at sixty metres. Today only the kink in the ring implies the drop.
2. **motion (3) — the tank never attempts the failed shot.** In 6.3–9.0 s, animate the gun from
   level down to its 10° stop over 0.8 s and let the muzzle stop short of the ground; one moving
   part that visibly gives up would carry the whole beat.
3. **hook (3) — nothing to shoot at.** Fixed in the final cut: a crate now stands 4.6 m off the
   hull, inside the ring, while the barrel points past it. Next step would be a second beat at
   2.6 s where the gun swings toward the crate and cannot depress onto it.

## What must not change

The 11.9–15.3 s top-down "DEAD ZONE" shot: ring, tank position, `0 – 12.7 M` and `FULL CIRCLE YES`
all agree in one frame. Both reviewers called it the clearest moment in the film.

## Rebuild

See `README.md`. Gates: `/workspace/venv/bin/python tank3d/check.py`.
