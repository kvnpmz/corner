#!/usr/bin/env bash
# Measure the final clip exactly like the references were measured.
# usage: eval_final.sh CLIP.mp4 OUTDIR
set -euo pipefail
clip=$1; out=$2
here="$(cd "$(dirname "$0")" && pwd)"
py=/workspace/venv/bin/python
mkdir -p "$out"
cd "$here"
$py look_stats.py mine "$clip" 12 | tail -1 > "$out/look_mine.json"
$py motion_stats.py "$clip" > "$out/motion_mine.json"
$py motion_heatmap.py "$clip" "$out/heat_mine.jpg" | tail -1 > "$out/heat_mine.txt"
# side-by-sides with both fragtoons refs at matching relative times
for t in 0.10 0.50 0.90; do
  n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$clip")
  f=$(printf "%.0f" "$(echo "$t * ($n - 1)" | bc -l)")
  ffmpeg -hide_banner -loglevel error -y -i "$clip" -vf "select=eq(n\,$f)" -vframes 1 "$out/mine_t$t.png"
  i=$(printf "%03d" "$(printf "%.0f" "$(echo "1 + $t * 15" | bc -l)")")
  $py compare.py "$out/compare_t$t.jpg" "$out/mine_t$t.png" "frames/fA/f_$i.jpg" "frames/fB/f_$i.jpg"
done
cat "$out/look_mine.json"
grep -E '"(cam_pan_px_per_frame_median|cam_zoom_pct_per_s_median|subject_resid_px_p90_median|mean_frame_diff|total_zoom)"' "$out/motion_mine.json"
cat "$out/heat_mine.txt"
