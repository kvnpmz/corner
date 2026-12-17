#!/usr/bin/env bash
# PNG sequence -> deliverables.
#   OUT_master.mp4 : H.264 CRF 14 (clean master)
#   OUT.mp4        : VP9 ~1 Mbps two-pass, the way the fragtoons downloads are
#                    delivered (720x1280, VP9 ~0.85-1.0 Mbps); the platform
#                    compression is part of the reference look (soft top end)
# usage: encode.sh PNG_DIR OUT_BASENAME [FPS]
set -euo pipefail
src=$1; out=$2; fps=${3:-30}
pat="$src/%04d.png"
[ -e "$src/0001.png" ] || pat="$src/f_%04d.png"
ffmpeg -hide_banner -loglevel error -y -framerate "$fps" -i "$pat" -c:v libx264 -preset slow -crf 14 \
  -pix_fmt yuv420p -movflags +faststart "${out}_master.mp4"
log=$(mktemp -d)/vp9
ffmpeg -hide_banner -loglevel error -y -framerate "$fps" -i "$pat" -c:v libvpx-vp9 -b:v 1000k -row-mt 1 \
  -deadline good -cpu-used 1 -pass 1 -passlogfile "$log" -an -f null /dev/null
ffmpeg -hide_banner -loglevel error -y -framerate "$fps" -i "$pat" -c:v libvpx-vp9 -b:v 1000k -row-mt 1 \
  -deadline good -cpu-used 1 -pass 2 -passlogfile "$log" -pix_fmt yuv420p -movflags +faststart "${out}.mp4"
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,bit_rate \
  -show_entries format=duration -of compact "${out}.mp4" "${out}_master.mp4"
