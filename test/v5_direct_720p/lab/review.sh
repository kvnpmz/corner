#!/bin/sh
# Fill review/ from the audited movies and the raw frames both versions handed to the encoder.
# The two table movies are byte copies. The comparison movies are new encodes for viewing only.
set -eu
lab=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$lab"
mkdir -p review
v4raw=v5/out/part15/verification/v5/a_v4size_r2/frames.rgb
v5raw=v5/out/part15/verification/v5/a_fast_r2/frames.rgb
cp -n v4/out/part15/verification/speed3/original300/ten.mp4 review/V4_table_300.mp4
cp -n v5/out/part15/verification/v5/a_fast_r2/ten.mp4 review/V5_table_300.mp4
font=v5/media/cast_part15/DejaVuSans-Bold.ttf
raw="-f rawvideo -pix_fmt rgb24 -s 720x1280 -framerate 30"
tags="-color_primaries bt709 -color_trc bt709 -colorspace bt709"
label() { printf "drawtext=fontfile=%s:text='%s':x=14:y=14:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=8" "$font" "$1"; }
ffmpeg -v error -n $raw -i $v4raw $raw -i $v5raw -i review/V5_table_300.mp4 -filter_complex \
  "[0:v]$(label 'V4  lit 1080x1920')[a];[1:v]$(label 'V5  lit 720x1280')[b];[a][b]hstack,scale=out_color_matrix=bt709,format=yuv420p[v]" \
  -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 12 $tags -c:a copy -movflags +faststart review/V4_V5_side_by_side.mp4
zoom="crop=240:426:240:150,scale=720:1278:flags=neighbor"
ffmpeg -v error -n $raw -i $v4raw $raw -i $v5raw -i review/V5_table_300.mp4 -filter_complex \
  "[0:v]$zoom,$(label 'V4  3x pixels')[a];[1:v]$zoom,$(label 'V5  3x pixels')[b];[a][b]hstack,scale=out_color_matrix=bt709,format=yuv420p[v]" \
  -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 10 $tags -c:a copy -movflags +faststart review/V4_V5_zoom_3x.mp4
ls -la review
