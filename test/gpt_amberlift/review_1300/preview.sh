#!/bin/sh
# Run only from the standalone review directory, inside the project container.
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
root=$PWD
if [ ! -d old ]; then
  mkdir -p old/out/part12
  (cd /workspace/films/ps2/corner && cp -a --parents part12 part5/lib engine audio/part12/mix.wav media kit "$root/old/")
fi
case "${1:-preview}" in
    preview) cd old; exec sh part12/run ../pilot/print_test.py ;;
    control) cd old; exec sh part12/run part12/print.py out/part12/review.mp4 720 4 ;;
    matched) exec python3 run_paired.py ;;
    *) echo "Use preview, control or matched"; exit 1 ;;
esac
