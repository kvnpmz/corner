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
