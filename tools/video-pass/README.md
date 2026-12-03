# video-pass

A profile-driven, deterministic tuning-pass driver for generated-still video
pipelines. The tool has no baked-in video, checksum, threshold or shot list;
those live in a JSON profile.

## What it runs

`targets → probes → weighted solve → pruned search → samples → two-time gate`

It reuses the solver family named by the profile (`t82_shot_tracks`,
`t83_shot_solve`, `t84_shot_fix`) and `picture_gate.py`. It adds:

- **pruned search** — the probe Jacobian ranks knobs; only the top `--top-k`
  are rendered instead of the full ladder;
- **render cache** — generated stills are keyed by scene JSON, time, GLB sha
  and renderer sha, so repeated work is reused;
- **compact output** — at most six summary lines plus `REPORT.md`,
  `gate.json`, `params_final.json` and `search_report.json` in `--outdir`.

## Profile fields

| field | meaning |
|---|---|
| `name` | short label printed in the report |
| `work_root` | base for every relative path in the profile; override with `--work-root` |
| `budget_s` | default pass budget in seconds (CLI `--budget-s` wins) |
| `solver_dir` | directory holding the t82/t83/t84 modules |
| `scripts_dir` | directory holding `picture_gate.py` and `shot_samples.py` |
| `glb_path`, `glb_sha` | frozen actor asset and its checksum |
| `renderer_path`, `renderer_sha` | frozen renderer script and its checksum |
| `thresholds` | `ssim`, `edge`, `two_time` values the gate must report |
| `tolerance` | three two-time descriptor tolerances |
| `targets` | reference-target JSON table |
| `project`, `params` | project dir and starting params JSON |

Copy `profiles/example-bunker.json`, change `name`, paths and frozen values,
and point it at another video using the same solver family. A different
renderer needs its own solver modules; the driver and report format stay.

## Usage

The per-video profile path is `tools/video-pass/profiles/example-bunker.json`.
Run from a repo root, because that profile path is relative to the current
directory; `--work-root` selects the worktree that holds the assets, and every
output stays under `--outdir` in that worktree:

```bash
/workspace/venv/bin/python tools/video-pass/run_pass.py \
  --profile tools/video-pass/profiles/example-bunker.json \
  --work-root <worktree> --shots <ids> --top-k <n> \
  --outdir <worktree>/tmp/<name>
```

`--work-root` overrides `profile.work_root`, so the same profile serves another
worktree or a new video without editing frozen values. `--passes`, `--rounds`,
`--ladder`, `--budget-s`, `--project`, `--params` and `--targets` are optional
overrides. Logs, samples and the render cache stay under `--outdir`; nothing is
written to `/workspace/tools/video-pass`.

Check a profile without rendering (imports the solver and gate modules, checks
the frozen GLB and renderer shas, exits 0):

```bash
/workspace/venv/bin/python tools/video-pass/run_pass.py \
  --profile tools/video-pass/profiles/example-bunker.json \
  --work-root <worktree> --outdir <worktree>/tmp/validate \
  --validate-profile
```

The driver never writes reference frames into render inputs. All outputs stay
under `--outdir`; the cache lives in `<outdir>/pN/cache`.

## Per-shot candidate sweep

`sweep_shot.py` is the single-shot variant: give it a shot, a params file, a
project and a candidates file, and it renders only that shot's gate
start/mid/end samples at the gate's own times, all candidates in one Blender
pool, then scores them with the untouched `picture_gate` two-time instrument
and ranks by hit count (ties broken by mean SSIM).

```bash
/workspace/venv/bin/python tools/video-pass/sweep_shot.py \
  --shot c13 --candidates tmp/t90/c13_cands.json \
  --params tmp/t87/params_t87.json --project tmp/t82/proj \
  --outdir tmp/t90/sweep13 --workers 4 \
  --glb shorts/kit3d/out/soldier.glb \
  --profile tools/video-pass/profiles/example-bunker.json
```

| flag | meaning |
|---|---|
| `--shot` | shot id in `scene/blender.json` |
| `--candidates` | JSON list, or `{"candidates": [...]}`, of shot-scene overlays deep-merged into the built scene; `"$name"` labels one, `"$clear"` lists dotted paths to drop first |
| `--params` | params JSON the shot keys and `base` cameras come from |
| `--project` | project dir holding `scene/blender.json` and `reference.json` |
| `--outdir` | run dir; stills in `stills/`, cache in `cache/`, `TMPDIR` in `tmp/` |
| `--glb` | actor GLB for this run (sets `BLENDER_SOLDIER_GLB`) |
| `--profile` | optional; fail closed if its GLB/renderer shas, tolerance or thresholds drifted |
| `--label` | name shown in the report |
| `--verify` | candidate index to re-render for the determinism proof (`-1` skips) |

Outputs: `result.json` (command, timings, cache hits/misses, frozen shas,
ranked descriptors/deltas, determinism proof) and a 7-line `REPORT.md`. Exit
code is the gate outcome: 0 when a candidate meets the two-time threshold, 1
when none does (the sweep still wrote every artifact).

`--glb` matters: `blender_render.GLB_PATHS` prefers
`<worktree>/assets/blender/soldier.glb`, which is untracked, so a worktree
without that copy silently falls back to
`/workspace/tools/thirdparty/soldier_test.glb`. Pin the production asset with
`--glb` (and keep the profile's `glb_sha` in step) or the pass scores a
different actor.

The cache key is scene JSON + time + GLB sha + renderer sha, so a rerun of the
same command is a pure cache hit; `result.json.previous` carries the last
cold-run timing for the cold-versus-cached comparison. The determinism proof
re-renders one candidate with the cache bypassed and compares descriptors and
pixel SSIM, not PNG bytes: PNG metadata differs between identical renders.
Reference frames are only ever read by the gate; generated stills are copied
from the cache, never linked, and the reference is never written into a run
dir. Every write, `TMPDIR` included, is confined to the worktree holding the
script.

