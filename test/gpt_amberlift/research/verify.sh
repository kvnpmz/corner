set -eu
export HOME=$PWD/research REA_VIDEO_HOME=$PWD/research/rea
ffprobe -loglevel error -count_frames -show_entries format=duration,size:stream=codec_name,start_time,duration,r_frame_rate,nb_read_frames,width,height -of json Cedar_Pass.mp4 >research/streams.json
/workspace/tools/rea-video/venv/bin/rea-video compare /workspace/ref/profiles/fragtoons/*Dg0*.mp4 Cedar_Pass.mp4 --every .5 --worst 4 -o research/check >research/compare.log 2>&1 &
/workspace/tools/watch-skill/bin/watch-skill watch "$PWD/Cedar_Pass.mp4" --out-dir "$PWD/research/endwatch" --no-index --no-ocr --no-whisper --timestamps "0.1,1.1,2.2,3.35,4.8" --max-frames 10 >research/endwatch.log 2>&1 &
ffmpeg -v info -i Cedar_Pass.mp4 -af ebur128=peak=true -f null - 2>&1 |tail -13 >research/sound.log &
sh research/local research/stats.py Cedar_Pass.mp4 >research/stats.log &
sh research/local research/end.py
wait
cat research/streams.json research/stats.log research/sound.log; tail -c 390 research/compare.log; head -21 research/endwatch.log
