---
name: tactical-explainer
description: Produce a vertical tactical explainer film in the 007 style — raea-native 3D, bright blue grid arena, toy soldiers, orange line-of-sight beam, dense captions, deterministic audio and gates. Use when the user wants another film in this style or a reusable one-shot production pipeline.
---

# Tactical explainer

A production system for a short vertical tactical explainer: a soldier demonstrates one tactical
idea, an enemy's orange line of sight makes the danger visible, and captions land the lesson.

**This is v2: a style card plus a studio, not a template of one film.** Every film is a new place
with new blocking. If you find yourself copying a layout from a previous film, stop.

## Read first, in this order

1. `STYLE_CARD.md` — the fixed look and the explicit "vary these freely" list.
2. `START_PROMPT.md` — the brief for making one film end to end.
3. `kit/README.md` — the rig, scene components and assets you may reuse. The kit has craft, no room.
4. `/workspace/tools/raea-dist/raea/bin/raea guide motion` — how to write the TSX.

Look at previous films' **output only** (`final.mp4`), never their source.

## Fixed vs free

- **Fixed (style):** palette hexes, blue grid wall grammar, pale ground, dark perimeter, tan crates,
  soldier read at 10–16 % of frame height, one continuous camera move at 44–47° vFOV, white captions
  on a heavy black stroke, hard sun, −14 LUFS audio, raea-native TSX only.
- **Free (authored per film):** room size and silhouette, cover arrangement, beat count and lengths,
  camera path and height, number of actors and props, words.

Details and exact values live in `STYLE_CARD.md`. Do not restate or improvise them here.

## Workflow

Make `/workspace/films/NNN-<slug>/` (next number after the last film), with `media/`, `src/`,
`edit.tsx`, `film.json` and `scene.json`. Write `PLAN.md` first: lesson, place, blocking, beats,
camera move, words.

```bash
# Audio: speaks each line, ASR-checks it (>= 0.92), mixes at the beat, room tone, -14 LUFS
python3 scripts/build_audio.py <project>

# Look gate
raea render edit.tsx --at <stills> -o stills/
python3 scripts/still_gates.py <project>        # not dark/blank, both soldiers, LOS, captions

# Workprint
raea render edit.tsx --scale 0.5 --frames <N> -o workprint/frames/

# Novelty: compares authored scene structure, not pixels
python3 scripts/novelty.py <project> --vs <previous film>

# Master and verify
raea render edit.tsx -o final.mp4 --manifest render.json
python3 scripts/verify.py <project>             # ffprobe, numeric, raea check
```

Iterate on stills until the frame reads, then the workprint, then the master. Fix at most three
named issues per gate. Change the set and blocking if the film reads as the same place — not the camera.

## Gates (all must pass)

- `scripts/build_audio.py` — voice, speech windows, `src/timing.ts`, `audio/master.wav`, 39.000 s class.
- `scripts/still_gates.py` — not dark, not blank, both soldiers present, line of sight, captions.
- `scripts/novelty.py` — new room silhouette and blocking versus the previous film.
- `scripts/verify.py` — ffprobe duration/size/frames, numeric checks, `raea check` 0 findings.
- Human eye check: two frames from this film beside two from the previous one read as two places.

## Legacy v1 (archived — do not use for new films)

007 and 008 were built on engine v1 and must stay reproducible. Its scripts and docs are preserved
under `archive/engine-v1/`:

- `archive/engine-v1/scripts/new_episode.py` — copied the template and rotated the variant.
- `archive/engine-v1/scripts/apply_episode.py` — wrote `src/episode.ts`, `SPEC.md`, `FAST_PATH.md`.
- `archive/engine-v1/scripts/preflight.py` — six-line / 80–95-word / 4–6-fragment rules.
- `archive/engine-v1/scripts/render_stage.py` — stills / workprint / master, hard-coded to 1170 frames.
- `archive/engine-v1/docs/` — v1 `SPEC_TEMPLATE.md` and `FAST_PATH_TEMPLATE.md`.

The v1 workflow froze the room, choreography, camera and beat count. That is why it was scrapped;
see `SCRAP_AND_REBUILD.md` for the diagnosis.

## Token and time discipline

- Read `STYLE_CARD.md`, `START_PROMPT.md`, `kit/README.md`, `film.json` and `scene.json`.
  Do **not** read previous films' source, old frames, raea docs or unrelated workspace files.
- Do not search the web, inspect the SDK, write scratch TSX, or create test scenes.
- Do not use subagents. One primary session.
- Use the scripts. Do not retype ffmpeg filters or renaming loops.
- Workprint first. The bottleneck is looking and naming problems, not rendering.

## Known non-defects

`raea render` may warn that wall-mounted grid lines and the held rifle are "in the air", and that the
read-only `media/rifle.glb` has three internal doubled faces. Those are known; `raea check final.mp4`
must still report 0 findings. Treat actual flash, clipping, dropout, frozen, zfight or clips findings
as defects.
