# Phase 2 — renderer: blender (t5)

Worktree: `wren-t5`, branch `agentcraft/wren/t5-phase-2-add-renderer`.
Verified on a byte-identical copy of project `008-blue-soldier-hunts`
(`tmp/t5/proj`) with only `renderer:` switched from `raea` to `blender`,
because the worktree may not write to `/workspace/shorts/projects`.

## Commands

```
cp /workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/project.yaml tmp/t5/proj/project.yaml
sed -i 's/^renderer: raea/renderer: blender/' tmp/t5/proj/project.yaml
/workspace/venv/bin/python shorts/scripts/compile.py --project tmp/t5/proj
/workspace/venv/bin/python shorts/scripts/frames.py --project tmp/t5/proj --stills
```

compile:

```
STEP ok compile blender job 14 scenes 720x1280 -> .../scene/blender.json
STEP ok compile 14 scenes 4d7d4218a9be56d9 720x1280 hd
```

stills:

```
STEP ok stills 14 .../frames/stills 720x1280
exit 0
```

## Stills gate

- Count: **14 / 14 scenes**, filenames `00_c01.png` … `13_c14.png`.
- Size: every PNG is **720x1280** (PIL `Image.size` check).
- Total: 13 MB; per-file 0.8–1.0 MB, non-empty mean pixel values.
- `frames/stills/stills.json` records `renderer: blender`, count 14, size [720,1280].
- The same generated PNGs are mirrored to `preview/stills` (md5 identical to
  `frames/stills`); no reference frame is ever read or copied. Comparison now
  scores Blender output only.

## EDIT.tsx proof (blender mode never writes it)

Before the run the test project had no `scene/EDIT.tsx` (`test -e` rc 1) and
only `scene/spec.json` + `scene/blender.json`. A sentinel was then created and
aged:

```
2026-11-01 12:00:00 -0600  scene/EDIT.tsx  25 bytes  "// sentinel do not touch"
```

After a full `frames.py --stills` run:

```
2026-11-01 12:00:00 -0600  scene/EDIT.tsx  25 bytes  "// sentinel do not touch"
```

Same mtime, same bytes: blender mode neither creates nor modifies `EDIT.tsx`.

## raea default unchanged

- `selftest.py`: `STEP ok selftest 97 checks`, exit 0.
- raea smoke on `tmp/t5/raea-smoke` (renderer omitted/raea): compile ok,
  `frames.py`: `STEP ok frames 12 png raea 720x1280 30fps`, exit 0, and
  `scene/EDIT.tsx` **was** written by the raea path.
- `look.json` is untouched by the renderer switch (no `renderer` key, same
  `lookHash`), so raea cache behaviour is unchanged.

## Files changed

- `shorts/scripts/compile.py` — validates `renderer: raea|blender`; raea stays
  default; blender emits `scene/blender.json` (format, palette-relevant look,
  actors, set, per-scene camera/actor_states/ref times); `spec.json` carries
  `renderer`; `soldier` accepted as a v2 actor kind; ref-bound timing support so
  the job is 40.4 s / 14 scenes; stale `blender.json` removed in raea mode.
- `shorts/scripts/frames.py` — dispatch to `blender_render.main(...)` before any
  EDIT.tsx write when `project.yaml` says `renderer: blender`; raea branch
  untouched.
- `shorts/scripts/blender_render.py` — new. One headless Blender process builds
  the generated bunker set (tan/white/grey/blue-grid palette, hard upper-right
  sun), places actors (imports the available soldier GLB when present, primitive
  fallback otherwise), renders one still per scene at the project resolution, or
  `frames/f_%05d.png` for a full render. Never touches EDIT.tsx or reference
  media.
- `shorts/scripts/clauses.py` — propagate scene `ref_bounds` to clause
  `ref_t0/ref_t1` (needed for the 40.4 s reference timeline).
- `shorts/shorts.yaml` — add `reference` runtime and `soldier` actor nouns
  (project 008 config support).

Rollback is the two renderer files plus `blender_render.py`; raea remains the
default and passes selftest/smoke.
