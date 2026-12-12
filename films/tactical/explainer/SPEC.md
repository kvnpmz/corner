# FROZEN SPEC — tactical open-exposure explainer

Status: frozen. The one-shot agent must not edit this file.

Project: `/workspace/films/007-tactical-explainer`
Mode: one primary agent in one session. No subagents.
Method: spec-driven + `make-the-film` workprint-first.
Model: user will run this session with DeepSeek.

Reference video: `example_1.webm` (source deleted 2026-12-05; 40 cached frames remain in `~/.watch-skill/frames/162caf5bc68a4861/`)
Reference analysis: `reference/example_1/rea/VIDEO.md`
Watch index: `reference/example_1/watch/contact_32.jpg`

Use the reference only as a visual/story target. Do not copy, extract, or reuse its frames.

## 1. Outcome

Produce a 39.000 s vertical educational 3D explainer in the reference style:

> A blue toy soldier learns why stopping in the open gets him killed: cover breaks the line of fire, and the way to win is to keep moving low and reappear on the other side of the crate.

The film must read as a bright, clean tactical diagram with toy soldiers, not a dark cinematic bunker.

## 2. Frozen delivery

- Duration: **39.000 s**
- FPS: 30
- Frames: **1170**
- Master: **1080×1920**
- Workprint: **540×960** via `raea render edit.tsx --scale 0.5 --fps 30 --frames 1170`
- Video: H.264 yuv420p CRF 18 or better
- Audio: AAC 48 kHz stereo from `audio/master.wav`
- Final path: `/workspace/films/007-tactical-explainer/final.mp4`

## 3. Reuse and file rules

Use these as read-only inputs:

```text
audio/script.txt
audio/raw_1.wav ... raw_6.wav
audio/asr_1.json ... asr_6.json
audio/master.wav
audio/shot.wav
media/blue-soldier.glb
media/rifle.glb
AUDIO_ASSET_HASHES.txt
reference_v2/*.ts
reference_v2/*.tsx
scripts/numeric_check.py
scripts/still_gates.py
scripts/camera_path.py
```

Write new production files:

```text
src/arena.ts
src/pose.ts
src/camera.ts
src/shots.ts
src/scene.tsx
edit.tsx
```

Do not edit:

```text
SPEC.md
FAST_PATH.md
AUDIO_ASSET_HASHES.txt
audio/*
media/*
reference_v2/*
```

Do not reuse any prior MP4, PNG, or frame as render input.

## 4. Hard constraints

- No AgentCraft, subagents, worktrees, web search, new installs, three.js/WebGL, Blender, Cycles CPU, or Sculta.
- Use raea native TSX only.
- Do not regenerate voice, music, or SFX. `audio/master.wav` is final.
- Do not copy frames from `example_1.webm`.
- Do not add new shots or locations.
- Do not darken the scene into a bunker interior.
- Do not lower frame count, resolution, bitrate, thresholds, or visual gates.
- Do not create scratch `test_*.tsx` files.
- Do not do broad SDK discovery. One targeted grep is permitted only after a concrete error.
- Treat z-fighting, sunk geometry, floating geometry, and camera occlusions as defects.

## 5. Visual target from the reference

The reference is a bright tactical diagram:

- 9:16 vertical.
- Upper background: saturated blue grid plane / grid wall.
- Ground: pale warm grey, open and readable.
- Walls: low dark grey concrete blocks, not a closed bunker.
- Cover: tan crates / sandbags, blocky and readable.
- Blue soldier: saturated cobalt blue armored toy soldier.
- Red soldier: saturated red armored toy soldier.
- Line of sight: bright orange beam from red rifle toward blue position / crate.
- Captions: white with black outline, lower-center, hard in/out, phrase-by-phrase.
- Camera: smooth high three-quarter moving camera; no hard cuts.
- Characters: small toy-soldier scale, 10–16% of frame height, constant scale.

Our current bunker-slit films are too dark, too interior, too sparse, and too static. This film must be open, bright, and tactical.

## 6. Script and audio — frozen

Use `audio/script.txt` exactly:

1. `If you stop in the open to take aim, you give the enemy time to aim first.`
2. `Drop to one knee and the shot steadies, but you are still a target.`
3. `Cover breaks the line of fire: a crate, a wall, anything solid between.`
4. `Keep moving low, because his rifle stays where he last saw you standing.`
5. `Wait one second, then rise on the other side of the crate instead.`
6. `He aims where you were, not where you are, and that one second saves you.`

Audio is precomputed:

- six ASR-verified lines,
- six 6.5 s beats,
- `audio/master.wav` is 39.000 s,
- rifle shot SFX is already mixed at 19.5 s.

Do not call `raea voice say`, `raea voice hear`, or `raea make sao`.

## 7. Caption timeline — frozen

Burn these captions into the composition in sync with the six audio beats. One fragment at a time. Lower-center. White fill, black outline, line height 5–7% of frame. Hard in/out unless noted.

| Beat | Time | Caption fragments |
|---|---:|---|
| B1 | 0–6.5 s | `If you stop` → `in the open` → `to take aim` → `you give the enemy` → `time to aim first` |
| B2 | 6.5–13.0 s | `Drop to one knee` → `the shot steadies` → `but you are` → `still a target` |
| B3 | 13.0–19.5 s | `Cover breaks` → `the line of fire` → `a crate` → `a wall` → `anything solid` |
| B4 | 19.5–26.0 s | `Keep moving low` → `his rifle stays` → `where he last` → `saw you standing` |
| B5 | 26.0–32.5 s | `Wait one second` → `then rise` → `the other side` → `of the crate` |
| B6 | 32.5–39.0 s | `He aims where you were` → `not where you are` → `that one second` → `saves you` |

Captions must be visible on delivered frames. Do not rely on ASR or subtitle tracks.

## 8. Scene contract

Create one open tactical arena:

- pale grey ground plane,
- blue grid backdrop occupying upper third to half of frame,
- low dark grey perimeter walls,
- 5–7 tan crates / sandbag blocks,
- one blue soldier,
- one red soldier behind cover,
- one orange line-of-sight beam,
- simple hard shadows,
- no fog, DOF, bloom, volumetric haze, or dark interior.

Freeze geometry in `src/arena.ts` as parameters and AABBs. Use pure data and pure functions.

Colors:

```text
ground       #D4D2C8 or similar pale warm grey
wall         #30343A
crate        #B89A5E
blue soldier #155DFF
red soldier  #E23A36
orange beam  #FF6A33
grid         #1466D8 with cyan lines
caption      white with black outline
```

## 9. Character and rifle contract

Use `media/blue-soldier.glb` for both soldiers; refinish one blue and one red.

- Constant object scale for every frame.
- No squash, no fake scale animation.
- Blue soldier moves only a short low path: open → near crate → behind crate → other side.
- Red soldier remains mostly fixed behind cover.
- Rifle is `media/rifle.glb`.
- Both hands must meet the rifle.
- Stock near shoulder when aiming.
- Muzzle flash, if used, must originate at exact muzzle point.
- No soldier–wall, soldier–ground, soldier–crate, or rifle–crate clipping.
- Keep root above ground and inside free space.

Reference `reference_v2/pose.ts` for arm IK and quaternion helpers, but rewrite positions for the open arena.

## 10. Camera contract

Use one continuous `cameraPath` in `src/camera.ts`.

- No cuts.
- No handheld bob.
- No camera inside walls/crates.
- Clearance >=0.40 m from every AABB.
- Camera-to-subject distance >=3.0 m except brief final emphasis.
- High three-quarter tactical view, like the reference.
- Smooth drift, slight zoom, and arc around the arena.
- The red soldier, blue soldier, crates, and orange beam must remain readable in at least four of six look stills.
- Avoid near-wall transit and flat gray occlusion frames.

## 11. Still gate

Render six stills at:

```text
98, 292, 488, 683, 877, 1072
```

Run:

```bash
/workspace/venv/bin/python scripts/still_gates.py
```

Gates:

- six stills present at 1080×1920,
- no dark or blank frames,
- captions present,
- blue and red soldiers present,
- orange line present.

View the contact sheet yourself with `read_image`. Fix the top issues before the workprint.

## 12. Workprint gate

Render a 540×960 workprint with `--scale 0.5`:

```bash
"$R" render edit.tsx --scale 0.5 --fps 30 --frames 1170 -o workprint/frames/
```

Encode with `audio/master.wav`, extract a contact sheet, and view it with `read_image`.

Fix only visible, named problems. Preserve the bright tactical style.

## 13. Master

Render full 1080×1920:

```bash
"$R" render edit.tsx --fps 30 --frames 1170 -o frames/final/
```

Encode:

```bash
ffmpeg -y -v error -framerate 30 -start_number 0 -i frames/final/frame_%04d.png -frames:v 1170 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart frames/video_only.mp4
ffmpeg -y -v error -i frames/video_only.mp4 -i audio/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart final.mp4
```

Verify:

```bash
ffprobe -v error -count_frames -show_entries format=duration,size:stream=index,codec_name,width,height,r_frame_rate,nb_read_frames -of json final.mp4 > frames/ffprobe_final.json
/workspace/venv/bin/python scripts/numeric_check.py > frames/numeric_stdout.json 2>&1
```

## 14. Time budget

- Still gate by 10 minutes.
- Workprint by 20 minutes.
- Master by 45 minutes.
- Hard stop 60 minutes with `STOP_REPORT.md`.

Quality outranks speed. Do not lower gates to save time.

## 15. Definition of done

- `final.mp4`: 39.000 s, 1080×1920, 30 fps, 1170 frames, H.264 + AAC.
- Caption sequence present and readable.
- Bright grid backdrop, pale ground, dark low walls, tan crates.
- Blue and red soldiers read as small toy figures.
- Orange line-of-sight beam visible.
- Continuous camera, no hard cuts.
- No flicker/z-fighting/clipping.
- `frames/numeric.json` passes.
- `FINAL_REPORT.md` <=6 lines.
- `WORK_LOG.md` has commands, exit codes, and timings.

## 16. Copy-paste prompt

See `START_PROMPT.md`.
