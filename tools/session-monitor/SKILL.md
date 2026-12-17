# Session Monitor

A Goose chat that keeps itself up to date on every running session across
Goose, Claude Code ACP and Codex ACP. A board app renders inside the chat and
polls a free collector every 30 s. Only when something changed does the board
post a one-line `monitor tick` into the chat, and only then does the model run
once to write the digest.

Read-only towards every watched session. It never prompts, steers or queues
input into another session.

## Start it

1. Open a second Goose window: **Ctrl+N**.
2. Type **`/monitor`** and send.

The recipe starts on `opencode_go` / `deepseek-v4.1-flash`. The first reply is
one line; the board appears below it and starts polling. Leave that window
beside your work.

The recipe lives at `/workspace/tools/session-monitor/session-monitor.yaml`
and is registered as the `/monitor` slash command in
`~/.config/goose/config.yaml`. It declares only the `session_monitor`
extension, so the monitor has no shell, file or summon tools.

## What the board shows

One card per session, most urgent first:

| chip | meaning |
| --- | --- |
| `needs you` | idle, and the last assistant text asks a question or offers a choice |
| `stalled` | running, but no new block for 10 minutes |
| `running` | Claude `busy`, Codex mid-turn or a recent write, Goose mid-turn |
| `finished` | was running, now idle; reported once, kept 5 minutes |

Each card carries the name, provider, age, recall tallies
(`[text:N thinking:N tool:N]`), the newest verdict line and any sub-agent
lines. A dot marks a session that changed since the last digest.

Footer: last post time, whether a digest is awaited, and the routine interval.

## When it posts

The board posts `monitor tick HH:MM: N changed, M needs you` when

- something material happened (finish, needs-you, stall, FAIL/Traceback/verdict)
  and at least 60 s passed since the last post, or
- anything changed and at least `routine_minutes` (default 5) passed, or
- on first load, if the cursors are older than `routine_minutes` (one catch-up).

It never posts when nothing changed. After a post it waits for the digest to be
consumed before posting again, so ticks cannot pile up.

## Controls

- **Pause / Resume** stops and restarts ticks. Polling and the board continue.
  Pause is saved in `settings.json` and is global: a new monitor chat starts
  paused until Resume is pressed there.
- **every 5 / 10 / 15 min** sets the routine interval.
  Both write `~/.local/share/goose/session-monitor/settings.json` through the
  `monitor_settings` tool.

### Handing over to a fresh monitor

Just open a new `/monitor` chat. The newest board instance registers itself
(`active_board.json`) and every older board is told `superseded`: it shows
"superseded by a newer Session Monitor chat", clears its cards and stops
polling. No deletion, no pause needed; the old chat keeps its history and can
be reopened (reopening it makes it the newest board again).

## Asking follow-ups

Just ask: "what is 20261214_35 doing?", "show me the last blocks from the Codex
run". The model uses `monitor_session` with the id shown on the card; it reads
Goose, Claude (`cc:`/UUID/pid) or Codex (`cx:`/id) and caps the reply at 4,000
characters.

The model's tools:

| tool | who calls it | what it does |
| --- | --- | --- |
| `monitor_board` | model | renders `ui://session-monitor/board`; returns one status line |
| `monitor_poll` | board only | `collect.poll()` JSON, cached 20 s |
| `monitor_digest` | model | consumes the pending delta, returns the digest |
| `monitor_session` | model | recent blocks for one id, capped |
| `monitor_settings` | board only | reads/writes monitor settings |

## Files and state

- `collect.py` - collector: candidates, merging, statuses, cursors, redaction,
  budgets, `poll()`/`digest()`.
- `server.py` - MCP extension (JSON-RPC over stdio), log in
  `~/.local/share/goose/session-monitor/server.log`.
- `board.html` - the MCP App board.
- `session-monitor.yaml` - the recipe.
- `~/.local/share/goose/session-monitor/state.json` - cursors, statuses,
  pending flags. `settings.json` - the board's settings.

Cursors move only inside `monitor_digest`; a poll never consumes anything. A
fresh monitor therefore loses nothing: it reads the same state and catches up
with one tick.

## Cost

- Polling costs no model call. One collection is well under 2 s.
- One model call per tick (the digest reply), at most one tick per 60 s for
  material changes and one per `routine_minutes` otherwise.
- Idle stretches cost nothing: no change, no post, no model call.
- `collect.py` never calls recall `search`, so no Goose index rebuild.

## Troubleshooting

- **No board, or a blank card area** - check `server.log` for `START` and
  `CALL monitor_poll` lines; the extension is spawned per chat.
- **Pip** - the board asks for `pip` when the host offers it. If posting starts
  failing in pip, it switches itself back to inline and retries once.
- **Chat scrolled far up or another chat shown** - the board keeps polling while
  it is mounted. If the host unmounts it, reopen the chat; state is in
  `state.json`, so one catch-up tick restores the picture.
- **A very long chat** - after ~3.5 h the board shows a "start a fresh monitor"
  hint. Open a new window, `/monitor`; nothing is lost.
- **Paused and changes arrive** - they stay pending; resuming posts within the
  routine interval.
