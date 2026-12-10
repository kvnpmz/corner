#!/usr/bin/env bash
# The Corner - Part 2.  Derived from build.sh; every output goes to out/part2/ (out/ itself is part 1, untouched).
# The set (media/set.glb, cards.glb) is used as built by build.sh; the set-generation steps are not rerun here
# because they write out/forma-*.txt and rebuild shared media.
set -euo pipefail
cd "$(dirname "$0")"

RAEA=/workspace/tools/raea-dist/raea/bin/raea
PY=python3
O=out/part2
NF_WANT=$($PY -c "import json;print(json.load(open('storyboard/storyboard.json'))['frames'])")
W=$($PY -c "import json;print(json.load(open('storyboard/storyboard.json'))['format']['width'])")
H=$($PY -c "import json;print(json.load(open('storyboard/storyboard.json'))['format']['height'])")
FPS=$($PY -c "import json;print(json.load(open('storyboard/storyboard.json'))['fps'])")

mkdir -p $O evidence media/part2
for c in marv gus; do for p in sit_car stand_door; do
  cp characters/$c/media/hero_$p.glb media/part2/${c}_$p.glb; done; done
cp characters/marv/media/car_cut.glb media/part2/car_cut.glb
cp car/car_door_w.glb media/part2/car_door_w.glb

$PY kit/part2_blocking.py | tee evidence/part2_blocking.txt

if [ "${SKIP_RENDER:-0}" != "1" ]; then
  rm -rf $O/eng && mkdir -p $O/eng
  $RAEA render edit_part2.tsx -o $O/eng --w $W --h $H --fps $FPS --frames $NF_WANT --quality master \
    > $O/raea-render.txt 2>&1 || true
fi
ENG=$(ls $O/eng/frame-*.png 2>/dev/null | wc -l)
[ "$ENG" = "$NF_WANT" ] || { echo "render produced $ENG frames, expected $NF_WANT"; exit 1; }

rm -f $O/master.tmp.mp4
for attempt in 1 2 3; do
  ffmpeg -y -loglevel error -framerate $FPS -start_number 0 -i $O/eng/frame-%05d.png \
    -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart -an $O/master.tmp.mp4
  NF=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $O/master.tmp.mp4)
  ERR=$(ffmpeg -v error -i $O/master.tmp.mp4 -f null - 2>&1)
  [ -z "$ERR" ] && [ "$NF" = "$NF_WANT" ] && { echo "encode: $NF frames, decodes clean"; break; }
  echo "attempt $attempt: $NF frames - retrying"; rm -f $O/master.tmp.mp4
done
[ -s $O/master.tmp.mp4 ] || { echo "no complete encode"; exit 1; }
mv $O/master.tmp.mp4 $O/master_silent.mp4
ffprobe -v error -show_entries format=duration -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt \
  -of default=nw=1 $O/master_silent.mp4 | tee evidence/part2_format_silent.txt

bash audio/mix_part2.sh
