# Shared contract — narration-driven /shs

Both agents build to this interface. Read it before editing. Keep environment
exports intact (XDG_RUNTIME_DIR, WAYLAND_DISPLAY, blender --background).

## Pipeline order (pipeline.py)
WORDS   = doctor compile clauses vo retime facts textcheck subs seal
PICTURE = doctor guard frames verify edit export check

## clauses.py  (agent a)
`def split(scenes) -> list`
- scenes = story["scenes"], each {id, text, shot}.
- Split each scene text into clauses of 8 to 12 words. Aim 18 to 24 total.
- Split on . ! ? ; , and conjunctions; never break a word.
- Return [{"id":"c01","scene":"s1","text":...,"shot":...}, ...]. ids c01, c02...
- First clause keeps the first action of scene s1.

## clauses.json  (written by clauses.py main)
<path>/clauses.json = {"clauses":[...]}  (the split output)

## vo.py  (agent b)
- Read clauses.json. Synthesize ONE clip per clause (kokoro), not per scene.
- Measure each clip duration. Build cumulative timing; first start = 0.0.
- Write <path>/vo/words.json:
  {"voice":..,"speed":..,"lang":..,
   "clauses":[{"id":"c01","scene":"s1","text":..,"file":"vo/c01.wav",
               "start":0.0,"dur":2.8,"end":2.8}, ...],
   "total":57.4}
- Keep vo/vo.json too (map clause id -> {file,dur}) for subs/edit compat.

## retime.py  (agent a)
`def rebuild(clauses, words, look) -> (story, look)`
- clauses = split output; words = words.json dict; look = current look.json.
- Make ONE beat per clause. beat t0/t1 = clause start/end.
- Carry camera preset from the parent scene shot; add visual_prompt + motion.
- Rebuild story["scenes"] = clause beats (id c01.., start, dur, shot, text,
  clause_start, clause_end, visual_prompt). story["dur"] = round(total,3).
- If total < 55: extend the LAST beat hold up to 55. If total > 60: raise.
- Return new story dict and new look dict (beats aligned to clauses).
- main writes story.json and look.json (recompute lookHash).

## compile.py  (agent a)
- Each beat gains optional "visual_prompt" (str) and "motion" (dict) from the
  scene keys visual_prompt / motion. Presets stay as camera defaults.
- A scene may override az0/az1/rad0/rad1/dy0/dy1/fov0/fov1/ease/shake.

## look.json beat shape
{t0,t1,pivot,ease,shake,az0,az1,rad0,rad1,dy0,dy1,fov0,fov1,
 visual_prompt (optional), motion (optional), overlay (optional)}

## render.mjs  (agent b)
- In __shoot, read beat.motion (actor speed curve / ease) and any camera
  override on the beat. Fall back to preset/global speed only when absent.

## facts.py  (agent b)
- Carry scene "text" and "visual_prompt" into each facts entry.

## textcheck.py  (agent b)
- A motion word must bind to an actor NAMED in that clause, not "any loop".
- Keep min_words 8 / max_words 24 (clauses are 8 to 12 words).

## check.py  (agent b)
`def gate(story, look, words) -> list`  (return problem strings; [] = pass)
- For each beat: abs(beat.start - clause.start) <= 0.1.
- 55 <= story["dur"] <= 60.
- Every beat has motion (ease != hold OR an actor moves OR shake > 0).
- main calls gate before publish; fail export if gate returns problems.

## selftest.py  (agent a, the CHECK)
- Offline. No kokoro, no render. Import clauses.split, retime.rebuild,
  check.gate, compile helpers. Use fixtures + the real 006 scene text.
- Assert: split gives 18-24 clauses of 8-12 words; rebuild aligns beats to
  clauses; gate([]) passes on aligned fixture and fails on a shifted one.
- Print "STEP ok selftest N checks" and exit 0; else "STEP fail selftest ..." exit 1.

## Addendum 2026-11-29 — draft, poses, audio cues

All keys below are ADDITIVE. Do not rename or remove an existing key.
The /agt pair output shape (a.out/b.out, brief, assign) does not change.

### Resolution and draft  (compile.py, frames.py, export.py, check.py)
- shorts.yaml gains:
  `resolutions: {draft: {width:360,height:640,fps:15},
                 hd: {width:720,height:1280,fps:30},
                 fhd: {width:1080,height:1920,fps:30}}`
  `draft: {shadows: false, antialias: false, crf: 28, preset: ultrafast}`
- project.yaml may set `res: hd|fhd` (default hd) and `draft: true`.
- Env `DRAFT=true` wins over project.yaml. `pipeline.py --draft` sets `DRAFT=true`.
- compile.py writes `look.format` = the chosen resolution, `look.draft` (bool),
  `look.quality` = {shadows, antialias}. It copies the same width/height/fps into
  `story.size` and `story.draft`.
- Frames, export, subtitles, verify and check read size from look/story.
  They never read shorts.yaml `format.width` again.
- check.py WANT size = tuple(story["size"]); the minimum file size scales with
  the pixel count (base 500 kB at 720x1280).

### Poses, props and ground cues  (compile.py, retime.py, render.mjs)
- scene keys (all optional):
  `pose: stand|crouch|aim_up|shoot|kneel`
  `cues: [{word: <int>, pose: <pose>, action: <str>}]`  # word is 1-based in the clause
  `camera_cue: {word: <int>, az1: <num>, rad1: <num>, dy1: <num>, fov1: <num>}`
- project key `props: [{kind: cover|target|barrier|marker, at: [x,z], size: [w,h,d]}]`.
  If an actor scene has no props, render.mjs adds one cover block and one target.
- compile.py puts `pose`, `cues`, `camera_cue` and `props` on each beat.
- clauses.py carries those keys onto each clause.
- retime.py turns word indices into audio times from the clause `words[]`:
  beat["poses"] = [{t, pose, action}] sorted by t; beat["pose"] = scene pose.
  beat["camera_cue"] = {t, ...} with t = start of that word. Keep raw keys.
- render.mjs reads `beat.poses` at time t and calls setPose(rig, pose).
  It reads `beat.camera_cue` to shift the camera target at that audio time.
  No pose uses a fixed timer.

### Word timestamps  (vo.py, retime.py, subs.py)
- vo.py writes per-word times for every clause:
  `clauses[i].words = [{word, start, end}]` inside the measured clip window,
  weighted by word length. It also writes a flat `words` list with `clause`.
- retime.py uses those exact times for `scenes[i].words`, cue times and camera cues.
- subs.py keeps using the flat `words` list.

### shoot.mjs  (agent b)
- Args: `url out frames fps from width height` (width/height optional, default 720/1280).
- Set the page viewport to width x height. Never hardcode 720x1280.
- Print `frames=.. ms_per_frame=..` so the test can measure render speed.
- On error, print one `pageerror:` or `Error:` line and exit 1.

### checks  (check.py, verify.py)
- gate: every cue time equals a word start within 0.1 s; poses increase inside
  the beat; beat pose is in the pose list; human actor beats carry a pose.
- verify: when a beat has a pose cue, the frame 0.3 s after the cue must differ
  from the frame 0.2 s before it by more than motion_floor.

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

## Addendum 2026-12-01 - raea renderer (optional)

A project may draw its picture with **raea** (Bevy 0.20 + React/TypeScript, GPU) instead of
the three.js look. Nothing else in the pipeline changes.

- Put the composition at `<project>/scene/EDIT.tsx`. It is a normal raea composition:
  `registerRoot(() => <Composition id=... component=... width=... height=... fps=... durationInFrames=.../>)`.
- `frames.py` sees that file and runs
  `raea render scene/EDIT.tsx -o frames_raea --w W --h H --fps F`,
  then renames `frame-NNNNN.png` to `frames/f_%05d.png` and writes `frames/frames.json`.
  Without the file it runs the old three.js path, unchanged.
- `look.json` still carries `format` (width, height, fps, dur) and `lookHash`: the gate and
  `check.py` read the size and duration from there, and `frames.json` records the hash.
  Keep `durationInFrames` in EDIT.tsx equal to `round(dur * fps)`.
- Binary: `RAEA_BIN` (default `/workspace/tools/raea-dist/raea/bin/raea`).
  Docs and the SDK live in `/workspace/tools/raea-dist/raea/share/raea/`
  (`skills/raea/SKILL.md`, `skills/raea/3d/*.md`, `sdk/`).
- GPU: this machine only renders raea on the Intel Vulkan driver. `frames.py` sets
  `VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/intel_icd.x86_64.json` unless it is already set.
  The default virtio Vulkan driver fails with `DownlevelFlags(VIEW_FORMATS) are required`.
- Speed, measured here at 1080x1920: about 50 ms a frame (944 frames in about 47 s),
  against about 500 ms a frame for the three.js look.
- `export.py` burns captions for a v2 look. A raea composition draws its own text, so give
  `look.json` no `v2` key when EDIT.tsx exists; the ASS burn then stays in charge of captions,
  or set `"v2": true` if the composition draws them and you want the burn skipped.
- Licence: raea is FSL-1.1-ALv2 (source-available, non-compete, Apache 2.0 after two years).
  The engine is free; check the licence before selling a service around it.
