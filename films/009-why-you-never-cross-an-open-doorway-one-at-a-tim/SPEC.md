# FROZEN SPEC — Why you never cross an open doorway one at a time

Status: frozen after `scripts/apply_episode.py`. The production agent must not edit this file.
Project: `/workspace/films/009-why-you-never-cross-an-open-doorway-one-at-a-tim`
Episode: `009-why-you-never-cross-an-open-doorway-one-at-a-tim`
Style preset: `tactical-v1` (the 007 look and choreography)
Variant: `layout B, camera A, mirror False, orbit 0°, grid 2 m, front wall True, omitted none`
Method: one primary agent, one session, deterministic scripts, workprint first.
Model: user will run this in a fresh session; no AgentCraft, no subagents.

## 1. Outcome

A 39.000 s vertical tactical explainer in the 007 style: bright blue grid backdrop, pale open ground,
low dark grey walls, tan crates, one blue toy soldier, one red toy soldier, one orange line-of-sight
beam, dense white captions, one smooth continuous camera.

The lesson and the six spoken lines are frozen below. The staging is fixed: blue starts in the open,
takes a knee, then moves low to cover and reappears on the far side; red holds the last spot he saw.

## 2. Delivery

- Duration: **39.000 s**
- FPS: **30**
- Frames: **1170**
- Master: **1080×1920**
- Workprint: **540×960** via `--scale 0.5`
- Video: H.264 yuv420p CRF 18
- Audio: AAC 48 kHz stereo from `audio/master.wav`
- Final path: `/workspace/films/009-why-you-never-cross-an-open-doorway-one-at-a-tim/final.mp4`

## 3. Frozen script — 80 words

1. `He crosses the open doorway alone, stops in the gap, and just stands there.`
2. `Half behind the jamb feels safer, but half a silhouette is still a target.`
3. `Solid cover breaks the line of fire. An open doorway only frames it.`
4. `His enemy's rifle keeps aiming at the last spot where it saw him.`
5. `So he drops low, waits one full second, and rises on the far side.`
6. `The rifle fires where you were standing, never where you actually are.`

## 4. Frozen captions

| B1 | 0.0–6.5 s | `Open doorway` → `crossed alone` → `he stops` → `in the gap` → `and stands there` |
| B2 | 6.5–13.0 s | `half behind` → `the jamb` → `feels safer` → `half a silhouette` → `still a target` |
| B3 | 13.0–19.5 s | `solid cover` → `breaks the line` → `of fire` → `a doorway` → `only frames it` |
| B4 | 19.5–26.0 s | `his enemy's rifle` → `keeps aiming` → `at the last spot` → `it saw him` |
| B5 | 26.0–32.5 s | `so he drops low` → `waits one second` → `then rises` → `on the far side` |
| B6 | 32.5–39.0 s | `the rifle fires` → `where you were` → `never where` → `you actually are` |

## 5. Style lock

- Upper background: saturated blue grid plane `#1466D8`, cyan lines.
- Ground: pale warm grey `#D4D2C8`.
- Walls: low dark grey `#30343A`.
- Cover: tan crates `#B89A5E`; sandbags `#C0A268`.
- Blue soldier: `#155DFF`; red soldier: `#E23A36`.
- Beam: orange `#FF6A33`.
- Captions: white fill, black outline, lower-centre, hard cuts, one fragment at a time.
- Camera: high three-quarter, smooth continuous drift, no cuts, no handheld bob.
- Soldiers: 10–16% of frame height, constant scale, no squash.
- Lighting: bright daylight, hard readable shadows, no fog/DOF/bloom/volumetric haze.
- No dark interior, no bunker slit, no near-wall gray occlusion.

## 6. Fixed choreography

The template already encodes this. Do not redesign it.

- Blue: open → kneel → crouch/walk → crate cover → far side → stand.
- Red: fixed behind sandbags; aims at blue while visible; freezes on the last seen standing spot.
- Beam: orange rod from red's muzzle to the aim point; no floating bead; no part-snap.
- Shot: one muzzle flash at frame 585 / 19.5 s, matching `audio/master.wav`.
- Captions: six beats of 6.5 s, fragments timed to the spoken words, no gaps.

## 7. Reuse and file rules

The template contains the raea-native scene, rig, camera, arena and renderer. The only content file is
`episode.json`; `scripts/apply_episode.py` generates `src/episode.ts`, `SPEC.md` and `FAST_PATH.md`.

Do not edit:

```text
template files copied into the project (arena, camera, pose, scene, shots, edit.tsx)
media/blue-soldier.glb
media/rifle.glb
media/shot.wav
SPEC.md after apply
```

Do not reuse frames, stills or MP4s from any prior film. Do not copy frames from `example_1.webm`.

## 8. Gates

- `scripts/preflight.py`: six lines, 80–95 words, six caption arrays, 39.000 s audio, assets present.
- `scripts/render_stage.py stills`: six 1080×1920 stills, contact sheet, `still_gates.py` PASS.
- `scripts/render_stage.py workprint`: 1170 frames, 39.000 s MP4 with audio, contact sheet.
- `scripts/render_stage.py master`: 1170 frames at 1080×1920, final H.264/AAC.
- `scripts/verify.py`: ffprobe, numeric gate, `raea check`; no flash/clipping/dropout/frozen/zfight/clips defects.
- View `stills/contact_six.png` and `workprint/contact_sheet.png`; fix at most three named issues.

## 9. Hard stop

If the topic cannot be demonstrated by the fixed choreography, stop and write `STOP_REPORT.md` with the
exact mismatch. Do not rewrite the engine or invent a new shot. For this system, a new topic changes the
lesson, the six lines and the caption fragments, not the arena or camera.
