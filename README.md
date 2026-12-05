# workspace

> **Status 2026-12-05 — the `/shs` router below is retired.** `shorts/` moved to
> `archive/shorts/` and is read-only; the `/shs` recipe at `archive/goose-recipes/shorts.yaml`
> does not resolve. Current work lives in `films/` (002–011, raea + tactical-explainer) and
> `tools/`. The rest of this file is kept as the record of the router as it was.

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

With `video=`, Step 0b calls `archive/shorts/scripts/reference_project.py`. It writes one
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

    /workspace/venv/bin/python /workspace/archive/shorts/scripts/team.py --project <abs> --idea "<one sentence>" --runtime fast

`team.py` plans when `project.yaml` is missing, writes and freezes the pilot
brief, makes 2 board rows (b=words, c=picture), and launches w, b, c once.
Add `--dry-run` to print the DRY lines and the launch commands only.
`--runtime fast` gives 4 scenes, `full` gives 6.

## Slash commands

- `/agt <task>` — general agent pair: frozen brief, fixed file list, checked output shape.
- `/rev <task>` — draft, three blind critics, one revision.

## Goose config

Goose config is user state, not repo content: `~/.config/goose/config.yaml`,
`permission.yaml` and `recipes/` are edited in place and are not mirrored here.
goose expands neither `~` nor `$HOME` in `recipe_path`, so those entries must be
absolute. Slash commands load at start only — restart goose after a change.

The updater is installed at `/bin/goose-update` (container) and `~/bin/goose-update`
(host); it fetches the newest desktop release, reapplies the theme, and refuses to
downgrade. Retired recipes are in `archive/goose-recipes/`.

## Tracked here

- `films/002–011/` — finished films, each with `final.mp4`, `edit.tsx`, `film.json`
- `tools/` — standalone tools; index of the skills they own in `.agents/skills/TOOL-SKILLS.md`
- `.agents/skills/` — standalone skills (`agentcraft`, `delete-comment`, `reverse-engineer-video`, `tactical-explainer`)
- `assets/film-kit/` — glTF models
- `archive/shorts/` — the retired router, read-only; its scripts, `shorts.yaml`, `catalog.csv`
  and `publish/` are all under that prefix

## Not tracked (rebuildable)

`node_modules/`, `venv/`, `voices/`, `apps/`, `frames/`, `edit/`, `*.wav`, `*.log`, `pilot/`

## Commands (retired router — paths are under `archive/shorts/`)

    /workspace/venv/bin/python /workspace/archive/shorts/scripts/pipeline.py --project <abs> --stage doctor
    /workspace/venv/bin/python /workspace/archive/shorts/scripts/pipeline.py --project <abs> --stage compile
    /workspace/venv/bin/python /workspace/archive/shorts/scripts/pipeline.py --project <abs> --stage facts
    /workspace/venv/bin/python /workspace/archive/shorts/scripts/pipeline.py --project <abs> --only words
    /workspace/venv/bin/python /workspace/archive/shorts/scripts/pipeline.py --project <abs> --only picture

`--only words` = doctor, compile, facts, textcheck, vo, subs, seal.
`--only picture` = doctor, guard, frames, verify, edit, export, check.
`facts.json` says what each scene can show. `textcheck` fails any line that
claims a move, a shake, a body part, a particle, or a depth relation that the
scene does not have. Word rules live in `archive/shorts/shorts.yaml` under `words:`.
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
