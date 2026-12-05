---
name: tactical-explainer
description: Produce a 39-second 007-style vertical tactical explainer with raea-native 3D, bright blue grid arena, two toy soldiers, orange line-of-sight beam, dense captions, deterministic audio/scripts, and workprint-first QA. Use when the user wants another video in the 007 tactical-explainer style or a reusable one-shot film pipeline.
---

# Tactical explainer

This is a **production system**, not a blank canvas. It exists so a fresh session can make another
007-style film without rediscovering the renderer, camera, rig, arena or checks.

## What is fixed

- 39.000 s, 30 fps, 1170 frames, 1080×1920 master, 540×960 workprint.
- Bright blue grid backdrop, pale ground, low dark walls, tan crates, blue + red toy soldiers.
- Orange line-of-sight beam; one muzzle flash at 19.5 s.
- One continuous high three-quarter camera, no cuts.
- White captions with black outline, lower-centre, one fragment at a time.
- Fixed choreography: blue starts in the open, takes a knee, moves low to cover, reappears on the far
  side; red freezes on the last spot he saw.
- raea native TSX only. No Blender, AgentCraft, subagents, three.js/WebGL, Cycles, Forma or installs.

## What changes per episode

Only `episode.json`:

```json
{
  "id": "008-why-cover-works",
  "title": "Why cover works",
  "slug": "why-cover-works",
  "topic": "one-line lesson",
  "script": ["six spoken lines"],
  "captions": [["4–6 fragments"], ["..."], ["..."], ["..."], ["..."], ["..."]],
  "speech": [],
  "variant": {"layout": "A", "camera": "A", "mirror": false, "azimuthDeg": 0, "gridSpacing": 1.5, "frontWall": true, "omitCrates": []},
  "sfx": {"name": "shot", "at": 19.5, "gain_db": -16}
}
```

`new_episode.py` rotates the variant automatically so consecutive films are different films, not different framings: it alternates the **room** (`layout` A/B: a different cover arrangement, room tone and backdrop), then the camera preset (A/B/C), mirror, orbit (±12°), grid density, front wall and an omitted crate. The room is the part that matters — a camera-only change is what made 008 look like 007, so `novelty.py` now fails a run that shares a layout with the previous episode. Keep the scaffolded variant unless a gate proves it is unusable.

The six lines must total **80–95 words**, one line per 6.5 s beat, each line **≤5.0 s** when spoken.
The captions are the same six beats, 4–6 fragments per beat. `build_audio.py` fills `speech`.

## Topic fit — enforce this

The lesson must fit the fixed demonstration:

1. A soldier is exposed in the open.
2. A partial fix still leaves him a target.
3. Cover breaks the line of fire.
4. The enemy keeps aiming at the last seen spot.
5. The soldier moves low and reappears elsewhere.
6. That movement is what saves him.

Good topics: cover vs concealment, why stopping in the open kills, why kneeling is not cover,
why shoot-and-scoot works, why the enemy watches the last-known position, why lateral movement beats
backing away, why a crate beats an open doorway.

If the topic cannot be shown this way, choose the closest fitting tactical lesson or write
`STOP_REPORT.md`. Do not redesign the arena, camera, rig or shot.

## Workflow

From `/workspace/.agents/skills/tactical-explainer`:

```bash
python3 scripts/new_episode.py --topic "..." --slug "..." --title "..."
```

Then in the new project:

```bash
# 1. Fill episode.json: six lines, six caption arrays.
python3 scripts/build_audio.py .      # TTS, ASR, 39.000 s master
python3 scripts/apply_episode.py .    # writes src/episode.ts, SPEC.md, FAST_PATH.md
python3 scripts/preflight.py .

# 2. Look gate
python3 scripts/render_stage.py stills .
# view stills/contact_six.png

# 3. Workprint gate
python3 scripts/render_stage.py workprint .
# view workprint/contact_sheet.png; watch workprint/workprint_v1.mp4

# 4. Master and delivery
python3 scripts/render_stage.py master .
python3 scripts/verify.py .
```

Fix at most three named issues at each look gate. Change captions/timing or text, not the engine.
If a gate is failed by an engine bug, stop and report; do not redesign.

## Gates

- `preflight.py`: 6 lines, 80–95 words, 4–6 caption fragments per beat, audio 39.000 s, assets present.
- `render_stage.py stills`: six 1080×1920 stills, contact sheet, `still_gates.py` PASS.
- `render_stage.py workprint`: exactly 1170 frames, 39.000 s MP4, audio, contact sheet.
- `render_stage.py master`: 1170 frames at 1080×1920, H.264 yuv420p CRF 18 + AAC 48 kHz.
- `verify.py`: ffprobe, numeric frames, `raea check`; no flash/clipping/dropout/frozen/zfight/clips defects.

## Token and time discipline

- Read this skill, `SPEC.md`, `FAST_PATH.md` and `episode.json`. Do **not** read 007's source, old frames,
  raea docs or unrelated workspace files.
- Do not search the web, inspect the SDK, write scratch TSX, or create test scenes.
- Do not use subagents. One primary session.
- Use the scripts. Do not retype ffmpeg filters or renaming loops.
- Workprint first. A full half-res render is ~80 s; the master is ~2 min on this machine. The bottleneck
  is looking and naming problems, not rendering.

## Known non-defects

`raea render` may warn that the wall-mounted grid lines and held rifle are "in the air", and that the
read-only `media/rifle.glb` has three internal doubled faces. Those are known; `raea check final.mp4`
must still be 0 errors / 0 warnings / 0 notes. Treat actual flash, clipping, dropout, frozen, zfight or
clips findings as defects.
