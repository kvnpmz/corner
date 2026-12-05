# Deterministic Scripts: Verified Baseline

Check time: 2026-12-03 20:50 UTC.
Scope: read-only observation. No code change. No AgentCraft state change.

## Foremen at the check time

| Port | Reachability |
| --- | --- |
| 7879 | Reachable |
| 7880 | Reachable |
| 7881 | Reachable |
| 7882 | Reachable |
| 7878 | Connection refused |

## Status facts at the check time

| Port | Active goals | Agent states | Open decisions | Decisions in total |
| --- | --- | --- | --- | --- |
| 7879 | g8, g12, g14, g17 | kit done; wren blocked on t79 | 0 | 20 |
| 7880 | g1, g2 | Not stated in this record | 8: d311 (merge), d504-d510 (permission) | 28 |
| 7881 | g9 at progress 0.267 | juniper running; kit running; wren done | 0 | 20 |
| 7882 | g1 at progress 0.629 | juniper thinking | 0 | 20 |

Notes:
- "blocked on t79", "done", "running" and "thinking" are states at the check time.
- d311 has kind "merge". d504-d510 have kind "permission".

## Byte size of `agentcraft status --json`

| Port | Size in bytes |
| --- | --- |
| 7879 | 387439 |
| 7880 | 186977 |
| 7881 | 268337 |
| 7882 | 139795 |

## Decision watcher dry run on port 7880

Command:

```sh
python3 tools/agentcraft_decisions.py --dry-run --once --port 7880 --log /tmp/rev-plan-dryrun-7880.log
```

Distinct log path: `/tmp/rev-plan-dryrun-7880.log`.
Result: `DONE answered=0`. The dry run answered zero decisions.
It skipped d311 because kind is "merge", not "permission".
It skipped d504-d510 with reason: `cwd outside worktrees: /workspace/films/001-first-3d-film/fast-lane-005`.

## Decision history

The old decision log has 173 "Allow once" sends. That count is history. It is not the current state.

## Files before this task

Before this task, no `agentcraft_digest.py` existed.
Before this task, no truth-board script existed.
Before this task, no baseline report existed.

## Exact measurement queries

These commands produced the facts above. They are for reproduction only. Do not run an AgentCraft command during this documentation task.

1. jq compact status command for states and counts:

```sh
for p in 7879 7880 7881 7882; do printf 'PORT %s\n' "$p"; agentcraft status --json --port "$p" | jq -c '{goals:[.goals[]|select(.status=="active")|{id,progress}], agents:[.agents[]|{name,status}], open:[.decisions[]|select(.status=="open")|.id], total:(.decisions|length)}'; done
```

2. wc -c byte-size loop:

```sh
for p in 7879 7880 7881 7882; do printf '%s ' "$p"; agentcraft status --json --port "$p" | wc -c; done
```

3. sqlite3 query on sessions.db for `accumulated_total_tokens`:

```sh
sqlite3 sessions.db "SELECT accumulated_total_tokens FROM sessions ORDER BY accumulated_total_tokens DESC;"
```

4. watcher dry run with its distinct log path:

```sh
python3 tools/agentcraft_decisions.py --dry-run --once --port 7880 --log /tmp/rev-plan-dryrun-7880.log
```
