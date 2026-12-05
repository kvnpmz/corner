# FAST_PATH_V3 — bunker explainer

Read this before discovery. Use these commands and paths in order. Do not broadly search SDK source unless a specific error names a missing API.

Working dir: `/workspace/films/004-bunker-explainer`

Read-only references:
- `/workspace/films/003-soldier-v2/FAST_PATH.md`
- `/workspace/films/003-soldier-v2/edit.tsx`
- `/workspace/films/003-soldier-v2/src/scene.tsx`
- `/workspace/films/003-soldier-v2/src/shots.ts`
- `/workspace/films/003-soldier-v2/scripts/still_gates.py`
- `/workspace/films/003-soldier-v2/scripts/numeric_check.py`
- `/workspace/films/003-soldier-v2/scripts/voice_check.py`
- `/workspace/films/003-soldier-v2/WORK_LOG.md`

## Known raea APIs

- `raea/camera`: `Camera3d`, `cameraPath`, `Label`
- `raea/3d`: `Canvas3D`, `Model`, `Text3D`
- `raea/mesh`: `Mesh3d`, `Cuboid`, `Sphere`
- `raea/pbr`: `StandardMaterial`
- `raea/transform`: `Transform`, `Quat`
- `raea/color`: `Srgba`
- `raea/light`: `AmbientLight`, `DirectionalLight`, `PointLight`, `Shadows`
- `Text3D`: supported props include `size`, `depth`, `weight`, `read`. Do not use `type-small` or `type-angle`.
- `fog` is wrong. Use `fog_enabled`.
- Use `path.check()` and require an empty result.

## 0. Preflight

```bash
set -e
R=/workspace/tools/raea-dist/raea/bin/raea
"$R" --version | head -2
ffmpeg -version | head -2
/workspace/venv/bin/python -c 'import PIL,numpy;print(PIL.__version__,numpy.__version__)'
mkdir -p media stills frames/probe frames/final frames/audio frames/critic src scripts evidence
```

## 1. Assets

```bash
cp /workspace/films/003-soldier-v2/media/blue-soldier.glb media/blue-soldier.glb
cp /workspace/assets/film-kit/kit_parts/bolt-action-rifle-2f1793.glb media/rifle.glb
sha256sum media/*.glb > ASSETS.md
```

Use only these two models. Build bunker/ground/background from deterministic geometry.

## 2. Deterministic modules

Create:

```text
src/bunker.ts     BUNKER params, box AABBs, clearance checks
src/pose.ts       RIG_SCALE, AIM_NODES, poseRifle(actor), muzzle point
src/camera.ts     cameraPath keys at 0,150,300,450,600,750,899
src/shots.ts      six beat markers, no cuts
src/scene.tsx     geometry, lights, materials, labels, muzzle flash
edit.tsx          composition root
```

Bunker parameters must match `SPEC.md` §7.

## 3. Still render

```bash
"$R" render edit.tsx --at 15,165,315,465,615,885 -o stills/ 2>&1 | tee stills/stills.log
magick montage stills/frame-*.png -tile 3x2 -geometry 640x360+4+4 stills/contact_six.png
identify stills/contact_six.png
```

Then view `stills/contact_six.png` with `read_image`.

## 4. Still gates

Copy and re-parameterize v2 `scripts/still_gates.py`.

Run:

```bash
/workspace/venv/bin/python scripts/still_gates.py > stills/gates_stdout.json 2>&1
```

Required outputs:

- `passed: true`
- no flat gray occluder
- min luma >=0.18
- min background luma >=0.12
- hero height 10–16% in most frames
- max beat jump <=3 percentage points
- camera clearance >=0.40 m
- muzzle inside slit AABB
- red/sign or educational label readable in B6

## 5. QA sub-agent prompt

Use one read-only sub-agent only at this gate. Paste:

```text
Read-only QA review. Do NOT write, edit, render, encode, stop processes, or touch final/video artifacts.

Review /workspace/films/004-bunker-explainer:
- SPEC.md
- FAST_PATH.md
- stills/contact_six.png with image viewing
- stills/gates.json and stills/gates_stdout.json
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
4. Collision and clipping risks.
5. Camera continuity and clearance.
6. Animation fluidity.
7. Script clarity and educational value.
8. Top three concrete fixes before full render.

Quote exact paths and values. Do not invent status.
```

The primary agent must apply the top three concrete fixes and re-run stills/gates before the probe.

## 6. Probe and chunks

```bash
"$R" render edit.tsx --at 0,1,2,3,4,5,6,7,8,9 -o frames/probe/ 2>&1 | tee frames/probe.log
```

Proceed only when projected 900-frame time <=600 s.

```bash
for s in 0 150 300 450 600 750; do
  e=$((s+149))
  timeout 280 "$R" render edit.tsx --frames "$s:$e" -o frames/final/ 2>&1 | tee "frames/chunk_${s}_${e}.log"
done
```

Verify 900 frames before encoding.

## 7. Voice

```bash
for i in 1 2 3 4 5 6; do
  "$R" voice say "$LINE_$i" -o "frames/voice_raw_$i.wav"
  ffmpeg -y -v error -i "frames/voice_raw_$i.wav" -filter:a "atempo=1.00,apad,atrim=0:5" -ar 48000 -ac 2 "frames/voice_$i.wav"
  "$R" voice hear "frames/voice_$i.wav" > "frames/voice_$i.asr.json"
done
ffmpeg -y -v error -f concat -safe 0 -i frames/voice_list.txt -filter:a "loudnorm=I=-14:TP=-1.5:LRA=11" frames/audio/master.wav
```

No `--voice`. No `--pause`. No `atempo` above 1.00. If a line exceeds 5.0 s, shorten the line and regenerate.

## 8. Encode and verify

```bash
ffmpeg -y -v error -framerate 30 -start_number 0 -i frames/final/frame_%04d.png -frames:v 900 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart frames/video_only.mp4
ffmpeg -y -v error -i frames/video_only.mp4 -i frames/audio/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart final.mp4
ffprobe -v error -count_frames -show_entries format=duration,size:stream=index,codec_name,width,height,r_frame_rate,nb_read_frames -of json final.mp4 > frames/ffprobe_final.json
"$R" check final.mp4 --manifest render.json -o frames/check.json
/workspace/venv/bin/python scripts/numeric_check.py final.mp4 frames/numeric.json
```

## 9. Reports

- `WORK_LOG.md`: exact commands, exit codes, timings.
- `FINAL_REPORT.md`: <=6 lines.
- `frames/critic/report.md`: honest visual verdict.
- `STOP_REPORT.md`: only if blocked, with exact command, exit code, and evidence path.
