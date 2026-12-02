# t36 (corrected scope) — one-shot 2.15 s still

**Status: one render made; class sums PASS, t40 picture gate FAIL → acceptance not
met. Stopped there (no second render without Root).**

## Exact command that produced the still

```
T36_PULLBACK=3.0 blender -b --factory-startup --python shorts/kit3d/short2p15.py -- \
    --still shorts/kit3d/out/t36/still_2p15.png
```

`sha256 980657d843a08d9f2c4b2013fcb10c55fec6b3ac2aaf2135a2dbbcb8c5849c7c
shorts/kit3d/out/t36/still_2p15.png` (720×1280, EEVEE, 64 samples).

## Camera and framing

Camera orientation/focal are the merged solve, used verbatim; only the
reconstruction location is pulled back along the solved forward axis by 3.0 m
and the set is scaled 1.5586 about the ground point the axis meets:

| item | value |
|---|---|
| focal | 921.718 px (25.9233 mm on 36 mm, 69.55° vertical) |
| pitch / yaw / roll | −42.096° / 59.394° / −0.037° |
| VP fit rms | shallow 1.235 px, steep 1.758 px |
| camera location | (−1.916, −1.133, 5.611) |
| pullback / set scale | 3.0 m / 1.5586 |
| blue lattice band | covers y 0–~0.19; blue-pixel centroid **y = 0.136** (target ≈0.14) |
| cyan lattice lines centroid | (0.429, 0.078) |

The y=22, z −2…44 sky wall (blue wall + cyan wireframe) plus the horizontal
lattice floor (y 6.5…22) fill the top band; both horizontal families still
vanish on the solved horizon.

### Yaw family anchor

Tread edges run along world +X and project to the shallow vanishing point
(1095.5, −192.1); the run along +Y projects to the steep point (−1739.2, −194.5).
Relabelling the families would put the tread edges at u = −1739, contradicting
the reference, so the +X labelling is anchored before the render.

## Class sums — layout.py run on the render, same min_share as the reference

`layout.decode(render)` with the default `min_share = 0.0025` (same call used for
the reference frame), class sums only, no region-count diff:

| class | render | ground truth | diff |
|---|---|---|---|
| tan | 0.47191 | 0.45975 | +0.01216 |
| white | 0.15821 | 0.15481 | +0.00340 |
| grey | 0.11627 | 0.10904 | +0.00723 |
| blue | 0.13950 | 0.13740 | +0.00210 |
| dark | 0.10721 | 0.10940 | −0.00219 |
| cobalt | 0.00588 | 0.01726 | −0.01138 |

All six class sums are within ±0.012 of ground truth. (Cobalt is under-read by
the palette mask: the actor's shadowed blue is classified nearer grey/blue than
the saturated cobalt reference patch, so the decoder sees 0.0059 rather than the
0.0173 share; his visible silhouette still spans the reference rows.)

## Soldier treatment (actor only; concrete stays faceted)

- smooth shading on every polygon of the imported GLB
- level-1 Catmull–Clark subdivision surface (levels 1, render 1)
- bevel modifier limited by edge bevel weights (`bevel_weight_edge = 1` on all
  edges, width 0.012, 2 segments)
- set blocks keep flat shading and only their existing small bevel modifiers —
  the concrete stays faceted
- placed crouched, back to camera, on the stair head

## t40 picture gate on this file

`shorts/scripts/picture_gate.py --still <still> --ref-video <ref> --time 2.15`

| metric | value | threshold | verdict |
|---|---|---|---|
| ssim | **0.767** | 0.812 | **fail** |
| edge | **0.249** | 0.429 | **fail** |
| two_time | n/a for one still | 0.833 | not applicable |

Report: `shorts/kit3d/out/t36/picture_gate.json`.

## Eye verdict next to the reference

What matches (checked on the side-by-side and the coarse colour map): the blue
cyan-lattice band owns the top of the frame; the khaki tan wall carries the
middle band on the right; the white stair run and landing sit in the centre with
the crouched blue soldier back-to-camera on it; the dark alcove with grey
shelving is on the left; the bottom band splits tan left / grey right; the
perspective of the wall and tread edges follows the solved grid. The six class
sums are all within 0.012, which is what the eye sees as the same massing.

What does not match, and why the gate fails: the render is a clean block set, so
its local gradient structure (edged detail, speckle, tread/grid texture) does
not line up with the reference's dense drawn detail — SSIM 0.767 and edge 0.249
fall below the calibrated picture-gate bar (0.812 / 0.429). The white stair mass
is also brighter and flatter than the reference's tread band, and the actor
reads darker than the reference cobalt.

**Eye verdict on mass/placement/palette: pass. Eye verdict on picture-gate
acceptance: fail.** Acceptance requires both, so t36 is not accepted on this
file.

Context only (not used to iterate): compare_stills score 0.540 (place 0.482,
shape 0.376, amount 0.981).

## Accepted-model statement (verbatim)

"ACCEPTED AS-IS at this pose/distance: the crouched back-to-camera pose
MITIGATES the exposed hands by framing, it does NOT fix the model; mesh work is
DEFERRED, not resolved."

## Artefacts

- `shorts/kit3d/out/t36/still_2p15.png` — the one still (sha256 above)
- `shorts/kit3d/out/t36/still_2p15.json` — camera, pullback, yaw anchor, actor box
- `shorts/kit3d/out/t36/class_sums.json` — class sums render vs ground truth
- `shorts/kit3d/out/t36/picture_gate.json` — t40 gate result
- `shorts/kit3d/out/t36/compare_score.json` — compare_stills (context only)
- `shorts/kit3d/out/t36/side_by_side_2p15.jpg` — reference | render
- `shorts/kit3d/short2p15.py` — scene builder (no traced geometry)

Inputs were re-verified before building: `pilot/phase1/check_port.py` PASS
(all sha256/bytes match the manifest; `bunker.py` 8841 B, never 6597 B;
`soldier.glb` 2,804,072 B / 2846a842…c0c52). No reference frame in
preview/stills; no board scoring; no region-count diff.
