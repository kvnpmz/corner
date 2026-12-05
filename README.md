# workspace

One 9:16 short from one sentence. A router, a watchdog, and two workers.

## `/shs <one sentence>`

`shorts.yaml` is a router. It does no pipeline work itself. It runs a picture-first
gate, starts a frozen pilot with 3 launches, watches them, merges the two rows,
runs the strict gate, and publishes one mp4.

Picture mode:

- `pictures=true` (default) — run the still gate; repair up to 3 passes; continue
  to the team only after the gate passes.
- `pictures=hold` — run the same gate and stop after the stills.
- `pictures=false` — skip the gate and build directly.

With `video=`, Step 0b calls `shorts/scripts/reference_project.py`. It writes one
scene per reference shot, exact `ref_t0/ref_t1` bounds, the matched rig and actor
kinds, and the source duration. Reference runs use `runtime: reference`; the words
pipeline skips `retime.py` so those bounds survive into the final film.

Roles:

- **a** — router. Makes the project dir, runs `team.py`, polls `status.py`,
  acts on watchdog findings, runs `merge.py`, runs `check.py --strict`, publishes.
- **w** — watchdog. Read only. Writes findings to `watch.jsonl`. Never fixes.
- **b** — words. Doctor, compile, facts, text, `--only words`, `--stage seal`.
  Owns `project.yaml`, `story.json`, `vo/`, `subs/`, `clauses.json`, `seal.json`.
- **c** — picture. Waits for `seal.json` and `subs/subs.ass`, then runs
  `pipeline.py --only picture`. Owns `frames/`, `edit/`, `out/`, `run/`.

Start it by hand with:

    /workspace/venv/bin/python /workspace/shorts/scripts/team.py --project <abs> --idea "<one sentence>" --runtime fast

`team.py` plans when `project.yaml` is missing, writes and freezes the pilot
brief, makes 2 board rows (b=words, c=picture), and launches w, b, c once.
Add `--dry-run` to print the DRY lines and the launch commands only.
`--runtime fast` gives 4 scenes, `full` gives 6.

## Slash commands

- `/agt <task>` — general agent pair: frozen brief, fixed file list, checked output shape.

## Restore after a rebuild

    sh goose/restore.sh

It puts `~/.config/goose/config.yaml`, `permission.yaml` and the `/agt` recipes in place.
It never deletes a recipe, but it removes the old global copies of `shorts.yaml` and `shorts-b.yaml`.
`archive/goose-recipes/shorts.yaml` is the old picture-half recipe. Nothing loads it. Keep it for reference.

`/shs` is not copied. It is archived in `archive/goose-recipes/` and the `shs` slash command in
`config.yaml` points there, so there is only one copy of it.

Then restart goose. Slash commands load at start only.

## Tracked here

- `goose/` — update/build tooling, live config, permissions, recipes, restore script
- `shorts/scripts/`, `shorts/scene/` — the pipeline (9 python files, 3 js files)
- `shorts/shorts.yaml`, `shorts/_templates/project.yaml`, `shorts/catalog.csv`
- `shorts/publish/` — the finished mp4 files
- `out/demo3d.mp4`, `context.md`, `script.json`
- `assets/` — glTF models
- per project: `project.yaml`, `story.json`, `look.json`, `edit.jsonl`, `vo/vo.json`, `subs/`

## Not tracked (rebuildable)

`node_modules/`, `venv/`, `voices/`, `apps/`, `frames/`, `edit/`, `*.wav`, `*.log`, `pilot/`

## Commands

    /workspace/venv/bin/python /workspace/shorts/scripts/pipeline.py --project <abs> --stage doctor
    /workspace/venv/bin/python /workspace/shorts/scripts/pipeline.py --project <abs> --stage compile
    /workspace/venv/bin/python /workspace/shorts/scripts/pipeline.py --project <abs> --stage facts
    /workspace/venv/bin/python /workspace/shorts/scripts/pipeline.py --project <abs> --only words
    /workspace/venv/bin/python /workspace/shorts/scripts/pipeline.py --project <abs> --only picture

`--only words` = doctor, compile, facts, textcheck, vo, subs, seal.
`--only picture` = doctor, guard, frames, verify, edit, export, check.
`facts.json` says what each scene can show. `textcheck` fails any line that
claims a move, a shake, a body part, a particle, or a depth relation that the
scene does not have. Word rules live in `shorts/shorts.yaml` under `words:`.
`seal.json` hashes every file agent a owns. `guard` (first and last step of the
picture half) fails if one changed. `verify` reads the frames and fails if the
words name an actor that is not on screen. Thresholds: `shorts.yaml` `verify:`.

## Video-pass tuning

`tools/video-pass/run_pass.py` runs one profile-driven tuning pass on generated
stills. Use the per-video profile `tools/video-pass/profiles/example-bunker.json`
and keep every output inside the worktree:

    /workspace/venv/bin/python tools/video-pass/run_pass.py --profile tools/video-pass/profiles/example-bunker.json --work-root <worktree> --shots <ids> --top-k <n> --outdir <worktree>/tmp/<name>

## Comments, decisions, and hacks

    npm run lint:comments

Active source has no prose comments. The lint rule ratchets from
`tools/comment_baseline.json`; adding a comment fails until the baseline is
updated deliberately. While the repo is alpha, rationale and hacks are kept as
uncommitted scratch notes in `/tmp/comment-cleanup/`. Promote them to formal
docs only when the output is stable.

The repeatable workflow is the `/skills delete-comment` skill in
`.agents/skills/delete-comment/SKILL.md`.
