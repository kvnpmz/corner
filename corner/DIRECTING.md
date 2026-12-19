# Direct a scene

From Part 18, run `corner fork N` after planning, the required reads and the Git check. Keep the generated `run`, `board.py`, `prepare.py` and `play.py` unchanged. The CLI checks them against `../tools/corner/templates/direct/`. If the fork preserved older code, move episode-specific work into the hooks below and restore those shared entry points. Keep the build guard and the final verify and mixed steps. Adapt the roster assertion, verification inputs and episode checks. Write the screenplay before final blocking. Edit **next/cues.json** for the entire scene.

```sh
corner direct actions
corner build N prep                   # after voices, audition and take lock
corner direct N check                 # --json for all cuts and beats
corner direct N shot peace            # or actor M
corner direct N preview answer        # after an edit, automatic prep if stale
corner verify N --only standard,episode
```

Replace N with the number on the card. `check` resolves everything without writing. `compile` writes only the edit and tracks. Prep also mixes, checks and binds the audio. Preview takes a shot or cue ID, adds three handles each side where possible and writes `next/work/detail/ID.mp4`. Use `--dry-run`, `--json`, `--detach` or repeat a running job to attach. Keep the full workprint, candidate, review, listening and exact SHA approval process in PRODUCTION_RULES.md.

## Example

A two-shot scene with a locked line called `stop` from G. Swap in the real cast, anchors and calibrated cameras. For a car, use the episode's seat positions, grip solve and glass pass.

```json
{
  "version": 1, "end": "line.stop.end+44",
  "actors": {"M": {}, "G": {"tempo": 0.9}},
  "cameras": {
    "single": [0,1.1,0.4,-0.31,1.1,-0.18,49],
    "glass": {"from":[0.07,1.28,1.68,0,1.046,-0.16,55],
              "to":[-0.02,1.35,1.85,0,1.046,-0.16,51]}
  },
  "shots": [
    {"id":"quote","at":0,"visible":["G"],"camera":"single"},
    {"id":"peace","at":"line.stop.end-3","visible":["M","G"],"camera":"glass"}
  ],
  "actions": [
    ["answer","M","almost","shot.peace.start+12"],
    ["swallow","M","blink","cue.answer.peak+8"],
    ["rest","G","settle","shot.peace.end-1",{"rise":27}]
  ]
}
```

* Action rows are `[id, actor, action, peak, settings?]`. Named objects also work, for example `{"id":"check","actor":"M","do":"turn","at":40,"eyes":[8,-2],"lead":3,"values":{"yaw":12}}`. IDs start with a letter or underscore and allow digits and hyphens. Keep shot and action IDs distinct.
* Times are integer frames or `line.ID.start`, `line.ID.end`, `shot.ID.start`, `shot.ID.end`, `cue.ID.start`, `cue.ID.peak`, `cue.ID.end` with optional signed frame offsets. Ends are exclusive. The next cut ends the previous shot. The scene end can follow a line. Keep the complete gesture in range.
* A camera is seven numbers for eye XYZ, aim XYZ and vertical FOV in degrees, or a move with `from`, `to` and optional `curve` (`ease` or `linear`). Move position for a dolly, aim for a pan or FOV for a zoom. Use `"python"` for a custom setup. Optional shot `set` and `action` describe staging. Speakers and offscreen lines come from the recordings.
* Tune `rise`, `hold`, `fall` in frames and `strength` as a multiplier. `hold:"end"` stays through the edit. Settle holds by default. Blink and almost use Gaussian `width`. Almost requires silence for that actor. Actor `tempo` scales default speed and `strength` sets default gain. `rest` adds named rig offsets.
* `values` replaces gesture defaults. Use gazeX/Y for glance (keys `gazeX`, `gazeY`), pitch/yaw/roll for turn, brow/smile for expression and bx/by/bz for lean. Angles are degrees. Add deltas to the baseline. For overlapping gestures specify `"blend":"add"` on the later entry and check the resulting pose.
* For unique timing use `["nodTwice","G","phrase",90,{"channels":"pitch brow","keys":[[-8,0,0],[0,6,0.2],[5,0,0],[10,3,0],[17,0,0]]}]`. Each key starts with an offset from the anchor. Smooth interpolation stops at the last offset, exclusive. Finish at zero to recover.

## Episode hooks

* Supply `roster.py` with registered `order`, `readings.conform()` and `approved.json` per the live sound contract. Return ordered locked events with IDs, text, speaker, take, project-relative path, SHA-256, samples, start/end and startSample/endSample. The compiler checks the files and derives four mouth channels and captions at 48 kHz, 1,600 samples per frame. Keep the original voice auditions, approval and mixer. Use `board.compose(events)` in the mix and retiming properties.
* Optional `blocking.base(actor, frame, events, speech)` returns one numeric row in `blocking.COLUMNS` order for breath, movement and custom controls. Default is zero. Speech always comes from sound. For custom cameras supply `blocking.camera(frame, shot)` returning eye, aim and FOV. Keep hooks deterministic and free of writes. Declare extra files in `blocking.inputs()` or `readings.inputs()` as project-relative paths, including option manifests and sources for repaired takes. Prep saves selected recordings and declared files by hash under `next/checks/direction-inputs/`.
* Import `play` in `next/staging.py`. Use `play.cut[f]` for visibility and staging, `play.lenses[f]` for camera and `play.pose(k,f)` for the registered pose. A custom `staging.pose(k,f)` must feed **play.row(k,f)** to the rig so the silent mouth reaches the jaw. `play.curves` preserves recorded speech for checks. Adapt the episode's set, costume, proof, gates, reviews and tests. Never recompose shots or lenses in staging.
* Keep independent gates, including recomputation from takes. `prepare.tracks(events,n)` returns articulation and the complete animation object with `columns`, `actors` and `silent`. Verify contacts, actual eyelines and matched frames. Keep custom staging and motion episode-local. For a reusable gesture add its deltas, rise, fall and optional width to `engine/gestures.py` ACTIONS, declare adjustable CONTROLS if needed and add a test for its peak, recovery, conflicts and unaffected controls in `tools/corner/tests/test_direct.py`. Run the suite and regenerate the repo map.
* Commit the engine, episode sources, cue file, manifests and receipts. For a rebuild use a separate checkout of that commit, the same workspace Python and isolated config, logs, locks and caches. Restore archived media. For each path in `direction.json` → `saved`, restore the archived `checks/direction-inputs/<inputs[path]>` to that relative path and verify its SHA-256. Never overwrite a conflicting file. Run prep and forced verification before rendering. Regenerate the workprint for the performance review, build the candidate and run full verification. Compare manifests and picture. Never promote a rebuild. The [Four Stars rehearsal](../tools/corner/DIRECTING_TESTS.md) exercises this path.

## Movie rendering

Beat previews, workprints, looks and candidates go directly to `engine/render_cut.py` and its shared `engine/movie.py` pipeline. The CLI ignores any episode-local `table_render.py`. The fork supplies one only for compatibility with old commands. Put creative work in `next/staging.py`. For a standard cast use these two functions plus the episode's uploads and set. Create the graphics context inside `stage`, after workers start. Do no drawing on import.

```py
import look, play
from characters import men
palette = men

def stage(width, samples):
    global scope
    scope = look.Look(width, samples=samples, samplers=men.SAMPLERS)  # supply episode shaders as needed
    men.upload(scope)
    return scope

def draw(f, layers, *, readback=None):
    return scope.render(layers, play.lenses[f], readback=readback)
```

* The player builds visible actors on background processes. For custom layers implement `prepare(f, batch_type)` in staging. Call `pose, batch = play.person(k, f, batch_type)` and return a list of layer dictionaries with `mesh=batch.pack()`, bindings and uniforms. Use serializable data and absolute frame numbers. Keep the rig deterministic across independent workers. Optional `fit(k, man)` adjusts each cast member and `details(k, batch, pose)` adds geometry. Add uploaded static draws in `draw` on the main process. Forward `readback` through custom passes to the final Look render. Keep the right lighting for the scene, including transparent surfaces.
* `palette = men` uses the series' seeded, independent per-character painters, shared maps and the checked cache under `next/work/tmp/cache/`. Omit it for painters with shared mutable state or custom formats. Never depend on cached paint for a rebuild. The independent single-frame API remains `play.data()`, `play.setup(width, samples)`, `play.render(f)`.
* Production requires three workers and three readbacks, capped at the frame count. If startup fails, move any GL or thread creation out of imports. Full verification and release preflight check the pipeline evidence in `next/checks/render.json`. The `PASS pipeline` line reports C triangle expansions and RGB conversion. Ineligible meshes and unsupported systems retain the NumPy and Pillow paths. For diagnosis use `CORNER_NUMPY=1` or `CORNER_REPAINT=1`. Recheck matched frames and the normal gates after changes.
