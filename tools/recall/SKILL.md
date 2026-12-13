---
name: recall
description: Fast, cheap retrieval from past goose sessions. Use when the user refers to "last time", "the previous session", "what we did before", "yesterday", "earlier", or asks to remember prior context. Far cheaper and faster than the chatrecall extension.
---

# recall

Retrieve facts from past goose sessions without pulling whole conversations
into context. Backed by a ~160 MB FTS5 index over session prose, reasoning
and tool activity.

Do **not** use the `chatrecall` extension for ordinary "what did we do last
time" questions. It scans a 2 GB database and returns 2,000-5,000 tokens of
whole messages. This returns ~100-600 tokens of exactly what was asked for.

## Commands

Script lives at `/workspace/tools/recall/recall.py`. Run it from that directory,
or use the full path.

### What was I doing lately

```bash
python3 recall.py recent -l 10
```

Returns session id, name, timestamp, message count, working dir.
About 90 tokens for 5 sessions. Start here when the user's reference is vague.

Narrow it:

```bash
python3 recall.py recent -l 5 --within 45          # active in the last 45 min
python3 recall.py recent -l 3 --exclude 20261207_59 # skip this session
```

Use `--within` when the user says "active". Plain `-l 3` returns the three most
recently *touched* sessions, which may all be from this same moment.

### Search across all history

```bash
python3 recall.py search "bunker film"
python3 recall.py search '"dash cam"' -l 5   # quoted phrase
```

Returns matching sessions with bracketed snippets around each hit.
~500 tokens for 4 sessions. Prefer specific nouns from the user's question.

Every hit is labelled with where it came from:

```
[assistant]        prose the agent said
[assistant/think]  its reasoning (thinking blocks)
[user/tool]        a tool call or its output
```

Narrow to one origin with `--kind`, which accepts the same names
(`text`, `thinking`, `tool`), repeats, or comma-separates:

```bash
python3 recall.py search "seat_margin" --kind tool     # only tool calls/output
python3 recall.py search "boxy" --kind thinking        # only reasoning
python3 recall.py search "crown" --kind thinking,tool
```

`--per-session N` caps hits shown per session (default 4).

Bare terms are combined with OR. Prefer a few distinct nouns over a sentence.
Words `AND`/`OR`/`NOT`/`NEAR` are ignored, not treated as operators.

### Load the tail of one session

```bash
python3 recall.py show 20261207_10 -n 12
```

Last N visible turns of that session, one line each, newest last. Covers prose,
reasoning and tool activity, tagged `[assistant]`, `[assistant/think]`,
`[assistant/tool]` / `[user/tool]`. The header shows a per-kind tally so you can
see at a glance that an agent is working rather than stuck:

```
20261208_8  GTA SA corner character animation plan
2026-12-07 21:48:35  /workspace  [text:1  tool:265] over last 400 msgs
```

Filter with the same `--kind` (default: everything):

```bash
python3 recall.py show 20261207_10 -n 20 --kind text      # just what it said
python3 recall.py show 20261207_10 -n 30 --kind thinking  # just its reasoning
python3 recall.py show 20261207_10 -n 40 --kind tool      # just the tool trail
```

Turn-context blocks are always skipped. Low-value plumbing is trimmed: tool
payloads are clipped by `--width` here and at index time (500 chars for
requests, 600 for responses, 800 for thinking). This is the right call once you
know the session id.

## Recommended flow

1. `recent` to find candidate sessions (cheap, always first if vague).
2. `show <id>` on the most likely one to get the actual content.
3. `search "terms"` only if `recent` didn't surface the right session.

Never call all three. One or two is usually enough.

## Reading a full message

`show` clips each line to `--width 200`. Raise it to read whole messages:

```bash
python3 recall.py show 20261208_23 -n 4 --kind text --width 3000
```

## Budget

Every command caps output at `--budget` chars, default 4000 (~1000 tokens).
`--budget` works both before and after the subcommand:

```bash
python3 recall.py show 20261207_10 -n 40 --budget 12000
python3 recall.py --budget 12000 show 20261207_10 -n 40
```

Must be >= 1. The truncation notice is counted inside the cap.

## Refreshing the index

The index is a snapshot but refreshes itself. Before a `search`, it compares
its high-water mark against the live database and rebuilds if messages have
arrived since. The rebuild takes ~10 s and happens at most once every 5
minutes, so a burst of searches only pays for it once.

`recent` and `show` read the live database and never touch the index.

The index tracks block kind, so it must match the running script's schema. If
you upgrade `recall.py`/`build_index.py`, an old index is detected and the
scripts tell you to rebuild once — they never silently return stale results.

Force a rebuild manually if you want it fresh right now:

```bash
python3 build_index.py
```

Rebuild is safe to run in the background: it builds to a temp file and swaps
atomically, so a reader never sees a half-written index. If a rebuild fails,
search falls back to the existing index rather than erroring.

## Safety

`sessions.db` is opened `mode=ro` with `PRAGMA query_only=1` in both scripts.
Nothing here can modify your conversation history.

## Claude Code transcripts

Two indexes are kept separate. Every command above (`recent`, `search`,
`show`) still uses Goose's `~/.local/share/goose/recall-index.db` and its
`sessions.db` source. Claude Code commands use
`~/.local/share/goose/recall-claude-index.db` and
`/root/.claude/projects/<slug>/*.jsonl`. Neither index reads the other source;
`build_index.py` never touches the Claude index and `build_claude_index.py`
never touches the Goose index.

Build the Claude index once; later refreshes are incremental:

```bash
python3 build_claude_index.py
python3 build_claude_index.py --full   # rebuild from byte 0
python3 build_claude_index.py --db /tmp/claude-index.db
```

`--db` writes the index elsewhere. A refresh stats each transcript and reads
only complete lines after a stored byte offset; a half-written final line is
deferred to the next refresh. Claude commands auto-refresh at most once every
five minutes.

### PID to session

```bash
python3 recall.py claude-pid 4613
```

Prints pid, session UUID, human name, status, cwd, transcript path, file size
and mtime, and the indexed block tally.

### Live transcript tail (no index required)

```bash
python3 recall.py claude-live 4613 -n 6
python3 recall.py claude-live db21da95-... -n 6 --width 300
```

Reads only the last 256 KiB of the live JSONL, parses complete lines, and
prints the newest blocks last. Works while a transcript is still being written.

### Thinking blocks

```bash
python3 recall.py claude-thinking -n 10
python3 recall.py claude-thinking -n 5 --session 4613
```

Newest thinking blocks across Claude sessions, or one session (UUID or PID).
Each session header carries a `[text:N thinking:N tool:N]` tally.

### Claude search

```bash
python3 recall.py claude-search "bunker film"
python3 recall.py claude-search renderer --kind all -l 5
```

Searches only the Claude index. `--kind` defaults to `thinking`; `--kind all`
enables text and tool blocks too. `--since` and `--per-session` work as in
Goose search.

### Claude sessions

```bash
python3 recall.py claude-recent -l 10
python3 recall.py claude-recent -l 5 --within 30
```

Lists indexed Claude sessions with name, transcript age, message count, cwd,
pid and live status. `--within` filters on transcript mtime.

All five Claude commands accept `--budget` before or after the subcommand.

### Claude safety

Claude commands never open `sessions.db`. Transcripts and session JSON files
are opened `"rb"` only; the only writes are the Claude index, its temp DB
during an atomic swap, and the refresh stamp. Half-written final lines are
deferred, corrupt complete lines are skipped with one stderr warning, and
duplicate transcripts for one session are ignored. If the Claude index is
missing, `claude-search`, `claude-thinking` and `claude-recent` exit 2 with a
`build_claude_index.py` hint; `claude-live` and `claude-pid` still work.

## Codex ACP transcripts

A third, separate index. Every command above still uses Goose's
`~/.local/share/goose/recall-index.db` and its `sessions.db` source; Claude
Code commands use `recall-claude-index.db`. Codex commands use
`~/.local/share/goose/recall-codex-index.db` and the rollout JSONL files under
`/root/.codex/sessions/<yyyy>/<mm>/<dd>/rollout-*.jsonl`. No index reads
another source.

`codex-pid` accepts a rollout UUID, a unique UUID prefix, a filename fragment,
or a thread-name substring. If a prefix matches multiple sessions, provide
more characters. For a Goose session id such as `20261212_25`, it compares
Goose's UTC `created_at` with local rollout filenames and picks the nearest
timestamp within 120 seconds.

Build the Codex index once; later refreshes are incremental:

```bash
python3 build_codex_index.py
python3 build_codex_index.py --full   # rebuild from byte 0
python3 build_codex_index.py --db /tmp/codex-index.db
```

`--db` writes the index elsewhere. A refresh stats each rollout and reads
only complete lines after a stored byte offset; a half-written final line is
deferred to the next refresh. Codex indexed commands auto-refresh at most
once every five minutes.

### Session id to rollout

```bash
python3 recall.py codex-pid 20261212_25
python3 recall.py codex-pid 01a26ca4
```

Prints rollout session UUID, Goose `cx:` id, thread name, model, cwd,
originator, transcript path, file size and mtime, and the indexed block
tally.

### Live rollout tail (no index required)

```bash
python3 recall.py codex-live 20261212_25 -n 6
python3 recall.py codex-live 01a26ca4 -n 6 --width 300
```

Reads metadata from the rollout header and displays complete lines from
the last 1 MiB with the newest blocks last. It renders user and assistant
messages (including commentary and final answers) as `text`, `custom_tool_call`/
`function_call` + outputs as `tool`, and reasoning summaries as `thinking`.
Works while a rollout is still being written. Accepts a Goose session id,
rollout UUID/prefix, filename fragment, or thread-name substring.

### Thinking blocks

```bash
python3 recall.py codex-thinking -n 10
python3 recall.py codex-thinking -n 5 --session 20261212_25
```

Newest thinking blocks across Codex sessions, or one session. Most Codex
reasoning blocks are encrypted (`encrypted_content`) with empty summaries and
are **not** indexed — only blocks with readable summary text appear. An empty
result here is normal for Codex; use `codex-live` for the observable trail.

### Codex search

```bash
python3 recall.py codex-search "bunker film"
python3 recall.py codex-search renderer --kind all -l 5
```

Searches only the Codex index. `--kind` defaults to all kinds
(`text`, `thinking`, `tool`); repeat or comma-separate to narrow.
`--since` and `--per-session` work as in Goose search.

### Codex sessions

```bash
python3 recall.py codex-recent -l 10
python3 recall.py codex-recent -l 5 --within 30
```

Lists indexed Codex sessions with thread name, rollout age, message count,
cwd, model and originator. `--within` filters on rollout mtime. Raw
(`codex_exec`) and TUI (`codex-tui`) rollouts appear here too, not just
Goose-hosted ACP ones.

All five Codex commands accept `--budget` before or after the subcommand.

### Codex safety

Indexed Codex commands open the Goose `sessions.db` only to resolve a Goose
session id to its `created_at` (read-only, `mode=ro`); they never write it.
Rollouts and the session index are opened `"rb"` only; the only writes are
the Codex index, its temp DB during an atomic swap, and the refresh stamp.
The builder defers unfinished final lines and warns on corrupt complete lines.
When multiple files share a session UUID, live lookups and the builder both
use the most recently modified copy.
If the Codex index is missing, `codex-search`, `codex-thinking` and
`codex-recent` exit 2 with a `build_codex_index.py` hint; `codex-live` and
`codex-pid` still work.
