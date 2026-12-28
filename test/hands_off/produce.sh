#!/usr/bin/env bash
set -u
N="$1"
ROOT=/workspace
OUT="$ROOT/test/hands_off/part$N"
CORNER="$ROOT/venv/bin/corner"
mkdir -p "$OUT"
LOG="$OUT/log.txt"
say() { printf '%s %s\n' "$(date '+%H:%M:%S')" "$*" >> "$LOG"; }
stop() { say "STOPPED $*"; echo stopped > "$OUT/done"; exit 1; }
cd "$ROOT"
rm -f "$OUT/done"
say "start part $N"

WRITE="Write one new Corner episode on your own, following /workspace/corner/WRITING.md. The owner is not in this chat and will first see the finished film, so ask nothing. Think of five ideas, pick the funniest yourself and save only that one as /workspace/corner/scripts/part$N.md in the shape WRITING.md describes. The owner likes each film to have the pink coupe, one of their two songs and a gun moment that is safe for YouTube and TikTok, where they fit. Then stop."
say "writing chat starts"
timeout 1500 goose run --provider claude-acp --model fable --name "Write The Corner Part $N" -q -t "$WRITE" > "$OUT/1_writing.txt" 2> "$OUT/1_writing.err"
say "writing chat ended with code $?"
[ -s "$ROOT/corner/scripts/part$N.md" ] || stop "no script at corner/scripts/part$N.md"

PLAN="Plan The Corner Part $N using /workspace/corner/scripts/part$N.md, following /workspace/test/hands_off/PLAN_ALONE.md."
say "planning chat starts"
timeout 1800 goose run --provider codex-acp --model gpt-6.3-astra --name "Plan The Corner Part $N" -q -t "$PLAN" > "$OUT/2_planning.txt" 2> "$OUT/2_planning.err"
say "planning chat ended with code $?"
[ -s "$ROOT/corner/episodes/part$N/PROMPT.md" ] || stop "no brief at corner/episodes/part$N/PROMPT.md"

MAKE="$("$CORNER" prompt produce "$N" 2>/dev/null | grep -m1 '^Make ')"
[ -n "$MAKE" ] || stop "corner prompt produce gave no kickoff line"
say "build chat starts: $MAKE"
timeout 7200 goose run --provider codex-acp --model gpt-6.3-astra --name "Make The Corner Part $N" -q -t "$MAKE" > "$OUT/3_build.txt" 2> "$OUT/3_build.err"
say "build chat ended with code $?"
"$CORNER" status "$N" --brief > "$OUT/status.txt" 2>&1
say "finished"
echo finished > "$OUT/done"
