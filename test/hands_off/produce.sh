#!/usr/bin/env bash
set -u
N="${1:?usage: produce.sh N [all|write|plan|build] [direction page]}"
STEP="${2:-all}"
PAGE="${3:-}"
ROOT="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../.." && pwd)"
GUIDES="$ROOT/test/hands_off"
OUT="$GUIDES/part$N"
LOG="$OUT/log.txt"
CORNER="$ROOT/venv/bin/corner"
SCRIPT="$ROOT/corner/scripts/part$N.md"
BRIEF="$ROOT/corner/episodes/part$N/PROMPT.md"
DIRECTION="${PAGE:+ Its direction is in $PAGE.}"

case "$STEP" in all|write|plan|build) ;; *) echo "unknown step $STEP" >&2; exit 2 ;; esac
mkdir -p "$OUT"
exec 9< "$OUT"
flock -n 9 || { echo "Part $N is already being made" >&2; exit 75; }
cd "$ROOT"
hand_back() { [ "$(id -u)" -ne 0 ] || chown -Rh --reference="$ROOT" "$OUT" "$SCRIPT" 2>/dev/null; }
trap hand_back EXIT

say() { printf '%s %s\n' "$(date '+%H:%M:%S')" "$*" >> "$LOG"; }
stop() { say "STOPPED $*"; echo stopped > "$OUT/done"; exit 1; }

chat() {
  local label="$1" file="$OUT/$2" limit="$3" provider="$4" model="$5" name="$6" text="$7" try=1
  if [ -s "$file.txt" ]; then
    while [ -e "$file.try$try.txt" ]; do try=$((try + 1)); done
    mv "$file.txt" "$file.try$try.txt"
    [ -e "$file.err" ] && mv "$file.err" "$file.try$try.err"
  fi
  say "$label chat starts: $text"
  timeout "$limit" goose run --provider "$provider" --model "$model" --name "$name" -q -t "$text" > "$file.txt" 2> "$file.err"
  say "$label chat ended with code $?"
}

write_script() {
  [ -s "$SCRIPT" ] && { say "keeping the script that is there"; return; }
  CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 chat writing 1_writing "${HANDS_OFF_WRITE_SECONDS:-1500}" claude-acp fable "Write The Corner Part $N" \
    "Write The Corner Part $N on your own, following $GUIDES/WRITE_ALONE.md.$DIRECTION"
  [ -s "$SCRIPT" ] || stop "no script at corner/scripts/part$N.md"
}

write_brief() {
  [ -s "$BRIEF" ] && { say "keeping the brief that is there"; return; }
  chat planning 2_planning "${HANDS_OFF_PLAN_SECONDS:-1800}" codex-acp gpt-6.3-astra "Plan The Corner Part $N" \
    "Plan The Corner Part $N using $SCRIPT, following $GUIDES/PLAN_ALONE.md.$DIRECTION"
  [ -s "$BRIEF" ] || stop "no brief at corner/episodes/part$N/PROMPT.md"
}

has_movie() {
  "$CORNER" status "$N" --brief > "$OUT/status.txt" 2>&1
  head -n 1 "$OUT/status.txt" | grep -qE 'candidate-ready|releas'
}

make_film() {
  local kickoff
  has_movie && { say "keeping the review movie that is there"; return; }
  kickoff="$("$CORNER" prompt produce "$N" 2>/dev/null | grep -v '^RESULT')"
  case "$kickoff" in "Make "*) ;; *) stop "corner prompt produce gave no kickoff line" ;; esac
  chat build 3_build "${HANDS_OFF_BUILD_SECONDS:-7200}" codex-acp gpt-6.3-astra "Make The Corner Part $N" "$kickoff"
  has_movie || stop "the build chat ended without a finished review movie"
}

rm -f "$OUT/done"
say "start part $N, $STEP"
case "$STEP" in
  write) write_script ;;
  plan) write_brief ;;
  build) make_film ;;
  all) [ -s "$BRIEF" ] || write_script; write_brief; make_film ;;
esac
say "finished $STEP"
case "$STEP" in all|build) echo finished > "$OUT/done" ;; esac
