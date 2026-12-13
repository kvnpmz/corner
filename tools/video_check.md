# Episode preflight

From the workspace root, after preparing an episode's inputs, run

```sh
python3 tools/video_check.py partN
```

Replace `partN` with the directory name. The default project is `films/ps2/corner`. To use another project, add `--root /path/to/project`. The checker launches the episode's own `sh partN/run` from that project with the workspace virtual environment first on PATH. A successful run exits 0. Treat a nonzero exit or a missing PASS as a stop before the next expensive render.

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
python3 -m unittest tools.test_video_check
```

## Episode contract

* The `run` wrapper forwards Python arguments and puts the correct version of the episode and renderer on PYTHONPATH. Keep imports and render hooks free of file exports. The checker never calls the encoder, mixer, build or preview command.
* `play.setup(width, samples)` initializes the production renderer once at 180 × 320 with zero MSAA. `play.data()` prepares tracks. `play.render(f)` returns a Pillow RGB or RGBA image using the current ModernGL context. Frames must be independently renderable in arbitrary order.
* `play.shots` has unique IDs and contiguous, nonempty half-open `start` and `end` frame ranges beginning at zero. Supply `play.N` or `play.B["frames"]` for an independent total. When prepared manifests exist, the live shot spans, actor and event clocks must agree with them, including sample offsets. The checker also validates every entry of `cut`, `lenses`, `curves` and `events` when present. If supplied, `lens(f, shot)` and `motion(actor, f)` must reproduce the corresponding data.
* For a prepared `shots.json` and `performance.json`, the checker validates coverage, line overlap and sample timing. The clock defaults to 30 fps and 48 kHz. A silent board still needs the same frame count, fps and sample rate as the renderer. If a performance supplies either `startSample` or `endSample`, it must supply `samples` too. If the episode exports `board.compose(events)`, it must reproduce the edit. The timing property adds zero to five frames before a subsequent line and shifts the remaining events together. The first anchor stays fixed. Test other timing contracts in an episode rule.
* The default budgets are 32 generated examples per property and six generated frame probes. Small domains can finish earlier. Hypothesis can run more examples while shrinking. The checker also probes both sides of every cut and the first and last frame. A uniformly colored frame fails unless explicitly allowed. A missing context, shader error or invalid image fails the run. A low grayscale standard deviation (12 or less on an 8-bit scale) flags frames for inspection on the PASS line. Cached counts describe the original run.

## Add rules without changing the checker

Every hook in `partN/preflight.py` is optional. The episode's own board, preparation and rule files take precedence over shared modules with those names. Use the episode's actual geometry, assets and timing. For example, an episode with a `pocket_centers(f)` helper returning two local X coordinates could define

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

## Cache

The cache lives at `${XDG_CACHE_HOME:-~/.cache}/video-check/<project-hash>/<episode>/`. Only a complete pass with matching before and after SHA-256 fingerprints publishes `pass.json`. A cache hit rediscovers the current input list and verifies the EGL device and driver without building the scene. Keep both input hooks deterministic and inexpensive. The checker discards a damaged pass record or a previous certificate after a failed check. Replay never certifies a pass. `failures.json` is independent of pass caching.

The fingerprint includes the checker, profile, selected frames, dependency versions, wrapper, episode sources and prepared data, shared code, shaders, project-local PYTHONPATH sources, and files declared by `prepare.inputs()` or `preflight.inputs()`. List external assets and shader includes explicitly. Use project-relative or absolute paths. For changes to undeclared external state or file discovery rules use `--force`. A fast probe always uses a separate process. It does not replace the release hash manifest.
