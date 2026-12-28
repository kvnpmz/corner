# Session Monitor

A Goose chat that keeps itself up to date on every running session across
Goose, Claude Code ACP and Codex ACP. A free collector is asked for news every
30 s. Only when something changed is a one-line `monitor tick` posted into the
chat, and only then does the model run once to write the digest. On the
computer the one-line strip in the chat posts; for a chat started on the phone
the extension posts itself. Nothing floats over the window.

Read-only towards every watched session. It never prompts, steers or queues
input into another session.

## Start it

1. On the computer open a second Goose window (**Ctrl+N**); on the phone open a
   new chat.
2. Type **`/monitor`** and send.

You get the one-line strip and a reply: one line on how to use it, then
who is waiting on you if anyone is. On the computer:

    Ticks show up below · type "update" to check now

    When your other chats change, a tick shows up here within about 5 min. Type "update" to check now, "every 10 minutes" to change how often, "pause" to stop ticks, or "resume" to turn ticks back on.

The strip says that one line everywhere and never changes. On the computer it is
also what sends the ticks, so leave that chat open beside your work.

In Goose's dark theme the computer's strip is painted `#231f1d`, this machine's
own chat color. Goose does not hand that color to panels, so it is written into
`board.html`. The strip asks twice to be one line high, as it loads and two
seconds later: Goose starts a panel 200 pixels high, and a single request was
missed (seen 2026-12-25).

The recipe lives at `/workspace/tools/session-monitor/session-monitor.yaml`
and is registered as the `/monitor` slash command in
`~/.config/goose/config.yaml`. It asks for `opencode_go` /
`deepseek-v4.1-flash` and only the `session_monitor` extension. Monitor chats
on this machine also had the default `developer` and `summon` extensions
(seen 2026-12-25), so staying read-only rests on the recipe's instructions.

## On the phone (Grouse)

Type `/monitor` in a new chat on the phone. Ticks are posted into that chat,
but Goose shows a turn live only to whoever sent it, so **pull up at the bottom
of the chat** (or open it again) to see new ones.

The strip cannot post there. Grouse, the Android client, answers the strip's
requests itself instead of passing them to Goose (its source and history, read
2026-12-25). So the extension runs a timer (`ticker.py`) that checks by the
same rules as the strip and sends each tick into the chat as a second client of
the phone's Goose server, with the key that server gave it.

- The timer introduces itself with the same name, version and panel ability as
  the client that opened the chat, which it reads from its own MCP
  `initialize`. When a client that differs in any of these prompts or loads a
  chat, Goose 1.64 restarts the chat's extensions, the timer included
  (tested 2026-12-25).
- A message you send while a tick is being written fails with an "active run"
  error. Send it again.

A monitor started on the computer can be opened on the phone too. Its ticks come
from the computer, and `pause` or `resume` typed there works.

The server tells the two apart by the Goose server that started it: one bound
to `127.x` is this computer, any other address is the phone. The panel address
records which, so a chat keeps the right wording wherever it is opened.

## Control it by typing

| you type | what happens |
| --- | --- |
| `pause` | ticks stop |
| `resume` | ticks start again |
| `every 15 minutes` | set the routine interval to 15 minutes (1 to 60 minutes) |
| `the cleanup one isn't waiting on me` | it leaves the waiting list until that session says something new |
| `what is 20261214_35 doing?` | the model reads that session and answers |

The model turns your words into `monitor_settings`, `monitor_dismiss` or
`monitor_session`. The strip picks up a change at its next check, within 30 s.
Pause and timing are saved in `settings.json` for every monitor chat, so a new
one starts paused if you left it paused. There is no timed pause.

The setting only spaces routine ticks. A finish, a question, a stall or a
failure can trigger an earlier tick. [When it posts](#when-it-posts) explains
the timing and retries.

## Waiting on you

Every tick names who is waiting on you, and every digest ends with the list:
name, how long, and the sentence that asks.

    monitor tick 14:05: 2 changed, waiting on you: Make The Corner Part 12

A session is waiting when it is idle and its last reply ends with a question or
asks you to choose or confirm, or when Claude has a prompt on screen. Quoted
prompts and sign-offs such as "let me know if you need anything else" do not
count. A question is picked up if a monitor sees it within an hour, then stays
listed until that session moves on or you drop it, for at most 12 hours.

This is a rule about wording, so it can miss an oddly phrased request or list
one that needs no answer.

## Old sessions still working

A Claude or Codex chat can have more than one session behind it. Quitting Goose,
or switching between phone and computer, may start a new one on your next
message while the old one carries on where you cannot see it. Once a different
session has replied in that chat, every update says so:

    Heads up: "Part 38" has an older session still working that Goose isn't showing you.

The old session counts only while its program is still running, not because its
log still says busy. The monitor warns and never stops anything. It cannot tell
apart two copies of one session, such as one held by the computer and one by
the phone.

## When it posts

The computer strip and phone timer check about every 30 seconds. They post
`monitor tick HH:MM: N changed, waiting on you: A; B` (or
`nothing waiting on you`) only when changes are pending. Keeping a session
on the waiting list alone won't trigger another tick.

- **Routine updates** can post once `routine_minutes` (5 minutes by default)
  have passed since the last tick.
- **Important updates** can post once 60 seconds have passed since the last
  tick. These include a session finishing, asking for your input, stalling
  or reporting a failure or verdict.
- **On first load**, the monitor can catch up if there has been no digest yet
  or the last digest is at least one routine interval old.

After a tick, the monitor normally waits for `monitor_digest` to pick up the
changes. If they're still pending **more than two minutes** after that tick,
the monitor can retry at the next check that meets the timing rules above.
For example, a routine update still waits five minutes at the default setting.
Pausing stops all ticks, including retries.

## One monitor at a time

Only the monitor started last gets ticks, on the phone or the computer. Start
`/monitor` in a new chat to move the ticks there. The older chat stops getting
them, and reopening it does not take them back. `phone_board.json` names the
chat that has them (the name is from when only the phone used it).

On the computer, when one chat is mounted twice, the newest strip registers in
`active_board.json` and the other is told `superseded`.

A chat draws its strip once. After the first `monitor_board` the extension tells
Goose its tool list changed and offers the tool without a panel, so a model that
calls it again on a tick draws nothing.

Never answer a monitor tool call with an error. The model used on the phone
(`muse-ember-1.1`) retried a refused `monitor_board` hundreds of times in a row
on 2026-12-25, so bad settings and failures come back as ordinary replies.

## Asking follow-ups

The model uses `monitor_session` with the id shown in a digest; it reads Goose,
Claude (`cc:`/UUID/pid) or Codex (`cx:`/id) and caps the reply at 4,000
characters.

| tool | who calls it | what it does |
| --- | --- | --- |
| `monitor_board` | model | renders the strip; returns a status line and the two-line reply to give |
| `monitor_poll` | strip only | `collect.poll()` JSON, cached 20 s |
| `monitor_digest` | model | consumes the pending delta, returns the digest and waiting list |
| `monitor_session` | model | recent blocks for one id, capped |
| `monitor_settings` | model | pause, resume and timing |
| `monitor_dismiss` | model | takes one session off the waiting list |

## Files and state

- `collect.py` - collector: candidates, merging, statuses, waiting list,
  cursors, redaction, budgets, `poll()`/`digest()`.
- `server.py` - MCP extension (JSON-RPC over stdio), log in
  `~/.local/share/goose/session-monitor/server.log`.
- `board.html` - the strip, an MCP App.
- `ticker.py` - posts the ticks of a chat started on the phone.
- `session-monitor.yaml` - the recipe.
- `~/.local/share/goose/session-monitor/state.json` - cursors, statuses,
  pending flags, waiting and dropped sessions. `settings.json` - pause and timing.
  `phone_board.json` - the one chat that gets ticks.

Cursors move only inside `monitor_digest`; a poll never consumes anything. A
fresh monitor therefore loses nothing: it reads the same state and catches up
with one tick.

## Changing it

Run `python3 -m unittest test_collect test_server test_board test_ticker` in
this folder.
`test_board.py` runs the strip in node against a fake host
(`board_harness.js`); it does not check how Goose draws it.

No Goose restart is needed. Open a new `/monitor` chat: it starts its own
`server.py` and reads the strip and recipe again. A monitor that is already
open keeps the old Python until the new one replaces it.

Grouse saves a panel on the phone by its address and never fetches it again,
so the address carries a fingerprint of `board.html` and changes with the file.
It also says `strip-phone-` or `strip-computer-`.

## Cost

- Polling costs no model call. One collection is well under 2 s.
- Each tick, including a retry, costs one model call for the digest reply.
- Each pause, timing or drop request you type is one ordinary chat turn.
- Once the monitor picks up all pending changes, idle stretches cost nothing.
- `collect.py` never calls recall `search`, so no Goose index rebuild.

## Troubleshooting

- **No strip** - check `server.log` for `START` and `CALL monitor_poll` lines;
  the extension is spawned per chat.
- **Ticks stopped** - the chat with the strip was closed, you paused, or a newer
  monitor chat replaced it. The strip does not say which: in `server.log`,
  `ERROR` marks a failed check.
- **No ticks on the phone** - they do not appear by themselves, so pull up at
  the bottom first. Then look in `server.log` for `TICKER started`, `TICK sent`
  and `TICK failed`. Archiving the chat or starting a newer monitor anywhere
  stops them.
- **Chat scrolled far up or another chat shown** - the strip keeps checking while
  it is mounted. If the host unmounts it, reopen the chat; state is in
  `state.json`, so one catch-up tick restores the picture.
- **A very long chat** - open a new window, `/monitor`; nothing is lost.
- **Paused and changes arrive** - they stay pending; after you resume they post
  within the routine interval.
