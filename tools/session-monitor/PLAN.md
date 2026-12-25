# Session Monitor: build brief

Historical. On 2026-12-25 the floating card board became a one-line strip with chat controls, because the user did not want a pop-up. SKILL.md describes how it works now.

You are a fresh session. This file is your complete brief. It was written on 2026-12-14 from a read-only survey of this machine: Goose desktop, its session database, the recall tool and the Goose desktop bundle. Do not redo the survey. Build on it.

## 1. Goal

Build a Goose chat called **Session Monitor** that keeps the user up to date by itself. It covers every running session, plus every session that finished in the last 5 minutes, across Goose, Claude Code ACP and Codex ACP. Updates appear in the Goose UI without the user typing "update?" or "continue".

It runs on a cheap provider: `opencode_go` with `deepseek-v4.1-flash` by default, or `custom_commandcode` with `deepseek/deepseek-v4.1-flash`.

Each update covers, per session: tool calls by name and effect, reasoning, messages, verdicts, and anything waiting on the user.

## 2. Hard rules

1. Stay read-only towards every watched session. Never prompt, steer, cancel or queue input into another session (no `session/prompt` and no `_goose/unstable/session/steer`). "Pinging" a session means reading it through recall. ACP input queues behind the running turn (the user hit this at 12:35 on 2026-12-14), and every message to a production session costs that session tokens.
2. Never restart, kill or reload Goose desktop or `goose serve`. It hosts the running `claude-agent-acp` and `codex-acp` processes, so a restart kills live sessions. If something needs a restart, stop and ask.
3. Only the collector polls. The model runs only when something changed. Never build a model loop that sleeps and polls, like the old `~/.config/goose/recipes/pair/watchdog.yaml`. Section 3.4 explains why.
4. Open `sessions.db` with `mode=ro` only, as recall does. Never write to it.
5. Do not touch `films/` or any running production. Do not edit `.agents/agents/session-helper.md`, because `tools/corner/PLAN.md` owns that change.
6. Before editing `~/.config/goose/config.yaml`, copy it to `config.yaml.bak-monitor-<yyyymmdd-hhmm>`.
7. If you are a Goose native session, follow `/workspace/.goosehints`.
8. Do not commit. Leave the work for the user to review.

## 3. Verified facts (2026-12-14)

### 3.1 Goose

- The desktop is version 1.62.0. Its backend is `goose serve --tls --platform desktop --enable-scheduler` on a loopback port chosen at each launch (36261 today). The ACP agents run as its child processes.
- `~/.local/share/goose/sessions/sessions.db` is 3 GB.
  - Table `sessions` has `provider_name`, `session_type` (`user` 1007, `sub_agent` 313, `hidden` 100), `parent_session_id`, `recipe_json`, `schedule_id` and `updated_at`.
  - Table `usage_ledger` has per-call tokens and cost for each session. Use it for the cost checks in section 6.
- For ACP sessions, Goose may not record a turn until it ends. The live source for those is the Claude or Codex transcript.
- Configured providers include `opencode_go`, `opencode_go_cfg` and `custom_commandcode`. The two custom ones go through the local thinking proxy at `127.0.0.1:8890` (runit service `goose-thinking-proxy`). `GOOSE_THINKING_EFFORT` is `max` globally.
- `goose schedule list` is empty. Five-field cron with `*/5` is supported.
- `goose recipe open <file>` opens a recipe in the desktop. In config.yaml, `slash_commands` maps `/agt` and `/rev` to recipes.
- config.yaml lists two plugins under `/root/.agents/plugins/`, but that directory is empty. Leave it alone.

### 3.2 The desktop can host a self-updating app (MCP Apps)

These facts were read from the bundled `resources/app.asar`:

- If a tool definition has `_meta.ui.resourceUri`, its call renders that `text/html;profile=mcp-app` resource inline in the chat (`McpAppRenderer`, sandbox proxy at `<acp url>/mcp-app-proxy`).
- A `tools/call` from the app goes to `_goose/unstable/tools/call` for the same session and extension. Tool `_meta.ui.visibility` is honored, and `["app"]` means only the app can call it.
- A `ui/message` from the app is submitted into the chat as a user message: the handler calls the chat's submit with the text, then scrolls to the bottom. Where there is no chat (standalone app windows), it throws "Message handler not available in this context".
- When a turn finishes while no Goose window is focused and `enableNotifications` is true (it is), the desktop shows a completion notification. That is the only notification path, because there is no `notify-send` and D-Bus is disabled.
- `displayMode` `pip` and `ui/request-display-mode` exist in the bundle. Whether a pip request is honored is not verified.
- The bundled MCP Apps protocol version is `2025-11-21`.

### 3.3 recall

- recall is `/workspace/tools/recall/recall.py`, also available as the `recall` skill. Output is text only. It runs on Python 3.14 with no third-party packages.
  - Goose: `recent --within` and `show ID`.
  - Claude: `claude-recent` (pid, busy or idle) and `claude-live T`.
  - Codex: `codex-recent` and `codex-live T`.
- `codex-live` already accepts a Goose session id: it picks the rollout nearest to Goose `created_at`, within 120 s. `claude-live` does not accept one.
- `~/.claude/sessions/<pid>.json` has `sessionId`, `pid`, `startedAt` (ms), `status` (`busy` or `idle`) and `statusUpdatedAt`. Today, `startedAt` matched Goose `created_at` within 2 s for both `claude-acp` sessions: 20261214_35 matched f9010412 at +1.8 s, and 20261214_36 matched 8eb6d4f8 at +1.5 s.
- Most Codex reasoning is encrypted, so Codex "thoughts" are limited to its commentary and readable summaries.
- No `mcp` Python package is installed. Write the MCP server as plain JSON-RPC over stdio.

### 3.4 Why the model must not poll

`tools/corner/PLAN.md` section 2 measured Parts 7 to 10:

- Helper and monitoring sessions were busier than production in every episode.
- 101 typed messages were progress checks such as "update?".
- Helper contexts ran out ("ugh full!!!").
- Helpers used 72 to 153M tokens per episode window.
- Polling alone took 39 to 48% of production input tokens.

## 4. Design

```
recall readers -> collector (no model) -> MCP extension "session_monitor"
                                            monitor_poll     app only, free
                                            monitor_digest   model, consumes changes
                                            monitor_session  model, drill down
                                          -> board app inline in the Session Monitor chat
                                             polls every 30 s, posts "monitor tick" on change
                                          -> monitor agent calls monitor_digest once and replies
```

Files:

```
/workspace/tools/session-monitor/
  PLAN.md               this brief
  collect.py            collector, imports recall
  server.py             MCP extension, JSON-RPC over stdio
  board.html            MCP App, no external scripts
  session-monitor.yaml  recipe
  SKILL.md              how to use it
  test_collect.py       collector tests
  test_server.py        scripted stdio client test
  fixtures/             small Goose db, Claude and Codex transcripts
  spike/                Phase 0 only
~/.local/share/goose/session-monitor/
  state.json  settings.json  server.log
```

### 4.1 Collector (`collect.py`)

1. **Candidates.** Take the union of three sources:
   - Goose sessions updated in the last 60 minutes (types `user` and `sub_agent`).
   - Claude records whose status is busy or whose transcript changed in that window.
   - Codex rollouts modified in that window.
2. **Merge.** Keep one row per real session, keyed by its Goose id when it has one.
   - `codex-acp` rows read the Codex rollout live.
   - `claude-acp` rows read the Claude transcript found by the start-time match in 3.3.
   - Claude or Codex sessions with no Goose row (terminal runs) keep their own id.
3. **Exclude.** Drop the monitor's own sessions (`recipe_json` title `Session Monitor`) and `hidden` sessions. Fold each `sub_agent` session into its parent as one line, but keep its verdict lines.
4. **Status.**
   - **running**:
     - Claude: the record's `status` is busy.
     - Codex: a turn started without a completion record, or the rollout changed in the last 90 s. Confirm the record names during Phase 1.
     - Goose native: the last message is under 90 s old, or the last message is not a final assistant text.
   - **finished**: running at the previous collection and idle now. Report it once with its final text and verdicts. Keep it on the board for `finished_window` minutes (default 5), then drop it.
   - **needs you**: idle, and the last assistant text ends with a question or asks the user to choose.
   - **stalled**: running with no new block for 10 minutes.
5. **Delta.** Read only what is newer than the last consumed cursor (a Goose message rowid, or a Claude or Codex byte offset). From that, collect:
   - Tool calls counted by name, with a short effect line each.
   - The newest reasoning snippet and the newest assistant text.
   - Any new user messages.
   - Verdict lines: the `tools/corner/PLAN.md` 7.3 digest rules (`^(PASS|FAIL)\b`, `Traceback`, `Error|AssertionError`, `^Encoded .* [0-9.]+$`, `status (pass|fail)`, `verification_seconds`, 64-hex SHA lines), plus `RESULT `, `verdict`, `approv` and `reject`, case-insensitive.
6. **Redact** before anything leaves the machine: strings that look like keys (`sk-...`, `Bearer ...`, `api_key=...`, `token=...`) and the literal values in `~/.opencode-key`, `~/.commandcode-key` and `~/.git-credentials`. SHA lines stay.
7. **Budget.** At most 1,200 characters per session and 6,000 per digest. Put material sessions first, then the newest. Sessions beyond the budget get one line. Always include recall's tallies (`[text:N thinking:N tool:N]`) so a busy agent that writes no prose never reads as idle.
8. **Entry points.**
   - `poll()` returns status rows plus `changed`, `material` and `pending_digest` flags, and does not move cursors.
   - `digest()` returns the delta text, then moves cursors and clears `pending_digest`.
   - `material` means a session finished, needs the user, stalled, or produced a FAIL, a Traceback or a new verdict.
9. **CLI.** `python3 collect.py --dry-run` prints the digest without moving cursors. `--consume` moves them.
10. **Speed.** One collection must take under 2 s on this machine. Never call recall `search`, because it can trigger a 10 s Goose index rebuild.

Digest shape, as a sample:

```
monitor digest 14:05 (since 14:00): 3 sessions, 1 needs you
! 20261214_35 "For this task" claude-acp idle 2m NEEDS YOU
  asks: "Should I also update FILMMAKING.md?"
  14 tools (Read 6, Bash 5, Edit 3)  think: "..."  text: "..."
  verdicts: PASS seam check | FAIL audio window 2
* 20261214_34 "Make The Corner Part 11" codex-acp running 84m
  22 exec (render shots 12 to 20, video_check), 1 apply_patch  commentary: "..."
  verdicts: Encoded part11 183.6
- 20261214_33 "MANIFEST archive candidates" claude-acp finished 3m ago
  final: "..."
```

### 4.2 MCP extension `session_monitor` (`server.py`)

It speaks plain JSON-RPC 2.0 over stdio: `initialize`, `tools/list`, `tools/call`, `resources/list` and `resources/read`. It logs to `server.log`.

Tools:

- `monitor_board` (model): renders the board. Its tool definition carries `_meta.ui.resourceUri: "ui://session-monitor/board"`, and it returns one line of status text for the model.
- `monitor_poll` (`_meta.ui.visibility: ["app"]`): returns `poll()` as `structuredContent`. Cache it for 20 s so several boards or quick polls cost one collection.
- `monitor_digest` (model): returns `digest()`.
- `monitor_session` (model, arguments `id` and `n`): runs recall `show` or the matching `*-live` for one session, capped at 4,000 characters. It answers the user's follow-up questions.
- `monitor_settings` (app only): reads and writes `settings.json` (`routine_minutes`, `finished_window`, `paused`, `scope`).

Resource: `ui://session-monitor/board` with mimeType `text/html;profile=mcp-app`, served from `board.html`.

### 4.3 Board (`board.html`)

- It speaks MCP Apps over `postMessage` JSON-RPC:
  - `ui/initialize`, then `ui/notifications/initialized`.
  - It uses `tools/call`, `ui/message` and `ui/notifications/size-changed`.
  - It requests `ui/request-display-mode` `pip` if the host offers it.
- Every 30 s it calls `monitor_poll` and renders one card per session: a status chip (running, finished, needs you, stalled), name, provider, age, tallies and the newest verdict.
- Posting rule. The board sends `ui/message` with one line, such as `monitor tick 14:05: 2 changed, 1 needs you`:
  - when `material` is true and at least 60 s have passed since the last post, or
  - when `changed` is true and at least `routine_minutes` (default 5) have passed since the last post.
- The board never posts when nothing changed. It never posts while `pending_digest` is true, so ticks cannot pile up.
- On load, if the cursors are older than `routine_minutes`, it posts one catch-up tick.
- The board has a pause toggle and an interval picker, and saves both through `monitor_settings`.

### 4.4 Recipe (`session-monitor.yaml`)

- Title `Session Monitor`. Provider `opencode_go`, model `deepseek-v4.1-flash`. The user can switch to `custom_commandcode` in the model picker.
- Extensions: only `session_monitor`, declared inline as stdio (`python3 /workspace/tools/session-monitor/server.py`). No developer, shell, summon or code mode.
- The first prompt makes the agent call `monitor_board`.
- Use the lowest thinking effort the provider accepts.
- If Phase 0 shows that `/workspace/.goosehints` gets loaded into this agent's prompt, set the working directory outside the repo (for example `~/.local/share/goose/session-monitor`).
- Instructions, adapted from `.agents/agents/session-helper.md`:

```
You are the Session Monitor. You report on other agents' sessions and never interfere with them.
When a message starts with "monitor tick", call monitor_digest once and reply. Call no other tool on a tick.
Put sessions that need the user first. Give each session at most 3 lines:
1. status, name, provider, age, and what it is doing now
2. tool calls by name and effect, never raw payloads
3. verdicts, blockers, or the exact question it is waiting on
Say whether each session is using the tools and skills its prompt asked for, not only whether checks pass.
For questions from the user, use monitor_session for detail.
```

- After the backup in rule 6, add `/monitor` to `slash_commands` in config.yaml, pointing at this recipe.
- Intended use: open a second Goose window (Ctrl+N), type `/monitor`, and leave the window beside the work.

## 5. Phases

**Phase 0. Spikes, as a gate.** Build `spike/` with a server of about 40 lines and a tiny app. Open it with `goose recipe open`. Prove these from the server log and from `sessions.db`:

1. The app renders, and its `tools/call` reaches the server every 10 s.
2. `ui/message` lands in that chat as a user message and starts a turn.
3. What happens to polling when the chat is scrolled far up, when another chat is shown in the same window, and when the window is unfocused. Also check whether `pip` is honored. Ask the user to switch chats for a minute, and read the log.
4. A recipe with only the inline extension really drops the default extensions (check `enabled_extensions.v0` of the new session), and the provider, model and effort settings take effect.
5. Both `opencode_go` and `custom_commandcode` answer a turn.

If check 1 or 2 fails, stop and report, and propose the fallback in section 7. If the board stops when scrolled away or hidden and pip is not honored, use the contingency in 5.3.

**Phase 1. recall additions.** Keep text output byte-identical, and extend `test_recall.py`.

1. Add `--json` to `recent`, `show`, `claude-recent`, `claude-live`, `codex-recent` and `codex-live`. Document the schema in recall's SKILL.md.
2. Make `claude-live` and `claude-pid` accept a Goose session id, using the start-time match within 120 s (the same rule as Codex).
3. Add `--after CURSOR` to `show` and the `*-live` commands. It returns only newer blocks plus the new cursor.
4. Run `test_recall.py`, then compare old and new text output for `recent`, `show`, `claude-live` and `codex-live`, as was done before in `/tmp/recall-baseline`.

**Phase 2. Collector.** Write `collect.py` as described in 4.1, importing recall's functions rather than shelling out to it.

- Add fixtures and `test_collect.py`. Cover status transitions, merging, self-exclusion, sub-agent folding, redaction, verdicts and budgets.
- Then run `collect.py --dry-run` on the live machine and time it.

**Phase 3. Extension, board and recipe**, as described in 4.2 to 4.4. Test the server with `test_server.py` before opening it in the desktop: initialize, list tools, call each tool, read the resource.

- **5.3 Contingency.** If the board does not survive being scrolled away or hidden, the agent ends each tick reply with a fresh `monitor_board` call. The server then treats only the newest board instance as the poster. Older boards show "superseded" and stop polling. This adds one model call per tick, so report it.

**Phase 4. Live trial.** Run for 60 minutes beside real sessions, then measure section 6.

## 6. Acceptance

1. Over 60 minutes, updates appear without the user typing.
2. Nothing is posted while nothing changes.
3. A session that finishes is reported once, within 60 s, with its final verdicts. It leaves the board after 5 minutes.
4. A session waiting on a question shows "needs you" on the next poll.
5. Watched sessions receive nothing: during the trial, no user messages appear in them except the user's own.
6. Cost, from `usage_ledger` for the monitor session:
   - zero model calls in idle stretches,
   - at most 2 model calls per update,
   - under 1M tokens across 3 hours of active sessions. For comparison, helpers measured 72 to 153M per episode window.
7. Context stays manageable over 4 hours: Goose compaction works, or the board shows a "start a fresh monitor" hint at 60%. State lives in `state.json`, so a fresh monitor loses nothing.
8. One collection takes under 2 s. recall tests pass, and recall's text output is unchanged.

## 7. Fallback if Phase 0 fails

Use Goose's scheduler: `goose schedule add --schedule-id session-monitor --cron '*/5 * * * *' --recipe-source <tick recipe>`. The tick recipe calls `monitor_digest` and answers, and if the digest is empty it replies "No change." in one call.

Each run becomes its own session, listed under the schedule in the desktop. This costs a model call every tick even when nothing changed, so tell the user the measured cost before turning it on.

## 8. Later, not now

- An always-on board in its own window through Goose Apps (`launchApp`). It would be a board only, because `ui/message` has no chat there.
- When `corner status` from `tools/corner/PLAN.md` exists, add its first lines for Corner production sessions.

## 9. Report back

Report:

- the files you created,
- each Phase 0 finding (all five),
- test results,
- the section 6 numbers,
- two lines telling the user how to start and use the monitor.
