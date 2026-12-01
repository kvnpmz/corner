#!/usr/bin/env python3
"""Update the role-b brief and the contract for the diorama generator."""
import ast
from pathlib import Path

B = Path("/workspace/shorts/scripts/brief_video.md")
s = B.read_text()

OLD = '''0. Read {project}/project.yaml. plan.py leaves model empty. Fix it before step 1:
   set model to one folder name under /workspace/assets (pencil_01, baseball_01,
   drone, ArmChair_01, potted_plant_04), OR add an actors list with kind and a
   path of 2 or more points. Never leave both model and actors empty.
   Give each scene a concrete visual_prompt and one device: count_up, draw_path,
   sweep_cone, cut_reveal, or none. Keep 6 scenes for runtime full, 4 for fast.'''

NEW = '''0. Read {project}/project.yaml. plan.py leaves model empty. Fix it before step 1.
   Build a DIORAMA, not a studio shot. Add these keys and keep model empty:

     style: diorama
     emphasis: [SPIN, DROP, LATE]        # caption words drawn in amber
     set:
       mat: {size: [16, 24], colour: "#1b2e49", grid: "#3a608c", cell: 1.0}
       table: {enabled: true, colour: "#4a3626"}
       props:
         - {kind: mound, at: [0, 8.2], r: 1.5, h: 0.2, colour: "#cfd6e2"}
     actors:
       - {id: ball, kind: sphere, radius: 0.16, colour: "#f4f6fa",
          path: [[x,y,z], [x,y,z], ...], t0: 6.4, t1: 31.2,
          spin: [5, 11, 0]}
       - {id: plate_guard, kind: human, colour: "#2f6f9f", at: [0,0,-3.7],
          pose: crouch}

   Actor kinds: sphere, human, bat, arrow, cone, block. Every actor needs a
   short id and either a `path` of 2 or more points or one `at` point.
   At least one actor must move on a path: that is the motion the camera follows.
   Human poses: stand, crouch, aim_up, shoot, kneel, swing, windup.
   Set props: mound, plate, batter_box, marker, target, cover, barrier, table.

   Then give every scene 1 to 3 annotations and a camera:
     cam: {type: tactical, target: "ball", az: -1.2, az1: -1.0,
           rad: 2.1, rad1: 1.85, dy: 1.5, fov: 46}
     annot:
       - {kind: label, at: "ball", text: Backspin, dx: 56, dy: -58}
       - {kind: arrow, from: [0,1.4,7.1], to: [0,1.2,5.7], label: SNAP}
       - {kind: path, points: [[0,1,7],[0.6,0.6,0.6]], colour: "#4CD7F0"}
       - {kind: ring, at: [0.2,0.02,-1.9], r0: 0.2, r1: 1.4}

   Camera types: tactical, three_quarter, over_shoulder, cut_in, arc, follow.
   Annotation kinds and fields: see /workspace/shorts/scene/V2.md.
   Keep the target in frame: target an actor id, not the whole scene, for
   close shots. Names in `at` / `from` / `to` must be actor ids.
   Give each scene a concrete visual_prompt and one device: count_up, draw_path,
   sweep_cone, cut_reveal, or none. Keep 6 scenes for runtime full, 4 for fast.
   A look with no set and no actors keeps the old studio style, so do not fall
   back to it unless the idea truly needs one object.'''

assert s.count(OLD) == 1
s = s.replace(OLD, NEW, 1)

OLD_C = '''2. Run the picture stages:
   python3 shorts/scripts/pipeline.py --project {project} --only picture'''
NEW_C = '''2. Run the picture stages:
   python3 shorts/scripts/pipeline.py --project {project} --only picture
   A diorama look draws its own captions and arrows, so export.py skips the
   subs burn for it. Do not add captions or text overlays yourself.'''
assert s.count(OLD_C) == 1
s = s.replace(OLD_C, NEW_C, 1)
B.write_text(s)
print("brief ok")

C = Path("/workspace/shorts/scripts/CONTRACT.md")
c = C.read_text()
ADD = '''
## Addendum 2026-11-30 - diorama look (v2 scene)

All keys are ADDITIVE. A project with no `set` and no `actors` keeps the old
studio look, so nothing below is required.

### project.yaml keys (role b owns them)
- `style: diorama` switches the picture to the v2 renderer. `set` or `stage`
  alone also switches it on.
- `set: {mat, table, walls, props}` builds the stage. `props` kinds are
  `mound, plate, batter_box, marker, target, cover, barrier, table`.
- `actors: [{id, kind, colour, path|at, t0, t1, ease, spin, pose, poses, yaw}]`.
  Kinds: `sphere, human, bat, arrow, cone, block` (plus the old
  `tank, car, human, glb`). Every actor needs a unique `id` and a `path` of 2+
  points or one `at` point.
- `scenes[i].cam: {type, target, az, az1, rad, rad1, dy, dy1, fov, fov1}`.
  Types: `tactical, three_quarter, over_shoulder, cut_in, arc, follow`.
  `target` is an actor id, `"scene"`, or `[x,y,z]`.
- `scenes[i].annot: [{kind, ...}]`. Kinds: `cone, ring, arrow, path, label,
  badge`. `at` / `from` / `to` may name an actor id, so marks follow it.
- `emphasis: [WORD]` and `caption: {size, y}` set the caption style.

### compile.py
- Sets `look.v2 = true`, copies `set`, `actors`, `caption`, and adds per beat
  `cam` and `annot`. It still writes the v1 fields (`camera`, `subject`,
  `pose`, `overlay`) so `check.gate` keeps working.
- Dies on an unknown cam type, annot kind, actor kind, or set prop kind.

### retime.py
- Carries `cam` and `annot` from the scene onto every clause beat, and puts
  `text` and `words` on the beat so the renderer can time its captions.

### render2.mjs + overlay2.mjs
- `look.v2` picks `render2.mjs` in `scene.html`; v1 looks still use
  `render.mjs`. Same page API, same frame output, same `shoot.mjs` args.

### export.py
- For a v2 look it does NOT burn `subs/subs.ass` and does not add drawtext
  labels: the renderer draws captions and annotations already. It encodes at a
  fixed 6 Mbps so the bitrate gate holds.

### check.py
- `visual(proj, story, look)` runs for v2 looks only. For each beat: frames are
  not blank, the picture moves (frame delta above 0.25 grey levels), and a beat
  with annotations has bright marks on screen. Failures print
  `STEP fail check picture: ...`.
'''
if "diorama look (v2 scene)" not in c:
    c = c.rstrip() + "\n" + ADD
C.write_text(c)
print("contract ok")
