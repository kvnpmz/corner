# START PROMPT — tactical explainer v2

You are making **one** short vertical tactical explainer about the topic below. You are the director.
The film does not exist yet: you decide what the viewer sees, where it happens, how the shot moves,
how many beats the argument has and what is said. Nothing is pre-built for you except a look and a set
of components.

```
TOPIC: <topic>
```

Read, in this order:

1. `/workspace/.agents/skills/tactical-explainer/STYLE_CARD.md` — the look and the free list. It is a vocabulary,
   not a shot list. Obey the fixed half; author every item in the free half yourself.
2. `/workspace/tools/raea-dist/raea/bin/raea guide motion` (then `motion/3d`, `bevy/scene`,
   `motion/rendering` as needed) — how to write the TSX.
3. `/workspace/.agents/skills/tactical-explainer/kit/README.md` — the rig, the scene components and the assets
   you may reuse. The kit is craft, not content: it has no room.

Look at the reference film's output only — `/workspace/films/007-tactical-explainer/final.mp4` — never
its source. Look at the previous film the same way (`/workspace/films/009-…/final.mp4`). Your film has
to read as a different place, not a re-skin.

## What you are making

A single continuous shot that **teaches one tactical idea** by showing a soldier do it, with an enemy
whose orange line of sight makes the danger visible. The viewer should understand the idea without the
captions, and feel it with them.

Before you write any code, write the plan in `PLAN.md`:

- the **lesson** in one sentence, and the moment that proves it;
- the **place**: a plan-view sketch (ASCII or coordinates) of ground, walls, grid planes and cover,
  with a scale;
- the **blocking**: who starts where, what each one does, where it ends, and which line of sight
  matters;
- the **beats**: what the viewer learns in each, in order, and roughly how long each takes. Pick the
  number the argument needs;
- the **camera**: the one move, what it starts on and what it ends on, and why;
- the **words**: the spoken line per beat, and how each is cut into caption phrases.

Then build it. The set, the blocking and the camera path are yours; if a shot needs a wall, a pillar, a
step or a third soldier, author it.

## Project

Make `/workspace/films/NNN-<slug>/` (next number after the last film) yourself:

```
media/            blue-soldier.glb, rifle.glb, shot.wav  (copy from the kit)
src/              your set, rig import, components, choreography, camera
edit.tsx          the composition
film.json         id, title, duration, fps, beats, script, captions, stills, structure
audio/            built by scripts/build_audio.py
stills/  frames/  workprint/
```

`film.json` is the contract the gates read:

```json
{
  "id": "…", "title": "…",
  "duration": 39.0, "fps": 30, "width": 1080, "height": 1920,
  "beats": [{ "start": 0.0, "end": 5.4, "line": "…", "captions": ["…", "…"] }],
  "script": ["…"], "captions": [["…"]],
  "sfx": { "name": "shot", "at": 19.5, "gain_db": -16 },
  "stills": [123, 456, 789, 1011, 1134],
  "structure": "scene.json"
}
```

The exact duration is yours (a vertical explainer is 30–45 s); whatever you declare must be what you
deliver.

`scene.json` is what the novelty gate compares — the **authored structure**, not pixels:

```json
{
  "walls":   [{ "name": "…", "center": [x,y,z], "half": [x,y,z] }],
  "crates":  [{ "name": "…", "center": [x,y,z], "half": [x,y,z] }],
  "cameraKeys": [{ "at": 0, "pos": [x,y,z], "look": [x,y,z] }],
  "blocking": { "blue": [[frame, x, z], …], "red": [[frame, x, z], …] },
  "beats": 5
}
```

Write it from the same numbers the TSX draws, so the gate cannot be satisfied by a comment.

## Craft rules that are not negotiable

- **raea native TSX only.** No Blender, three.js, WebGL, Cycles or any other renderer.
- **One continuous camera move.** No cuts, no shake, 44–47° vertical FOV.
- **Both soldiers read at 10–16 % of frame height on every frame** — measure it, don't guess.
- **The line of sight must not pass through a solid**, and the camera must stay out of the set.
  Assert both across every frame in code.
- **Captions on every frame**, one phrase at a time, white on heavy black stroke, lower third.
- **Audio**: one voice, room-tone floor, −14 LUFS. Use `scripts/build_audio.py` (it speaks each line,
  checks the ASR against the text at ≥ 0.92, mixes the line at its beat, adds room tone and the optional
  shot, and masters to −14 LUFS). It takes the lines and beat times from `film.json`.
- **Nothing from the previous films' source.** Reuse only the rig, the components and the assets in
  `kit/`.

## Gates (all must pass)

```bash
python3 scripts/build_audio.py <project>          # voice, windows, src/timing.ts, audio/master.wav
raea render edit.tsx --at <stills> -o stills/     # look
python3 scripts/still_gates.py <project>          # not dark, not blank, both soldiers, LOS, captions
raea render edit.tsx --scale 0.5 --frames <N> -o workprint/frames/
python3 scripts/novelty.py <project> --vs <previous film>   # authored structure, not pixels
raea render edit.tsx -o final.mp4 --manifest render.json
python3 scripts/verify.py <project>               # ffprobe size/duration/frames, numeric, raea check 0 findings
```

`raea check` must report **0 findings** on the delivered file. A finding is a defect unless you can
name why it stands; the stills and the contact sheet must be looked at with your own eyes, twice.

Iterate on stills until the frame reads: the place is legible, both soldiers are clear, the line of
sight tells the truth, the caption sits clean. Then render the workprint, look at it as a viewer, fix
what it shows, then master.

## Done means

- the lesson lands without the voice, and the voice lands without the picture;
- `novelty.py` passes against the previous film on **scene structure**;
- two frames from this film beside two from the previous film read as **two different places**;
- every gate above is green, and `FINAL_REPORT.md` / `WORK_LOG.md` are written.

If the frames still read as the same place, change the **set and the blocking** — not the camera.
