# vidkit — one sentence in, one vertical short out

A video engine where the engine knows nothing about the subject. Two verified sample projects live
in `projects/` (one 3D, one 2D); each builds to a finished mp4 that passes all 23 gates.

```
vidkit/
  engine/            ← never rewrite per video
    boot.js          clock, renderer, overlay wiring, window.__shoot / __audit
    overlay.js       chrome, label, caption cards, readout, footer, grain, vignette
    rig.js           easing, orbit, drift, and the framing maths (distForWidth / distForHeight)
    viz.js           apex + angle + ground: limit loop, shell, fill, rays, markers, sky
    make_vo.py       script.json → one TTS clip per shot → timeline.json (real durations)
    mix.py           synth bed, VO:bed to 10 dB, two-pass loudnorm, limiter
    shoot.mjs        puppeteer frame grabber
    stills.py        one still per shot (for looking, and for the fast gate pass)
    audit.mjs        dumps audit.json: caption metrics, contrast, objects, facts
    check.py         all the gates; `--stills` runs the ~20 s subset
    plan.py          shot-variety planner + gates; writes plan.md
    build.sh         one command: vo → mix → stills → fast gates → frames → encode → gates
  templates/3d|2d/   ← copy into a project, then replace scene.js
  projects/          ← the actual videos
  new.sh             scaffold a project
```

## Make a new video

```bash
cd /workspace
python3 -m http.server 8123 --bind 127.0.0.1 &      # once
vidkit/new.sh mytopic 3d                            # or 2d

# 1. script.json — 6–10 shots: text, caption cards, label, readout rows, `need`,
#    and a `shot` block per beat: kind / scale / angle / motion (see Shot plan)
# 2. scene.js    — the subject: geometry, cameras (3d) or draw() (2d), presence(), facts()
vidkit/engine/build.sh vidkit/projects/mytopic --still   # ~30 s: look + fast gates
vidkit/engine/build.sh vidkit/projects/mytopic           # ~3 min: full render + all gates
```

## The contract — the only thing a project must implement

`scene.js` exports `mode` and `build(ctx)`:

```js
export const mode = '3d';                     // or '2d'
export function build({THREE, W, H, theme, rig, viz}) {
  return {
    scene, camera,                            // 3d only
    cam(shot, u, t)  -> {pos, look, fov},     // 3d only
    draw(g, shot, u, t),                      // 2d only
    update(shot, u, t, tAbs),
    presence(shot)   -> {objectKey: bool},    // feeds the claim–picture gate
    facts()          -> {name: number},       // feeds the numbers gate
  };
}
```

`script.json` carries the rest: narration text, hand-split caption cards, the shot label, the two
readout rows, `need` (which object keys must be on screen), and `facts` with tolerances.

## Shot plan — variety is a gate, not a mood

A 30 s film is ten beats. Ten orbits is one shot with ten captions. So every beat declares:

```json
"shot": { "kind": "detail", "scale": "close", "angle": "high", "motion": "reveal" }
```

| axis | values | why |
|---|---|---|
| kind | set, section, detail, diagram, map, comparison, title | changes what the beat *is* |
| scale | close (<8 m), medium (8–25), wide (>25) | `scale` is checked against the real camera distance, so it cannot be wishful |
| angle | eye, low, high, top | the cheapest way to make two similar beats feel different |
| motion | orbit, dolly, pan, reveal, parts | orbit ten times is the failure mode being prevented |

`plan.py` fails the build on: an undeclared shot, a scale that disagrees with the camera, two
neighbouring shots sharing kind+scale+angle, fewer than 40 % distinct kinds, one kind over 40 % of
the film, no close shot when n ≥ 8, or the first three shots all from one angle. `plan.md` is
written next to the project and is the thing to write *before* touching geometry.

Because the tank film predates this: run with its own script it fails four of these — 8/10 beats
are `set`, no close-up, and two adjacent repeats. That is the "boring after 15 s" problem, measured.

## What kinds of video this covers

| kind | mode | what you write | works today |
|---|---|---|---|
| 3D explainer (orbit, cutaway, mechanism) | `3d` | sets + camera presets | yes — `projects/demo3d`, `tank3d/` |
| 2D diagram / chart / data story | `2d` | a `draw(g, shot, u, t)` | yes — `projects/demo2d` |
| kinetic type / quote cards | `2d` | text layout in `draw` | yes |
| map / route explainer | `2d` or `3d` (flat plane) | path data + a camera | yes |
| glTF model turntable | `3d` | GLTFLoader in `build` | needs the model served under `/assets` |

Anything that is "a series of 2–4 s beats with one idea each" fits. The engine owns timing, captions,
audio, encoding and every gate, so those never change.

## The numbers that keep it fast

- **Framing**: portrait 9:16 — `distForWidth(w, fov)` gives the camera distance for a subject of
  width `w`. A 9 m subject at 40° needs ~26 m. Do not guess this per shot; call the helper.
- **Captions**: 112 px on a 1920 frame = 4.27 % cap height (the gate wants 4–6 %). A card wider
  than ~17 characters gets shrunk by the fitter and breaks that gate, so cards are authored at
  ≤ 15 characters, 2–3 words, in `script.json`.
- **Audio**: VO first, timeline measured from files. `loudnorm` to −16 LUFS then
  `alimiter=limit=0.78:level=false` (without `level=false` the limiter re-normalises and the peak
  lands at 0 dBFS).
- **Fast loop**: `--still` catches caption size, contrast, word count, framing and claim–picture in
  ~20 s. Full frames only after that passes. This is the difference between a 3-minute build and
  five 3-minute builds.
- **Determinism**: every frame is a pure function of `t`, all randomness is seeded, so `check.py`
  can re-render three frames and compare md5s.

## Verified

`projects/demo3d` (10.0 s, 3 shots) and `projects/demo2d` (10.0 s, 3 shots): **23/23 gates, exit 0**
each, including identical-frame determinism and geometry facts.

`tank3d/` in the workspace root is the worked reference build (30 s, 10 shots) that the engine was
extracted from; it still uses its own inline copy of these files, so port it only if you want one
code path for everything.

## Session memory

Per-project `progress.md`, `lessons.md`, `dead-ends.md` — the tank build's are in `tank3d/` and are
worth reading before starting a new subject; they are almost entirely about the engine, not the tank.
