#!/usr/bin/env bash
# turnaround of one baked pose: ./turn.sh stand_booth -> v/turnaround_<pose>.jpg
set -euo pipefail
cd "$(dirname "$0")"
RAEA=/workspace/tools/raea-dist/raea/bin/raea
P=${1:-stand_booth}; SEAT=${2:-false}
source ./look.env
for az in 0 60 180 300; do
  cat > turn_$az.tsx <<T
import { Composition, registerRoot } from "raea";
import { Studio } from "./studio";
registerRoot(() => (
  <Composition id="pose" component={() => <Studio glb="hero_$P.glb" az={$az} seat={$SEAT} />}
    width={720} height={1280} fps={30} durationInFrames={1} />
));
T
  "$RAEA" render turn_$az.tsx -o v/turn_$az.png --frame 0 >/tmp/dt_$az.log 2>&1 &
done; wait
for az in 0 60 180 300; do
  python3 kit/finish6.py v/turn_$az.png /tmp/f_$az.png 0 0.15 0.0
  python3 kit/post.py /tmp/f_$az.png v/turn_${az}_g.png 1 1.0 1.3
done
python3 - "$P" <<'PY'
import sys
from PIL import Image
ims=[Image.open(f'v/turn_{a}_g.png').convert('RGB') for a in (0,60,180,300)]
w,h=ims[0].size;s=Image.new('RGB',(w*4,h))
[s.paste(im,(i*w,0)) for i,im in enumerate(ims)];s.resize((w*2,h//2)).save(f'v/turnaround_{sys.argv[1]}.jpg')
PY
