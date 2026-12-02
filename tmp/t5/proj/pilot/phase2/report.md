# Phase 2 — renderer: blender (t5)

Branch `agentcraft/juniper/t5-phase-2-add-renderer` (continues Wren's t5 branch,
rebased by merge onto local `main` at `cd243bd`). Verified on a fresh copy of
project `008-blue-soldier-hunts` inside the worktree (`tmp/t5/accept`), because
workers may not write to `/workspace/shorts/projects`. Only `renderer:` was
switched from `raea` to `blender`; every other project file is unchanged.

## Exact commands

```
mkdir -p tmp/t5/accept
cp /workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/project.yaml tmp/t5/accept/project.yaml
sed -i 's/^renderer: raea/renderer: blender/' tmp/t5/accept/project.yaml
printf '// sentinel do not touch\n' > tmp/t5/accept/scene/EDIT.tsx
touch -d '2026-11-01 12:00:00' tmp/t5/accept/scene/EDIT.tsx

/workspace/venv/bin/python shorts/scripts/compile.py --project tmp/t5/accept
/workspace/venv/bin/python shorts/scripts/frames.py --project tmp/t5/accept --stills
```

### compile (exit 0)

```
STEP ok compile blender job 14 scenes 720x1280 -> .../tmp/t5/accept/scene/blender.json
STEP ok compile 14 scenes 55960d0acc350594 720x1280 hd
```

### stills (exit 0)

```
STEP ok stills 14 .../tmp/t5/accept/frames/stills 720x1280
real 0m20.5s
```

## Stills gate

- Count: **14 / 14 scenes**, `00_c01.png` … `13_c14.png`.
- Size: every PNG is **720x1280** (`PIL.Image.size == {(720, 1280)}`).
- Total 13,579,444 bytes (0.8–1.0 MB each), non-blank pixel extrema.
- `frames/stills/stills.json`:
  `{"renderer": "blender", "lookHash": "55960d0acc350594", "count": 14, "size": [720, 1280]}`
- The generated PNGs are mirrored byte-identically to `preview/stills` (14 files).
- **No reference frame copied**: md5 of all 14 generated stills vs the 16 files in
  `/workspace/shorts/ref/fs-ytP2dzZs/stills` → intersection is empty. The Blender
  script only builds geometry and imports the generated soldier GLB; it never
  opens `ref/`.

## EDIT.tsx proof (blender mode never writes it)

Sentinel created and back-dated before the run:

```
2026-11-01 12:00:00 -0600  25 bytes  scene/EDIT.tsx   "// sentinel do not touch"
```

After `frames.py --stills`:

```
2026-11-01 12:00:00 -0600  25 bytes  scene/EDIT.tsx   "// sentinel do not touch"
```

Same mtime, same bytes. `scene/` contains only `EDIT.tsx`, `blender.json`,
`spec.json`. A second tiny project (`tmp/t5/bl-smoke`, 1 scene) confirms the
frame path also leaves `scene/EDIT.tsx` absent.

## raea default unchanged

- `selftest.py`: `STEP ok selftest 97 checks`, exit 0.
- raea smoke on `tmp/t5/raea-check` (copy of `900-t2-raea` `project.yaml`, **no
  `renderer:` key** → default raea):
  - compile: `STEP ok compile 8 scenes e980459af8cc5751 720x1280 hd`
  - `frames.py --stills`: `STEP ok stills 8`, exit 0
  - raea wrote `scene/EDIT.tsx` (mtime updated by the run) and 8 stills; the
    blender branch was never entered.
  - `look.json` has no `v2` key, exactly as before the refactor (the `v2` flag
    is still only set for an explicit `renderer: raea|blender`).

## Extra: blender full-frame path (used by t8)

`tmp/t5/bl-smoke` (1 scene, 0–1 s, `renderer: blender`) →
`STEP ok frames 30 png blender 720x1280 30fps`, exit 0, `frames.json` count 30.

## Files changed (revertable refactor)

- `shorts/scripts/compile.py` — accept `renderer: raea|blender` (raea default,
  unknown names die); blender emits `scene/blender.json` with format, look,
  actors, set, rig and per-scene camera/actor_states/ref times; `spec.json`
  carries `renderer`; stale `blender.json` removed in raea mode; `v2` flag still
  only for an explicitly declared `renderer`.
- `shorts/scripts/frames.py` — `project_renderer()` reads top-level
  `renderer:` from `project.yaml`; blender dispatches to `blender_render.main`
  before any EDIT.tsx write; raea branch untouched.
- `shorts/scripts/blender_render.py` (new) — one headless Blender process builds
  the generated bunker set, places actors (imports soldier GLB when present,
  primitives otherwise), renders one still per scene at project resolution or
  `frames/f_%05d.png`; never touches EDIT.tsx or reference media.
- `shorts/scripts/clauses.py` — propagate `ref_bounds` → clause `ref_t0/ref_t1`
  (kept from main's ref-timeline support; needed for the 40.4 s timeline).
- `shorts/shorts.yaml` — `reference` runtime and `soldier` actor nouns
  (already on main; kept).

Rollback: revert `compile.py` and `frames.py`, delete `blender_render.py`.
raea remains the default and passes selftest + smoke.
