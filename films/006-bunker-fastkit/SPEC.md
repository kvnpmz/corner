# FROZEN SPEC — 006 bunker fastkit

Status: frozen. The one-shot agent must not edit this file.

Project: `/workspace/films/006-bunker-fastkit`
Mode: one primary agent in one session. One read-only QA sub-agent only after the workprint.
Method: spec-driven + `make-the-film` workprint-first.
Model: user will run this session with DeepSeek.

## Outcome

Produce a 30.000 s vertical educational 3D explainer:

> A soldier behind a bunker firing slit demonstrates that cover works only when you use its geometry.

The film must reuse the deterministic source snapshot already in this project. Do not rebuild from scratch.

## Frozen delivery

Master:

- `final.mp4`
- 30.000 s
- 720×1280
- 30 fps
- 900 frames
- H.264 yuv420p CRF 18 or better
- AAC 48 kHz stereo from `audio/master.wav`

Workprint:

- `workprint/workprint.mp4`
- 360×640 via `raea render edit.tsx --scale 0.5 --fps 30 --frames 900`
- same 30.000 s clock
- same `audio/master.wav`

## Reuse rules

Use these files as the frozen source:

```text
src/bunker.ts
src/pose.ts
src/camera.ts
src/shots.ts
src/scene.tsx
edit.tsx
media/blue-soldier.glb
media/rifle.glb
audio/raw_1.wav ... raw_6.wav
audio/asr_1.json ... asr_6.json
audio/wind.wav
audio/shot.wav
audio/master.wav
audio/script.txt
scripts/camera_path.py
scripts/still_gates.py
scripts/numeric_check.py
SOURCE_HASHES.txt
```

Do not reuse:

- any frame from 004 or 005,
- any MP4 from 004 or 005,
- any scratch `test_*.tsx`,
- any `stills/test*` folder.

004 and 005 are read-only references only when a concrete error names a missing API or import.

## Hard constraints

- Must use deterministic raea TSX source already copied into this project.
- Must use precomputed audio. Do not regenerate voice, wind, shot, or master mix.
- Must not generate new SFX.
- Must not search the web.
- Must not use AgentCraft, subagents for building, worktrees, three.js/WebGL, Blender Cycles CPU, Forma, or new installs.
- Must not edit `SPEC.md`, `FAST_PATH.md`, source hashes, or quality gates.
- Must not lower frame count, resolution, bitrate, or visual thresholds.
- Must not copy prior frames or MP4s into the render.
- Must not create more than two proof renders.
- Must not create scratch test files.
- Must not do broad SDK discovery. One targeted grep is permitted only after a concrete error.
- Must not tune colors after the workprint unless the QA sub-agent names the issue.
- Must not use `--w`/`--h`. Use `--scale 0.5` for the workprint.

## Script and audio

Use `audio/script.txt` exactly.

Voice is already prepared:

- six `raw_*.wav`
- six ASR JSON files
- `master.wav` mixed to 30.000 s
- no `atempo` above 1.00
- no `--voice`
- no `--pause`

The agent must verify ASR JSON contains the matching six lines and then proceed.

## Visual targets

- Firing slit reads as a narrow horizontal slit, not a square window.
- Ground, sky, concrete, soldier, rifle, and flash are visibly distinct.
- Soldier remains behind the slit with stock at shoulder and barrel through/along the slit.
- Muzzle flash originates at the exact muzzle point.
- No soldier/ground/bunker/rifle clipping.
- One continuous camera path, no cuts, no handheld bob.
- No empty dark doorway section.
- No cropped feet in final beat.
- Background variation remains readable.
- Mean luma >=0.18; background luma >=0.12; no blank/black frames.

## Required workflow

1. Verify copied files and hashes.
2. Run at most two proof stills only if needed to confirm the scene bundles.
3. Render the full workprint at 360×640 with `--scale 0.5`.
4. Encode workprint with `audio/master.wav`.
5. Extract workprint contact sheet and view it.
6. Spawn one read-only QA sub-agent using the prompt in `FAST_PATH.md`.
7. Apply at most three concrete fixes from QA.
8. Re-render workprint v2.
9. Render master at 720×1280.
10. Run numeric check, ffprobe, `raea check`, and final report.

## Time budget

- Workprint by 20 minutes.
- QA fixes by 30 minutes.
- Master by 45 minutes.
- Hard stop at 60 minutes with `STOP_REPORT.md`.

Quality still outranks speed. Do not lower gates to save time.

## Definition of done

- `workprint/workprint_v1.mp4` exists with sound.
- `workprint/contact_sheet.png` exists and was viewed.
- `workprint/qa_report.md` exists.
- `workprint/workprint_v2.mp4` exists after top fixes.
- `final.mp4` exists: 30.000 s, 720×1280, 30 fps, 900 frames, H.264 + AAC.
- `frames/numeric.json` passes.
- `frames/ffprobe_final.json` exists.
- `frames/check.json` exists if `raea check` runs.
- `FINAL_REPORT.md` <=6 lines.
- `WORK_LOG.md` has commands, exit codes, and timings.

## Paste prompt

See `START_PROMPT.md`.
