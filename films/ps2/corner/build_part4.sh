#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
RAEA=/workspace/tools/raea-dist/raea/bin/raea
O=out/part4; NF=1746
python3 kit/texel_tex.py
python3 kit/texel_uv.py media/part3/club_set.glb media/part4/club_set_uv.glb
DROP=-0.6,0.78,-2.0,0.6,0.82,-0.45 RENAME=car_seat_back_p=car_seat_pb,car_headrest_p=car_seat_pb python3 kit/texel_uv.py media/part2/car_cut.glb media/part4/car_cut_uv.glb
python3 kit/texel_uv.py media/part2/car_door_w.glb media/part4/car_door_w_uv.glb
/workspace/tools/blender/blender-5.3.1-linux-x64/blender -b --factory-startup --python kit/bake_hand.py -- media/cast_sh2/destiny.glb SitCarHeld media/part4/destiny_hand_raw.glb > /dev/null 2>&1
(cd club && python3 make_set.py part4)
for n in rear_bench passenger_seat_tipped radio_dial destiny_hand mop_bucket; do python3 kit/texel_uv.py media/part4/$n.glb media/part4/$n.glb; done
[ -f audio/vo/part4/s01_0_marv.raw.wav ] || bash audio/vo/part4/generate.sh
python3 audio/mix_part4.py
if [ "${SKIP_RENDER:-0}" != "1" ]; then
  rm -rf $O/eng && mkdir -p $O/eng
  $RAEA render lift.tsx --composition part4 -o $O/eng --w 720 --h 1280 --fps 30 --frames $NF --quality master > $O/raea-render.txt 2>&1 || true
fi
[ "$(ls $O/eng/frame-*.png | wc -l)" = "$NF" ] || { echo "frame count wrong"; exit 1; }
ffmpeg -y -loglevel error -framerate 30 -start_number 0 -i $O/eng/frame-%05d.png -i audio/part4/premix.wav \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart out/part4.mp4
python3 - <<'P'
import json
from PIL import Image
S = json.load(open("part4/shots.json"))["shots"]; at = 0; tiles = []
for s in S:
    tiles.append(Image.open(f"out/part4/eng/frame-{at + s['frames'] // 2:05d}.png").convert("RGB").resize((240, 427))); at += s["frames"]
c = Image.new("RGB", (240 * 8, 427 * 3))
for i, t in enumerate(tiles): c.paste(t, ((i % 8) * 240, (i // 8) * 427))
c.save("out/part4/contact_sheet.jpg", quality=90)
P
ffprobe -v error -count_frames -show_entries stream=codec_type,width,height,r_frame_rate,nb_read_frames -show_entries format=duration -of default=nw=1 out/part4.mp4
