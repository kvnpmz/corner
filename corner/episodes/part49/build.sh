#!/bin/bash
# Directed scene v1
set -euo pipefail
cd "$(dirname "$0")/../.."
export CORNER_SLOT=episodes/part49 MESA_SHADER_CACHE_DISABLE=true
export PYTHONPATH="$PWD/../tools/corner"
unset PYTHONOPTIMIZE
/workspace/venv/bin/python3 -B -P -m cornerctl.slot_guard 49
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE ROUGH SILENT LIGHT PALE OLD_CAST LABEL BOARD
python3 -B episodes/part49/storage.py
test ! -e films/part49.mp4
test ! -e episodes/part49/checks/release/approval.json
test ! -e episodes/part49/checks/release/state.json
test ! -e episodes/part49/release/approval.json
mkdir -p episodes/part49/{audio,media,checks/night,work/{comparisons,early,detail}}
case ${1:-candidate} in
  movie-setup) exec sh episodes/part49/run -c 'import roster' ;;
  beat|workprint|look|candidate) exec sh episodes/part49/run engine/render_cut.py "${1:-candidate}" "${@:2}" ;;
  voices|approve|prep|models) exec sh episodes/part49/run engine/production.py "$1" ;;
  review) exec sh episodes/part49/run engine/production.py screen episodes/part49/candidate.mp4 ;;
  turn|fit|clip)
    sh episodes/part49/run episodes/part49/prepare.py ready
    shift
    exec sh episodes/part49/run episodes/part49/proof.py "$@" ;;
  *) echo "Unknown build mode $1" >&2; exit 2 ;;
esac
