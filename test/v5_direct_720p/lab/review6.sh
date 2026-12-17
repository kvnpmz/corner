#!/bin/sh
# lab/review6.sh MOVIE.mp4 LABEL SIDE_BY_SIDE.mp4 ZOOM.mp4   review movies for viewing only:
# V5's delivered movie beside another delivered movie, whole frame and the same 3x crop that
# review.sh uses.  Both outputs are new encodes of the two delivered movies.
set -eu
lab=$(cd "$(dirname "$0")/.." && pwd -P)
movie=$(realpath "$1"); text=$2; side=$(realpath -m "$3"); close=$(realpath -m "$4")
cd "$lab"
mkdir -p "$(dirname "$side")" "$(dirname "$close")"
font=v5/media/cast_part15/DejaVuSans-Bold.ttf
tags="-color_primaries bt709 -color_trc bt709 -colorspace bt709"
label() { printf "drawtext=fontfile=%s:text='%s':x=14:y=14:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=8" "$font" "$1"; }
ffmpeg -v error -n -i review/V5_table_300.mp4 -i "$movie" -filter_complex \
  "[0:v]$(label 'V5')[a];[1:v]$(label "$text")[b];[a][b]hstack,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -preset slow -crf 12 $tags -c:a copy -movflags +faststart "$side"
zoom="crop=240:426:240:150,scale=720:1278:flags=neighbor"
ffmpeg -v error -n -i review/V5_table_300.mp4 -i "$movie" -filter_complex \
  "[0:v]$zoom,$(label 'V5  3x pixels')[a];[1:v]$zoom,$(label "$text  3x")[b];[a][b]hstack,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -preset slow -crf 10 $tags -c:a copy -movflags +faststart "$close"
