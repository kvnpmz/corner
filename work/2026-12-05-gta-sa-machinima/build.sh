#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

FORMA=/workspace/tools/forma/target/release/forma
RAEA=/workspace/tools/raea-dist/raea/bin/raea

mkdir -p media out/up out/graded stills pal light evidence repro shots era

python3 pose_chars.py > out/pose_chars.txt 2>&1
python3 bake_atlas.py >> out/pose_chars.txt 2>&1

$FORMA eval --scene --out media/set.glb set.forma > out/forma-set.txt
$FORMA eval --scene --out media/car.glb car.forma > out/forma-car.txt

rm -rf out/eng && mkdir -p out/eng
$RAEA render edit.tsx -o out/eng --w 540 --h 960 --fps 30 --frames 900 --quality master \
  > out/raea-render.txt 2>&1 || true

ENG=$(ls out/eng/frame-*.png 2>/dev/null | wc -l)
[ "$ENG" = "900" ] || { echo "render produced $ENG frames, expected 900"; exit 1; }

rm -rf out/eng2 && mkdir -p out/eng2
for i in $(seq 0 899); do
  ln -sf "../eng/frame-$(printf %05d "$i").png" "out/eng2/f$(printf %04d "$i").png"
done
rm -f out/up/f*.png
ffmpeg -y -loglevel error -framerate 30 -i out/eng2/f%04d.png \
  -vf "scale=720:1280:flags=lanczos" out/up/f%04d.png

python3 src/grade_dir.py out/up out/graded

UP=$(ls out/up/f*.png 2>/dev/null | wc -l)
GR=$(ls out/graded/f*.png 2>/dev/null | wc -l)
[ "$UP" = "900" ] && [ "$GR" = "900" ] || { echo "frame count wrong: up=$UP graded=$GR"; exit 1; }
rm -f out/master.mp4 out/master.tmp.mp4
for attempt in 1 2 3 4 5; do
  ffmpeg -y -loglevel error -framerate 30 -i out/graded/f%04d.png \
    -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p \
    -movflags +faststart -an out/master.tmp.mp4 2>/dev/null
  [ -s out/master.tmp.mp4 ] || { echo "attempt $attempt: encoder wrote nothing"; continue; }
  DECODE_ERR=$(ffmpeg -v error -i out/master.tmp.mp4 -f null - 2>&1)
  NF=$(ffprobe -v error -count_frames -select_streams v:0 \
        -show_entries stream=nb_read_frames -of csv=p=0 out/master.tmp.mp4 2>/dev/null)
  if [ -z "$DECODE_ERR" ] && [ "$NF" = "900" ]; then
    echo "encode: complete on attempt $attempt ($NF frames, decodes clean)"
    break
  fi
  echo "attempt $attempt: $NF frames, ${#DECODE_ERR} bytes of decode error - retrying"
  rm -f out/master.tmp.mp4
done
[ -s out/master.tmp.mp4 ] || { echo "no complete encode after 5 attempts"; exit 1; }

python3 - <<'PY'
d = open("out/master.tmp.mp4", "rb").read(400000)
m, md = d.find(b"moov"), d.find(b"mdat")
assert 0 < m < md, f"not faststart: moov at {m}, mdat at {md}"
print(f"faststart: moov at {m}, mdat at {md}")
PY

mv out/master.tmp.mp4 out/master.mp4
ffmpeg -y -loglevel error -i out/graded/f0480.png -frames:v 1 out/poster.png

ffprobe -v error -show_entries format=duration,nb_streams \
  -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt \
  -of default=nw=1 out/master.mp4
echo "master: $NF frames, decodes clean"
