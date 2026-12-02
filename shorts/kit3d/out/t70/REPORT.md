# t70 — content iterations 1–2: real actor motion, procedural detail, keyed camera

Worktree `agentcraft/kit/t70-content-real-motion`, base `5f5cbe9` (main).
Frozen items verified before rendering and unchanged after:

| item | value |
|---|---|
| thresholds | ssim 0.812 / edge 0.429 / two_time 0.833 (5/6) |
| soldier GLB | `shorts/kit3d/out/soldier.glb`, 1,529,552 B, sha256 `715e2600b2f75e2dbdcd27c638f99afe890567ad31632b5781b3aa9b1b3e810a` |
| `shorts/scripts/blender_render.py` | `39d57f15a5929164e7a84692f57f6686570e290cbcccf0dbb90b8c85225fd090` (not modified) |

## What changed (generated content only)

`shorts/kit3d/short2p15.py`:

1. **Real actor motion** (iteration 1). Three actor keys in set coordinates
   (start 2.42 m up the stair run → solved mid 1.90 m → end 1.12 m down;
   0.95 / 0.90 / 0.60 m high), smooth-stepped and scaled by the set scale, with
   a per-sample occlusion pull-in. The mid key is the solved placement, so the
   2.15 s camera framing is unchanged. Sidecars record `soldier.offset_m`,
   `bbox_px` and `centre`.
2. **Procedural surface detail** (iteration 1, dialled down in iteration 2).
   `_weathered()`: procedural Noise → colour ramp + bump on white
   stair/landing/parapet, tan walls, grey shelves and dark alcove (ground planes
   stay matte). Generated tread geometry: joints, deterministic chip scatter
   and riser streaks on the landing/steps. No image texture is read; grain
   `T70_GRAIN` went 0.30 → **0.15** in iteration 2 because 0.30 cost ~0.02 ssim
   for ~0.05 start edge.
3. **Keyed camera offsets** (iteration 2). Start/end only; the mid sample keeps
   all offsets 0, so the cyan-grid vanishing-point solve still holds exactly at
   2.15 s. Yaw about world Z, pitch about the solved camera's right axis,
   radius about the anchor, lift. Defaults now **yaw +7° at start, yaw +12° and
   pitch −6° at end**. These are sized to reproduce the reference energy
   centroid's 0.06–0.13 movement (measured sensitivity ≈0.011 cx/deg yaw,
   ≈0.003 coverage/deg pitch).

Everything is env-switchable; `T70_GRAIN=0 T70_WEAR=0 T70_ACTOR_M=0
T70_YAW_START=0 T70_YAW_END=0 T70_PITCH_END=0` reproduces the pre-t70 still path.

## Final batch (content iteration 2, exact sidecar t)

```
blender -b --factory-startup --python shorts/kit3d/short2p15.py -- \
  --soldier shorts/kit3d/out/soldier.glb \
  --samples start=0.215,mid=2.15,end=4.085 \
  --outdir shorts/kit3d/out/t70/final
```

| tag | sidecar t | sha256 | actor offset (m) | camera move |
|---|---|---|---|---|
| start | 0.215 | `c5f6ee711d4e921b5184141e47b93acf5f654e1c2cb19f01be7934e06d16c34a` | [0, +0.52, +0.05] | yaw +7°, pitch 0 |
| mid | 2.15 | `5a308700f68926dcbee773f70d85b97456dbf8a1541f8b78b554aaea4bca805a` | [0, 0, 0] | all 0 (solved) |
| end | 4.085 | `e3955ced11e388abdabdf8d3c248d92088912a84d913cde4950135b74e93333c` | [0, −0.78, −0.30] | yaw +12°, pitch −6° |

## Gate (t67 sampling + masking, frozen thresholds)

```
/workspace/venv/bin/python shorts/kit3d/t64_track_gate.py \
  --ref-video /workspace/shorts/ref/fs-ytP2dzZs/video.mp4 \
  --sample start=shorts/kit3d/out/t70/final/start.png@0.215 \
  --sample mid=shorts/kit3d/out/t70/final/mid.png@2.15 \
  --sample end=shorts/kit3d/out/t70/final/end.png@4.085 \
  --json shorts/kit3d/out/t70/final_gate.json        # rc=1
```

| sample | ssim | edge | t68 baseline ssim / edge | iter1 ssim / edge |
|---|---|---|---|---|
| start | 0.750 | 0.313 | 0.776 / 0.277 | 0.756 / 0.329 |
| mid | 0.795 | 0.273 | 0.809 / 0.270 | 0.788 / 0.273 |
| end | 0.809 | 0.143 | 0.805 / 0.181 | 0.790 / 0.204 |

**Two-time: 1.000 (6/6) — PASS at the frozen 0.833** (baseline 0.167, iter1 0.333):

| interval | metric | generated | reference | ok |
|---|---|---|---|---|
| 0→1 | coverage | −0.0138 | −0.0719 | **yes** |
| 0→1 | cx | −0.0623 | −0.0555 | **yes** |
| 0→1 | cy | +0.0382 | +0.1313 | **yes** |
| 1→2 | coverage | −0.0388 | −0.0571 | **yes** |
| 1→2 | cx | +0.1147 | +0.0455 | **yes** |
| 1→2 | cy | −0.0243 | −0.0685 | **yes** |

## Verdict

Honest gate result: **7 misses, rc=1** (three ssim, three edge, plus nothing
on two_time). Two-time is the only sub-gate that now passes, and it passes
cleanly (6/6). SSIM is 0.017–0.062 short (end only 0.003 short), and edge is
0.14–0.31 against 0.429.

The end sample is the cost centre: buying the required coverage drop
(−0.039, only obtainable by pitching the end view off the textured stair band)
took end edge from 0.204 (iter1) to 0.143 (baseline 0.181). Start edge improved
over baseline (0.277 → 0.313) and mid is unchanged. Iteration-2 candidates with
a smaller end pan recover edge only to 0.150 and lose the cy sign, so this is
the best honest point found in two iterations.

- Two content iterations used (the allowed maximum). Stopped here.
- No full render; no `frames/f_*.png` written; no project file outside this
  worktree touched; no reference frame copied into any still.
- Tests: `test_picture_gate.py` 24/24 OK; `test_blender_motion.py`,
  `test_grid_camera.py`, `test_soldier_arms.py` STEP ok.
- Product decision needed: two_time now passes but the single-sample picture
  bars (SSIM/edge) do not, and the edge bar was already measured unreachable
  for block primitives (oracle cap 0.289); the end-edge regression is the price
  of matching the reference's coverage trend.
