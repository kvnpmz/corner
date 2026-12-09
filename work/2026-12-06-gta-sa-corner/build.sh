#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

FORMA=/workspace/tools/forma/target/release/forma
RAEA=/workspace/tools/raea-dist/raea/bin/raea
PY=python3

mkdir -p media/cast media/tex out/up out/graded stills tex scene evidence

$PY kit/textures.py | tee evidence/textures.txt
cp tex/*.png media/tex/
cp tex/manifest.json media/tex/

$PY kit/street.py | tee scene/lint.txt
$PY scratch/cast_export_local.py | tee evidence/cast-atlas.txt
# after the cast: blocking samples each drawn pose glb's lowest vertex for ground contact
$PY kit/blocking.py | tee evidence/blocking.txt

$FORMA eval --scene --out media/set_raw.glb set.forma > out/forma-set.txt
$FORMA eval --scene --out media/cards_raw.glb cards.forma > out/forma-cards.txt

$PY kit/uvbake.py media/set_raw.glb media/cards_raw.glb | tee evidence/uvbake.txt
mv media/set_raw.glb media/set.glb
mv media/cards_raw.glb media/cards.glb
# the car is the wedge coupe with the cut passenger door (car/cut_west_door.py), not car.forma
cp car/car_body.glb media/car.glb
cp car/car_door_w.glb media/car_door_w.glb

rm -rf out/eng && mkdir -p out/eng
$RAEA render edit.tsx -o out/eng --w 540 --h 960 --fps 30 --frames 1710 --quality master \
  > out/raea-render.txt 2>&1 || true
ENG=$(ls out/eng/frame-*.png 2>/dev/null | wc -l)
[ "$ENG" = "1710" ] || { echo "render produced $ENG frames, expected 1710"; exit 1; }

rm -rf out/eng2 && mkdir -p out/eng2
for i in $(seq 0 1709); do
  ln -sf "../eng/frame-$(printf %05d "$i").png" "out/eng2/f$(printf %04d "$((i + 1))").png"
done
rm -f out/up/f*.png
ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i out/eng2/f%04d.png \
  -vf "scale=720:1280:flags=lanczos" out/up/f%04d.png

rm -rf out/graded && mkdir -p out/graded
$PY src/grade_dir.py out/up out/graded

UP=$(ls out/up/f*.png 2>/dev/null | wc -l)
GR=$(ls out/graded/f*.png 2>/dev/null | wc -l)
[ "$UP" = "1710" ] && [ "$GR" = "1710" ] || { echo "frame count wrong: up=$UP graded=$GR"; exit 1; }

rm -f out/master.mp4 out/master.tmp.mp4
for attempt in 1 2 3 4 5; do
  ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i out/graded/f%04d.png \
    -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p \
    -movflags +faststart -an out/master.tmp.mp4 2>/dev/null
  [ -s out/master.tmp.mp4 ] || { echo "attempt $attempt: encoder wrote nothing"; continue; }
  DECODE_ERR=$(ffmpeg -v error -i out/master.tmp.mp4 -f null - 2>&1)
  NF=$(ffprobe -v error -count_frames -select_streams v:0 \
        -show_entries stream=nb_read_frames -of csv=p=0 out/master.tmp.mp4 2>/dev/null)
  if [ -z "$DECODE_ERR" ] && [ "$NF" = "1710" ]; then
    echo "encode: complete on attempt $attempt ($NF frames, decodes clean)"
    break
  fi
  echo "attempt $attempt: $NF frames, ${#DECODE_ERR} bytes of decode error - retrying"
  rm -f out/master.tmp.mp4
done
[ -s out/master.tmp.mp4 ] || { echo "no complete encode after 5 attempts"; exit 1; }
mv out/master.tmp.mp4 out/master.mp4
ffmpeg -y -loglevel error -i out/graded/f0481.png -frames:v 1 out/poster.png

$PY kit/gate.py out/master.mp4 --json evidence/gate.json | tee evidence/gate.txt
ffprobe -v error -show_entries format=duration,nb_streams \
  -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt \
  -of default=nw=1 out/master.mp4 | tee evidence/format.txt
echo "master: $NF frames, decodes clean"
