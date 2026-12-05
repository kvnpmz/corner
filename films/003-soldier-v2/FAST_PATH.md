# FAST_PATH — tested v1 commands, copied for v2

Purpose: remove discovery waste. Follow these commands in order. Do not broadly search the raea SDK unless a specific error names a missing API. After one targeted grep, write `STOP_REPORT.md` with exact evidence if still blocked.

Working dir for every command below: `/workspace/films/003-soldier-v2`

Reference only, read-only:
- `/workspace/films/002-one-session-soldier/edit.tsx`
- `/workspace/films/002-one-session-soldier/src/scene.tsx`
- `/workspace/films/002-one-session-soldier/src/shots.ts`
- `/workspace/films/002-one-session-soldier/WORK_LOG.md`
- `/workspace/films/002-one-session-soldier/frames/numeric.json`
- `/workspace/films/002-one-session-soldier/frames/check.json`
- `/workspace/films/001-first-3d-film/fast-lane-006/scripts/audio006.py`
- `/workspace/films/001-first-3d-film/fast-lane-006/scripts/probe006.py`

## 0. Preflight

```bash
set -e
R=/workspace/tools/raea-dist/raea/bin/raea
"$R" --version | head -2
ffmpeg -version | head -2
/workspace/venv/bin/python -c 'import PIL,numpy;print(PIL.__version__,numpy.__version__)'
mkdir -p media stills frames/probe frames/final src evidence
```

Expected raea version observed in v1: `0.1.14`.

## 1. Layout

```bash
convert -background none layout_path.svg layout_path.png
identify layout_path.png
```

Then call `read_image` on `layout_path.png`. Continue only after confirming six beat markers and one camera path.

## 2. Assets

```bash
cp /workspace/assets/film-kit/kit_parts/infantry-rifleman-c1c0a5.glb media/blue-soldier.glb
cp /workspace/assets/film-kit/kit_parts/infantry-rifleman-c1c0a5.glb media/red-soldier.glb
cp /workspace/films/002-one-session-soldier/media/bunker.glb media/bunker.glb
cp /workspace/films/002-one-session-soldier/media/crate.glb media/crate.glb
cp /workspace/films/002-one-session-soldier/media/panel.glb media/panel.glb
sha256sum media/*.glb > ASSETS.md
```

Do not fetch new assets unless a GLB is unreadable. If unreadable, write `STOP_REPORT.md`.

## 3. Known raea API facts from v1

- `fog` is wrong. Use `fog_enabled`.
- `clipPose("crouch").squash` caused scale jumps. Do not apply squash to object scale.
- `Text3D` rejects `type-small` and `type-angle`. Use supported props only.
- Light wrappers live in `/workspace/tools/raea-dist/raea/share/raea/sdk/render/src/3d/lights.tsx`.
- `PointLight`, `DirectionalLight`, and `AmbientLight` are available.
- `state.blue.recoil` must exist before any still render.

## 4. Still render

```bash
"$R" render edit.tsx --at 15,165,315,465,615,885 -o stills/ 2>&1 | tee stills/stills.log
```

Assemble the contact sheet:

```bash
convert stills/frame-*.png -tile 3x2 -geometry 640x360+4+4 stills/contact_six.png
```

Then call `read_image` on `stills/contact_six.png`.

Still gates before full render:
- no flat gray occluder frame,
- no near-black background,
- hero silhouette 10–16% frame height,
- red hologram visible in B6,
- camera clearance >=0.40 m from geometry.

## 5. Probe and chunks

```bash
"$R" render edit.tsx --at 0,1,2,3,4,5,6,7,8,9 -o frames/probe/ 2>&1 | tee frames/probe.log
```

Record elapsed and projected 900-frame time. Proceed only when projection <=600 s.

Known v1 timing: 10-frame probe `2.422 s`, projected 900 frames `218.0 s`, actual six 150-frame chunks `31 s + 30 s` wall for first four chunks.

Chunk loop:

```bash
for s in 0 150 300 450 600 750; do
  e=$((s+149))
  timeout 280 "$R" render edit.tsx --frames "$s:$e" -o frames/final/ 2>&1 | tee "frames/chunk_${s}_${e}.log"
done
```

Verify 900 frames before encoding.

## 6. Voice

Natural pace recipe. Use no `--voice`, no `--pause`, no `atempo` above 1.10.

```bash
for i in 1 2 3 4 5 6; do
  "$R" voice say "$LINE_$i" -o "frames/voice_raw_$i.wav"
  ffmpeg -y -v error -i "frames/voice_raw_$i.wav" -filter:a "atempo=1.00,apad,atrim=0:5" -ar 48000 -ac 2 "frames/voice_$i.wav"
  "$R" voice hear "frames/voice_$i.wav" > "frames/voice_$i.asr.json"
done
```

If a line exceeds 5.0 s or fails ASR, shorten the text. Do not increase `atempo`.

Mix:

```bash
ffmpeg -y -v error -f concat -safe 0 -i frames/voice_list.txt -filter:a "loudnorm=I=-14:TP=-1.5:LRA=11" frames/audio/master.wav
```

## 7. Encode and mux

```bash
ffmpeg -y -v error -framerate 30 -start_number 0 -i frames/final/frame_%04d.png -frames:v 900 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart frames/video_only.mp4
ffmpeg -y -v error -i frames/video_only.mp4 -i frames/audio/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart final.mp4
```

## 8. Verification

```bash
ffprobe -v error -count_frames -show_entries format=duration,size:stream=index,codec_name,width,height,r_frame_rate,nb_read_frames -of json final.mp4 > frames/ffprobe_final.json
"$R" check final.mp4 --manifest render.json -o frames/check.json
```

No reusable numeric script exists in v1. Read `/workspace/films/002-one-session-soldier/WORK_LOG.md` for the exact numeric method, implement it as `scripts/numeric_check.py` inside v2, then run:

```bash
/workspace/venv/bin/python scripts/numeric_check.py final.mp4 frames/numeric.json
```

Do not search broadly for a script. Implement once from the recorded v1 method and reuse it.

## 9. Report templates

Write short reports from measured values. Keep each concise.

- `WORK_LOG.md`: exact commands, exit codes, timings.
- `FINAL_REPORT.md`: <=6 lines.
- `STOP_REPORT.md`: only if blocked; include exact command, exit code, and evidence path.
