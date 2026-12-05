# FROZEN SPEC — soldier v2, miniature continuous camera

Status: frozen after creation. The one-shot agent must not edit this file.

Created: 2026-12-04
Project: `/workspace/films/003-soldier-v2`
Mode: one Goose session, one agent, no AgentCraft, no subagents, no worktrees.
Quality priority: preserve the ~80–90% quality already reached in v1; fix the listed residuals. Speed gains must come from removing discovery and reporting waste, not from lowering quality.

## 1. Outcome

Deliver one original 30.000 s vertical 3D film:

> A miniature blue soldier moves through a dim bunker while a red hologram waits at the end. The camera travels through the set in one continuous move. The final wall panel reads `SIMULATION 47 — FAILED`.

The camera, not the characters, carries most of the motion. Soldiers read as small toy figurines in a larger bunker, not as Minecraft-sized close-ups.

## 2. Non-negotiable constraints

- One agent, one session.
- Read `/workspace/films/003-soldier-v2/FAST_PATH.md` before any discovery.
- Use `/workspace/films/002-one-session-soldier/` as the v1 reference for assets, raea patterns, and known-good commands.
- Do not copy or reuse any v1 frame, PNG, MP4, or contact sheet as a render input.
- Do not use AgentCraft, subagents, worktrees, web search, or new installs.
- Do not use three.js/WebGL, Blender Cycles CPU, or a new renderer.
- Do not edit this `SPEC.md`, thresholds, gates, or renderer profiles.
- Do not use `atempo` above 1.10.
- Do not scale a character object to fake crouching.
- Do not place the camera inside jambs, crates, walls, or cover.
- Do not lower frame count, resolution, bitrate, or visual thresholds to save time.

## 3. Frozen delivery target

- Duration: 30.000 s
- FPS: 30
- Frames: 900
- Resolution: 720×1280 vertical
- Video: H.264, yuv420p, CRF 18 or better
- Audio: AAC, 48 kHz stereo, around -14 LUFS
- Final path: `/workspace/films/003-soldier-v2/final.mp4`

## 4. Voice contract — fixed from v1 failure

- Script length: **80–95 words total**.
- Six beats, each 13–17 words.
- Natural narration pace. Target ~2.8–3.2 words/s.
- Use default `raea voice say "$line"` with no `--voice` and no `--pause`.
- If a generated line exceeds 5.0 s, shorten the line. Do not speed it up.
- `ffmpeg atempo` must stay at 1.00 or 1.10 maximum.
- Run `raea voice hear` on every final line.
- Every line must be intelligible in ASR.
- The final VO must sound natural inside 30 s, not rushed.

## 5. Visual contract — fixed from v1 failure

### Lighting

- Background walls and floor must read as concrete, not near-black.
- No frame mean luma below 0.18.
- No background region mean luma below 0.12.
- No exposure value below -2.5 stops in any delivered frame.
- Blank-frame count must be 0.
- Black-frame count must be 0.
- Use higher ambient fill and key light than v1. Do not solve darkness by lifting only the foreground.

### Character scale

- Soldiers must read as miniature figurines inside a larger bunker.
- Hero silhouette height must occupy 10–16% of frame height in most frames.
- Hero height must not change by more than 3 percentage points between clips.
- Crouch must be a rig/joint pose or a small controlled root-height change.
- Object scale must remain constant across all clips.
- Red hologram must remain stationary and visible in the reveal beat.

### Character movement

- Blue soldier total travel must be <=2.0 m over 30 s.
- Red soldier/hologram must not walk.
- Use short walk segments only at beats 1 and 4.
- Most motion must come from the camera.
- Remove sine-based micro jitter from character heading and root motion.
- Clip switches must not alter object scale.

### Camera

- Use one continuous moving camera across all 900 frames.
- No hard cuts between six shots. Six story beats must be markers along one camera path.
- Camera must travel through the bunker, move around cover, drift closer, pull back, and reveal the panel.
- Camera path must maintain >=0.40 m clearance from all jambs, walls, crates, and cover props.
- A rendered still must show no flat gray occluder frame.
- Camera-to-hero distance must stay >=3.0 m except for the final panel insert.
- Final panel insert may tighten only after the red hologram is visible.

## 6. Six story beats on one camera path

| Beat | Frames | Camera event | Character event | VO beat |
|---|---:|---|---|---|
| B1 | 0–149 | Enter bunker, low glide past doorway | Blue takes 1 short step | “A blue soldier enters an empty bunker.” |
| B2 | 150–299 | Track past first crate toward corridor | Blue raises rifle and holds | “A red hologram waits at the far end.” |
| B3 | 300–449 | Slow arc around crate, brief muzzle flash | Blue fires once | “He fires at a target that cannot bleed.” |
| B4 | 450–599 | Pull back, drift through cover lane | Blue takes 1 short step | “Every room is empty. Every shot lands.” |
| B5 | 600–749 | Push toward the still red figure | Blue holds, red does not move | “Red never runs. Red never blinks.” |
| B6 | 750–899 | Pan to wall panel, small final tighten | Blue stays still | “The test was whether he would fire.” |

Final on-screen text: `SIMULATION 47 — FAILED`.

## 7. Fast execution checklist

1. Read `FAST_PATH.md`. Use the commands there. Do not broadly search the SDK unless a concrete error requires it.
2. Create `layout_path.svg` and `layout_path.png`: one continuous camera spline, six beat markers, hero path, cover props, key light direction, and final panel position.
3. View `layout_path.png` with `read_image`.
4. Copy the five v1 GLBs into `media/`. Recompute hashes into `ASSETS.md`.
5. Write `src/edit.tsx` and `src/scene.tsx` from the v1 patterns. Apply the v2 lighting, scale, motion, and camera rules.
6. Render six stills at frames `15,165,315,465,615,885`. Assemble `stills/contact_six.png`.
7. View `contact_six.png`. Apply at most three fix groups.
8. Run the still-side gates: luma floor, hero-height range, camera clearance, red visibility in B6, no gray occluder.
9. Run the 10-frame probe. Project full render. Proceed only when projection <=600 s.
10. Render 900 frames in six chunks of 150 frames.
11. Generate six VO lines using the frozen voice contract. Mix with loudnorm.
12. Encode and mux.
13. Run ffprobe, `raea check`, numeric check, critic, and final report.

## 8. Time budget

- Target wall time: 5–10 min.
- Soft cap: 15 min.
- Hard stop: 25 min.
- Quality outranks time. If a visual gate fails, fix it and record the extra time.
- Time savings must come from `FAST_PATH.md`, no repeated SDK discovery, no TTS experiments, no avoidable still errors, and templated reports.

## 9. Definition of done

- `final.mp4`: 30.000 s, 720×1280, 30 fps, 900 decoded frames, H.264 + AAC.
- Voice: 80–95 words, natural pace, `atempo <=1.10`, all six ASR checks pass.
- Visual: no dark/black background, no gray occluder frame, consistent miniature scale, reduced character motion, one continuous camera.
- No v1 frame appears in the render input.
- `FINAL_REPORT.md` <=6 lines with exact path, ffprobe, critic, residuals, and status.
- `WORK_LOG.md` contains exact commands, exit codes, and measured timings.

## 10. Copy-paste goal

```text
Read /workspace/films/003-soldier-v2/SPEC.md and /workspace/films/003-soldier-v2/FAST_PATH.md first. Follow SPEC.md exactly. Do not edit SPEC.md.

You are one agent in one session. Do not use AgentCraft, subagents, worktrees, web search, new installs, three.js/WebGL, or Cycles CPU. Work only inside /workspace/films/003-soldier-v2. Use /workspace/films/002-one-session-soldier only as a read-only reference for assets and known-good code patterns. Do not reuse v1 frames or MP4s as render input.

Deliver the 30.000 s vertical soldier v2 film described in SPEC.md.

Must fix the v1 residuals:
- 80–95 word VO, natural pace, atempo <=1.10, no --voice, no --pause, ASR-check every line.
- Background readable, no near-black concrete, no frame mean luma below 0.18, no blank frames.
- Soldiers at consistent miniature scale, hero 10–16% frame height, no object-scale crouch, no scale jumps.
- Reduce character motion: blue total travel <=2.0 m, red stationary, no sine micro jitter.
- One continuous moving camera, no hard cuts, no camera obstruction, >=0.40 m clearance from geometry.
- Red hologram visible in B6 and final panel reads SIMULATION 47 — FAILED.

Must use FAST_PATH.md commands. Must render six stills, view they exist with read_image, apply at most three fix groups, run the 10-frame probe, then render 900 frames in six 150-frame chunks. Must not lower quality, resolution, frame count, thresholds, or bitrate to save time.

If a requirement is impossible, write STOP_REPORT.md with exact evidence and stop.
```
