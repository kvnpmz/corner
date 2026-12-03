# Deterministic Scripts: Watcher Audit

Scope: read-only audit of the existing decision watcher and the new launcher.
No AgentCraft command ran for this audit. No Foreman port was contacted.
No file under `/root/.agentcraft/**` was read or written.
No existing file was changed.

## Verified watcher facts

`tools/agentcraft_decisions.py` supports `--port`, `--dry-run`, `--apply`,
`--max`, `--log`, `--allow-read` and `--worktree-root`.
`--dry-run` is the default mode. A dry run answers zero decisions.

Default worktree roots cover goose, session2, film and keepwarm:

- `/root/.agentcraft/goose/worktrees`
- `/root/.agentcraft/session2/worktrees`
- `/root/.agentcraft/film/worktrees`
- `/root/.agentcraft/keepwarm/worktrees`

These roots do not cover `/root/.agentcraft/bunker-rebuild/worktrees`.
The launcher adds that root for port 7882 with every command.

At the check time, ports 7879, 7881 and 7882 had no open decisions.

## Exact dry run on port 7880

Command:

```sh
python3 tools/agentcraft_decisions.py --dry-run --once --port 7880 --log /tmp/rev-plan-dryrun-7880.log
```

Distinct log path: `/tmp/rev-plan-dryrun-7880.log`.
Result: `DONE answered=0`. The dry run answered zero decisions.

Skip reasons:

| Decision | Reason |
| --- | --- |
| d311 | `kind is merge, not permission` |
| d504, d505, d506, d507, d508, d509, d510 | `cwd outside worktrees: /workspace/films/001-first-3d-film/fast-lane-005` |

The default roots do not include the film cwd path. No answer was sent.

## Two options for port 7880

Option 1: Keep the current roots.
Do not add the film worktree root.
d311 and d504-d510 stay open. The user answers them by hand.

Option 2: Add the film worktree root after user approval.
The user must approve `/workspace/films/001-first-3d-film` first.
The reason is that current 7880 decisions have cwd in that path.
Then build a new dry run with:

```sh
python3 tools/agentcraft_scripts/agentcraft_watch.py --port 7880 --extra-root /workspace/films/001-first-3d-film
```

This command only prints. It does not run. Read the new ids first.
Use apply only after the user reviews the ids.

## Fixed rules for the launcher

1. d311 and every merge or question decision stay with the user.
The launcher never builds an answer for them.
It relies on the existing watcher. The watcher skips those kinds because
their kind is not permission.

2. No apply happens without reviewed ids.
`--apply` needs both `--execute` and `--approved-ids`.
`--approved-ids` alone is an error. `--apply` alone is an error.
`--approved-ids` is a gate, not an id filter. The watcher has no id filter.
The launcher does not pick ids to answer. It only builds command lines.

3. Default mode prints commands. No command runs. No file is written.
The launcher never opens the log. Its default log path is
`/workspace/reports/agentcraft-watch.log`. With `--execute`, only the
existing watcher writes the log.

4. The first command for each port starts with `--dry-run`.
An apply command is added only in execute mode with reviewed ids.
The apply command uses `--apply` and no `--dry-run`, because the watcher
treats `--dry-run` as stronger than `--apply`.

5. `--max` defaults to 5. Port 7882 always gets the bunker-rebuild root.
`--extra-root` adds roots for the other ports.
