# t61 — Parallel frame rendering in blender_render.py

Owner worktree: `/root/.agentcraft/goose/worktrees/workspace/wren-t61`
Branch: `agentcraft/wren/t61-parallel-frame-rendering` (based on main @ 5e7816b)

## Published script

| file | sha256 | lines |
|---|---|---|
| `shorts/scripts/blender_render.py` | `39d57f15a5929164e7a84692f57f6686570e290cbcccf0dbb90b8c85225fd090` | 755 |
| `shorts/scripts/test_blender_parallel.py` (new) | `a5449f704784629c5d92b50f313512978a2863ac2382ee727b01c1e65b37a3c9` | 169 |
| `shorts/scripts/bench_blender_parallel.py` (new) | `31c438dd2eaf3340b4df1c8dd463db4a4d49c0a46dc92dc79e01d887b81696c2` | 207 |

Baseline was t47's `df9f0d9eb1a26436228f39c51bba58ed2d8056327f0ac6612f9e6bf7096c782a`;
t47 per-frame actor interpolation (`eval_actor_path` / `actor_pose`) is untouched.

## What changed

- `render()` partitions the shot/frame list into contiguous, deterministic chunks
  (`plan_chunks`) and starts one headless Blender per chunk, all concurrently.
  Bounded: `BLENDER_WORKERS` (default **4**, clamped 1..6); `BLENDER_THREADS`
  overrides the per-process thread split (default `(cores-1)//workers` = 2 at
  4 workers, 1 at 6, 11 at 1).
- Output names are unchanged (`frames/f_%05d.png`, `NN_<scene>.png` stills).
  Chunks are disjoint, so every frame has exactly one writer; the unit test
  asserts one write per frame across all workers.
- Each frame is rendered to `<out>.part.png` and `os.replace`d into place, so a
  completed frame is always whole. Stale `.part.png` files are dropped on retry.
- Checkpoint/resume: `frames/render.json` is written atomically before the pool
  starts and after every chunk, carrying `lookHash`, size, fps, total and the
  done frame names. A re-run with the same look skips frames that exist and are
  complete; a different look re-renders all of them by atomic overwrite.
  **Completed frames are never wiped** (`_shots_frames` no longer deletes
  `f_*.png`). `frames/frames.json` keeps its contract.
- Aggregate exit: every worker's return code and output set are checked; any
  failure prints `STEP fail blender chunk i/N … | tail` plus a summary of the
  failed chunk indices and returns 1 (successful chunks stay checkpointed).

## 12-frame measurement

Job: first 12 frames of shot c01 from the real project job
(`tmp/t61/src/scene/blender.json`, 14 scenes / 1212 frames, 720x1280, 30 fps,
EEVEE 16 samples, `soldier.glb` sha256 `715e2600…b810a`). Interleaved repeats,
median reported; see `tmp/t61/bench/bench.json` and `tmp/t61/bench6/bench.json`.

| config | wall (12 frames) | speedup | peak RSS total | peak RSS/worker | CPU cores avg |
|---|---|---|---|---|---|
| 1 worker (serial) | 17.65 s (17.42/17.65/17.75) | 1.00× | 710 MB | 710 MB | 0.52 |
| 4 workers (default) | 16.68 s (15.93/17.08/16.68) | **1.06×** | 2215 MB | 556 MB | 1.56 |
| 6 workers | 17.52 s | 1.03× | 3224 MB | 541 MB | 2.86 |

- Per-frame ≈1.3–1.5 s (t48 saw 2.4 s/frame under concurrent load).
- Serial vs 4-worker frames are **pixel-identical 12/12** (max channel delta 0);
  byte streams differ 0/12 only because Blender stamps PNG `tEXt` metadata
  (Date/Time) — image content is deterministic.
- Resume: delete 3 of 12 frames, re-run with 4 workers → 5.27 s, 3 refilled,
  9 untouched (mtime unchanged), 12/12 complete.
- Memory justification for 4: 4 × 0.56–0.71 GB ≈ 2.2 GB of 25 GB available;
  6 workers fit too (3.2 GB) but buy nothing.

## Why the speedup is ~1× on this box (important for t59)

EEVEE in Blender 5.0 renders on the single Intel GPU: `/dev/dri/card0` is the
only device and `gt_cur_freq_mhz` sits at its 1200 MHz maximum for the whole
render while CPU use is 0.52 cores serial / 1.56 cores at 4 workers. Frame
throughput is therefore GPU-bound, not core-bound: extra processes time-share
one GPU. The pool still gives bounded, collision-free, checkpoint-safe
rendering, but it will **not** shorten the 1212-frame render materially on this
machine (~26 min either way). 4 workers measured marginally best, so the
default stays 4; 6 is the ceiling and adds 1 GB for no gain. If the project
later moves to a CPU renderer (or a second GPU), the same pool scales because
chunks are independent.

## Verification commands

```
python3 shorts/scripts/test_blender_parallel.py   # chunks, resume, aggregate exit (fake blender)
python3 shorts/scripts/test_blender_motion.py     # t47 interpolation unchanged
BLENDER_SOLDIER_GLB=/workspace/assets/blender/soldier.glb \
  /workspace/venv/bin/python shorts/scripts/bench_blender_parallel.py \
  --project tmp/t61/src --frames 12 --workers 4 --repeats 3
/workspace/venv/bin/python shorts/scripts/frames.py --project tmp/t61/src --stills  # 14 stills, 4 workers
```

## Confirmation: the measured result is GPU-bound, not worker-bound

The 12-frame measurement is **GPU-bound**: serial 17.65 s vs 16.68 s at 4
workers = **1.06×** (6 workers 17.52 s = 1.03×), 12/12 frames pixel-identical,
peak RSS 2.2 GB at 4 workers, while EEVEE holds the single Intel GPU at its
1200 MHz maximum and uses only 0.52 CPU cores serially (1.56 at 4 workers).
Nobody should expect the 1212-frame render to speed up from worker count on
this box (~26 min GPU-bound either way); the default stays 4 because it is the
marginally fastest measured configuration and fits easily in RAM, not because
it multiplies cores.

## Test output after staging (rc=0 both)

```
$ python3 shorts/scripts/test_blender_parallel.py
STEP ok blender parallel

$ python3 shorts/scripts/test_blender_motion.py
motion: world (0.0, 1.2, 5.212) -> (1.1, 1.4, 0.0) | screen (360.0, 130.0) -> (511.1, 859.8)
STEP ok blender motion
```

For t59: merge t61 to main first, merge main into the render worktree, run
`frames.py --project …` as usual (BLENDER_WORKERS defaults to 4), and record
`blender_render.py` sha256 `39d57f15…fd090` next to the frame count. Do not
delete `frames/render.json` between attempts — that is the resume record.
