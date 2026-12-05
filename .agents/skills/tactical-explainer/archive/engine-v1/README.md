# engine-v1 (archived)

The frozen tactical-explainer engine, kept so `007-tactical-explainer` and `008-why-cover-works`
(the two films built on it) stay reproducible and readable. It is **not** the current system and
must not be copied into a new film.

The problem it embodies: it froze one film into a template — one room (`template/src/arena.ts`,
layout A/B), one six-beat story with blue's exact route (`template/src/shots.ts`), three camera
presets on a 1170-frame clock (`template/src/camera.ts`), six 6.5 s beats (`template/src/episode.ts`),
and knobs to disguise the sameness (`template/src/variant.ts`). Parameters are not variety.

Contents:

| Path | What it is |
|---|---|
| `template/src/arena.ts` | the room table (ground, grid wall, low walls, crates, sandbags) |
| `template/src/shots.ts` | the six-beat choreography, blue's route, red's aim, captions |
| `template/src/camera.ts` | camera presets A/B/C and the 1170-frame assumption |
| `template/src/episode.ts` | six-line / six-beat content contract |
| `template/src/variant.ts` | mirror / orbit / grid / omit knobs |
| `template/pose.ts` | the soldier rig (still the live craft; copied into `kit/`) |
| `template/scene.tsx` | the v1 scene components (still the live craft; `kit/` has the v2 form) |
| `template/edit.tsx` | the v1 composition (captions, tree) |
| `template/media/` | `blue-soldier.glb`, `rifle.glb`, `shot.wav` (unchanged, reused by every film) |
| `scripts/apply_episode.py` | wrote `episode.ts` / `SPEC.md` from `episode.json` |
| `scripts/preflight.py` | six-line, 80–95-word, 4–6-fragment rules |
| `scripts/new_episode.py` | copied the template and rotated the variant |
| `scripts/render_stage.py` | stills / workprint / master, hard-coded to 1170 frames |
| `scripts/encode_frames.py` | PNG frames → H.264 |
| `docs/SPEC_TEMPLATE.md` | the frozen spec |
| `docs/FAST_PATH_TEMPLATE.md` | the frozen fast path |

The films themselves (`/workspace/films/007-tactical-explainer`, `008-why-cover-works`) are untouched
and self-contained.

What replaced it: `../../STYLE_CARD.md` (the vocabulary), `../../START_PROMPT.md` (the brief),
`../../scripts/` (gates only) and `../../kit/` (rig + components + assets, no room).
