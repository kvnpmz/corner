#!/usr/bin/env bash
# build.sh - the whole chain, from source to out/master.mp4.  Run from anywhere; it cd's to its
# own folder.  One command rebuilds the deliverable (G-REPRO).
#
#   1. textures.py    procedural painted surfaces -> tex/*.png + tex/manifest.json, each with a
#                     wrap-seam measurement and a declared real size in metres
#   2. street.py      the component library -> set.forma + scene/scene.json + scene/lint.txt
#   3. cast_export.py five characters from one builder: mesh, atlas, skin, clips -> media/cast/
#   4. forma          the set and the car, one .glb each
#   5. uvbake.py      world-scale UVs + faceted normals on both (forma cannot bind an image)
#   6. raea           renders 900 frames at the engine resolution, 540x960, silent
#   7. ffmpeg         lanczos 540->720 into out/up/   (the era's softness)
#   8. grade.py       one warm grade, <= 14 %, over every frame -> out/graded/
#   9. ffmpeg         h264 / yuv420p / faststart / -an -> out/master.mp4, then verify it
set -euo pipefail
cd "$(dirname "$0")"

FORMA=/workspace/tools/forma/target/release/forma
RAEA=/workspace/tools/raea-dist/raea/bin/raea
PY=python3

mkdir -p media/cast media/tex out/up out/graded stills tex scene evidence

# 1. the surfaces.  Fails on a seam, so a bad tile can never reach the render.
$PY kit/textures.py | tee evidence/textures.txt
cp tex/*.png media/tex/                       # raea resolves staticFile() beside edit.tsx
cp tex/manifest.json media/tex/

# 2. the street, and its lint (floating parts, same-material overlaps, prop count)
$PY kit/street.py | tee scene/lint.txt
$PY kit/blocking.py | tee evidence/blocking.txt

# 3. the cast.  kit/cast_export.py is owned elsewhere; this build uses scratch/cast_export_local.py,
#    a copy that adds CPU-baked static poses (raea does not play the skin in this build).
$PY scratch/cast_export_local.py | tee evidence/cast-atlas.txt

# 4. the hard surface
$FORMA eval --scene --out media/set_raw.glb set.forma > out/forma-set.txt
$FORMA eval --scene --out media/cards_raw.glb cards.forma > out/forma-cards.txt
$FORMA eval --scene --out media/car_raw.glb car.forma > out/forma-car.txt

# 5. UVs and faceted normals
$PY kit/uvbake.py media/set_raw.glb media/cards_raw.glb media/car_raw.glb | tee evidence/uvbake.txt
mv media/set_raw.glb media/set.glb
mv media/cards_raw.glb media/cards.glb
mv media/car_raw.glb media/car.glb

# 6. the engine frames: 540x960, 30 fps, 900 frames = 30.000 s, silent.
#    Straight to PNG (-o DIR), never to an mp4: an mp4 intermediate is lossy and the master
#    would then carry two generations of h264 instead of one.
rm -rf out/eng && mkdir -p out/eng
$RAEA render edit.tsx -o out/eng --w 540 --h 960 --fps 30 --frames 900 --quality master \
  > out/raea-render.txt 2>&1 || true
ENG=$(ls out/eng/frame-*.png 2>/dev/null | wc -l)
[ "$ENG" = "900" ] || { echo "render produced $ENG frames, expected 900"; exit 1; }

# 7. upscale: this step IS the era read (540 -> 720 softness), so it stays a real resample of
#    the engine frames, never a native 720 render.
#    raea names its frames frame-00000.png .. frame-00899.png.  ffmpeg's image2 muxer
#    numbers its OUTPUT from f0001 whatever -start_number says, so the whole chain is written
#    in that numbering: the links are f0001..f0900 and every later step reads 1..900.
#    (Getting this wrong once cost a build: ffmpeg wrote f0001..f0900 and the encode opened
#    f0000, which did not exist, and the frame count then failed silently at 899.)
rm -rf out/eng2 && mkdir -p out/eng2
for i in $(seq 0 899); do
  ln -sf "../eng/frame-$(printf %05d "$i").png" "out/eng2/f$(printf %04d "$((i + 1))").png"
done
rm -f out/up/f*.png
ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i out/eng2/f%04d.png \
  -vf "scale=720:1280:flags=lanczos" out/up/f%04d.png

# 8. the grade
#    rm -rf first: the graded folder must never outlive the frames it was made from.  It did
#    once (grade_dir.py used to skip existing outputs), and the build shipped a master graded
#    from an earlier run while every gate reported numbers from that older look.
rm -rf out/graded && mkdir -p out/graded
$PY src/grade_dir.py out/up out/graded

UP=$(ls out/up/f*.png 2>/dev/null | wc -l)
GR=$(ls out/graded/f*.png 2>/dev/null | wc -l)
[ "$UP" = "900" ] && [ "$GR" = "900" ] || { echo "frame count wrong: up=$UP graded=$GR"; exit 1; }

# 9. deliver, only once the encode decodes clean and holds all 900 frames
rm -f out/master.mp4 out/master.tmp.mp4
for attempt in 1 2 3 4 5; do
  ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i out/graded/f%04d.png \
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
mv out/master.tmp.mp4 out/master.mp4
ffmpeg -y -loglevel error -i out/graded/f0481.png -frames:v 1 out/poster.png

# 10. the measurements
$PY kit/gate.py out/master.mp4 --json evidence/gate.json | tee evidence/gate.txt
ffprobe -v error -show_entries format=duration,nb_streams \
  -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt \
  -of default=nw=1 out/master.mp4 | tee evidence/format.txt
echo "master: $NF frames, decodes clean"
