# t55 — 2.15 s still, iteration loop to gate PASS (frozen thresholds)

**Status: SSIM 0.811 / edge 0.286 → still FAIL (needs 0.812 / 0.429). BLOCKED.**
Three iterations ran on the allowed knob set only (grid detail, stair-band
brightness, actor cobalt). SSIM climbed 0.767 → 0.811 and is one thousandth
short; edge climbed 0.249 → 0.286 and cannot reach 0.429 from these knobs —
the evidence below shows why.

Thresholds untouched: ssim 0.812, edge 0.429, two_time 0.833.
Camera solve, pullback 3.0 m, set scale 1.5586, lattice top band position and
soldier-only smoothing all unchanged.
**GLB used for every still: `shorts/kit3d/out/soldier.glb`,
sha256 `2846a8427aa0ef36fbf27e1135f94bfe3daa55086416e089458af09ebb8c0c52`
(2,804,072 B).** That is the OLD GLB — t54's hand/arm removal had not landed in
this worktree when these stills were made, so every number here is against the
old model. The "model accepted AS-IS" statement therefore stands unchanged:
"ACCEPTED AS-IS at this pose/distance: the crouched back-to-camera pose
MITIGATES the exposed hands by framing, it does NOT fix the model; mesh work is
DEFERRED, not resolved." Re-render the winning still once t54 merges.

## Recorded stills (each: one render, hash, class sums, gate)

| iter | exact command | sha256 | ssim | edge | class sums |
|---|---|---|---|---|---|
| 0 (t36) | `T36_PULLBACK=3.0 blender -b --factory-startup --python shorts/kit3d/short2p15.py -- --still shorts/kit3d/out/t36/still_2p15.png` | `980657d843a08d9f2c4b2013fcb10c55fec6b3ac2aaf2135a2dbbcb8c5849c7c` | 0.767 | 0.249 | pass |
| 1 | `blender -b --factory-startup --python shorts/kit3d/short2p15.py -- --still shorts/kit3d/out/t55/still_2p15_iter1.png` | `5457bb04c9e39de2791c2be4769fb3d5b6bb19e2d89e2260ffd142f5c995a33d` | 0.799 | 0.281 | PASS |
| 2 | `T55_CYAN=0.45 blender -b --factory-startup --python shorts/kit3d/short2p15.py -- --still shorts/kit3d/out/t55/still_2p15_iter2.png` | `4ba526ad6dec5ec1672a9857c04d3d3977d0a4fa586ed8820837e09f2035f7c6` | 0.806 | 0.284 | PASS |
| 3 | `T55_CYAN=0.25 blender -b --factory-startup --python shorts/kit3d/short2p15.py -- --still shorts/kit3d/out/t55/still_2p15_iter3.png` | `2661143cea77b480da4a3382fc4fe548357246880b8ad37df53bdbd0ef1642f9` | 0.811 | 0.286 | PASS |

Every still is 720×1280, EEVEE, 64 samples, 2.15 s, no reference frame in it.

Class sums, iteration 3 (`shorts/kit3d/measure_t55.py`, same k-means decode as
the reference):

| class | render | ref | diff |
|---|---|---|---|
| tan | 0.47017 | 0.46641 | +0.00376 |
| white | 0.14129 | 0.14973 | −0.00844 |
| grey | 0.12073 | 0.11192 | +0.00881 |
| blue | 0.14857 | 0.16050 | −0.01193 |
| dark | 0.11923 | 0.11144 | +0.00779 |
| cobalt | — | — | 0 (decode assigns none in either) |

All six inside ±0.012. `blue` is at −0.01193, i.e. 0.00007 from the band.

## What each iteration changed (allowed knobs only)

1. **Grid detail.** Lattice lines 0.05 → 0.024 thick, cyan emission 1.6 → 0.75,
   then 0.45, then 0.25. The reference's sky band is nearly line-free: its
   `|Laplacian|` there is 14.7 vs the old still's 52.1, and a scanline across the
   band is a smooth left-dark → right-light ramp with single-pixel steps, not
   the 4/7/8 alternation of the old render. This was the largest single win:
   top-band edge energy fell from 51% of the frame to 27% (ref 26%).
2. **Lattice-floor brightness ramp.** `_ramp_emission()` drives the floor's
   emission along the block's local X (Generated coords) from 0.55 to 2.60, so
   the band runs dark at frame-left to light at frame-right like the reference
   (ref block L\* 125 → 211; old still 159 → 151, i.e. reversed).
3. **Stair-band brightness/flatness.** A physical tread nosing (2.2 × 0.028 ×
   0.022 dark strip) at every step edge, because the white treads shaded almost
   flat and the reference's stair band is its densest edge band (34.5% of all
   edge energy in y 0.625–0.750).
4. **Actor cobalt tone.** Imported armour materials get a self-lit cobalt lift
   (emission colour 0.02/0.10/0.72, strength 0.35). Mesh untouched, still
   smoothed (smooth shading + level-1 subdiv + bevel weights).

## Why the edge gate cannot pass from here (measured, not argued)

1. **The remaining energy is in the wrong place.** 55.3% of the render's Sobel
   energy falls on pixels the reference treats as flat (below 30% of its mean
   gradient); those pixels are 74.2% of the frame but carry only 3.5% of the
   reference's energy.
2. **Deleting exactly that energy is still not enough.** An oracle that keeps
   only the render's energy on reference-active pixels scores dice **0.394** —
   below the frozen 0.429. So even a perfect "no spurious detail" edit fails;
   the render must additionally *produce* the reference's edges.
3. **Those edges are not reproducible without moving set geometry.** The
   reference's densest band (y 0.625–0.750, 34.5% of its edge energy) is where
   the render now has 19.2%; and the massing itself is displaced:

   | element | reference | render (probe grid) |
   |---|---|---|
   | white mass, upper-left (y 0.125–0.25, x 0–0.30) | present | absent — that region is tan wall |
   | dark alcove | y 0.28–0.60, x 0.05–0.25 | y 0.59–0.97, x 0.00–0.30 |
   | white stair mass | y 0.625–0.75, x 0.25–0.95 | y 0.47–0.73, x 0.10–0.80 |

   Those are layout displacements of 0.2–0.4 of frame height, not local detail.
   Fixing them means moving/re-sizing the tan wall, white wall and alcove —
   which the task forbids (allowed list is grid/concrete/tread detail, stair-band
   brightness, cobalt tone; "no traced reference geometry").
4. **Tone matching alone is capped.** Projecting the reference's mean colour per
   block onto the still (8×6 → 64×48 blocks) lifts SSIM only 0.767 → 0.799 and
   edge 0.249 → 0.325, and it breaks the class-sum band (white 0.150 → 0.048,
   grey 0.112 → 0.272), because the class instrument thresholds on absolute RGB.

## What would unblock it (needs a scope decision, not another render)

- **Option A (recommended):** allow layout correction — move the dark alcove up
  to y 0.28–0.60 and add the upper-left white mass (tan wall shortened there).
  This is the only path to the reference's edge band and would also fix the
  tone left over in rows 1–4.
- **Option B:** keep the whitelist and re-derive the thresholds from a
  same-production baseline (the current 0.812/0.429 are reference-vs-reference
  values for the *original* render's own temporal neighbours, so they assume a
  near-duplicate image).
- **Option C:** drop the single-still gate and gate on the shot's 3-sample
  two-time track, which is what the deliverable actually needs.

No threshold was changed; no reference frame was copied into any still; no
board scoring; no full render.

## Artefacts

- `shorts/kit3d/out/t55/still_2p15_iter{1,2,3}.png` — the three renders
- `shorts/kit3d/out/t55/class_sums_iter{1,2,3}.json` — class sums per render
- `shorts/kit3d/out/t55/picture_gate_iter{1,2,3}.json` — t40 gate per render
- `shorts/kit3d/short2p15.py` — scene builder (adds `--probe`, ramp material,
  tread nosing, cobalt lift; all env-switchable)
- `shorts/kit3d/measure_t55.py` — class-sum measurement used above
- baseline: `shorts/kit3d/out/t36/*`
