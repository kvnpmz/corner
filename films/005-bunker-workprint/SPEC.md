# FROZEN SPEC — bunker explainer, workprint-first v4

Status: frozen after creation. The one-shot agent must not edit this file.

Created: 2026-12-04
Project: `/workspace/films/005-bunker-workprint`
Mode: one primary agent in one session. One read-only QA sub-agent is permitted after the workprint.
Working method: `make-the-film`: get a full lookable workprint with sound early, then iterate from what the frames show.

Quality priority: preserve the deterministic source snapshot from `/workspace/films/004-bunker-explainer`. Fix the known residuals. Do not trade visual quality for speed.

## 1. Outcome

Deliver one original 30.000 s vertical educational explainer:

> A soldier behind a bunker firing slit demonstrates that cover works only when you use its geometry. By the end, the viewer sees that the slit lets him observe and fire while the concrete takes the threat.

Two-sentence film:

1. A soldier behind a bunker firing slit shows why cover works only when you use its geometry.
2. By the end, the viewer sees that the narrow slit lets him observe and fire while the concrete takes the threat.

This is not a story and not a reference reconstruction. It is an educational explainer with one clear principle.

## 2. Non-negotiable constraints

- One primary agent owns the film.
- Use the copied deterministic raea TSX source in this project as the starting point.
- Load and follow `/workspace/tools/thirdparty/make-the-film/skills/make-the-film/SKILL.md` as the working method.
- Do not use AgentCraft, subagents for building, worktrees, web search, new installs, three.js/WebGL, Blender Cycles CPU, or Forma.
- Do not edit this `SPEC.md`, thresholds, gates, or renderer profiles.
- Do not write into `/workspace/films/004-bunker-explainer`. It is read-only reference only.
- Do not reuse prior frames or MP4s as render input.
- Do not lower frame count, resolution, bitrate, or visual gates to save time.
- Do not create more than two proof tests before the workprint.
- Do not keep scratch files after the workprint gate.

## 3. Delegation rule

The deterministic approach has already been investigated. Use the copied source. Do not redo research.

After the first full workprint, use **one read-only QA sub-agent**.

The QA sub-agent must inspect:

- visual quality and composition,
- bunker geometry and firing slit readability,
- soldier and rifle positioning,
- collision and clipping,
- camera continuity,
- animation fluidity,
- script clarity and educational value.

The QA sub-agent must not write files, edit files, render, encode, stop processes, or touch final artifacts. It must return a report in <=20 lines with exact paths and values.

The primary agent must write `workprint/qa_report.md` from that report and apply the top three concrete fixes before master render.

## 4. Known residuals from the 004 snapshot

The copied source is useful, but fix these known problems:

- the firing slit reads partly like a square window;
- the true slit is visually blacked out;
- muzzle flash was `0.12 m` off from the actual muzzle;
- B4→B5 swung through an empty dark doorway for ~150 frames;
- final beat cropped the soldier's feet;
- early frames wasted ~half the height on flat ochre ground;
- treeline/ridge was boxy;
- tan rifle parts remained visible despite the dark rifle color.

Do not re-derive these. Fix them, then look at the workprint.

## 5. Frozen delivery target

Master:

- Duration: 30.000 s
- FPS: 30
- Frames: 900
- Resolution: 720×1280 vertical
- Video: H.264, yuv420p, CRF 18 or better
- Audio: AAC, 48 kHz stereo, around -14 LUFS
- Final path: `/workspace/films/005-bunker-workprint/final.mp4`

Workprint:

- Resolution: 360×640
- FPS: 30
- Frames: 900
- Duration: 30.000 s
- Same audio timing as master
- Path: `/workspace/films/005-bunker-workprint/workprint/workprint.mp4`

## 6. Script and voice

Use this 86-word script, six beats:

1. `If you hide behind a bunker, you are safe until you lean out.`
2. `A firing slit solves the problem: see out, shoot out, expose almost nothing.`
3. `Thick concrete stops rounds; the narrow opening limits what an enemy can hit.`
4. `Keep the stock tight to your shoulder and the barrel level through the slit.`
5. `Move slowly behind cover; sudden motion gives your position away.`
6. `Cover protects you when you use its geometry, not when you ignore it.`

Voice rules:

- default `raea voice say`,
- no `--voice`,
- no `--pause`,
- `atempo=1.00`,
- `raea voice hear` must pass for all six lines,
- if a line exceeds 5.0 s, shorten only that line.

## 7. Source modules

Use the copied files:

- `src/bunker.ts`
- `src/pose.ts`
- `src/camera.ts`
- `src/scene.tsx`
- `src/shots.ts`
- `edit.tsx`
- `scripts/camera_path.py`
- `scripts/still_gates.py`

Shared code must come from what the film needs. Do not add modules unless a workprint frame proves the need.

## 8. Proof stage

Cap proof at two cheap tests.

Proof only the biggest doubt:

- can the firing slit read as a narrow horizontal slit with the rifle at it?

Render at most two single-frame proof stills. Look at them. Apply what they show. Then build the full workprint.

Do not continue proof/testing after the second test.

## 9. Workprint stage — must happen before master

Generate audio first so the workprint has the film's real clock.

Render the full workprint:

```bash
R=/workspace/tools/raea-dist/raea/bin/raea
"$R" render edit.tsx --w 360 --h 640 --fps 30 --frames 900 -o workprint/frames/
ffmpeg -y -v error -framerate 30 -start_number 0 -i workprint/frames/frame_%04d.png -frames:v 900 -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p workprint/video.mp4
ffmpeg -y -v error -i workprint/video.mp4 -i frames/audio/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart workprint/workprint.mp4
```

The workprint must play end to end with sound.

Create and inspect:

- `workprint/contact_sheet.png` from decoded workprint frames,
- first frame,
- last frame,
- both sides of each beat boundary,
- fastest motion,
- bunker/rifle contact point,
- firing slit,
- final label.

Keep the first workprint as baseline. Name it `workprint/workprint_v1.mp4` before making fixes.

## 10. QA sub-agent prompt

Use exactly one read-only QA sub-agent after the first workprint. Paste:

```text
Read-only QA review. Do NOT write, edit, render, encode, stop processes, or touch final/video artifacts. Do not create files. Use reading tools and image viewing only.

Review /workspace/films/005-bunker-workprint:
- SPEC.md
- workprint/workprint.mp4 by extracting frames only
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

The primary agent must apply the top three fixes, write `workprint/qa_report.md`, re-render a workprint v2, and inspect the same places again.

## 11. Still gates and continuity checks

Still-side checks remain useful, but they do not replace the workprint.

Run `scripts/still_gates.py` after workprint fixes.

Required:

- mean luma >=0.18,
- background luma >=0.12,
- no blank/black/flat occluder still,
- camera clearance >=0.40 m,
- `cameraPath.check()` empty,
- muzzle point matches flash point,
- soldier root >=0.35 m behind wall,
- final beat does not crop feet.

## 12. Master render

Run only after the workprint v2 and QA fixes pass.

- 10-frame probe first.
- Projected 900-frame render must be <=600 s.
- Render 900 frames in six 150-frame chunks.
- Encode at 720×1280, CRF 18, yuv420p.
- Mux AAC 48 kHz stereo.

Do not lower visual quality to hit the time budget.

## 13. Time budget

- Proof stage: <=10 min.
- First workprint: <=25 min.
- QA + fixes: <=25 min.
- Master: <=45 min.
- Hard stop: 90 min.

Quality outranks speed. At hard stop, write `STOP_REPORT.md` with exact evidence.

## 14. Definition of done

- `workprint/workprint_v1.mp4` exists and has sound.
- `workprint/contact_sheet.png` exists and was inspected.
- `workprint/qa_report.md` exists from the read-only QA sub-agent.
- `workprint/workprint_v2.mp4` exists after top fixes.
- `final.mp4`: 30.000 s, 720×1280, 30 fps, 900 decoded frames, H.264 + AAC.
- Final hook appears in first line and first frame.
- Firing slit reads as a narrow horizontal slit, not a square window.
- Ground, sky, bunker, soldier, rifle, and muzzle are distinct colors.
- Soldier/rifle positioning is convincing with no clipping.
- Camera is continuous and smooth.
- Voice is natural: 86 words, `atempo=1.00`, all ASR checks pass.
- `FINAL_REPORT.md` <=6 lines.
- `WORK_LOG.md` contains commands, exit codes, and timings.

## 15. Copy-paste goal

```text
Read /workspace/films/005-bunker-workprint/SPEC.md first. Follow it exactly. Do not edit SPEC.md.

Load /workspace/tools/thirdparty/make-the-film/skills/make-the-film/SKILL.md and use it as the working method. Do not let it override this brief, the frozen script, raea stack, duration, voice, or quality gates.

You are one primary agent in one session. Do not use AgentCraft, subagents for building, worktrees, web search, new installs, three.js/WebGL, Blender Cycles CPU, or Forma. Work only inside /workspace/films/005-bunker-workprint. Use /workspace/films/004-bunker-explainer only as read-only reference. Do not reuse prior frames or MP4s as render input.

Must use the copied deterministic raea TSX source. Must cap proof tests at two. Must build a full low-resolution workprint with sound early: 360x640, 30 fps, 900 frames, 30.000 s, synced audio, playable end to end. Must keep the first workprint as baseline, inspect frames from it, then use one read-only QA sub-agent with the prompt in SPEC.md. Must apply the QA report's top three fixes, write workprint/qa_report.md, and produce workprint_v2 before the master.

After workprint v2, render the master: 720x1280, 30 fps, 900 frames, H.264 yuv420p CRF 18, AAC 48 kHz stereo. Use a 10-frame probe and six 150-frame chunks.

Must fix the 004 residuals: slit must read as horizontal, no square-window recess, muzzle flash exact, no empty dark doorway, no cropped feet, less flat ground, less boxy background, dark rifle parts only.

Do not lower quality, resolution, frame count, bitrate, thresholds, or visual gates to save time.

If a requirement is impossible, write STOP_REPORT.md with exact evidence and stop.
```
