#!/usr/bin/env bash
# Render the middle frame of every Part 3 shot to part3/stills/sNN.png (board frames).
set -euo pipefail
cd "$(dirname "$0")/.."
R=/workspace/tools/raea-dist/raea/bin/raea
python3 -I part3/make_shots.py >/dev/null
python3 -I -c "
import json
at=0
for s in json.load(open('part3/shots.json'))['shots']:
    print(s['id'], at + s['frames'] // 2); at += s['frames']" > /tmp/p3mid.txt
mkdir -p part3/stills
while read id f; do
  "$R" render club.tsx -o part3/stills/s$id.png --frame $f > /tmp/p3s_$id.log 2>&1 && echo "s$id ok" || { echo "s$id FAIL"; tail -3 /tmp/p3s_$id.log; } &
  while [ "$(jobs -r | wc -l)" -ge 6 ]; do sleep 0.5; done
done < /tmp/p3mid.txt
wait
grep -h "raea render:" /tmp/p3s_*.log | sort | uniq -c
