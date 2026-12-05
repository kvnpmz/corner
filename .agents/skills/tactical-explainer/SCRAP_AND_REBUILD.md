# SCRAP AND REBUILD — tactical-explainer v2

Read this before touching `/workspace/.agents/skills/tactical-explainer`.

## The diagnosis (agreed with the user)

v1 turned one good film (007) into a **template of that film**, not a **style**:

- frozen room (`arena.ts` — one layout table, crates in fixed places)
- frozen choreography (`shots.ts` — six fixed beats, blue's exact route, red's exact post)
- frozen camera (`camera.ts` — three presets, one continuous move, fixed FOV band)
- frozen timing (`episode.ts` — six 6.5 s beats, 80–95 words, 4–6 caption fragments)
- frozen staging (`variant.ts` — mirror / orbit / grid density / omitted crate)

Parameters were added to hide the sameness. They did not: 008, 009 and 010 read as the same
video with a different label. The user's words: *"this is way too deterministic… you're copying
way more than just the visual language… all the videos are going to look the same."* Correct.

The lesson: **a style is a vocabulary, not a shot list.** Colour, material, lighting, camera
language, caption treatment, actor design, audio discipline — that is the style. Set, layout,
blocking, camera path, shot structure and words are *authored per film* and must not be frozen.

## What to keep (this is the style, and the quality bar)

1. **The look**, written as a card, not as code: `STYLE_CARD.md` (to be written — see below).
2. **The actor look**: `template/src/pose.ts` (two-bone IK, leg chains, rifle placement, muzzle)
   and the Soldier/Rifle/Beam/MuzzleFlash/Lighting components lifted out of `template/src/scene.tsx`.
   These define how a toy soldier moves and reads. They do not define the film.
3. **Assets**: `template/media/` (blue-soldier.glb, rifle.glb, shot.wav).
4. **The audio pipeline**: `scripts/build_audio.py` — TTS per line, ASR verify (ratio ≥ 0.92),
   ffmpeg mix, loudnorm −14 LUFS, pink-noise room tone so `raea check` does not call the silence a
   dropout. It is content-agnostic once the line count is a parameter, not a constant of 6.
5. **The gates**: `verify.py` (ffprobe + numeric + `raea check`), `still_gates.py`,
   `numeric_check.py`, `novelty.py`. These judge output quality; they must not dictate the film.

## What to delete or archive

- `template/src/arena.ts` (the room table) — the room is authored per film.
- `template/src/shots.ts` (the choreography) — same.
- `template/src/camera.ts` (presets + the 1170-frame assumption) — the camera path is authored.
- `template/src/variant.ts` (mirror/orbit/grid/omit knobs) — gone with the above.
- `template/src/episode.ts` as a *contract* — a film is not six fixed beats.
- `scripts/apply_episode.py`, `scripts/preflight.py` (six-line / 80–95 word / 4–6 fragment rules),
  `scripts/new_episode.py`'s variant rotation.
- `SPEC_TEMPLATE.md`, `FAST_PATH_TEMPLATE.md` in their current form.

Move, do not delete, into `archive/engine-v1/` — 007 and 008 are built on it and must stay
reproducible.

## What v2 is

**A style card + a studio, not a printer.**

- `STYLE_CARD.md` — the fixed vocabulary: exact palette hexes, arena grammar (blue grid wall,
  pale ground, low dark perimeter, tan crates/sandbags), actor read (10–16 % of frame height),
  camera language (one continuous move, high three-quarter, 44–47° vFOV, no cuts), caption
  treatment (white, heavy black stroke, one phrase at a time, lower third), light (hard sun, long
  shadows), audio (−14 LUFS, one voice, room tone floor). Plus an explicit **"vary these freely"**
  list: set layout, crate arrangement, room size, number of beats (4–8), beat lengths, camera
  path and height, number of actors, props, music, effects, word count.
- `START_PROMPT.md` — a brief that tells a fresh session: read the card, plan the film for this
  topic yourself, build the scene in raea TSX, iterate on stills, prove novelty, master, verify.
  It must **not** name a room, a route, a beat count or a camera path.
- `scripts/` — only gates and the audio builder.

## The bar for "done"

A new film must pass:
- `novelty.py` against the previous film **on scene structure, not pixels**: at minimum a
  different room silhouette and a different blocking diagram. The current RMSE tripwire is too
  weak — 008 vs 007 scored 0.18 while being the same film. Consider a gate on the authored set
  data (crate positions / camera keys hashed) instead of, or in addition to, images.
- `still_gates.py` (not dark, not blank, soldiers and line of sight present, captions present).
- `verify.py` (`raea check` 0 findings, correct duration/size).
- A human eye check: *two frames from this film and the previous one, side by side, read as two
  different places.*

## Suggested order for the fresh session

1. Read this file, `STYLE_CARD.md` when it exists, and 007's `final.mp4` **only** (not its source).
2. Archive v1 as above.
3. Write `STYLE_CARD.md` by looking at 007's frames and naming what is style vs what was a choice
   of that film.
4. Rewrite `START_PROMPT.md` as a brief, never a spec.
5. Make one film end to end with the new brief. Judge it by the bar above.
