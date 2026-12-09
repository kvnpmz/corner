# FAST_PATH — 007 tactical explainer

Working dir: `/workspace/films/007-tactical-explainer`
R: `/workspace/tools/raea-dist/raea/bin/raea`

Read `SPEC.md` first. Follow it exactly.

## 0. Verify inputs

```bash
cd /workspace/films/007-tactical-explainer
sha256sum -c AUDIO_ASSET_HASHES.txt
ffprobe -v error -show_entries format=duration -of csv=p=0 audio/master.wav
python3 - <<'PY'
from pathlib import Path
lines=[s.strip() for s in Path('audio/script.txt').read_text().splitlines() if s.strip()]
print(len(lines), sum(len(x.split()) for x in lines))
PY
$R --version | head -2
```

Expected: 6 lines, 85 words, audio 39.000000, raea 0.1.14.

## 1. Write production modules

Write only these new files:

```text
edit.tsx
src/arena.ts
src/pose.ts
src/camera.ts
src/shots.ts
src/scene.tsx
```

Use `reference_v2/*.ts(x)` as API/IK patterns only. Do not copy their bunker/slit scene structure.

## 2. Still gate

```bash
"$R" render edit.tsx --at 98,292,488,683,877,1072 -o stills/
python3 - <<'PY'
from PIL import Image
from pathlib import Path
from subprocess import run
files=sorted(Path('stills').glob('frame*.png'))
print('\n'.join(str(p) for p in files))
run(['magick','montage',*map(str,files),'-tile','3x2','-geometry','540x960+4+4','stills/contact_six.png'],check=False)
PY
/workspace/venv/bin/python scripts/still_gates.py
```

View `stills/contact_six.png` with `read_image`.

Fix still issues before workprint. Cap fixes at three groups.

## 3. Workprint

```bash
mkdir -p workprint/frames
"$R" render edit.tsx --scale 0.5 --fps 30 --frames 1170 -o workprint/frames/
/workspace/venv/bin/python scripts/encode_frames.py workprint/frames workprint/workprint_v1.mp4 audio/master.wav 1170
ffmpeg -y -v error -i workprint/workprint_v1.mp4 -vf "select='not(mod(n,39))',scale=240:-1,tile=6x5" -frames:v 1 -vsync 0 workprint/contact_sheet.png
```

View `workprint/contact_sheet.png` with `read_image`.

Fix only named issues. Then render workprint v2 if needed.

## 4. Master

```bash
mkdir -p frames/final
"$R" render edit.tsx --fps 30 --frames 1170 -o frames/final/
/workspace/venv/bin/python scripts/encode_frames.py frames/final frames/video_only.mp4 audio/master.wav 1170
ffmpeg -y -v error -i frames/video_only.mp4 -i audio/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart final.mp4
```

## 5. Verify

```bash
ffprobe -v error -count_frames -show_entries format=duration,size:stream=index,codec_name,width,height,r_frame_rate,nb_read_frames -of json final.mp4 > frames/ffprobe_final.json
/workspace/venv/bin/python scripts/numeric_check.py > frames/numeric_stdout.json 2>&1
"$R" check final.mp4 -o frames/check.json
```

Treat raea `flash`, `clipping`, `dropout`, `frozen`, `zfight`, and `clips` findings as defects. Fix geometry/camera/overlay causes; do not lower thresholds.

## 6. Reports

- `FINAL_REPORT.md`: <=6 lines.
- `WORK_LOG.md`: exact commands, exit codes, timings.
- `STOP_REPORT.md`: only if blocked, with exact evidence.
