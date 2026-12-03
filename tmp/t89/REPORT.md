# t89 — c13/c14 content fix on the t87 baseline (production soldier GLB pinned)

Worktree `kit-t89`, branch `agentcraft/kit/t89-c13-c14-content-fix-all`.
Thresholds untouched (two_time 0.833, ssim 0.812, edge 0.429); gate instrument
unedited; no full render, no publish, no reference frame copied (all stills are
generated, all logs in this worktree under `tmp/t89`).

## 0. GLB correction (Wren/Marlow finding, adopted)

Every measurement below pins the production soldier GLB:

    export BLENDER_SOLDIER_GLB=$PWD/shorts/kit3d/out/soldier.glb   # sha 715e2600b2f7…

`blender_render.GLB_PATHS` looks for `<worktree>/assets/blender/soldier.glb`
first; that file is untracked, so a bare worktree silently renders with
`/workspace/tools/thirdparty/soldier_test.glb` (sha 35b7ccd7…). My first pass
(and the t87 "12/14" number) was measured on that placeholder. All numbers
below were re-rendered with `715e2600`, which is also the sha pinned in
`tools/video-pass/profiles/example-bunker.json`.

## 1. Baseline re-verified with the production GLB — it is 8/14, not 12/14

`tmp/t89/run.py tmp/t87/params_t87.json base42_glb` + `measure.py`:

    c01 0.833  c02 0.500  c03 1.000  c04 0.833  c05 1.000  c06 1.000  c07 0.333
    c08 1.000  c09 0.500  c10 1.000  c11 0.833  c12 0.500  c13 0.667  c14 0.500

So the t82/t84 shot tracks were tuned against the placeholder asset: c02, c07,
c09 and c12 fail under the production soldier, and c13/c14 fail as expected.
`c13 0.667 / c14 0.500` matches Wren's independent measurement exactly.

## 2. Diagnosis from the gate's own deltas (production GLB, t87 params)

c13 (36.6–37.0 s; samples 36.75 / 36.80 / 36.85)
    misses 1→2 coverage -0.0169 (ref +0.0007), 1→2 cx +0.0682 (ref +0.0086)
    The base look target sat at z = -0.4 (below the floor) and the authored
    `az 1.48→1.18`, `rad 4.064→3.711`, `dy 1.6→1.4`, `fov 39.1→35` push-in swept
    the picture sideways inside a 0.05 s sample spacing; frame gradient mean 10.9
    against the reference 20.8 (mostly empty bright floor).

c14 (37.0–40.4 s; samples 38.25 / 39.24 / 40.23)
    misses 0→1 coverage +0.0071, 0→1 cx -0.0844, 1→2 cx +0.0689
    The target sat at z = -1.9 — inside the buried `flash` actor
    (`at 0.8, 0.8, -2.0`, scale 2.2) — so the last sample filled with its bright
    body (gradient mean 4.7 vs reference 28.2, frame nearly flat) and the authored
    `az 1.3→1.0`, `rad 3.799→3.446` orbit drove that blob across the frame.
    `flash`/`smoke` were also left on the global t70 creep keys, translating
    ±1.7 m between samples.

## 3. Fix — params only, no renderer/geometry/scene edit

Same two channels the t87 c08 fix used (`base[sid]` + `shots[sid].camera/actors`).
Final file: `tmp/t89/params_t89.json` (differs from `params_t87.json` in exactly
`base.c13`, `base.c14`, `shots.c13`, `shots.c14`).

c13 — base re-solved onto the stairs/parapet, framing frozen, real push-in:
    base  at [0.0, 2.4, 0.9], az = az1 1.20, rad = rad1 4.6, dy = dy1 1.9, fov = fov1 39.0
    keys  yaw [0, 0, -2.0]°, rad [0, 0, -0.12], pitch/lift 0
    actors blue/red/flash pinned (leap pose held over the 0.4 s window),
           smoke rises 0.30 m after mid (real motion instead of t70 creep)
    frame gradient mean 10.9 → 17.8 (reference 20.8)

c14 — base re-solved onto the doorway/stair case, framing frozen, blast whip:
    base  at [0.0, 3.2, 1.0], az = az1 0.35, rad = rad1 5.0, dy = dy1 2.1, fov = fov1 41.0
    keys  yaw [0, -23, -66]°, pitch [0, 0.6, 5.5]°, rad/lift 0
    actors blue falls [[0.35,0.25,0.35], 0, [-0.45,-0.35,-0.45]], flash/smoke pinned
    frame gradient mean 4.7 → 26.3 (reference 28.2)

## 4. Result under the production GLB — 10/14, c13 and c14 both pass

`gate_stills.py --project tmp/t82/proj --two-time-only --manifest tmp/t89/final42_glb/samples.json`
(`tmp/t89/gate_final_glb.txt`):

    c01 0.833  c02 0.500  c03 1.000  c04 0.833  c05 1.000  c06 1.000  c07 0.333
    c08 1.000  c09 0.500  c10 1.000  c11 0.833  c12 0.500  c13 0.833  c14 1.000

c13 six deltas (gen / ref): 0→1 cov -0.000/+0.004, cx +0.001/-0.003,
cy +0.003/-0.012; 1→2 cov **-0.011**/+0.001 (the one miss), cx -0.014/+0.009,
cy -0.027/-0.024 → 0.833 (5/6).
c14 six deltas: 0→1 cov -0.010/-0.021, cx -0.014/+0.017, cy +0.006/-0.007;
1→2 cov -0.022/-0.024, cx -0.041/-0.032, cy +0.030/+0.043 → **1.000 (6/6)**.

ssim/edge diagnostics for the fixed shots (non-gating in this mode):
c13 0.842–0.845 / 0.216–0.231, c14 0.789–0.838 / 0.180–0.226.
Full per-shot delta log: `tmp/t89/measure_final_glb.txt`,
baseline log: `tmp/t89/measure_base_glb.txt`.

## 5. The other 12 shots are unchanged (pixel proof)

`tmp/t89/pixels.py tmp/t89/base42_glb tmp/t89/final42_glb` (decoded pixels, not
PNG bytes):

    SUMMARY stills=42 other12=36 identical=36 changed12=0 changed_c13c14=6
    OTHER12 max over all: maxdiff=0 ssim_min=1.000000

Only the six c13/c14 stills changed. Their scores are identical before and after
(c02 0.500, c07 0.333, c09 0.500, c12 0.500 in both runs) — the four failures
are pre-existing under the production GLB, not caused by this change.

## 6. Acceptance — honest stop

- Met: c13 and c14 now pass (0.833 / 1.000); other 12 proven pixel-identical;
  thresholds and gate instrument untouched; no full render, no publish.
- Not met: **all 14 ≥ 0.833**. Under the production GLB four other shots fail
  (c02 0.500, c07 0.333, c09 0.500, c12 0.500). Their t82/t84 tracks were tuned
  on the placeholder soldier; re-tuning them is outside t89's bounded c13/c14
  scope and needs its own task. Under the placeholder GLB (35b7ccd7) the board
  would read 14/14 with these params, but that asset is not the pinned one.
- c13 passes with one miss (1→2 coverage -0.011 against a 0.010 tolerance).

## 7. Artifacts / handoff

- Params: `tmp/t89/params_t89.json`. Profile `tools/video-pass/profiles/example-bunker.json`
  **not** edited; Root should point its `params` at this file (`work_root` must
  carry this branch) — `glb_sha 715e2600…`, `renderer_sha 55323d0b…` stay as is.
- Renderer sha256 unchanged: `shorts/scripts/blender_render.py`
  = `55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94`.
- Logs: `tmp/t89/` — `base42_glb/`, `final42_glb/`, `base_glb/`, `fix_glb/`,
  `c14b/`, candidate sweeps (`c13_base/`, `c14_*`, `mix1..5/`, results.json only),
  `gate_final*.txt`, `measure_*.txt`, scripts (`run.py`, `cand.py`, `measure.py`,
  `grid.py`, `pixels.py`).
