#!/bin/bash
# Directed scene v1
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE ROUGH SILENT LIGHT PALE OLD_CAST LABEL BOARD
python3 -B next/storage.py
test ! -e films/part@N@.mp4
test ! -e next/checks/release/approval.json
test ! -e next/checks/release/state.json
test ! -e next/release/approval.json
mkdir -p next/{audio,media,checks/night,work/{comparisons,early,detail}}
case ${1:-candidate} in
  movie-setup) exec sh next/run -c 'import roster' ;;
  beat|workprint|look|candidate) exec sh next/run engine/render_cut.py "${1:-candidate}" "${@:2}" ;;
  voices|approve|prep|models) exec sh next/run engine/production.py "$1" ;;
  review) exec sh next/run engine/production.py screen next/candidate.mp4 ;;
  turn|fit|clip)
    sh next/run next/prepare.py ready
    shift
    exec sh next/run next/proof.py "$@" ;;
  *) echo "Unknown build mode $1" >&2; exit 2 ;;
esac
