# t100 — Recovery: regenerated 1212-frame render from the committed t94 config

Worktree `kit-t100`, branch `agentcraft/kit/t100-recovery-regenerate`, based on
main `5eeed43`.  Everything is worktree-local under `tmp/t100`; nothing was
written under `/workspace`, no frame was copied from the reference video, no
renderer/gate/profile/threshold edit, no publish.

## 0. Pinned inputs — verified before rendering (`tmp/t100/verify.py`)

| item | sha256 | bytes |
|---|---|---|
| renderer `shorts/scripts/blender_render.py` | `55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94` | — |
| production GLB `shorts/kit3d/out/soldier.glb` | `715e2600b2f75e2dbdcd27c638f99afe890567ad31632b5781b3aa9b1b3e810a` | 1,529,552 |
| params `tmp/t93/params_t93.json` | `080cc1b8456f7ea23801310b08e3159548bf63a50bea2a4ac19fc22c58b59737` | — |
| committed baked scene `tmp/t94/proj/scene/blender.json` | `0b22a8eed28da22445fee400c4234a64d3edf3e7593d0358b8d6a89548010e36` | — |
| lookHash | `t94-7f47066812ad7b7bf28f8cd4` | — |

Re-baking the committed pristine base (`tmp/t94/base_scene.json`) with the
committed params and the gate's own `u` anchors reproduces the committed baked
scene **deep-equal** (`rebake_deep_equal ok`), scene digest
`fd6e31bb…` and the same lookHash `t94-7f47066812ad7b7bf28f8cd4`.  The 42 gate
sample times equal the t94 provenance and the t93 manifest to 1e-9.
`VERIFY ok`.

## 1. Render result

`python shorts/scripts/frames.py --project tmp/t100/proj` with
`BLENDER_SOLDIER_GLB` pinned to the production GLB (`renderer: blender`,
bounded pool, `TMPDIR` inside the worktree).

    STEP ok frames 1212 png blender 720x1280 30fps

* frames: `tmp/t100/proj/frames/f_00000.png .. f_01211.png`
* count 1212/1212, naming `f_%05d.png`, no missing, no extra
* 720x1280, 30 fps (40.4 s), `frames.json` lookHash `t94-7f47066812ad7b7bf28f8cd4`
* total 1,320,053,257 B; checkpoint `frames/render.json` = lookHash + GLB sha
  `715e2600…` (1,529,552 B) + 1212 done
* workers: 4 x 2 threads for the first pass, 6 x 1 thread for the resumed pass
  (both inside the 4–6 bound)

## 2. Checkpoint / resume evidence

1. **Interruption on the real render** — the first pass was killed (SIGTERM to
   the process group) after 96 complete frames; the checkpoint still read
   `doneCount 0` because no chunk had finished.  Restarting picked up the
   on-disk complete frames (file existence is authoritative), reaching
   `before=193` and then printing
   `STEP blender resume 193 done, 1019 to render`.
2. **Mid-chunk loss** — rewriting the checkpoint `done=[]` while 24 complete
   frames exist (exactly the post-kill state) still reports
   `CHECK resume_done=24 of 24`, i.e. no repaint and no gap.
3. **GLB sha mismatch invalidation** — on a 24-frame slice with 24 files done,
   `glb.sha256` set to zeros gives `resume_done=0 of 24`; the rerun then
   re-rendered all 24, restored `715e2600…`, and the decoded pixels were
   unchanged (`f_00000` pixel hash `da6f93f7…`).  `-`/`+` evidence in
   `proof_tamper.txt`, `proof_check_tampered.txt`, `proof2_tampered_rerun.log`.
4. **Finished render re-run is free** —
   `STEP ok frames skip 1212 (look unchanged)` /
   `STEP blender resume 1212 done, 0 to render` (no repaint).

## 3. Parity to the regenerated accepted 42 stills

The accepted stills were regenerated deterministically (same pinned
scene/params/GLB/renderer, `tmp/t100/render_still42.py`, 42/42 PNGs) and the
frozen gate reproduced the t93/t94 result exactly
(`tmp/t100/gate_still42.txt`):

    c01 .833 c02 .833 c03 1.000 c04 .833 c05 1.000 c06 1.000 c07 .833
    c08 1.000 c09 .833 c10 1.000 c11 .833 c12 .833 c13 .833 c14 1.000
    PICTURE ok two_time track above threshold (52 ssim/edge diagnostics)
    GATE ok two-time acceptance

The frame path then rendered the gate's 42 exact times (scene resolved from
time, no manifest override) and was compared pixel-for-pixel to those stills:

    PARITY pairs=42 exact=42   (ssim 1.000000, max_delta 0 for all 42)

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

(values `ssim / max_delta`; per-sample detail in `tmp/t100/parity/pairs.json`.)

**Against the t94 full render:** every PNG size matches the committed
`tmp/t94/manifest.json` except `f_00803.png` (1,102,250 vs 1,102,252 B; total
1,320,053,257 vs 1,320,053,259).  File-byte sha256 differ because Blender
embeds `tEXt Date`/`RenderTime` chunks in each PNG; the decoded picture is the
same — `f_00000` decoded pixel hash is `dfd93067aba687e1…`, the exact value
quoted in the t94 commit.  Decoded pixel shas for the 15 spot frames are in the
manifest.

## 4. Handoff (worktree-local; prepared, not executed)

* `tmp/t100/manifest.json` — path, count 1212/1212, per-file bytes, total
  1,320,053,257 B, sha256 spot checks (first/last/every 100th) plus decoded
  `pixel_sha256`, canvas checks, `frames.json`, checkpoint, pinned shas.
* `tmp/t100/handoff.sh` — `cp -a` to
  `/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/frames`, then
  verifies all 1212 names, per-file sizes and the spot sha256 set. **Not run**
  in t100 (no publish, nothing written under `/workspace`).
* No reference frame copied; `tmp/` PNGs are gitignored so no binary is
  committed.

## 5. Artifacts

`tmp/t100/`: `verify.py`, `provenance_t94.json`, `render_still42.py` +
`still42/` (42 PNGs + samples), `parity.py` + `parity/` (42 PNGs + pairs),
`gate_still42.txt`, `proof.py` + `proof_run/`, `proof2_tampered_rerun.log`,
`proof_tamper.txt`, `proof_check_tampered.txt`, `proof_resume_from_files.txt`,
`full_resume_w6.log`, `full_resume_skip.log`, `manifest.py` + `manifest.json` +
`manifest.txt`, `handoff.sh`, `proj/` (committed t94 scene + frames/render.json,
frames.json, 1212 PNGs).
