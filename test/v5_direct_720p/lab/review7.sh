#!/bin/sh
# lab/review7.sh OUT.mp4 LABEL=MOVIE.mp4 [LABEL=MOVIE.mp4 ...]   a review movie for viewing only:
# the lamp-lit end of the table and the tie above it in the two wide shots, where the first
# V6 build shimmered, at three times size.  Each shot plays four times, the opening one first.
# Panes are the delivered movies side by side.  The output is a new encode of them.
set -eu
lab=$(cd "$(dirname "$0")/.." && pwd -P)
out=$(realpath -m "$1"); shift
cd "$lab"
font=v5/media/cast_part15/DejaVuSans-Bold.ttf
tags="-color_primaries bt709 -color_trc bt709 -colorspace bt709"
inputs=""; graph=""; panes=""; i=0
for pair in "$@"; do
  text=${pair%%=*}; movie=$(realpath "${pair#*=}")
  inputs="$inputs -i $movie"
  graph="$graph[$i:v]split=2[a$i][b$i];"
  graph="$graph[a$i]trim=start_frame=0:end_frame=26,setpts=PTS-STARTPTS,loop=loop=3:size=26:start=0,setpts=N/30/TB[c$i];"
  graph="$graph[b$i]trim=start_frame=268:end_frame=300,setpts=PTS-STARTPTS,loop=loop=3:size=32:start=0,setpts=N/30/TB[d$i];"
  graph="$graph[c$i][d$i]concat=n=2:v=1:a=0,crop=240:320:480:700,scale=720:960:flags=neighbor,"
  graph="${graph}drawtext=fontfile=$font:text='$text':x=14:y=14:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.65:boxborderw=8[p$i];"
  panes="$panes[p$i]"; i=$((i+1))
done
mkdir -p "$(dirname "$out")"
ffmpeg -v error -n $inputs -filter_complex "$graph${panes}hstack=inputs=$i,format=yuv420p[v]" \
  -map "[v]" -an -r 30 -c:v libx264 -preset slow -crf 10 $tags -movflags +faststart "$out"
