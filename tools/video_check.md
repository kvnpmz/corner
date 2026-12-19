# Episode preflight

After prep, run these from `/workspace/corner`, replacing N with the episode number.

```sh
corner check N
corner check N --deep
corner verify N --only standard,episode
```

Use either check while editing. Verification runs both. The underlying command from the workspace root is `python3 tools/video_check.py next --force`. The project defaults to `/workspace/corner`. For another project use `--root /path/to/project` and its episode directory name. The checker launches the episode's own runner. A successful run exits 0. Treat a nonzero exit or a missing PASS as a stop before the next expensive render.

## Automatic checks for directed episodes

From Part 18, prep supplies the inputs to the shared [scene checks](../corner/engine/scene_checks.py). They run even when `next/preflight.py` is absent. `corner direct N check` only resolves directions. Use `corner check N` for Hypothesis.

| PASS field | What it counts |
| --- | --- |
| `scenes` | Up to 64 [generated scenes](../corner/engine/scene_trials.py) in a normal check and 256 in deep. These test silent and spoken cuts, offscreen speakers, camera moves, eye leads, gestures, mouth shapes and recovery. |
| `retimed` | Successful timing trials on copies of this episode's takes. Gap cases also run the gesture sampler. Duration cases try one extra frame for each line and sample changes from two frames shorter to four longer where the line stays positive. |
| `unfit` | Extra duration trials that would exceed the scene, reverse a cut or put a cue out of bounds. The actual edit, original gap tests and any explicit dialogue rules must still pass. Use a dialogue rule for a required range. |
| `readback_runs` | Deep checks compare up to four adjacent frames per run through the movie buffers and in reverse order through single-frame playback. Deep also sends generated frame numbers through the geometry workers and encoder queue before opening graphics. |
| `constraints` | Additional rules supplied by the episode. This field appears only when there are such rules. |

Both modes check the actual cut, cue offsets, rig inputs at gesture and shot boundaries, camera samples, speech channels, silent jaw, and the length, rate, stereo format and sample values of the prepared mix. An existing mix receipt must match. A silent scene needs no speech events. Hypothetical edits move mouth tracks, trimming or holding the final row as needed. They exercise the shared animation code without running custom blocking, generating new voices or remixing the audio.

Deep checks frame order exactly and rejects nonfinite mesh values. Repeated low-resolution GPU draws can vary at individual pixels. On a 0–255 scale, both the largest channel difference (at most 8) and the mean absolute difference (at most 0.001) must pass.

To run generated scenes before an episode exists, use `/workspace/venv/bin/python3 -B -m unittest discover -s tests -p test_scene_checks.py` from `/workspace/tools/corner`. For a generated failure use `corner check N --replay` in the same environment, then rerun fresh verification.

## Direct checker options

| Option | Effect |
| --- | --- |
| `--frames 14 93` | Add zero-based frames to the default set. |
| `--deep` | Add every shot midpoint and quadruple the generation budgets. |
| `--force` | Skip the cached pass. |
| `--replay` | Check the last saved example per failing property and the last failed fixed probe. This diagnostic run cannot certify the full preflight. |
| `--legacy` | Permit an older renderer without `data()`, suppress incidental Pillow file exports and hash its media directory. For example, use `part5 --legacy`. |

Use this gate after changing scene code or the edit and before a workprint or master. Keep all existing verification, visual inspection, listening, encodes and rebuilds. The probe inspects small raw images. It cannot certify the delivered movie, sound, sync, legibility, contact or acting.

## Environment

Install the pinned checker and rendering dependencies once in the project environment. A working headless EGL implementation and the episode's original media are required.

```sh
uv pip install --python venv/bin/python -r tools/video_check.requirements.txt
python3 -B -m unittest tools.test_video_check tools.test_video_constraints
```

## Episode contract

* The `run` wrapper forwards Python arguments and puts the correct version of the episode and renderer on PYTHONPATH. Keep imports and render hooks free of file exports. The checker never calls the encoder, mixer, build or preview command.
* `play.setup(width, samples)` initializes the production renderer once at 180 × 320 with zero MSAA. `play.data()` prepares tracks. `play.render(f)` returns a Pillow RGB or RGBA image using the current ModernGL context. Frames must be independently renderable in arbitrary order.
* `play.shots` has unique IDs and contiguous, nonempty half-open `start` and `end` frame ranges beginning at zero. Supply `play.N` or `play.B["frames"]` for an independent total. When prepared manifests exist, the live shot spans, actor and event clocks must agree with them, including sample offsets. The checker also validates every entry of `cut`, `lenses`, `curves` and `events` when present. If supplied, `lens(f, shot)` and `motion(actor, f)` must reproduce the corresponding data.
* For a prepared `shots.json` and `performance.json`, the checker validates coverage, line overlap and sample timing. The clock defaults to 30 fps and 48 kHz. A silent board still needs the same frame count, fps and sample rate as the renderer. If a performance supplies either `startSample` or `endSample`, it must supply `samples` too. If the episode exports `board.compose(events)`, it must reproduce the edit. The timing property adds zero to five frames before a subsequent line and shifts the remaining events together. The first anchor stays fixed. Test other timing contracts in an episode rule.
* The default budgets are 32 generated examples per property and six generated frame probes. Small domains can finish earlier. Hypothesis can run more examples while shrinking. The checker also probes both sides of every cut and the first and last frame. A uniformly colored frame fails unless explicitly allowed. A missing context, shader error or invalid image fails the run. A low grayscale standard deviation (12 or less on an 8-bit scale) flags frames for inspection on the PASS line. Cached counts describe the original run.

## Add rules without changing the checker

Every hook in `next/preflight.py` is optional. The episode's own board, preparation and rule files take precedence over shared modules with those names. Use the episode's actual geometry, assets and timing. For example, an episode with a `pocket_centers(f)` helper returning two local X coordinates could define

```python
def properties(play, st):
    def pockets(f):
        left, right = sorted(play.pocket_centers(f))
        assert left < 0 < right, (left, right)

    return {"wardrobe.pockets": (st.integers(play.suit_start, play.N - 1), pockets)}


def frames(play):
    return [play.suit_start, play.tie_reveal]


def check_frame(play, f, image):
    if f == play.tie_reveal:
        assert image.crop(play.tie_box).convert("L").getextrema()[1] > 150


def allow_solid(play, f):
    return f in play.intentional_fades


def inputs():
    return ["assets/costume.glb", "effects/lighting.glsl"]
```

Use stable property names, deterministic tests and JSON-compatible strategy values. Tuples arrive as lists. Raise an assertion with a short message or return False on failure. Generated cases shrink, while fixed probes report the exact failing frame. A normal uncached run rechecks saved cases before generation. After a recut, retire obsolete cases deliberately in the episode's `failures.json` and run with `--force`.

## Optional production constraints

Add `constraints(play, c)` to the episode's `preflight.py`. The checker calls it after
`play.data()` and existing properties, before image probes. Call just the methods
the episode needs and return nothing. There is no hook to add to the renderer.
The checker carries the rules in the same file for offline use. Episodes without
this hook keep their existing budgets, probes and output. A configured pass adds
`constraints=N`, the number of registered rules, to the summary.

For example, this episode gives a cup to a speaker at frame 42. The episode
supplies the geometry and measurements in `blocking`. Replace these names, spans
and limits with the actual staging. Keep any existing hooks, including `inputs()`.

```python
def constraints(play, c):
    from board import compose
    from blocking import grip_points, wrist_gap, cup_owner, cup_position, sight, tap_onset

    c.contact("grip", (42, 60), grip_points, tolerance=.003, every=True)
    c.foley("tap", 42, tap_onset, tolerance_samples=400)
    c.ownership("cup", [(0, 42, "table"), (42, 60, "A")], cup_owner)
    c.clearance("wrist_table", (36, 60), wrist_gap, minimum=.002)
    c.dialogue("takes", compose, duration_frames=(-2, 4), lines=["offer", "reply"])
    c.eyeline("reply", (70, 90), sight, degrees=8)
    c.continuity("cup_position", cup_position, max_jump=.025)
    c.continuity("cup_owner", cup_owner, cuts=[51, 58])
```

All methods take a stable name of 1–64 letters, digits, dots, underscores or
hyphens. Names such as `contact.grip` must be unique across the old and new
properties. Use pure, deterministic, read-only callbacks. Calculate from live
poses, the actual edit, inventory and audio. Include external inputs such as
the Foley stem and geometry in `inputs()`. Do not run the mixer or export files.
Use consistent world units throughout a rule and finite 3D XYZ coordinates.

* **Contact** calls `grip_points(f)` for a pair of surface landmarks and bounds
  their Euclidean distance. **Clearance** calls `wrist_gap(f)` for the minimum
  signed separation calculated by the episode. Negative means penetration.
  Account for the shape and radii of the objects.
* **Foley** calls `tap_onset()` for an absolute integer sample index, measured
  independently of the visual frame. Use a cue record or detect the first
  threshold crossing in an isolated stem window. For example, with stereo NumPy
  samples, take `hits = np.flatnonzero(abs(stem[a:b]).max(axis=1) > threshold)`
  and return `a + int(hits[0]) if hits.size else None`. Missing or out-of-edit
  onsets fail. The target is `ceil(frame * c.rate / c.fps) + offset_samples`,
  with a signed offset of zero by default. Tolerance is inclusive.
* **Ownership** compares `cup_owner(f)` with a single nonempty string for every
  frame in the specified contiguous schedule. Give a deliberate unheld or shared
  state its own label. Missing, duplicate or wrong owners must be visible to the
  callback. Do not select only the first owner from a list.
* **Dialogue** varies one line's duration by the inclusive range of frame
  deltas, tries both extremes for every selected line (all by default) and shifts
  subsequent lines in performance order. Choose deltas that leave positive
  durations. It uses private copies of `play.events`, preserves the first start,
  adjusts sample windows at the edit's clock and calls `compose(events)`. It
  checks coverage, shot annotations, sample timing and unchanged fps and rate.
  By default the total must move by the same delta. For another tail policy,
  pass `check=fn` to validate it with `fn(board, shifted_events)`. Raise or
  return False on failure. The original `edit.gap` test still runs independently.
* **Eyeline** calls `sight(f)` for the eye centre, gaze direction and intended
  target point. The angular limit is in degrees. Choose holds that exclude
  deliberate glances. Degenerate rays and coincident eyes and targets fail.
* **Continuity** compares `state(f - 1)` and `state(f)` at every cut or at named
  incoming shot start frames in `cuts`. Use exact JSON state for inventory or
  costume, or set `max_jump` to bound the distance between two XYZ positions.
  Use separate rules for independent objects. Exclude intentional time jumps.

Frame spans are zero-based and half-open. Contact, clearance and eyeline sample
the span with the normal or deep budget and always cover its first frame, midpoint,
last frame and both sides of internal cuts. Set `every=True` to cover the whole
span. Mandatory cases fill gaps after generation without spending the random
budget. The usual shrinking, saved cases and replay rules apply. To test a single
frame use `(f, f + 1)`. These checks validate supplied measurements. They cannot
certify the final sound, picture or performance.

## Cache

For `next`, the project hash includes the part number on the episode card so saved failures stay with their episode.

The cache lives at `${XDG_CACHE_HOME:-~/.cache}/video-check/<project-hash>/<episode>/`. Only a complete pass with matching before and after SHA-256 fingerprints publishes `pass.json`. A cache hit rediscovers the current input list and verifies the EGL device and driver without building the scene. Keep both input hooks deterministic and inexpensive. The checker discards a damaged pass record or a previous certificate after a failed check. Replay never certifies a pass. `failures.json` is independent of pass caching.

The fingerprint includes the checker, profile, selected frames, dependency versions, wrapper, episode sources and prepared data, shared code, shaders, project-local PYTHONPATH sources, and files declared by `prepare.inputs()` or `preflight.inputs()`. List external assets and shader includes explicitly. Use project-relative or absolute paths. For changes to undeclared external state or file discovery rules use `--force`. A fast probe always uses a separate process. It does not replace the release hash manifest.
