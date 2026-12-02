# t54 — soldier fix: delete exposed base-mesh arm/hand geometry

Owner worktree: `/root/.agentcraft/goose/worktrees/workspace/wren-t54`
Branch: `agentcraft/wren/t54-soldier-fix-delete`
`soldier.glb` and `shorts/kit3d/soldier.py` diverge across worktrees; this
worktree is the only one changed by t54.

## What changed

Only `shorts/kit3d/soldier.py`. The old "fold the base arms inside the armour"
vertex clamp is replaced by `_delete_base_arms()`, which deletes the geometry
outright:

- **arm/hand shells** — every connected piece of the mannequin that lives beyond
  `|x| > 0.17` (torso half-width) *and* reaches `|x| > 0.30`. Per side that is
  the forearm/hand cluster at `z 0.30-0.77`, `|x| up to 0.52` (2114 + 229
  vertices on each side).
- **upper-arm/shoulder vertices** — every vertex with `|x| > 0.16` and
  `z > 1.05`, i.e. exactly the set the old build clamped flat to `x = ±0.16`
  (with `y <= 0.09`) so it disappeared inside the torso. It is now deleted
  instead of folded.

Kept unchanged: torso, head, legs, all armour/helmet/backpack/rifle primitives,
materials, palette, camera and set. No armature, IK, rig, hull assertion or
mesh rebuild.

## GLB

Rebuilt in this worktree and published byte-identically at
`shorts/kit3d/out/soldier.glb` and `/workspace/assets/blender/soldier.glb`.

| | bytes | sha256 |
|---|---|---|
| old | 2,804,072 | `2846a8427aa0ef36fbf27e1135f94bfe3daa55086416e089458af09ebb8c0c52` |
| new | 1,529,552 | `715e2600b2f75e2dbdcd27c638f99afe890567ad31632b5781b3aa9b1b3e810a` |

`pilot/phase1/port_manifest.json` now records the new bytes/sha and keeps the
previous values. **t52 must merge main and record the new GLB sha256.**

## Verification (rest pose)

Method: import old and new GLB, flat-white emission, Cycles 1 sample,
transparent film, fixed cameras — 400x400 orthographic front/back/left/right/
top/three-quarter, plus a 720x1280 view along the solved 2.15 s camera
(`shorts/kit3d/out/camera_2p15.json`, `forward/right/up`, lens 25.92 mm) with the
actor at its project scale (1.418) and yaw (-1.45).

Origin / scale / height proof:

- GLB node `soldier` has no `translation`, `rotation` or `scale` -> origin
  `(0,0,0)`, identity transform, unchanged.
- height `y 0.00000 .. 1.78775` in both (feet still on the floor, head still at
  1.78775).
- depth min `-1.07` (rifle) identical in both.
- bbox x `±0.5247 -> ±0.35` and depth max `0.3436 -> 0.25` shrink **only**
  because the deleted hands were the extremum; the surviving envelope is the
  armour/rifle envelope.

Silhouette result — **added = 0 px in all 7 views**:

| view | removed px | added px |
|---|---|---|
| front | 2719 | 0 |
| back | 2719 | 0 |
| left | 576 | 0 |
| right | 577 | 0 |
| top | 1308 | 0 |
| 3/4 | 2366 | 0 |
| solved camera (720x1280) | 741 | 0 |

The removed pixels are exactly the two base hand/forearm blobs; nothing else in
the silhouette changes.

Structural proof: armour primitives (material 1 `armour_blue`, material 2
`suit_dark`) have byte-identical POSITION/NORMAL buffers and identical triangle
sets. The base primitive lost 8,688 unique vertex positions and gained 0 (the
new position set is a strict subset of the old one).

Regression test: `shorts/kit3d/test_soldier_arms.py` (no node transform, feet at
0, height 1.78775, no vertex beyond the armour envelope `|x| <= 0.36`). Green on
the new GLB (`|x|max 0.3500`), would fail the old GLB (`|x| 0.5247`).

No full render, no camera/set/palette changes.

## Acceptance restatement (needs Root confirmation)

Literal "silhouette-identical" is impossible when deleting *visible* exposed
hands: the deleted geometry is part of the silhouette. The criterion met here
instead is:

> same origin, height and scale; **0 added silhouette pixels in all 7 views**;
> the silhouette is unchanged everywhere except the deliberately deleted
> arm/hand footprint (front/back 2719 px, solved-camera view 741 px).

**Root must confirm this restatement.**

## Consequence for stills made with the old GLB

The "model accepted AS-IS at this pose/distance" statement is **void** for any
still whose SHA was produced with the old GLB. Affected:

- `/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/still_2p15.png`
  sha256 `b45ebfd4c95eb598151cd1bbcbbb1fdfeb7de3a9fdaff3c5cb0feb5edf7e914a`
  (rendered 11:45) — must be re-rendered with the new GLB, or the acceptance
  restated explicitly for it.
- `/workspace/shorts/kit3d/out/soldier.png`
  sha256 `ea52a84209d9f8bc7ac9b8ea0b49ed450147389959160f7fea49faa44dd54393`
  (old-GLB model still) — invalid.

No other PNG newer than the old GLB exists. `preview/*` and the 006/007 project
stills are raea-era (00:40) and are not derived from the Blender GLB.
