# ADR-0001: One `corner` CLI facade

Status: proposed (Phase 3 adoption); implementation v1 in `/workspace/tools/corner/cornerctl`.

## Context
Paid production calls follow polls and repeated status questions; Parts 8-10 spent 38.9-47.9% of
input tokens on polling. Every episode also rewrites prompt drafting, checks and release glue.
Human messages were mostly status checks and prompt drafting. A prose waiting rule alone is too
easy to ignore.

## Decision
- Provide one entry point, `/workspace/tools/corner/corner`, Python standard library only, with
  commands registered explicitly in `cornerctl/commands/<name>.py` (`NAME`, `HELP`,
  `add_arguments`, `run`).
- Default output is at most 15 lines (status 20, metrics 25), ending in
  `RESULT <ok|fail|refused|error> cmd=... ep=... secs=... [log=...]`. `--json` emits one object.
  Exit codes: 0 ok, 1 check/build failed, 2 usage, 3 refused, 4 environment.
- `build`/`check` run a detached job under flock (`/dev/shm/corner-locks/partN.lock`); `--wait`
  defaults to 240 s and caps at 280 s so Goose's 300 s execute_javascript timeout is never hit.
  A killed waiter leaves the job alive; the next call attaches and reports its result once.
- `release` is a thin pass-through to `release/corner-release`; project data lives in `corner.toml`.
- Logs stay on disk; stdout carries only a digest and a short failure excerpt.

## Consequences
- Agents get one bounded interface and stable machine-readable state; polling in prose becomes
  unnecessary. The CLI is read-only except `build`, `check` and the pass-through `release`.
- Tests use fixtures and never touch real episode outputs. Adoption needs the Phase 3 symlink
  `/workspace/venv/bin/corner -> /workspace/tools/corner/corner` and instruction links.
- Budgets (15/20/25 lines, test runtime < 10 s, JSON <= 2 KB for help) are enforced in tests.
