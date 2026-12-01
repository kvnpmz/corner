# Handoff — tank dead-zone video and the vidkit engine

Session `20261130_18`, "Tank dead-zone 3D visualization", /workspace, 2026-11-30.
This file is the durable summary; the full transcript is a 625 KB markdown export
(`goose session export --session-id 20261130_18`). Read this first, not the transcript.

## What exists

| path | what it is |
|---|---|
| `tank3d/out/tank-dead-zone.mp4` | finished 29.96 s 9:16 short + `.scorecard.md` beside it |
| `tank3d/README.md` | how that film was built, file by file |
| `tank3d/lessons.md` / `dead-ends.md` | measured traps (framing, captions, loudness, chunking) |
| `vidkit/` | the engine extracted from it: `engine/` (never edit per video), `templates/3d|2d`, `projects/`, `new.sh` |
| `vidkit/README.md` | engine contract, the numbers, the shot-variety rules |
| `tools/goose/video-scorecard.md` | the spec; its "Start here" block points at vidkit |

## Decisions worth not re-litigating

- **Portrait geometry:** 9:16 hfov ≈ 0.30·d. A 9 m subject needs a ~26–30 m camera. `rig.distForWidth`.
- **Captions:** 112 px = 4.27 % cap height; cards authored at ≤ 15 chars, 2–3 words. Auto-wrapping fails the gates.
- **Audio:** VO first, timeline measured from files; loudnorm −16 LUFS then `alimiter=limit=0.78:level=false`.
- **Determinism:** every frame is a pure function of `t`, seeded RNG; `check.py` re-renders three frames and compares md5.
- **Variety is a gate:** each shot declares kind/scale/angle/motion; `plan.py` fails the build on monotony. The tank film itself fails four of those rules (8/10 beats are "set at 30 m") — that is the known weakness of that cut, not a bug in the checker.
- **Fast loop:** `build.sh <project> --still` (~30 s) before any 900-frame render.

## Three weakest axes on the finished tank film (blind review)

1. claim–picture: the crest never reads as a crest (numbers carry it).
2. motion: the tank never attempts the failing shot.
3. hook: fixed late by adding a crate inside the ring; still the least dynamic beat.

## If you are continuing this work

```bash
goose session --resume --session-id 20261130_18 --fork -n "cannon"   # full context, new session
# or, from any other tool:
goose session export --session-id 20261130_18 -o ~/exports/tank.md   # then point the agent at it
```

Next video: `vidkit/new.sh <name> 3d` → `script.json` (plan beats with `shot` blocks) → `scene.js`
→ `plan.py` → `build.sh --still` → `build.sh`. Anything else in `progress.md`.
