#!/usr/bin/env bash
# build.sh - the whole chain, from source to out/master.mp4.  Run from anywhere; it cd's to
# its own folder.  One command rebuilds the deliverable (REPRO-1).
#
#   1. pose_chars.py  reads the Polyfork GLBs' JOINTS/WEIGHTS, computes the arms-down, step
#                     and reach poses with linear-blend skinning maths, and authors the
#                     "Stand" and "Step" clips into media/pilot_stand.glb / pilot_step.glb
#   2. forma          builds the hard-surface set and the car, one .glb each (--scene)
#   3. raea           renders 900 frames at the ENGINE resolution, 540x960, silent
#   4. ffmpeg         lanczos 540->720 into out/up/ (the era's softness)
#   5. grade.py       #FFB877 soft light at 12 % over every frame -> out/graded/
#   6. ffmpeg         h264 / yuv420p / faststart / -an -> out/master.mp4, plus the poster
set -euo pipefail
cd "$(dirname "$0")"

FORMA=/workspace/tools/forma/target/release/forma
RAEA=/workspace/tools/raea-dist/raea/bin/raea

mkdir -p media out/up out/graded stills pal light evidence repro shots era

# 1. characters: skinning maths and clip authoring.  Deterministic - same GLBs in, same
#    clips out, no random numbers.
python3 pose_chars.py > out/pose_chars.txt 2>&1
# 1b. bake the vertex colours into a 256x256 atlas with UVs (RGB565 + 4x4 Bayer).  The
#     mesh, the skin and the clips are untouched: only TEXCOORD_0 and the material's map
#     are added, so the figure is a painted, dithered PS2 surface rather than a mannequin.
python3 bake_atlas.py >> out/pose_chars.txt 2>&1

# 2. set and car
$FORMA eval --scene --out media/set.glb set.forma > out/forma-set.txt
$FORMA eval --scene --out media/car.glb car.forma > out/forma-car.txt

# 3. the engine frames: 540x960, 30 fps, 900 frames = 30.000 s, silent.
#    Rendered straight to PNG (-o DIR), NOT to an mp4: an mp4 intermediate is lossy, and
#    the master would then carry two generations of h264 instead of one (measured: a
#    re-render differed from the master by a mean +2.4/+1.6/+4.0 per channel, 6 % of pixels
#    over 8/255).  From here on the film is a PNG sequence until the final encode.
#    raea prints "APPLIED 900 frames" and then exits non-zero in a post-render goal step
#    ("Cannot find package 'react'", a toolchain fault in this install, not in the film);
#    `|| true` lets the chain continue and step 3b checks the frames, so a real render
#    failure still stops it.
rm -rf out/eng && mkdir -p out/eng
$RAEA render edit.tsx -o out/eng --w 540 --h 960 --fps 30 --frames 900 --quality master \
  > out/raea-render.txt 2>&1 || true

# 3b. prove the render landed: 900 engine frames
ENG=$(ls out/eng/frame-*.png 2>/dev/null | wc -l)
[ "$ENG" = "900" ] || { echo "render produced $ENG frames, expected 900"; exit 1; }

# 4. upscale to the delivery size with lanczos.  This step IS the era read (POST-1: the
#    540->720 softness must be visible at 200 %), so it stays a real resample of the
#    540x960 engine frames - never a native 720 render.
#    raea names its frames frame-00000.png .. frame-00899.png; ffmpeg's image2 demuxer
#    wants f0000.png .. f0899.png, so they are linked, not copied.
rm -rf out/eng2 && mkdir -p out/eng2
for i in $(seq 0 899); do
  ln -sf "../eng/frame-$(printf %05d "$i").png" "out/eng2/f$(printf %04d "$i").png"
done
rm -f out/up/f*.png
ffmpeg -y -loglevel error -framerate 30 -i out/eng2/f%04d.png \
  -vf "scale=720:1280:flags=lanczos" out/up/f%04d.png

# 5. the era's warm grade over every frame
python3 src/grade_dir.py out/up out/graded

# 5b. the frames must be exactly 900 before anything encodes them
UP=$(ls out/up/f*.png 2>/dev/null | wc -l)
GR=$(ls out/graded/f*.png 2>/dev/null | wc -l)
[ "$UP" = "900" ] && [ "$GR" = "900" ] || { echo "frame count wrong: up=$UP graded=$GR"; exit 1; }
# 6. deliver: 720x1280, 30 fps, 30.000 s, h264 / yuv420p / faststart, no audio stream.
#    Encoded to a temp name, and only moved into place once it decodes clean and holds all
#    900 frames - a partial encode must never become out/master.mp4.
#    This build's encoder drops frames on some runs (measured: one run of the same 900 PNGs
#    stopped at 283 frames, "stream 0, offset 0x750b0: partial file"), so the encode is
#    retried until it comes out whole.  A stale or partial master can never reach
#    out/master.mp4: the old one is removed first and only a verified file is moved into
#    place.
#    The faststart move is ffmpeg's own -movflags: it was checked against this build and
#    nine consecutive encodes came out 900/900 and decode-clean with it, so the hand-written
#    moov relocation this chain used to carry is gone.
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

# the moov really is in front of the mdat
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
