#!/bin/bash
# Directed scene v1
set -euo pipefail
cd "$(dirname "$0")/../.."
export CORNER_SLOT=episodes/part37 MESA_SHADER_CACHE_DISABLE=true
export PYTHONPATH="$PWD/../tools/corner"
unset PYTHONOPTIMIZE
/workspace/venv/bin/python3 -B -P -m cornerctl.slot_guard 37
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE ROUGH SILENT LIGHT PALE OLD_CAST LABEL BOARD
python3 -B episodes/part37/storage.py
test ! -e films/part37.mp4
test ! -e episodes/part37/checks/release/approval.json
test ! -e episodes/part37/checks/release/state.json
test ! -e episodes/part37/release/approval.json
mkdir -p episodes/part37/{audio,media,checks/night,work/{comparisons,early,detail}}
case ${1:-candidate} in
  movie-setup) exec sh episodes/part37/run -c 'import roster' ;;
  beat|workprint|look|candidate) exec sh episodes/part37/run engine/render_cut.py "${1:-candidate}" "${@:2}" ;;
  voices|approve|prep|models) exec sh episodes/part37/run engine/production.py "$1" ;;
  review) exec sh episodes/part37/run engine/production.py screen episodes/part37/candidate.mp4 ;;
  turn|fit|clip)
    sh episodes/part37/run episodes/part37/prepare.py ready
    shift
    exec sh episodes/part37/run episodes/part37/proof.py "$@" ;;
  *) echo "Unknown build mode $1" >&2; exit 2 ;;
esac
