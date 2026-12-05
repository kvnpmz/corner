# FROZEN SPEC — bunker explainer v3

Status: frozen after creation. The one-shot agent must not edit this file.

Created: 2026-12-04
Project: `/workspace/films/004-bunker-explainer`
Mode: one primary agent in one session. One read-only QA sub-agent is permitted at the stills gate.
Quality priority: preserve v2's working voice, brightness, rendering path, and continuity. Fix the remaining geometry, color, rifle, and explainer issues.

## 1. Outcome

Deliver one original 30.000 s vertical educational explainer:

> A soldier behind a realistic bunker firing slit demonstrates why cover works only when you use its geometry: thick concrete stops rounds, and a narrow slit lets you see and fire while exposing almost nothing.

This is not a fictional story and not a reference reconstruction. The narration and visuals must explain one useful principle.

Opening hook: **“If you hide behind a bunker, you are safe until you lean out.”**

## 2. Non-negotiable constraints

- One primary agent owns the film.
- Use raea native 3D TSX with deterministic parameters and pure functions.
- Do not use AgentCraft, worktrees, web search, new installs, three.js/WebGL, Blender Cycles CPU, or Forma.
- Do not edit this `SPEC.md`, thresholds, gates, or renderer profiles.
- Do not reuse v1/v2 frames or MP4s as render input.
- Do not use object scaling for crouch, aim, or recoil.
- Do not place the camera inside bunker geometry.
- Do not lower frame count, resolution, bitrate, or visual gates to save time.
- Do not treat the QA sub-agent as a builder.

## 3. Delegation rule

Before implementation, the deterministic/procedural investigation has already been completed by sub-agent `20261204_83`. Its recommendation is the frozen stack: raea TSX, parameterized bunker boxes, `cameraPath`, `poseRifle(actor)`, and v2 scripts.

At the stills gate, the primary agent must use **one read-only QA sub-agent**.

The QA sub-agent must inspect:

- visual quality and composition,
- bunker geometry and firing slit readability,
- soldier and rifle positioning,
- collision and clipping,
- camera continuity,
- animation fluidity,
- script clarity and educational value.

The QA sub-agent must not write files, edit files, render, encode, stop processes, or touch final/video artifacts. It must return a report in <=20 lines with exact paths and values. The primary agent must apply the report's top concrete fixes before considering the task complete.

## 4. Frozen delivery target

- Duration: 30.000 s
- FPS: 30
- Frames: 900
- Resolution: 720×1280 vertical
- Video: H.264, yuv420p, CRF 18 or better
- Audio: AAC, 48 kHz stereo, -14 LUFS target
- Final path: `/workspace/films/004-bunker-explainer/final.mp4`

## 5. Script and voice

Use this 86-word script, six beats:

1. `If you hide behind a bunker, you are safe until you lean out.`
2. `A firing slit solves the problem: see out, shoot out, expose almost nothing.`
3. `Thick concrete stops rounds; the narrow opening limits what an enemy can hit.`
4. `Keep the stock tight to your shoulder and the barrel level through the slit.`
5. `Move slowly behind cover; sudden motion gives your position away.`
6. `Cover protects you when you use its geometry, not when you ignore it.`

Voice rules:

- Use default `raea voice say`.
- Do not use `--voice`.
- Do not use `--pause`.
- `atempo=1.00`.
- `raea voice hear` must pass for all six lines.
- If a line exceeds 5.0 s, shorten only that line. Do not increase `atempo`.
- Keep the v2 voice direction and loudness target.

## 6. Stack and deterministic structure

Primary stack: raea `0.1.14` native 3D.

Copy read-only patterns from:

- `/workspace/films/003-soldier-v2/edit.tsx`
- `/workspace/films/003-soldier-v2/src/shots.ts`
- `/workspace/films/003-soldier-v2/src/scene.tsx`
- `/workspace/films/003-soldier-v2/FAST_PATH.md`
- `/workspace/films/003-soldier-v2/scripts/still_gates.py`
- `/workspace/films/003-soldier-v2/scripts/numeric_check.py`
- `/workspace/films/003-soldier-v2/scripts/voice_check.py`

Create these project modules:

- `src/bunker.ts` — all bunker/ground/background parameters.
- `src/pose.ts` — constant rig scale, hand nodes, rifle pose, muzzle point.
- `src/camera.ts` — one `cameraPath` across 900 frames.
- `src/scene.tsx` — geometry, lights, materials, labels, muzzle flash.
- `src/shots.ts` — six beat functions/markers, no cuts.
- `edit.tsx` — root composition.

## 7. Bunker geometry

Build the bunker from cuboids and parameters, not an opaque imported GLB.

Freeze these parameters:

```ts
outerW = 4.6
outerH = 2.9
depth = 12
wallT = 0.40
slitW = 0.55
slitH = 0.14
sillY = 1.02
slitX = -0.30
```

Construct the firing wall as four boxes around the slit:

- left jamb,
- right jamb,
- sill block,
- lintel.

Add side walls, rear wall, roof slab, floor slab, parapet/cap boxes, and a dark recessed slit-back box. The silhouette must read immediately as a box-shaped military bunker with thick walls and a narrow horizontal firing slit.

No booleans. No decorative chests standing in for architecture.

## 8. Color and environment

Use clear color separation:

- ground: warm ochre-brown, distinct from soldier and bunker,
- sky/background: pale blue-grey, distinct from ground,
- bunker concrete: cool grey-blue,
- soldier: olive/drab,
- rifle: near-black,
- muzzle flash: warm yellow-orange.

Background must include variation:

- low distant ridge or treeline,
- rubble or sandbag clusters,
- one smoke/haze plane if it does not hide geometry,
- no distant flat wall,
- no undefined uniform environment.

Lighting must satisfy:

- no frame mean luma below 0.18,
- no background region mean luma below 0.12,
- no exposure below -2.5 stops,
- 0 black frames,
- 0 blank frames.

## 9. Soldier and rifle

Use the proven rig:

- `/workspace/films/003-soldier-v2/media/blue-soldier.glb`

Use the rifle GLB:

- `/workspace/assets/film-kit/kit_parts/bolt-action-rifle-2f1793.glb`

Rules:

- `RIG_SCALE` remains constant every frame.
- Do not use `squash`.
- Do not change object scale for aim or recoil.
- Soldier root stays >=0.35 m behind the inner wall face.
- Both hands align with the rifle grip nodes.
- Stock stays against the soldier's shoulder.
- Barrel passes through or rests naturally on the slit.
- Muzzle points outward in the intended direction.
- Muzzle flash originates at the exact barrel muzzle point.
- Recoil translates rifle and actor together.
- Soldier never sinks into the ground.
- Soldier never intersects bunker walls.
- Rifle never clips awkwardly through soldier or bunker.

## 10. Camera

Use `cameraPath` from `raea/camera` with six beat markers at frames `0,150,300,450,600,750` and an end key at `899`.

Rules:

- one continuous path,
- no cuts,
- no `Sequence` jumps,
- no handheld bob,
- fov ~42°,
- camera-to-hero >=3.0 m until the final explanatory label,
- camera clearance >=0.40 m from every wall, jamb, crate, and rifle AABB,
- `path.check()` must return empty,
- camera movement is slow and intentional,
- wider framing than v2,
- transitions between beats are continuous,
- spatial relationship among soldier, bunker, and ground stays fixed.

## 11. Animation

- Soldier is mostly still behind the slit.
- No walking across the environment.
- One small lean/settle is permitted.
- One muzzle flash beat is permitted.
- No sine micro-jitter on root or heading.
- No scale animation on actor or rifle.
- Camera carries the visual motion.
- Animation must remain fluid at 30 fps.

## 12. Still gate and QA review

1. Render six stills at frames `15,165,315,465,615,885`.
2. Assemble `stills/contact_six.png`.
3. Run `scripts/still_gates.py`.
4. Spawn one read-only QA sub-agent with the delegation prompt in this spec.
5. Apply the QA report's top concrete fixes.
6. Re-render stills and re-run gates.
7. Proceed to the 10-frame probe only after gates pass and QA issues are resolved.

## 13. Time budget

- Target: 8–12 min.
- Soft cap: 20 min.
- Hard stop: 30 min.
- Quality outranks time.
- Time savings come from `FAST_PATH.md`, no broad SDK discovery, no TTS experiments, and templated reports.

## 14. Definition of done

- `final.mp4`: 30.000 s, 720×1280, 30 fps, 900 decoded frames, H.264 + AAC.
- Hook appears in first line and first shot.
- Bunker reads as a physical structure with thick walls and firing slit.
- Ground, sky, bunker, soldier, and rifle are visibly distinct colors.
- Soldier/rifle positioning is convincing with no clipping.
- Camera is continuous and smooth.
- Voice is natural: 86 words, `atempo=1.00`, all ASR checks pass.
- Read-only QA sub-agent reviewed stills and its top fixes were applied.
- `FINAL_REPORT.md` <=6 lines.
- `WORK_LOG.md` contains exact commands, exit codes, and timings.

## 15. Copy-paste goal

```text
Read /workspace/films/004-bunker-explainer/SPEC.md and /workspace/films/004-bunker-explainer/FAST_PATH.md first. Follow SPEC.md exactly. Do not edit SPEC.md.

You are one primary agent in one session. Do not use AgentCraft, subagents for building, worktrees, web search, new installs, three.js/WebGL, Blender Cycles CPU, or Forma. Work only inside /workspace/films/004-bunker-explainer. Use v2/v3 files only as read-only references. Do not reuse prior frames or MP4s as render input.

Deliver the 30.000 s vertical educational bunker explainer described in SPEC.md.

Must:
- use deterministic raea TSX with src/bunker.ts, src/pose.ts, src/camera.ts, src/scene.tsx, src/shots.ts, and edit.tsx;
- build the bunker from parameterized cuboids with thick walls and a narrow firing slit;
- use distinct ground, sky, bunker, soldier, rifle, and muzzle-flash colors;
- use the frozen 86-word explainer script with natural voice, atempo=1.00, and ASR checks on all six lines;
- keep the soldier still behind the slit with rifle stock at shoulder and barrel through/along the slit;
- use one continuous cameraPath with no cuts, no handheld bob, and >=0.40 m clearance;
- run six stills, gates, a read-only QA sub-agent review, apply the top fixes, then the 10-frame probe;
- render 900 frames in six 150-frame chunks and deliver final.mp4 plus reports.

Do not lower quality, resolution, frame count, bitrate, thresholds, or visual gates to save time.

If a requirement is impossible, write STOP_REPORT.md with exact evidence and stop.
```
