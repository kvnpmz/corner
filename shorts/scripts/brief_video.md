# Brief

TASK: Build one short video for one idea. Worker b writes the words and worker c makes the picture.

## Plan

GOAL: One mp4 in {project}/out that passes check.py --strict.
SCOPE: {project} and {pilot}.
OUT: one STEP line for each stage you run.
OUT_COLUMNS: none
CHECK: none
HARNESS: none
DONE: check.py --strict exits 0 and the mp4 is named in {pilot}/out/c.out.

## Role b - words

You own project.yaml, story.json, vo/, subs/, clauses.json and seal.json.
Do not touch frames/, edit/ or out/.

0. Read {project}/project.yaml. plan.py leaves model empty. Fix it before step 1.
   Do not change res, fps, size, or format. publish.res is the only source.
   If runtime is reference, reference_project.py wrote this file. Keep every
   shot, ref_t0/ref_t1 bound, rig, actor kind and duration. Do not change style,
   rig or actors. pipeline.py --only words skips retime in reference mode so
   the shot bounds stay equal to the source. Do not replace the story.
   If project.yaml already has scenes from a storyboard, keep each shot, text and
   visual_prompt unless facts.json or textcheck rejects them. Do not replace the
   story with generic beats.
   If project.yaml has style: room_comedy or rig: room, keep that story. Do not
   add a diorama rig, shelf props or a studio set. Keep actors, exprs, cuts,
   camera and props fields. Add one sound hit per scene. The shared kit already
   has room.tsx and character.tsx.
   Otherwise build a DIORAMA, not a studio shot. Keep model empty and add:

     renderer: raea
     rig: studio                  # studio | overcast | night | table
     props:                       # from /workspace/assets/shelf/index.json, ok rows only
       - {id: potted_plant_01, at: [0, 0]}
       - {id: wooden_crate_01, at: [0, -0.75]}

   Each scene takes a shot, one or two marks, and text that the marks can show:

     - shot: macro                # product, macro, top, orbit, wide, detail
       text: "The glaze is not smooth."
       marks:
         - {kind: ring, at: [0, 0], r: 0.3}
         - {kind: bar, from: [-0.6, 0.9], to: [0.6, 0.9]}
         - {kind: arrow, from: [0.4, 0.05, 0], to: [0.4, 1.0, 0]}

   Marks: ring, disc (on the ground), bar, arrow. Never write a word the film
   cannot show: the checker rejects motion, bodies and parts we do not animate.

   The older stage keys still work:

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
   back to it unless the idea truly needs one object.

1. Run the doctor:
   python3 shorts/scripts/pipeline.py --project {project} --stage doctor
2. Run the compile:
   python3 shorts/scripts/pipeline.py --project {project} --stage compile
3. Run the facts:
   python3 shorts/scripts/pipeline.py --project {project} --stage facts
4. Read {project}/facts.json. Revise the text from the facts. Use no new fact.
5. Run the words stages:
   python3 shorts/scripts/pipeline.py --project {project} --only words
   For style: room_comedy, read {project}/vo/words.json. Set the smile key just
   before the smile stops, the annoyed key at that drop, and the away key on the
   look-away word in {project}/look.json. Keep other keys.
6. Run the seal:
   python3 shorts/scripts/pipeline.py --project {project} --stage seal

## Role c - picture

You own frames/, edit/, out/ and run/.
Do not edit project.yaml, story.json, vo/, subs/, look.json, facts.json or render.mjs.

1. Wait until {project}/seal.json and {project}/subs/subs.ass exist.
   Sleep 15 s. Try up to 40 times.
   For style: room_comedy, run preview.py first. Read preview/sheet.jpg with
   read_image and preview/raea.log. Fix geometry errors before the full render.
   Two fix passes at most.
2. Run the picture stages:
   python3 shorts/scripts/pipeline.py --project {project} --only picture
   A diorama look draws its own captions and arrows, so export.py skips the
   subs burn for it. Do not add captions or text overlays yourself.

   DRAW WITH raea. That is the default now.

   Write {project}/scene/EDIT.tsx (React + TypeScript) and the pipeline renders it
   with the GPU engine. frames.py copies /workspace/shorts/kit into
   {project}/scene/kit before it renders, so import the house style, never raw numbers:

     import { Stage } from "./kit/stage";
     import { Prop, PropMeta } from "./kit/prop";
     import { Ring, Bar, Arrow } from "./kit/marks";
     import { Caption, Kicker, Badge, Callout } from "./kit/type";
     import { Push, Orbit, Top, Macro, Low } from "./kit/rig";
     import { C, distanceFor } from "./kit/theme";

   The shape of the file:

     registerRoot(() => <Composition id="<id>" component={Shot}
       width={720} height={1280} fps={30} durationInFrames={round(dur*fps)} />);

   Rules:
   - Read {project}/scene/spec.json: one entry per beat, with shot, text, words,
     props and marks. One <Stage> per shot, one camera rig per beat, one caption
     per beat, at most two marks.
   - Props come from /workspace/assets/shelf/index.json: only rows with
     "ok": true. Copy the asset folder into {project}/media/<id>/ and give
     <Prop meta={...} at={[x,z]} height={...} />. meta.size_m gives the real size.
   - Model rotation is [x, y, z] in radians, not a quaternion.
   - Captions: pass the beat with its words in frames, the kit colours the word
     being spoken. Keep text above y=980 and inside 44 px margins.
   - Keep durationInFrames equal to round(spec.format.dur * fps), width 720,
     height 1280, fps 30.

   Check one frame before the full render:
     raea render scene/EDIT.tsx -o /tmp/f.png --frame 30
   Then render the whole thing through the pipeline (stage frames). raea costs
   about 25-40 ms a frame at 720p. If a beat looks empty, dark, or the subject
   is under a third of the frame height, fix it and render again. Two fix passes.

   Read the skill when you need more: share/raea/skills/raea/SKILL.md and
   3d/{scene,lights,materials,post,assets}.md under
   /workspace/tools/raea-dist/raea/.
   Set "v2": true in look.json when the composition draws its own captions
   (export.py then skips the subtitle burn).
3. Write the full path of the mp4 in {pilot}/out/c.out as one line.

## Rules

1. Shell only through execute_javascript. Keep each call under 240 s.
2. No heredocs. No rm. No code edits. Use `rg`, not grep.
3. Write {pilot}/out/<role>.out with STEP lines only. Max 40 lines.
4. Run status.py {pilot} --beat <role> after each batch.
5. Stop at the first STEP fail.
6. Run status.py {pilot} --done <role> <exit> at the end.

## Board

`{pilot}/board.md` is the dispatch table: `ticket | files | worker | status | deps | eval`.
Work only rows where `worker` is your role. `files` = `-` means the whole SCOPE.
Never edit `board.md`, `brief.locked.md` or the other worker's files.

## Output

Write only `{pilot}/out/<role>.out`. Max 40 lines. No report, no closing words.
Nothing found: leave it empty.

## Stop

Stop at 40 lines or when your row is done. Retry once, never more.

## Style

Write in Simplified Technical English: simple words, short sentences.
