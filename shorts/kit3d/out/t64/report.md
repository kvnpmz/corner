# t64 — Option C: the shot's start/mid/end track as the deliverable gate

Scope: Root-approved Option C. The deliverable gate is the shot's three-sample
track (SSIM + edge per sample, two-time consistency) evaluated on the NEW GLB.
Single-still numbers stay in the report as diagnostics only. No threshold was
changed; no reference frame was copied into any still; no full render.

**Result: `two_time` FAIL — best honest score 4/6 (0.667, bar 0.833).**
The single-still edge bar is also not met and is stated below as NOT met.
The cause is measured, not argued: the instrument's reference track for shot 1
is not picture motion — see §3.

## 0. Hashes recorded for this run

| artefact | value |
|---|---|
| merge head | `6e39d1c` (main `477edd0` + this worktree's t58 layout correction) |
| soldier GLB | `shorts/kit3d/out/soldier.glb`, **1,529,552 B**, sha256 `715e2600b2f75e2dbdcd27c638f99afe890567ad31632b5781b3aa9b1b3e810a` (t54 fixed model) |
| parallel renderer | `shorts/scripts/blender_render.py`, sha256 `39d57f15a5929164e7a84692f57f6686570e290cbcccf0dbb90b8c85225fd090` (t61) |

Every still below reports `glb_sha256` in its own `.json`; the renderer prints
the GLB path, size and sha before the first render.

## 1. What changed in the renderer (camera move, nothing else)

`shorts/kit3d/short2p15.py` gained `--samples tag=time,... --outdir DIR` and
`move_camera()`: shot 1 is described as "camera slowly pulls back/orbits", so
the solved camera is the **mid** sample and the start/end samples move the
camera (orbit about the vertical axis through the set anchor + dolly + lift,
rates per second). The actor is solved once against the mid camera, so the move
is a camera move, not a re-framing of the actor. Rates are env-switchable; all
zero reproduces the solved still bit-for-bit.

Layout correction, camera solve, pullback 3.0 m, set scale 1.5586, soldier
smoothing, lattice band, class-sum tolerance ±0.012 and "no traced reference
geometry" are all unchanged.

## 2. The two track iterations (one command each, three stills each)

```
blender -b --factory-startup --python shorts/kit3d/short2p15.py -- \
    --samples start=0.05,mid=2.15,end=4.25 --outdir shorts/kit3d/out/t64/track
T64_ORBIT_DEG_S=3.0 T64_DOLLY_S=-0.05 T64_LIFT_M_S=0.06 \
blender -b --factory-startup --python shorts/kit3d/short2p15.py -- \
    --samples start=0.05,mid=2.15,end=4.25 --outdir shorts/kit3d/out/t64/track2
```

| iter | move (rates; total at the ends) | still | sha256 | ssim | edge |
|---|---|---|---|---|---|
| 1 | orbit 1.0 °/s, dolly −2 %/s, lift 0.02 m/s → ±2.1°, ±4.5 %, ±0.04 m | `track/start.png` (t 0.05) | `e32aeacc…c5e3` | 0.777 | 0.277 |
| 1 | | `track/mid.png` (t 2.15) | `b741f92a…e62e` | 0.809 | 0.270 |
| 1 | | `track/end.png` (t 4.25) | `31e82f46…41fb` | 0.821 | 0.175 |
| 2 | orbit 3.0 °/s, dolly −5 %/s, lift 0.06 m/s → ±6.3°, ±10.5 %, ±0.13 m | `track2/start.png` | `54220c51…e910` | 0.783 | 0.257 |
| 2 | | `track2/mid.png` | `9eee7964…9240` | 0.809 | 0.270 |
| 2 | | `track2/end.png` | `cde53925…022` | 0.804 | 0.177 |

The two `mid.png` files are pixel-identical (mean |Δ| = 0.000); the hashes differ
only in PNG metadata. Full hashes and per-sample detail are in
`track_gate_iter1.json` / `track_gate_iter2.json`.

Gate, t40 instrument unchanged (`shorts/kit3d/t64_track_gate.py` wraps
`picture_gate.evaluate`):

```
c01/start ssim=0.783 edge=0.257   c01/mid ssim=0.809 edge=0.270
c01/end   ssim=0.804 edge=0.177   c01/two_time score=0.667 (4/6)   [iter 2]
```

iter 2's six direction checks (gen / ref):

| interval | coverage | cx | cy |
|---|---|---|---|
| 0→1 | +0.030 / −0.055 ✗ | +0.014 / −0.052 ✗ | +0.021 / +0.029 ✓ |
| 1→2 | +0.032 / +0.014 ✓ | −0.001 / +0.014 ✓ | +0.028 / +0.105 ✓ |

iter 1 scored 2/6 (0.333) with weaker deltas. Neither reaches 5/6.

## 3. Why the track cannot pass (measured)

`shorts/kit3d/t64_ref_track.py` decomposes the reference track the gate uses
(`shorts/kit3d/out/t64/ref_track.json`). Three separate confounds:

1. **The end sample is inside the shot's whip transition.** Shot 1 runs to 4.3 s
   with a 0.1 s whip (beats: element out 4.2, mid-transition 4.267). The gate's
   end sample is t1 − 0.05 = **4.25 s**, i.e. inside it. Measured on the
   reference: Laplacian variance 706 → 348 and |gx|/|gy| 0.85 → 0.99 between
   4.10 and 4.25 — directional blur, not picture. That blur moves the reference
   `cy` by **+0.105** in 1→2. No still render can produce a transition frame,
   and it should not: the shot's picture ends at ~4.1 s.
2. **Two of the three reference samples carry burned-in subtitles** (t 0.05
   "Everyone goes down", t 4.10 "why they DIE"). Masking those overlay boxes
   with a constant moves the reference `cy` by **−0.089** (0.409 → 0.320) and
   **−0.086** (0.468 → 0.382). Our renders carry no text (subtitles are added
   at publish), so the gate is asking a clean picture to reproduce the
   reference's text timing.
3. **Even the clean picture track is not block-primitive motion.** With text
   masked and the end sample at 4.10 (shot interior), the reference deltas are
   coverage −0.069/−0.055, cx −0.057/+0.042, cy +0.118/−0.056. The reference
   loses half its edge coverage over the shot (0.250 → 0.125) as photographic
   detail washes out under the pull-back; the block kit's geometric edges stay
   crisp at every scale, so ours moves the other way (+0.030/+0.032 in iter 2;
   closer camera = *more* coverage, measured 0.196 / 0.226 / 0.257 for
   k = 1.105 / 1.00 / 0.895). The reference `cy` swing (+0.118) would need
   ~1 m of lift or ~10° of pitch in 2 s, and `cx` reverses direction mid-shot —
   neither is "slowly pulls back/orbits", they are content/overlay effects.

A monotone camera move can therefore honour at most one of coverage's two
opposite reference signs; matching the rest would require fitting the orbit to
subtitle timing and to the whip. Not done: that is scoring against an
instrument artefact, not shot matching.

## 4. Single-still diagnostics (explicitly NOT met)

The single-still evidence re-rendered on the new GLB is `track/mid.png`
(t 2.15, sha256 `b741f92a…e62e`, same still as t58's accepted iteration):

| metric | value | bar | verdict |
|---|---|---|---|
| ssim | 0.809 | 0.812 | not met (0.003 short) |
| edge | 0.270 | **0.429** | **NOT MET** |
| two_time | n/a for one still | 0.833 | n/a |

**The single-still edge bar (0.429) was NOT met.** Peak raw edge dice for this
kit is **0.276** (t58 iter2, old GLB; new GLB 0.270–0.277), and even an oracle
that keeps only render energy landing on reference-active pixels is capped at
**0.289** with perfect stair-band warping. Cause, measured in t58: 50.4 % of the
render's Sobel energy falls on pixels the reference treats as flat, and the
reference's stair band (34.5 % of its edge energy) is photographic texture a
block primitive cannot carry without reference-driven detail, which is
forbidden. No threshold was lowered and this is not claimed as a pass.

Class sums, re-measured on the same new-GLB still with the frozen ±0.012 band:

| class | render | ref | diff | band |
|---|---|---|---|---|
| tan | 0.4859 | 0.4664 | +0.0195 | FAIL |
| white | 0.0973 | 0.1497 | −0.0525 | FAIL |
| grey | 0.1712 | 0.1119 | +0.0593 | FAIL |
| blue | 0.1449 | 0.1605 | −0.0156 | FAIL |
| dark | 0.1007 | 0.1114 | −0.0107 | pass |
| cobalt | 0.0000 | 0.0000 | 0.0000 | pass |

Control: the same instrument on t58's `still_2p15_iter2.png` reproduces its
recorded numbers exactly (tan −0.0271, white +0.0248, grey +0.0140, blue
−0.0140), so the instrument is deterministic. The new-GLB shift is a decode
re-partition, not geometry: comparing `classify()` maps of the two stills,
**14.4 % of pixels change label** (whole-frame, incl. rows 0.1/0.2/0.6), because
the narrower t54 silhouette moves the k-means centroids. The class-sum band is
therefore not a stable cross-render gate — it is reported, not used to accept.

## 5. What is kept (unchanged by this task)

Layout correction (alcove screen y 0.281–0.594; upper-left white mass), the
t21 grid-solved camera with 3.0 m pullback, soldier smoothing, and the ±0.012
class-sum band. No traced reference geometry, no reference frame in any still,
no full render, no board scoring.

## 6. What would make the deliverable gate meaningful (needs an owner decision)

The track instrument is sound; its *reference sampling* is not, for this shot:

- sample the shot's picture, not its transition: end sample at t1 − 0.20 s (or
  the declared last clean frame), and
- mask burned-in overlay boxes when scoring a clean render, or compare against
  the reference picture plate rather than the composited frames.

Both are changes to `picture_gate.py`'s sampling/masking (Wren/t40), not to the
0.812/0.429/0.833 thresholds, so they are out of scope here and were not made.
With them, the honest question becomes the interior triple's six signs
(coverage falling, cx reversing, cy rising), which the block kit still fails on
coverage sign — the same photographic-detail gap as the edge bar.

## Artefacts

- `shorts/kit3d/out/t64/track/` , `track2/` — the two triples (+ per-still json)
- `shorts/kit3d/out/t64/track_gate_iter{1,2}.json` — gate reports
- `shorts/kit3d/out/t64/single_still_mid.json` — single-still diagnostic
- `shorts/kit3d/out/t64/class_sums_mid.json` — class sums, new GLB
- `shorts/kit3d/out/t64/ref_track.json` — reference-track decomposition
- `shorts/kit3d/t64_track_gate.py`, `shorts/kit3d/t64_ref_track.py` — the two
  drivers; `shorts/kit3d/short2p15.py` — `--samples` + `move_camera()`
