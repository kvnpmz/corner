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
