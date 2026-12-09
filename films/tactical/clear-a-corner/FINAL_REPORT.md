# FINAL REPORT — 011-why-you-clear-a-corner

**Delivered:** `/workspace/films/011-why-you-clear-a-corner/final.mp4` — 39.000 s, 1080×1920,
30 fps, 1170 frames, 38,255,360 B, H.264 CRF 18 yuv420p + AAC 192 k 48 kHz.
**Source:** raea native TSX (`edit.tsx` + `src/`), one continuous shot, 7 authored beats.

---

## What was rebuilt (the studio, not just the film)

v1 was a template *of film 007*. It is archived at
`/workspace/.agents/skills/tactical-explainer/archive/engine-v1/` (room table, choreography, camera presets,
variant knobs, six-line spec, the scripts that enforced 6 × 6.5 s / 80–95 words). Nothing was
deleted — 007 and 008 still build from it, and the three media assets were copied in with matching
md5s so both old films stay reproducible.

What replaced it:

- **`STYLE_CARD.md`** — vocabulary only. §1 fixes palette hexes, arena grammar, the 10–16 % actor
  read, one continuous high three-quarter move (44–47° vFOV, no cuts, no shake), caption treatment,
  audio at −14 LUFS, delivery spec. §2 names what is **free** and must be decided differently each
  time: set layout, crate arrangement, room size and shape, actor count, props, blocking and
  routes, **number of beats 4–8**, beat lengths, camera path and height, music, effects, word
  count, caption segmentation. Every line was judged against 007's delivered frames only.
- **`START_PROMPT.md`** — a creative brief. It gives a fresh session the job of planning and
  authoring the film, and it names no room, no route, no beat count, no camera path, no word count.
- **`scripts/`** — gates only: `verify.py`, `still_gates.py`, `numeric_check.py`, `novelty.py`,
  `build_audio.py` (line count is now read from `film.json`, not a constant of 6).
- **`novelty.py`** — rewritten. It compares **authored structure**, not pixels: 48×48 occupancy
  footprints for walls and cover, sampled camera paths, sampled actor paths, all normalised to the
  union bounding box. The old RMSE check passed the identical 008-vs-007 pair at 0.18; the new one
  fails that same pair (wall IoU 1.00, camera 0.000) and passes this film against both 009 and 007.
- **`kit/`** — `pose.ts`, `vec.ts`, the three assets, a component specimen, and a README that says
  plainly: this is craft, there is no room in this folder.

## What was authored for this topic

A walled yard: one free-standing **L-shaped dark corner wall** in open pale ground, a plinth, an
east crate stack, sandbags, two west crates, and a single blue grid plane at the back (the side
grid is switched off so the space reads open, not boxed). Blue hugs the corner at arm's length —
the mistake the film is about — backs off, then swings wide; red never moves, because the lesson is
entirely about what blue can see from where.

- 8 camera keys: one continuous crane from high-right, drifting down and in toward the corner.
- 16 authored blue keys with per-key yaw; red fixed.
- 7 uneven beats of 5.2 / 6.5 / 5.7 / 5.2 / 6.2 / 5.6 / 4.6 s — not six equal ones.
- 24 caption fragments across 7 beats (37 text blocks once two-line wrapping is applied), held to the next phrase.

## Gates — all green

| gate | result |
|---|---|
| `verify.py .` | **PASS**, exit 0 |
| ffprobe | 1080×1920 · 30 fps · 1170 frames · 39.000000 s · 38,255,360 B · h264 + aac |
| `numeric_check.py` | 1170/1170 decoded, no black, no blank, min luma 0.6221, no duplicates, max diff 0.02293 |
| `still_gates.py` | 7/7 — no dark, no blank, captions 12,918–28,420 px, blue 557k–743k, red 7.5k–11.6k, orange LOS 2,084–3,258 px |
| `raea check` | **0 findings** (−14.0 LUFS / −1.5 dBTP, no clipping, no dropout, no frozen hold, no flashing, 37/37 text blocks fit, no safe-area hit) |
| `novelty.py` vs 009 | wall 0.00 · cover 0.03 · camera 0.419 · blocking 0.200 → **PASS** |
| `novelty.py` vs 007 | wall 0.00 · cover 0.04 · camera 0.419 · blocking 0.150 → **PASS** |

Eye check (`/tmp/side_by_side.png`, 011 @12 s & @30 s beside 009 @12 s & @30 s): **two different
places.** 011 is an open yard with one isolated L-corner and a lone crate stack, horizon visible,
camera high and wide. 009 is a packed corner room: tan crate walls, a long low ridge crossing the
frame, no horizon. Different silhouette, cover density, camera height and actor placement. No set
or blocking revision was required.

## The one limitation, stated plainly

raea 0.1.14 freezes a glTF's `nodes` poses after the first frame of a sequence, so an animated
leg chain renders frame 0 forever and then fails the frame-pure check. Reproduced in a minimal
90-frame test (STAND → CROUCH → KNEEL: 5,188 differing pixels). Worked around by authoring a
single standing pose for the whole film with position and yaw still animated per key; the `legs`
field survives in `scene.json` so the film can be re-timed once raea is fixed.
