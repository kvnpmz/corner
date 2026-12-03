# t94 — Accepted full render: 1212 frames, parallel + checkpointed, parity to the 42-still gate

Worktree `kit-t94`, branch `agentcraft/kit/t94-accepted-full-render`, based on
main `9485704` (t93 `dcf4de7` + params pin).  Every artifact is inside this
worktree under `tmp/t94`.  No reference frame copied, no renderer/gate/profile
edit, no publish.

## 0. Pinned inputs (verified before every render)

| item | sha256 | bytes |
|---|---|---|
| renderer `shorts/scripts/blender_render.py` | `55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94` | — |
| production GLB `shorts/kit3d/out/soldier.glb` | `715e2600b2f75e2dbdcd27c638f99afe890567ad31632b5781b3aa9b1b3e810a` | 1,529,552 |
| params `tmp/t93/params_t93.json` | `080cc1b8456f7ea23801310b08e3159548bf63a50bea2a4ac19fc22c58b59737` | — |
| baked scene `tmp/t94/proj/scene/blender.json` | `0b22a8eed28da22445fee400c4234a64d3edf3e7593d0358b8d6a89548010e36` | — |

`BLENDER_SOLDIER_GLB` was set explicitly to the production path for every
render; `soldier_test.glb` was never reachable.  `tmp/t94/provenance.json`
records the shas, lookHash `t94-7f47066812ad7b7bf28f8cd4`, and the 42 sample
times.

The base scene is the t82/t93 accepted scene.  The base + per-shot params are
baked with the gate's own `u` anchors (`common.build(..., anchor_u=True)`), so
the frame path and the still path interpolate identically; a plain bake without
those anchors would change the picture between samples.

## 1. Render result

    python shorts/scripts/frames.py --project tmp/t94/proj     # renderer: blender
    STEP blender pool 4 workers x 2 threads
    STEP blender worker 1/4 frames f_00000.png..f_00302.png (303 frames)
    STEP blender worker 2/4 frames f_00303.png..f_00605.png (303 frames)
    STEP blender worker 3/4 frames f_00606.png..f_00908.png (303 frames)
    STEP blender worker 4/4 frames f_00909.png..f_01211.png (303 frames)
    STEP ok frames 1212 png blender 720x1280 30fps

* exact path: `/root/.agentcraft/goose/worktrees/workspace/kit-t94/tmp/t94/proj/frames`
* 1212 files `f_00000.png`..`f_01211.png`, no gaps, no extras
  (`tmp/t94/verify_frames.txt`), 720x1280, 30 fps, 40.4 s
* total bytes 1,320,053,259 (per-file 924,445..1,213,060)
* `frames.json`: `{"renderer":"blender","lookHash":"t94-7f…","count":1212,"fps":30,"size":[720,1280]}`
* `frames/render.json`: lookHash `t94-7f47066812ad7b7bf28f8cd4`, GLB sha
  `715e2600…`, bytes 1,529,552, `doneCount 1212`, `workers 4`, size/fps 720x1280/30
* 4 workers (bounded default; `BLENDER_WORKERS=4`), 2 threads each, contiguous
  disjoint chunks; deterministic `f_%05d.png` names.

## 2. Checkpoint / resume evidence

Controlled 24-frame slice of the real job, `tmp/t94/proof2`:

1. **Interruption** — started `proof.py run 24`, killed the parent and every
   Blender worker after 8 s:
   `STATUS doneCount=0 … files=1` (one complete frame on disk, checkpoint still
   lists none because its chunk had not finished).
2. **Resume** — rerun:
   `STEP blender resume 1 done, 23 to render` …, then
   `STATUS doneCount=24 … files=24` (no repaint of `f_00000.png`, no gap).
3. **Forced GLB-sha mismatch** — checkpoint `glb.sha256` overwritten with zeros:
   `CHECK resume_done=0 of 24` (all 24 invalidated), rerun prints **no** resume
   line and re-renders all 24; file `f_00000.png` mtime changed but its decoded
   pixel hash is unchanged (`dfd93067…`), and the checkpoint's GLB sha was
   restored to `715e2600…`.
4. **Full-render resume** — rerunning the real render is free:
   `STEP ok frames skip 1212 (look unchanged)` /
   `STEP blender resume 1212 done, 0 to render` in 0.12 s.

## 3. Parity to the accepted 42-still gate

The accepted t93 PNGs lived in the now-removed `kit-t93` worktree; only
`tmp/t93/final42b/samples.json` (42 sidecars, 44 KB) survived.  The stills were
therefore rebuilt deterministically from the same pinned scene/params/GLB/
renderer into `tmp/t94/still42` (sample times are identical to the t93 manifest,
checked to 1e-9), and the frozen gate was run on them:

    c01 .833 c02 .833 c03 1.000 c04 .833 c05 1.000 c06 1.000 c07 .833
    c08 1.000 c09 .833 c10 1.000 c11 .833 c12 .833 c13 .833 c14 1.000
    PICTURE ok two_time track above threshold (52 ssim/edge diagnostics)
    GATE ok two-time acceptance                       (tmp/t94/gate_still42.txt)

That reproduces the t93 report exactly (14/14 at 5/6 or 6/6).  The parity run
then rendered the gate's 42 exact times through the **frame path** (scene
resolved from time, no manifest scene override) into `tmp/t94/parity` and
compared decoded pixels to the regenerated stills:

    PARITY pairs=42 exact=42   (ssim 1.000000, max_delta 0 for every sample)

| shot | start | mid | end |
|---|---|---|---|
| c01 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c02 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c03 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c04 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c05 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c06 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c07 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c08 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c09 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c10 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c11 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c12 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c13 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |
| c14 | 1.000000 / 0 | 1.000000 / 0 | 1.000000 / 0 |

(values `ssim / max_delta`; per-sample lines in `tmp/t94/parity.txt`)

**Expected difference, still vs frame path: none** when both render the same
time with the same `u` anchors — the two rows above are the same pixels.  The
full render is a 30 fps grid, so a gate time normally falls between frames:
nearest-grid comparison (`tmp/t94/nearest_frame.json`) gives median SSIM 0.9928,
range 0.9037 (c02/mid, a 0.1 s shot with a ±0.017 s offset) to 1.000000.  That
is temporal sampling of the same picture, not a path difference.

## 4. Handoff (prepared, not executed)

* manifest: `tmp/t94/manifest.json` — path, count 1212/1212, per-file bytes,
  total 1,320,053,259, sha256 spot checks (first/last/every 100th), checkpoint.
* script: `tmp/t94/handoff.sh` — `cp -a` to
  `/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/frames`, then
  verifies all 1212 names/sizes and the spot sha256 set.  **Not run** in t94.
* No reference frames copied; no publish.

## 5. Artifacts

`tmp/t94/`: `provenance.json`, `still42/`, `parity/`, `parity.txt`,
`nearest_frame.json`, `gate_still42.txt`, `proj/frames/` (render.json,
frames.json, 1212 PNGs), `manifest.json`, `handoff.sh`, `proof2/` +
`proof{2_*}*.log`, `full_render.log`, `full_resume_skip.log`,
`prepare.py`, `render_still42.py`, `parity.py`, `manifest.py`, `proof.py`.
