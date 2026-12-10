#!/usr/bin/env bash
# premix -> -14 LUFS / -1 dBTP (two-pass loudnorm, linear) -> mux onto the silent picture, -c:v copy
set -euo pipefail
cd "$(dirname "$0")/.."
python3 audio/mix.py
M=$(ffmpeg -hide_banner -i audio/premix.wav -af loudnorm=I=-14:TP=-1.3:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i audio/premix.wav -af "loudnorm=I=-14:TP=-1.3:LRA=11:linear=true:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),aresample=48000" \
  -c:a pcm_s24le audio/mix.wav
cp out/master.mp4 out/master_silent.mp4
ffmpeg -v error -y -i out/master_silent.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart out/master_sound.mp4
echo "--- mix.wav"
ffmpeg -hide_banner -i audio/mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary | grep -E "I:|Peak:"
echo "--- master_sound.mp4 (after AAC)"
ffmpeg -hide_banner -i out/master_sound.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary | grep -E "I:|Peak:"
ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of compact out/master_sound.mp4
