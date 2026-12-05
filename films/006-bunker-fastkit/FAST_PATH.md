# FAST_PATH — 006 bunker fastkit

Working dir: `/workspace/films/006-bunker-fastkit`
R: `/workspace/tools/raea-dist/raea/bin/raea`

Read `SPEC.md` first. Follow it exactly.

## 0. Verify snapshot

```bash
cd /workspace/films/006-bunker-fastkit
sha256sum -c SOURCE_HASHES.txt
ffprobe -v error -show_entries format=duration -of csv=p=0 audio/master.wav
for i in 1 2 3 4 5 6; do echo "== $i"; cat audio/asr_$i.json; done
cat audio/script.txt
```

Expected master duration: `30.000000`.

## 1. Proof, max two renders

Only if needed to verify the copied scene bundles:

```bash
"$R" render edit.tsx --at 20,180 -o stills/proof/
```

View proof frames. Fix only a concrete import/bundle error. Do not tune aesthetics here.

## 2. Workprint v1

The composition declares 720×1280, so `--w`/`--h` are ignored. Use `--scale 0.5`.

```bash
mkdir -p workprint/frames
"$R" render edit.tsx --scale 0.5 --fps 30 --frames 900 -o workprint/frames/
ffmpeg -y -v error -framerate 30 -start_number 0 -i workprint/frames/frame_%04d.png -frames:v 900 -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p workprint/video.mp4
ffmpeg -y -v error -i workprint/video.mp4 -i audio/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart workprint/workprint_v1.mp4
cp workprint/workprint_v1.mp4 workprint/workprint.mp4
ffmpeg -y -v error -i workprint/workprint_v1.mp4 -vf "fps=2,scale=240:-1,tile=6x5" -frames:v 1 workprint/contact_sheet.png
```

View `workprint/contact_sheet.png`.

## 3. QA sub-agent prompt

Spawn exactly one read-only QA sub-agent after workprint v1. Paste:

```text
Read-only QA review. Do NOT write, edit, render, encode, stop processes, or touch final/video artifacts. Do not create files. Use reading tools and image viewing only.

Review /workspace/films/006-bunker-fastkit:
- SPEC.md
- workprint/workprint_v1.mp4 by extracting frames only
- workprint/contact_sheet.png
- src/bunker.ts
- src/pose.ts
- src/camera.ts
- src/scene.tsx
- src/shots.ts
- edit.tsx

Report in <=20 lines:
1. Visual quality and composition.
2. Bunker geometry and firing-slit readability.
3. Soldier and rifle positioning.
4. Collision and clipping.
5. Camera continuity.
6. Animation fluidity.
7. Script clarity and educational value.
8. Top three concrete fixes before master render.

Quote exact paths and frame numbers. Do not invent status.
```

Write the returned report to `workprint/qa_report.md`.

## 4. Apply fixes

- Apply at most three concrete fixes from QA.
- Do not tune anything QA did not name.
- Re-render workprint v2 with the same commands, writing `workprint/workprint_v2.mp4`.
- View the contact sheet again.

## 5. Master

Render full-res frames:

```bash
mkdir -p frames/final
"$R" render edit.tsx --fps 30 --frames 900 -o frames/final/
```

Encode and mux:

```bash
ffmpeg -y -v error -framerate 30 -start_number 0 -i frames/final/frame_%04d.png -frames:v 900 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart frames/video_only.mp4
ffmpeg -y -v error -i frames/video_only.mp4 -i audio/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart final.mp4
```

Verify:

```bash
ffprobe -v error -count_frames -show_entries format=duration,size:stream=index,codec_name,width,height,r_frame_rate,nb_read_frames -of json final.mp4 > frames/ffprobe_final.json
/workspace/venv/bin/python scripts/numeric_check.py > frames/numeric_stdout.json 2>&1
if [ -f render.json ]; then "$R" check final.mp4 --manifest render.json -o frames/check.json; fi
```

## 6. Reports

`FINAL_REPORT.md` <=6 lines. Include exact path, ffprobe, numeric result, QA summary, residuals, status.

`WORK_LOG.md` contains exact commands, exit codes, and timings.

If blocked: `STOP_REPORT.md` with exact command, exit code, and evidence path.
